"""Universo Palito: canais e personas do apresentador (vídeos do zero).

Cada canal tem:
- a bíblia em texto (`universo-palito/biblias.md`, uma seção por canal), lida pelo agente que escreve;
- a ficha técnica (`universo-palito/canais/<slug>.json`), lida aqui.

A ficha preenche os padrões do roteiro: voz, velocidade, pausas, look e trilha, só onde o roteiro não definiu nada.
Ela também entrega ao template a persona do boneco: acessórios, cor e energia.

Cortes e polish não passam por aqui (o boneco e as personas são só dos vídeos do zero).
"""

from __future__ import annotations

import json
from functools import lru_cache
from pathlib import Path

from studio.project import WORKSPACE, StudioError

ROOT = WORKSPACE / "universo-palito"
DIR = ROOT / "canais"
CONT = ROOT / "continuidade"
BIBLE = ROOT / "biblias.md"
VOICES = {"pm_alex", "pm_santa", "pf_dora"}
# acessórios que o boneco sabe desenhar (templates/hyperframes/shared/guide.js, ACCESSORIES)
ACCESSORIES = {"oculos-protecao", "jaleco", "chapeu-explorador", "relogio-bolso", "cachecol", "livro",
               "headset", "oculos-vr", "bone-detetive", "lupa"}
LOOKS = {"classic", "cinema"}
CARD_WORDS = 5   # cartão de conflito do quadro 0: até ~5 palavras em 1–2 linhas (contracts.Retention.hook_card)


def _check(slug: str, c: dict) -> dict:
    need = ["canal", "persona", "secao", "voz", "boneco"]
    miss = [k for k in need if k not in c]
    if miss:
        raise StudioError(f"canal {slug}: faltam {', '.join(miss)} na ficha")
    v = c["voz"]
    if v.get("voice") not in VOICES:
        raise StudioError(f"canal {slug}: voz '{v.get('voice')}' desconhecida (use {', '.join(sorted(VOICES))})")
    if not 0.7 <= float(v.get("speed", 1.05)) <= 1.4:
        raise StudioError(f"canal {slug}: velocidade fora de 0,7..1,4")
    if not 0.5 <= float(v.get("pausa", 1.0)) <= 2.5:
        raise StudioError(f"canal {slug}: pausa fora de 0,5..2,5")
    b = c["boneco"]
    bad = [a for a in b.get("acessorios", []) if a not in ACCESSORIES]
    if bad:
        raise StudioError(f"canal {slug}: acessórios desconhecidos: {', '.join(bad)}")
    if not 0.6 <= float(b.get("energia", 1.0)) <= 1.6:
        raise StudioError(f"canal {slug}: energia fora de 0,6..1,6")
    look = c.get("roteiro", {}).get("look")
    if look and look not in LOOKS:
        raise StudioError(f"canal {slug}: look '{look}' desconhecido")
    music = c.get("roteiro", {}).get("music")
    if music and not (WORKSPACE / music).exists():
        raise StudioError(f"canal {slug}: trilha '{music}' não encontrada")
    g = c.get("ganchos")
    if g is not None:   # moldes de embalagem (skill engajamento-shorts)
        for card in g.get("cartao", []):
            if not (isinstance(card, list) and 1 <= len(card) <= 2 and all(isinstance(x, str) and x for x in card)):
                raise StudioError(f"canal {slug}: ganchos.cartao {card!r} deve ter 1 ou 2 linhas de texto")
            if sum(len(x.split()) for x in card) > CARD_WORDS:
                raise StudioError(f"canal {slug}: ganchos.cartao {card!r} passa de {CARD_WORDS} palavras")
    cr = c.get("cta_recompensa", [])
    if not (isinstance(cr, list) and all(isinstance(x, str) and x for x in cr)):
        raise StudioError(f"canal {slug}: cta_recompensa deve ser uma lista de frases")
    return c


@lru_cache(maxsize=None)
def channels() -> dict[str, dict]:
    if not DIR.exists():
        return {}
    return {p.stem: _check(p.stem, json.loads(p.read_text(encoding="utf-8"))) for p in sorted(DIR.glob("*.json"))}


def get(slug: str) -> dict:
    c = channels().get(slug)
    if c is None:
        raise StudioError(f"canal '{slug}' não existe; canais: {', '.join(channels()) or 'nenhum'}")
    return c


def bible_section(slug: str) -> str:
    """Texto da bíblia do canal + a base comum (seção 0), para o agente ler antes de escrever."""
    text = BIBLE.read_text(encoding="utf-8")
    c = get(slug)

    def section(head: str) -> str:
        i = text.find(head)
        if i < 0:
            raise StudioError(f"seção '{head}' não encontrada em {BIBLE.name}")
        j = text.find("\n## ", i + len(head))
        return text[i: j if j > 0 else len(text)].rstrip().rstrip("-").rstrip()

    return section("## 0. Base comum") + "\n\n" + section(c["secao"])


def apply(script) -> None:
    """Padrões do canal no roteiro, só onde o roteiro não definiu (campos explícitos vencem)."""
    if not script.channel:
        return
    c = get(script.channel)
    given = script.model_fields_set
    v, r = c["voz"], c.get("roteiro", {})
    if "voice" not in given:
        script.voice = v["voice"]
    if "speed" not in given and "speed" in v:
        script.speed = float(v["speed"])
    if "intonation" not in given and "entonacao" in v:
        script.intonation = float(v["entonacao"])
    if "look" not in given and r.get("look"):
        script.look = r["look"]
    if "music" not in given and r.get("music"):
        script.music = r["music"]
    pausa = float(v.get("pausa", 1.0))
    if pausa != 1.0:   # respiro entre cenas no ritmo da persona (só nas cenas sem hold_ms explícito)
        for sc in script.scenes:
            if "hold_ms" not in sc.model_fields_set:
                sc.hold_ms = min(3000, round(sc.hold_ms * pausa))


def persona(script) -> dict | None:
    """O que o template precisa para desenhar o boneco da persona."""
    if not getattr(script, "channel", None):
        return None
    c = get(script.channel)
    b = c["boneco"]
    return {"canal": script.channel, "nome": c["persona"], "cor": b.get("cor", "#2f6fd0"),
            "acessorios": list(b.get("acessorios", [])), "energia": float(b.get("energia", 1.0))}


def listing() -> list[dict]:
    return [{"slug": k, "canal": c["canal"], "persona": c["persona"], "voz": f'{c["voz"]["voice"]} x{c["voz"].get("speed", 1.05)}',
             "acessorios": c["boneco"].get("acessorios", [])} for k, c in channels().items()]


EMBALAGEM = ("embalagem antes do roteiro: título no molde de `ganchos.titulo`, cartão de conflito do quadro 0 "
             "(`retention.hook_card`, 1–2 linhas, até 5 palavras) e grande pergunta (`retention.big_question`); "
             "a chamada final usa `cta_recompensa` (palavra-chave + recompensa). Método: skill engajamento-shorts")


def show(slug: str) -> dict:
    c = get(slug)
    return {"slug": slug, "ganchos": c.get("ganchos", {}), "cta_recompensa": c.get("cta_recompensa", []),
            "embalagem": EMBALAGEM, "ficha": c, "ficha_path": f"universo-palito/canais/{slug}.json",
            "biblia": bible_section(slug)}


def suggest(text: str) -> list[str]:
    """Canais cujos temas aparecem no texto (um mesmo tema pode servir a vários canais: a escolha é editorial)."""
    from studio.sets import _norm

    t = f" {_norm(text)} "
    score = {k: sum(1 for w in c.get("temas", []) if f" {_norm(w)}" in t) for k, c in channels().items()}
    return [k for k, s in sorted(score.items(), key=lambda kv: -kv[1]) if s > 0]


# ── caderno de continuidade ──────────────────────────────────────────────────────────────────────────────────
def notebook(canal: str) -> list[dict]:
    """Episódios já feitos no canal (o que a persona já disse e mostrou), do mais antigo ao mais novo."""
    p = CONT / f"{canal}.json"
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else []


def _bordao_key(text: str) -> str:
    from studio.sets import _norm

    return _norm(text.split("…")[0].split("...")[0])[:40]


def episode(script) -> dict:
    """Resumo do episódio para o caderno: tema, piadas, bordões, cenários, pessoas, CTA."""
    from studio.sets import _norm

    c = get(script.channel)
    allnar = " ".join(sc.narration for sc in script.scenes)
    used = [k for k, b in (c.get("bordoes") or {}).items() if _bordao_key(b) and _bordao_key(b) in _norm(allnar)]
    sets, people = [], []
    for sc in script.scenes:
        st = getattr(sc.visual, "set", None)
        if st is not None and getattr(st, "name", "") and st.name not in sets:
            sets.append(st.name)
        for sh in getattr(sc.visual, "shots", None) or []:
            if getattr(sh, "heading", "") and sh.heading not in people:
                people.append(sh.heading)
    return {"slug": script.project, "titulo": script.title, "gancho": script.hook,
            "piadas": [sc.narration for sc in script.scenes if sc.mood == "playful"],
            "bordoes": used, "cenarios": sets, "imagens": people,
            "cta": script.scenes[-1].narration if script.scenes else ""}


def register(script, project=None) -> str:
    """Grava (ou atualiza) o episódio no caderno do canal. Chamado pelo `studio pacote` quando há vídeo final."""
    import datetime as _dt

    CONT.mkdir(parents=True, exist_ok=True)
    eps = [e for e in notebook(script.channel) if e.get("slug") != script.project]
    ep = episode(script)
    ep["data"] = _dt.date.today().isoformat()
    eps.append(ep)
    p = CONT / f"{script.channel}.json"
    p.write_text(json.dumps(eps, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    return p.relative_to(WORKSPACE).as_posix()


# ── conferência do roteiro contra a bíblia ────────────────────────────────────────────────────────────────────
HUMOR_MIN = {"baixo": 0, "médio": 1, "medio": 1, "alto": 1}
HUMOR_MAX = {"baixo": 1}
# começos que quase sempre são pergunta (como/quando/porque também abrem afirmações)
ASK = ("qual", "quais", "quantos", "quantas", "por que", "cadê", "será que", "pra que", "para que")


ASSINATURA = "Esse foi mais um vídeo do Universo Palito!"


def check(script) -> list[str]:
    """Alertas de persona: o roteiro está na voz do canal? (mecânico; o julgamento editorial continua do agente)"""
    import re

    from studio.prosody import _LEAD
    from studio.sets import _norm

    if not getattr(script, "channel", None):
        return ["vídeo do zero sem canal (campo \"channel\")"]
    c = get(script.channel)
    v, b, r = c["voz"], c["boneco"], c.get("roteiro", {})
    given = script.model_fields_set
    al = []
    if "voice" in given and script.voice != v["voice"]:
        al.append(f"voz {script.voice} no roteiro; a persona usa {v['voice']} (só mude se o usuário pediu)")
    if "speed" in given and abs(script.speed - float(v.get("speed", script.speed))) > 0.01:
        al.append(f"velocidade {script.speed} no roteiro; a persona usa {v.get('speed')}")
    ok_moods = set(b.get("climas", [])) | {"neutral", "playful", "happy"}
    fora = sorted({sc.mood for sc in script.scenes} - ok_moods)
    n_fora = sum(1 for sc in script.scenes if sc.mood not in ok_moods)
    if fora and n_fora * 3 > len(script.scenes):   # um clima pontual (tensão no ultimato) é editorial
        al.append(f"climas fora do jeito da persona: {', '.join(fora)} (climas dela: {', '.join(b.get('climas', []))})")
    humor = str(r.get("humor", "médio")).lower()
    piadas = sum(1 for sc in script.scenes if sc.mood == "playful")
    if piadas < HUMOR_MIN.get(humor, 1):
        al.append(f"humor {humor} pede ao menos uma piada marcada com mood \"playful\" (nenhuma)")
    if humor in HUMOR_MAX and piadas > HUMOR_MAX[humor]:
        al.append(f"humor {humor}: {piadas} cenas playful é demais para esta persona")
    for sc in script.scenes:
        for frase in re.split(r"(?<=[.!?…])\s+", sc.narration.strip()):
            head = _LEAD.sub("", frase).lower()
            if frase and frase[-1] != "?" and any(head.startswith(w + " ") for w in ASK):
                al.append(f"cena {sc.id}: \"{frase[:50]}\" parece pergunta mas não termina em \"?\" (a voz não sobe)")
    if not script.hook:
        al.append("sem hook (promessa dos 2 primeiros segundos)")
    ret = script.retention
    falta = [n for n, v in (("cartão de conflito (retention.hook_card)", ret.hook_card),
                            ("grande pergunta (retention.big_question)", ret.big_question)) if not v]
    if falta:
        al.append(f"embalagem incompleta: sem {' nem '.join(falta)}; moldes em `studio canais show {script.channel}`")
    if script.scenes and len(script.scenes[0].narration.split()) > 26:
        al.append(f"abertura com {len(script.scenes[0].narration.split())} palavras: o gancho deve caber em ~2 s de promessa")
    last = script.scenes[-1] if script.scenes else None
    if last is not None:
        if script.format == "vertical" and not any(s.style == "cta" for s in last.say):
            al.append("última cena sem chamada (say style \"cta\")")
        if "?" not in last.narration and not re.search(r"coment|segue|siga|inscrev", _norm(last.narration)):
            al.append("CTA final sem pergunta ao público nem pedido de comentário/seguir")
        # assinatura do canal (usuário, 2026-11-24): a fala de fecho cita o Universo Palito; o selo entra nessa hora
        if "universo palito" not in _norm(last.narration):
            al.append(f"última cena sem a assinatura: inclua \"{ASSINATURA}\" antes da pergunta final")
    if not script.guide:
        al.append("vídeo do zero sem o boneco (guide: false)")
    # continuidade: não repetir piada nem tema de episódio anterior
    mine = {_norm(sc.narration) for sc in script.scenes if sc.mood == "playful"}
    for ep in notebook(script.channel):
        if ep.get("slug") == script.project:
            continue
        rep_j = mine & {_norm(p) for p in ep.get("piadas", [])}
        if rep_j:
            al.append(f"piada repetida do episódio {ep['slug']}")
        if _norm(ep.get("titulo", "")) == _norm(script.title):
            al.append(f"título igual ao do episódio {ep['slug']}")
    pub = script.publicacao
    if not pub.resumo or not pub.capa.texto:
        al.append("publicacao sem resumo ou sem texto de capa (studio pacote usa o título)")
    return al

