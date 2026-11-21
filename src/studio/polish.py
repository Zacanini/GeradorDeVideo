"""`studio polish`: modo short-polish. Vídeo curto cru -> plano com cortes de pausas, vícios e repetições.

Fluxo: (ingest) -> polish [cria plan/edit_plan.json se não existir, legenda large-v3 do vídeo todo,
calcula `remove`] -> o agente revisa título/cortes -> draft (emenda, zoom, legenda, cor, áudio).

Regras de corte (determinísticas, explicadas em `reason`):
- pausa: silêncio > MAX_PAUSE_MS entre palavras ou bloco de energia baixa >= SILENCE_RUN_MS
  (mantém KEEP_MS de respiro em cada lado);
- vicio:<p>: interjeições de hesitação (éh, ãh, hum...). "é"/"a" só quando arrastados e isolados;
- repeticao:<p>: mesma palavra dita duas vezes seguidas ("eu eu"): sai a primeira.
"""

from __future__ import annotations

import re
import unicodedata

from studio.candidates import audio_energy_db
from studio.captions import captions, load_plan
from studio.contracts import Clip, Cut, EditPlan, MediaInfo, Transcript
from studio.project import Project, StudioError, read_model, write_json
from studio.timeline import keep_segments, total_ms

MAX_PAUSE_MS = 350
SILENCE_RUN_MS = 450
KEEP_MS = 120
HEAD_KEEP_MS = 150
TAIL_KEEP_MS = 350
MIN_CUT_MS = 150
FILLERS = {"eh", "ehh", "ah", "ahh", "ahn", "aham", "ham", "hum", "humm", "hm", "hmm", "uh", "uhm", "um",
           "ã", "ãh", "ãã", "hã", "éh", "éé"}
SOFT_FILLERS = {"é", "a", "e", "o"}  # só vício quando arrastado e isolado por pausas
SOFT_MIN_MS = 450
SOFT_GAP_MS = 200
REPEAT_MAX_GAP_MS = 300


def _norm(text: str) -> str:
    t = re.sub(r"[^\wà-ü]", "", text.lower(), flags=re.UNICODE)
    return unicodedata.normalize("NFC", t)


def silence_runs(energy: list[float] | None, start: int, end: int) -> list[tuple[int, int]]:
    """Blocos de 100 ms abaixo do limiar de silêncio (relativo ao próprio trecho)."""
    if not energy:
        return []
    a, b = start // 100, min(len(energy), (end + 99) // 100)
    seg = energy[a:b]
    if len(seg) < 5:
        return []
    srt = sorted(seg)
    p5, p50 = srt[len(srt) // 20], srt[len(srt) // 2]
    thr = max(p5 + 6.0, p50 - 22.0)
    runs, run_start = [], None
    for i, e in enumerate(seg + [999.0]):
        if e < thr and run_start is None:
            run_start = i
        elif e >= thr and run_start is not None:
            if (i - run_start) * 100 >= SILENCE_RUN_MS:
                runs.append(((a + run_start) * 100, (a + i) * 100))
            run_start = None
    return runs


def find_cuts(words: list[dict], start: int, end: int, energy: list[float] | None = None) -> list[dict]:
    """Calcula os trechos a remover (ms do original) com o motivo de cada um."""
    words = sorted((w for w in words if start <= w["start_ms"] < end), key=lambda w: w["start_ms"])
    cuts: list[dict] = []

    def add(a: int, b: int, reason: str) -> None:
        a, b = max(start, a), min(end, b)
        if b - a >= MIN_CUT_MS:
            cuts.append({"start_ms": a, "end_ms": b, "reason": reason})

    if not words:
        return []
    add(start, words[0]["start_ms"] - HEAD_KEEP_MS, "pausa")
    add(words[-1]["end_ms"] + TAIL_KEEP_MS, end, "pausa")
    for a, b in zip(words, words[1:]):
        if b["start_ms"] - a["end_ms"] > MAX_PAUSE_MS:
            add(a["end_ms"] + KEEP_MS, b["start_ms"] - KEEP_MS, "pausa")
    for s, e in silence_runs(energy, start, end):
        add(s + KEEP_MS, e - KEEP_MS, "pausa")

    for i, w in enumerate(words):
        n = _norm(w["text"])
        prev_gap = w["start_ms"] - words[i - 1]["end_ms"] if i else 10_000
        next_gap = words[i + 1]["start_ms"] - w["end_ms"] if i + 1 < len(words) else 10_000
        soft = (n in SOFT_FILLERS and w["end_ms"] - w["start_ms"] >= SOFT_MIN_MS
                and prev_gap >= SOFT_GAP_MS and next_gap >= SOFT_GAP_MS)
        if n in FILLERS or soft:
            add(w["start_ms"] - min(60, max(prev_gap, 0) // 2), w["end_ms"] + min(60, max(next_gap, 0) // 2),
                f"vicio:{w['text'].strip()}")
        elif (i + 1 < len(words) and n and n == _norm(words[i + 1]["text"]) and next_gap <= REPEAT_MAX_GAP_MS
              and not re.search(r"[,.;:!?…]$", w["text"].strip())):  # "encantado, encantado" é ênfase, não tropeço
            add(w["start_ms"], words[i + 1]["start_ms"], f"repeticao:{w['text'].strip()}")

    # junta cortes sobrepostos ou quase encostados (o que sobraria entre eles é curto demais)
    cuts.sort(key=lambda c: c["start_ms"])
    merged: list[dict] = []
    for c in cuts:
        if merged and c["start_ms"] - merged[-1]["end_ms"] < MIN_CUT_MS:
            m = merged[-1]
            m["end_ms"] = max(m["end_ms"], c["end_ms"])
            if c["reason"] not in m["reason"].split("+"):
                m["reason"] += "+" + c["reason"]
        else:
            merged.append(dict(c))
    return merged


def _default_plan(project: Project, duration_ms: int) -> EditPlan:
    job = project.job()
    title = re.sub(r"[^\w\s,.!?:áéíóúâêôãõçÁÉÍÓÚÂÊÔÃÕÇ-]", "", (job.origin or {}).get("title", "")).strip()
    return EditPlan(project=project.slug, framing="face-auto", caption_style="karaoke", zoom="auto",
                    pad_in_ms=0, pad_out_ms=0,
                    clips=[Clip(id="polido", source_in_ms=0, source_out_ms=duration_ms,
                                title=(title or project.slug)[:60],
                                rationale="short-polish: vídeo inteiro, sem pausas e vícios")])


def polish(slug: str, clip_id: str | None = None, force: bool = False) -> dict:
    project = Project(slug).require()
    plan_path = project.path("plan", "edit_plan.json")
    created = False
    if not plan_path.exists():
        media = read_model(project.path("analysis", "media.json"), MediaInfo)
        write_json(plan_path, _default_plan(project, media.duration_ms))
        created = True
    caps = captions(slug, clip_id=clip_id, force=force)
    plan: EditPlan = load_plan(project)
    energy = audio_energy_db(project.path("analysis", "audio_16k.wav"))
    out = []
    for clip in [c for c in plan.clips if clip_id in (None, c.id)]:
        start = max(0, clip.source_in_ms - plan.pad_in_ms)
        end = clip.source_out_ms + plan.pad_out_ms
        tr = read_model(project.path("plan", "clips", clip.id, "captions_raw.json"), Transcript)
        words = [{"text": w.text, "start_ms": w.start_ms, "end_ms": w.end_ms}
                 for s in tr.segments if not s.suspect for w in s.words if w.text.strip()]
        cuts = find_cuts(words, start, end, energy)
        clip.remove = [Cut(**c) for c in cuts]
        keep = keep_segments(start, end, cuts)
        by_reason: dict[str, int] = {}
        for c in cuts:
            for r in c["reason"].split("+"):
                k = r.split(":")[0]
                by_reason[k] = by_reason.get(k, 0) + 1
        out.append({"clip": clip.id, "cuts": len(cuts), "by_reason": by_reason,
                    "before_s": round((end - start) / 1000, 1), "after_s": round(total_ms(keep) / 1000, 1),
                    "words": [c for c in cuts if not c["reason"].startswith("pausa")][:12]})
    write_json(plan_path, EditPlan.model_validate(plan.model_dump()))
    if not out:
        raise StudioError(f"clip não encontrado: {clip_id}")
    return {"project": slug, "plan_created": created, "clips": out,
            "captions_cached": [c.get("cached") for c in caps["clips"]],
            "next": "revise title/remove em plan/edit_plan.json e rode `studio draft`"}
