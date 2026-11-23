import pytest
from pydantic import ValidationError

from studio.contracts import Script, Visual
from studio.images import license_ok, tidy_author
from studio.longform import FPS, chapters_text, segments


def _script(kinds: list[str]) -> Script:
    scenes = []
    for i, k in enumerate(kinds):
        v = {"kind": k, "heading": f"Cap {i}"} if k == "chapter" else {"kind": k, "text": "x"}
        scenes.append({"id": f"s{i}", "narration": "texto", "visual": v})
    return Script(project="t", title="T", format="wide", scenes=scenes)


def test_segments_split_on_chapters_with_whole_frames():
    script = _script(["title", "kinetic", "chapter", "kinetic", "chapter", "kinetic"])
    durs = [3017, 2011, 2500, 4999, 2700, 3333]
    timeline, cur = [], 0
    for sc, d in zip(script.scenes, durs):
        timeline.append({"id": sc.id, "start_ms": cur, "dur_ms": d})
        cur += d
    segs = segments(script, timeline)
    assert [s["chapter"] and s["chapter"]["n"] for s in segs] == [None, 1, 2]
    assert [s["ids"] for s in segs] == [["s0", "s1"], ["s2", "s3"], ["s4", "s5"]]
    # segmentos encostam quadro a quadro e somam o vídeo inteiro (sem deriva de áudio)
    assert sum(s["frames"] for s in segs) == round(cur * FPS / 1000)
    for a, b in zip(segs, segs[1:]):
        assert a["f0"] + a["frames"] == b["f0"]


def test_chapters_text_youtube_format():
    segs = [{"chapter": None, "start_ms": 0}, {"chapter": {"n": 1, "title": "Um *império*"}, "start_ms": 22_200},
            {"chapter": {"n": 2, "title": "Fim"}, "start_ms": 3_725_000}]
    assert chapters_text(segs).splitlines() == ["00:00 Abertura", "00:22 Um império", "1:02:05 Fim"]
    # abertura curta (< 10 s) não vira capítulo: o 1º capítulo assume o 00:00
    segs[1]["start_ms"] = 4000
    assert chapters_text(segs).splitlines()[0] == "00:00 Um império"


def test_visual_validation():
    with pytest.raises(ValidationError):
        Visual(kind="chart", items=["a", "b"], values=[1])
    with pytest.raises(ValidationError):
        Visual(kind="timeline", items=["a"], dates=[])
    with pytest.raises(ValidationError):
        Visual(kind="map", file="x.png", points=[{"label": "Roma", "lat": 41.9, "lon": 12.5}])  # sem bbox
    Visual(kind="map", file="x.png", bbox=(-10, 20, 50, 60), points=[{"label": "Roma", "lat": 41.9, "lon": 12.5}])


def test_map_points_from_latlon():
    from studio.brief import map_points

    v = Visual(kind="map", file="x.png", bbox=(-10, 20, 50, 60),
               points=[{"label": "a", "lat": 40, "lon": 20}, {"label": "b", "x": 0.1, "y": 0.9}])
    assert map_points(v) == [{"label": "a", "x": 0.5, "y": 0.5}, {"label": "b", "x": 0.1, "y": 0.9}]


def test_vertical_rejects_wide_kinds(tmp_path, monkeypatch):
    from studio import brief
    from studio.project import StudioError

    script = _script(["title", "chapter"]).model_copy(update={"format": "vertical"})

    class P:
        def path(self, *parts):
            p = tmp_path / "script.json"
            p.write_text(script.model_dump_json(), encoding="utf-8")
            return p

    with pytest.raises(StudioError, match="formato wide"):
        brief.load_script(P())


@pytest.mark.parametrize("short,ok", [
    ("Public domain", True), ("CC0", True), ("CC BY 4.0", True), ("CC BY-SA 3.0", True), ("PD-old-100", True),
    ("CC BY-NC 2.0", False), ("CC BY-ND 4.0", False), ("Fair use", False), ("", False),
])
def test_license_filter(short, ok):
    assert license_ok(short) is ok


def test_tidy_author_strips_wiki_signature():
    assert tidy_author("Coldeel ( talk ) 23:07, 26 March 2009 (UTC)") == "Coldeel"
    assert tidy_author("  Thomas   Cole ") == "Thomas Cole"


def test_sfx_events_follow_scenes():
    from studio.sfx import events

    script = Script(project="t", title="T", format="wide", scenes=[
        {"id": "a", "narration": "x", "visual": {"kind": "title", "heading": "T"}},
        {"id": "b", "narration": "", "visual": {"kind": "chapter", "heading": "C"}},
        {"id": "c", "narration": "x", "visual": {"kind": "image", "file": "f.jpg", "images": ["g.jpg"]}},
        {"id": "d", "narration": "x", "visual": {"kind": "stat", "value": 5}},
    ])
    tl = [{"id": "a", "start_ms": 0, "dur_ms": 4000}, {"id": "b", "start_ms": 4000, "dur_ms": 2700},
          {"id": "c", "start_ms": 6700, "dur_ms": 6000}, {"id": "d", "start_ms": 12700, "dur_ms": 3000}]
    ev = events(script, tl, [])
    assert (150, "boom") in ev                                   # abertura
    assert (3450, "riser") in ev and (4450, "boom") in ev        # capítulo
    assert (6200, "whoosh") in ev and (9350, "swish") in ev      # foto + 2º plano no meio da fala
    assert (12700, "swish") in ev and (13650, "hit") in ev       # número: com o boneco, impacto no pouso
    plain = events(script.model_copy(update={"guide": False}), tl, [])
    assert (12900, "hit") in plain                               # sem boneco: logo no começo
    assert ev == sorted(ev)


def test_sfx_mix_runs_in_ffmpeg(tmp_path):
    from studio.media import run_ffmpeg
    from studio.sfx import mix

    voice = tmp_path / "v.wav"
    run_ffmpeg(["-f", "lavfi", "-i", "sine=f=220:d=3", "-ar", "48000", str(voice)], tmp_path / "log")
    info = mix(voice, [(0, "boom"), (500, "tick"), (900, "tick"), (1200, "whoosh")], -16, tmp_path / "o.wav",
               tmp_path / "log")
    assert info["events"] == 4 and info["by_kind"]["tick"] == 2
    assert (tmp_path / "o.wav").stat().st_size > 48000 * 2 * 2


def test_finale_only_in_last_segment_with_local_times():
    from studio.longform import segment_data, segments

    script = Script(project="t", title="T", format="wide", guide=False, scenes=[
        {"id": "a", "narration": "Abertura curta.", "visual": {"kind": "title", "heading": "T"}},
        {"id": "b", "narration": "", "visual": {"kind": "chapter", "heading": "C"}},
        {"id": "c", "narration": "E assim Roma caiu de vez.", "visual": {"kind": "kinetic", "text": "fim"}},
    ])
    tl = [{"id": "a", "start_ms": 0, "dur_ms": 3000}, {"id": "b", "start_ms": 3000, "dur_ms": 2000},
          {"id": "c", "start_ms": 5000, "dur_ms": 3000}]
    words = [{"text": w, "start_ms": 5100 + i * 300, "end_ms": 5350 + i * 300} for i, w in enumerate("E assim Roma caiu de vez.".split())]
    segs = segments(script, tl)
    fin = [{"text": w["text"], "s": w["start_ms"] / 1000, "e": w["end_ms"] / 1000, "hl": False} for w in words]
    speech = {"finale": fin, "last_seg": segs[-1]["index"]}
    datas = [segment_data(None, script, s, tl, words, None, {}, 8000, speech) for s in segs]
    assert all(not d["finale"] for d in datas[:-1])
    last = datas[-1]
    assert last["finale"][0]["s"] == round(5.1 - segs[-1]["f0"] / 30, 3)


def test_pacing_flags_long_holds_and_counts_visuals():
    from studio.longform import pacing

    script = Script(project="t", title="T", format="wide", scenes=[
        {"id": "a", "narration": "x", "visual": {"kind": "title", "heading": "T"}},
        {"id": "b", "narration": "x", "visual": {"kind": "image", "file": "f.jpg", "images": ["g.jpg", "h.jpg"]}},
        {"id": "c", "narration": "", "visual": {"kind": "chapter", "heading": "C"}},
    ])
    tl = [{"id": "a", "start_ms": 0, "dur_ms": 9000}, {"id": "b", "start_ms": 9000, "dur_ms": 9000},
          {"id": "c", "start_ms": 18000, "dur_ms": 12000}]
    p = pacing(script, tl)
    assert p["visuals_per_min"] == 10.0                      # 1 + 3 + 1 visuais em 30 s
    assert [h["scene"] for h in p["long_holds"]] == ["a"]    # foto troca a cada 3 s; capítulo não conta


def test_look_cinema_and_image_labels():
    s = Script(project="t", title="T", format="wide", look="cinema", scenes=[
        {"id": "a", "narration": "César e Cleópatra.", "visual": {"kind": "image", "file": "f.jpg",
         "points": [{"label": "Júlio César", "x": 0.3, "y": 0.4}]}}])
    assert s.look == "cinema" and s.scenes[0].visual.points[0].label == "Júlio César"


def test_shots_cut_on_spoken_word_and_say_times():
    from studio.brief import say_times, shot_times, word_cue

    s = Script(project="t", title="T", format="wide", scenes=[
        {"id": "a", "narration": "O bebê cresceu para explicar a Lua e a luz.",
         "visual": {"kind": "image", "shots": [{"file": "a.jpg"}, {"file": "b.jpg", "at": "Lua"}, {"file": "c.jpg", "at": "luz"}]},
         "say": [{"at": "bebê", "text": "o *bebê*"}]}])
    assert s.scenes[0].visual.file == "a.jpg"
    words = [{"text": w, "start_ms": 1000 + i * 400, "end_ms": 1300 + i * 400}
             for i, w in enumerate("O bebê cresceu para explicar a Lua e a luz.".split())]
    t = {"start_ms": 1000, "dur_ms": 5000}
    assert word_cue(words, 1000, 6000, "Lua") == 3.4            # palavra curta também vale
    st = shot_times(s.scenes[0].visual, t, words)
    assert [a for a, _ in st] == [1.0, round(3.4 - 0.25, 4), round(4.6 - 0.25, 4)]
    assert round(sum(d for _, d in st), 3) == 5.0
    assert say_times(s.scenes[0], t, words) == [1.4]
