"""Pacote de publicação de um vídeo do zero: capa e textos para YouTube Shorts, Instagram Reels e TikTok.

Nada é postado: o pacote fica em `output/` para o usuário publicar (postar exige o ok dele, AGENTS regra 5).

- Capa 1080x1920 (`output/capa.jpg`): imagem do assunto escurecida, faixa do canal, texto grande do gancho e o
  boneco grande com a persona do canal. O essencial fica no centro 1080x1350, que é o que o feed do Instagram mostra.
- Textos (`output/publicacao.md` e `.json`): título, descrição, legendas e hashtags no tom do canal, com fontes e
  créditos de mídia tirados de `output/creditos.txt`, e o aviso de voz sintética.

O editorial (título, resumo, texto da capa) é do agente, em `publicacao` no roteiro; aqui só se monta e se valida.
"""

from __future__ import annotations

import html
import json
import re
import shutil
import subprocess
from pathlib import Path

from studio.project import WORKSPACE, Project, StudioError

W, H = 1080, 1920
FEED = (285, 1635)          # faixa 4:5 que o feed do Instagram mostra
LIMITS = {"youtube_titulo": 100, "youtube_descricao": 5000, "instagram": 2200, "tiktok": 2200}
ACT = {"ciencia": "present", "historia": "wave", "filosofia": "think", "tecnologia": "cheer", "curiosidades": "point"}
EMOJI = {"ciencia": "🧪", "historia": "⏳", "filosofia": "🤔", "tecnologia": "💻", "curiosidades": "🔍"}
CHANNEL_NAME = {"ciencia": "Ciência com Palito", "historia": "História com Palito", "filosofia": "Filosofia com Palito",
                "tecnologia": "Tecnologia com Palito", "curiosidades": "Curiosidades com Palito"}


# ── créditos ──────────────────────────────────────────────────────────────────────────────────────────────────
def _credits(project: Project) -> dict:
    """Lê output/creditos.txt (gerado no render): fontes, mídia e aviso de voz."""
    path = project.path("output", "creditos.txt")
    if not path.exists():
        path = project.path("previews", "creditos_previa.txt")
    if not path.exists():
        return {"fontes": [], "midia": [], "voz": ""}
    out, sec = {"fontes": [], "midia": [], "voz": ""}, None
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.startswith("Narração:"):
            out["voz"] = line
        elif line.startswith("Fontes:"):
            sec = "fontes"
        elif line.startswith("Mídia:"):
            sec = "midia"
        elif line.startswith("- ") and sec:
            out[sec].append(line[2:].strip())
    return out


def _short_credit(line: str) -> str:
    """"arquivo: Autor — Licença — url" -> "Autor (Licença)"."""
    body = line.split(":", 1)[1] if ":" in line.split("—")[0] else line
    parts = [p.strip() for p in body.split("—")]
    author = re.sub(r"\s*\(uploader[^)]*\)", "", parts[0]).strip() if parts else ""
    lic = parts[1] if len(parts) > 1 else ""
    return f"{author} ({lic})" if lic else author


def _full_credit(line: str) -> str:
    """"arquivo: Autor (uploader - x) — Licença — url" -> "Autor — Licença — url"."""
    body = line.split(":", 1)[1].strip() if ":" in line.split("—")[0] else line
    return re.sub(r"\s*\(uploader[^)]*\)", "", body)


def _grouped_credits(short: list[str]) -> list[str]:
    """"Autor (Licença)" agrupado por licença -> ["Public domain: A; B", "CC BY-SA 4.0: C"] (cabe no limite da rede)."""
    groups: dict[str, list[str]] = {}
    for c in short:
        m = re.match(r"^(.*?)\s*\(([^()]*)\)$", c)
        author, lic = (m.group(1).strip(), m.group(2).strip()) if m else (c.strip(), "")
        if author and author not in groups.setdefault(lic, []):
            groups[lic].append(author)
    return [f"{lic}: {'; '.join(a)}" if lic else "; ".join(a) for lic, a in groups.items()]


FULL_LIST = " … (lista completa na descrição do YouTube)"


def _cut_credit(line: str, room: int) -> str:
    """Corta a linha de créditos num separador para caber em `room` caracteres, com aviso da lista completa."""
    if len(line) <= room:
        return line
    cut = line[:max(0, room - len(FULL_LIST))]
    k = max(cut.rfind("; "), cut.rfind(" · "))
    return (cut[:k] if k > 0 else cut).rstrip(" ;·") + FULL_LIST


def _chapters(project: Project) -> list[str]:
    """Capítulos do vídeo longo (output/capitulos.txt, gerado no render): "00:37 Título" por linha."""
    path = project.path("output", "capitulos.txt")
    if not path.exists():
        return []
    return [ln.strip() for ln in path.read_text(encoding="utf-8").splitlines() if re.match(r"^\d+:\d\d", ln.strip())]


def _tags(*groups) -> list[str]:
    seen, out = set(), []
    for g in groups:
        for t in g:
            t = t.strip()
            if not t:
                continue
            t = "#" + t.lstrip("#").replace(" ", "")
            if t.lower() not in seen:
                seen.add(t.lower())
                out.append(t)
    return out


# ── textos ────────────────────────────────────────────────────────────────────────────────────────────────────
def texts(project: Project, script, ficha: dict) -> dict:
    pub = script.publicacao
    titulo = (pub.titulo or script.title).strip()
    tema = (pub.tema or script.title).strip().rstrip("?.!")
    resumo = pub.resumo.strip()
    cr = _credits(project)
    canal_tags = ficha.get("publicacao", {}).get("hashtags", [])
    assunto = _tags(pub.hashtags)
    linha_canal = ficha.get("publicacao", {}).get("descricao", "").replace("{tema}", tema)
    linha_canal = re.sub(r"\s*#\S+", "", linha_canal).strip()          # hashtags vão no fim
    linha_canal = re.sub(r"\s*Fontes na descrição\.?", "", linha_canal).strip()
    cta = (ficha.get("cta") or [""])[0]
    segue = (ficha.get("cta") or ["", ""])[1] if len(ficha.get("cta") or []) > 1 else ""
    voz = "Narração com voz sintética (IA)."
    fontes = [re.sub(r"^\[[^\]]+\]\s*", "", f) for f in cr["fontes"]]
    midia_full = cr["midia"]
    midia_short = list(dict.fromkeys(_short_credit(m) for m in midia_full))

    # canal único (Universo Palito) em todas as redes: cada texto diz qual Palito apresenta
    nome = ficha.get("persona", "O Palito")
    apresenta = f"{EMOJI.get(script.channel, '')} Com {nome[:1].lower() + nome[1:]}".strip()
    vertical = getattr(script, "format", "vertical") == "vertical"
    # vídeo longo (wide): capítulos na descrição; #shorts só no vertical
    caps = [] if vertical else _chapters(project)
    yt_tags = _tags(assunto, ["#universopalito"], canal_tags, ["#shorts"] if vertical else [])

    def _yt(fontes_txt: list[str], midia_txt: list[str]) -> str:
        txt = "\n".join(x for x in [
            script.hook, resumo, "", apresenta if nome.lower() not in linha_canal.lower() else None, linha_canal, cta,
            segue, "",
            "Capítulos:" if caps else "", *caps, "",
            "Fontes:" if fontes_txt else "", *[f"- {f}" for f in fontes_txt], "",
            "Imagens e música:" if midia_txt else "", *[f"- {m}" for m in midia_txt],
            "", voz, "", " ".join(yt_tags)] if x is not None)
        return re.sub(r"\n{3,}", "\n\n", txt).strip()

    fontes_curtas = [" — ".join(f.split(" — ")[:2]) for f in fontes]   # título e editora bastam
    midia_links = [_full_credit(m) for m in midia_full]
    yt = _yt(fontes, midia_links)
    for f_txt, m_txt in ((fontes_curtas, midia_links), (fontes_curtas, midia_short),
                         (fontes_curtas, _grouped_credits(midia_short))):
        if len(yt) <= LIMITS["youtube_descricao"]:
            break
        yt = _yt(f_txt, m_txt)   # muitas fontes/imagens: tira os links, depois agrupa os créditos por licença

    ig_tags = _tags(["#universopalito"], canal_tags[:2], assunto[:3])

    def _ig(cred: str, com_fontes: bool) -> str:
        return re.sub(r"\n{3,}", "\n\n", "\n".join([
            titulo, "", resumo, "", apresenta, cta, segue, "", cred,
            "Fontes: " + "; ".join(f.split(" — ")[0] for f in fontes) if fontes and com_fontes else "",
            voz, "", " ".join(ig_tags)])).strip()

    cred_lista = "Créditos: " + "; ".join(midia_short) if midia_short else ""
    cred_grupo = "Créditos: " + " · ".join(_grouped_credits(midia_short)) if midia_short else ""
    ig = _ig(cred_lista, True)
    for cred, com_fontes in ((cred_grupo, True), (cred_grupo, False)):
        if len(ig) <= LIMITS["instagram"]:
            break
        ig = _ig(cred, com_fontes)
    if len(ig) > LIMITS["instagram"]:   # ainda grande: corta a lista e aponta para a completa
        ig = _ig(_cut_credit(cred_grupo, len(cred_grupo) - (len(ig) - LIMITS["instagram"])), False)

    tk_tags = _tags(["#universopalito"], canal_tags[:1], assunto[:2], ["#fyp"])

    def _tk(cred: str) -> str:
        return re.sub(r"\n{3,}", "\n\n", "\n".join(
            [script.hook or titulo, apresenta, cta, "", cred, voz, " ".join(tk_tags)])).strip()

    tk = _tk(cred_lista)
    if len(tk) > LIMITS["tiktok"]:
        tk = _tk(cred_grupo)
    if len(tk) > LIMITS["tiktok"]:
        tk = _tk(_cut_credit(cred_grupo, len(cred_grupo) - (len(tk) - LIMITS["tiktok"])))

    out = {"youtube": {"titulo": titulo, "descricao": yt, "hashtags": yt_tags, "formato": "longo" if not vertical else "shorts"},
           "instagram": {"legenda": ig, "hashtags": ig_tags},
           "tiktok": {"legenda": tk, "hashtags": tk_tags}}
    alerts = []
    if len(titulo) > LIMITS["youtube_titulo"]:
        alerts.append(f"título com {len(titulo)} caracteres (YouTube aceita {LIMITS['youtube_titulo']})")
    for k, txt, lim in (("youtube", yt, LIMITS["youtube_descricao"]), ("instagram", ig, LIMITS["instagram"]),
                        ("tiktok", tk, LIMITS["tiktok"])):
        if len(txt) > lim:
            alerts.append(f"{k}: texto com {len(txt)} caracteres (limite {lim})")
    if not resumo:
        alerts.append("sem publicacao.resumo no roteiro: a descrição fica só com o gancho")
    if not midia_full and not fontes:
        alerts.append("sem créditos: renderize o vídeo antes (output/creditos.txt)")
    out["alertas"] = alerts
    return out


def _md(slug: str, t: dict, capa: str) -> str:
    y, i, k = t["youtube"], t["instagram"], t["tiktok"]
    parts = [f"# Pacote de publicação: {slug}", "", "Nada foi postado. Copie os textos para cada rede.", "",
             f"Capa: `{capa}`", "", "## YouTube" + (" Shorts" if y.get("formato", "shorts") == "shorts" else " (vídeo longo)"),
             "", "**Título**", "", "```", y["titulo"], "```", "",
             "**Descrição**", "", "```", y["descricao"], "```", "", "## Instagram Reels", "", "```", i["legenda"], "```",
             "", "## TikTok", "", "```", k["legenda"], "```", ""]
    if t["alertas"]:
        parts += ["## Alertas", ""] + [f"- {a}" for a in t["alertas"]] + [""]
    return "\n".join(parts)


# ── capa ──────────────────────────────────────────────────────────────────────────────────────────────────────
def _first_image(script) -> str:
    for sc in script.scenes:
        for sh in getattr(sc.visual, "shots", None) or []:
            if getattr(sh, "file", ""):
                return sh.file
    return ""


def _cover_text(text: str, hi: str) -> str:
    words = html.escape(text.upper())
    for h in [x for x in re.split(r"\s*,\s*", hi.upper()) if x]:
        words = re.sub(rf"(?<![\wÀ-Ý]){re.escape(html.escape(h))}(?![\wÀ-Ý])", lambda m: f'<b>{m.group(0)}</b>', words)
    return words


def cover_html(script, ficha: dict, persona: dict, image: Path | None) -> str:
    c = script.publicacao.capa
    canal = script.channel or ""
    cor = persona.get("cor", "#2f6fd0")
    texto = c.texto or script.title
    fx, fy = c.foco
    bg = (f'<div id="bg" style="background-image:url(\'{image.as_uri()}\');background-position:{fx * 100:.0f}% '
          f'{fy * 100:.0f}%"></div>' if image else '<div id="bg" class="plain"></div>')
    data = {"persona": persona, "act": c.acao or ACT.get(canal, "point"), "mood": c.clima or "excited"}
    guide = (WORKSPACE / "templates" / "hyperframes" / "shared" / "guide.js").as_uri()
    return f"""<!doctype html><html><head><meta charset="utf-8"><style>
html,body{{margin:0;width:{W}px;height:{H}px;overflow:hidden;background:#111;font-family:"Noto Sans","DejaVu Sans",sans-serif}}
#bg{{position:absolute;inset:0;background-size:cover;filter:saturate(1.15) contrast(1.05)}}
#bg.plain{{background:radial-gradient(circle at 50% 40%,{cor} 0%,#15121c 75%)}}
#shade{{position:absolute;inset:0;background:linear-gradient(180deg,rgba(8,8,14,.9) 0%,rgba(8,8,14,.78) 22%,
  rgba(8,8,14,.35) 44%,rgba(8,8,14,.1) 62%,rgba(8,8,14,.55) 85%,rgba(8,8,14,.85) 100%)}}
#tag{{position:absolute;top:{FEED[0] + 30}px;left:60px;padding:14px 30px;border-radius:999px;background:{cor};
  color:#fff;font-weight:900;font-size:42px;box-shadow:0 8px 24px rgba(0,0,0,.45);letter-spacing:.5px}}
#txt{{position:absolute;left:60px;right:60px;top:{FEED[0] + 130}px;height:440px;display:flex;align-items:flex-start;
  font-weight:900;font-size:128px;line-height:1.0;color:#fff;-webkit-text-stroke:5px rgba(0,0,0,.9);paint-order:stroke fill;
  text-shadow:0 10px 30px rgba(0,0,0,.7)}}
#txt b{{color:#ffd23f}}
svg{{position:absolute;inset:0}}
</style></head><body>{bg}<div id="shade"></div><div id="tag">{html.escape(CHANNEL_NAME.get(canal, canal))}</div>
<div id="txt"><div>{_cover_text(texto, c.destaque)}</div></div>
<svg id="s" width="{W}" height="{H}" viewBox="0 0 {W} {H}"></svg>
<script src="{guide}"></script>
<script>
const D = {json.dumps(data, ensure_ascii=False)};
const txt = document.getElementById("txt").firstElementChild;
let fs = 128; while (txt.getBoundingClientRect().height > 440 && fs > 70) {{ fs -= 6; document.getElementById("txt").style.fontSize = fs + "px"; }}
const lay = document.createElementNS("http://www.w3.org/2000/svg", "g"); document.getElementById("s").appendChild(lay);
const tb = txt.getBoundingClientRect().bottom, foot = {FEED[1] - 50};
const sc = Math.min(6.2, (foot - tb - 40) / 158);          // a cabeça (com chapéu) fica abaixo do texto
const gd = Guide(lay, {{ home: {{ x: 770, y: foot, s: sc }},
  beats: [{{ t: 0.2, act: D.act, hold: 9, fx: false, target: D.act === "point" ? () => [170, tb + 60] : undefined }}],
  persona: D.persona, mouth: () => 0.55, mood: () => ({{ name: D.mood, prev: null, since: -9 }}) }});
gd.render(1.15);
</script></body></html>"""


TW, TH = 1280, 720          # miniatura do YouTube para vídeo longo (16:9)


def thumb_html(script, ficha: dict, persona: dict, image: Path | None) -> str:
    """Miniatura 16:9 do vídeo longo: texto grande à esquerda sobre sombra lateral, Palito grande à direita."""
    c = script.publicacao.capa
    canal = script.channel or ""
    cor = persona.get("cor", "#2f6fd0")
    texto = c.texto or script.title
    fx, fy = c.foco
    bg = (f'<div id="bg" style="background-image:url(\'{image.as_uri()}\');background-position:{fx * 100:.0f}% '
          f'{fy * 100:.0f}%"></div>' if image else '<div id="bg" class="plain"></div>')
    data = {"persona": persona, "act": c.acao or ACT.get(canal, "point"), "mood": c.clima or "excited"}
    guide = (WORKSPACE / "templates" / "hyperframes" / "shared" / "guide.js").as_uri()
    return f"""<!doctype html><html><head><meta charset="utf-8"><style>
html,body{{margin:0;width:{TW}px;height:{TH}px;overflow:hidden;background:#111;font-family:"Noto Sans","DejaVu Sans",sans-serif}}
#bg{{position:absolute;inset:0;background-size:cover;filter:saturate(1.15) contrast(1.05)}}
#bg.plain{{background:radial-gradient(circle at 60% 40%,{cor} 0%,#15121c 75%)}}
#shade{{position:absolute;inset:0;background:linear-gradient(90deg,rgba(8,8,14,.92) 0%,rgba(8,8,14,.8) 38%,
  rgba(8,8,14,.25) 66%,rgba(8,8,14,.15) 100%)}}
#tag{{position:absolute;top:44px;left:48px;padding:10px 24px;border-radius:999px;background:{cor};
  color:#fff;font-weight:900;font-size:30px;box-shadow:0 6px 18px rgba(0,0,0,.45)}}
#txt{{position:absolute;left:48px;width:760px;top:130px;height:520px;display:flex;align-items:center;
  font-weight:900;font-size:118px;line-height:1.0;color:#fff;-webkit-text-stroke:5px rgba(0,0,0,.9);paint-order:stroke fill;
  text-shadow:0 8px 26px rgba(0,0,0,.75)}}
#txt b{{color:#ffd23f}}
svg{{position:absolute;inset:0}}
</style></head><body>{bg}<div id="shade"></div><div id="tag">{html.escape(CHANNEL_NAME.get(canal, canal))}</div>
<div id="txt"><div>{_cover_text(texto, c.destaque)}</div></div>
<svg id="s" width="{TW}" height="{TH}" viewBox="0 0 {TW} {TH}"></svg>
<script src="{guide}"></script>
<script>
const D = {json.dumps(data, ensure_ascii=False)};
const box = document.getElementById("txt"), txt = box.firstElementChild;
let fs = 118; while ((txt.getBoundingClientRect().height > 500 || txt.scrollWidth > 760) && fs > 60) {{ fs -= 6; box.style.fontSize = fs + "px"; }}
const lay = document.createElementNS("http://www.w3.org/2000/svg", "g"); document.getElementById("s").appendChild(lay);
const tr = txt.getBoundingClientRect();
const gd = Guide(lay, {{ home: {{ x: 1040, y: {TH - 24}, s: 3.7 }},
  beats: [{{ t: 0.2, act: D.act, hold: 9, fx: false, target: D.act === "point" ? () => [tr.right - 40, tr.top + tr.height / 2] : undefined }}],
  persona: D.persona, mouth: () => 0.55, mood: () => ({{ name: D.mood, prev: null, since: -9 }}) }});
gd.render(1.15);
</script></body></html>"""


def _shoot(project: Project, page_html: str, name: str, size: tuple[int, int]) -> Path:
    from studio.finish import _chrome

    work = project.scratch("pacote")
    work.mkdir(parents=True, exist_ok=True)
    page = work / f"{name}.html"
    page.write_text(page_html, encoding="utf-8")
    png = work / f"{name}.png"
    png.unlink(missing_ok=True)
    cmd = [_chrome(), "--headless", "--no-sandbox", "--disable-gpu", "--hide-scrollbars", "--allow-file-access-from-files",
           f"--window-size={size[0]},{size[1]}", "--virtual-time-budget=4000", f"--screenshot={png}", page.as_uri()]
    subprocess.run(cmd, capture_output=True, timeout=120, check=False)
    if not png.exists():
        raise StudioError(f"{name}: o Chrome não gerou a imagem")
    out = project.path("output", f"{name}.jpg")
    out.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(png), "-q:v", "2", str(out)], check=True)
    return out


def _cover_image(script) -> Path | None:
    rel = script.publicacao.capa.imagem or _first_image(script)
    image = (WORKSPACE / rel) if rel else None
    if image is not None and not image.exists():
        raise StudioError(f"capa: imagem {rel} não existe")
    return image


def cover(project: Project, script, ficha: dict, persona: dict) -> Path:
    shutil.rmtree(project.scratch("pacote"), ignore_errors=True)
    return _shoot(project, cover_html(script, ficha, persona, _cover_image(script)), "capa", (W, H))


def thumbnail(project: Project, script, ficha: dict, persona: dict) -> Path:
    """Miniatura 1280x720 (`output/miniatura.jpg`) para o vídeo longo horizontal."""
    return _shoot(project, thumb_html(script, ficha, persona, _cover_image(script)), "miniatura", (TW, TH))


def pacote(slug: str, so: str = "") -> dict:
    from studio.brief import load_script
    from studio.channels import get, persona, register

    project = Project(slug).require()
    script = load_script(project)
    if not script.channel:
        raise StudioError("pacote: o roteiro não tem canal (Universo Palito)")
    ficha = get(script.channel)
    res: dict = {"project": slug, "canal": script.channel}
    if so != "textos":
        res["capa"] = project.rel(cover(project, script, ficha, persona(script)))
        if script.format != "vertical":
            res["miniatura"] = project.rel(thumbnail(project, script, ficha, persona(script)))
    if so != "capa":
        t = texts(project, script, ficha)
        project.path("output", "publicacao.json").write_text(json.dumps(t, ensure_ascii=False, indent=1) + "\n",
                                                             encoding="utf-8")
        md = project.path("output", "publicacao.md")
        md.write_text(_md(slug, t, "output/capa.jpg" if script.format == "vertical"
                          else "output/miniatura.jpg (YouTube, 16:9) e output/capa.jpg (vertical)"), encoding="utf-8")
        res["textos"] = project.rel(md)
        res["alertas"] = t["alertas"]
    if project.path("output", f"{slug}.mp4").exists():
        res["continuidade"] = register(script, project)
    return res
