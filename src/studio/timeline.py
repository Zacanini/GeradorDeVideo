"""Linha do tempo de um clip com cortes internos (`remove`).

O clip vai de `start` a `end` no original. Os trechos de `remove` são tirados; o que sobra (`keep`) é
emendado. Tudo que tem tempo (palavras da legenda, B-roll, zoom) precisa ser mapeado do original para a
linha do tempo final. Tempos sempre em ms inteiros.
"""

from __future__ import annotations

MIN_KEEP_MS = 150  # pedaço mantido menor que isso some (vira parte do corte vizinho)


def keep_segments(start: int, end: int, remove: list) -> list[tuple[int, int]]:
    """Trechos mantidos [(a, b)] em ms do original, em ordem."""
    cuts = sorted((max(start, int(_get(r, "start_ms"))), min(end, int(_get(r, "end_ms")))) for r in remove)
    cuts = [(a, b) for a, b in cuts if b > a]
    keep: list[tuple[int, int]] = []
    cur = start
    for a, b in cuts:
        if a > cur:
            keep.append((cur, a))
        cur = max(cur, b)
    if cur < end:
        keep.append((cur, end))
    keep = [(a, b) for a, b in keep if b - a >= MIN_KEEP_MS] or [(start, end)]
    return keep


def _get(obj, key):
    return obj[key] if isinstance(obj, dict) else getattr(obj, key)


def total_ms(keep: list[tuple[int, int]]) -> int:
    return sum(b - a for a, b in keep)


def map_time(t: int, keep: list[tuple[int, int]]) -> int | None:
    """Tempo do original -> tempo final. None se cair num trecho cortado."""
    acc = 0
    for a, b in keep:
        if a <= t < b:
            return acc + (t - a)
        acc += b - a
    return None


def map_words(words: list[dict], clip_start: int, keep: list[tuple[int, int]]) -> list[dict]:
    """Palavras com tempos relativos ao início do clip (sem cortes) -> tempos finais.

    Palavra cujo meio caiu num corte é descartada (vício, repetição). As bordas são aparadas ao pedaço
    mantido onde a palavra está.
    """
    out = []
    for w in words:
        s, e = w["start_ms"] + clip_start, w["end_ms"] + clip_start
        mid = (s + e) // 2
        acc = 0
        for a, b in keep:
            if a <= mid < b:
                ns = acc + max(s, a) - a
                ne = acc + min(e, b) - a
                out.append({**w, "start_ms": ns, "end_ms": max(ne, ns + 60)})
                break
            acc += b - a
    return out


def cut_points(keep: list[tuple[int, int]]) -> list[int]:
    """Instantes (linha final) em que há uma emenda."""
    pts, acc = [], 0
    for a, b in keep[:-1]:
        acc += b - a
        pts.append(acc)
    return pts


def map_time_forward(t: int, keep: list[tuple[int, int]]) -> int:
    """Como map_time, mas um instante cortado vai para o começo do próximo pedaço mantido."""
    acc = 0
    for a, b in keep:
        if t < b:
            return acc + max(0, t - a)
        acc += b - a
    return acc
