"""map-v2 como módulo 16:9 (cena geo dentro do wide): zonas livres (fronteira de época), bandeira de época
(`flag_files`), áreas do hospedeiro, boneco do hospedeiro e o template desenhando em 1920x1080."""
from __future__ import annotations

import html
import json
import re
import subprocess

import pytest

from studio import flags, geo, mapform
from studio.contracts import GeoStep, MapZone, Script

APA_BRANCO = [[-58.1, -22.1], [-56.0, -22.3], [-55.6, -21.0], [-57.9, -20.8]]


def _script(**extra) -> Script:
    base = {"project": "t", "title": "t", "format": "wide",
            "places": {"Assuncao": {"lat": -25.3, "lon": -57.6, "label": "Assunção"},
                       "Corumba": {"lat": -19.0, "lon": -57.65, "label": "Corumbá"}},
            "scenes": [{"id": "a", "narration": "a faixa entre o Apa e o Branco era disputada",
                        "visual": {"kind": "geo", "geo": {"zones": [{"name": "apa", "label": "Disputa",
                                                                     "coords": APA_BRANCO, "style": "listrado"}]}}}]}
    base.update(extra)
    return Script.model_validate(base)


def test_zona_valida_e_erros_do_poligono():
    z = MapZone(name="apa", coords=APA_BRANCO, style="listrado", cross_at="tratado")
    assert z.style == "listrado" and len(z.coords) == 4
    with pytest.raises(Exception):   # lat/lon trocados (lat fora de -85..85)
        MapZone(name="x", coords=[[-22.1, -58.1], [-22.3, -156.0], [-21.0, -95.6]])
    with pytest.raises(Exception):   # menos de 3 pontos
        MapZone(name="x", coords=[[-58, -22], [-56, -22]])
    with pytest.raises(Exception):   # alinhados: sem área
        MapZone(name="x", coords=[[-58, -22], [-57, -22], [-56, -22]])
    with pytest.raises(Exception):   # nome repetido na cena
        GeoStep(zones=[{"name": "a", "coords": APA_BRANCO}, {"name": "a", "coords": APA_BRANCO}])


def test_zonas_so_no_mapa_novo_e_entram_no_recorte():
    s = _script()
    w, so, e, n = mapform.auto_region(s, s.scenes[0].visual.geo)
    assert w < -58.1 and e > -55.6 and so < -22.3 and n > -20.8
    v1 = _script(format="map", region=[-70, -40, -40, -10], map_engine="v1")
    with pytest.raises(Exception):
        mapform.check(v1)


def test_flag_files_tem_prioridade_sobre_o_commons(tmp_path, monkeypatch):
    import studio.finish as finish

    (tmp_path / "projects/t/assets/media").mkdir(parents=True)
    (tmp_path / "projects/t/assets/media/imperio.png").write_bytes(b"png")
    monkeypatch.setattr(finish, "WORKSPACE", tmp_path)
    sh = {"name": "Brazil", "label": "Brasil", "en": "Brazil"}
    got, miss = flags.ensure(None, [sh], {"brasil": "projects/t/assets/media/imperio.png"})
    assert got == {"Brazil": "projects/t/assets/media/imperio.png"} and not miss
    got, miss = flags.ensure(None, [sh], {"Brazil": "projects/t/assets/media/falta.png"})
    assert not got and "inexistente" in miss[0]
    assert flags.override_for({"name": "Paraguay", "label": "Paraguai"}, {"Brazil": "x"}) is None


def test_zonas_contam_no_mapa_parado_e_nos_sons():
    data = {"duration": 9.0, "scenes": [{"start": 0.0, "pins": [], "photos": [], "heading": "", "look": [[1, 1]],
                                         "span": None, "route": [], "counter": "",
                                         "zones": [{"t": 2.4, "cross_t": 4.8}, {"t": 7.0, "cross_t": None}]}]}
    assert mapform.idle_gaps(data) == []
    evs = mapform.sfx_events(_script(), data)
    assert (2400, "pop") in evs and (4800, "hit") in evs and (7000, "pop") in evs


def test_boneco_do_hospedeiro_faz_a_acao_da_cena_geo():
    s = _script(scenes=[{"id": "a", "narration": "o rio Paraguai era a estrada", "visual": {"kind": "geo", "geo": {
        "look": ["Assuncao"], "guide_action": "surprise", "guide_at": "estrada"}}}])
    words = [{"text": t, "start_ms": 1000 + 300 * k, "end_ms": 1250 + 300 * k}
             for k, t in enumerate("o rio Paraguai era a estrada".split())]
    t = {"id": "a", "start_ms": 1000, "dur_ms": 3000}
    [b] = mapform.geo_guide_beats(s.scenes[0], t, words)
    assert b["act"] == "surprise" and abs(b["t"] - (2.5 - 0.2)) < 0.05
    plain = _script(scenes=[{"id": "a", "narration": "x", "visual": {"kind": "geo", "geo": {"look": ["Assuncao"]}}}])
    [p] = mapform.geo_guide_beats(plain.scenes[0], t, [])
    assert p["act"] == "point" and p["point_to"] == "show" and p["to"]


def test_areas_do_hospedeiro_so_no_16_9():
    s = _script()
    names = [z["name"] for z in mapform.host_zones(s, (1920, 1080))]
    assert names == ["legenda do vídeo", "boneco do vídeo"]
    assert mapform.host_zones(s, (1080, 1920)) == []


def test_template_v2_desenha_zona_em_tela_cheia_16_9(tmp_path):
    import cv2
    import numpy as np

    from studio.finish import _chrome

    comp = mapform.prepare_composition("map-v2", tmp_path / "map")
    (comp / "assets").mkdir(exist_ok=True)
    tex = np.zeros((180, 360, 3), np.uint8)
    tex[:] = (140, 90, 30)
    cv2.imwrite(str(comp / "assets" / "w.jpg"), tex)
    bbox, scale = (-75.0, -40.0, -35.0, -5.0), 40.0
    fr = geo.Frame(bbox, scale)
    px = lambda lon, lat: [round(v, 1) for v in fr.xy(lon, lat)]
    ring = [[lon, lat] for lon, lat in APA_BRANCO]
    mapform._write(comp, {
        "duration": 5, "module": True, "canvas": [1920, 1080], "vehicle": "none", "guide": False, "finale": [],
        "groups": [], "words": [], "outro": "", "flags": {},
        "host_zones": [{"name": "legenda do vídeo", "b": [250, 885, 1670, 1030]}],
        "map": {"w": fr.width, "h": fr.height, "low": 1, "kmpx": fr.km_per_px(), "max_zoom": 1.6, "bbox": list(bbox),
                "scale": scale, "k": fr.k, "levels": [{"id": "tex_w", "src": "assets/w.jpg", "lonW": -180.0,
                                                        "latN": 90.0, "ppd": 1.0}]},
        "outlines": {}, "shapes": {}, "borders": [],
        "scenes": [{"id": "z", "start": 0, "dur": 5, "heading": "A FAIXA DO *APA*", "note": "", "pins": [],
                    "look": [px(-59, -23), px(-54, -20)], "span": None, "link": [], "route": [], "photos": [],
                    "counter": "", "zones": [{"name": "apa", "label": "DISPUTA", "rings": [ring], "c": [-56.9, -21.5],
                                              "color": "amarelo", "style": "listrado", "t": 0.5, "cross_t": None,
                                              "flag": None}]}],
    })
    index = comp / "index.html"
    probe = """
<script>
(async () => {
  await window.__hf.buildReady["earth"];
  const t = 4.0, i = sceneAt(t), G = gcam(outroCam(t, camAt(i, t)), angleAt(t, i));
  window.__timelines.main.seek(t, false);
  const q = EARTH.project(G, -56.9, -21.6), px = VCTX.getImageData(Math.round(q[0]), Math.round(q[1]), 1, 1).data;
  const h = document.querySelector('.heading').getBoundingClientRect();
  const lay = window.__layout(t).filter((b) => b.host).map((b) => b.name);
  const pre = document.createElement('pre'); pre.id = 'wide';
  pre.textContent = JSON.stringify({ q, alpha: px[3], ew: $('earth').width, vw: $('vecs').width, vh: $('vecs').height,
                                     wide: document.documentElement.classList.contains('wide'),
                                     head: [h.left, h.top, h.right, h.bottom], lay });
  document.body.append(pre);
})();
</script>
"""
    index.write_text(index.read_text(encoding="utf-8").replace("</body>", probe + "</body>"), encoding="utf-8")
    out = subprocess.check_output([_chrome(), "--headless", "--no-sandbox", "--disable-gpu", "--allow-file-access-from-files",
                                   "--virtual-time-budget=10000", "--dump-dom", "--window-size=1920,1080",
                                   index.as_uri()], text=True, timeout=120)
    r = json.loads(html.unescape(re.search(r'<pre id="wide">(.*?)</pre>', out)[1]))
    assert r["wide"] and r["ew"] == 960 and (r["vw"], r["vh"]) == (1920, 1080)
    assert 200 < r["q"][0] < 1720 and 100 < r["q"][1] < 880          # zona enquadrada, fora da faixa da legenda
    assert r["alpha"] > 0                                            # peça desenhada
    assert r["head"][0] >= 0 and r["head"][2] <= 1920 and r["head"][3] < 300
    assert r["lay"] == ["legenda do vídeo"]
