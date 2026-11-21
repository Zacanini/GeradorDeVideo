"""Enquadramento 9:16 guiado por rosto, decidido por cena (shot).

1. `scdet` (FFmpeg) acha os cortes de cena com precisão de quadro.
2. YuNet (OpenCV) procura rostos em amostras a 5 fps.
3. Cena com rosto na maior parte das amostras -> recorte fixo centrado no rosto (como um operador de câmera
   faria); cena sem rosto (drone, paisagem, detalhe) -> blur-fill.

O resultado fica em `plan/clips/<id>/framing.json` (editável pelo agente: trocar `mode` ou `cx` de uma cena)
e vira um único filtro FFmpeg com expressões no tempo, sem concatenar pedaços.
"""

from __future__ import annotations

import os
import re
import statistics
import subprocess
from pathlib import Path

from studio.media import run_ffmpeg
from studio.project import StudioError

FACE_MODEL = Path(os.environ.get("STUDIO_FACE_MODEL", "/opt/models/face_detection_yunet_2023mar.onnx"))
SAMPLE_FPS = 5
ANALYSIS_W = 640
SCDET_THRESHOLD = 12.0
MIN_FACE_RATIO = 0.5   # fração das amostras da cena com rosto
MIN_FACE_H = 0.08      # rosto com pelo menos 8% da altura do quadro (descarta rostos minúsculos ao fundo)
MIN_SHOT_MS = 600      # cenas curtíssimas ficam em blur-fill (evita "pulos" de enquadramento)
MERGE_CX = 0.04        # cenas vizinhas com rosto quase no mesmo lugar viram uma só
FULL_BLEED_MIN_H = 720  # abaixo disso, recorte 9:16 amplia demais: usa painel 4:5 sobre o fundo


def _even(v: float) -> int:
    return max(2, int(round(v / 2)) * 2)


def shot_boundaries(src: Path, start_ms: int, dur_ms: int, log: Path) -> list[int]:
    """Início (ms relativos ao corte) de cada cena nova dentro do trecho."""
    tmp = log.with_name(log.stem + "_scdet.log")
    tmp.unlink(missing_ok=True)
    run_ffmpeg(["-ss", f"{start_ms / 1000:.3f}", "-t", f"{dur_ms / 1000:.3f}", "-i", str(src), "-an",
                "-vf", f"scale={ANALYSIS_W}:-2,scdet=threshold={SCDET_THRESHOLD}", "-f", "null", "-"], tmp)
    times = re.findall(r"lavfi\.scd\.time:\s*([\d.]+)", tmp.read_text(encoding="utf-8", errors="replace"))
    return sorted({round(float(t) * 1000) for t in times if 0 < float(t) * 1000 < dur_ms})


def sample_faces(src: Path, start_ms: int, dur_ms: int, src_w: int, src_h: int) -> list[dict]:
    """Amostras a SAMPLE_FPS com o maior rosto de cada quadro (posição normalizada 0–1)."""
    import cv2
    import numpy as np

    if not FACE_MODEL.exists():
        raise StudioError(f"modelo de rosto ausente: {FACE_MODEL} (reconstrua a imagem)")
    aw, ah = ANALYSIS_W, _even(ANALYSIS_W * src_h / src_w)
    det = cv2.FaceDetectorYN.create(str(FACE_MODEL), "", (aw, ah), 0.7, 0.3, 5000)
    cmd = ["ffmpeg", "-hide_banner", "-nostdin", "-loglevel", "error", "-ss", f"{start_ms / 1000:.3f}",
           "-t", f"{dur_ms / 1000:.3f}", "-i", str(src), "-an", "-vf", f"fps={SAMPLE_FPS},scale={aw}:{ah}",
           "-f", "rawvideo", "-pix_fmt", "bgr24", "-"]
    frame_bytes = aw * ah * 3
    samples: list[dict] = []
    with subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL) as proc:
        assert proc.stdout is not None
        i = 0
        while True:
            buf = proc.stdout.read(frame_bytes)
            if len(buf) < frame_bytes:
                break
            frame = np.frombuffer(buf, dtype=np.uint8).reshape(ah, aw, 3)
            _, faces = det.detect(frame)
            face = None
            if faces is not None and len(faces):
                x, y, w, h = max(faces, key=lambda f: f[2] * f[3])[:4]
                face = {"cx": round(float((x + w / 2) / aw), 3), "cy": round(float((y + h / 2) / ah), 3),
                        "h": round(float(h / ah), 3)}
            samples.append({"t_ms": round(i * 1000 / SAMPLE_FPS), "face": face})
            i += 1
    if proc.returncode not in (0, None):
        raise StudioError(f"ffmpeg falhou ao amostrar quadros (exit {proc.returncode})")
    return samples


def presence_changes(samples: list[dict], cuts: list[int], window: int = 5, snap_ms: int = 300) -> list[int]:
    """Momentos em que um rosto aparece/some (maioria móvel de `window` amostras ≈ 1 s).

    Pega transições suaves (dissolve) que o `scdet` não vê. Cada mudança é puxada para um corte de cena
    próximo (até `snap_ms`) quando existe.
    """
    flags = [bool(s["face"] and s["face"]["h"] >= MIN_FACE_H) for s in samples]
    half = window // 2
    smooth = [sum(flags[max(0, i - half): i + half + 1]) * 2 > len(flags[max(0, i - half): i + half + 1])
              for i in range(len(flags))]
    out = []
    for i in range(1, len(smooth)):
        if smooth[i] != smooth[i - 1]:
            t = samples[i]["t_ms"]
            near = [c for c in cuts if abs(c - t) <= snap_ms]
            out.append(min(near, key=lambda c: abs(c - t)) if near else t)
    return out


def plan_shots(boundaries: list[int], samples: list[dict], dur_ms: int) -> list[dict]:
    cuts = sorted({b for b in boundaries if 0 < b < dur_ms})
    extra = [b for b in presence_changes(samples, cuts) if 0 < b < dur_ms]
    edges = [0, *sorted(set(cuts) | set(extra)), dur_ms]
    shots: list[dict] = []
    for a, b in zip(edges, edges[1:]):
        if b <= a:
            continue
        ss = [s for s in samples if a <= s["t_ms"] < b]
        faces = [s["face"] for s in ss if s["face"] and s["face"]["h"] >= MIN_FACE_H]
        ratio = len(faces) / len(ss) if ss else 0.0
        face = bool(ss) and ratio >= MIN_FACE_RATIO and (b - a) >= MIN_SHOT_MS
        cx = statistics.median(f["cx"] for f in faces) if faces else 0.5
        shot = {"start_ms": a, "end_ms": b, "mode": "face" if face else "blur", "cx": round(cx, 3),
                "face_ratio": round(ratio, 2)}
        if faces:  # altura do rosto no quadro: usada no QC (rosto x título/legenda) e na origem do zoom
            shot["cy"] = round(statistics.median(f["cy"] for f in faces), 3)
            shot["fh"] = round(statistics.median(f["h"] for f in faces), 3)
        prev = shots[-1] if shots else None
        if prev and prev["mode"] == shot["mode"] and (shot["mode"] == "blur" or abs(prev["cx"] - shot["cx"]) <= MERGE_CX):
            prev["end_ms"] = b  # mesma composição: uma cena só (menos troca de enquadramento)
            continue
        shots.append(shot)
    # cena curtíssima (< MIN_SHOT_MS) não ganha enquadramento próprio: some dentro da vizinha
    merged: list[dict] = []
    for i, s in enumerate(shots):
        if s["end_ms"] - s["start_ms"] < MIN_SHOT_MS and len(shots) > 1:
            if i + 1 < len(shots):
                shots[i + 1]["start_ms"] = s["start_ms"]
            else:
                merged[-1]["end_ms"] = s["end_ms"]
            continue
        if merged and merged[-1]["mode"] == s["mode"] and (
                s["mode"] == "blur" or abs(merged[-1]["cx"] - s["cx"]) <= MERGE_CX):
            merged[-1]["end_ms"] = s["end_ms"]
            continue
        merged.append(s)
    return merged


def analyze(src: Path, start_ms: int, dur_ms: int, src_w: int, src_h: int, log: Path) -> dict:
    boundaries = shot_boundaries(src, start_ms, dur_ms, log)
    samples = sample_faces(src, start_ms, dur_ms, src_w, src_h)
    shots = plan_shots(boundaries, samples, dur_ms)
    face_ms = sum(s["end_ms"] - s["start_ms"] for s in shots if s["mode"] == "face")
    return {"version": 1, "clip_start_source_ms": start_ms, "duration_ms": dur_ms, "source_size": [src_w, src_h],
            "layout": "full" if src_h >= FULL_BLEED_MIN_H else "panel-4x5", "shots": shots,
            "summary": {"shots": len(shots), "face_shots": sum(s["mode"] == "face" for s in shots),
                        "face_share": round(face_ms / max(dur_ms, 1), 2), "scene_cuts": len(boundaries)}}


# ── filtro FFmpeg ─────────────────────────────────────────────────────────────
def blur_fill_chain(inp: str, out: str, W: int, H: int) -> str:
    """Fundo: versão pequena desfocada e ampliada (barato); frente: 16:9 em largura total, centralizado."""
    return (f"{inp}split=2[bfa][bfb];"
            f"[bfa]scale=270:480:force_original_aspect_ratio=increase,crop=270:480,gblur=sigma=8,"
            f"scale={W}:{H},eq=brightness=-0.10:saturation=0.85[bfbg];"
            f"[bfb]scale={W}:-2:flags=lanczos,unsharp=5:5:0.5[bffg];"
            f"[bfbg][bffg]overlay=(W-w)/2:(H-h)/2{out}")


def build_filter(framing: dict | None, W: int, H: int, fps: int, pre: str = "") -> str:
    """Filtro completo [0:v] -> [v]. Sem cenas de rosto: blur-fill puro. `pre`: correção de cor antes de tudo."""
    pre = f"{pre}," if pre else ""
    faces = [s for s in (framing or {}).get("shots", []) if s["mode"] == "face"]
    if not faces:
        return blur_fill_chain(f"[0:v]fps={fps},{pre}", "[bf]", W, H) + ";[bf]format=yuv420p[v]"
    src_w, src_h = framing["source_size"]
    ow, oh = (W, H) if framing.get("layout") == "full" else (W, W * 5 // 4)
    crop_h = src_h
    crop_w = _even(src_h * ow / oh)
    if crop_w > src_w:
        crop_w, crop_h = src_w, _even(src_w * oh / ow)
    expr = "0"
    for s in reversed(faces):  # x do recorte por cena: if(between(t,a,b),x,...)
        x = min(max(int(s["cx"] * src_w - crop_w / 2), 0), src_w - crop_w)
        expr = f"if(between(t\\,{s['start_ms'] / 1000:.3f}\\,{s['end_ms'] / 1000 - 0.001:.3f})\\,{x}\\,{expr})"
    enable = "+".join(f"between(t\\,{s['start_ms'] / 1000:.3f}\\,{s['end_ms'] / 1000 - 0.001:.3f})" for s in faces)
    return (f"[0:v]fps={fps},{pre}split=2[src_bf][src_fc];"
            + blur_fill_chain("[src_bf]", "[bf]", W, H) + ";"
            f"[src_fc]crop={crop_w}:{crop_h}:{expr}:(ih-{crop_h})/2,"
            f"scale={ow}:{oh}:flags=lanczos,unsharp=5:5:0.6,setsar=1[fc];"
            f"[bf][fc]overlay=x=(W-w)/2:y=(H-h)/2:enable={enable},format=yuv420p[v]")
