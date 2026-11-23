"""Estudo de estilo de um vídeo de referência (`studio study <slug>`): mede o que dá para medir, para o agente
transformar em regras de roteiro (skill) e em preset visual (templates).

Saídas:
- `analysis/style_study.json`: ritmo de cortes (cortes/min, duração dos planos, por minuto), paleta de cores,
  brilho/saturação, ritmo da fala (palavras/min, tamanho das frases, perguntas) se houver transcrição;
- `previews/study_NN.png`: um quadro do meio de cada plano, em ordem, 60 por grade (10x6), para olhar a
  identidade visual (tipografia, molduras, tipo de imagem, movimento) sem assistir o vídeo inteiro.
Nada é publicado; a referência fica `test-only`.
"""

from __future__ import annotations

import json
import re
import shutil
import statistics
from pathlib import Path

from studio.media import ffprobe_json, run_ffmpeg
from studio.project import Project, StudioError, write_json

SAMPLE_FPS = 2
THUMB = (240, 136)
PER_GRID = 60


def _palette(files: list[Path], k: int = 8) -> list[dict]:
    import cv2
    import numpy as np

    px = []
    for f in files[:: max(1, len(files) // 300)]:
        im = cv2.imread(str(f))
        if im is not None:
            px.append(cv2.resize(im, (24, 14), interpolation=cv2.INTER_AREA).reshape(-1, 3))
    if not px:
        return []
    data = np.concatenate(px).astype(np.float32)
    crit = (cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER, 30, 1.0)
    _, lab, cen = cv2.kmeans(data, k, None, crit, 3, cv2.KMEANS_PP_CENTERS)
    share = np.bincount(lab.ravel(), minlength=k) / len(lab)
    out = [{"hex": "#%02x%02x%02x" % (int(c[2]), int(c[1]), int(c[0])), "share": round(float(s), 3)}
           for c, s in zip(cen, share)]
    return sorted(out, key=lambda x: -x["share"])


def _tone(files: list[Path]) -> dict:
    import cv2
    import numpy as np

    v, s = [], []
    for f in files[:: max(1, len(files) // 300)]:
        im = cv2.imread(str(f))
        if im is None:
            continue
        hsv = cv2.cvtColor(im, cv2.COLOR_BGR2HSV)
        s.append(float(hsv[..., 1].mean()) / 255)
        v.append(float(hsv[..., 2].mean()) / 255)
    return {"brightness": round(float(np.mean(v)), 3) if v else None,
            "saturation": round(float(np.mean(s)), 3) if s else None}


def _speech(project: Project, dur_s: float) -> dict | None:
    p = project.path("analysis", "transcript.json")
    if not p.exists():
        return None
    tr = json.loads(p.read_text(encoding="utf-8"))
    segs = tr.get("segments", [])
    text = " ".join(s.get("text", "").strip() for s in segs)
    words = [w for s in segs for w in s.get("words", [])]
    sents = [x.strip() for x in re.split(r"(?<=[.!?])\s+", text) if x.strip()]
    lens = [len(x.split()) for x in sents]
    gaps = [b["start_ms"] - a["end_ms"] for a, b in zip(words, words[1:]) if b["start_ms"] - a["end_ms"] > 0]
    return {"words": len(words), "words_per_min": round(len(words) / (dur_s / 60), 1),
            "sentences": len(sents), "sentence_words_median": statistics.median(lens) if lens else None,
            "sentence_words_p90": sorted(lens)[int(0.9 * (len(lens) - 1))] if lens else None,
            "short_sentences_share": round(sum(1 for n in lens if n <= 6) / len(lens), 2) if lens else None,
            "questions": sum(1 for x in sents if x.endswith("?")),
            "exclamations": sum(1 for x in sents if x.endswith("!")),
            "pauses_over_600ms_per_min": round(sum(1 for g in gaps if g > 600) / (dur_s / 60), 1),
            "hook_first_30s": " ".join(s.get("text", "").strip() for s in segs if s.get("start_ms", 0) < 30000)}


def study(slug: str, force: bool = False) -> dict:
    from studio.framing import shot_boundaries
    from studio.longform import grid

    project = Project(slug).require()
    src = project.source_path()
    if not src.exists():
        raise StudioError(f"original ausente: {src}")
    log = project.log_path("study")
    dur_s = float(ffprobe_json(src)["format"]["duration"])
    dur_ms = round(dur_s * 1000)

    cuts_file = project.path("analysis", "study_cuts.json")
    if force or not cuts_file.exists():
        cuts = shot_boundaries(src, 0, dur_ms, log)
        write_json(cuts_file, cuts)
    cuts = json.loads(cuts_file.read_text(encoding="utf-8"))
    bounds = [0, *cuts, dur_ms]
    lens = [b - a for a, b in zip(bounds, bounds[1:]) if b > a]

    frames = project.scratch("study", "frames")
    if force or not any(frames.glob("*.jpg")):
        shutil.rmtree(frames, ignore_errors=True)
        frames.mkdir(parents=True)
        run_ffmpeg(["-i", str(src), "-an", "-vf", f"fps={SAMPLE_FPS},scale={THUMB[0]}:{THUMB[1]}", "-q:v", "4",
                    str(frames / "f%05d.jpg")], log)
    files = sorted(frames.glob("*.jpg"))
    pick = []
    for a, b in zip(bounds, bounds[1:]):
        i = min(len(files) - 1, int((a + b) / 2000 * SAMPLE_FPS))
        if files and (not pick or pick[-1] != files[i]):
            pick.append(files[i])
    for old in project.path("previews").glob("study_*.png"):
        old.unlink()
    grids = []
    for g in range(0, len(pick), PER_GRID):
        out = project.path("previews", f"study_{g // PER_GRID:02d}.png")
        grid(pick[g:g + PER_GRID], out, log, THUMB, 10)
        grids.append({"file": project.rel(out), "shots": [g + 1, min(g + PER_GRID, len(pick))],
                      "from_s": round(bounds[g] / 1000), "to_s": round(bounds[min(g + PER_GRID, len(bounds) - 1)] / 1000)})

    per_min = [0] * (int(dur_s // 60) + 1)
    for c in cuts:
        per_min[c // 60000] += 1
    q = sorted(lens)
    data = {
        "duration_s": round(dur_s, 1),
        "shots": len(lens),
        "cuts_per_min": round(len(cuts) / (dur_s / 60), 1),
        "shot_ms": {"median": q[len(q) // 2], "p10": q[len(q) // 10], "p90": q[9 * len(q) // 10],
                    "under_1s_share": round(sum(1 for x in lens if x < 1000) / len(lens), 2),
                    "over_8s_share": round(sum(1 for x in lens if x > 8000) / len(lens), 2)},
        "cuts_by_minute": per_min,
        "first_30s_cuts": sum(1 for c in cuts if c < 30000),
        "palette": _palette(files),
        "tone": _tone(files),
        "speech": _speech(project, dur_s),
        "grids": grids,
    }
    write_json(project.path("analysis", "style_study.json"), data)
    return {"project": slug, "study": "analysis/style_study.json", **{k: data[k] for k in
            ("duration_s", "shots", "cuts_per_min", "shot_ms", "first_30s_cuts", "tone")},
            "grids": [g["file"] for g in grids], "has_speech": data["speech"] is not None}
