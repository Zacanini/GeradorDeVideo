import subprocess

from studio.framing import build_filter, plan_shots


def _face(cx, h=0.3):
    return {"cx": cx, "cy": 0.4, "h": h}


def test_plan_shots_face_vs_blur_and_merge():
    samples = []
    for t in range(0, 10_000, 200):
        if t < 4_000:
            face = _face(0.40)          # apresentador
        elif t < 7_000:
            face = None                 # drone
        else:
            face = _face(0.42)          # apresentador de novo, quase no mesmo lugar
        samples.append({"t_ms": t, "face": face})
    shots = plan_shots([4_000, 7_000], samples, 10_000)
    assert [s["mode"] for s in shots] == ["face", "blur", "face"]
    assert shots[1]["start_ms"] == 4_000 and shots[1]["end_ms"] == 7_000


def test_dissolve_without_scene_cut_still_splits_on_face_presence():
    # nenhum corte detectado (transição suave), mas o rosto some entre 4 s e 7 s
    samples = [{"t_ms": t, "face": _face(0.5) if (t < 4_000 or t >= 7_000) else None}
               for t in range(0, 10_000, 200)]
    shots = plan_shots([], samples, 10_000)
    assert [s["mode"] for s in shots] == ["face", "blur", "face"]
    assert abs(shots[1]["start_ms"] - 4_000) <= 400 and abs(shots[1]["end_ms"] - 7_000) <= 400


def test_presence_change_snaps_to_nearby_scene_cut():
    samples = [{"t_ms": t, "face": _face(0.5) if t < 4_000 else None} for t in range(0, 8_000, 200)]
    shots = plan_shots([3_870], samples, 8_000)
    assert [s["mode"] for s in shots] == ["face", "blur"] and shots[1]["start_ms"] == 3_870


def test_tiny_leading_shot_is_absorbed():
    samples = [{"t_ms": t, "face": _face(0.5)} for t in range(0, 5_000, 200)]
    shots = plan_shots([200], samples, 5_000)
    assert len(shots) == 1 and shots[0]["start_ms"] == 0 and shots[0]["mode"] == "face"


def test_tiny_faces_and_short_shots_stay_blur():
    tiny = [{"t_ms": t, "face": _face(0.5, h=0.03)} for t in range(0, 3_000, 200)]
    assert plan_shots([], tiny, 3_000)[0]["mode"] == "blur"
    short = [{"t_ms": t, "face": _face(0.5)} for t in range(0, 400, 200)]
    assert plan_shots([], short, 400)[0]["mode"] == "blur"


def test_adjacent_face_shots_far_apart_are_kept_separate():
    samples = [{"t_ms": t, "face": _face(0.2 if t < 2_000 else 0.8)} for t in range(0, 4_000, 200)]
    shots = plan_shots([2_000], samples, 4_000)
    assert len(shots) == 2 and shots[0]["cx"] == 0.2 and shots[1]["cx"] == 0.8


def test_build_filter_runs_in_ffmpeg():
    framing = {"source_size": [640, 360], "layout": "panel-4x5",
               "shots": [{"start_ms": 0, "end_ms": 500, "mode": "face", "cx": 0.7},
                         {"start_ms": 500, "end_ms": 1000, "mode": "blur", "cx": 0.5}]}
    graph = build_filter(framing, 1080, 1920, 30)
    cmd = ["ffmpeg", "-hide_banner", "-loglevel", "error", "-f", "lavfi", "-i", "testsrc2=s=640x360:r=30:d=1",
           "-filter_complex", graph, "-map", "[v]", "-f", "null", "-"]
    assert subprocess.run(cmd, capture_output=True, text=True).returncode == 0


def test_build_filter_without_faces_is_plain_blur_fill():
    assert "crop=" not in build_filter(None, 1080, 1920, 30).split("[bf]")[-1]
