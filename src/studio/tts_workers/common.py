"""Utilidades sem dependência do studio (rodam em qualquer venv de TTS)."""

from __future__ import annotations

import re

MAX_CHARS = 240  # trechos curtos: modelos autorregressivos perdem a mão em textos longos


def chunks(text: str, max_chars: int = MAX_CHARS) -> list[str]:
    """Quebra em frases (e, se preciso, em vírgulas) sem passar de `max_chars`."""
    out: list[str] = []
    for sent in re.split(r"(?<=[.!?…])\s+", text.strip()):
        if not sent:
            continue
        if len(sent) <= max_chars:
            out.append(sent)
            continue
        cur = ""
        for part in re.split(r"(?<=[,;:])\s+", sent):
            if cur and len(cur) + 1 + len(part) > max_chars:
                out.append(cur)
                cur = part
            else:
                cur = f"{cur} {part}".strip()
        if cur:
            out.append(cur)
    return out


def join(pieces, sr: int, gap_ms: int = 180):
    import numpy as np

    gap = np.zeros(int(sr * gap_ms / 1000), dtype=np.float32)
    out = []
    for i, p in enumerate(pieces):
        if i:
            out.append(gap)
        out.append(np.asarray(p, dtype=np.float32).reshape(-1))
    return np.concatenate(out) if out else np.zeros(1, dtype=np.float32)
