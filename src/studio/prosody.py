"""Prosódia da narração (Kokoro): ritmo, pausas e intenção por frase, sem exagero.

O Kokoro não tem controle de emoção. O que dá vida é o que um locutor faz entre e dentro das frases:
- cada frase é sintetizada sozinha, com velocidade própria;
- perguntas um pouco mais lentas, exclamações um pouco mais vivas;
- frases curtas e de impacto mais pausadas, frases longas um pouco mais corridas;
- pausas medidas depois de ponto, reticências, dois-pontos e travessão;
- micro-variação determinística (±1,5%), para o ritmo não soar de máquina;
- o "clima" (`mood`) da cena escala velocidade e pausas;
- a última frase do vídeo fecha mais devagar;
- entonação (`tone` > 0): cada frase ganha um tom próprio (semitons, FFmpeg rubberband com formantes
  preservados) conforme o clima e a pontuação. Exclamação e piada sobem, frase séria desce, a cena declina
  do começo ao fim. No clima `playful` (piada) há uma pausa de comédia antes do arremate.
"""

from __future__ import annotations

import re
import subprocess
import tempfile
from pathlib import Path

import numpy as np

VERSION = 1
# clima -> (multiplicador de velocidade, escala das pausas, pausa entre vírgulas em s)
MOODS = {
    "neutral": (1.00, 1.00, 0.10),
    "happy": (1.03, 0.90, 0.09),
    "excited": (1.06, 0.80, 0.07),
    "curious": (0.98, 1.10, 0.12),
    "tense": (0.97, 1.25, 0.13),
    "serious": (0.95, 1.20, 0.13),
    "sad": (0.92, 1.35, 0.15),
    "playful": (1.07, 0.85, 0.08),
}
# entonação: tom do clima e da pontuação em semitons (multiplicado por `tone`)
MOOD_ST = {"neutral": 0.0, "happy": 0.8, "excited": 1.2, "curious": 0.4, "tense": -0.2, "serious": -0.5,
           "sad": -0.8, "playful": 1.5}
MARK_ST = {"!": 0.9, "?": 0.6, "…": -0.3}
COMIC_BEAT = 1.9   # playful: a pausa antes do arremate (última frase) cresce
PAUSE_MS = {".": 280, "!": 260, "?": 340, "…": 560, ":": 240, "—": 300}
_SPLIT = re.compile(r"(\.\.\.|…|[.!?:]|\s[—–]\s)(?=\s+[\"“(]?[A-ZÀ-Ý0-9¿¡])")


def _hash01(s: str) -> float:
    h = 2166136261
    for ch in s.encode("utf-8"):
        h = ((h ^ ch) * 16777619) & 0xFFFFFFFF
    return h / 0xFFFFFFFF


def plan(text: str, mood: str = "neutral", last: bool = False, tone: float = 0.0) -> list[dict]:
    """Frases da fala com velocidade relativa, pausa depois (ms) e tom (semitons)."""
    spd, pscale, _ = MOODS.get(mood, MOODS["neutral"])
    parts, pos = [], 0
    for m in _SPLIT.finditer(text):
        parts.append((text[pos:m.end()].strip(), m.group(1).strip()))
        pos = m.end()
    tail = text[pos:].strip()
    if tail:
        end = tail.rstrip()[-1:] if tail.rstrip()[-1:] in ".!?…:" else "."
        parts.append((tail, "…" if tail.endswith("...") else end))
    out = []
    for i, (chunk, mark) in enumerate(parts):
        mark = "…" if mark in ("...", "…") else "—" if mark in ("—", "–") else mark
        n = len(chunk.split())
        k = spd
        k *= 0.97 if mark == "?" else 1.02 if mark == "!" else 1.0
        k *= 0.97 if n <= 4 else 1.02 if n >= 18 else 1.0
        k *= 1 + 0.03 * (_hash01(chunk) - 0.5)
        final = i == len(parts) - 1
        if last and final:
            k *= 0.95
        chunk = chunk[:-1].rstrip() if mark == "—" and chunk.endswith(("—", "–")) else chunk
        pause = 0 if final else round(PAUSE_MS.get(mark, 260) * pscale)
        if tone and mood == "playful" and i == len(parts) - 2:
            pause = round(pause * COMIC_BEAT)
        st = 0.0
        if tone:
            st = MOOD_ST.get(mood, 0.0) + MARK_ST.get(mark, 0.0)
            if n <= 4 and mood in ("happy", "excited", "playful"):
                st += 0.5   # frase curta de efeito
            if len(parts) > 1:   # declinação: começa acima e fecha abaixo
                st += 0.35 - 0.7 * i / (len(parts) - 1)
            st = round(st * tone, 2)
        out.append({"text": chunk, "speed": round(k, 4), "pause_ms": pause, "pitch_st": st})
    return out


def pitch(a: np.ndarray, sr: int, st: float) -> np.ndarray:
    """Muda o tom em `st` semitons sem mudar a duração nem o timbre (rubberband, formantes preservados)."""
    if abs(st) < 0.05 or not len(a):
        return a
    import soundfile as sf
    tmp = Path("/scratch") if Path("/scratch").is_dir() else None
    with tempfile.TemporaryDirectory(dir=tmp) as d:
        src, dst = Path(d) / "a.wav", Path(d) / "b.wav"
        sf.write(str(src), a, sr, subtype="FLOAT")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(src), "-af",
                        f"rubberband=pitch={2 ** (st / 12):.5f}:formant=preserved:pitchq=quality",
                        "-ar", str(sr), "-ac", "1", "-c:a", "pcm_f32le", str(dst)], check=True)
        b, _ = sf.read(str(dst), dtype="float32")
    return b.astype(np.float32)


def _trim(a: np.ndarray, sr: int, db: float = -45.0, keep_ms: int = 25) -> np.ndarray:
    """Corta silêncio residual nas pontas (a pausa entre frases é decidida aqui, não pelo modelo)."""
    if not len(a):
        return a
    thr = (10 ** (db / 20)) * max(1e-6, float(np.abs(a).max()))
    idx = np.flatnonzero(np.abs(a) > thr)
    if not len(idx):
        return a[:0]
    k = sr * keep_ms // 1000
    return a[max(0, idx[0] - k): idx[-1] + k]


def synth(kokoro, text: str, voice, speed: float, mood: str = "neutral", last: bool = False,
          tone: float = 0.0) -> tuple[np.ndarray, int]:
    """Fala inteira da cena: frase por frase, com a velocidade e as pausas do plano."""
    clause = MOODS.get(mood, MOODS["neutral"])[2]
    pieces, sr = [], 24000
    for p in plan(text, mood, last, tone):
        a, sr = kokoro.create(p["text"], voice=voice, speed=float(np.clip(speed * p["speed"], 0.6, 1.5)),
                              lang="pt-br", clause_pause=clause)
        pieces.append(pitch(_trim(np.asarray(a, dtype=np.float32), sr), sr, p["pitch_st"]))
        if p["pause_ms"]:
            pieces.append(np.zeros(sr * p["pause_ms"] // 1000, dtype=np.float32))
    return (np.concatenate(pieces) if pieces else np.zeros(0, np.float32)), sr
