"""`studio draft`: renderiza os clips do edit_plan (FFmpeg enquadra + HyperFrames compõe) e roda QC.

Ordem por clip: emenda dos cortes internos (se houver `remove`) -> enquadramento (face-auto) -> cor ->
áudio (limpeza, trilha com ducking, loudnorm 2 passadas) -> legenda remapeada -> zoom -> B-roll ->
probe de layout (zonas seguras) -> render -> QC.
"""

from __future__ import annotations

import html
import json
import os
import re
import shutil
import statistics
import time
from pathlib import Path

from studio.candidates import audio_energy_db
from studio.captions import STYLE_GROUPING, clip_bounds, group_words, load_plan, write_srt
from studio.contracts import Clip, EditPlan, MediaInfo
from studio.finish import (broll_html, build_broll, color_filter, compare_video, face_text_overlap, licensed_file,
                           measure_color, music_graph, integrated_lufs, probe_layout, safe_zone_report,
                           source_clipping, voice_chain, word_energy, zoom_keyframes, text_stats, place_overlays,
                           TEXT_BUSY, burned_caption_band, cover_caption_top, blank_band, callouts_data,
                           clip_retention_data)
from studio.framing import analyze, build_filter
from studio.hashing import sha256_file, sha256_json
from studio.ingest import _parse_ebur128, source_hash
from studio.media import ffprobe_json, run_ffmpeg, tool_version
from studio.project import (WORKSPACE, Project, StudioError, cache_key, file_hash, read_model, record_step,
                            step_is_fresh, write_json)
from studio.render import TEMPLATES, hyperframes_render, prepare_composition
from studio.timeline import cut_points, keep_segments, map_time_forward, map_words, total_ms

TEMPLATE = "short-v1"
W, H, FPS = 1080, 1920, 30
TITLE_HOLD_S = 4.0  # vídeo vertical com rosto em tela cheia: título sai depois disso para não cobrir o rosto


def _title_html(title: str) -> str:
    """Escapa HTML; *palavra* vira destaque em amarelo."""
    return re.sub(r"\*(.+?)\*", r"<b>\1</b>", html.escape(title))


# ── linha do tempo (cortes internos) ─────────────────────────────────────────
def clip_timeline(plan: EditPlan, clip: Clip) -> tuple[int, int, list[tuple[int, int]]]:
    start, end = clip_bounds(plan, clip)
    keep = keep_segments(start, end, clip.remove) if clip.remove else [(start, end)]
    return start, end, keep


def prepare_source(project: Project, plan: EditPlan, clip: Clip, log: Path) -> tuple[Path, int, int]:
    """(arquivo, início ms, duração ms) que alimenta o resto do draft.

    Sem cortes: o próprio original. Com cortes: um intermediário emendado em /scratch (qualidade alta,
    áudio PCM com micro-fades de 12 ms em cada emenda para não estalar), reaproveitado se nada mudou.
    """
    src = project.source_path()
    start, end, keep = clip_timeline(plan, clip)
    if len(keep) == 1 and keep[0] == (start, end):
        return src, start, end - start
    joined = project.scratch("clips", clip.id, "joined.mkv")
    stamp = joined.with_suffix(".json")
    sig = sha256_json({"keep": keep, "src": src.stat().st_size, "v": 1})
    if joined.exists() and stamp.exists() and stamp.read_text() == sig:
        return joined, 0, total_ms(keep)
    parts = []
    for i, (a, b) in enumerate(keep):
        ra, rb = (a - start) / 1000, (b - start) / 1000
        fo = max(0.0, (b - a) / 1000 - 0.012)
        parts.append(f"[0:v]trim=start={ra:.3f}:end={rb:.3f},setpts=PTS-STARTPTS[v{i}];"
                     f"[0:a]atrim=start={ra:.3f}:end={rb:.3f},asetpts=PTS-STARTPTS,"
                     f"afade=t=in:d=0.012,afade=t=out:st={fo:.3f}:d=0.012[a{i}];")
    graph = "".join(parts) + "".join(f"[v{i}][a{i}]" for i in range(len(keep))) + \
        f"concat=n={len(keep)}:v=1:a=1[v][a]"
    joined.unlink(missing_ok=True)
    run_ffmpeg(["-ss", f"{start / 1000:.3f}", "-t", f"{(end - start) / 1000:.3f}", "-i", str(src),
                "-filter_complex", graph, "-map", "[v]", "-map", "[a]", "-c:v", "libx264", "-preset", "veryfast",
                "-crf", "14", "-g", str(FPS), "-c:a", "pcm_s16le", str(joined)], log)
    stamp.write_text(sig)
    return joined, 0, total_ms(keep)


def ensure_framing(project: Project, plan: EditPlan, clip: Clip, log: Path, force: bool = False) -> dict | None:
    """framing.json do clip (só em face-auto). Reaproveita se o trecho não mudou; edições manuais são mantidas."""
    if plan.framing != "face-auto":
        return None
    start, end, keep = clip_timeline(plan, clip)
    timeline = sha256_json(keep)[:16]
    path = project.path("plan", "clips", clip.id, "framing.json")
    if path.exists() and not force:
        cur = json.loads(path.read_text(encoding="utf-8"))
        if (cur.get("clip_start_source_ms") == start and cur.get("timeline", timeline) == timeline
                and cur.get("duration_ms") == total_ms(keep)):
            return cur
    info = read_model(project.path("analysis", "media.json"), MediaInfo)
    if not info.video:
        raise StudioError("sem trilha de vídeo para enquadrar")
    v = info.video[0]
    src, s0, dur = prepare_source(project, plan, clip, log)
    data = analyze(src, s0, dur, v.width, v.height, log)
    data["clip_start_source_ms"] = start
    data["timeline"] = timeline
    write_json(path, data)
    return data


# ── áudio ─────────────────────────────────────────────────────────────────────
def _loudnorm_json(log: Path, before: int) -> dict:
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


def build_audio(plan: EditPlan, src: Path, start: int, dur_ms: int, out: Path, log: Path) -> dict:
    """Voz limpa (+ trilha com ducking) -> loudnorm em 2 passadas (mede o mix final, aplica linear)."""
    dur_s = dur_ms / 1000
    inputs = ["-ss", f"{start / 1000:.3f}", "-t", f"{dur_s:.3f}", "-i", str(src)]
    info: dict = {"cleanup": plan.audio_cleanup}
    if plan.music:
        mpath = licensed_file(plan.music)
        voice_i = integrated_lufs(src, dur_s, log, start / 1000, voice_chain(plan.audio_cleanup))
        music_i = integrated_lufs(mpath, dur_s, log)
        gain = voice_i + plan.music_db - music_i
        graph = music_graph(plan.audio_cleanup, gain, dur_s, getattr(plan, "music_swell_at", None),
                            duck=getattr(plan, "music_duck", "forte"))
        inputs += ["-stream_loop", "-1", "-i", str(mpath)]
        info.update({"music": plan.music, "music_gain_db": round(gain, 1), "voice_lufs": voice_i,
                     "music_lufs": music_i})
    else:
        graph = f"[0:a]{voice_chain(plan.audio_cleanup)}[mix]"
    target = f"I={plan.loudness_target_lufs}:TP={plan.true_peak_dbtp}:LRA=11"
    before = log.stat().st_size if log.exists() else 0
    run_ffmpeg([*inputs, "-filter_complex", f"{graph};[mix]loudnorm={target}:print_format=json[o]",
                "-map", "[o]", "-t", f"{dur_s:.3f}", "-f", "null", "-"], log)
    m = _loudnorm_json(log, before)
    norm = (f"loudnorm={target}:measured_I={m['input_i']}:measured_TP={m['input_tp']}"
            f":measured_LRA={m['input_lra']}:measured_thresh={m['input_thresh']}"
            f":offset={m['target_offset']}:linear=true")
    fade_out = max(0.0, dur_s - 0.15)
    run_ffmpeg([*inputs, "-filter_complex",
                f"{graph};[mix]{norm},afade=t=in:d=0.08,afade=t=out:st={fade_out:.3f}:d=0.15[o]",
                "-map", "[o]", "-t", f"{dur_s:.3f}", "-ar", "48000", "-ac", "2", "-c:a", "aac", "-b:a", "192k",
                str(out)], log)
    return info


def build_assets(project: Project, plan: EditPlan, clip: Clip, comp: Path, log: Path,
                 framing: dict | None = None) -> tuple[int, dict]:
    src, start, dur_ms = prepare_source(project, plan, clip, log)
    assets = comp / "assets"
    assets.mkdir(parents=True, exist_ok=True)
    info: dict = {}
    brand = load_brand_full(plan.brand)
    pre = ""
    if plan.color == "auto" or brand.get("look") or brand.get("lut"):
        m = measure_color(src, start, dur_ms, log) if plan.color == "auto" else None
        lut = (BRANDS / brand["lut"]) if brand.get("lut") else None
        if lut is not None and not lut.exists():
            raise StudioError(f"LUT da marca não encontrada: brands/{brand['lut']}")
        pre, info["color"] = color_filter(m, brand.get("look"), lut)
    run_ffmpeg(["-ss", f"{start / 1000:.3f}", "-t", f"{dur_ms / 1000:.3f}", "-i", str(src),
                "-filter_complex", build_filter(framing, W, H, FPS, pre), "-map", "[v]", "-an",
                "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-g", str(FPS),
                str(assets / "base.mp4")], log)
    info["audio"] = build_audio(plan, src, start, dur_ms, assets / "audio.m4a", log)
    _, _, keep = clip_timeline(plan, clip)
    info["broll"] = build_broll(clip.broll, assets, log, lambda t: map_time_forward(t, keep)) if clip.broll else []
    return dur_ms, info


BRANDS = WORKSPACE / "brands"
BRAND_KEYS = {"accent", "accent_ink", "ink", "panel", "font"}


def load_brand_full(name: str | None) -> dict:
    if not name:
        return {}
    path = BRANDS / f"{name}.json"
    if not path.exists():
        raise StudioError(f"marca não encontrada: brands/{name}.json")
    return json.loads(path.read_text(encoding="utf-8"))


def load_brand(name: str | None) -> dict:
    """Só as chaves visuais que viram variáveis CSS no template."""
    return {k: v for k, v in load_brand_full(name).items() if k in BRAND_KEYS and isinstance(v, str)}


def clip_words(project: Project, plan: EditPlan, clip: Clip, cap: Path) -> list[dict]:
    """Palavras da legenda já na linha do tempo final (cortes aplicados), com energia em dB."""
    start, _, keep = clip_timeline(plan, clip)
    words = [dict(w) for g in json.loads(cap.read_text(encoding="utf-8"))["groups"] for w in g["words"]]
    word_energy(words, start, audio_energy_db(project.path("analysis", "audio_16k.wav")))
    return map_words(words, start, keep) if clip.remove else words


def styled_groups(cap: Path, style: str, words: list[dict] | None = None) -> list[dict]:
    """Reagrupa as palavras conforme o estilo (karaoke usa blocos menores, minimal maiores)."""
    if words is None:
        groups = json.loads(cap.read_text(encoding="utf-8"))["groups"]
        if style == "word-highlight":
            return groups
        words = [w for g in groups for w in g["words"]]
    return group_words(words, *STYLE_GROUPING[style])


def write_composition(comp: Path, clip: Clip, duration_ms: int, groups: list[dict],
                      style: str = "word-highlight", brand: dict | None = None, extra: dict | None = None,
                      broll: list[dict] | None = None) -> None:
    index = comp / "index.html"
    text = index.read_text(encoding="utf-8")
    text = text.replace("__DURATION__", f"{duration_ms / 1000:.3f}").replace("__TITLE__", _title_html(clip.title))
    text = text.replace("<!--__BROLL__-->", broll_html(broll or []))
    text = text.replace("__DURATION__", f"{duration_ms / 1000:.3f}")  # elementos injetados também têm duração
    index.write_text(text, encoding="utf-8")
    data = {"title": clip.title, "duration": duration_ms / 1000, "groups": groups, "style": style,
            "brand": brand or {}, **(extra or {})}
    (comp / "clip-data.js").write_text("window.__CLIP__ = " + json.dumps(data, ensure_ascii=False) + ";\n",
                                       encoding="utf-8")


def zoom_origin(framing: dict | None) -> str:
    faces = [s for s in (framing or {}).get("shots", []) if s["mode"] == "face" and s.get("cy") is not None]
    if not faces:
        return "50% 38%"
    cy = statistics.median(s["cy"] for s in faces)
    if framing.get("layout") != "full":
        ph = W * 5 // 4
        cy = ((H - ph) / 2 + cy * ph) / H
    return f"50% {round(cy * 100)}%"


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
            src_hash_before: str, layout_qc: dict | None = None) -> dict:
    data = ffprobe_json(out)
    v = next((s for s in data["streams"] if s.get("codec_type") == "video"), {})
    a = next((s for s in data["streams"] if s.get("codec_type") == "audio"), None)
    got_ms = round(float(data["format"]["duration"]) * 1000)
    loud = _loudness(out, log) if a else {}
    black = _black_segments(out, log)
    src_hash_after = sha256_file(project.source_path())
    layout_qc = layout_qc or {}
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
        "text_in_safe_zones": layout_qc.get("safe_zones", {}).get("ok", True),
        "face_clear_of_text": layout_qc.get("face", {}).get("ok", True),
        "source_text_clear": layout_qc.get("source_text_ok", True),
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
def _support_hashes(plan: EditPlan, clip: Clip) -> dict[str, str]:
    """Hashes de trilha, B-roll e LUT: trocar o arquivo invalida o cache do clip."""
    out = {}
    files = [plan.music] if plan.music else []
    files += [b.file for b in clip.broll]
    lut = load_brand_full(plan.brand).get("lut")
    if lut:
        files.append(f"brands/{lut}")
    for rel in files:
        p = WORKSPACE / rel
        out[rel] = sha256_file(p) if p.exists() else "missing"
    return out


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
                  "template": TEMPLATE, "template_hash": template_hash, "draft": 3,
                  "audio": "loudnorm-2pass", "brand_data": load_brand_full(plan.brand)}
        inputs = {project.rel(src): src_hash, project.rel(cap): file_hash(cap), **_support_hashes(plan, clip)}
        flog = project.log_path(f"framing-{clip.id}")
        framing_data = ensure_framing(project, plan, clip, flog)
        if framing_data is not None:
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
            duration_ms, finish = build_assets(project, plan, clip, comp, log, framing_data)
            t_assets = time.monotonic() - t0
            style = clip.caption_style or plan.caption_style
            words = clip_words(project, plan, clip, cap)
            groups = styled_groups(cap, style, words)
            _, _, keep = clip_timeline(plan, clip)
            extra: dict = {"zoom_origin": zoom_origin(framing_data)}
            # texto já gravado no original (slide, letreiro): título some, legenda procura faixa livre, sem zoom
            profile, presence = text_stats(comp / "assets" / "base.mp4")
            band = tuple(clip.cover_band) if clip.cover_band else burned_caption_band(presence)
            default_top = 1330 if style == "minimal" else 1310
            if band:  # legenda já gravada no original: cobre com desfoque e põe a nossa por cima
                profile = blank_band(profile, band)
                default_top = cover_caption_top(band)
                extra["cover_band"] = list(band)
                extra["caption_top"] = default_top
            place = place_overlays(profile, default_top)
            place["cover_band"] = (list(band) + ["manual" if clip.cover_band else "auto"]) if band else None
            finish["source_text"] = place
            if plan.zoom == "auto":
                if place["text_heavy"]:
                    finish["zoom"] = {"off": "texto no original (zoom cortaria as bordas)"}
                else:
                    extra["zooms"], finish["zoom"] = zoom_keyframes(cut_points(keep), words, duration_ms)
            if (framing_data and framing_data["layout"] == "full"
                    and framing_data["summary"]["face_share"] >= 0.3):
                extra["title_until"] = TITLE_HOLD_S
            if place["hide_title"]:
                extra["title_until"] = 0
            if place["moved_caption"]:
                extra["caption_top"] = place["caption_top"]
            extra["callouts"] = callouts_data(clip.callouts, lambda t: map_time_forward(t, keep), duration_ms,
                                              framing_data, extra.get("caption_top", default_top))
            if clip.retention is not None:
                ret = clip_retention_data(clip.retention, lambda t: map_time_forward(t, keep), duration_ms,
                                          load_brand(plan.brand).get("accent"))
                if ret:
                    extra["retention"] = ret
            if place["shrink_video"]:
                extra["video_box"] = place["video_box"]
                extra["title_until"] = 0
            write_composition(comp, clip, duration_ms, groups, style, load_brand(plan.brand), extra,
                              finish.get("broll"))

            layout_qc: dict = {}
            try:
                layout = probe_layout(comp, log)
                layout_qc["safe_zones"] = safe_zone_report(layout)
                if extra.get("title_until") is not None:
                    layout = {**layout, "title": None}  # título some antes; o QC olha só a legenda
                layout_qc["face"] = face_text_overlap(framing_data, layout)
            except StudioError as exc:
                layout_qc["safe_zones"] = {"ok": False, "error": str(exc)}
            layout_qc["source_text_ok"] = place["caption_text"] <= TEXT_BUSY

            tmp_out = project.scratch("clips", clip.id, "render.mp4")
            tmp_out.unlink(missing_ok=True)
            t_render = hyperframes_render(comp, tmp_out, log, quality, workers, fps=str(FPS))
            shutil.move(tmp_out, out)
            write_srt(out.with_suffix(".srt"), groups)

            start, end, _ = clip_timeline(plan, clip)
            qc = qc_clip(project, plan, clip, out, duration_ms, log, src_hash, layout_qc)
            contact = project.path("output", f"{clip.id}_contact.png")
            _contact_sheet(out, contact, duration_ms, log, project.scratch("clips", clip.id))
            qc.update({"assets_seconds": round(t_assets, 1), "render_seconds": round(t_render, 1),
                       "realtime_factor": round(t_render / (duration_ms / 1000), 2),
                       "contact_sheet": project.rel(contact), "rights": job.rights,
                       "edit": {"cuts": len(clip.remove), "before_ms": end - start, "after_ms": duration_ms},
                       "finish": {k: v for k, v in finish.items() if k != "broll"} | {"broll": len(clip.broll),
                                                                                         "callouts": len(extra["callouts"])},
                       "layout": layout_qc,
                       "source_audio": source_clipping(src, start, end - start, log)})
            write_json(project.path("plan", "clips", clip.id, "qc.json"), qc)
            ctx["outputs"] = [project.rel(out), project.rel(out.with_suffix(".srt")), project.rel(contact)]
            ctx["notes"] = (f"dur={duration_ms / 1000:.1f}s assets={t_assets:.0f}s render={t_render:.0f}s "
                            f"qc={'OK' if qc['ok'] else 'FALHOU'}")
        if framing_data is not None:
            qc["framing"] = framing_data["summary"] | {"layout": framing_data["layout"]}
            write_json(project.path("plan", "clips", clip.id, "qc.json"), qc)
        results.append({"clip": clip.id, "cached": False, "output": project.rel(out), "qc_ok": qc["ok"],
                        "notes": ctx["notes"], "failed_checks": [k for k, ok in qc["checks"].items() if not ok]})

    summary = {"project": slug, "rights": job.rights, "clips": results,
               "all_ok": all(r["qc_ok"] for r in results)}
    if job.rights == "test-only":
        summary["warning"] = "rights=test-only: estas saídas NÃO podem ser publicadas"
    write_json(project.path("qc.json"), summary)
    return summary


def compare(slug: str, clip_id: str | None = None) -> dict:
    """`studio compare`: vídeo antes/depois lado a lado de cada clip já renderizado."""
    project = Project(slug).require()
    plan = load_plan(project)
    out = []
    for clip in [c for c in plan.clips if clip_id in (None, c.id) and c.status != "rejected"]:
        final = project.path("output", f"{clip.id}.mp4")
        if not final.exists():
            raise StudioError(f"{clip.id}: rode `studio draft` antes")
        start, end, _ = clip_timeline(plan, clip)
        final_ms = round(float(ffprobe_json(final)["format"]["duration"]) * 1000)
        dst = project.path("output", f"{clip.id}_antes_depois.mp4")
        t0 = time.monotonic()
        compare_video(project.source_path(), start, end - start, final, final_ms, dst,
                      project.log_path(f"compare-{clip.id}"))
        out.append({"clip": clip.id, "output": project.rel(dst), "seconds": round(time.monotonic() - t0, 1),
                    "antes_s": round((end - start) / 1000, 1), "depois_s": round(final_ms / 1000, 1)})
    return {"project": slug, "clips": out}
