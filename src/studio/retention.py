"""Papéis de retenção (camada 3): do contrato do roteiro (`Scene.roles/cue/stamp`, `Script.retention`) para os
instantes que o componente comum `templates/hyperframes/shared/retention.js` desenha e para os sons.

Tudo em ms inteiros e em tempo ABSOLUTO do vídeo (o wide renderiza por capítulo e soma `offset` no template).
Ver agent-skills/engajamento-shorts/references/ganchos-referencias-2026-12.md.
"""

from __future__ import annotations

HOOK_MIN_MS, HOOK_MAX_MS = 1200, 2200       # cartão de conflito: fica ~2 s ou até o 1º `say`
CUE_ROLES = ("finta", "pergunta_publico", "regancho", "plantio", "pagamento")
CUE_HOLD_MS = {"finta": 1700, "pergunta_publico": 2000, "regancho": 1500}
DEFAULT_TEXT = {"finta": "ERRADO", "pergunta_publico": "", "regancho": ""}


def word_ms(words: list[dict], t: dict, at: str, after_ms: int | None = None) -> int | None:
    """Instante (ms absolutos) em que a palavra `at` é falada na cena; None se não achou."""
    if not at or not words:
        return None
    from studio.brief import item_cues, word_cue

    a, b = t["start_ms"], t["start_ms"] + t["dur_ms"]
    c = word_cue(words, a, b, at, after_ms) or item_cues(words, a, b, [at])[0]
    return None if c is None else round(c * 1000)


def _cue_ms(sc, t: dict, words: list[dict]) -> int:
    at = sc.cue.at if sc.cue else ""
    w = word_ms(words, t, at)
    return w if w is not None else t["start_ms"] + 250


def _accent(script) -> str:
    try:
        from studio.channels import persona

        p = persona(script)
    except Exception:   # canal desconhecido não derruba o render: usa o laranja das referências
        p = None
    return (p or {}).get("cor") or "#ff8a1f"


def retention_data(script, timeline: list[dict], words: list[dict]) -> dict | None:
    """Dados do componente de retenção; None quando o roteiro não usa nenhum papel."""
    ret = script.retention
    scenes = list(zip(script.scenes, timeline))
    if not (ret.hook_card or ret.checklist or any(sc.roles or sc.stamp for sc, _ in scenes)):
        return None
    total = timeline[-1]["start_ms"] + timeline[-1]["dur_ms"]
    out: dict = {"accent": _accent(script), "total": total, "hook": None, "stamps": [], "checklist": None, "cues": []}
    if ret.hook_card:
        sc0, t0 = scenes[0]
        t1 = HOOK_MAX_MS
        if sc0.say and words:
            from studio.brief import say_times

            t1 = min(t1, round(say_times(sc0, t0, words)[0] * 1000) - 100)
        out["hook"] = {"lines": [x.upper() for x in ret.hook_card], "t1": max(HOOK_MIN_MS, t1)}
    for sc, t in scenes:
        if sc.stamp:
            out["stamps"].append({"t": t["start_ms"], "text": sc.stamp})
    if ret.checklist and ret.checklist.items:
        by_id = {sc.id: (sc, t) for sc, t in scenes}
        items = []
        for it in ret.checklist.items:
            if it.scene not in by_id:
                continue
            _, t = by_id[it.scene]
            w = word_ms(words, t, it.at)
            items.append({"text": it.text, "t": w if w is not None else t["start_ms"] + 300})
        if items:
            out["checklist"] = {"title": ret.checklist.title, "items": items}
    plant = ""
    for k, (sc, t) in enumerate(scenes):
        for role in sc.roles:
            if role not in CUE_ROLES:
                continue
            at = _cue_ms(sc, t, words)
            end = t["start_ms"] + t["dur_ms"]
            text = (sc.cue.text if sc.cue else "") or DEFAULT_TEXT.get(role, "")
            if role == "plantio":
                plant = text = text or plant
            elif role == "pagamento":
                text = text or plant
            if role in ("plantio", "pagamento") and not text:
                continue
            if role == "pergunta_publico" and not text:
                text = ret.big_question[:40]
            cue = {"role": role, "scene": sc.id, "t": at, "end": end, "text": text.upper() if role == "finta" else text}
            if role in CUE_HOLD_MS:
                cue["end"] = max(at + 900, min(end, at + CUE_HOLD_MS[role]))
            cue["react"] = role == "finta" and not sc.guide   # o boneco reage se a cena não tem beat próprio
            out["cues"].append(cue)
    return out


def cue_moments(data: dict | None) -> list[tuple[str, int]]:
    """(rótulo, ms) de cada efeito: um quadro de revisão em cada um (storyboard e `revisar`)."""
    if not data:
        return []
    out: list[tuple[str, int]] = []
    if data.get("hook"):
        out.append(("hook_card", 400))
    for c in data.get("cues", []):
        out.append((c["role"], c["t"] + (650 if c["role"] != "pergunta_publico" else 900)))
    cl = data.get("checklist")
    if cl:
        out.append(("checklist", cl["items"][-1]["t"] + 500))
    for s in data.get("stamps", [])[:2]:
        out.append(("stamp", s["t"] + 700))
    seen, uniq = set(), []
    for lab, ms in sorted(out, key=lambda x: x[1]):
        ms = min(ms, data["total"] - 80)
        if all(abs(ms - m) > 120 for m in seen):
            seen.add(ms)
            uniq.append((lab, ms))
    return uniq


CUE_SFX = {"finta": (0, "hit"), "regancho": (-220, "whoosh"), "pergunta_publico": (0, "pop"), "plantio": (0, "pop"),
           "pagamento": (0, "pop")}


def sfx_events(data: dict | None, cues: bool = True) -> list[tuple[int, str]]:
    """Sons dos efeitos (mesmos instantes que o componente anima). `cues=False`: só cartão e lista (os efeitos de
    cena já saem de `sfx.speech_events` -> `scene_sfx`)."""
    if not data:
        return []
    ev: list[tuple[int, str]] = []
    if data.get("hook"):
        ev.append((60, "hit"))
    for it in (data.get("checklist") or {}).get("items", []):
        ev.append((max(0, it["t"] - 520), "swish"))   # item desliza para a lista
        ev.append((it["t"], "tick"))                  # ✓
    if cues:
        for c in data.get("cues", []):
            d, name = CUE_SFX[c["role"]]
            ev.append((max(0, c["t"] + d), name))
    return ev


def scene_sfx(sc, t: dict, words: list[dict]) -> list[tuple[int, str]]:
    """Sons dos papéis de UMA cena (finta, regancho...), no mesmo instante de `retention_data`."""
    ev = []
    for role in sc.roles:
        if role in CUE_SFX:
            d, name = CUE_SFX[role]
            ev.append((max(0, _cue_ms(sc, t, words) + d), name))
    return ev


def reaction_beats(sc, t: dict, words: list[dict]) -> list[dict]:
    """finta sem ação própria do boneco: ele se assusta na palavra do carimbo (beat no formato de resolve_beats)."""
    if "finta" not in sc.roles or sc.guide:
        return []
    at = _cue_ms(sc, t, words) / 1000
    return [{"t": round(max(0.0, at - 0.05), 3), "act": "surprise", "hold": 1.2, "prop": "", "show": "", "to": [540, 700],
             "place": None, "point_to": "", "spot": "", "sound": ""}]


def cue_shots(index, moments: list[tuple[str, float]], sdir, size: tuple[int, int], budget_ms: int = 4000) -> list:
    """Quadros da composição (com SEEK_JS) nos instantes LOCAIS `moments` [(rótulo, s)]: para o storyboard."""
    import subprocess

    from studio.finish import _chrome

    sdir.mkdir(parents=True, exist_ok=True)
    out = []
    for j, (lab, at) in enumerate(moments):
        f = sdir / f"r{len(list(sdir.glob('r*.png'))):02d}_{lab}.png"
        subprocess.run([_chrome(), "--headless", "--no-sandbox", "--disable-gpu", "--allow-file-access-from-files",
                        "--hide-scrollbars", f"--window-size={size[0]},{size[1]}", f"--virtual-time-budget={budget_ms}",
                        f"--screenshot={f}", index.as_uri() + f"#t={max(0.0, at):.3f}"],
                       capture_output=True, timeout=180, check=False)
        if f.exists():
            out.append(f)
    return out
