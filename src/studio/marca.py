"""Marca do Universo Palito: fotos de perfil dos canais (o mesmo boneco e a mesma persona dos vídeos).

- `avatar-<canal>.png`: o Palito da persona em close (cabeça e ombros) sobre a cor do canal, para o YouTube.
- `avatar-universo.png`: os 5 Palitos juntos, foto de perfil do canal único em todas as redes.
- `banner-youtube.png`: capa do canal no YouTube (2560x1440): os 5 Palitos correndo para um portal de ciência,
  história e filosofia. O essencial fica na faixa segura de 1546x423 do centro (o que aparece em todo aparelho).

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


def _shoot(html: str, out, w: int = SIZE, h: int = SIZE) -> str:
    from studio.finish import _chrome

    work = SCRATCH / "marca"
    shutil.rmtree(work, ignore_errors=True)
    work.mkdir(parents=True)
    page, png = work / "p.html", work / "p.png"
    page.write_text(html, encoding="utf-8")
    subprocess.run([_chrome(), "--headless", "--no-sandbox", "--disable-gpu", "--hide-scrollbars",
                    "--allow-file-access-from-files", f"--window-size={w},{h}", "--virtual-time-budget=3000",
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


# ── capa do canal (YouTube) ──────────────────────────────────────────────────────────────────────────────────
BW, BH = 2560, 1440
SAFE = (507, 508, 2053, 931)          # faixa visível em todo aparelho (1546x423)
PORTAL = (1800, 712, 222)             # centro e raio do portal
# fórmulas e ícones que o portal "puxa": matemática, física, história, filosofia, tecnologia, curiosidades
SIMBOLOS = ["π", "E=mc²", "∑", "√2", "∞", "a²+b²=c²", "Δ", "φ", "∫", "F=ma", "0,999…=1", "i²=−1", "Ω", "λ",
            "⏳", "🏛️", "📜", "🗺️", "⚔️", "🧭", "⚛️", "🔭", "🧪", "💡", "⚙️", "💻", "🔍", "🌍", "🦕", "👑", "🧠", "🪐"]


def _banner_page(figs: list[dict], cores: list[str]) -> str:
    guide = (WORKSPACE / "templates" / "hyperframes" / "shared" / "guide.js").as_uri()
    cx, cy, R = PORTAL
    conic = ", ".join(cores + [cores[0]])
    return f"""<!doctype html><html><head><meta charset="utf-8"><style>
html,body{{margin:0;width:{BW}px;height:{BH}px;overflow:hidden;font-family:"Noto Sans",sans-serif}}
#bg{{position:absolute;inset:0;background:
  radial-gradient(ellipse 900px 700px at {cx}px {cy}px, #3b2f8f 0%, rgba(40,30,110,.55) 35%, rgba(0,0,0,0) 70%),
  radial-gradient(ellipse 1400px 900px at 30% 40%, #182352 0%, rgba(0,0,0,0) 70%),
  linear-gradient(180deg, #070918 0%, #0d1130 55%, #120c2a 100%)}}
canvas,svg{{position:absolute;inset:0}}
.ring{{position:absolute;border-radius:50%;left:{cx}px;top:{cy}px;transform:translate(-50%,-50%)}}
.title{{position:absolute;left:560px;top:548px;color:#fff;line-height:.9;letter-spacing:2px}}
.title .u{{font-weight:800;font-size:54px;letter-spacing:19px;color:#ffd84a}}
.title .p{{font-weight:900;font-size:150px;text-shadow:0 0 30px rgba(120,140,255,.55),0 8px 0 #1b1f45}}
.tag{{position:absolute;left:566px;top:762px;color:#dfe5ff;font-size:30px;font-weight:700;letter-spacing:.5px}}
.tag b{{color:#ffd84a}}
.chips{{position:absolute;left:562px;top:830px;display:flex;gap:12px}}
.chips span{{font-size:30px;width:50px;height:50px;border-radius:50%;display:flex;align-items:center;justify-content:center;
  background:rgba(255,255,255,.1);border:2px solid var(--c)}}
</style></head><body><div id="bg"></div><canvas id="cv" width="{BW}" height="{BH}"></canvas>
<div class="ring" style="width:{R*2.9}px;height:{R*2.9}px;background:radial-gradient(circle, rgba(140,170,255,.35) 0%, rgba(90,60,200,.18) 45%, rgba(0,0,0,0) 70%);filter:blur(10px)"></div>
<div class="ring" style="width:{R*2.2}px;height:{R*2.2}px;background:conic-gradient(from 20deg, {conic});
  -webkit-mask:radial-gradient(circle, transparent 60%, #000 62%, #000 70%, transparent 72%);filter:blur(7px);opacity:.95"></div>
<div class="ring" style="width:{R*2.05}px;height:{R*2.05}px;background:conic-gradient(from 200deg, {conic});
  -webkit-mask:radial-gradient(circle, transparent 66%, #000 68%, #000 71%, transparent 73%);opacity:1"></div>
<div class="ring" style="width:{R*1.45}px;height:{R*1.45}px;background:radial-gradient(circle, #ffffff 0%, #d9f4ff 18%, #7fb6ff 40%, #5a3fd0 70%, rgba(40,20,120,.0) 100%)"></div>
<svg id="sym" width="{BW}" height="{BH}"></svg>
<svg id="s" width="{BW}" height="{BH}" viewBox="0 0 {BW} {BH}"></svg>
<div class="title"><div class="u">UNIVERSO</div><div class="p">PALITO</div></div>
<div class="tag">5 Palitos. <b>Um portal</b> para tudo que é curioso.</div>
<div class="chips">{"".join(f'<span style="--c:{c}">{e}</span>' for e, c in zip(["🧪", "⏳", "🤔", "💻", "🔍"], cores))}</div>
<script src="{guide}"></script>
<script>
const FIGS = {json.dumps(figs, ensure_ascii=False)}, SIM = {json.dumps(SIMBOLOS, ensure_ascii=False)};
const CX = {cx}, CY = {cy}, R = {R}, NS = "http://www.w3.org/2000/svg";
let seed = 7; const rnd = () => (seed = (seed * 16807) % 2147483647) / 2147483647;
// estrelas, chão em perspectiva e rastros de luz puxados pelo portal
const cv = document.getElementById("cv"), g = cv.getContext("2d");
for (let i = 0; i < 520; i++) {{ const x = rnd() * {BW}, y = rnd() * {BH}, r = rnd() * 1.8 + .3;
  g.fillStyle = `rgba(255,255,255,${{.25 + rnd() * .6}})`; g.beginPath(); g.arc(x, y, r, 0, 7); g.fill(); }}
const FY = 905;
const fl = g.createLinearGradient(0, FY, 0, {BH}); fl.addColorStop(0, "rgba(110,120,255,.30)"); fl.addColorStop(1, "rgba(0,0,0,0)");
g.fillStyle = fl; g.fillRect(0, FY, {BW}, {BH} - FY);
g.strokeStyle = "rgba(150,170,255,.22)"; g.lineWidth = 2;
for (let k = -24; k <= 24; k++) {{ g.beginPath(); g.moveTo(CX + k * 40, FY); g.lineTo(CX + k * 420, {BH}); g.stroke(); }}
for (let j = 1; j < 9; j++) {{ const y = FY + Math.pow(j / 9, 1.8) * ({BH} - FY); g.beginPath(); g.moveTo(0, y); g.lineTo({BW}, y); g.stroke(); }}
g.save(); g.translate(CX - 120, FY + 30); g.scale(1.7, .22);
const rf = g.createRadialGradient(0, 0, 10, 0, 0, 480); rf.addColorStop(0, "rgba(200,210,255,.6)"); rf.addColorStop(1, "rgba(120,110,255,0)");
g.fillStyle = rf; g.beginPath(); g.arc(0, 0, 480, 0, 7); g.fill(); g.restore();
g.strokeStyle = "rgba(190,210,255,.7)"; g.lineWidth = 3; g.beginPath(); g.moveTo(0, FY); g.lineTo({BW}, FY); g.stroke();
for (let i = 0; i < 70; i++) {{ const a = rnd() * 6.283, d0 = R * 1.1, d1 = R * (1.6 + rnd() * 4.5);
  const gr = g.createLinearGradient(CX + Math.cos(a) * d1, CY + Math.sin(a) * d1 * .7, CX + Math.cos(a) * d0, CY + Math.sin(a) * d0);
  gr.addColorStop(0, "rgba(160,190,255,0)"); gr.addColorStop(1, "rgba(200,220,255,.45)");
  g.strokeStyle = gr; g.lineWidth = 1 + rnd() * 2.5; g.beginPath();
  g.moveTo(CX + Math.cos(a) * d1, CY + Math.sin(a) * d1 * .7);
  g.quadraticCurveTo(CX + Math.cos(a + .5) * (d0 + d1) / 2, CY + Math.sin(a + .5) * (d0 + d1) / 2 * .8, CX + Math.cos(a) * d0, CY + Math.sin(a) * d0);
  g.stroke(); }}
// símbolos: espiral entrando no portal + nuvem solta no fundo (fora da faixa segura também)
const SY = document.getElementById("sym");
const boxes = [];
const hit = (x, y, w, h) => boxes.some((b) => Math.abs(b[0] - x) < (b[2] + w) / 2 + 26 && Math.abs(b[1] - y) < (b[3] + h) / 2 + 22);
function put(txt, x, y, size, op, rot) {{ boxes.push([x, y, size * (/\\p{{Extended_Pictographic}}/u.test(txt) ? 1.1 : txt.length * .6), size]); const t = document.createElementNS(NS, "text"); t.textContent = txt;
  t.setAttribute("x", x); t.setAttribute("y", y); t.setAttribute("font-size", size); t.setAttribute("text-anchor", "middle");
  t.setAttribute("dominant-baseline", "central"); t.setAttribute("fill", "#e8ecff"); t.setAttribute("opacity", op);
  t.setAttribute("font-family", "DejaVu Serif, Noto Color Emoji"); t.setAttribute("font-style", /[a-zπφλ]/.test(txt) ? "italic" : "normal");
  t.setAttribute("transform", `rotate(${{rot}} ${{x}} ${{y}})`); t.style.filter = "drop-shadow(0 0 8px rgba(150,180,255,.8))"; SY.appendChild(t); }}
const CURTO = SIM.filter((x) => [...x].length <= 2);
for (let i = 0; i < 20; i++) {{ const k = i / 20, a = k * 4.4 * Math.PI + .6, r = R * (0.78 - 0.68 * k);
  put(CURTO[(i * 7) % CURTO.length], CX + Math.cos(a) * r, CY + Math.sin(a) * r, 42 * (1 - .7 * k), .9 - .5 * k, a * 57 % 40 - 20); }}
boxes.length = 0;
const busy = (x, y) => (x > 500 && x < 1300 && y > 460 && y < 930) || (x > 1100 && x < 1800 && y > 520 && y < 940) || Math.hypot(x - CX, y - CY) < R * 1.3;
let n = 0;
for (let i = 0; i < 400 && n < 44; i++) {{ const x = 60 + rnd() * ({BW} - 120), y = 60 + rnd() * ({BH} - 120);
  const txt = SIM[n % SIM.length], size = 30 + rnd() * 34;
  const w = size * (/\\p{{Extended_Pictographic}}/u.test(txt) ? 1.1 : txt.length * .6);
  if (busy(x, y) || busy(x - w / 2, y) || busy(x + w / 2, y) || Math.hypot(Math.max(Math.abs(x - CX) - w / 2, 0), y - CY) < R * 1.35 || y > FY - 20 || hit(x, y, w, size) || x - w / 2 < 20 || x + w / 2 > {BW} - 20) continue;
  const d = Math.hypot(x - CX, y - CY) / {BW};
  put(txt, x, y, size, .28 + .45 * (1 - d), rnd() * 40 - 20); n++; }}
// os 5 Palitos
const S = document.getElementById("s");
FIGS.forEach((f) => {{
  const lay = document.createElementNS(NS, "g"); S.appendChild(lay);
  const gd = Guide(lay, {{ home: {{ x: 0, y: 0, s: f.s }}, beats: [{{ t: 0.2, act: f.act, hold: 9, fx: false }}],
    persona: f.persona, mouth: () => 0.35, mood: () => ({{ name: f.mood, prev: null, since: -9 }}) }});
  gd.render(f.t);
  lay.setAttribute("transform", `translate(${{f.x}},${{f.y}})` + (f.flip ? " scale(-1,1)" : ""));
  if (f.glow) {{ lay.setAttribute("opacity", f.glow); lay.style.filter = "drop-shadow(0 0 18px #bfe3ff) drop-shadow(0 0 40px #8fb0ff)"; }}
  else lay.style.filter = "drop-shadow(0 0 10px rgba(140,170,255,.55))";
}});
</script></body></html>"""


def banner(flip: bool = False) -> str:
    # do mais longe do portal ao que já está entrando; o Investigador, por último, acena para quem chega
    fila = [("curiosidades", 1300, 2.15, "wave", 1.15, "excited", False),
            ("filosofia", 1430, 2.0, "think", 1.15, "curious", True),
            ("tecnologia", 1548, 1.85, "run", 0.95, "excited", True),
            ("ciencia", 1655, 1.7, "run", 1.32, "excited", True),
            ("historia", 1745, 1.5, "run", 1.08, "happy", True)]
    cores = [get(k)["boneco"].get("cor", "#2f6fd0") for k in ("ciencia", "historia", "filosofia", "tecnologia", "curiosidades")]
    figs = []
    for k, x, sc, act, t, mood, run in fila:
        f = _figure(k, (0, 0), 1, act)
        f.update({"x": x, "y": 905 - (2.15 - sc) * 28, "s": sc, "t": t, "mood": mood, "flip": flip and run,
                  "glow": 0.85 if k == "historia" else 0})
        figs.append(f)
    return _shoot(_banner_page(figs, cores), OUT / "banner-youtube.png", BW, BH)
