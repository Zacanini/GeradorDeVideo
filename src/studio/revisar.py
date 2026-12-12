"""`studio revisar <slug>`: o setor de qualidade automático. Mastiga o vídeo pronto (prévia ou final) e o roteiro e
entrega ao agente um relatório CURTO, com o segundo de cada suspeita, e uma folha pequena só com os quadros que
precisam de olho humano/agente. Nada aqui gasta tokens; o agente lê o relatório antes de abrir qualquer imagem.

Blocos:
- técnico (ffmpeg): tela preta, imagem congelada, silêncio no meio da fala, estouro de áudio;
- voz × roteiro: palavras do roteiro que a transcrição não achou (pronúncia engolida ou trocada);
- sincronia e persona: os alertas do `sync` e do `canais check`;
- mapa: alfinete, foto, rota ou gesto marcados numa palavra que não é falada na cena (entra na hora errada);
- boneco × clima: fala pesada com cena alegre, ou piada sem clima `playful`;
- padrão caprichado: densidade de acontecimentos, maior trecho parado, fotos, dados, cenários com o boneco,
  mapa interativo;
- engajamento: gancho, ápice e chamada final;
- retenção (papéis do roteiro): bloqueia sem gancho/cartão de conflito, sem regancho na janela (short 45–60%; wide a
  cada ≤ 90 s e em todo capítulo) e sem eco final que retome a 1ª cena; avisa pergunta ao público fora de 30–70%,
  nenhuma finta, plantio sem pagamento e lista fora de ordem. Folha própria com um quadro em cada efeito.

Veredito: "limpo" (nenhum problema; avisos de capricho podem existir) ou "revisar".
"""

from __future__ import annotations

import json
import re
import shutil
import subprocess

from studio.project import Project, StudioError

PESADO = re.compile(r"\b(mort[oae]s?|morreu|morrer|morte|guerra|fome|massacre|peste|trag[eé]dia|destrui|queimad|queimam|"
                    r"desastre|chor|sangu|v[ií]timas?|feridos|cad[aá]ver|execu|escravi|genoc[ií]d|doen[çc]a|epidemia)", re.I)
ALEGRE = {"happy", "excited", "playful"}
# número por extenso: o Whisper escreve em algarismos ("1494"), então não é erro de voz
NUMERO = re.compile(r"^(zero|um|uma|dois|duas|tres|quatro|cinco|seis|sete|oito|nove|dez|onze|doze|treze|quatorze|catorze|"
                    r"quinze|dezesseis|dezessete|dezoito|dezenove|vinte|trinta|quarenta|cinquenta|sessenta|setenta|oitenta|"
                    r"noventa|cem|cento|duzentos|trezentos|quatrocentos|quinhentos|seiscentos|setecentos|oitocentos|"
                    r"novecentos|mil|milhao|milhoes|bilhao|bilhoes|primeiro|segundo|terceiro)$")
# padrão caprichado (pedido do usuário, 2026-11-24): metas por vídeo
META = {"eventos_por_10s": 2.5, "maior_trecho_parado_s": 5.0, "fotos_por_minuto": 4, "dados_min": 1, "cenarios_min": 1}


def _ff(args: list[str]) -> str:
    p = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", *args], capture_output=True, text=True, errors="replace",
                       timeout=900)
    return p.stderr


def _tecnico(video: str, dur: float) -> list[dict]:
    out = []
    err = _ff(["-i", video, "-vf", "blackdetect=d=0.25:pic_th=0.97,freezedetect=n=0.002:d=2.5", "-af",
               "silencedetect=noise=-42dB:d=1.4,astats=metadata=0:reset=0", "-f", "null", "-"])
    for m in re.finditer(r"black_start:([\d.]+) black_end:([\d.]+)", err):
        a, b = float(m.group(1)), float(m.group(2))
        if b < dur - 0.6:                                   # o escuro do fim não conta
            out.append({"t": round(a, 1), "tipo": "tela preta", "detalhe": f"{b - a:.1f} s"})
    fz = re.findall(r"freeze_start: ([\d.]+).*?freeze_duration: ([\d.]+)", err, re.S)
    for a, d in fz:
        if float(a) + float(d) < dur - 1.0:
            out.append({"t": round(float(a), 1), "tipo": "imagem parada", "detalhe": f"{float(d):.1f} s sem mudar nada"})
    for m in re.finditer(r"silence_start: ([\d.]+)\s.*?silence_end: ([\d.]+)", err, re.S):
        a, b = float(m.group(1)), float(m.group(2))
        if 0.5 < a and b < dur - 1.5:
            out.append({"t": round(a, 1), "tipo": "silêncio", "detalhe": f"{b - a:.1f} s sem voz nem trilha"})
    pk = re.findall(r"Peak level dB: ([-\d.]+)", err)
    if pk and max(float(x) for x in pk if x not in ("-inf",)) > -0.3:
        out.append({"t": None, "tipo": "estouro de áudio", "detalhe": f"pico {max(float(x) for x in pk):.1f} dBFS"})
    return out


def _voz(script, timeline, words) -> list[dict]:
    import difflib

    from studio.brief import _norm

    out = []
    for sc, t in zip(script.scenes, timeline):
        a, b = t["start_ms"], t["start_ms"] + t["dur_ms"]
        heard = [_norm(w["text"]) for w in words if a <= w["start_ms"] < b]
        said = [_norm(x) for x in sc.narration.split()]
        sm = difflib.SequenceMatcher(a=said, b=heard, autojunk=False)
        miss = []
        for op, i1, i2, j1, j2 in sm.get_opcodes():
            if op in ("delete", "replace"):
                miss += [w for w in said[i1:i2] if len(w) >= 5 and not w.isdigit() and not NUMERO.match(w)]
        if len(miss) >= 2 or (miss and len(said) <= 8):
            out.append({"t": round(a / 1000, 1), "tipo": "voz × roteiro", "cena": sc.id,
                        "detalhe": "não reconhecidas na fala: " + ", ".join(miss[:4]) + " (ouça: pronúncia ou nome difícil)"})
    return out


def _mapa(script, timeline, words) -> list[dict]:
    from studio.brief import item_cues, word_cue

    out = []
    for sc, t in zip(script.scenes, timeline):
        if sc.visual.kind != "geo":
            continue
        g, a, b = sc.visual.geo, t["start_ms"], t["start_ms"] + t["dur_ms"]
        t0 = round(a / 1000, 1)

        def falado(lab: str) -> bool:
            return (item_cues(words, a, b, [lab])[0] is not None) or (word_cue(words, a, b, lab) is not None)

        for ref in g.pins:
            p = script.places.get(ref)
            lab = (p.label if p and p.label else ref) if not ref.startswith("@") else ""
            if lab and not falado(lab) and not falado(ref):
                out.append({"t": t0, "tipo": "mapa fora de hora", "cena": sc.id,
                            "detalhe": f"alfinete \"{lab}\" não é falado na cena: entra no começo, sem motivo na fala"})
        for ph in g.photos:
            if ph.at and word_cue(words, a, b, ph.at) is None:
                out.append({"t": t0, "tipo": "mapa fora de hora", "cena": sc.id, "detalhe": f"foto \"{ph.label}\": `at` \"{ph.at}\" não achado"})
        if g.route_at and word_cue(words, a, b, g.route_at) is None:
            out.append({"t": t0, "tipo": "mapa fora de hora", "cena": sc.id, "detalhe": f"rota: `route_at` \"{g.route_at}\" não achado"})
        if g.guide_at and word_cue(words, a, b, g.guide_at) is None:
            out.append({"t": t0, "tipo": "mapa fora de hora", "cena": sc.id, "detalhe": f"gesto: `guide_at` \"{g.guide_at}\" não achado"})
        if len(g.route) > 1 and not g.route_at and not any(falado((script.places[r].label or r) if r in script.places else r)
                                                           for r in g.route if not r.startswith("@")):
            out.append({"t": t0, "tipo": "mapa fora de hora", "cena": sc.id,
                        "detalhe": "rota sem nenhum lugar falado: anda no tempo padrão; use `route_at`"})
    return out


def _boneco(script) -> list[dict]:
    out = []
    for sc in script.scenes:
        if PESADO.search(sc.narration) and sc.mood in ALEGRE:
            out.append({"t": None, "tipo": "boneco × clima", "cena": sc.id,
                        "detalhe": f"fala pesada (\"{PESADO.search(sc.narration).group(0)}\") com clima {sc.mood}: use serious/sad/tense"})
        acts = [b.act for b in sc.guide] + ([sc.visual.geo.guide_action] if sc.visual.kind == "geo" and sc.visual.geo.guide_action else [])
        if sc.mood in ("sad", "serious", "tense") and any(x in ("cheer", "dance", "jump") for x in acts):
            out.append({"t": None, "tipo": "boneco × clima", "cena": sc.id,
                        "detalhe": f"gesto de festa ({', '.join(acts)}) em cena {sc.mood} (o template troca por um calmo, mas reveja)"})
    return out


def _capricho(script, timeline, words) -> tuple[dict, list[dict], list[dict]]:
    from studio.sync import scene_events

    dur = (timeline[-1]["start_ms"] + timeline[-1]["dur_ms"]) / 1000
    evs, prev = [], ""
    for sc, t in zip(script.scenes, timeline):
        e, _ = scene_events(script, sc, t, words, prev)
        evs += [x[0] for x in e]
    evs = sorted(set(round(x, 2) for x in evs))
    marks = [0.0, *evs, dur]
    gaps = [(b - a, a) for a, b in zip(marks, marks[1:])]
    maior, onde = max(gaps) if gaps else (0, 0)
    fmt = script.format
    fotos = sum(len(sc.visual.shots) + (1 if sc.visual.kind == "image" else 0) +
                (len(sc.visual.geo.photos) + int(bool(sc.visual.geo.card)) if sc.visual.kind == "geo" else 0) for sc in script.scenes)
    dados = sum(1 for sc in script.scenes if sc.visual.kind in ("stat", "chart", "timeline") or
                (sc.visual.kind == "geo" and (sc.visual.geo.counter or sc.visual.geo.date)) or
                any(s.style in ("big", "date", "stat") for s in sc.say))
    cenarios = sum(1 for sc in script.scenes if sc.visual.kind == "set")
    m = {"duracao_s": round(dur, 1), "eventos": len(evs), "eventos_por_10s": round(len(evs) / max(dur, 1) * 10, 1),
         "maior_trecho_parado_s": round(maior, 1), "fotos": fotos, "dados": dados, "cenarios": cenarios}
    avisos, problemas = [], []
    if m["eventos_por_10s"] < META["eventos_por_10s"]:
        avisos.append(f"pouca coisa acontece: {m['eventos_por_10s']} novidades a cada 10 s (meta ≥ {META['eventos_por_10s']})")
    for intervalo, inicio in gaps:
        if intervalo > META["maior_trecho_parado_s"]:
            problemas.append({"t": round(inicio, 1), "tipo": "trecho parado",
                              "detalhe": f"{intervalo:.1f} s sem nada novo na tela (meta ≤ {META['maior_trecho_parado_s']:.0f} s)"})
    if fotos / max(dur / 60, 0.5) < META["fotos_por_minuto"]:
        avisos.append(f"poucas imagens reais: {fotos} (meta ≥ {META['fotos_por_minuto']} por minuto) para pessoas, lugares e eventos")
    if dados < META["dados_min"]:
        avisos.append("nenhum dado na tela (número, data, gráfico ou contador)")
    if fmt != "map" and cenarios < META["cenarios_min"]:
        avisos.append("nenhum cenário 2D com o boneco atuando (cena `set`)")
    if fmt == "map":
        planos = [sc.id for sc in script.scenes if sc.visual.kind == "geo" and not any(
            [sc.visual.geo.route, sc.visual.geo.photos, sc.visual.geo.counter, sc.visual.geo.tag, sc.visual.geo.guide_action,
             sc.visual.geo.weather, sc.visual.geo.link, sc.visual.geo.card,
             # mapa novo (map-v2): ações próprias do mapa também tiram a cena do "só alfinete"
             sc.visual.geo.arrows, sc.visual.geo.markers, sc.visual.geo.podium, sc.visual.geo.spread, sc.visual.geo.swarm,
             sc.visual.geo.fill_cascade, sc.visual.geo.focus])]
        if planos:
            avisos.append(f"mapa parado (só alfinete) nas cenas: {', '.join(planos)}; use rota, foto, contador, gesto ou clima")
        if not any(sc.visual.geo.token == "guide" for sc in script.scenes if sc.visual.kind == "geo"):
            avisos.append("o Viajante não anda no mapa em nenhuma cena (`token: \"guide\"`)")
    return m, problemas, avisos


# papéis de retenção (camada 4, 2026-12-12): presença e posição dos papéis que o motor desenha
REGANCHO_JANELA = (0.45, 0.60)          # short: novo gancho começa nessa fração da duração
PERGUNTA_JANELA = (0.30, 0.70)
WIDE_MAX_SEM_GANCHO_MS = 90_000
_VAZIAS = {"porque", "quando", "entao", "ainda", "sobre", "entre", "depois", "antes", "muito", "mesmo", "outra", "outro",
           "essa", "esse", "isso", "aquele", "aquela", "nossa", "nosso", "voce", "sabe", "tinha", "foram", "estava", "sempre",
           "nunca", "agora", "assim", "onde", "como", "cada", "todo", "toda", "todos", "todas", "nada", "coisa", "pode"}


def _chaves(texto: str) -> set[str]:
    from studio.brief import _norm

    return {w for w in (_norm(x) for x in texto.split()) if len(w) >= 4 and w not in _VAZIAS}


def _retencao(script, timeline, words=()) -> tuple[list[dict], list[str]]:
    """Problemas (bloqueiam) e avisos dos papéis de retenção do roteiro (`Scene.roles`, `Script.retention`)."""
    from studio.retention import word_ms

    probs: list[dict] = []
    av: list[str] = []
    P = lambda det, t=None, cena=None: probs.append({"t": t, "tipo": "retenção", **({"cena": cena} if cena else {}),
                                                     "detalhe": det})
    total = timeline[-1]["start_ms"] + timeline[-1]["dur_ms"]
    pares = list(zip(script.scenes, timeline))

    def momento(sc, t) -> int:   # onde o papel acontece: a palavra do cue, senão o início da cena
        w = word_ms(list(words), t, sc.cue.at) if sc.cue and sc.cue.at else None
        return w if w is not None else t["start_ms"]

    papel = lambda r: [(sc, t, momento(sc, t)) for sc, t in pares if r in sc.roles]
    first = script.scenes[0]
    if "gancho" not in first.roles:
        P("cena 0 sem o papel `gancho` (conflito na 1ª frase)", 0.0, first.id)
    if not script.retention.hook_card:
        P("sem `retention.hook_card`: o quadro 0 precisa do cartão de conflito (2 linhas curtas)", 0.0)
    re_ = papel("regancho")
    if script.format == "wide":
        marcos = sorted([0] + [m for _, _, m in re_] + [m for _, _, m in papel("gancho")] + [total])
        for a, b in zip(marcos, marcos[1:]):
            if b - a > WIDE_MAX_SEM_GANCHO_MS:
                P(f"{(b - a) / 1000:.0f} s sem `regancho`/`gancho` (de {a / 1000:.0f} s a {b / 1000:.0f} s; máx. 90 s)",
                  round(a / 1000, 1))
        from studio.longform import segments

        for seg in segments(script, timeline):
            if seg["chapter"] and not any(seg["start_ms"] <= m < seg["end_ms"] for _, _, m in re_):
                P(f"capítulo {seg['chapter']['n']} ({seg['chapter']['title'][:40]}) sem `regancho`",
                  round(seg["start_ms"] / 1000, 1))
    else:
        lo, hi = (round(f * total) for f in REGANCHO_JANELA)
        if not any(lo <= m <= hi for _, _, m in re_):
            onde = ", ".join(f"{m / total:.0%}" for _, _, m in re_) or "nenhum"
            P(f"sem `regancho` começando entre 45% e 60% ({lo / 1000:.1f}–{hi / 1000:.1f} s); hoje: {onde}",
              round(lo / 1000, 1))
    ecos = [sc for sc in script.scenes if "eco_final" in sc.roles]
    if not ecos:
        P("sem `eco_final`: a última fala precisa rimar com a primeira (fecha o loop)", round(total / 1000 - 1, 1))
    else:
        chaves0 = _chaves(first.narration)
        if not any(_chaves(sc.narration) & chaves0 for sc in ecos):
            P(f"`eco_final` ({ecos[-1].id}) não retoma nenhuma palavra-chave da 1ª cena "
              f"({', '.join(sorted(chaves0)[:6]) or '—'})", None, ecos[-1].id)
    for sc, t, m in papel("pergunta_publico"):
        f = m / total
        if not PERGUNTA_JANELA[0] <= f <= PERGUNTA_JANELA[1]:
            av.append(f"pergunta ao público em {f:.0%} ({sc.id}); o lugar dela é entre 30% e 70%")
    if not papel("finta"):
        av.append("nenhuma `finta` (a resposta óbvia que se revela errada, com carimbo na tela)")
    plantios = papel("plantio")
    for sc, t, m in plantios:
        if not any(m2 > m for _, _, m2 in papel("pagamento")):
            av.append(f"`plantio` em {sc.id} sem `pagamento` depois")
    cl = script.retention.checklist
    if cl:
        ordem = {sc.id: i for i, sc in enumerate(script.scenes)}
        idx = [ordem.get(it.scene) for it in cl.items]
        faltam = [it.scene for it, i in zip(cl.items, idx) if i is None]
        if faltam:
            av.append(f"lista: itens em cena inexistente ({', '.join(faltam)})")
        ok = [i for i in idx if i is not None]
        if ok != sorted(ok):
            av.append("lista: itens fora da ordem das cenas")
    return probs, av


def _engajamento(script, timeline) -> list[str]:
    av = []
    first = script.scenes[0]
    if not (first.say or first.visual.shots or first.visual.kind in ("title", "geo", "set", "stat")):
        av.append("abertura sem impacto visual no 1º segundo")
    n = len(script.scenes)
    meio = script.scenes[int(n * 0.4):max(int(n * 0.4) + 1, int(n * 0.85))]
    fortes = ("excited", "tense", "playful", "sad") + (("serious",) if script.channel == "filosofia" else ())
    if not any(sc.mood in fortes for sc in meio):
        av.append("sem ápice: nenhuma cena forte (excited/tense/playful/sad) entre 40% e 85% do vídeo")
    if script.channel and not any(sc.mood == "playful" for sc in script.scenes) and script.channel != "filosofia":
        av.append("nenhuma piada marcada (playful)")
    return av


def _folha(video: str, ts: list[float], out) -> str | None:
    if not ts:
        return None
    work = out.parent / "_revisao_q"
    shutil.rmtree(work, ignore_errors=True)
    work.mkdir(parents=True)
    for k, t in enumerate(ts):
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{max(0, t):.2f}", "-i", video, "-frames:v", "1", "-vf",
                        f"scale=216:-2,drawtext=fontfile=/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf:"
                        f"text='{t:.1f}s':x=6:y=6:fontsize=20:fontcolor=yellow:box=1:boxcolor=black@0.6",
                        str(work / f"q{k:02d}.png")], capture_output=True, timeout=120)
    cols = min(5, len(ts))
    rows = (len(ts) + cols - 1) // cols
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(work / "q%02d.png"), "-vf", f"tile={cols}x{rows}:padding=4",
                    "-frames:v", "1", str(out)], capture_output=True, timeout=120)
    shutil.rmtree(work, ignore_errors=True)
    return out


def _review_times(script, timeline, words, problems=(), voice=(), limit=24):
    """Uma amostra por cena e por destaque crítico; não só abertura/meio/fecho."""
    from studio.brief import word_cue
    selected=[]
    def add(t):
        if t is not None and all(abs(t-x)>0.08 for x in selected):selected.append(round(t,3))
    for sc,t in zip(script.scenes,timeline):
        a,b=t['start_ms'],t['start_ms']+t['dur_ms'];at=(a+b)/2000
        g=sc.visual.geo if sc.visual.kind=='geo' else None
        if g and g.guide_show:
            cue=word_cue(words,a,b,g.guide_at)
            if cue is not None:at=min(cue+.65,b/1000-.1)
        elif sc.say:
            highlight=max(sc.say,key=lambda x:len(x.text))
            cue=word_cue(words,a,b,highlight.at)
            if cue is not None:at=min(cue+.45,b/1000-.1)
        add(at)
    for p in [*problems,*voice]:
        if len(selected)>=limit:break
        add(p.get('t'))
    duration=(timeline[-1]['start_ms']+timeline[-1]['dur_ms'])/1000
    for t in (1.2,duration-.2):
        if len(selected)<limit:add(t)
    # O auge da ação costuma vir depois do título. Mostre o último mecanismo/carimbo,
    # antes de gastar os espaços restantes com entradas de cena.
    for sc,t in zip(script.scenes,timeline):
        if len(selected)>=limit:break
        a,b=t['start_ms'],t['start_ms']+t['dur_ms']
        if sc.visual.kind=='set' and sc.visual.set.events:
            e=sc.visual.set.events[-1]
            cue=word_cue(words,a,b,e.at) if e.at else a/1000+e.offset_s
            if cue is not None:add(min(cue+1.5,b/1000-.1))
        elif sc.visual.kind=='image' and len(sc.visual.shots)>1:
            cue=word_cue(words,a,b,sc.visual.shots[-1].at)
            if cue is not None:add(min(cue+.35,b/1000-.1))
        elif sc.visual.kind=='geo' and sc.visual.geo.photos:
            ph=sc.visual.geo.photos[-1]
            cue=word_cue(words,a,b,ph.at or ph.place)
            if cue is not None:add(min(cue+.65,b/1000-.1))
    for sc,t in zip(script.scenes,timeline):
        if len(selected)>=limit:break
        if sc.visual.kind=='set':add(t['start_ms']/1000+.12)
    return sorted(t for t in selected[:limit] if 0<=t<duration)


def revisar(slug: str, final: bool = False) -> dict:
    from studio.brief import _narration, load_script
    from studio.broll import _gazetteer
    from studio.channels import check as persona_check
    from studio.sync import check as sync_check

    project = Project(slug).require()
    script = load_script(project)
    nar = _narration(project)
    if not nar:
        raise StudioError("rode `studio narrate` antes")
    timeline, words = nar["scenes"], nar["words"]
    video = project.path("output", f"{slug}.mp4") if final else project.path("previews", f"{slug}_previa.mp4")
    if not video.exists():
        raise StudioError(f"sem vídeo para revisar: {project.rel(video)}")
    dur = (timeline[-1]["start_ms"] + timeline[-1]["dur_ms"]) / 1000

    problemas = _tecnico(str(video), dur) + _mapa(script, timeline, words) + _boneco(script)
    sync = sync_check(script, timeline, words, _gazetteer())["alerts"]
    problemas += [{"t": None, "tipo": "sincronia", "cena": a["cena"], "detalhe": f"{a['tipo']} — {a['detalhe']}"[:220]} for a in sync]
    problemas += [{"t": None, "tipo": "persona", "detalhe": a} for a in persona_check(script)
                  if not a.startswith(("piada repetida", "título igual"))]
    voz = _voz(script, timeline, words)
    dens, prob_d, avisos = _capricho(script, timeline, words)
    problemas += prob_d
    avisos += _engajamento(script, timeline)
    prob_r, av_r = _retencao(script, timeline, words)
    problemas += prob_r
    avisos += av_r
    qc = project.path("qc.json" if final else "qc_preview.json")
    if qc.exists():
        q = json.loads(qc.read_text(encoding="utf-8"))
        problemas += [{"t": None, "tipo": "QC", "detalhe": k} for k, ok in (q.get("checks") or {}).items() if not ok]
        problemas += [{"t": None, "tipo": "layout", "detalhe": str(x)[:200]} for x in (q.get("layout_problems") or [])]

    ts = _review_times(script,timeline,words,problemas,voz)
    folha = _folha(str(video), ts, project.path("previews", "revisao.png"))
    from studio.retention import cue_moments, retention_data

    efeitos = cue_moments(retention_data(script, timeline, words))   # um quadro em cada efeito de retenção
    folha_r = _folha(str(video), [ms / 1000 for _, ms in efeitos], project.path("previews", "revisao_retencao.png"))
    res = {"project": slug, "video": project.rel(video), "veredito": "revisar" if problemas else "limpo",
           "problemas": problemas, "conferir_voz": voz, "capricho": dens, "avisos": avisos,
           "quadros": project.rel(folha) if folha else None,
           "quadros_retencao": {"folha": project.rel(folha_r), "efeitos": [f"{lab} {ms / 1000:.1f}s" for lab, ms in efeitos]}
                               if folha_r else None,
           "cobertura_visual": {"quadros": len(ts), "metodo": "cenas, destaques e transições", "exige_conferencia": True}}
    project.path("previews", "revisao.json").write_text(json.dumps(res, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    return res
