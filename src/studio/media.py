"""Wrappers de ffprobe/ffmpeg. Sempre listas de argumentos, nunca shell."""

from __future__ import annotations

import json
import subprocess
from functools import lru_cache
from pathlib import Path

from studio.contracts import AudioStream, MediaInfo, VideoStream
from studio.project import StudioError
from studio.timecode import parse_fps, seconds_to_ms


@lru_cache(maxsize=None)
def tool_version(binary: str) -> str:
    try:
        out = subprocess.run([binary, "-hide_banner", "-version"], capture_output=True, text=True, check=False)
        first = out.stdout.splitlines()[0] if out.stdout else ""
        return first.split(" ")[2] if first.count(" ") >= 2 else first
    except OSError:
        return "missing"


def run_ffmpeg(args: list[str], log_path: Path) -> None:
    """Executa ffmpeg; stderr vai para o log. Em erro, levanta StudioError com o final do log."""
    cmd = ["ffmpeg", "-hide_banner", "-nostdin", "-y", *args]
    log_path.parent.mkdir(parents=True, exist_ok=True)
    with log_path.open("a", encoding="utf-8") as log:
        log.write("$ " + " ".join(cmd) + "\n")
        log.flush()
        proc = subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=log, check=False)
    if proc.returncode != 0:
        tail = log_path.read_text(encoding="utf-8", errors="replace").splitlines()[-15:]
        raise StudioError(f"ffmpeg falhou (exit {proc.returncode}). Final do log {log_path}:\n" + "\n".join(tail))


def ffprobe_json(path: Path) -> dict:
    cmd = ["ffprobe", "-v", "error", "-print_format", "json", "-show_format", "-show_streams", str(path)]
    proc = subprocess.run(cmd, capture_output=True, text=True, check=False)
    if proc.returncode != 0:
        raise StudioError(f"ffprobe falhou para {path}: {proc.stderr.strip()[:500]}")
    return json.loads(proc.stdout)


def _safe_fps(raw: str | None):
    if not raw or raw in ("0/0", "0/1"):
        return None
    try:
        return parse_fps(raw)
    except (ValueError, ZeroDivisionError):
        return None


def _rotation(stream: dict) -> int:
    for sd in stream.get("side_data_list", []) or []:
        if "rotation" in sd:
            return int(sd["rotation"])
    tag = (stream.get("tags") or {}).get("rotate")
    return int(tag) if tag else 0


def probe(path: Path, sha256: str, rel_path: str) -> MediaInfo:
    data = ffprobe_json(path)
    fmt = data.get("format", {})
    videos: list[VideoStream] = []
    audios: list[AudioStream] = []
    for s in data.get("streams", []):
        if s.get("codec_type") == "video" and not (s.get("disposition") or {}).get("attached_pic"):
            nominal = _safe_fps(s.get("r_frame_rate")) or _safe_fps(s.get("avg_frame_rate")) or parse_fps("30")
            avg = _safe_fps(s.get("avg_frame_rate"))
            vfr = bool(avg and abs(float(avg) / float(nominal) - 1) > 0.005)
            videos.append(
                VideoStream(
                    index=s["index"],
                    codec=s.get("codec_name", "?"),
                    width=int(s.get("width", 0)),
                    height=int(s.get("height", 0)),
                    fps=f"{nominal.numerator}/{nominal.denominator}",
                    avg_fps=f"{avg.numerator}/{avg.denominator}" if avg else None,
                    vfr=vfr,
                    pix_fmt=s.get("pix_fmt"),
                    rotation=_rotation(s),
                )
            )
        elif s.get("codec_type") == "audio":
            audios.append(
                AudioStream(
                    index=s["index"],
                    codec=s.get("codec_name", "?"),
                    sample_rate=int(s.get("sample_rate", 0)),
                    channels=int(s.get("channels", 0)),
                )
            )
    if "duration" not in fmt:
        raise StudioError(f"{path}: duração desconhecida (arquivo corrompido?)")
    return MediaInfo(
        path=rel_path,
        sha256=sha256,
        size_bytes=int(fmt.get("size", path.stat().st_size)),
        container=fmt.get("format_name", "?"),
        duration_ms=seconds_to_ms(float(fmt["duration"])),
        bit_rate=int(fmt["bit_rate"]) if fmt.get("bit_rate") else None,
        video=videos,
        audio=audios,
    )
