import subprocess

from studio.finish import (color_filter, face_text_overlap, music_graph, safe_zone_report, voice_chain,
                           zoom_keyframes)
from studio.polish import find_cuts, silence_runs
from studio.timeline import cut_points, keep_segments, map_time, map_words, total_ms


def _w(text, s, e):
    return {"text": text, "start_ms": s, "end_ms": e}


# ── linha do tempo ────────────────────────────────────────────────────────────
def test_keep_segments_and_mapping():
    keep = keep_segments(1000, 5000, [{"start_ms": 2000, "end_ms": 2500}, {"start_ms": 4000, "end_ms": 4100}])
    # o corte de 100 ms em 4000 é respeitado; pedaço entre cortes fica
    assert keep == [(1000, 2000), (2500, 4000), (4100, 5000)]
    assert total_ms(keep) == 3400
    assert map_time(2600, keep) == 1100 and map_time(2200, keep) is None
    assert cut_points(keep) == [1000, 2500]


def test_tiny_kept_piece_is_dropped():
    keep = keep_segments(0, 3000, [{"start_ms": 1000, "end_ms": 1500}, {"start_ms": 1600, "end_ms": 2000}])
    assert keep == [(0, 1000), (2000, 3000)]


def test_map_words_drops_words_inside_cuts():
    keep = [(0, 1000), (1500, 3000)]
    words = [_w("olá", 100, 400), _w("éh", 1100, 1400), _w("mundo", 1600, 2000)]  # relativos ao clip (start 0)
    out = map_words(words, 0, keep)
    assert [w["text"] for w in out] == ["olá", "mundo"]
    assert out[1]["start_ms"] == 1100 and out[1]["end_ms"] == 1500


# ── cortes do polish ──────────────────────────────────────────────────────────
def test_find_cuts_pause_filler_repeat():
    words = [_w("Fala", 500, 800), _w("pessoal", 820, 1200),
             _w("éh", 1500, 1900),                       # vício
             _w("eu", 2000, 2150), _w("eu", 2250, 2400),  # repetição
             _w("acho", 2420, 2700),
             _w("isso", 4000, 4300)]                      # pausa longa antes
    cuts = find_cuts(words, 0, 5000)
    reasons = " ".join(c["reason"] for c in cuts)
    assert "vicio:éh" in reasons and "repeticao:eu" in reasons
    assert any(c["start_ms"] >= 2700 and c["end_ms"] <= 4000 and "pausa" in c["reason"] for c in cuts)
    # início com silêncio e fim com sobra também saem
    assert cuts[0]["start_ms"] == 0 and cuts[-1]["end_ms"] == 5000


def test_repeat_with_punctuation_is_kept():
    words = [_w("encantado,", 0, 500), _w("encantado", 600, 1100), _w("nem", 1120, 1300)]
    assert not [c for c in find_cuts(words, 0, 1400) if "repeticao" in c["reason"]]


def test_soft_filler_only_when_dragged_and_isolated():
    normal = [_w("isso", 0, 300), _w("é", 320, 420), _w("bom", 440, 700)]
    assert not [c for c in find_cuts(normal, 0, 800) if "vicio" in c["reason"]]
    dragged = [_w("isso", 0, 300), _w("é", 600, 1200), _w("bom", 1500, 1800)]
    assert [c for c in find_cuts(dragged, 0, 1900) if "vicio:é" in c["reason"]]


def test_silence_runs_relative_threshold():
    energy = [-20.0] * 30 + [-60.0] * 8 + [-20.0] * 30
    runs = silence_runs(energy, 0, 6800)
    assert runs == [(3000, 3800)]


# ── zoom ──────────────────────────────────────────────────────────────────────
def test_zoom_punch_in_alternates_and_respects_spacing():
    keys, info = zoom_keyframes([2000, 2500, 5000, 9000], [], 12_000)
    sets = [k for k in keys if k["dur"] == 0]
    assert [k["t"] for k in sets] == [2000, 5000, 9000]  # 2500 ficou perto demais da troca anterior
    assert [k["scale"] for k in sets] == [1.08, 1.0, 1.08]
    assert info == {"punch_ins": 3, "emphasis": 0}


def test_zoom_emphasis_on_loudest_word():
    words = [{"text": f"palavra{i}", "start_ms": i * 700, "end_ms": i * 700 + 500, "db": -30.0} for i in range(20)]
    words[10]["db"] = -20.0
    keys, info = zoom_keyframes([], words, 15_000)
    assert info["emphasis"] == 1 and keys[0]["t"] == 7000 - 150 and keys[0]["scale"] > 1.0


# ── cor / áudio ───────────────────────────────────────────────────────────────
def test_color_filter_is_gentle():
    f, info = color_filter({"YAVG": 60.0, "SATAVG": 20.0, "YLOW": 30.0, "YHIGH": 150.0}, "warm")
    assert info["brightness"] == 0.06 and info["saturation"] == 1.15 and "colorbalance" in f
    f, info = color_filter({"YAVG": 115.0, "SATAVG": 50.0, "YLOW": 16.0, "YHIGH": 235.0})
    assert info["brightness"] == 0 and info["saturation"] == 1.0


def test_music_graph_runs_in_ffmpeg():
    graph = music_graph("light", -20.0, 2.0) + ";[mix]anull[o]"
    cmd = ["ffmpeg", "-hide_banner", "-loglevel", "error",
           "-f", "lavfi", "-i", "sine=frequency=220:duration=2", "-f", "lavfi", "-i", "sine=frequency=440:duration=5",
           "-filter_complex", graph, "-map", "[o]", "-f", "null", "-"]
    assert subprocess.run(cmd, capture_output=True, text=True).returncode == 0
    assert "afftdn" in voice_chain("light") and "afftdn" not in voice_chain("off")


# ── zonas seguras / rosto ─────────────────────────────────────────────────────
def test_safe_zone_report_flags_right_buttons_and_bottom():
    layout = {"title": [80, 300, 1000, 450],
              "groups": [{"i": 0, "text": "ok", "box": [200, 1320, 880, 1480]},
                         {"i": 1, "text": "larga", "box": [90, 1320, 990, 1480]},
                         {"i": 2, "text": "baixa", "box": [200, 1500, 880, 1600]}]}
    rep = safe_zone_report(layout)
    zones = {(v["element"], v["zone"]) for v in rep["violations"]}
    assert zones == {("legenda #1", "botoes_direita"), ("legenda #2", "rodape")}


def test_face_overlap_with_caption():
    framing = {"layout": "full", "shots": [{"start_ms": 0, "end_ms": 5000, "mode": "face", "cx": 0.5,
                                            "cy": 0.72, "fh": 0.2}]}
    layout = {"title": None, "groups": [{"i": 0, "text": "x", "box": [200, 1320, 880, 1480]}]}
    assert face_text_overlap(framing, layout)["ok"] is False
    framing["shots"][0]["cy"] = 0.35
    assert face_text_overlap(framing, layout)["ok"] is True


def test_place_overlays_avoids_source_text():
    from studio.finish import place_overlays

    clean = [0.0] * 960
    assert place_overlays(clean, 1310) | {} == place_overlays(clean, 1310)
    p = place_overlays(clean, 1310)
    assert not p["hide_title"] and p["caption_top"] == 1310 and not p["moved_caption"]
    slide = [0.4] * 960
    for y in range(1010 // 2, 1200 // 2):  # faixa livre no meio do slide
        slide[y] = 0.0
    p = place_overlays(slide, 1310)
    assert p["hide_title"] and p["caption_top"] == 1010 and p["text_heavy"]


def test_bright_slide_is_not_darkened():
    _, info = color_filter({"YAVG": 195.0, "SATAVG": 1.0, "YLOW": 124.0, "YHIGH": 235.0})
    assert info["brightness"] == 0 and info["contrast"] == 1.03


def test_full_slide_shrinks_video_instead_of_covering_text():
    from studio.finish import place_overlays

    p = place_overlays([0.4] * 960, 1310)
    assert p["shrink_video"] and p["caption_top"] == 1310 and p["video_box"]["top"] + p["video_box"]["height"] <= 1310


def test_burned_caption_band_detection():
    from studio.finish import burned_caption_band, cover_caption_top

    presence = [0.0] * 960
    for y in range(626, 652):  # 1252–1302 px (legenda gravada do vídeo "fiscal")
        presence[y] = 0.5
    band = burned_caption_band(presence)
    assert band == (1222, 1334)
    assert 230 <= cover_caption_top(band) <= 1330
    slide = list(presence)
    for y in range(390, 420):  # segunda faixa de texto = slide, não legenda
        slide[y] = 0.5
    assert burned_caption_band(slide) is None


def test_keyword_avoids_face():
    from studio.finish import face_box_at, keyword_top

    framing = {"layout": "full", "shots": [{"start_ms": 0, "end_ms": 5000, "mode": "face", "cx": 0.5,
                                            "cy": 0.3, "fh": 0.15}]}
    face = face_box_at(framing, 1000)
    top = keyword_top(face, 1310)
    assert top >= face[1] and top + 220 <= 1310
    assert keyword_top(None, 1310) == 300
