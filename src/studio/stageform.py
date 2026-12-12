"""Formato stage: só o boneco apresentador num palco escuro (template stage-v1).

Serve para testar e afinar as animações do boneco (`templates/hyperframes/shared/guide.js`) e, depois, para
vídeos de fala do apresentador. Cada cena pode ter `guide` (lista de ações sincronizadas por palavra).
"""

from __future__ import annotations

import json
import shutil
import subprocess
import time
from pathlib import Path
from types import SimpleNamespace

from studio.contracts import Script
from studio.hashing import sha256_file, sha256_json
from studio.media import ffprobe_json, run_ffmpeg, tool_version
from studio.project import (Project, StudioError, cache_key, file_hash, record_step, step_is_fresh,
                            write_json)
from studio.render import TEMPLATES, hyperframes_render, prepare_composition

TEMPLATE = "stage-v1"
W, H = 1080, 1920
FPS = 30
TO = {"top": [540, 330], "center": [540, 700], "left": [270, 640], "right": [810, 640]}
PLACE = {"left": 300, "center": 540, "right": 780}


def resolve_beats(sc, t: dict, words: list[dict]) -> list[dict]:
    """Ações do boneco de uma cena -> instantes absolutos (palavra `at` falada, ou início + offset)."""
    from studio.brief import item_cues, word_cue

    s0, out = t["start_ms"] / 1000, []
    for b in sc.guide:
        at = (word_cue(words, t["start_ms"], t["start_ms"] + t["dur_ms"], b.at)
              or item_cues(words, t["start_ms"], t["start_ms"] + t["dur_ms"], [b.at])[0]) if b.at and words else None
        t0 = (at - 0.15) if at is not None else s0 + b.offset_s
        out.append({"t": round(max(0.0, t0), 3), "act": b.act, "hold": b.hold, "prop": b.prop, "show": b.show,
                    "to": TO[b.to], "place": PLACE.get(b.place), "point_to": b.point_to, "spot": b.spot,
                    "sound": b.sound})
    from studio.retention import reaction_beats

    return out + reaction_beats(sc, t, words)   # finta sem ação própria: o boneco se assusta no carimbo


def stage_data(project: Project, script: Script, timeline: list[dict], words: list[dict]) -> dict:
    from studio.captions import STYLE_GROUPING, group_words
    from studio.mapform import script_spelling, speech_data

    scenes = []
    for sc, t in zip(script.scenes, timeline):
        s0, dur = t["start_ms"] / 1000, t["dur_ms"] / 1000
        scenes.append({"id": sc.id, "start": round(s0, 4), "dur": dur, "heading": sc.visual.heading,
                       "beats": resolve_beats(sc, t, words)})
    shown = script_spelling(script, timeline, words) if words else []

    groups = group_words(shown, *STYLE_GROUPING[script.caption_style]) if shown and script.caption_style != "none" else []
    total = timeline[-1]["start_ms"] + timeline[-1]["dur_ms"]
    return {"duration": total / 1000, "title": script.title, "groups": groups,
            **speech_data(project, script, timeline, words), "scenes": scenes}


def _write(comp: Path, data: dict) -> None:
    index = comp / "index.html"
    index.write_text(index.read_text(encoding="utf-8").replace("__DURATION__", f"{data['duration']:.3f}"),
                     encoding="utf-8")
    (comp / "video-data.js").write_text("window.__VIDEO__ = " + json.dumps(data, ensure_ascii=False) + ";\n",
                                        encoding="utf-8")


def storyboard_stage(project: Project, script: Script, timeline: list[dict], words: list[dict], timing: str) -> dict:
    """Um quadro no meio de cada ação (não por cena): é o que interessa para julgar a animação."""
    from studio.brief import SEEK_JS
    from studio.finish import _chrome
    from studio.longform import grid

    comp = prepare_composition(TEMPLATE, project.scratch("storyboard", "composition"))
    data = stage_data(project, script, timeline, words)
    _write(comp, data)
    index = comp / "index.html"
    index.write_text(index.read_text(encoding="utf-8").replace("</body>", SEEK_JS + "</body>"), encoding="utf-8")
    sdir = project.scratch("storyboard", "shots")
    shutil.rmtree(sdir, ignore_errors=True)
    sdir.mkdir(parents=True)
    times = [b["t"] + min(0.7, b["hold"] * 0.5) for s in data["scenes"] for b in s["beats"]] or \
            [s["start"] + s["dur"] / 2 for s in data["scenes"]]
    shots = []
    for i, at in enumerate(times):
        out = sdir / f"s{i:02d}.png"
        cmd = [_chrome(), "--headless", "--no-sandbox", "--disable-gpu", "--hide-scrollbars",
               f"--window-size={W},{H}", "--virtual-time-budget=3000", f"--screenshot={out}",
               index.as_uri() + f"#t={at:.2f}"]
        subprocess.run(cmd, capture_output=True, timeout=120, check=False)
        if out.exists():
            shots.append(out)
    if not shots:
        raise StudioError("storyboard: nenhum quadro gerado")
    out = project.path("previews", "storyboard.png")
    grid(shots, out, project.log_path("storyboard"), (270, 480), 6)
    return {"project": project.slug, "storyboard": project.rel(out), "timing": timing, "frames": len(shots),
            "duration_s": round(data["duration"], 1)}


def produce_stage(project: Project, script: Script, nar: dict, quality: str, workers: int, force: bool) -> dict:
    from studio.brief import credits_text
    from studio.draft import _contact_sheet, _loudness, build_audio
    from studio.finish import WORKSPACE

    slug = project.slug
    narration = project.path("analysis", "narration.wav")
    template_hash = sha256_json({str(p.relative_to(TEMPLATES)): sha256_file(p) for d in (TEMPLATE, "shared")
                                 for p in sorted((TEMPLATES / d).rglob("*")) if p.is_file()})
    inputs = {project.rel(narration): file_hash(narration),
              "plan/script.json": file_hash(project.path("plan", "script.json")),
              **({script.music: sha256_file(WORKSPACE / script.music)} if script.music else {})}
    from studio import sfx

    params = {"template": TEMPLATE, "template_hash": template_hash, "quality": quality, "v": 1,
              "code": sha256_file(Path(__file__)), "sfx": sha256_file(Path(sfx.__file__)) if script.guide_sfx else None}
    tools = {"ffmpeg": tool_version("ffmpeg"), "hyperframes": __import__("os").environ.get("HYPERFRAMES_VERSION", "?")}
    key = cache_key(inputs, params, tools)
    out = project.path("output", f"{slug}.mp4")
    if not force and step_is_fresh(project, "produce", key):
        qc = json.loads(project.path("qc.json").read_text(encoding="utf-8"))
        return {"project": slug, "cached": True, "output": project.rel(out), "qc_ok": qc["ok"]}
    log = project.log_path("produce")
    log.unlink(missing_ok=True)
    with record_step(project, "produce", key, inputs, params, tools) as ctx:
        t0 = time.monotonic()
        comp = prepare_composition(TEMPLATE, project.scratch("produce", "composition"))
        data = stage_data(project, script, nar["scenes"], nar["words"])
        _write(comp, data)
        mix = SimpleNamespace(audio_cleanup="off", music_duck="leve", music=script.music, music_db=script.music_db,
                              loudness_target_lufs=script.loudness_target_lufs, true_peak_dbtp=script.true_peak_dbtp)
        voice, sfx_info = narration, None
        if script.guide_sfx:   # palco: só os sons do boneco
            evs = sfx.merge([], sfx.guide_events(comp, log, (W, H)), script.sfx_db, script.guide_sfx_db)
            if evs:
                voice = project.scratch("produce", "voice_sfx.wav")
                sfx_info = sfx.mix(narration, evs, script.sfx_db, voice, log)
        audio = project.scratch("produce", "audio.m4a")
        audio_info = build_audio(mix, voice, 0, nar["duration_ms"], audio, log)
        silent = project.scratch("produce", "video.mp4")
        silent.unlink(missing_ok=True)
        t_render = hyperframes_render(comp, silent, log, quality, workers, fps=str(FPS))
        run_ffmpeg(["-i", str(silent), "-i", str(audio), "-map", "0:v:0", "-map", "1:a:0", "-c:v", "copy",
                    "-c:a", "copy", "-shortest", "-movflags", "+faststart", str(out)], log)
        credits = project.path("output", "creditos.txt")
        credits.write_text(credits_text(script), encoding="utf-8")
        probe = ffprobe_json(out)
        v = next((s for s in probe["streams"] if s.get("codec_type") == "video"), {})
        got_ms = round(float(probe["format"]["duration"]) * 1000)
        loud = _loudness(out, log)
        checks = {
            "resolution_1080x1920": (int(v.get("width", 0)), int(v.get("height", 0))) == (W, H),
            "duration_matches_narration": abs(got_ms - nar["duration_ms"]) <= 200,
            "video_h264_yuv420p": v.get("codec_name") == "h264" and v.get("pix_fmt") == "yuv420p",
            "loudness_near_target": abs(loud["integrated_lufs"] - script.loudness_target_lufs) <= 1.5,
        }
        contact = project.path("output", f"{slug}_contact.png")
        _contact_sheet(out, contact, got_ms, log, project.scratch("produce"))
        qc = {"project": slug, "ok": all(checks.values()), "checks": checks, "duration_ms": got_ms, "loudness": loud,
              "audio": audio_info, "sfx": sfx_info, "render_seconds": round(t_render, 1), "total_seconds": round(time.monotonic() - t0, 1),
              "contact_sheet": project.rel(contact), "size_mb": round(out.stat().st_size / 1024**2, 2)}
        write_json(project.path("qc.json"), qc)
        ctx["outputs"] = [project.rel(out), project.rel(contact)]
        ctx["notes"] = f"dur={got_ms / 1000:.1f}s render={t_render:.0f}s qc={'OK' if qc['ok'] else 'FALHOU'}"
    return {"project": slug, "cached": False, "output": project.rel(out), "qc_ok": qc["ok"],
            "failed_checks": [k for k, ok in checks.items() if not ok], "notes": ctx["notes"]}
