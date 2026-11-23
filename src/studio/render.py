"""Renderização via HyperFrames CLI. Fase 0: `studio render-smoke`."""

from __future__ import annotations

import os
import resource
import shutil
import subprocess
import time
from pathlib import Path

from studio.media import ffprobe_json, run_ffmpeg
from studio.project import SCRATCH, WORKSPACE, StudioError, write_json
from studio.timecode import seconds_to_ms

VENDOR_DIR = Path(os.environ.get("STUDIO_VENDOR_DIR", "/opt/vendor"))
TEMPLATES = WORKSPACE / "templates" / "hyperframes"


def prepare_composition(template: str, dest: Path) -> Path:
    """Copia um template para `dest` e injeta dependências locais (GSAP) em vendor/."""
    src = TEMPLATES / template
    if not (src / "index.html").exists():
        raise StudioError(f"template não encontrado: templates/hyperframes/{template}")
    if dest.exists():
        shutil.rmtree(dest)
    shutil.copytree(src, dest)
    shared = TEMPLATES / "shared"  # peças comuns (ex.: guide.js, o apresentador) -> <comp>/shared/
    if shared.is_dir():
        shutil.copytree(shared, dest / "shared", dirs_exist_ok=True)
    gsap = VENDOR_DIR / "gsap.min.js"
    if not gsap.exists():
        raise StudioError(f"GSAP local ausente em {gsap} (reconstrua a imagem)")
    (dest / "vendor").mkdir(exist_ok=True)
    shutil.copy2(gsap, dest / "vendor" / "gsap.min.js")
    return dest


def hyperframes_render(comp_dir: Path, out: Path, log: Path, quality: str, workers: int, fps: str = "30") -> float:
    cmd = ["hyperframes", "render", str(comp_dir), "-o", str(out), "-q", quality, "-w", str(workers),
           "-f", fps, "--no-browser-gpu"]
    log.parent.mkdir(parents=True, exist_ok=True)
    t0 = time.monotonic()
    with log.open("a", encoding="utf-8") as lf:
        lf.write("$ " + " ".join(cmd) + "\n")
        lf.flush()
        proc = subprocess.run(cmd, stdout=lf, stderr=subprocess.STDOUT, check=False, cwd=comp_dir)
    elapsed = time.monotonic() - t0
    if proc.returncode != 0 or not out.exists():
        tail = log.read_text(encoding="utf-8", errors="replace").splitlines()[-25:]
        raise StudioError(f"hyperframes render falhou (exit {proc.returncode}). Final do log {log}:\n"
                          + "\n".join(tail))
    return elapsed


def render_smoke(quality: str = "standard", workers: int = 4) -> dict:
    out_dir = WORKSPACE / "projects" / "smoke-test" / "output"
    out_dir.mkdir(parents=True, exist_ok=True)
    log = out_dir.parent / "logs" / "render-smoke.log"
    log.unlink(missing_ok=True)

    comp = prepare_composition("smoke", SCRATCH / "smoke" / "composition")
    tmp_out = SCRATCH / "smoke" / f"smoke_{quality}.mp4"
    tmp_out.unlink(missing_ok=True)
    wall = hyperframes_render(comp, tmp_out, log, quality, workers)

    final = out_dir / f"smoke_{quality}.mp4"
    shutil.move(tmp_out, final)
    peak_kids_mb = resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss / 1024

    data = ffprobe_json(final)
    v = next((s for s in data["streams"] if s.get("codec_type") == "video"), None)
    if v is None:
        raise StudioError("render sem trilha de vídeo")
    duration_ms = seconds_to_ms(float(data["format"]["duration"]))
    checks = {
        "resolution_1080x1920": (int(v["width"]), int(v["height"])) == (1080, 1920),
        "duration_10s": abs(duration_ms - 10_000) <= 100,
        "codec_h264": v.get("codec_name") == "h264",
        "pix_fmt_yuv420p": v.get("pix_fmt") == "yuv420p",
    }

    snaps = []
    for t in (1.0, 4.5, 8.5):
        snap = out_dir / f"smoke_{quality}_{t:.1f}s.png"
        run_ffmpeg(["-ss", f"{t}", "-i", str(final), "-frames:v", "1", str(snap)], log)
        snaps.append(snap.relative_to(WORKSPACE).as_posix())

    report = {
        "output": final.relative_to(WORKSPACE).as_posix(),
        "quality": quality,
        "workers": workers,
        "render_seconds": round(wall, 1),
        "realtime_factor": round(wall / 10, 2),
        "peak_child_rss_mb": round(peak_kids_mb, 0),
        "size_mb": round(final.stat().st_size / 1024**2, 2),
        "duration_ms": duration_ms,
        "fps": v.get("r_frame_rate"),
        "checks": checks,
        "ok": all(checks.values()),
        "snapshots": snaps,
    }
    write_json(out_dir.parent / "render-smoke.json", report)
    return report
