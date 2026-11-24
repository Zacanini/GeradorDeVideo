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
BIBLE = ROOT / "biblias.md"
VOICES = {"pm_alex", "pm_santa", "pf_dora"}
# acessórios que o boneco sabe desenhar (templates/hyperframes/shared/guide.js, ACCESSORIES)
ACCESSORIES = {"oculos-protecao", "jaleco", "chapeu-explorador", "relogio-bolso", "cachecol", "livro",
               "headset", "oculos-vr", "bone-detetive", "lupa"}
LOOKS = {"classic", "cinema"}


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


def show(slug: str) -> dict:
    return {"slug": slug, "ficha": get(slug), "ficha_path": f"universo-palito/canais/{slug}.json",
            "biblia": bible_section(slug)}


def suggest(text: str) -> list[str]:
    """Canais cujos temas aparecem no texto (um mesmo tema pode servir a vários canais: a escolha é editorial)."""
    from studio.sets import _norm

    t = f" {_norm(text)} "
    score = {k: sum(1 for w in c.get("temas", []) if f" {_norm(w)}" in t) for k, c in channels().items()}
    return [k for k, s in sorted(score.items(), key=lambda kv: -kv[1]) if s > 0]
