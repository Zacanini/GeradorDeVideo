"""`studio captions`: legenda precisa (large-v3) só nos trechos do edit_plan, em tempo relativo ao corte."""

from __future__ import annotations

import os
import re

from studio.contracts import Clip, EditPlan, Transcript
from studio.project import Project, StudioError, read_model, write_json
from studio.timecode import ms_to_srt
from studio.transcribe import transcribe

DECODE_MARGIN_MS = 600  # contexto extra para o modelo; palavras fora do corte são descartadas
MAX_WORDS = 3
MAX_CHARS = 18
GAP_BREAK_MS = 350


def clip_bounds(plan: EditPlan, clip: Clip) -> tuple[int, int]:
    start = max(0, clip.source_in_ms - plan.pad_in_ms)
    end = clip.source_out_ms + plan.pad_out_ms
    if end <= start:
        raise StudioError(f"clip {clip.id}: fim antes do início")
    return start, end


def load_plan(project: Project) -> EditPlan:
    path = project.path("plan", "edit_plan.json")
    if not path.exists():
        raise StudioError("plan/edit_plan.json ausente (o agente deve escrevê-lo a partir dos candidatos)")
    plan = read_model(path, EditPlan)
    ids = [c.id for c in plan.clips]
    if len(ids) != len(set(ids)):
        raise StudioError("ids de clip duplicados no edit_plan")
    return plan


def clip_words(tr: Transcript, start_ms: int, end_ms: int) -> list[dict]:
    """Palavras dentro de [start, end), em ms relativos ao início do corte, aparadas nas bordas."""
    words = []
    for seg in tr.segments:
        if seg.suspect:
            continue
        for w in seg.words:
            mid = (w.start_ms + w.end_ms) // 2
            if start_ms <= mid < end_ms and w.text.strip():
                s = max(w.start_ms, start_ms) - start_ms
                e = min(w.end_ms, end_ms) - start_ms
                words.append({"text": w.text.strip(), "start_ms": s, "end_ms": max(e, s + 60)})
    return words


STYLE_GROUPING = {"word-highlight": (3, 18), "karaoke": (2, 14), "minimal": (5, 30), "none": (5, 30)}
# formato wide (1920x1080): faixa de legenda larga, blocos maiores
WIDE_GROUPING = {"word-highlight": (6, 40), "karaoke": (4, 28), "minimal": (9, 56), "none": (9, 56)}


def group_words(words: list[dict], max_words: int = MAX_WORDS, max_chars: int = MAX_CHARS) -> list[dict]:
    """Agrupa em blocos curtos de legenda (padrão 3 palavras / 18 caracteres), quebrando em pausas e pontuação."""
    groups: list[dict] = []
    cur: list[dict] = []

    def flush():
        if cur:
            groups.append({"start_ms": cur[0]["start_ms"], "end_ms": cur[-1]["end_ms"], "words": list(cur)})
            cur.clear()

    for w in words:
        if cur:
            chars = sum(len(x["text"]) + 1 for x in cur) + len(w["text"])
            gap = w["start_ms"] - cur[-1]["end_ms"]
            # maiúscula no meio da fala = começo de frase (o Whisper às vezes omite o ponto)
            new_sentence = w["text"][:1].isupper() and w["text"] not in ("Enem", "ENEM", "Newton")
            if len(cur) >= max_words or chars > max_chars or gap > GAP_BREAK_MS or new_sentence:
                flush()
        cur.append(w)
        if re.search(r"[.?!…]$", w["text"]) or (w["text"].endswith(",") and len(cur) >= 2):
            flush()
    flush()
    # cada bloco fica na tela até o próximo começar (se a pausa for curta), evitando piscar
    for a, b in zip(groups, groups[1:]):
        if b["start_ms"] - a["end_ms"] < 600:
            a["end_ms"] = b["start_ms"]
    return groups


def write_srt(path, groups: list[dict]) -> None:
    lines = []
    for i, g in enumerate(groups, 1):
        text = " ".join(w["text"] for w in g["words"])
        lines += [str(i), f"{ms_to_srt(g['start_ms'])} --> {ms_to_srt(g['end_ms'])}", text, ""]
    path.write_text("\n".join(lines), encoding="utf-8")


def captions(slug: str, clip_id: str | None = None, model: str | None = None, force: bool = False) -> dict:
    project = Project(slug).require()
    plan = load_plan(project)
    model = model or os.environ.get("STUDIO_CAPTION_MODEL", "large-v3")
    clips = [c for c in plan.clips if clip_id in (None, c.id)]
    if not clips:
        raise StudioError(f"clip não encontrado: {clip_id}")
    results = []
    for clip in clips:
        start, end = clip_bounds(plan, clip)
        raw_rel = f"plan/clips/{clip.id}/captions_raw.json"
        raw = project.path(raw_rel)
        reuse = None
        if raw.exists() and not force:
            prev = read_model(raw, Transcript)
            # ajuste de ponto de corte dentro do trecho já transcrito: não re-transcreve
            if prev.model == model and prev.range_ms and prev.range_ms[0] <= start and prev.range_ms[1] >= end:
                reuse = prev
        if reuse is not None:
            tr, res = reuse, {"cached": True, "notes": "reaproveitado: novo trecho dentro do já transcrito"}
        else:
            res = transcribe(slug, model=model, start_ms=max(0, start - DECODE_MARGIN_MS),
                             end_ms=end + DECODE_MARGIN_MS, force=force, out_rel=raw_rel,
                             step_name=f"captions:{clip.id}")
            tr = read_model(raw, Transcript)
        words = clip_words(tr, start, end)
        if words:  # legenda começa com maiúscula mesmo quando o corte pega meio de frase
            words[0]["text"] = words[0]["text"][:1].upper() + words[0]["text"][1:]
        groups = group_words(words)
        out = project.path("plan", "clips", clip.id, "captions.json")
        write_json(out, {"clip": clip.id, "model": model, "clip_start_source_ms": start,
                         "duration_ms": end - start, "groups": groups})
        write_srt(project.path("plan", "clips", clip.id, "captions.srt"), groups)
        first = " ".join(w["text"] for w in words[:6])
        last = " ".join(w["text"] for w in words[-6:])
        results.append({"clip": clip.id, "cached": res.get("cached"), "words": len(words),
                        "groups": len(groups), "first_words": first, "last_words": last,
                        "transcribe_notes": res.get("notes")})
    return {"project": slug, "model": model, "clips": results}
