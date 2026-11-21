"""`studio candidates`: janelas candidatas a corte, com score explicável (sem LLM).

Heurísticas são deliberadamente simples e transparentes. Elas pré-filtram; quem escolhe é o agente,
lendo `analysis/candidates.md` (compacto) e, se preciso, trechos de `transcript.txt`.
"""

from __future__ import annotations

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
                 r"\bolha\b", r"\bpresta aten[cç][aã]o\b", r"\bpor que\b", r"\bcomo\b"]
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


def score_window(sents: list[Sentence]) -> tuple[float, list[str], dict[str, float]]:
    start, end = sents[0].start_ms, sents[-1].end_ms
    dur_s = (end - start) / 1000
    text = " ".join(s.text for s in sents)
    words = sum(s.words for s in sents)
    gaps = [max(0, b.start_ms - a.end_ms) for a, b in zip(sents, sents[1:])]
    long_pauses = sum(1 for g in gaps if g > 1200)
    first_word = re.sub(r"[^\wà-ú]", "", _norm(sents[0].text).split(" ")[0]) if sents[0].text else ""
    opening = " ".join(s.text for s in sents[:2])
    closing = " ".join(s.text for s in sents[-2:])

    f = {
        "duration_s": round(dur_s, 1),
        "words_per_s": round(words / max(dur_s, 1), 2),
        "long_pauses": long_pauses,
        "hook_signals_opening": _count(HOOK_PATTERNS, opening),
        "payoff_signals_closing": _count(PAYOFF_PATTERNS, closing),
        "questions": text.count("?"),
        "numbers": len(re.findall(r"\d+", text)),
        "context_dependent_start": 1.0 if first_word in CONTEXT_STARTERS else 0.0,
    }
    reasons: list[str] = []
    score = 50.0
    if f["hook_signals_opening"]:
        score += min(15, 6 * f["hook_signals_opening"])
        reasons.append("abertura com gancho (pergunta/desafio)")
    if f["payoff_signals_closing"]:
        score += min(12, 5 * f["payoff_signals_closing"])
        reasons.append("fecha com resolução/payoff")
    if 2.2 <= f["words_per_s"] <= 3.8:
        score += 8
        reasons.append("ritmo de fala bom")
    elif f["words_per_s"] < 1.6:
        score -= 10
        reasons.append("ritmo lento/muitos silêncios")
    if f["questions"] >= 2:
        score += 4
        reasons.append("diálogo com perguntas")
    if f["numbers"] >= 2:
        score += 3
        reasons.append("conteúdo concreto (números)")
    if f["context_dependent_start"]:
        score -= 12
        reasons.append(f"começa com '{first_word}' (pode depender de contexto)")
    if long_pauses >= 3:
        score -= 6
        reasons.append("várias pausas longas")
    if 30 <= dur_s <= 50:
        score += 4
        reasons.append("duração ideal 30–50 s")
    return round(score, 1), reasons, f


def _overlap(a: Candidate, b: Candidate) -> float:
    inter = max(0, min(a.end_ms, b.end_ms) - max(a.start_ms, b.start_ms))
    return inter / min(a.duration_ms, b.duration_ms)


def propose(sents: list[Sentence], min_ms: int, max_ms: int, top: int, max_overlap: float) -> list[Candidate]:
    raw: list[Candidate] = []
    for i in range(len(sents)):
        for j in range(i, len(sents)):
            dur = sents[j].end_ms - sents[i].start_ms
            if dur > max_ms:
                break
            if dur < min_ms:
                continue
            window = sents[i : j + 1]
            score, reasons, feats = score_window(window)
            raw.append(Candidate(
                id="", start_ms=window[0].start_ms, end_ms=window[-1].end_ms, duration_ms=dur,
                score=score, reasons=reasons, features=feats,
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
             "| id | trecho | dur | score | motivos |", "|---|---|---|---|---|"]
    for c in cands:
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
    params = {"min_s": min_s, "max_s": max_s, "top": top, "max_overlap": max_overlap, "v": 1}
    inputs = {project.rel(tpath): file_hash(tpath)}
    key = cache_key(inputs, params, {})
    if not force and step_is_fresh(project, "candidates", key):
        return {"project": slug, "cached": True, "digest": project.rel(digest)}
    with record_step(project, "candidates", key, inputs, params, {}) as ctx:
        tr = read_model(tpath, Transcript)
        sents = build_sentences(tr)
        cands = propose(sents, min_s * 1000, max_s * 1000, top, max_overlap)
        write_json(out, CandidateSet(source_transcript=project.rel(tpath), params=params, candidates=cands))
        write_digest(digest, cands)
        ctx["outputs"] = [project.rel(out), project.rel(digest)]
        ctx["notes"] = f"sentences={len(sents)} candidates={len(cands)}"
    job = project.job()
    if job.status in ("ingested", "transcribed"):
        job.status = "candidates"
        project.save_job(job)
    return {"project": slug, "cached": False, "digest": project.rel(digest), "count": len(cands)}
