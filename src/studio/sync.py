"""Sincronia fala × visual (`studio sync <slug>`): frase por frase, o que entra na tela e quando.

Depois de `narrate`, cruza as frases da narração (com os tempos reais das palavras) com todos os acontecimentos
visuais do roteiro: troca de cena, fotos (`shots`), ênfases (`say`), ações do cenário (`set.events`), ações do
boneco (`guide`), itens de lista/linha do tempo/gráfico e, no mapa, alfinetes, rota e cartão.

Alertas:
- `frase sem visual`: frase de 2,8 s ou mais em que nada novo acontece na tela;
- `fala fora do mapa`: frase de cena geo que não cita nenhum lugar (o mapa fica sem assunto: troque a frase de cena);
- `palavra não encontrada`: `at` que não aparece na fala (o evento caiu no tempo padrão, fora de sincronia);
- `cena com muitas ideias`: cena longa (> 9 s) com 3+ frases e um visual só.

Grava `plan/sync.md` (tabela para o agente e o usuário lerem) e devolve um resumo.
"""

from __future__ import annotations

import re

from studio.project import Project

SENT = re.compile(r"[^.!?…]+[.!?…]*")


def _sentences(text: str) -> list[str]:
    return [s.strip() for s in SENT.findall(text) if s.strip(" .!?…")]


def _scene_words(words: list[dict], t: dict) -> list[dict]:
    a, b = t["start_ms"], t["start_ms"] + t["dur_ms"]
    return [w for w in words if a <= w["start_ms"] < b]


def sentence_times(text: str, sw: list[dict], t: dict) -> list[tuple[str, float, float]]:
    """(frase, início s, fim s): fronteiras pela proporção de palavras (a transcrição pode juntar/separar palavras)."""
    sents = _sentences(text)
    if not sents:
        return []
    t0, t1 = t["start_ms"] / 1000, (t["start_ms"] + t["dur_ms"]) / 1000
    if not sw:
        step = (t1 - t0) / len(sents)
        return [(s, round(t0 + i * step, 2), round(t0 + (i + 1) * step, 2)) for i, s in enumerate(sents)]
    counts = [max(1, len(s.split())) for s in sents]
    total, acc, out = sum(counts), 0, []
    for s, c in zip(sents, counts):
        i0 = min(len(sw) - 1, round(acc / total * len(sw)))
        acc += c
        i1 = min(len(sw) - 1, max(i0, round(acc / total * len(sw)) - 1))
        out.append((s, round(sw[i0]["start_ms"] / 1000, 2), round(sw[i1]["end_ms"] / 1000, 2)))
    return out


def scene_events(script, sc, t: dict, words: list[dict]) -> tuple[list[tuple[float, str]], list[str]]:
    """Acontecimentos visuais da cena (s absolutos, descrição) e as palavras `at` que não foram achadas."""
    from studio.brief import item_cues, word_cue

    v, a, b = sc.visual, t["start_ms"], t["start_ms"] + t["dur_ms"]
    t0 = a / 1000
    ev = [(t0, f"entra a cena `{v.kind}`" + (f" ({v.set.name})" if v.kind == "set" and v.set else ""))]
    missing: list[str] = []

    def cue(word: str) -> float | None:
        c = word_cue(words, a, b, word) if word and words else None
        if word and c is None and words:
            missing.append(word)
        return c

    for sh in v.shots[1:]:
        c = cue(sh.at)
        if c is not None:
            ev.append((c - 0.25, f"foto `{sh.file.rsplit('/', 1)[-1]}`"))
    for s in sc.say:
        c = cue(s.at)
        if c is not None:
            ev.append((c, f"ênfase “{s.text.replace('*', '')}”"))
    if v.kind == "set" and v.set:
        for e in v.set.events:
            c = cue(e.at) if e.at else t0 + e.offset_s
            if c is not None:
                ev.append((c, f"cenário: {e.do}" + (f" “{e.text}”" if e.text else "")))
    for g in sc.guide:
        c = cue(g.at) if g.at else None
        if c is not None:
            ev.append((c, f"boneco: {g.act}" + (f" {g.show}" if g.show else "") + (f" {g.prop}" if g.prop else "")))
    seq = {"bullets": v.items, "timeline": v.items, "chart": v.items}.get(v.kind)
    if seq and words:
        for c, it in zip(item_cues(words, a, b, seq), seq):
            if c is not None:
                ev.append((c, f"item “{it}”"))
    if v.kind == "geo" and v.geo:
        g = v.geo
        labels = {r: (script.places[r].label if r in script.places and script.places[r].label else r) for r in
                  [*g.pins, *g.route, *([g.card_at] if g.card_at else [])]}
        for r in g.pins:
            c = item_cues(words, a, b, [labels[r]])[0] if words else None
            if c is not None:
                ev.append((c, f"mapa: alfinete {labels[r]}"))
        if len(g.route) > 1:
            end = item_cues(words, a, b, [labels[g.route[-1]]])[0] if words else None
            ev.append(((end if end is not None else t0 + 0.25), f"mapa: rota até {labels[g.route[-1]]}"
                       + ("" if end is not None else " (destino não falado: a rota ocupa a cena toda)")))
        if g.card:
            ev.append(((item_cues(words, a, b, [labels.get(g.card_at or "", "")])[0] if words and g.card_at else None)
                       or t0 + 1.2, "mapa: cartão"))
    return sorted(ev), missing


def check(script, timeline: list[dict], words: list[dict]) -> dict:
    from studio.brief import _norm

    rows, alerts = [], []
    place_words = set()
    for k, p in script.places.items():
        for w in (k, p.label or ""):
            place_words |= {_norm(x) for x in w.split() if len(x) > 2}
    for sc, t in zip(script.scenes, timeline):
        if not sc.narration.strip():
            continue
        sw = _scene_words(words, t)
        sents = sentence_times(sc.narration, sw, t)
        evs, missing = scene_events(script, sc, t, words)
        for w in missing:
            alerts.append({"cena": sc.id, "tipo": "palavra não encontrada", "detalhe": f"`at`: “{w}” não está na fala"})
        for s, a, b in sents:
            mine = [d for (c, d) in evs if a - 0.45 <= c <= b]
            rows.append({"cena": sc.id, "de": a, "ate": b, "frase": s, "visual": mine})
            if b - a >= 2.8 and not mine:
                alerts.append({"cena": sc.id, "tipo": "frase sem visual", "detalhe": f"{a:.1f}–{b:.1f}s “{s[:70]}”"})
            if sc.visual.kind == "geo" and not ({_norm(x) for x in s.split()} & place_words):
                alerts.append({"cena": sc.id, "tipo": "fala fora do mapa",
                               "detalhe": f"“{s[:70]}”: frase sem lugar; mostre-a com set/foto e deixe o mapa só para a viagem"})
        dur = t["dur_ms"] / 1000
        if dur > 9 and len(sents) >= 3 and len(evs) <= 1:
            alerts.append({"cena": sc.id, "tipo": "cena com muitas ideias",
                           "detalhe": f"{dur:.0f}s, {len(sents)} frases, 1 visual: divida a cena ou dê um visual por frase"})
    return {"rows": rows, "alerts": alerts}


def report(rows: list[dict], alerts: list[dict]) -> str:
    out = ["# Sincronia fala × visual", "", "| cena | tempo | frase | o que entra na tela |", "|---|---|---|---|"]
    for r in rows:
        vis = "; ".join(r["visual"]) or "**— nada novo —**"
        out.append(f"| {r['cena']} | {r['de']:.1f}–{r['ate']:.1f}s | {r['frase']} | {vis} |")
    out += ["", f"## Alertas ({len(alerts)})", ""] + [f"- **{a['cena']}** · {a['tipo']}: {a['detalhe']}" for a in alerts]
    return "\n".join(out) + "\n"


def sync(slug: str) -> dict:
    from studio.brief import _narration, load_script
    from studio.project import StudioError

    project = Project(slug).require()
    script = load_script(project)
    nar = _narration(project)
    if not nar or [x["id"] for x in nar["scenes"]] != [x.id for x in script.scenes]:
        raise StudioError("rode `studio narrate` antes: a sincronia usa os tempos reais das palavras")
    timeline, words = nar["scenes"], nar["words"]
    res = check(script, timeline, words)
    path = project.path("plan", "sync.md")
    path.write_text(report(res["rows"], res["alerts"]), encoding="utf-8")
    return {"project": slug, "report": "plan/sync.md", "frases": len(res["rows"]),
            "alertas": [f"{a['cena']}: {a['tipo']} — {a['detalhe']}" for a in res["alerts"]]}
