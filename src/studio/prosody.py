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
  do começo ao fim. No clima `playful` (piada) há uma pausa de comédia antes do arremate;
- curva de pergunta e exclamação (sempre, todas as vozes): o Kokoro fecha toda frase caindo o tom, até as
  perguntas. Medimos o tom (F0) da frase e o corrigimos até uma curva-alvo:
  pergunta de sim/não sobe na última sílaba tônica; pergunta com qual/quem/como... começa alta e sobe um pouco no
  fim; exclamação ganha um pico no começo e fecha firme. A correção é feita misturando versões da frase
  alinhadas no tempo, com o tom deslocado em passos de meio semitom (rubberband, formantes preservados).
"""

from __future__ import annotations

import re
import subprocess
import tempfile
from pathlib import Path

import numpy as np

VERSION = 4   # v2/v3 (curva de pergunta) reprovadas pelo usuário em 2026-11-24: voz original
# Curva de pergunta/exclamação: DESLIGADA. O usuário ouviu as duas versões (forte e suave) e preferiu a voz original
# do Kokoro ("as editadas estão inviáveis"). O código fica para referência; não ligue sem o ok dele.
CURVES = False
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
# O rubberband deixa a voz fina e metalizada acima de ~1 semitom (usuário, 2026-11-30): o desvio é limitado.
PITCH_CAP_ST = 0.8
# pronúncia: só o texto que vai para a voz muda; a legenda continua com a grafia do roteiro (script_spelling).
# Marca/nome que o Kokoro lê errado -> grafia fonética. Usuário, 2026-12-10: "Nvidia" saía "Vidía" (N mudo).
PRONUNCIA = {"Nvidia": "Êni vídia",
             # Guerra do Paraguai (2026-12-12): nomes estrangeiros que o Kokoro lê como português
             "Lynch": "Lintch", "Hayes": "Rêis", "Rutherford": "Râderford", "Taunay": "Tonê", "d'Eu": "dêu",
             "Ñu": "Nhú", "Pilcomayo": "Pilcomáio", "Misiones": "Missiônes", "Cotegipe": "Cotejípe"}
_PRON = re.compile(r"\b(" + "|".join(map(re.escape, PRONUNCIA)) + r")\b", re.I)


def falado(text: str) -> str:
    """Texto como deve ser FALADO (aplica PRONUNCIA)."""
    low = {k.lower(): v for k, v in PRONUNCIA.items()}
    return _PRON.sub(lambda m: low[m.group(1).lower()], text)
COMIC_BEAT = 1.9   # playful: a pausa antes do arremate (última frase) cresce
# perguntas abertas (começam com estas palavras, depois de conectivos como "e", "mas", "então")
WH = ("qual", "quais", "quem", "como", "onde", "aonde", "quando", "quanto", "quanta", "quantos", "quantas",
      "por que", "porque", "pra que", "para que", "o que", "que", "cadê", "de que", "em que", "será")
_LEAD = re.compile(r"^(?:[\"“(¿¡\s]|e\s|mas\s|então,?\s|agora,?\s|já\s|afinal,?\s)+", re.I)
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
            st = round(max(-PITCH_CAP_ST, min(PITCH_CAP_ST, st * tone)), 2)
        out.append({"text": chunk, "speed": round(k, 4), "pause_ms": pause, "pitch_st": st,
                    "curve": kind(chunk, mark)})
    return out


def kind(chunk: str, mark: str) -> str | None:
    """Curva da frase: "sim-nao" (pergunta fechada), "aberta" (qual/quem/como...), "exclamacao" ou None."""
    if mark == "!":
        return "exclamacao"
    if mark != "?":
        return None
    head = _LEAD.sub("", chunk.strip()).lower()
    return "aberta" if any(head == w or head.startswith(w + " ") or head.startswith(w + ",") for w in WH) else "sim-nao"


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


HOP = 0.01


def f0_track(a: np.ndarray, sr: int, lo: int = 65, hi: int = 320) -> np.ndarray:
    """Tom (Hz) a cada 10 ms por autocorrelação; 0 onde não há voz."""
    n, h = int(0.04 * sr), int(HOP * sr)
    peak = float(np.abs(a).max()) or 1.0
    out = []
    for i in range(0, max(0, len(a) - n), h):
        x = a[i:i + n] - a[i:i + n].mean()
        if np.sqrt((x ** 2).mean()) < 0.03 * peak:
            out.append(0.0)
            continue
        c = np.correlate(x, x, "full")[n - 1:]
        l0, l1 = sr // hi, sr // lo
        k = l0 + int(np.argmax(c[l0:l1]))
        out.append(sr / k if c[k] > 0.35 * c[0] else 0.0)
    return np.array(out)


def _semitones(f: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Contorno em semitons relativo à mediana da frase, sem saltos de oitava, interpolado nos trechos sem voz."""
    v = f > 0
    if v.sum() < 5:
        return np.zeros(len(f)), v
    s = np.zeros(len(f))
    s[v] = 12 * np.log2(f[v] / np.median(f[v]))
    v = v & (np.abs(s) < 7)                      # erro de oitava do rastreador
    idx = np.arange(len(f))
    s = np.interp(idx, idx[v], s[v]) if v.any() else s
    k = 5                                         # mediana móvel de 50 ms
    pad = np.pad(s, k // 2, mode="edge")
    s = np.array([np.median(pad[i:i + k]) for i in range(len(s))])
    return s, v


def curve_shift(a: np.ndarray, sr: int, curve: str, strength: float = 1.0) -> np.ndarray:
    """Deslocamento de tom (semitons, por quadro de 10 ms) que leva o contorno da frase à curva-alvo."""
    f = f0_track(a, sr)
    s, v = _semitones(f)
    if not v.any():
        return np.zeros(len(f))
    vi = np.flatnonzero(v)
    t0, t1 = vi[0], vi[-1]                        # trecho com voz
    n = len(f)
    t = np.arange(n)
    shift = np.zeros(n)
    tail = int(min(0.42, max(0.24, (t1 - t0) * HOP * 0.3)) / HOP)   # última sílaba tônica até o fim da voz
    tr = max(t0, t1 - tail)
    if curve in ("sim-nao", "aberta"):
        rise = 2.2 if curve == "sim-nao" else 1.0   # v3 (usuário: v2 soava como gás hélio): subida curta, a partir
                                                     # do tom em que a sílaba tônica começa
        u = np.clip((t - tr) / max(1, t1 - tr), 0, 1)
        target = s[tr] + rise * u ** 1.4              # sobe acelerando, sem brigar com a queda inteira do modelo
        shift = np.where(t >= tr, target - s, 0.0)
        shift[t > t1] = shift[t1]
        if curve == "aberta":                      # palavra interrogativa alta no começo
            head = int(0.32 * (t1 - t0)) + t0
            shift += 1.2 * np.clip(1 - (t - t0) / max(1, head - t0), 0, 1)
    elif curve == "exclamacao":
        pk = t0 + 0.3 * (t1 - t0)
        shift = 1.4 * np.exp(-(((t - pk) / max(1.0, 0.22 * (t1 - t0))) ** 2)) + 0.4
        shift[t > tr] = np.maximum(0.0, shift[t > tr] - 0.6)
    shift = np.clip(shift * strength, -1.5, 3.5)   # acima de ~3,5 semitons a voz vira "gás hélio"
    w = np.ones(7) / 7                            # suaviza (70 ms)
    return np.convolve(np.pad(shift, 3, mode="edge"), w, "valid")


def bend(a: np.ndarray, sr: int, shift: np.ndarray) -> np.ndarray:
    """Aplica um deslocamento de tom que varia no tempo: versões alinhadas em passos de meio semitom, misturadas."""
    if not len(a) or np.abs(shift).max() < 0.1:
        return a
    import soundfile as sf
    st = np.interp(np.arange(len(a)) / sr, np.arange(len(shift)) * HOP + 0.02, shift)
    g = 0.5
    lo = np.floor(st / g) * g
    w = np.clip(((st - lo) / g - 0.5) * 5 + 0.5, 0, 1)   # troca rápida de versão: misturar muito tempo ondula
    out = np.zeros_like(a)
    tmp = Path("/scratch") if Path("/scratch").is_dir() else None
    with tempfile.TemporaryDirectory(dir=tmp) as d:
        src = Path(d) / "a.wav"
        sf.write(str(src), a, sr, subtype="FLOAT")
        for lv in sorted(set(np.round(np.concatenate([lo, lo + g]) / g) * g)):
            m0, m1 = np.isclose(lo, lv), np.isclose(lo + g, lv)
            if not (m0.any() or m1.any()):
                continue
            if abs(lv) < 1e-6:
                v = a
            else:
                dst = Path(d) / f"v{lv:+.1f}.wav"
                subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(src), "-af",
                                f"rubberband=pitch={2 ** (lv / 12):.5f}:formant=preserved:pitchq=quality",
                                "-c:a", "pcm_f32le", str(dst)], check=True)
                v = sf.read(str(dst), dtype="float32")[0][:len(a)]
                v = np.pad(v, (0, len(a) - len(v)))
            out[m0] += (1 - w[m0]) * v[m0]
            out[m1] += w[m1] * v[m1]
    return out.astype(np.float32)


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
    for p in plan(falado(text), mood, last, tone):
        a, sr = kokoro.create(p["text"], voice=voice, speed=float(np.clip(speed * p["speed"], 0.6, 1.5)),
                              lang="pt-br", clause_pause=clause)
        a = _trim(np.asarray(a, dtype=np.float32), sr)
        if CURVES and p["curve"]:
            a = bend(a, sr, curve_shift(a, sr, p["curve"]))
        pieces.append(pitch(a, sr, p["pitch_st"]))
        if p["pause_ms"]:
            pieces.append(np.zeros(sr * p["pause_ms"] // 1000, dtype=np.float32))
    return (np.concatenate(pieces) if pieces else np.zeros(0, np.float32)), sr
