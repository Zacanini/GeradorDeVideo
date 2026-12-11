import html
import json
import re
import struct
import subprocess

import pytest

from studio import geo, mapform
from studio.contracts import Script
from studio.project import StudioError


def _script(**kw):
    base = {
        "project": "t", "title": "T", "format": "map", "region": [-7, 33, 20, 48],
        "places": {"Roma": {"lat": 41.9, "lon": 12.5}, "Cartago": {"lat": 36.85, "lon": 10.32}},
        "scenes": [{"id": "a", "narration": "Roma e Cartago.",
                    "visual": {"kind": "geo", "heading": "Por que *Roma*?",
                               "geo": {"pins": ["Roma", "Cartago"], "link": ["Cartago", "Roma"], "tag": "600 KM"}}}],
    }
    base.update(kw)
    return Script.model_validate(base)


def test_geo_visual_requires_geo():
    with pytest.raises(ValueError):
        Script.model_validate({"project": "t", "title": "T", "format": "map", "scenes": [
            {"id": "a", "narration": "x", "visual": {"kind": "geo"}}]})


def test_link_needs_two_places():
    with pytest.raises(ValueError):
        _script(scenes=[{"id": "a", "narration": "x", "visual": {"kind": "geo", "geo": {"link": ["Roma"]}}}])


@pytest.mark.parametrize("zoom", [1.6, 12])
def test_comparison_link_starts_at_spoken_word(tmp_path, monkeypatch, zoom):
    from studio import brief
    monkeypatch.setattr(brief, '_media', lambda *args: 'assets/documento.jpg')
    monkeypatch.setattr(brief, '_auto_credit', lambda *args: '')
    script = _script(guide=False, map_max_zoom=zoom, scenes=[{"id": "a", "narration": "Roma e Cartago. Veja o documento.", "visual": {"kind": "geo",
        "geo": {"link": ["Roma", "Cartago"], "link_at": "Cartago", 'card':'documento.jpg',
                'card_at':'Roma','card_word':'documento','card_layout':'document'}}}])
    region = (-7, 33, 20, 48)
    frame = geo.Frame(region, 100)
    for name in ("map_full.jpg", "map_low.jpg"):
        (tmp_path / name).touch()
    monkeypatch.setattr(mapform, "basemap", lambda *args: (tmp_path, {
        "bbox": region, "width": frame.width, "height": frame.height, "scale": frame.scale,
        "km_per_px": frame.km_per_px(), "low_scale": 1,
    }))
    from studio.project import Project

    comp = tmp_path / "comp"
    comp.mkdir()
    timeline = [{"id": "a", "start_ms": 0, "dur_ms": 4500}]
    words = [{"text": "Cartago.", "start_ms": 2050, "end_ms": 2400},
             {'text':'documento.','start_ms':3100,'end_ms':3400}]
    data = mapform.map_data(Project("t"), script, timeline, words, comp)
    item = data["scenes"][0]
    assert item["link_t"] == [2.05, 2.85]
    assert item['card_cue'] == 3.1 and item['card_layout'] == 'document'
    assert data["map"]["max_zoom"] == zoom


def test_check_unknown_place_and_region():
    mapform.check(_script())
    bad = _script(scenes=[{"id": "a", "narration": "x", "visual": {"kind": "geo", "geo": {"pins": ["Atenas"]}}}])
    with pytest.raises(StudioError, match="Atenas"):
        mapform.check(bad)
    with pytest.raises(StudioError, match="fora"):
        mapform.check(_script(map_engine="v1", places={"Rio": {"lat": -22.9, "lon": -43.2}}))   # v1: só a região
    with pytest.raises(StudioError, match="region"):
        mapform.check(_script(region=None))


def test_waypoints_parse():
    s = _script()
    assert mapform._latlon(s, "@44.5,7.25") == (44.5, 7.25)
    assert mapform._latlon(s, "Roma") == (41.9, 12.5)
    with pytest.raises(StudioError):
        mapform._latlon(s, "@abc")


def test_tall_region_fits_vertical_frame():
    w, s, e, n = mapform.tall_region((-7, 33, 20, 48), have_south=False)
    assert (w, e) == (-7, 20)
    fr = geo.Frame((w, s, e, n), 240)
    assert fr.height >= fr.width * 1920 / 1080 - 2
    # sem blocos do hemisfério sul, não passa do equador
    _, s2, _, _ = mapform.tall_region((-10, 2, 40, 10), have_south=False)
    assert s2 >= 0.5
    # região já alta fica igual
    assert mapform.tall_region((10, 30, 12, 50), have_south=False) == (10, 30, 12, 50)


def test_frame_projection():
    fr = geo.Frame((0, 30, 10, 50), 100)
    assert fr.xy(0, 50) == (0, 0)
    x, y = fr.xy(10, 30)
    assert y == pytest.approx(2000) and x == pytest.approx(10 * fr.k * 100)


def test_crop_native_uses_one_pixel_grid_across_the_equator(tmp_path, monkeypatch):
    import cv2
    import numpy as np

    monkeypatch.setattr(geo, "GEO_DIR", tmp_path)
    monkeypatch.setattr(geo, "TILES", {"B1": (0, 1), "B2": (0, 0)})
    monkeypatch.setattr(geo, "TILE_DEG", 1)
    monkeypatch.setattr(geo, "PX_PER_DEG", 10)
    for tile, color in (("B1", 40), ("B2", 120)):
        assert cv2.imwrite(str(tmp_path / geo.tile_name(tile)), np.full((10, 10, 3), color, dtype=np.uint8))

    result = geo._crop_native((0.2, -0.26, 0.8, 0.26))
    assert result.shape == (6, 6, 3)
    assert np.all(result[:3] == 40) and np.all(result[3:] == 120)

    reduced = geo._crop_native((0.2, -0.4, 0.8, 0.4), reduction=2)
    assert reduced.shape == (4, 3, 3)
    assert np.all(reduced[:2] == 40) and np.all(reduced[2:] == 120)


@pytest.mark.parametrize("token,count", [("troops", 5), ("fleet", 3), ("cavalry", 4)])
def test_embedded_map_keeps_formation_visible_and_moving_without_finale(tmp_path, token, count):
    from studio.finish import _chrome

    comp = mapform.prepare_composition(mapform.TEMPLATE, tmp_path / "map")
    mapform._write(comp, {
        "duration": 7, "module": True, "vehicle": "none", "guide": False, "finale": [],
        "map": {"w": 2500, "h": 4000, "low": 1, "kmpx": 1}, "outlines": {},
        "scenes": [{"id": "route", "start": 0, "dur": 5, "pins": [], "look": [], "link": [],
                    "route": [[650, 1250], [1850, 2700]], "route_t": [0.5, 4],
                    "token": token, "token_count": count},
                   {'id':'next','start':5,'dur':2,'pins':[],'look':[[1250,2000]],'link':[],'route':[]}],
    })
    index = comp / "index.html"
    probe = """
<script>
const probes = [1.6, 2.5, 3.7, .1, 5.6].map((t) => {
  window.__timelines.main.seek(t, false);
  const tokens = [...document.querySelectorAll('.tok')];
  return {x: tokens[0].getBoundingClientRect().x,
          visible: tokens.filter((token) => +getComputedStyle(token).opacity > 0.9).length};
});
const result = document.createElement('pre');
result.id = 'motion';
result.textContent = JSON.stringify(probes);
document.body.append(result);
</script>
"""
    index.write_text(index.read_text(encoding="utf-8").replace("</body>", probe + "</body>"), encoding="utf-8")
    output = subprocess.check_output([_chrome(), "--no-sandbox", "--disable-gpu", "--dump-dom",
                                      "--window-size=1080,1920", index.as_uri()], text=True)
    early, middle, late, before, after = json.loads(html.unescape(re.search(r'<pre id="motion">(.*?)</pre>', output)[1]))
    assert early["visible"] >= 1 and late["visible"] == count
    assert early["x"] < middle["x"] < late["x"]
    assert before['visible'] == after['visible'] == 0


def test_read_shapes_minimal(tmp_path, monkeypatch):
    # um polígono (tipo 5) com 4 pontos + dbf com um campo NAME
    pts = [(0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 0.0)]
    rec = struct.pack("<i4d2i", 5, 0, 0, 1, 1, 1, len(pts)) + struct.pack("<i", 0) \
        + b"".join(struct.pack("<2d", *p) for p in pts)
    shp = b"\0" * 100 + struct.pack(">II", 1, len(rec) // 2) + rec
    d = tmp_path / "land"
    d.mkdir()
    (d / "data.shp").write_bytes(shp)
    field = b"NAME".ljust(11, b"\0") + b"C" + b"\0" * 4 + bytes([10]) + b"\0" * 15
    hlen = 32 + 32 + 1
    dbf = struct.pack("<4BIHH", 3, 0, 0, 0, 1, hlen, 11) + b"\0" * 20 + field + b"\x0d" + b" " + b"Ilha".ljust(10)
    (d / "data.dbf").write_bytes(dbf)
    monkeypatch.setattr(geo, "GEO_DIR", tmp_path)
    [(attrs, rings)] = geo.read_shapes("land")
    assert attrs["NAME"] == "Ilha"
    assert rings == [pts]


def test_sfx_events_from_data():
    data = {"scenes": [
        {"start": 0.0, "look": [[1, 1]], "span": None, "route": [], "pins": [{"cue": 0.5}], "counter": "",
         "heading": "x"},
        {"start": 3.0, "look": [], "span": None, "route": [[0, 0], [1, 1]], "pins": [], "counter": "20 ANOS",
         "heading": "", "card": "a.jpg", "card_cue": 4.0},
    ]}
    ev = mapform.sfx_events(_script(), data)
    kinds = [k for _, k in ev]
    assert ("whoosh" in kinds) and ("pop" in kinds) and ("swish" in kinds) and ("hit" in kinds) and ("boom" in kinds)
    assert ev == sorted(ev)


def test_long_map_card_is_contained_and_layout_detects_card_and_photo_collisions(tmp_path):
    """Reproduz os cartões cortados e a colisão ignorada na entrega do Acre."""
    comp = mapform.prepare_composition(mapform.TEMPLATE, tmp_path / 'map')
    (comp / 'portrait.svg').write_text('<svg xmlns="http://www.w3.org/2000/svg" width="200" height="200"><rect width="200" height="200" fill="white"/></svg>')
    mapform._write(comp, {
        'duration': 5, 'vehicle': 'none', 'guide': True, 'finale': [], 'groups': [],
        'map': {'w': 2500, 'h': 4000, 'low': 1, 'kmpx': 1}, 'outlines': {},
        'scenes': [{'id': 'acordo', 'start': 0, 'dur': 5, 'pins': [], 'look': [[1250, 2000]],
                    'span': 1000, 'link': [], 'route': [], 'counter': 'ANO 1903',
                    'guide_action': 'show', 'guide_cue': 0.2,
                    'guide_show': 'DINHEIRO + TERRITÓRIO + FERROVIA',
                    'photos': [{'src': 'portrait.svg', 'xy': [1250, 2000], 'cue': 0.1, 'label': 'Documento', 'dx': 0}]}],
    })
    log = tmp_path / 'layout.log'
    assert mapform.layout_check(comp, log) == []
    index = comp / 'index.html'
    original = index.read_text(encoding='utf-8')
    index.write_text(original.replace('</head>', '<style>.gshow {width:1800px!important;white-space:nowrap!important}.mphoto .lb {position:absolute;top:0}</style></head>'), encoding='utf-8')
    problems = mapform.layout_check(comp, log)
    assert any(p['tipo'] == 'fora do quadro' and p['a'].startswith('objeto do Viajante') for p in problems)
    assert any(p['tipo'] == 'sobreposição' and {p['a'], p['b']} == {'foto acordo:0', 'legenda foto acordo:0'} for p in problems)


def test_script_spelling_fixes_names():
    s = _script(scenes=[{"id": "a", "narration": "Entra na Gália, em 218.",
                         "visual": {"kind": "geo", "geo": {"pins": ["Roma"]}}}])
    heard = [{"text": t, "start_ms": i * 300, "end_ms": i * 300 + 250}
             for i, t in enumerate(["Entra", "na", "Galha,", "em", "218."])]
    out = mapform.script_spelling(s, [{"start_ms": 0, "dur_ms": 3000}], heard)
    assert [w["text"] for w in out] == ["Entra", "na", "Gália,", "em", "218."]
    assert out[2]["start_ms"] == 600


def test_finale_words_synced_to_last_sentence():
    s = _script(scenes=[{"id": "a", "narration": "Primeira frase. E a travessia virou um símbolo.",
                         "visual": {"kind": "geo", "geo": {"pins": ["Roma"]}}}])
    shown = [{"text": t, "start_ms": i * 300, "end_ms": i * 300 + 250}
             for i, t in enumerate("Primeira frase. E a travessia virou um símbolo.".split())]
    out = mapform.finale_words(s, [{"start_ms": 0, "dur_ms": 5000}], shown)
    assert [w["text"] for w in out] == ["E", "a", "travessia", "virou", "um", "símbolo."]
    assert out[0]["s"] == 0.6 and [w["hl"] for w in out].count(True) == 1 and out[2]["hl"]


def test_guide_beats_resolved_by_word():
    from studio.stageform import resolve_beats

    s = Script.model_validate({"project": "t", "title": "T", "format": "stage", "scenes": [
        {"id": "a", "narration": "Na matemática a fórmula sai da mão.", "visual": {"kind": "title", "heading": "x"},
         "guide": [{"act": "present", "at": "fórmula", "show": "E = mc²", "to": "top"},
                   {"act": "wave", "offset_s": 1.0}]}]})
    words = [{"text": w, "start_ms": i * 400, "end_ms": i * 400 + 300}
             for i, w in enumerate("Na matemática a fórmula sai da mão.".split())]
    b = resolve_beats(s.scenes[0], {"start_ms": 1000, "dur_ms": 4000}, [dict(w, start_ms=w["start_ms"] + 1000,
                                                                              end_ms=w["end_ms"] + 1000) for w in words])
    assert b[0]["t"] == round(1000 / 1000 + 1.2 - 0.15, 3) and b[0]["to"] == [540, 330] and b[0]["show"] == "E = mc²"
    assert b[1]["t"] == 2.0 and b[1]["act"] == "wave"
    assert b[0]["sound"] == "" and b[1]["sound"] == ""


def test_prosody_plan_splits_and_paces():
    from studio.prosody import plan

    p = plan("Roma tremeu. Quem venceria? Ninguém sabia... Até que Aníbal cruzou os Alpes.", "tense", last=True)
    assert [x["text"] for x in p] == ["Roma tremeu.", "Quem venceria?", "Ninguém sabia...", "Até que Aníbal cruzou os Alpes."]
    assert p[1]["pause_ms"] > p[0]["pause_ms"] and p[2]["pause_ms"] > p[1]["pause_ms"]   # ? > . ; ... é a maior
    assert p[-1]["pause_ms"] == 0 and p[-1]["speed"] < 1.0                                # última frase fecha devagar
    assert all(0.85 < x["speed"] < 1.1 for x in p)
    assert plan("Eram 2.000 km de marcha.")[0]["text"] == "Eram 2.000 km de marcha."     # número não quebra a frase
    calm, hype = plan("Uma frase qualquer aqui.", "sad")[0], plan("Uma frase qualquer aqui.", "excited")[0]
    assert calm["speed"] < hype["speed"]


def test_scene_mood_default_and_values():
    from studio.contracts import Scene

    base = {"id": "a", "narration": "oi", "visual": {"kind": "title", "heading": "x"}}
    assert Scene.model_validate(base).mood == "neutral"
    assert Scene.model_validate({**base, "mood": "sad"}).mood == "sad"


def test_guide_sfx_merge_keeps_both_channels_apart():
    from studio.sfx import GAIN, GUIDE_SOUNDS, SOUNDS, merge

    assert GUIDE_SOUNDS <= set(SOUNDS) and GUIDE_SOUNDS <= set(GAIN)
    video = [(1000, "whoosh"), (3000, "tick")]
    guide = [(1100, "appear", 0.3), (1150, "step", 0.3), (2000, "poof", 0.0), (2100, "bubble", 0.0), (3050, "boing", -0.2)]
    out = merge(video, guide, -16, -20)
    kinds = [(ms, n) for ms, n, _, _ in out]
    assert (1100, "appear") not in kinds          # colado num efeito forte do vídeo: sai
    assert (1150, "step") in kinds                # passo sempre fica
    assert (2000, "poof") in kinds and (2100, "bubble") not in kinds   # sons do boneco não se empilham
    assert (3050, "boing") in kinds               # tick do vídeo não é forte: convivem
    assert all(db == -20 for ms, n, _, db in out if n in GUIDE_SOUNDS)
    assert all(db == -16 and pan == 0 for ms, n, pan, db in out if n not in GUIDE_SOUNDS)


def test_fit_region_wide_opens_sideways_and_auto_region():
    w, s, e, n = mapform.fit_region((-1.0, 51.0, 1.0, 53.0), False, 1920, 1080)
    assert (s, n) == (51.0, 53.0) and e - w > 2.0                     # tela larga: abre para os lados
    assert mapform.fit_region((10, 30, 12, 50), False, 1080, 1920) == (10, 30, 12, 50)
    sc = Script.model_validate({"project": "t", "title": "T", "format": "wide",
                                "places": {"a": {"lat": 52.8, "lon": -0.6}, "b": {"lat": 52.2, "lon": 0.1}},
                                "scenes": [{"id": "g", "narration": "x", "visual": {"kind": "geo", "geo": {"route": ["a", "b"]}}}]})
    r = mapform.auto_region(sc, sc.scenes[0].visual.geo)
    assert r[0] < -0.6 and r[2] > 0.1 and r[2] - r[0] >= 4.0          # folga mínima de 4°


def test_broll_planner_finds_places_dates_people():
    from studio.broll import plan

    gz = {"cambridge": ("Cambridge", 52.2, 0.12), "londres": ("Londres", 51.5, -0.13)}
    s = Script.model_validate({"project": "t", "title": "T", "format": "wide", "scenes": [
        {"id": "a", "narration": "Era Natal de 1661 quando Isaac Newton chegou a Cambridge. Depois foi para Londres.",
         "visual": {"kind": "kinetic", "text": "x"}}]})
    p = plan(s, gz)
    sug = p["scenes"][0]["sugestoes"]
    assert any(x["tipo"] == "say date" and x["at"] == "1661" for x in sug)
    assert any(x["tipo"].startswith("foto") and "Isaac Newton" in x["consulta"] for x in sug)
    geo = [x for x in sug if x["tipo"].startswith("mapa")][0]
    assert geo["geo"]["route"] == ["cambridge", "londres"] and "natal" not in p["places"]
