"""Acabamento (Fase 2): cor, áudio (limpeza + trilha com ducking), zoom de ênfase, B-roll licenciado,
zonas seguras das plataformas e vídeo antes/depois.

Tudo determinístico e explicável: cada decisão automática volta no qc.json com o número que a motivou.
"""

from __future__ import annotations

import json
import re
import statistics
import subprocess
from pathlib import Path

from studio.media import run_ffmpeg
from studio.project import WORKSPACE, StudioError

W, H = 1080, 1920

# ── licença de mídia de terceiros (música, B-roll) ───────────────────────────
def licensed_file(rel: str) -> Path:
    """Arquivo de mídia de apoio + checagem da licença em `<arquivo>.license.json` (regra 6 do AGENTS.md)."""
    path = (WORKSPACE / rel).resolve()
    if not str(path).startswith(str(WORKSPACE.resolve())) or not path.is_file():
        raise StudioError(f"mídia não encontrada no repositório: {rel}")
    lic = path.with_name(path.name + ".license.json")
    if not lic.exists():
        raise StudioError(f"sem licença registrada: crie {rel}.license.json com {{\"license\": ..., \"source\": ...}}")
    data = json.loads(lic.read_text(encoding="utf-8"))
    if not str(data.get("license", "")).strip():
        raise StudioError(f"{rel}.license.json sem o campo 'license'")
    return path


# ── cor ───────────────────────────────────────────────────────────────────────
LOOKS = {
    "neutral": "",
    "warm": "colorbalance=rs=0.03:bs=-0.03:rm=0.03:bm=-0.03",
    "cool": "colorbalance=rs=-0.03:bs=0.03:rm=-0.02:bm=0.03",
    "vivid": "eq=saturation=1.10:contrast=1.03",
}


def measure_color(src: Path, start_ms: int, dur_ms: int, log: Path) -> dict:
    """Média de luma/saturação e faixa de luma em ~2 quadros/s (signalstats)."""
    stats = log.with_name(log.stem + "_signalstats.txt")
    stats.unlink(missing_ok=True)
    run_ffmpeg(["-ss", f"{start_ms / 1000:.3f}", "-t", f"{dur_ms / 1000:.3f}", "-i", str(src), "-an",
                "-vf", f"fps=2,scale=320:-2,signalstats,metadata=print:file={stats}", "-f", "null", "-"], log)
    vals: dict[str, list[float]] = {"YAVG": [], "SATAVG": [], "YLOW": [], "YHIGH": []}
    for k, v in re.findall(r"lavfi\.signalstats\.(YAVG|SATAVG|YLOW|YHIGH)=([\d.]+)", stats.read_text()):
        vals[k].append(float(v))
    if not vals["YAVG"]:
        raise StudioError("signalstats sem medidas")
    return {k: round(statistics.median(v), 1) for k, v in vals.items()}


def color_filter(m: dict | None, look: str | None = None, lut: Path | None = None) -> tuple[str, dict]:
    """Correção leve (nunca mais que ±6% de brilho, +15% de saturação) + look/LUT da marca."""
    parts, info = [], {}
    if m:
        # só clareia o que está escuro; fundo claro (slide, parede branca) é intencional e não é escurecido
        b = max(0.0, min(0.06, (100 - m["YAVG"]) / 219 * 0.5)) if m["YAVG"] < 100 else 0.0
        c = 1.08 if (m["YHIGH"] - m["YLOW"]) < 150 and m["YAVG"] < 170 else 1.03
        s = 1.15 if m["SATAVG"] < 25 else 1.08 if m["SATAVG"] < 40 else 1.0
        parts.append(f"eq=brightness={b:.3f}:contrast={c:.2f}:saturation={s:.2f}")
        info = {"brightness": round(b, 3), "contrast": c, "saturation": s, "measured": m}
    if look:
        if look not in LOOKS:
            raise StudioError(f"look desconhecido: {look} (use {', '.join(LOOKS)})")
        if LOOKS[look]:
            parts.append(LOOKS[look])
        info["look"] = look
    if lut is not None:
        parts.append(f"lut3d=file={lut}:interp=tetrahedral")
        info["lut"] = lut.name
    return ",".join(parts), info


# ── áudio ─────────────────────────────────────────────────────────────────────
CLEANUP = {"off": "", "light": "highpass=f=80,afftdn=nr=10:nf=-45:tn=1"}


def voice_chain(cleanup: str) -> str:
    chain = "aresample=48000,aformat=sample_fmts=fltp:channel_layouts=stereo"
    return chain + ("," + CLEANUP[cleanup] if CLEANUP[cleanup] else "")


DUCK = {   # quanto a trilha abaixa sob a voz e quão rápido volta nas pausas
    "forte": "threshold=0.02:ratio=8:attack=20:release=400",   # cortes de vídeo longo: a fala original manda
    # vídeos do zero (etapa 3, medido nas referências): nas pausas a trilha volta logo e fica 15–24 dB abaixo do pico
    # da fala, em vez de quase sumir (os nossos ficavam 25–28 dB abaixo e o vídeo "caía" a cada respiro)
    "leve": "threshold=0.03:ratio=3:attack=15:release=250",
}


def music_graph(cleanup: str, music_gain_db: float, dur_s: float, swell_at: float | None = None,
                swell_db: float = 7.0, duck: str = "forte") -> str:
    """[0:a] voz + [1:a] trilha -> [mix]. A trilha abaixa sozinha quando há fala (sidechaincompress, `DUCK`).
    `swell_at` (s): a trilha sobe `swell_db` em 1,2 s a partir dali (final sem narração)."""
    fade_out = max(0.0, dur_s - 1.5)
    swell = ""
    if swell_at is not None and swell_at < dur_s:
        k = 10 ** (swell_db / 20) - 1
        swell = f",volume='1+{k:.3f}*clip((t-{swell_at:.3f})/1.2,0,1)':eval=frame"
    return (f"[0:a]{voice_chain(cleanup)},asplit=2[voice][sc];"
            f"[1:a]aresample=48000,aformat=sample_fmts=fltp:channel_layouts=stereo,atrim=0:{dur_s:.3f},"
            f"asetpts=PTS-STARTPTS,volume={music_gain_db:.2f}dB{swell},afade=t=in:d=1,afade=t=out:st={fade_out:.3f}:d=1.5[m];"
            f"[m][sc]sidechaincompress={DUCK[duck]}[md];"
            f"[voice][md]amix=inputs=2:duration=first:normalize=0[mix]")


def integrated_lufs(path: Path, dur_s: float, log: Path, start_s: float = 0.0, chain: str = "") -> float:
    tmp = log.with_name(log.stem + "_lufs.log")
    tmp.unlink(missing_ok=True)
    af = (chain + "," if chain else "") + "ebur128=framelog=quiet"
    run_ffmpeg(["-ss", f"{start_s:.3f}", "-t", f"{dur_s:.3f}", "-i", str(path), "-vn", "-af", af,
                "-f", "null", "-"], tmp)
    found = re.findall(r"I:\s+(-?[\d.]+) LUFS", tmp.read_text(encoding="utf-8", errors="replace"))
    if not found:
        raise StudioError(f"não consegui medir a loudness de {path.name}")
    return float(found[-1])


def source_clipping(src: Path, start_ms: int, dur_ms: int, log: Path) -> dict:
    """Áudio estourado no original (não dá para consertar, só avisar)."""
    tmp = log.with_name(log.stem + "_astats.log")
    tmp.unlink(missing_ok=True)
    run_ffmpeg(["-ss", f"{start_ms / 1000:.3f}", "-t", f"{dur_ms / 1000:.3f}", "-i", str(src), "-vn",
                "-af", "astats=measure_perchannel=none", "-f", "null", "-"], tmp)
    text = tmp.read_text(encoding="utf-8", errors="replace")
    peak = re.findall(r"Peak level dB:\s*(-?[\d.]+|-inf)", text)
    count = re.findall(r"Peak count:\s*([\d.]+)", text)
    p = float(peak[-1]) if peak and peak[-1] != "-inf" else -99.0
    c = int(float(count[-1])) if count else 0
    return {"peak_db": p, "peak_count": c, "clipped": p >= -0.1 and c >= 8}


# ── zoom ──────────────────────────────────────────────────────────────────────
PUNCH = 1.08
EMPH = 0.06
MIN_TOGGLE_MS = 1500
EMPH_GAP_MS = 6000


def word_energy(words: list[dict], clip_start: int, energy: list[float] | None) -> None:
    """Anota em cada palavra (tempos relativos ao clip) a energia média em dB."""
    for w in words:
        if not energy:
            w["db"] = None
            continue
        a = (clip_start + w["start_ms"]) // 100
        b = max(a + 1, (clip_start + w["end_ms"]) // 100)
        seg = energy[a:b]
        w["db"] = round(sum(seg) / len(seg), 1) if seg else None


def zoom_keyframes(cuts: list[int], words: list[dict], duration_ms: int) -> tuple[list[dict], dict]:
    """Punch-in alternado nas emendas (esconde o jump cut) + empurrão suave nas palavras mais enfáticas.

    `words` já na linha final, com `db`. Devolve keyframes {t, scale, dur} (dur 0 = troca seca).
    """
    keys: list[dict] = []
    base, last_toggle, toggles = 1.0, -10_000, []
    for t in cuts:
        if t - last_toggle >= MIN_TOGGLE_MS and duration_ms - t >= 800:
            base = PUNCH if base == 1.0 else 1.0
            keys.append({"t": t, "scale": base, "dur": 0})
            last_toggle = t
            toggles.append(t)
    loud = [w for w in words if w.get("db") is not None and len(re.sub(r"\W", "", w["text"])) >= 4]
    emph = []
    if len(loud) >= 8:
        med = statistics.median(w["db"] for w in loud)
        for w in sorted(loud, key=lambda w: -w["db"]):
            if w["db"] < med + 4:
                break
            t = w["start_ms"]
            if any(abs(t - e) < EMPH_GAP_MS for e in emph) or any(abs(t - c) < 900 for c in toggles):
                continue
            if t < 1500 or duration_ms - t < 1500:
                continue
            emph.append(t)
    for t in sorted(emph):
        cur = 1.0
        for k in keys:
            if k["t"] <= t:
                cur = k["scale"]
        nxt = min([c for c in toggles if c > t] + [t + 2200])
        keys.append({"t": t - 150, "scale": round(cur + EMPH, 3), "dur": 0.35})
        if nxt == t + 2200:  # volta suave se não houver emenda logo depois
            keys.append({"t": t + 1800, "scale": cur, "dur": 0.4})
    keys.sort(key=lambda k: k["t"])
    return keys, {"punch_ins": len(toggles), "emphasis": len(emph)}


# ── B-roll ────────────────────────────────────────────────────────────────────
IMAGE_EXT = {".jpg", ".jpeg", ".png", ".webp"}
PIP_W, PIP_H, PIP_TOP = 900, 506, 620


def build_broll(items: list, assets: Path, log: Path, to_final=lambda t: t) -> list[dict]:
    """Recorta/converte cada B-roll para um mp4 pronto (sem áudio) e devolve o que o template precisa."""
    out = []
    for i, b in enumerate(items):
        src = licensed_file(b.file)
        w, h = (W, H) if b.layout == "full" else (PIP_W, PIP_H)
        dst = assets / f"broll_{i}.mp4"
        vf = f"scale={w}:{h}:force_original_aspect_ratio=increase,crop={w}:{h},fps=30,setsar=1,format=yuv420p"
        dur = f"{b.duration_ms / 1000:.3f}"
        if src.suffix.lower() in IMAGE_EXT:
            args = ["-loop", "1", "-t", dur, "-i", str(src)]
        else:
            args = ["-ss", f"{b.source_in_ms / 1000:.3f}", "-t", dur, "-i", str(src)]
        run_ffmpeg([*args, "-vf", vf, "-an", "-c:v", "libx264", "-preset", "veryfast", "-crf", "18",
                    str(dst)], log)
        out.append({"src": f"assets/{dst.name}", "start": to_final(b.at_ms) / 1000, "duration": b.duration_ms / 1000,
                    "layout": b.layout, "image": src.suffix.lower() in IMAGE_EXT})
    return out


def broll_html(items: list[dict]) -> str:
    return "\n".join(
        f'      <video id="broll-{i}" class="clip broll broll-{b["layout"]}{" broll-image" if b["image"] else ""}" '
        f'src="{b["src"]}" muted playsinline data-start="{b["start"]:.3f}" data-duration="{b["duration"]:.3f}" '
        f'data-track-index="{10 + i}"></video>' for i, b in enumerate(items))


# ── zonas seguras ─────────────────────────────────────────────────────────────
# União conservadora de TikTok, Reels e Shorts em 1080x1920 (cabeçalho, botões laterais, legenda/barra).
SAFE_ZONES = {
    "topo": (0, 0, W, 220),
    "rodape": (0, 1520, W, H),
    "botoes_direita": (940, 760, W, 1520),
}

PROBE_JS = r"""
<script>
(function () {
  function box(el) { if (!el) return [0, 0, 0, 0]; const r = el.getBoundingClientRect(); return [r.left, r.top, r.right, r.bottom].map(Math.round); }
  function union(els) {
    const bs = els.map(box).filter(b => b[2] > b[0] && b[3] > b[1]);
    if (!bs.length) return null;
    return [Math.min(...bs.map(b => b[0])), Math.min(...bs.map(b => b[1])),
            Math.max(...bs.map(b => b[2])), Math.max(...bs.map(b => b[3]))];
  }
  const out = { title: union([document.getElementById("title")]), groups: [] };
  document.querySelectorAll("#caption .grp").forEach((g, i) => {
    out.groups.push({ i: i, text: g.textContent, box: union(Array.from(g.querySelectorAll("span"))) });
  });
  const pre = document.createElement("pre");
  pre.id = "__probe"; pre.textContent = JSON.stringify(out);
  document.body.appendChild(pre);
})();
</script>
"""


def _chrome() -> str:
    root = Path.home() / ".cache" / "puppeteer" / "chrome-headless-shell"
    found = sorted(root.rglob("chrome-headless-shell")) if root.exists() else []
    found = [p for p in found if p.is_file()]
    if not found:
        raise StudioError("chrome-headless-shell não encontrado (studio doctor)")
    return str(found[-1])


def probe_layout(comp: Path, log: Path) -> dict:
    """Mede no Chrome as caixas reais do título e de cada bloco de legenda (com quebra de linha e fonte)."""
    html_text = (comp / "index.html").read_text(encoding="utf-8").replace("</body>", PROBE_JS + "</body>")
    probe = comp / "_probe.html"
    probe.write_text(html_text, encoding="utf-8")
    cmd = [_chrome(), "--headless", "--no-sandbox", "--disable-gpu", "--hide-scrollbars",
           "--window-size=1080,1920", "--virtual-time-budget=4000", "--dump-dom", probe.as_uri()]
    proc = subprocess.run(cmd, capture_output=True, text=True, timeout=120, check=False)
    probe.unlink(missing_ok=True)
    m = re.search(r'<pre id="__probe">(.*?)</pre>', proc.stdout, re.S)
    if not m:
        with log.open("a", encoding="utf-8") as fh:
            fh.write(proc.stderr[-3000:])
        raise StudioError("probe de layout falhou (ver log)")
    import html as _html
    return json.loads(_html.unescape(m.group(1)))


def _overlap(a, b) -> bool:
    return a[0] < b[2] and b[0] < a[2] and a[1] < b[3] and b[1] < a[3]


def safe_zone_report(layout: dict) -> dict:
    hits = []
    if layout.get("title"):
        for z, rect in SAFE_ZONES.items():
            if _overlap(layout["title"], rect):
                hits.append({"element": "titulo", "zone": z, "box": layout["title"]})
    for g in layout.get("groups", []):
        if not g["box"]:
            continue
        for z, rect in SAFE_ZONES.items():
            if _overlap(g["box"], rect):
                hits.append({"element": f"legenda #{g['i']}", "text": g["text"][:30], "zone": z, "box": g["box"]})
    boxes = [g["box"] for g in layout.get("groups", []) if g["box"]]
    caption_band = ([min(b[1] for b in boxes), max(b[3] for b in boxes)] if boxes else None)
    return {"ok": not hits, "violations": hits[:10], "caption_band_y": caption_band, "title_box": layout.get("title")}


def face_text_overlap(framing: dict | None, layout: dict, zooms: list[dict] | None = None) -> dict:
    """Fração do tempo com rosto em que o rosto encosta no título ou na faixa da legenda."""
    if not framing:
        return {"checked": False, "ok": True}
    full = framing.get("layout") == "full"
    ph = H if full else W * 5 // 4
    top = 0 if full else (H - ph) // 2
    boxes = [layout["title"]] if layout.get("title") else []
    boxes += [g["box"] for g in layout.get("groups", []) if g["box"]]
    face_ms = bad_ms = 0
    for s in framing["shots"]:
        if s["mode"] != "face" or s.get("cy") is None:
            continue
        cy, fh = top + s["cy"] * ph, (s.get("fh") or 0.15) * ph
        face = [W * 0.3, cy - fh * 0.6, W * 0.7, cy + fh * 0.6]
        dur = s["end_ms"] - s["start_ms"]
        face_ms += dur
        if any(_overlap(face, b) for b in boxes):
            bad_ms += dur
    share = round(bad_ms / face_ms, 2) if face_ms else 0.0
    return {"checked": face_ms > 0, "ok": share <= 0.1, "overlap_share": share}


# ── antes/depois ──────────────────────────────────────────────────────────────
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def compare_video(src: Path, start_ms: int, dur_ms: int, final: Path, final_ms: int, out: Path, log: Path) -> None:
    """Lado a lado 1080x960: original (esq.) x final (dir.), cada um no seu tempo; o mais curto congela no fim."""
    total = max(dur_ms, final_ms) / 1000
    pad0, pad1 = total - dur_ms / 1000, total - final_ms / 1000
    label = (f"drawtext=fontfile={FONT}:text='{{}}':x=(w-tw)/2:y=24:fontsize=40:fontcolor=white:"
             f"box=1:boxcolor=black@0.55:boxborderw=12")
    norm = "scale=540:960:force_original_aspect_ratio=decrease,pad=540:960:(ow-iw)/2:(oh-ih)/2,setsar=1,fps=30"
    graph = (f"[0:v]{norm},tpad=stop_mode=clone:stop_duration={pad0:.3f},{label.format('ANTES')}[a];"
             f"[1:v]{norm},tpad=stop_mode=clone:stop_duration={pad1:.3f},{label.format('DEPOIS')}[b];"
             f"[a][b]hstack=inputs=2,format=yuv420p[v];[1:a]apad=whole_dur={total:.3f}[au]")
    run_ffmpeg(["-ss", f"{start_ms / 1000:.3f}", "-t", f"{dur_ms / 1000:.3f}", "-i", str(src), "-i", str(final),
                "-filter_complex", graph, "-map", "[v]", "-map", "[au]", "-t", f"{total:.3f}",
                "-c:v", "libx264", "-preset", "veryfast", "-crf", "22", "-c:a", "aac", "-b:a", "128k", str(out)], log)


# ── texto já existente no original (slides, letreiros) ───────────────────────
TEXT_MAX_H = 80
TEXT_BUSY = 0.08            # fração da faixa coberta por linhas de texto do original
CAPTION_H = 190
CAPTION_TOPS = [1310, 1160, 1010, 860, 710, 560, 410]  # todas dentro das zonas seguras
TITLE_BAND = (270, 440)


def _text_mask(frame):
    """Linhas de texto por morfologia (gradiente + fechamento horizontal + forma de linha). Sem modelo."""
    import cv2
    import numpy as np

    g = cv2.morphologyEx(frame, cv2.MORPH_GRADIENT, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3, 3)))
    _, b = cv2.threshold(g, 0, 255, cv2.THRESH_BINARY | cv2.THRESH_OTSU)
    c = cv2.morphologyEx(b, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_RECT, (15, 1)))
    cnts, _ = cv2.findContours(c, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    m = np.zeros(frame.shape[0], dtype=np.float32)  # perfil por linha (0–1)
    for ct in cnts:
        x, y, w, h = cv2.boundingRect(ct)
        if 8 <= h <= TEXT_MAX_H and w >= 2.5 * h and w >= 30:  # linhas sublinhadas se juntam: até ~2 linhas
            fill = cv2.countNonZero(b[y:y + h, x:x + w]) / (w * h)
            if 0.15 < fill < 0.75:
                m[y:y + h] += w / frame.shape[1]
    return np.minimum(m, 1.0)


def text_stats(video: Path) -> tuple[list[float], list[float]]:
    """Perfis verticais (960 linhas = 1920 px / 2) de texto no original, a 2 quadros/s:
    mediana da cobertura (texto fixo: slide, letreiro) e fração de quadros com texto (legenda gravada)."""
    import numpy as np

    w, h = 540, 960
    cmd = ["ffmpeg", "-v", "error", "-nostdin", "-i", str(video), "-vf", f"fps=2,scale={w}:{h},format=gray",
           "-f", "rawvideo", "-"]
    raw = subprocess.run(cmd, capture_output=True, check=False).stdout
    n = len(raw) // (w * h)
    if n == 0:
        return [0.0] * h, [0.0] * h
    frames = np.frombuffer(raw[: n * w * h], np.uint8).reshape(n, h, w)
    masks = np.stack([_text_mask(f) for f in frames])
    return (np.median(masks, axis=0).round(3).tolist(), (masks > 0).mean(axis=0).round(3).tolist())


def text_profile(video: Path) -> list[float]:
    return text_stats(video)[0]


BURNED_PRESENCE = 0.3
BURNED_MAX_H = 300


def burned_caption_band(presence: list[float]) -> tuple[int, int] | None:
    """Legenda já gravada: UMA faixa baixa (<= 300 px) com texto em >= 30% dos quadros. Em px da saída."""
    rows = [i for i, v in enumerate(presence) if v >= BURNED_PRESENCE]
    if not rows:
        return None
    runs, cur = [], [rows[0], rows[0]]
    for r in rows[1:]:
        if r - cur[1] <= 10:
            cur[1] = r
        else:
            runs.append(cur)
            cur = [r, r]
    runs.append(cur)
    if len(runs) != 1:
        return None  # várias faixas = slide/letreiros, não legenda
    y0, y1 = runs[0][0] * 2, runs[0][1] * 2 + 2
    if y1 - y0 > BURNED_MAX_H or y0 < 900:
        return None
    return max(0, y0 - 30), min(H, y1 + 30)


def cover_caption_top(band: tuple[int, int]) -> int:
    """Nossa legenda centrada na faixa coberta, sem sair da zona segura."""
    return max(230, min(1520 - CAPTION_H, (band[0] + band[1]) // 2 - CAPTION_H // 2))


def blank_band(profile: list[float], band: tuple[int, int]) -> list[float]:
    out = list(profile)
    for y in range(band[0] // 2, min(len(out), band[1] // 2 + 1)):
        out[y] = 0.0
    return out


def band_text(profile: list[float], y0: int, y1: int) -> float:
    seg = profile[y0 // 2: y1 // 2]
    return round(sum(seg) / max(len(seg), 1), 3)


def place_overlays(profile: list[float], default_top: int) -> dict:
    """Decide título e faixa da legenda fugindo do texto do original."""
    title = band_text(profile, *TITLE_BAND)
    tops = [default_top] + [t for t in CAPTION_TOPS if t != default_top]
    scores = {t: band_text(profile, t, t + CAPTION_H) for t in tops}
    best = default_top if scores[default_top] <= TEXT_BUSY else min(tops, key=lambda t: (scores[t], abs(t - default_top)))
    overall = round(sum(profile) / len(profile), 3)
    out = {"title_text": title, "hide_title": title > TEXT_BUSY, "caption_top": best,
           "caption_text": scores[best], "moved_caption": best != default_top, "overall_text": overall,
           "text_heavy": overall > 0.05, "shrink_video": False}
    if scores[best] > TEXT_BUSY:
        # nenhuma faixa livre (slide cheio): o vídeo vira um cartão acima da legenda, sem cobrir o texto
        out.update({"caption_top": default_top, "moved_caption": False, "shrink_video": True,
                    "video_box": {"top": 60, "height": default_top - 80}, "caption_text": 0.0})
    return out


KW_H = 220            # altura reservada para keyword/counter (com subtítulo)
KW_TOPS = (300, 230)  # preferidos (alto); se o rosto estiver lá, vai para baixo do queixo


def face_box_at(framing: dict | None, t_ms: int) -> tuple[int, int] | None:
    """Faixa vertical (px da saída) ocupada pelo rosto na cena que contém t (linha final)."""
    for s in (framing or {}).get("shots", []):
        if s["start_ms"] <= t_ms < s["end_ms"] and s["mode"] == "face" and s.get("cy") is not None:
            full = framing.get("layout") == "full"
            ph = H if full else W * 5 // 4
            top = 0 if full else (H - ph) // 2
            cy, fh = top + s["cy"] * ph, (s.get("fh") or 0.15) * ph
            return int(cy - fh * 0.75), int(cy + fh * 0.65)  # testa/cabelo até o queixo
    return None


def keyword_top(face: tuple[int, int] | None, caption_top: int) -> int:
    if face is None:
        return KW_TOPS[0]
    for top in KW_TOPS:
        if top + KW_H <= face[0]:
            return top
    below = face[1] + 30
    if below + KW_H <= caption_top - 20:
        return below
    return KW_TOPS[0]  # rosto ocupa a tela toda: fica no alto, cobrindo o mínimo (testa)


def clip_retention_data(ret, to_final, duration_ms: int, accent: str | None = None) -> dict | None:
    """`Clip.retention` (ms do original) → dados de shared/retention.js (ms da linha final do corte)."""
    if ret is None:
        return None
    stamps = []
    for s in sorted(ret.stamps, key=lambda s: s.at_ms):
        t = to_final(s.at_ms)
        if 0 <= t < duration_ms - 500:
            stamps.append({"t": t, "text": s.text})
    cues = []
    for b in sorted(ret.beats, key=lambda b: b.at_ms):
        t = to_final(b.at_ms)
        end = min(t + b.duration_ms, duration_ms - 100)
        if t < 0 or end - t < 500:
            continue
        cues.append({"role": b.role, "scene": "", "t": t, "end": end, "text": b.text})
    hook = {"lines": list(ret.hook), "t1": min(ret.hook_ms, duration_ms - 500)} if ret.hook else None
    if not (hook or stamps or cues):
        return None
    return {"accent": accent, "total": duration_ms, "hook": hook, "stamps": stamps, "checklist": None, "cues": cues}


def callouts_data(items: list, to_final, duration_ms: int, framing: dict | None = None,
                  caption_top: int = 1310) -> list[dict]:
    out = []
    for c in items:
        start = to_final(c.at_ms)
        dur = min(c.duration_ms, max(0, duration_ms - start - 100))
        if dur < 500:
            continue
        item = {"kind": c.kind, "start": start / 1000, "dur": dur / 1000, "text": c.text, "sub": c.sub,
                "value": c.value, "suffix": c.suffix}
        if c.kind != "lower-third":
            item["top"] = keyword_top(face_box_at(framing, start + 300), caption_top)
        out.append(item)
    return out
