"""Marca do Universo Palito: fotos de perfil dos canais (o mesmo boneco e a mesma persona dos vídeos).

- `avatar-<canal>.png`: o Palito da persona em close (cabeça e ombros) sobre a cor do canal, para o YouTube.
- `avatar-universo.png`: os 5 Palitos juntos, foto de perfil do canal único em todas as redes.

Saem em 1024x1024 com o essencial dentro do círculo central (as redes mostram a foto redonda), em
`universo-palito/marca/`. Desenhados pelo `guide.js` e fotografados pelo Chrome headless da imagem.
"""

from __future__ import annotations

import json
import shutil
import subprocess

from studio.channels import ROOT, channels, get
from studio.project import SCRATCH, WORKSPACE, StudioError

SIZE = 1024
OUT = ROOT / "marca"
# gesto e rosto de cada persona no perfil
POSE = {"ciencia": ("point-up", "excited"), "historia": ("wave", "happy"), "filosofia": ("think", "curious"),
        "tecnologia": ("cheer", "happy"), "curiosidades": ("point", "excited")}


def _figure(canal: str, head: tuple[int, int], r: int, act: str = "") -> dict:
    c = get(canal)
    b = c["boneco"]
    act0, mood = POSE.get(canal, ("wave", "happy"))
    act = act or act0
    return {"persona": {"canal": canal, "acessorios": b.get("acessorios", []), "cor": b.get("cor", "#2f6fd0"),
                        "energia": float(b.get("energia", 1.0))},
            "act": act, "mood": mood, "head": list(head), "r": r}


def _page(figs: list[dict], background: str) -> str:
    guide = (WORKSPACE / "templates" / "hyperframes" / "shared" / "guide.js").as_uri()
    return f"""<!doctype html><html><head><meta charset="utf-8"><style>
html,body{{margin:0;width:{SIZE}px;height:{SIZE}px;overflow:hidden}}
#bg{{position:absolute;inset:0;background:{background}}}
svg{{position:absolute;inset:0}}
</style></head><body><div id="bg"></div>
<svg id="s" width="{SIZE}" height="{SIZE}" viewBox="0 0 {SIZE} {SIZE}"></svg>
<script src="{guide}"></script>
<script>
const FIGS = {json.dumps(figs, ensure_ascii=False)};
const S = document.getElementById("s"), NS = "http://www.w3.org/2000/svg";
function draw(f, s) {{
  const lay = document.createElementNS(NS, "g"); S.appendChild(lay);
  const act = f.act === "point-up" ? "point" : f.act;
  const target = f.act === "point-up" ? () => [330 * s, -300 * s] : f.act === "point" ? () => [-420 * s, -150 * s] : undefined;
  const gd = Guide(lay, {{ home: {{ x: 0, y: 0, s }}, beats: [{{ t: 0.2, act, hold: 9, fx: false, target }}],
    persona: f.persona, mouth: () => 0.5, mood: () => ({{ name: f.mood, prev: null, since: -9 }}) }});
  gd.render(1.15);
  return lay;
}}
FIGS.filter((f) => f.glow).forEach((f) => {{
  const c = document.createElementNS(NS, "circle");
  c.setAttribute("cx", f.head[0]); c.setAttribute("cy", f.head[1]); c.setAttribute("r", f.r * 1.75);
  c.setAttribute("fill", f.persona.cor); c.setAttribute("opacity", "0.9"); S.appendChild(c);
}});
FIGS.forEach((f) => {{
  let lay = draw(f, 1);
  const r1 = lay.querySelector(".hk").getBoundingClientRect().width / 2;
  lay.remove();
  lay = draw(f, f.r / r1);
  const b = lay.querySelector(".hk").getBoundingClientRect();
  lay.setAttribute("transform", `translate(${{f.head[0] - (b.left + b.width / 2)}},${{f.head[1] - (b.top + b.height / 2)}})`);
}});
</script></body></html>"""


def _shoot(html: str, out) -> str:
    from studio.finish import _chrome

    work = SCRATCH / "marca"
    shutil.rmtree(work, ignore_errors=True)
    work.mkdir(parents=True)
    page, png = work / "p.html", work / "p.png"
    page.write_text(html, encoding="utf-8")
    subprocess.run([_chrome(), "--headless", "--no-sandbox", "--disable-gpu", "--hide-scrollbars",
                    "--allow-file-access-from-files", f"--window-size={SIZE},{SIZE}", "--virtual-time-budget=3000",
                    f"--screenshot={png}", page.as_uri()], capture_output=True, timeout=120, check=False)
    if not png.exists():
        raise StudioError("marca: o Chrome não gerou a imagem")
    OUT.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(png, out)
    return out.relative_to(WORKSPACE).as_posix()


def _shade(hex_: str, k: float) -> str:
    h = hex_.lstrip("#")
    r, g, b = (int(h[i:i + 2], 16) for i in (0, 2, 4))
    f = (lambda v: round(v + (255 - v) * k)) if k > 0 else (lambda v: round(v * (1 + k)))
    return "#" + "".join(f"{max(0, min(255, f(v))):02x}" for v in (r, g, b))


def avatar(canal: str) -> str:
    cor = get(canal)["boneco"].get("cor", "#2f6fd0")
    bg = (f"radial-gradient(circle at 50% 42%, {_shade(cor, 0.35)} 0%, {cor} 45%, {_shade(cor, -0.45)} 100%)")
    fig = _figure(canal, (SIZE // 2, 420), 128)
    return _shoot(_page([fig], bg), OUT / f"avatar-{canal}.png")


def avatar_universe() -> str:
    # fileira de trás (Cientista, Geek) e da frente (Viajante, Investigador no centro, Pensador)
    spots = [("ciencia", 335, 330, 92, "present"), ("tecnologia", 689, 330, 92, "cheer"),
             ("historia", 205, 590, 100, "wave"), ("filosofia", 819, 590, 100, "think"),
             ("curiosidades", 512, 560, 112, "present")]
    figs = []
    for k, x, y, r, act in spots:
        f = _figure(k, (x, y), r, act)
        f["glow"] = True
        figs.append(f)
    bg = "radial-gradient(circle at 50% 45%, #2b3160 0%, #171a33 60%, #0c0d1c 100%)"
    return _shoot(_page(figs, bg), OUT / "avatar-universo.png")


def avatars() -> dict:
    return {"canais": {k: avatar(k) for k in channels()}, "universo": avatar_universe()}
