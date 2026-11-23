"""Prosódia da narração (Kokoro): ritmo, pausas e intenção por frase, sem exagero.

O Kokoro não tem controle de emoção. O que dá vida é o que um locutor faz entre e dentro das frases:
- cada frase é sintetizada sozinha, com velocidade própria;
- perguntas um pouco mais lentas, exclamações um pouco mais vivas;
- frases curtas e de impacto mais pausadas, frases longas um pouco mais corridas;
- pausas medidas depois de ponto, reticências, dois-pontos e travessão;
- micro-variação determinística (±1,5%), para o ritmo não soar de máquina;
- o "clima" (`mood`) da cena escala velocidade e pausas;
- a última frase do vídeo fecha mais devagar.
"""

from __future__ import annotations

import re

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
}
PAUSE_MS = {".": 280, "!": 260, "?": 340, "…": 560, ":": 240, "—": 300}
_SPLIT = re.compile(r"(\.\.\.|…|[.!?:]|\s[—–]\s)(?=\s+[\"“(]?[A-ZÀ-Ý0-9¿¡])")


def _hash01(s: str) -> float:
    h = 2166136261
    for ch in s.encode("utf-8"):
        h = ((h ^ ch) * 16777619) & 0xFFFFFFFF
    return h / 0xFFFFFFFF


def plan(text: str, mood: str = "neutral", last: bool = False) -> list[dict]:
    """Frases da fala com velocidade relativa e pausa depois (ms)."""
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
        out.append({"text": chunk, "speed": round(k, 4),
                    "pause_ms": 0 if final else round(PAUSE_MS.get(mark, 260) * pscale)})
    return out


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


def synth(kokoro, text: str, voice, speed: float, mood: str = "neutral", last: bool = False) -> tuple[np.ndarray, int]:
    """Fala inteira da cena: frase por frase, com a velocidade e as pausas do plano."""
    clause = MOODS.get(mood, MOODS["neutral"])[2]
    pieces, sr = [], 24000
    for p in plan(text, mood, last):
        a, sr = kokoro.create(p["text"], voice=voice, speed=float(np.clip(speed * p["speed"], 0.6, 1.5)),
                              lang="pt-br", clause_pause=clause)
        pieces.append(_trim(np.asarray(a, dtype=np.float32), sr))
        if p["pause_ms"]:
            pieces.append(np.zeros(sr * p["pause_ms"] // 1000, dtype=np.float32))
    return (np.concatenate(pieces) if pieces else np.zeros(0, np.float32)), sr
