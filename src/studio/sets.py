"""Cenários desenhados (cena `set`): catálogo, validação, tempos por palavra, sons e sugestões.

O desenho de cada cenário está em `templates/hyperframes/shared/sets/sets-*.js`; os metadados (pontos onde o boneco
fica, ações, reações, sons, palavras-chave) ficam em `catalog.json`, lido aqui e pelo template.
"""

from __future__ import annotations

import json
import re
import unicodedata
from functools import lru_cache

from studio.project import StudioError
from studio.render import TEMPLATES

CATALOG = TEMPLATES / "shared" / "sets" / "catalog.json"


@lru_cache(maxsize=1)
def catalog() -> dict:
    data = json.loads(CATALOG.read_text(encoding="utf-8"))
    return {k: v for k, v in data.items() if not k.startswith("_")}


def _norm(s: str) -> str:
    s = unicodedata.normalize("NFD", s.lower())
    return re.sub(r"[^a-z0-9 -]", "", "".join(c for c in s if unicodedata.category(c) != "Mn")).strip()


def _spot_for(meta: dict, action: str, ev_spot: str, n: int) -> str:
    """Ponto do boneco numa ação: o do roteiro, senão o que a ação pede ('marco*' = sequência marco1, marco2...)."""
    if ev_spot:
        return ev_spot
    want = meta["acoes"][action].get("spot", "")
    return want[:-1] + str(n + 1) if want.endswith("*") else want


def check(script) -> None:
    cat = catalog()
    for sc in script.scenes:
        v = sc.visual
        if v.kind != "set":
            continue
        if script.format not in ("wide", "vertical"):
            raise StudioError(f"cena {sc.id}: cenários (set) só nos formatos wide e vertical")
        meta = cat.get(v.set.name)
        if not meta:
            raise StudioError(f"cena {sc.id}: cenário '{v.set.name}' não existe (veja `studio sets`)")
        if v.set.name.startswith("motion-"):
            from studio.motion import validate_params, validate_events

            validate_params(v.set.name, v.set.params, sc.visual.file)
            validate_events(v.set.name, v.set.events)
        if v.set.name == "elevador-cabine":
            _check_elevador(sc)
        known = meta.get("params", {})
        bad = sorted(set(v.set.params) - set(known))
        if bad:
            raise StudioError(f"cena {sc.id}: parâmetro(s) {', '.join(bad)} não existe(m) em {v.set.name} "
                              f"({', '.join(known) or 'nenhum'})")
        if v.set.start and v.set.start not in meta["spots"]:
            raise StudioError(f"cena {sc.id}: ponto '{v.set.start}' não existe em {v.set.name} ({', '.join(meta['spots'])})")
        count: dict[str, int] = {}
        for e in v.set.events:
            if e.do not in meta["acoes"]:
                raise StudioError(f"cena {sc.id}: ação '{e.do}' não existe em {v.set.name} ({', '.join(meta['acoes'])})")
            sp = _spot_for(meta, e.do, e.spot, count.get(e.do, 0))
            count[e.do] = count.get(e.do, 0) + 1
            if sp and sp not in meta["spots"]:
                raise StudioError(f"cena {sc.id}: ponto '{sp}' não existe em {v.set.name} ({', '.join(meta['spots'])})")
        for b in sc.guide:
            if b.spot and b.spot not in meta["spots"]:
                raise StudioError(f"cena {sc.id}: boneco com spot '{b.spot}' inexistente em {v.set.name}")


# Cabine de elevador: ordem e folgas mínimas (s) entre estados, para cada um ser legível antes do seguinte.
ELEVADOR_ORDEM = ("descer", "soltar", "pular", "parada")
ELEVADOR_FOLGA = {("descer", "soltar"): 0.8, ("soltar", "pular"): 1.0, ("pular", "parada"): 1.6, ("soltar", "parada"): 1.0}


def _check_elevador(sc) -> None:
    v = sc.visual.set
    acts = [e.do for e in v.events]
    for name in ELEVADOR_ORDEM + ("vetor",):
        if acts.count(name) > 1:
            raise StudioError(f"cena {sc.id}: elevador-cabine aceita '{name}' uma única vez (o estado é função do tempo)")
    order = [a for a in acts if a in ELEVADOR_ORDEM]
    if order != [a for a in ELEVADOR_ORDEM if a in order]:
        raise StudioError(f"cena {sc.id}: elevador-cabine exige a ordem descer, soltar, pular, parada (recebido: {', '.join(order)})")
    if "pular" in acts and "soltar" not in acts:
        raise StudioError(f"cena {sc.id}: 'pular' exige 'soltar' antes (Palito só flutua depois do cabo arrebentar)")
    if "vetor" in acts and "soltar" in acts and acts.index("vetor") < acts.index("soltar"):
        raise StudioError(f"cena {sc.id}: 'vetor' deve vir depois de 'soltar' (as setas mostram a queda)")
    vel = v.params.get("velocidade", 87)
    if isinstance(vel, bool) or not isinstance(vel, (int, float)) or not 1 <= vel <= 400:
        raise StudioError(f"cena {sc.id}: velocidade deve ser um número de 1 a 400 km/h")
    rot = v.params.get("rotulo_impacto", "IMPACTO")
    if not isinstance(rot, str) or not 1 <= len(rot) <= 12:
        raise StudioError(f"cena {sc.id}: rotulo_impacto deve ter de 1 a 12 caracteres")
    for key in ("rotulo_descer", "rotulo_queda", "rotulo_pulo", "rotulo_parada"):
        label = v.params.get(key, "x")
        if not isinstance(label, str) or not 1 <= len(label) <= 24:
            raise StudioError(f"cena {sc.id}: {key} deve ter de 1 a 24 caracteres")


def event_times(sc, t: dict, words: list[dict]) -> list[float]:
    """Instante (s absolutos) de cada evento: quando a palavra `at` é falada (em ordem), senão início + offset_s."""
    from studio.brief import word_cue

    out, after = [], t["start_ms"]
    for e in sc.visual.set.events:
        c = word_cue(words, t["start_ms"], t["start_ms"] + t["dur_ms"], e.at, after) if e.at and words else None
        if c is None:
            if sc.visual.set.name.startswith("motion-") and e.at and words:
                raise StudioError(f"cena {sc.id}: âncora de motion '{e.at}' ausente no áudio")
            c = t["start_ms"] / 1000 + (e.offset_ms / 1000 if e.offset_ms is not None else e.offset_s)
        else:
            after = round(c * 1000) + 1
        if sc.visual.set.name.startswith("motion-"):
            c = max(t["start_ms"]/1000, c)
        out.append(round(c, 4))
    if sc.visual.set.name.startswith("motion-"):
        if any(c * 1000 >= t["start_ms"] + t["dur_ms"] for c in out):
            raise StudioError(f"cena {sc.id}: evento de motion fora da cena")
        if out != sorted(out):
            raise StudioError(f"cena {sc.id}: eventos de motion fora de ordem")
        if sc.visual.set.name == "motion-experimento":
            by_action = {e.do: c for e, c in zip(sc.visual.set.events, out)}
            for before, after, gap in [("pegar", "transportar", .45), ("transportar", "verter", 1.3), ("verter", "concluir", .65)]:
                if before in by_action and after in by_action and by_action[after] < by_action[before] + gap:
                    raise StudioError(f"cena {sc.id}: {after} antes de concluir {before}")
    if sc.visual.set.name == "elevador-cabine":
        by_action = {e.do: c for e, c in zip(sc.visual.set.events, out)}
        for (before, after), gap in ELEVADOR_FOLGA.items():
            if before in by_action and after in by_action and by_action[after] < by_action[before] + gap:
                raise StudioError(f"cena {sc.id}: '{after}' precisa vir pelo menos {gap:g} s depois de '{before}'")
        end = (t["start_ms"] + t["dur_ms"]) / 1000
        if any(c >= end for c in out):
            raise StudioError(f"cena {sc.id}: evento do elevador fora da cena")
    return out


def scene_set(sc, t: dict, words: list[dict], t_shift: float = 0.0) -> dict:
    """Dados do cenário para o template (tempos locais do segmento)."""
    v = sc.visual.set
    meta = catalog()[v.name]
    evs, count = [], {}
    for e, c in zip(v.events, event_times(sc, t, words)):
        a = meta["acoes"][e.do]
        n = count.get(e.do, 0)
        count[e.do] = n + 1
        evs.append({"do": e.do, "t": round(c - t_shift, 4), "text": e.text, "n": n,
                    "spot": _spot_for(meta, e.do, e.spot, n), "react": a.get("r", ""), "delay": a.get("a", 0.2),
                    "hold": a.get("h", 1.2)})
    camera = []
    if v.camera_moves:
        from studio.brief import word_cue

        end_ms = 0
        for move in v.camera_moves:
            cue = word_cue(words, t["start_ms"], t["start_ms"] + t["dur_ms"], move.at) if move.at and words else None
            if move.at and words and cue is None:
                raise StudioError(f"cena {sc.id}: âncora de câmera '{move.at}' ausente no áudio")
            if move.at and not words and _norm(move.at) not in _norm(sc.narration):
                raise StudioError(f"cena {sc.id}: âncora de câmera '{move.at}' ausente no roteiro")
            at_ms = max(t["start_ms"], round(cue * 1000)) if cue is not None else t["start_ms"] + move.offset_ms
            if at_ms < end_ms or at_ms + move.duration_ms > t["start_ms"] + t["dur_ms"]:
                raise StudioError(f"cena {sc.id}: movimentos de câmera sobrepostos/fora da cena")
            end_ms = at_ms + move.duration_ms
            camera.append({"t": round(at_ms / 1000 - t_shift, 4), "dur": move.duration_ms / 1000,
                           "focus": list(move.focus), "zoom": move.zoom})
    params = params_of(meta, v.params)
    if v.name.startswith("motion-"):
        from studio.motion import validate_params

        params = validate_params(v.name, params, sc.visual.file)
    return {"name": v.name, "spots": meta["spots"], "start": v.start or meta["start"], "focus": meta["focus"],
            "camera": v.camera, "camera_moves": camera, "texts": v.texts, "events": evs, "params": params}


def params_of(meta: dict, given: dict) -> dict:
    """Parâmetros do cenário: padrão do catálogo ([padrão, descrição]) + o que o roteiro mandou."""
    return {**{k: d[0] for k, d in meta.get("params", {}).items()}, **given}


def sfx_events(sc, t: dict, words: list[dict]) -> list[tuple[int, str]]:
    """Sons do vídeo nas ações do cenário (o boneco tem os dele, pelas reações)."""
    meta = catalog()[sc.visual.set.name]
    out = []
    for e, c in zip(sc.visual.set.events, event_times(sc, t, words)):
        som = meta["acoes"][e.do].get("som")
        if som:
            out.append((round(c * 1000), som))
    return out


def suggest(text: str, limit: int = 3) -> list[dict]:
    """Cenários cujas palavras-chave aparecem no texto (para o planejador de B-roll)."""
    norm = " " + _norm(text) + " "
    hits = []
    for name, m in catalog().items():
        found = [w for w in m.get("palavras", []) if f" {_norm(w)} " in norm]
        if found:
            from studio.repertorio import recipes_for

            hits.append({"set": name, "titulo": m["titulo"], "palavras": found, "acoes": list(m["acoes"]),
                         "receitas": recipes_for(name)})
    hits.sort(key=lambda h: (-len(h["palavras"]), h["set"]))
    return hits[:limit]


def listing() -> dict:
    """Resumo do catálogo para o agente (`studio sets`)."""
    out = {}
    for name, m in catalog().items():
        out[name] = {"titulo": m["titulo"], "temas": m["temas"], "spots": list(m["spots"]), "start": m["start"],
                     "acoes": {a: x["d"] + (f" [boneco: {x['spot']}]" if x.get("spot") else "") for a, x in m["acoes"].items()},
                     **({"params": {k: f"{d[1]} (padrão: {d[0]})" for k, d in m["params"].items()}} if m.get("params") else {}),
                     **({"textos": m["textos"]} if m.get("textos") else {})}
    return out


# ── galeria de conferência: todos os cenários com as ações em sequência (sem narração) ─────────────────────
DEMO_TEXT = {"destacar": "Saturno", "escrever": "F = m · a", "formula": "E = mc²", "faixa": "SPQR", "abrir-cortina": "TOP 5",
             "hieroglifos": "3.000 a.C.", "contagem": "3 2 1", "subir": "+40%", "cair": "-89%", "bolha": "BOLHA",
             "votar": "312 x 201", "placa": "1687", "x": "Aqui!", "foto": "Suspeito", "revelar": "CULPADO",
             "girar": "1665 → 1687", "bandeira": "", "abrir-livro": "Principia"}


# Roteiros de demonstração: "nome[@variante]" -> (params, [(ação, texto), ...]).
# Variantes explicitam caminhos já existentes; não são cenários ou ações adicionais.
DEMO = {
    "rotinas-jogo": ({"mode": "rua"}, [("caminhar", ""), ("gesto", "")]),
    "rotinas-jogo@rua": ({"mode": "rua"}, [("caminhar", ""), ("gesto", "")]),
    "rotinas-jogo@porta": ({"mode": "porta"}, [("caminhar", ""), ("alcancar", ""), ("porta", ""), ("resumir", "")]),
    "confluencia-rio": ({"mode": "sedimentos"}, [("sedimentos", ""), ("fluxo", "")]),
    "confluencia-rio@sedimentos": ({"mode": "sedimentos"}, [("sedimentos", ""), ("fluxo", "")]),
    "confluencia-rio@propriedades": ({"mode": "propriedades"}, [("temperatura", ""), ("densidade", ""), ("fluxo", "")]),
    "confluencia-rio@mistura": ({"mode": "mistura"}, [("fluxo", ""), ("misturar", "")]),
    "formula": ({"titulo": "Resolvendo uma equação", "passos": ["2x + \\cl{seis}{6} = 14", "2x = 14 - 6", "\\cl{dois}{2}x = 8",
                                                                 "x = \\dfrac{8}{2} = 4"]},
                [("destacar", "seis"), ("escrever", ""), ("escrever", ""), ("riscar", "dois"), ("escrever", ""), ("resultado", "")]),
    "grafico": ({"funcoes": ["x^2", "2*x+1"], "x": [-3, 3], "y": [-2, 9], "titulo": "Parábola e reta", "area": [0, 2]},
                [("desenhar", ""), ("ponto", ""), ("marcar", "2"), ("area", ""), ("desenhar", ""), ("tangente", "")]),
    "geometria@pitagoras": ({"tipo": "pitagoras", "a": 3, "b": 4}, [("construir", ""), ("quadrados", ""), ("somar", "")]),
    "geometria@circulo": ({"tipo": "circulo"}, [("construir", ""), ("diametro", ""), ("pi", "")]),
    "geometria@angulos": ({"tipo": "angulos"}, [("construir", ""), ("angulos", "")]),
    "elevador-cabine": ({"velocidade": 87}, [("descer", ""), ("soltar", ""), ("vetor", ""), ("pular", ""), ("parada", "")]),
    "queda-livre": ({"altura": 45}, [("vetor", ""), ("soltar", ""), ("tempo", ""), ("comparar", "")]),
    "lancamento": ({"v0": 20, "angulo": 50}, [("vetores", ""), ("lancar", ""), ("altura", ""), ("alcance", "")]),
    "pendulo": ({}, [("soltar", ""), ("energia", ""), ("periodo", ""), ("rastro", "")]),
    "plano-inclinado": ({"angulo": 30, "atrito": 0.2}, [("forcas", ""), ("decompor", ""), ("deslizar", "")]),
    "colisao": ({"tipo": "elastica"}, [("momento", ""), ("colidir", "")]),
    "colisao@inelastica": ({"tipo": "inelastica"}, [("momento", ""), ("colidir", "")]),
    "ondas": ({}, [("onda", ""), ("comprimento", ""), ("frequencia", ""), ("amplitude", "")]),
    "circuito": ({"tensao": 12, "resistencia": 4}, [("medir", ""), ("ligar", ""), ("desligar", ""), ("ligar", "")]),
    "optica@prisma": ({"tipo": "prisma"}, [("raio", ""), ("dispersar", "")]),
    "optica@lente": ({"tipo": "lente"}, [("raio", ""), ("focar", "")]),
    "optica@espelho": ({"tipo": "espelho"}, [("raio", ""), ("refletir", "")]),
    "tabela-periodica": ({}, [("destacar", "Au"), ("grupo", "gases nobres"), ("destacar", "C")]),
    "atomo-bohr": ({"elemento": "Na"}, [("camadas", ""), ("saltar", ""), ("ion", "")]),
    "molecula": ({"formula": "C2H6O"}, [("montar", ""), ("ligacoes", ""), ("rotular", ""), ("girar", "")]),
    "molecula@agua": ({"formula": "H2O"}, [("montar", ""), ("rotular", ""), ("girar", "")]),
    "reacao": ({"equacao": "CH4 + 2 O2 -> CO2 + 2 H2O"}, [("equacao", ""), ("reagir", ""), ("balancear", "")]),
    "estados": ({"substancia": "água"}, [("agitar", ""), ("aquecer", ""), ("aquecer", ""), ("resfriar", "")]),
}


def gallery(names: list[str] | None = None, step: float = 2.6, fps: int = 10, workers: int = 4,
            render: bool = True, vertical: bool = False) -> dict:
    """Renderiza (rascunho) cada cenário com todas as ações e o boneco, e monta uma folha de contato."""
    import math
    import shutil

    from studio.finish import WORKSPACE
    from studio.media import run_ffmpeg
    from studio.project import SCRATCH
    from studio.render import hyperframes_render, prepare_composition

    cat = catalog()
    names = names or list(cat)
    bad = [n for n in names if n.split("@")[0] not in cat]
    if bad:
        raise StudioError(f"cenários inexistentes: {', '.join(bad)}")
    scenes, t, shots = [], 0.0, []
    for full in names:
        n = full.split("@")[0]
        m = cat[n]
        demo = DEMO.get(full) or DEMO.get(n)
        reps = 3 if n == "estrada-tempo" else 1
        plan = demo[1] if demo else [(x, None) for x in m["acoes"] for _ in range(reps)]
        evs, count = [], {}
        for j, (a, txt) in enumerate(plan):
            meta = m["acoes"][a]
            c = count.get(a, 0)
            count[a] = c + 1
            evs.append({"do": a, "t": round(t + 1.4 + j * step, 3), "text": txt if txt is not None else
                        DEMO_TEXT.get(a, "") if a != "placa" else ["1665", "1687", "1727"][c % 3], "n": c, "spot": _spot_for(m, a, "", c),
                        "react": meta.get("r", ""), "delay": meta.get("a", 0.2), "hold": meta.get("h", 1.2)})
        dur = round(1.4 + len(evs) * step + 1.0, 3)
        texts = {"quadro-negro": ["Leis do movimento"], "detetive": ["Testemunha", "Arma"], "balanca": ["Ouro", "Penas"]}.get(n, [])
        scenes.append({"id": f"g{len(scenes)}", "kind": "set", "start": round(t, 3), "dur": dur, "trans": "fade", "beats": [],
                       "set": {"name": n, "spots": m["spots"], "start": m["start"], "focus": m["focus"], "camera": "auto",
                               "texts": texts, "events": evs, "params": params_of(m, demo[0] if demo else {})}})
        shots += [(n, evs[0]["t"] + 1.1), (n, evs[-1]["t"] + 1.3)]
        t = round(t + dur, 3)
    total = t
    mouth = [round(max(0.0, 0.35 + 0.35 * math.sin(i * 0.9) * math.sin(i * 0.13)), 3)
             for i in range(int(total * 30) + 1)]
    data = {"duration": total, "offset": 0, "total": total, "style": "minimal", "brand": {}, "look": "classic",
            "scenes": scenes, "groups": [], "finale": [], "guide": True, "outro": "", "backs": [], "mouth": mouth,
            "mouth_w": [], "moods": [], "last_word": None}
    tag = "vertical" if vertical else "wide"
    if vertical:
        data["style"] = "karaoke"
    comp = prepare_composition("explainer-v1" if vertical else "documentary-v1", SCRATCH / f"sets-gallery-{tag}" / "comp")
    index = comp / "index.html"
    index.write_text(index.read_text(encoding="utf-8").replace("__DURATION__", f"{total:.3f}").replace("<!--__CLIPS__-->", ""),
                     encoding="utf-8")
    (comp / "video-data.js").write_text("window.__VIDEO__ = " + json.dumps(data, ensure_ascii=False) + ";\n", encoding="utf-8")
    if vertical:   # o vertical toca a narração: a galeria usa silêncio
        (comp / "assets").mkdir(exist_ok=True)
        run_ffmpeg(["-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo", "-t", f"{total:.2f}", "-c:a", "aac",
                    str(comp / "assets" / "audio.m4a")], SCRATCH / "sets-gallery-vertical" / "audio.log")
    if not render:
        return {"comp": str(comp), "seconds": total}
    out_dir = WORKSPACE / "library" / "sets-gallery"
    out_dir.mkdir(parents=True, exist_ok=True)
    log = out_dir / "render.log"
    log.unlink(missing_ok=True)
    video = SCRATCH / f"sets-gallery-{tag}" / "galeria.mp4"
    video.unlink(missing_ok=True)
    hyperframes_render(comp, video, log, "draft", workers, fps=str(fps))
    shutil.copy2(video, out_dir / f"galeria_{tag}.mp4")
    fr = SCRATCH / f"sets-gallery-{tag}" / "frames"
    shutil.rmtree(fr, ignore_errors=True)
    fr.mkdir(parents=True)
    for i, (_, at) in enumerate(shots):
        run_ffmpeg(["-ss", f"{min(at, total - 0.1):.2f}", "-i", str(video), "-frames:v", "1", "-vf", "scale=-2:540" if vertical else "scale=640:-1",
                    str(fr / f"f{i:03d}.png")], log)
    cols = 8 if vertical else 4
    rows = (len(shots) + cols - 1) // cols
    sheet = out_dir / f"galeria_{tag}.png"
    run_ffmpeg(["-i", str(fr / "f%03d.png"), "-vf", f"tile={cols}x{rows}:padding=6:color=white", "-frames:v", "1",
                str(sheet)], log)
    return {"video": str(out_dir / f"galeria_{tag}.mp4"), "sheet": str(sheet), "sets": names, "seconds": total,
            "frames": [n for n, _ in shots]}
