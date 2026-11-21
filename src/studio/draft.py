"""`studio draft`: renderiza os clips do edit_plan (FFmpeg enquadra + HyperFrames compõe) e roda QC."""

from __future__ import annotations

import html
import json
import os
import re
import shutil
import time
from pathlib import Path

from studio.captions import STYLE_GROUPING, clip_bounds, group_words, load_plan, write_srt
from studio.contracts import Clip, EditPlan, MediaInfo
from studio.framing import analyze, build_filter
from studio.hashing import sha256_file, sha256_json
from studio.ingest import _parse_ebur128, source_hash
from studio.media import ffprobe_json, run_ffmpeg, tool_version
from studio.project import (WORKSPACE, Project, StudioError, cache_key, file_hash, read_model, record_step,
                            step_is_fresh, write_json)
from studio.render import TEMPLATES, hyperframes_render, prepare_composition

TEMPLATE = "short-v1"
W, H, FPS = 1080, 1920, 30


def _title_html(title: str) -> str:
    """Escapa HTML; *palavra* vira destaque em amarelo."""
    return re.sub(r"\*(.+?)\*", r"<b>\1</b>", html.escape(title))


def ensure_framing(project: Project, plan: EditPlan, clip: Clip, log: Path, force: bool = False) -> dict | None:
    """framing.json do clip (só em face-auto). Reaproveita se o trecho não mudou; edições manuais são mantidas."""
    if plan.framing != "face-auto":
        return None
    start, end = clip_bounds(plan, clip)
    path = project.path("plan", "clips", clip.id, "framing.json")
    if path.exists() and not force:
        cur = json.loads(path.read_text(encoding="utf-8"))
        if cur.get("clip_start_source_ms") == start and cur.get("duration_ms") == end - start:
            return cur
    info = read_model(project.path("analysis", "media.json"), MediaInfo)
    if not info.video:
        raise StudioError("sem trilha de vídeo para enquadrar")
    v = info.video[0]
    data = analyze(project.source_path(), start, end - start, v.width, v.height, log)
    write_json(path, data)
    return data


def build_assets(project: Project, plan: EditPlan, clip: Clip, comp: Path, log: Path,
                 framing: dict | None = None) -> int:
    src = project.source_path()
    start, end = clip_bounds(plan, clip)
    dur_s = (end - start) / 1000
    assets = comp / "assets"
    assets.mkdir(parents=True, exist_ok=True)
    run_ffmpeg(["-ss", f"{start / 1000:.3f}", "-t", f"{dur_s:.3f}", "-i", str(src),
                "-filter_complex", build_filter(framing, W, H, FPS), "-map", "[v]", "-an",
                "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-g", str(FPS),
                str(assets / "base.mp4")], log)
    fade_out = max(0.0, dur_s - 0.15)
    target = f"I={plan.loudness_target_lufs}:TP={plan.true_peak_dbtp}:LRA=11"
    m = _loudnorm_measure(src, start, dur_s, target, log)
    # 2ª passada linear com as medidas do próprio trecho: acerta o alvo mesmo em cortes curtos
    norm = (f"loudnorm={target}:measured_I={m['input_i']}:measured_TP={m['input_tp']}"
            f":measured_LRA={m['input_lra']}:measured_thresh={m['input_thresh']}"
            f":offset={m['target_offset']}:linear=true")
    run_ffmpeg(["-ss", f"{start / 1000:.3f}", "-t", f"{dur_s:.3f}", "-i", str(src), "-vn",
                "-af", f"{norm},afade=t=in:d=0.08,afade=t=out:st={fade_out:.3f}:d=0.15",
                "-ar", "48000", "-ac", "2", "-c:a", "aac", "-b:a", "192k", str(assets / "audio.m4a")], log)
    return end - start


def _loudnorm_measure(src: Path, start: int, dur_s: float, target: str, log: Path) -> dict:
    """1ª passada do loudnorm: mede o trecho e devolve o JSON que o FFmpeg imprime no stderr (log)."""
    before = log.stat().st_size if log.exists() else 0
    run_ffmpeg(["-ss", f"{start / 1000:.3f}", "-t", f"{dur_s:.3f}", "-i", str(src), "-vn",
                "-af", f"loudnorm={target}:print_format=json", "-f", "null", "-"], log)
    with log.open("rb") as fh:
        fh.seek(before)
        text = fh.read().decode("utf-8", errors="replace")
    found = re.findall(r"\{[^{}]*\"input_i\"[^{}]*\}", text)
    if not found:
        raise StudioError("loudnorm: medição não encontrada no log")
    data = json.loads(found[-1])
    if data["input_i"] in ("-inf", "inf"):
        raise StudioError("loudnorm: trecho sem áudio mensurável")
    return data


BRANDS = WORKSPACE / "brands"
BRAND_KEYS = {"accent", "accent_ink", "ink", "panel", "font"}


def load_brand(name: str | None) -> dict:
    if not name:
        return {}
    path = BRANDS / f"{name}.json"
    if not path.exists():
        raise StudioError(f"marca não encontrada: brands/{name}.json")
    data = json.loads(path.read_text(encoding="utf-8"))
    return {k: v for k, v in data.items() if k in BRAND_KEYS and isinstance(v, str)}


def styled_groups(cap: Path, style: str) -> list[dict]:
    """Reagrupa as palavras da legenda conforme o estilo (karaoke usa blocos menores, minimal maiores)."""
    groups = json.loads(cap.read_text(encoding="utf-8"))["groups"]
    if style == "word-highlight":
        return groups
    words = [w for g in groups for w in g["words"]]
    return group_words(words, *STYLE_GROUPING[style])


def write_composition(comp: Path, clip: Clip, duration_ms: int, groups: list[dict],
                      style: str = "word-highlight", brand: dict | None = None) -> None:
    index = comp / "index.html"
    text = index.read_text(encoding="utf-8")
    text = text.replace("__DURATION__", f"{duration_ms / 1000:.3f}").replace("__TITLE__", _title_html(clip.title))
    index.write_text(text, encoding="utf-8")
    data = {"title": clip.title, "duration": duration_ms / 1000, "groups": groups, "style": style,
            "brand": brand or {}}
    (comp / "clip-data.js").write_text("window.__CLIP__ = " + json.dumps(data, ensure_ascii=False) + ";\n",
                                       encoding="utf-8")


# ── QC ────────────────────────────────────────────────────────────────────────
def _black_segments(path: Path, log: Path) -> list[str]:
    tmp = log.with_name(log.stem + "_black.log")
    tmp.unlink(missing_ok=True)
    run_ffmpeg(["-i", str(path), "-vf", "blackdetect=d=0.4:pix_th=0.08", "-an", "-f", "null", "-"], tmp)
    return re.findall(r"black_start:\S+ black_end:\S+", tmp.read_text(encoding="utf-8", errors="replace"))


def _loudness(path: Path, log: Path) -> dict:
    tmp = log.with_name(log.stem + "_loud.log")
    tmp.unlink(missing_ok=True)
    run_ffmpeg(["-i", str(path), "-vn", "-af", "ebur128=peak=true:framelog=quiet", "-f", "null", "-"], tmp)
    return _parse_ebur128(tmp.read_text(encoding="utf-8", errors="replace"))


def _contact_sheet(path: Path, out: Path, duration_ms: int, log: Path, scratch: Path) -> None:
    frames = []
    for i, pct in enumerate((0.05, 0.25, 0.5, 0.75, 0.95)):
        f = scratch / f"snap_{i}.png"
        run_ffmpeg(["-ss", f"{duration_ms * pct / 1000:.3f}", "-i", str(path), "-frames:v", "1",
                    "-vf", "scale=324:576", str(f)], log)
        frames.append(f)
    args = []
    for f in frames:
        args += ["-i", str(f)]
    run_ffmpeg([*args, "-filter_complex", "".join(f"[{i}:v]" for i in range(5)) + "hstack=inputs=5",
                str(out)], log)


def qc_clip(project: Project, plan: EditPlan, clip: Clip, out: Path, duration_ms: int, log: Path,
            src_hash_before: str) -> dict:
    data = ffprobe_json(out)
    v = next((s for s in data["streams"] if s.get("codec_type") == "video"), {})
    a = next((s for s in data["streams"] if s.get("codec_type") == "audio"), None)
    got_ms = round(float(data["format"]["duration"]) * 1000)
    loud = _loudness(out, log) if a else {}
    black = _black_segments(out, log)
    src_hash_after = sha256_file(project.source_path())
    checks = {
        "resolution_1080x1920": (int(v.get("width", 0)), int(v.get("height", 0))) == (W, H),
        "duration_matches_plan": abs(got_ms - duration_ms) <= 200,
        "video_h264_yuv420p": v.get("codec_name") == "h264" and v.get("pix_fmt") == "yuv420p",
        "has_audio": a is not None,
        "loudness_near_target": bool(loud) and abs(loud["integrated_lufs"] - plan.loudness_target_lufs) <= 1.5,
        "true_peak_ok": bool(loud) and loud["true_peak_dbtp"] <= plan.true_peak_dbtp + 0.5,
        "no_black_segments": not black,
        "source_untouched": src_hash_after == src_hash_before,
        "length_15_to_90s": 15_000 <= got_ms <= 90_000,
    }
    return {"clip": clip.id, "ok": all(checks.values()), "checks": checks, "duration_ms": got_ms,
            "loudness": loud, "black_segments": black, "size_mb": round(out.stat().st_size / 1024**2, 2)}


def framing(slug: str, clip_id: str | None = None, force: bool = False) -> dict:
    """Calcula/mostra o enquadramento por cena (face-auto) sem renderizar."""
    project = Project(slug).require()
    plan = load_plan(project)
    if plan.framing != "face-auto":
        raise StudioError('edit_plan com framing="blur-fill": mude para "face-auto" para usar enquadramento por rosto')
    out = []
    for clip in [c for c in plan.clips if clip_id in (None, c.id)]:
        t0 = time.monotonic()
        data = ensure_framing(project, plan, clip, project.log_path(f"framing-{clip.id}"), force=force)
        out.append({"clip": clip.id, "seconds": round(time.monotonic() - t0, 1), "layout": data["layout"],
                    **data["summary"],
                    "shots": [f"{s['start_ms'] / 1000:.1f}-{s['end_ms'] / 1000:.1f}s {s['mode']}"
                              + (f" cx={s['cx']}" if s["mode"] == "face" else "") for s in data["shots"]]})
    return {"project": slug, "clips": out}


# ── comando ───────────────────────────────────────────────────────────────────
def draft(slug: str, clip_id: str | None = None, quality: str = "standard", workers: int = 4,
          force: bool = False) -> dict:
    project = Project(slug).require()
    job = project.job()
    plan = load_plan(project)
    clips = [c for c in plan.clips if clip_id in (None, c.id) and c.status != "rejected"]
    if not clips:
        raise StudioError("nenhum clip para renderizar")
    src = project.source_path()
    src_hash = source_hash(project, src)
    template_hash = sha256_json({p.name: sha256_file(p) for p in sorted((TEMPLATES / TEMPLATE).rglob("*"))
                                 if p.is_file()})
    tools = {"ffmpeg": tool_version("ffmpeg"), "hyperframes": os.environ.get("HYPERFRAMES_VERSION", "?")}
    results = []
    for clip in clips:
        cap = project.path("plan", "clips", clip.id, "captions.json")
        if not cap.exists():
            raise StudioError(f"legendas ausentes para {clip.id}: rode `studio captions {slug}`")
        out = project.path("output", f"{clip.id}.mp4")
        params = {"clip": clip.model_dump(exclude={"status", "rationale", "context_risk", "candidate_id"}),
                  "plan": plan.model_dump(exclude={"clips", "project"}), "quality": quality,
                  "template": TEMPLATE, "template_hash": template_hash,
                  "audio": "loudnorm-2pass", "brand_data": load_brand(plan.brand)}
        inputs = {project.rel(src): src_hash, project.rel(cap): file_hash(cap)}
        flog = project.log_path(f"framing-{clip.id}")
        framing = ensure_framing(project, plan, clip, flog)
        if framing is not None:
            fpath = project.path("plan", "clips", clip.id, "framing.json")
            inputs[project.rel(fpath)] = file_hash(fpath)
        key = cache_key(inputs, params, tools)
        step = f"draft:{clip.id}"
        if not force and step_is_fresh(project, step, key):
            qc = json.loads(project.path("plan", "clips", clip.id, "qc.json").read_text(encoding="utf-8"))
            results.append({"clip": clip.id, "cached": True, "output": project.rel(out), "qc_ok": qc["ok"]})
            continue

        log = project.log_path(f"draft-{clip.id}")
        log.unlink(missing_ok=True)
        with record_step(project, step, key, inputs, params, tools) as ctx:
            t0 = time.monotonic()
            comp = prepare_composition(TEMPLATE, project.scratch("clips", clip.id, "composition"))
            duration_ms = build_assets(project, plan, clip, comp, log, framing)
            t_assets = time.monotonic() - t0
            style = clip.caption_style or plan.caption_style
            groups = styled_groups(cap, style)
            write_composition(comp, clip, duration_ms, groups, style, load_brand(plan.brand))
            tmp_out = project.scratch("clips", clip.id, "render.mp4")
            tmp_out.unlink(missing_ok=True)
            t_render = hyperframes_render(comp, tmp_out, log, quality, workers, fps=str(FPS))
            shutil.move(tmp_out, out)
            write_srt(out.with_suffix(".srt"), groups)

            qc = qc_clip(project, plan, clip, out, duration_ms, log, src_hash)
            contact = project.path("output", f"{clip.id}_contact.png")
            _contact_sheet(out, contact, duration_ms, log, project.scratch("clips", clip.id))
            qc.update({"assets_seconds": round(t_assets, 1), "render_seconds": round(t_render, 1),
                       "realtime_factor": round(t_render / (duration_ms / 1000), 2),
                       "contact_sheet": project.rel(contact), "rights": job.rights})
            write_json(project.path("plan", "clips", clip.id, "qc.json"), qc)
            ctx["outputs"] = [project.rel(out), project.rel(out.with_suffix(".srt")), project.rel(contact)]
            ctx["notes"] = (f"dur={duration_ms / 1000:.1f}s assets={t_assets:.0f}s render={t_render:.0f}s "
                            f"qc={'OK' if qc['ok'] else 'FALHOU'}")
        if framing is not None:
            qc["framing"] = framing["summary"] | {"layout": framing["layout"]}
            write_json(project.path("plan", "clips", clip.id, "qc.json"), qc)
        results.append({"clip": clip.id, "cached": False, "output": project.rel(out), "qc_ok": qc["ok"],
                        "notes": ctx["notes"], "failed_checks": [k for k, ok in qc["checks"].items() if not ok]})

    summary = {"project": slug, "rights": job.rights, "clips": results,
               "all_ok": all(r["qc_ok"] for r in results)}
    if job.rights == "test-only":
        summary["warning"] = "rights=test-only: estas saídas NÃO podem ser publicadas"
    write_json(project.path("qc.json"), summary)
    return summary
