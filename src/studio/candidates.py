"""`studio candidates`: janelas candidatas a corte, com score explicável (sem LLM).

v2: ritmo, fala contínua e energia vocal são comparados com a distribuição do próprio vídeo (percentil),
para separar trechos mesmo em conversas onde tudo parece "bom" em termos absolutos.

Heurísticas são deliberadamente simples e transparentes. Elas pré-filtram; quem escolhe é o agente,
lendo `analysis/candidates.md` (compacto) e, se preciso, trechos de `transcript.txt`.
"""

from __future__ import annotations

import bisect
import re
import unicodedata
from dataclasses import dataclass

from pydantic import Field

from studio.contracts import Transcript, _Model
from studio.project import Project, StudioError, cache_key, file_hash, read_model, record_step, step_is_fresh, write_json
from studio.timecode import ms_to_clock

# Começar com estas palavras costuma depender de contexto anterior
CONTEXT_STARTERS = {"e", "mas", "então", "entao", "aí", "ai", "porque", "que", "isso", "esse", "essa",
                    "daí", "dai", "tipo", "né", "ne", "ou", "pois", "também", "tambem", "só", "so"}
HOOK_PATTERNS = [r"\?", r"\bvoc[eê]\b", r"\bsabia\b", r"\bsegredo\b", r"\bnunca\b", r"\bningu[eé]m\b",
                 r"\bdif[ií]cil\b", r"\bimposs[ií]vel\b", r"\berr[oa]\b", r"\bpegadinha\b", r"\btruque\b",
                 r"\bolha\b", r"\bpresta aten[cç][aã]o\b", r"\bpor que\b", r"\bimagina\b",
                 r"\bo problema\b", r"\ba verdade\b", r"\bmaior\b", r"\bprimeir[oa] vez\b",
                 r"\bhist[oó]ria\b", r"\bincr[ií]vel\b"]
PAYOFF_PATTERNS = [r"\bresposta\b", r"\bletra [a-e]\b", r"\bgabarito\b", r"\bexatamente\b", r"\bperfeito\b",
                   r"\bentendeu\b", r"\bsacou\b", r"\bpronto\b", r"\bresultado\b", r"\bfinal\b"]


class Candidate(_Model):
    id: str
    start_ms: int
    end_ms: int
    duration_ms: int
    score: float
    reasons: list[str]
    features: dict[str, float]
    first_line: str
    last_line: str
    text: str = Field(description="texto completo do trecho (para o agente ler só se necessário)")
    status: str = "proposed"


class CandidateSet(_Model):
    schema_version: int = 1
    source_transcript: str
    params: dict
    candidates: list[Candidate]


@dataclass
class Sentence:
    start_ms: int
    end_ms: int
    text: str
    words: int


def _norm(s: str) -> str:
    return unicodedata.normalize("NFC", s.strip().lower())


def build_sentences(tr: Transcript) -> list[Sentence]:
    """Junta segmentos até pontuação final (. ? !) para não cortar no meio da frase."""
    out: list[Sentence] = []
    buf: list = []
    for seg in tr.segments:
        if seg.suspect or not seg.text.strip():
            continue
        buf.append(seg)
        if re.search(r"[.?!…]['\")]*$", seg.text.strip()):
            out.append(Sentence(buf[0].start_ms, buf[-1].end_ms, " ".join(s.text.strip() for s in buf),
                                sum(max(len(s.words), len(s.text.split())) for s in buf)))
            buf = []
    if buf:
        out.append(Sentence(buf[0].start_ms, buf[-1].end_ms, " ".join(s.text.strip() for s in buf),
                            sum(max(len(s.words), len(s.text.split())) for s in buf)))
    return out


def _count(patterns: list[str], text: str) -> int:
    t = _norm(text)
    return sum(len(re.findall(p, t)) for p in patterns)


def audio_energy_db(wav_path) -> list[float] | None:
    """Energia (dBFS) em blocos de 100 ms do áudio 16 kHz mono do ingest. None se o arquivo não existir."""
    import wave

    import numpy as np

    if wav_path is None or not wav_path.exists():
        return None
    with wave.open(str(wav_path), "rb") as w:
        sr = w.getframerate()
        a = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32) / 32768.0
    hop = sr // 10
    n = len(a) // hop
    if n == 0:
        return None
    rms = np.sqrt((a[: n * hop].reshape(n, hop) ** 2).mean(axis=1)) + 1e-6
    return (20 * np.log10(rms)).round(1).tolist()


def raw_features(sents: list[Sentence], energy: list[float] | None = None) -> dict:
    """Medidas absolutas de uma janela; a nota final as compara com o resto do próprio vídeo."""
    start, end = sents[0].start_ms, sents[-1].end_ms
    dur_s = max((end - start) / 1000, 0.1)
    text = " ".join(s.text for s in sents)
    words = sum(s.words for s in sents)
    gaps = [max(0, b.start_ms - a.end_ms) for a, b in zip(sents, sents[1:])]
    first_word = re.sub(r"[^\wà-ú]", "", _norm(sents[0].text).split(" ")[0]) if sents[0].text else ""
    opening = " ".join(s.text for s in sents[:2])
    closing = " ".join(s.text for s in sents[-2:])
    f = {
        "duration_s": round(dur_s, 1),
        "words_per_s": round(words / dur_s, 2),
        "speech_ratio": round(min(1.0, sum(s.end_ms - s.start_ms for s in sents) / 1000 / dur_s), 2),
        "long_pauses": float(sum(1 for g in gaps if g > 1200)),
        "hook_signals_opening": float(_count(HOOK_PATTERNS, opening)),
        "payoff_signals_closing": float(_count(PAYOFF_PATTERNS, closing)),
        "questions": float(text.count("?")),
        "numbers": float(len(re.findall(r"\d+", text))),
        "context_dependent_start": 1.0 if first_word in CONTEXT_STARTERS else 0.0,
        "_first_word": first_word,
    }
    if energy:
        blk = [e for e in energy[start // 100 : end // 100 + 1] if e > -55]  # só blocos com som
        if blk:
            blk.sort()
            f["energy_db"] = round(blk[int(len(blk) * 0.75)], 1)  # p75: ênfase, não só média
            mean = sum(blk) / len(blk)
            f["dynamics_db"] = round((sum((e - mean) ** 2 for e in blk) / len(blk)) ** 0.5, 1)
    return f


def _pct(sorted_vals: list[float], v: float) -> float:
    """Posição de v entre os valores do vídeo (0 = menor, 1 = maior)."""
    if len(sorted_vals) < 2:
        return 0.5
    mid = (bisect.bisect_left(sorted_vals, v) + bisect.bisect_right(sorted_vals, v) - 1) / 2  # empates: posto médio
    return max(0.0, mid) / (len(sorted_vals) - 1)


RELATIVE = {  # medida: (peso, motivo quando alta, motivo quando baixa)
    "energy_db": (10, "voz mais enfática que {p}% do vídeo", "voz mais baixa que a média do vídeo"),
    "dynamics_db": (6, "entonação variada (acima de {p}% do vídeo)", "entonação monótona para este vídeo"),
    "speech_ratio": (8, "fala contínua (acima de {p}% do vídeo)", "muito silêncio para este vídeo"),
    "words_per_s": (5, "ritmo mais rápido que {p}% do vídeo", "ritmo mais lento que a média do vídeo"),
    "hook_signals_opening": (8, "abertura com mais gancho que {p}% do vídeo", None),
    "payoff_signals_closing": (6, "fecha com resolução (acima de {p}% do vídeo)", None),
    "questions": (3, "mais perguntas que {p}% do vídeo", None),
    "numbers": (2, "mais dados concretos que {p}% do vídeo", None),
}


def score_relative(f: dict, dist: dict[str, list[float]]) -> tuple[float, list[str]]:
    reasons: list[str] = []
    score = 50.0
    for key, (w, hi, lo) in RELATIVE.items():
        if key not in f or key not in dist:
            continue
        p = _pct(dist[key], f[key])
        score += w * (p - 0.5) * 2
        if p >= 0.8:
            reasons.append(hi.format(p=int(p * 100)))
        elif p <= 0.2 and lo:
            reasons.append(lo)
    if f["words_per_s"] > 4.3:
        score -= 6
        reasons.append("fala rápida demais para legenda")
    if not dist:  # janela isolada, sem vídeo para comparar: sinais de texto em valor absoluto
        if f["hook_signals_opening"]:
            score += min(12, 6 * f["hook_signals_opening"])
            reasons.append("abertura com gancho (pergunta/desafio)")
        if f["payoff_signals_closing"]:
            score += min(10, 5 * f["payoff_signals_closing"])
            reasons.append("fecha com resolução/payoff")
    if f["context_dependent_start"]:
        score -= 12
        reasons.append(f"começa com '{f.get('_first_word', '')}' (pode depender de contexto)")
    if f["long_pauses"] >= 3:
        score -= 5
        reasons.append("várias pausas longas")
    if 30 <= f["duration_s"] <= 50:
        score += 4
        reasons.append("duração ideal 30–50 s")
    return round(score, 1), reasons


def score_window(sents: list[Sentence]) -> tuple[float, list[str], dict]:
    """Nota de uma janela isolada (sem comparação com o vídeo)."""
    f = raw_features(sents)
    score, reasons = score_relative(f, {})
    f.pop("_first_word", None)
    return score, reasons, f


def _overlap(a: Candidate, b: Candidate) -> float:
    inter = max(0, min(a.end_ms, b.end_ms) - max(a.start_ms, b.start_ms))
    return inter / min(a.duration_ms, b.duration_ms)


def propose(sents: list[Sentence], min_ms: int, max_ms: int, top: int, max_overlap: float,
            energy: list[float] | None = None) -> list[Candidate]:
    windows: list[tuple[list[Sentence], dict]] = []
    for i in range(len(sents)):
        for j in range(i, len(sents)):
            dur = sents[j].end_ms - sents[i].start_ms
            if dur > max_ms:
                break
            if dur < min_ms:
                continue
            window = sents[i : j + 1]
            windows.append((window, raw_features(window, energy)))
    # distribuição de cada medida no próprio vídeo: a nota é relativa, não absoluta
    dist = {k: sorted(f[k] for _, f in windows if k in f) for k in RELATIVE}
    raw: list[Candidate] = []
    for window, feats in windows:
        score, reasons = score_relative(feats, dist)
        feats.pop("_first_word", None)
        raw.append(Candidate(
            id="", start_ms=window[0].start_ms, end_ms=window[-1].end_ms,
            duration_ms=window[-1].end_ms - window[0].start_ms, score=score, reasons=reasons, features=feats,
            first_line=window[0].text[:160], last_line=window[-1].text[:160],
            text=" ".join(s.text for s in window)))
    raw.sort(key=lambda c: (-c.score, c.start_ms))
    chosen: list[Candidate] = []
    for c in raw:  # supressão de não-máximos: evita quase-duplicatas
        if all(_overlap(c, k) <= max_overlap for k in chosen):
            chosen.append(c)
        if len(chosen) >= top:
            break
    chosen.sort(key=lambda c: c.start_ms)
    for n, c in enumerate(chosen, 1):
        c.id = f"c{n:02d}"
    return chosen


def write_digest(path, cands: list[Candidate]) -> None:
    lines = ["# Candidatos (gerados por heurística; quem decide é o agente)", "",
             "Nota relativa ao próprio vídeo: 50 = média; tabela em ordem de nota.", "",
             "| id | trecho | dur | score | motivos |", "|---|---|---|---|---|"]
    for c in sorted(cands, key=lambda c: -c.score):
        lines.append(f"| {c.id} | {ms_to_clock(c.start_ms)}–{ms_to_clock(c.end_ms)} | {c.duration_ms // 1000}s "
                     f"| {c.score} | {'; '.join(c.reasons)} |")
    lines.append("")
    for c in cands:
        lines += [f"## {c.id} ({ms_to_clock(c.start_ms)}–{ms_to_clock(c.end_ms)})",
                  f"- início: {c.first_line}", f"- fim: {c.last_line}", ""]
    path.write_text("\n".join(lines), encoding="utf-8")


def candidates(slug: str, min_s: int = 25, max_s: int = 60, top: int = 15, max_overlap: float = 0.3,
               force: bool = False) -> dict:
    project = Project(slug).require()
    tpath = project.path("analysis", "transcript.json")
    if not tpath.exists():
        raise StudioError("transcript.json ausente: rode `studio transcribe` antes")
    out = project.path("analysis", "candidates.json")
    digest = project.path("analysis", "candidates.md")
    params = {"min_s": min_s, "max_s": max_s, "top": top, "max_overlap": max_overlap, "v": 3}
    inputs = {project.rel(tpath): file_hash(tpath)}
    wav = project.path("analysis", "audio_16k.wav")
    if wav.exists():
        inputs[project.rel(wav)] = file_hash(wav)
    key = cache_key(inputs, params, {})
    if not force and step_is_fresh(project, "candidates", key):
        return {"project": slug, "cached": True, "digest": project.rel(digest)}
    with record_step(project, "candidates", key, inputs, params, {}) as ctx:
        tr = read_model(tpath, Transcript)
        sents = build_sentences(tr)
        energy = audio_energy_db(wav)
        cands = propose(sents, min_s * 1000, max_s * 1000, top, max_overlap, energy)
        write_json(out, CandidateSet(source_transcript=project.rel(tpath), params=params, candidates=cands))
        write_digest(digest, cands)
        ctx["outputs"] = [project.rel(out), project.rel(digest)]
        ctx["notes"] = f"sentences={len(sents)} candidates={len(cands)} audio_energy={energy is not None}"
    job = project.job()
    if job.status in ("ingested", "transcribed"):
        job.status = "candidates"
        project.save_job(job)
    return {"project": slug, "cached": False, "digest": project.rel(digest), "count": len(cands)}
