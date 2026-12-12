r"""Bandeiras de países e estados para o map-v2 (`fill_flag`: território com a própria bandeira, desbotada).

Busca no Wikimedia Commons (liberado pelo AGENTS.md, regra 8) pelos nomes de arquivo usuais
("Flag of Brazil.svg", "Bandeira do Pará.svg", ...), baixa a miniatura PNG para `assets/media/bandeira-<nome>.png`
do projeto e grava o `.license.json` (regra 6). Uma vez baixada, a bandeira é reaproveitada sem rede.
Sem rede ou sem arquivo encontrado, o território cai na cor sólida (`fill_color`) e o motivo volta em `faltam`.

Storyboard e render rodam sem rede (ADR-054): baixe antes com
`$env:STUDIO_NETWORK_MODE='bridge'; .\studio geo flags <slug>` (o storyboard avisa em `bandeiras_faltando`).
"""

from __future__ import annotations

import re
import time

from studio.geo import _norm
from studio.project import Project, StudioError

PAUSE = 1.0   # entre chamadas ao Commons (evita o 429 de rajada)
WIDTH = 500   # tamanho padrão de miniatura do Commons; o território raramente passa disso na tela


def slug_of(name: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", _norm(name)).strip("-")[:40] or "x"


def candidates(shape: dict) -> list[str]:
    """Títulos prováveis no Commons para a bandeira do território. Estados primeiro pelos nomes que não confundem com
    a cidade de mesmo nome ("Bandeira do estado de São Paulo", "Flag of São Paulo (state)"); países em inglês."""
    names = list(dict.fromkeys(n for n in (shape.get("en"), shape.get("name"), shape.get("label")) if n))
    out: list[str] = []
    if shape.get("kind") == "states":
        for n in names:
            out += [f"File:Bandeira do estado de {n}.svg", f"File:Bandeira do estado do {n}.svg",
                    f"File:Bandeira do estado da {n}.svg", f"File:Flag of {n} (state).svg"]
    for n in names:
        out += [f"File:Flag of {n}.svg", f"File:Flag of the {n}.svg",
                f"File:Bandeira do {n}.svg", f"File:Bandeira da {n}.svg", f"File:Bandeira de {n}.svg",
                f"File:Flag of {n}.png"]
    return list(dict.fromkeys(out))


def _existing(project: Project, name: str) -> str | None:
    for ext in (".png", ".jpg", ".webp"):
        p = project.path("assets", "media", f"bandeira-{slug_of(name)}{ext}")
        if p.exists() and p.with_name(p.name + ".license.json").exists():
            return f"projects/{project.slug}/assets/media/{p.name}"
    return None


def _find_title(titles: list[str]) -> str | None:
    from studio import images

    data = images._api({"titles": "|".join(titles[:50]), "redirects": "1"})
    q = data.get("query", {})
    found = {p["title"] for p in q.get("pages", []) if not p.get("missing") and not p.get("invalid")}
    alias = {r["from"]: r["to"] for r in q.get("redirects", [])}
    alias.update({n["from"]: n["to"] for n in q.get("normalized", [])})
    for t in titles:
        real = alias.get(alias.get(t, t), alias.get(t, t))
        if real in found:
            return real
    return None


def _retry(fn, *a, **k):
    """O Commons limita rajadas (429): espera e tenta de novo, sem insistir além disso."""
    for wait in (0, 12, 30):
        time.sleep(wait)
        try:
            return fn(*a, **k)
        except StudioError as exc:
            if "429" not in str(exc) or wait == 30:
                raise
    return None


def override_for(shape: dict, flag_files: dict[str, str] | None) -> str | None:
    """Bandeira de época do roteiro (`flag_files`) para o território: chave casa com nome, rótulo ou nome em inglês."""
    if not flag_files:
        return None
    names = {_norm(n) for n in (shape.get("name"), shape.get("label"), shape.get("en")) if n}
    return next((rel for k, rel in flag_files.items() if _norm(k) in names), None)


def ensure(project: Project, shapes: list[dict],
           flag_files: dict[str, str] | None = None) -> tuple[dict[str, str], list[str]]:
    """{nome do território: arquivo licenciado do projeto} para cada forma; e a lista do que não deu.
    `flag_files` (roteiro): bandeira de época escolhida pelo autor, usada antes de procurar a atual no Commons."""
    from studio import images
    from studio.finish import WORKSPACE

    got: dict[str, str] = {}
    faltam: list[str] = []
    for sh in shapes:
        name = sh["name"]
        own = override_for(sh, flag_files)
        if own is not None:
            if (WORKSPACE / own).is_file():
                got[name] = own
            else:
                faltam.append(f"{name}: flag_files aponta para arquivo inexistente ({own})")
            continue
        rel = _existing(project, name)
        if rel is None:
            try:
                title = _retry(_find_title, candidates(sh))
                if title is None:
                    faltam.append(f"{name}: bandeira não achada no Commons")
                    continue
                time.sleep(PAUSE)
                rel = _retry(images.get, project.slug, title, f"bandeira-{slug_of(name)}", width=WIDTH)["file"]
                time.sleep(PAUSE)
            except StudioError as exc:
                faltam.append(f"{name}: {str(exc)[:80]}")
                if "429" not in str(exc) and "Commons" in str(exc) and "acesso" in str(exc):
                    faltam.append("sem rede: rode com $env:STUDIO_NETWORK_MODE='bridge'")
                    break
                continue
        got[name] = rel
    return got, faltam


def territories(script) -> list[dict]:
    """Territórios das cenas com `fill_flag` (as mesmas formas que o map_data desenha)."""
    from studio import geo

    out: dict[str, dict] = {}
    for sc in script.scenes:
        g = sc.visual.geo if sc.visual.kind == "geo" else None
        if not (g and g.fill_flag):
            continue
        shapes = []
        if g.fill:
            shapes += geo.vector_shapes("countries", g.fill)
        if g.states:
            shapes += geo.vector_shapes("states", None if g.states == ["*"] else g.states, country=g.states_country)
        for sh in shapes:
            out.setdefault(sh["name"], sh)
    return list(out.values())


def prefetch(slug: str) -> dict:
    """`studio geo flags <slug>`: baixa (uma vez) as bandeiras que o roteiro pede."""
    from studio.contracts import Script

    project = Project(slug).require()
    script = Script.model_validate_json(project.path("plan", "script.json").read_text(encoding="utf-8"))
    terr = territories(script)
    got, faltam = ensure(project, terr, script.flag_files)
    return {"project": slug, "territorios": len(terr), "bandeiras": len(got), "faltam": faltam}


def _color_name(h: int, sat: int, val: int) -> str:
    """Nome grosseiro da cor (HSV do OpenCV: H 0–180): o que o olho distingue de longe numa bandeira."""
    if val < 50:
        return "preto"
    if sat < 55:
        return "branco" if val > 170 else "cinza"
    for lim, name in ((10, "vermelho"), (22, "laranja"), (35, "amarelo"), (85, "verde"), (100, "celeste"),
                      (130, "azul"), (170, "roxo")):
        if h < lim:
            return name
    return "vermelho"


def signature(path) -> tuple | None:
    """Assinatura visual da bandeira: eixo das listras + sequência de cores ("h", amarelo, azul, vermelho).
    Colômbia, Equador e Venezuela dão a mesma; Rússia (branco, azul, vermelho) não. Estrelas e brasões pequenos
    não contam: somem no território."""
    import cv2

    img = cv2.imread(str(path), cv2.IMREAD_COLOR)
    if img is None:
        return None
    W_, H_ = 24, 16
    hsv = cv2.cvtColor(cv2.resize(img, (W_, H_), interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2HSV)
    names = [[_color_name(*map(int, hsv[y, x])) for x in range(W_)] for y in range(H_)]

    def seq(lines):
        runs: list[list] = []
        for ln in lines:
            m = max(set(ln), key=ln.count)          # cor que domina a linha
            if runs and runs[-1][0] == m:
                runs[-1][1] += 1
            else:
                runs.append([m, 1])
        out = []   # faixa de 1 linha é emenda entre duas listras (mistura de cor), não listra
        for m, n in runs:
            if (n >= 2 or len(runs) == 1) and (not out or out[-1] != m):
                out.append(m)
        return tuple(out)
    rows, cols = seq(names), seq([list(c) for c in zip(*names)])
    return ("h", *rows) if len(rows) >= len(cols) else ("v", *cols)


def similar_groups(paths: dict[str, object]) -> list[list[str]]:
    """Grupos de territórios cujas bandeiras se confundem no mapa (mesma assinatura de listras e cores)."""
    groups: dict[tuple, list[str]] = {}
    for n, p in sorted(paths.items()):
        sig = signature(p)
        if sig and len(sig) > 2:   # bandeira lisa ou de uma cor só não entra
            groups.setdefault(sig, []).append(n)
    return [g for g in groups.values() if len(g) > 1]
