"""Conversões de tempo com inteiros e fps racional.

Regra do projeto: tempos críticos são inteiros (ms ou frames). fps é sempre Fraction
(ex.: 30000/1001), nunca float.
"""

from __future__ import annotations

from fractions import Fraction


def parse_fps(value: str | int | Fraction) -> Fraction:
    """Converte '30000/1001', '25', 30 ou Fraction em Fraction > 0."""
    if isinstance(value, Fraction):
        fps = value
    elif isinstance(value, int):
        fps = Fraction(value)
    else:
        text = value.strip()
        if "/" in text:
            num, den = text.split("/", 1)
            if int(den) == 0:
                raise ValueError(f"fps inválido: {value!r}")
            fps = Fraction(int(num), int(den))
        else:
            fps = Fraction(text)
    if fps <= 0:
        raise ValueError(f"fps inválido: {value!r}")
    return fps


def ms_to_frame(ms: int, fps: Fraction) -> int:
    """Frame que contém o instante `ms` (floor). Exato para fps racional."""
    if ms < 0:
        raise ValueError("ms negativo")
    return (ms * fps.numerator) // (1000 * fps.denominator)


def frame_to_ms(frame: int, fps: Fraction) -> int:
    """Início do frame em ms (floor)."""
    if frame < 0:
        raise ValueError("frame negativo")
    return (frame * 1000 * fps.denominator) // fps.numerator


def seconds_to_ms(seconds: float) -> int:
    """Converte segundos (float vindo de ferramentas externas) para ms inteiros, arredondando."""
    return int(round(seconds * 1000))


def ms_to_srt(ms: int) -> str:
    """00:01:02,345"""
    h, rem = divmod(ms, 3_600_000)
    m, rem = divmod(rem, 60_000)
    s, milli = divmod(rem, 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{milli:03d}"


def ms_to_clock(ms: int) -> str:
    """Formato compacto para agentes: mm:ss ou h:mm:ss."""
    total_s = ms // 1000
    h, rem = divmod(total_s, 3600)
    m, s = divmod(rem, 60)
    return f"{h}:{m:02d}:{s:02d}" if h else f"{m:02d}:{s:02d}"
