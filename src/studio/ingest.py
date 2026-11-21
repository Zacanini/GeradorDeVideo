"""`studio new` e `studio ingest`: criação de projeto e análise mecânica da mídia (sem LLM)."""

from __future__ import annotations

import json
import os
import re
import shutil
import stat
from pathlib import Path

from studio.contracts import Job, MediaInfo
from studio.media import probe, run_ffmpeg, tool_version
from studio.project import (
    SUBDIRS,
    WORKSPACE,
    Project,
    StudioError,
    cache_key,
    file_hash,
    read_model,
    record_step,
    step_is_fresh,
    write_json,
)

PROXY_HEIGHT = 540
AUDIO_RATE = 16_000


def _resolve_in_workspace(rel: str) -> Path:
    p = (WORKSPACE / rel).resolve()
    if WORKSPACE.resolve() not in p.parents:
        raise StudioError(f"o arquivo precisa estar dentro do repositório (ex.: inbox/): {rel}")
    if not p.is_file():
        raise StudioError(f"arquivo não encontrado: {rel}")
    return p


def new_project(slug: str, source_rel: str, mode: str, rights: str, language: str, notes: str) -> dict:
    return create_project(slug, _resolve_in_workspace(source_rel), mode, rights, language, notes)


def create_project(slug: str, src: Path, mode: str, rights: str, language: str, notes: str, move: bool = False,
                   origin: dict | None = None) -> dict:
    """Cria o projeto com o original em source/ (somente leitura). `move` evita cópia dupla (studio fetch)."""
    project = Project(slug)
    if project.exists():
        raise StudioError(f"projeto '{slug}' já existe")
    for d in SUBDIRS:
        project.path(d).mkdir(parents=True, exist_ok=True)

    ext = src.suffix.lower() or ".mp4"
    if not re.fullmatch(r"\.[a-z0-9]{1,5}", ext):
        raise StudioError(f"extensão não suportada: {ext}")
    dest = project.path("source", f"original{ext}")
    if move:
        shutil.move(str(src), dest)
    else:
        shutil.copy2(src, dest)
    os.chmod(dest, stat.S_IRUSR | stat.S_IRGRP | stat.S_IROTH)  # somente leitura

    job = Job(
        id=slug,
        mode=mode,  # type: ignore[arg-type]
        language=language,
        source=project.rel(dest),
        rights=rights,  # type: ignore[arg-type]
        notes=(notes + " | " if notes else "") + f"arquivo de origem: {src.name}",
        origin=origin,
    )
    project.save_job(job)
    return {"project": slug, "source": job.source, "rights": rights, "path": f"projects/{slug}"}


def source_hash(project: Project, src: Path) -> str:
    """sha256 do original, reaproveitado enquanto tamanho e mtime não mudarem.

    Evita reler vídeos de vários GB pelo bind do Windows a cada comando.
    """
    memo = project.path("analysis", "source_hash.json")
    st = src.stat()
    if memo.exists():
        data = json.loads(memo.read_text(encoding="utf-8"))
        if data.get("size") == st.st_size and data.get("mtime_ns") == st.st_mtime_ns:
            return data["sha256"]
    digest = file_hash(src)
    write_json(memo, {"size": st.st_size, "mtime_ns": st.st_mtime_ns, "sha256": digest})
    return digest


# ── etapas de ingest ──────────────────────────────────────────────────────────
def _ff_versions() -> dict[str, str]:
    return {"ffmpeg": tool_version("ffmpeg")}


def _step_probe(project: Project, src: Path, src_hash: str, force: bool) -> tuple[MediaInfo, bool]:
    out = project.path("analysis", "media.json")
    inputs = {project.rel(src): src_hash}
    params = {"v": 2}
    tools = {"ffprobe": tool_version("ffprobe")}
    key = cache_key(inputs, params, tools)
    if not force and step_is_fresh(project, "probe", key):
        return read_model(out, MediaInfo), True
    with record_step(project, "probe", key, inputs, params, tools) as ctx:
        info = probe(src, src_hash, project.rel(src))
        write_json(out, info)
        ctx["outputs"] = [project.rel(out)]
    return info, False


def _step_audio(project: Project, src: Path, src_hash: str, info: MediaInfo, force: bool) -> bool:
    if not info.audio:
        raise StudioError("o vídeo não tem trilha de áudio")
    out = project.path("analysis", "audio_16k.wav")
    inputs = {project.rel(src): src_hash}
    params = {"rate": AUDIO_RATE, "channels": 1, "codec": "pcm_s16le", "stream": info.audio[0].index}
    tools = _ff_versions()
    key = cache_key(inputs, params, tools)
    if not force and step_is_fresh(project, "audio", key):
        return True
    with record_step(project, "audio", key, inputs, params, tools) as ctx:
        tmp = project.scratch("audio_16k.wav")
        run_ffmpeg(
            ["-i", str(src), "-map", f"0:{info.audio[0].index}", "-vn", "-ac", "1", "-ar", str(AUDIO_RATE),
             "-c:a", "pcm_s16le", str(tmp)],
            project.log_path("audio"),
        )
        shutil.move(tmp, out)
        ctx["outputs"] = [project.rel(out)]
    return False


_EBUR_FIELDS = {
    "integrated_lufs": r"I:\s+(-?[\d.]+|-inf) LUFS",
    "threshold_lufs": r"Integrated loudness:\s+I:.*?Threshold:\s+(-?[\d.]+|-inf) LUFS",
    "lra_lu": r"LRA:\s+(-?[\d.]+) LU",
    "true_peak_dbtp": r"True peak:\s+Peak:\s+(-?[\d.]+|-inf) dBFS",
}


def _parse_ebur128(log_text: str) -> dict:
    """Lê o bloco 'Summary' do filtro ebur128 (medição EBU R128, sem processar o áudio)."""
    idx = log_text.rfind("Summary:")
    if idx < 0:
        raise StudioError("não foi possível ler o resumo do ebur128")
    summary = log_text[idx:]
    result = {}
    for key, pattern in _EBUR_FIELDS.items():
        m = re.search(pattern, summary, flags=re.S)
        if not m:
            raise StudioError(f"ebur128: campo ausente {key}")
        result[key] = float("-inf") if m.group(1) == "-inf" else float(m.group(1))
    return result


def _step_loudness(project: Project, src: Path, src_hash: str, info: MediaInfo, force: bool) -> bool:
    out = project.path("analysis", "loudness.json")
    inputs = {project.rel(src): src_hash}
    params = {"filter": "ebur128", "true_peak": True, "stream": info.audio[0].index}
    tools = _ff_versions()
    key = cache_key(inputs, params, tools)
    if not force and step_is_fresh(project, "loudness", key):
        return True
    with record_step(project, "loudness", key, inputs, params, tools) as ctx:
        log = project.scratch("loudness.log")
        log.unlink(missing_ok=True)
        run_ffmpeg(
            ["-i", str(src), "-map", f"0:{info.audio[0].index}", "-vn",
             "-af", "ebur128=peak=true:framelog=quiet", "-f", "null", "-"],
            log,
        )
        result = _parse_ebur128(log.read_text(encoding="utf-8", errors="replace"))
        write_json(out, result)
        ctx["outputs"] = [project.rel(out)]
    return False


def _step_proxy(project: Project, src: Path, src_hash: str, info: MediaInfo, force: bool) -> bool:
    if not info.video:
        return True  # só áudio: sem proxy
    out = project.path("previews", "proxy.mp4")  # altura <= PROXY_HEIGHT, nunca amplia
    inputs = {project.rel(src): src_hash}
    params = {"max_height": PROXY_HEIGHT, "crf": 28, "preset": "veryfast", "gop_s": 1, "audio": "aac96k"}
    tools = _ff_versions()
    key = cache_key(inputs, params, tools)
    if not force and step_is_fresh(project, "proxy", key):
        return True
    threads = os.environ.get("STUDIO_THREADS", "8")
    with record_step(project, "proxy", key, inputs, params, tools) as ctx:
        tmp = project.scratch(out.name)
        run_ffmpeg(
            ["-i", str(src), "-map", f"0:{info.video[0].index}", "-map", f"0:{info.audio[0].index}?",
             "-vf", f"scale=-2:'min({PROXY_HEIGHT},ih)'", "-c:v", "libx264", "-preset", "veryfast", "-crf", "28",
             "-force_key_frames", "expr:gte(t,n_forced*1)", "-pix_fmt", "yuv420p",
             "-c:a", "aac", "-b:a", "96k", "-movflags", "+faststart", "-threads", threads, str(tmp)],
            project.log_path("proxy"),
        )
        shutil.move(tmp, out)
        ctx["outputs"] = [project.rel(out)]
    return False


def ingest(slug: str, force: bool = False, skip_proxy: bool = False) -> dict:
    project = Project(slug).require()
    src = project.source_path()
    if not src.exists():
        raise StudioError(f"original ausente: {src}")
    src_hash = source_hash(project, src)

    info, c_probe = _step_probe(project, src, src_hash, force)
    if info.sha256 != src_hash:
        raise StudioError("hash do original mudou desde o probe: o source foi alterado!")
    c_audio = _step_audio(project, src, src_hash, info, force)
    c_loud = _step_loudness(project, src, src_hash, info, force)
    c_proxy = True if skip_proxy else _step_proxy(project, src, src_hash, info, force)

    job = project.job()
    if job.status == "created":
        job.status = "ingested"
        project.save_job(job)

    steps = project.manifest().steps
    v = info.video[0] if info.video else None
    return {
        "project": slug,
        "duration": info.duration_ms,
        "video": f"{v.width}x{v.height}@{v.fps} {v.codec}" if v else None,
        "audio": f"{info.audio[0].codec} {info.audio[0].sample_rate}Hz x{info.audio[0].channels}",
        "loudness": json.loads(project.path("analysis", "loudness.json").read_text()),
        "cached": {"probe": c_probe, "audio": c_audio, "loudness": c_loud, "proxy": c_proxy},
        "seconds_last_run": {k: steps[k].duration_s for k in ("probe", "audio", "loudness", "proxy") if k in steps},
    }
