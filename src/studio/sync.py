"""Sincronia fala × visual (`studio sync <slug>`): frase por frase, o que entra na tela e quando.

Depois de `narrate`, cruza as frases da narração (com os tempos reais das palavras) com todos os acontecimentos
visuais do roteiro: troca de cena, fotos (`shots`), ênfases (`say`), ações do cenário (`set.events`), ações do
boneco (`guide`), itens de lista/linha do tempo/gráfico e, no mapa, alfinetes, rota e cartão.

Alertas:
- `frase sem visual`: frase de 2,8 s ou mais em que nada novo acontece na tela;
- `fala fora do mapa`: frase de cena geo que não cita nenhum lugar (o mapa fica sem assunto: troque a frase de cena);
- `palavra não encontrada`: `at` que não aparece na fala (o evento caiu no tempo padrão, fora de sincronia);
- `cena com muitas ideias`: cena longa (> 9 s) com 3+ frases e um visual só.

Também verifica se um deslocamento tem rota e representação compatível, e mede o tempo de cada arquivo de
imagem de ponta a ponta, inclusive quando atravessa cenas ou troca de enquadramento.
Grava `plan/sync.md` (tabela para o agente e o usuário lerem) e devolve um resumo.
"""

from __future__ import annotations

import re

from studio.project import Project

SENT = re.compile(r"[^.!?…]+[.!?…]*")
PHOTO_HOLD_MS = 6500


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


def photo_spans(visual, t: dict, words: list[dict]) -> list[tuple[str, int, int]]:
    """(arquivo, início, fim) em ms, na mesma ordem de planos da composição."""
    from studio.brief import shot_times

    if visual.kind != "image":
        return []
    start, end = t["start_ms"], t["start_ms"] + t["dur_ms"]
    if visual.shots and visual.layout == "full":
        frames = [(shot.file, round(at * 1000)) for shot, (at, _) in zip(visual.shots, shot_times(visual, t, words))]
        frames = [(file, at) for file, at in frames if at < end]
    else:
        files = [visual.file, *visual.images] if visual.layout == "full" else [visual.file]
        frames = [(file, start + round(i * t["dur_ms"] / len(files))) for i, file in enumerate(files)]
    ends = [at for _, at in frames[1:]] + [end]
    return [(file, at, until) for (file, at), until in zip(frames, ends)]


def scene_events(script, sc, t: dict, words: list[dict], previous_photo: str = "") -> tuple[list[tuple[float, str]], list[str]]:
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

    if v.kind == "image":
        ev.clear()
        if v.layout == "full":
            for sh in v.shots[1:]:
                cue(sh.at)
        for file, start, _ in photo_spans(v, t, words):
            kind = "reenquadramento" if file == previous_photo else "foto"
            ev.append((start / 1000, f"{kind} `{file.rsplit('/', 1)[-1]}`"))
            previous_photo = file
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
    seq = {"bullets": v.items, "compare": v.items + v.items_right, "timeline": v.items, "chart": v.items}.get(v.kind)
    if seq and words:
        for c, it in zip(item_cues(words, a, b, seq), seq):
            if c is not None:
                ev.append((c, f"item “{it}”"))
    if words and sc is script.scenes[-1] and script.format in ('map', 'vertical', 'wide'):
        from studio.mapform import finale_words
        ev.extend((w['s'], 'fechamento: ' + w['text']) for w in finale_words(script, [t], words))
    if v.kind == "geo" and v.geo:
        g = v.geo
        cue(g.route_at)
        labels = {r: (script.places[r].label if r in script.places and script.places[r].label else r) for r in
                  [*g.pins, *g.route, *([g.card_at] if g.card_at else [])]}
        for r in g.pins:
            c = item_cues(words, a, b, [labels[r]])[0] if words else None
            if c is not None:
                ev.append((c, f"mapa: alfinete {labels[r]}"))
        if g.link:
            link_cue = cue(g.link_at)
            ev.append((link_cue if link_cue is not None else t0 + 0.5, "mapa: ligação entre os lugares"))
        if len(g.route) > 1:
            end = item_cues(words, a, b, [labels[g.route[-1]]])[0] if words else None
            ev.append(((end if end is not None else t0 + 0.25), f"mapa: rota até {labels[g.route[-1]]}"
                       + ("" if end is not None else " (destino não falado: a rota ocupa a cena toda)")))
        if g.card:
            card_cue = cue(g.card_word) if g.card_word else (item_cues(words, a, b, [labels.get(g.card_at or "", "")])[0] if words and g.card_at else None)
            ev.append((card_cue if card_cue is not None else t0 + 1.2, "mapa: cartão"))
        for ph in g.photos:   # foto presa ao lugar: entra na palavra `at` ou quando o lugar é falado
            c = cue(ph.at) if ph.at else (item_cues(words, a, b, [labels.get(ph.place, ph.place)])[0] if words else None)
            ev.append((c if c is not None else t0 + 0.5, f"mapa: foto {ph.label or ph.file.rsplit('/', 1)[-1]}"))
        if g.counter:
            ev.append((t0 + 0.8, f"mapa: número {g.counter}"))
        if g.tag:
            ev.append(((cue(g.link_at) if g.link_at else None) or t0 + 1.0, f"mapa: etiqueta {g.tag}"))
        if g.guide_action and g.guide_at:
            c = cue(g.guide_at)
            if c is not None:
                ev.append((c, f"mapa: boneco {g.guide_action}" + (f" {g.guide_show}" if g.guide_show else "")))
        # mapa novo (v2): marcadores, setas, foco, territórios, pódio, mancha e enxame também são novidade na tela
        for mk in g.markers:
            for w, what in ((mk.at, "entra"), (mk.reveal_at, "revela"), (mk.cross_at, "ganha X")):
                c = cue(w) if w else None
                if c is not None:
                    ev.append((c, f"mapa: marcador {mk.value or mk.icon or mk.place} {what}"))
        if g.arrows:
            c = cue(g.arrow_at) if g.arrow_at else None
            ev.append((c if c is not None else t0 + 0.3, "mapa: setas"))
        if (g.fill or g.states) and g.fill_at:
            c = cue(g.fill_at)
            if c is not None:
                ev.append((c, "mapa: territórios entram"))
        if g.focus:
            c = cue(g.focus_at) if g.focus_at else None
            if c is not None:
                ev.append((c, "mapa: foco"))
        for pe in g.podium:
            c = cue(pe.at) if pe.at else None
            if c is not None:
                ev.append((c, "mapa: degrau do pódio"))
        for fx, name in ((g.spread, "mancha"), (g.swarm, "enxame")):
            if fx:
                c = cue(fx.at) if fx.at else None
                ev.append((c if c is not None else t0 + 0.2, f"mapa: {name}"))
    return sorted(ev), missing


def _route_alert(script, sc, sentence: str, place_words: set[str]) -> tuple[str, str] | None:
    from studio.brief import _norm
    from studio.broll import _norm as normalize_text, movement_token, token_matches

    mentioned = {_norm(w) for w in sentence.split()} & place_words
    if not mentioned:
        return None
    token = movement_token(sentence)
    if not token:
        return None
    geo = sc.visual.geo if sc.visual.kind == "geo" else None
    if geo is None or len(geo.route) < 2:
        return "deslocamento sem rota", f"“{sentence}” — mostre origem e destino no mapa; token sugerido: `{token}`"
    route_names = {_norm(word) for ref in geo.route if ref in script.places
                   for name in (ref, script.places[ref].label or ref) for word in name.split()}
    if route_names and not mentioned & route_names:
        return "rota sem lugar citado", f"“{sentence}” — inclua na rota um lugar falado nesta batida"
    if not token_matches(token, geo.token or script.vehicle):
        return "token incompatível com a ação", f"“{sentence}” — use `{token}` na rota"
    start, end = geo.route[0], geo.route[-1]
    if start in script.places and end in script.places:
        first, last = (re.escape(normalize_text(script.places[ref].label or ref)) for ref in (start, end))
        explicit_reverse = rf"\b(?:de|do|da) {last}\b.*\b(?:a|ao|ate|para|sobre) (?:o |a )?{first}\b"
        if first != last and re.search(explicit_reverse, normalize_text(sentence)):
            return "sentido da rota invertido", f"“{sentence}” — confira a ordem da partida e do destino"
    return None


def check(script, timeline: list[dict], words: list[dict], gazetteer: dict | None = None) -> dict:
    from studio.brief import _norm

    rows, alerts = [], []
    previous_photo = ""
    hold = None
    place_words = set()
    for k, p in script.places.items():
        for w in (k, p.label or ""):
            place_words |= {_norm(x) for x in w.split() if len(x) > 2}
    route_words = place_words | {k for k in (gazetteer or {}) if " " not in k and len(k) > 4}

    def check_hold(span):
        if span and span[3] - span[2] > PHOTO_HOLD_MS:
            scene_id, file, start, end = span
            alerts.append({"cena": scene_id, "tipo": "imagem sustentada",
                           "detalhe": f"`{file.rsplit('/', 1)[-1]}` por {(end - start) / 1000:.2f}s "
                                      f"({start / 1000:.1f}–{end / 1000:.1f}s), incluindo reenquadramentos"})

    for sc, t in zip(script.scenes, timeline):
        spans = photo_spans(sc.visual, t, words)
        evs, missing = scene_events(script, sc, t, words, previous_photo)
        previous_photo = spans[-1][0] if spans else ""
        if not spans:
            check_hold(hold)
            hold = None
        for file, start, end in spans:
            if hold and file == hold[1] and start == hold[3]:
                hold = (*hold[:3], end)
            else:
                check_hold(hold)
                hold = (sc.id, file, start, end)
        if not sc.narration.strip():
            continue
        sw = _scene_words(words, t)
        sents = sentence_times(sc.narration, sw, t)
        for w in missing:
            alerts.append({"cena": sc.id, "tipo": "palavra não encontrada", "detalhe": f"`at`: “{w}” não está na fala"})
        for s, a, b in sents:
            mine = [d for (c, d) in evs if a - 0.45 <= c <= b]
            rows.append({"cena": sc.id, "de": a, "ate": b, "frase": s, "visual": mine})
            ignored = ("reenquadramento ", "boneco: ") + (() if sc.id == 'fecho' else ('fechamento:',))
            meaningful = [d for d in mine if not d.startswith(ignored)]
            if b - a >= 2.8 and not meaningful:
                alerts.append({"cena": sc.id, "tipo": "frase sem visual", "detalhe": f"{a:.1f}–{b:.1f}s “{s[:70]}”"})
            movement = _route_alert(script, sc, s, route_words)
            if movement:
                alerts.append({"cena": sc.id, "tipo": movement[0], "detalhe": movement[1]})
            # vídeo todo em mapa: a narração corre sobre o mapa; a regra vale para o mapa curto dentro do vertical/wide
            if sc.visual.kind == "geo" and script.format != "map" and not ({_norm(x) for x in s.split()} & place_words):
                alerts.append({"cena": sc.id, "tipo": "fala fora do mapa",
                               "detalhe": f"“{s[:70]}”: frase sem lugar; mostre-a com set/foto e deixe o mapa só para a viagem"})
        dur = t["dur_ms"] / 1000
        if dur > 9 and len(sents) >= 3 and len(evs) <= 1:
            alerts.append({"cena": sc.id, "tipo": "cena com muitas ideias",
                           "detalhe": f"{dur:.0f}s, {len(sents)} frases, 1 visual: divida a cena ou dê um visual por frase"})
    check_hold(hold)
    if script.format == "map":   # o template map-v1 não desenha `say`: o texto some sem aviso
        for sc in script.scenes:
            if sc.say:
                alerts.append({"cena": sc.id, "tipo": "say ignorado no mapa",
                               "detalhe": "vídeos `format: map` não mostram `say`; use `counter`/`counter_sub`, "
                                          "`tag`, `photos` ou `card` no `geo`"})
    alerts += people_alerts(script, gazetteer)
    return {"rows": rows, "alerts": alerts}


def people_alerts(script, gazetteer: dict | None = None) -> list[dict]:
    """Pessoa citada pelo nome precisa aparecer: foto (`shots` com o nome no título ou no arquivo) em alguma cena do
    vídeo, ou ao menos o nome na tela (`say` com `at` no nome). Alerta uma vez, na primeira menção."""
    from studio.broll import plan

    try:
        p = plan(script, gazetteer if gazetteer is not None else {})
    except Exception:
        return []
    first, covered = {}, set()
    for sc in p["scenes"]:
        for s in sc["sugestoes"]:
            if s["tipo"] != "foto (shot)" or not s["consulta"].endswith(" portrait painting"):
                continue   # só pessoas (impérios, batalhas, igrejas... são coisas: sugestão no broll, não alerta)
            name = s["consulta"].rsplit(" portrait painting", 1)[0].rsplit(" engraving", 1)[0]
            first.setdefault(name, sc["scene"])
            if s["coberto"]:
                covered.add(name)
    # sobrenome já coberto pelo nome completo ("Nietzsche" depois de "Friedrich Nietzsche") não é outra pessoa
    seen_words = {w for n in covered for w in n.lower().split()}
    covered |= {n for n in first if all(w in seen_words for w in n.lower().split())}
    return [{"cena": sc, "tipo": "pessoa sem rosto",
             "detalhe": f"“{n}” é citado e não aparece: busque um retrato (`studio images search <slug> \"{n} portrait\"`) "
                        "e mostre com `shots` na fala do nome; sem imagem possível, ao menos `say` com o nome"}
            for n, sc in first.items() if n not in covered]


def report(rows: list[dict], alerts: list[dict]) -> str:
    out = ["# Sincronia fala × visual", "", "| cena | tempo | frase | o que entra na tela |", "|---|---|---|---|"]
    for r in rows:
        vis = "; ".join(r["visual"]) or "**— nada novo —**"
        out.append(f"| {r['cena']} | {r['de']:.1f}–{r['ate']:.1f}s | {r['frase']} | {vis} |")
    out += ["", f"## Alertas ({len(alerts)})", ""] + [f"- **{a['cena']}** · {a['tipo']}: {a['detalhe']}" for a in alerts]
    return "\n".join(out) + "\n"


def sync(slug: str) -> dict:
    from studio.brief import _narration, load_script
    from studio.broll import _gazetteer
    from studio.project import StudioError

    project = Project(slug).require()
    script = load_script(project)
    nar = _narration(project)
    if not nar or [x["id"] for x in nar["scenes"]] != [x.id for x in script.scenes]:
        raise StudioError("rode `studio narrate` antes: a sincronia usa os tempos reais das palavras")
    timeline, words = nar["scenes"], nar["words"]
    res = check(script, timeline, words, _gazetteer())
    from studio.brief import stale_narration

    stale = [{"cena": sid, "tipo": "narração desatualizada",
              "detalhe": "o texto mudou depois do último `studio narrate`: o áudio e os tempos ainda são da versão "
                         "antiga; rode `studio narrate` (ou inclua `narrate` nas etapas da fila)"}
             for sid in stale_narration(project, script)]
    res["alerts"] = stale + res["alerts"]
    path = project.path("plan", "sync.md")
    path.write_text(report(res["rows"], res["alerts"]), encoding="utf-8")
    return {"project": slug, "report": "plan/sync.md", "frases": len(res["rows"]),
            "alertas": [f"{a['cena']}: {a['tipo']} — {a['detalhe']}" for a in res["alerts"]]}
