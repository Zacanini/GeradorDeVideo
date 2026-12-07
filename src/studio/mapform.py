"""Formato map (ADR-042): short vertical com câmera voando sobre mapa de satélite (template map-v1).

O roteiro (`format: "map"`) declara `region` (recorte do mapa base), `places` (lugares com lat/lon) e cenas `geo`
(câmera, alfinetes, rota, link + etiqueta, cartão com imagem, número grande, contornos). Tudo é convertido para
pixels do mapa base aqui; o template só interpola câmera e desenha (determinístico por tempo).
"""

from __future__ import annotations

import json
import math
import re
import shutil
import subprocess
import time
from pathlib import Path

from studio.contracts import Script
from studio.hashing import sha256_file, sha256_json
from studio.media import ffprobe_json, run_ffmpeg, tool_version
from studio.project import (Project, StudioError, cache_key, file_hash, record_step, step_is_fresh,
                            write_json)
from studio.render import TEMPLATES, hyperframes_render, prepare_composition

TEMPLATE = "map-v1"
W, H = 1080, 1920
FPS = 30


def check(script: Script) -> None:
    if not script.region:
        raise StudioError("format map: informe `region` [oeste, sul, leste, norte]")
    w, s, e, n = script.region
    bad = [sc.id for sc in script.scenes if sc.visual.kind != "geo"]
    if bad:
        raise StudioError(f"format map: todas as cenas são `geo` (fora do padrão: {', '.join(bad)})")
    for name, p in script.places.items():
        if not (w <= p.lon <= e and s <= p.lat <= n):
            raise StudioError(f"lugar '{name}' fora de `region`")
    for sc in script.scenes:
        g = sc.visual.geo
        for ref in [*g.look, *g.pins, *g.route, *g.link, *([g.card_at] if g.card_at else [])]:
            if not ref.startswith("@") and ref not in script.places:
                raise StudioError(f"cena {sc.id}: lugar '{ref}' não está em `places`")


def _latlon(script: Script, ref: str) -> tuple[float, float]:
    if ref.startswith("@"):
        try:
            lat, lon = (float(x) for x in ref[1:].split(","))
        except ValueError as exc:
            raise StudioError(f"ponto inválido '{ref}' (use @lat,lon)") from exc
        return lat, lon
    p = script.places[ref]
    return p.lat, p.lon


def tall_region(region: tuple[float, float, float, float], have_south: bool) -> tuple[float, float, float, float]:
    """Estica a região na vertical até caber a largura inteira numa tela 9:16 (a câmera pode abrir até o todo)."""
    return fit_region(region, have_south, W, H)


def fit_region(region: tuple[float, float, float, float], have_south: bool, sw: int, sh: int) -> tuple[float, float, float, float]:
    """Ajusta a região à proporção da tela (sw x sh): estica na vertical (tela alta) ou na horizontal (tela larga)."""
    w, s, e, n = region
    k = math.cos(math.radians((s + n) / 2))
    need_w = (n - s) * sw / sh / k
    if sw > sh and e - w < need_w:   # tela larga: abre para os lados
        pad = (need_w - (e - w)) / 2
        w, e = max(-180.0, w - pad), min(180.0, e + pad)
        return (round(w, 3), s, round(e, 3), n)
    need = (e - w) * k * sh / sw
    if n - s >= need:
        return region
    lo, hi = (-85.0 if have_south else 0.5), 85.0   # o mapa-base vai até ±85°
    pad = (need - (n - s)) / 2
    s2, n2 = s - pad, n + pad
    if s2 < lo:
        n2, s2 = min(hi, n2 + lo - s2), lo
    if n2 > hi:
        s2, n2 = max(lo, s2 - (n2 - hi)), hi
    return (w, round(s2, 3), e, round(n2, 3))


def basemap(project: Project, script: Script, size: tuple[int, int] = (W, H),
            max_side: int = 14000) -> tuple[Path, dict]:
    """Mapa base da região, com cache pelo recorte + código do geo.py + blocos usados."""
    from studio import geo

    south = any((geo.GEO_DIR / geo.tile_name(t)).exists() for t in ("A2", "B2", "C2", "D2"))
    region = fit_region(tuple(script.region), south, *size)
    key = sha256_json({"region": list(region), "geo": sha256_file(Path(geo.__file__)), "max_side": max_side})[:16]
    out = Path("/scratch/projects") / project.slug / "basemap" / key
    meta_p = out / "frame.json"
    if meta_p.exists():
        return out, json.loads(meta_p.read_text(encoding="utf-8"))
    meta = geo.basemap(region, out, max_side)
    return out, meta


def map_data(project: Project, script: Script, timeline: list[dict], words: list[dict], comp: Path,
             size: tuple[int, int] = (W, H), max_side: int = 14000) -> dict:
    from studio import geo
    from studio.brief import _auto_credit, _media, item_cues, word_cue

    bdir, meta = basemap(project, script, size, max_side)
    (comp / "assets").mkdir(exist_ok=True)
    for f in ("map_full.jpg", "map_low.jpg"):
        shutil.copy2(bdir / f, comp / "assets" / f)
    frame = geo.Frame(tuple(meta["bbox"]), meta["scale"])

    def px(ref: str) -> list[float]:
        lat, lon = _latlon(script, ref)
        x, y = frame.xy(lon, lat)
        return [round(x, 1), round(y, 1)]

    def place(ref: str) -> dict:
        lat, lon = _latlon(script, ref)
        p = script.places.get(ref)
        return {"key": ref, "label": ((p.label if p and p.label else ref) if p else "").upper(), "xy": px(ref),
                "lat": round(lat, 4), "lon": round(lon, 4), "side": p.side if p else "auto",
                "kind": p.kind if p else "city"}

    outlines: dict[str, list[str]] = {}
    scenes, credits = [], []
    for sc, t in zip(script.scenes, timeline):
        g = sc.visual.geo
        s0, dur = t["start_ms"] / 1000, t["dur_ms"] / 1000
        pins = [place(r) for r in g.pins]
        # cada alfinete entra quando o SEU nome é falado (independente da ordem da lista; nome curto como "Ur" também)
        a_ms, b_ms = t["start_ms"], t["start_ms"] + t["dur_ms"]
        cues = [(item_cues(words, a_ms, b_ms, [p["label"]])[0] if words else None) for p in pins]
        cues = [c if c is not None or not words else word_cue(words, a_ms, b_ms, p["label"]) for c, p in zip(cues, pins)]
        for j, p in enumerate(pins):
            c = cues[j] if j < len(cues) and cues[j] is not None else s0 + 0.35 + 0.6 * j
            p["cue"] = round(max(s0, c - 0.15), 3)
        item = {"id": sc.id, "start": round(s0, 4), "dur": dur, "heading": sc.visual.heading, "note": sc.visual.text,
                "look": [px(r) for r in g.look], "span": (g.span_km / meta["km_per_px"]) if g.span_km else None,
                "follow": g.follow, "pins": pins, "route": [px(r) for r in g.route], "link": [px(r) for r in g.link],
                "tag": g.tag, "counter": g.counter, "counter_sub": g.counter_sub, "clear": g.clear, "card_layout": g.card_layout,
                "date": g.date, "card_caption": g.card_caption, "token": g.token, "token_count": g.token_count,
                "weather": g.weather, "guide_action": g.guide_action, "guide_show": g.guide_show,
                "tilt": g.tilt if g.tilt is not None else script.map_tilt}
        photos = []
        for ph in g.photos:
            cue = word_cue(words, t["start_ms"], t["start_ms"] + t["dur_ms"], ph.at) if ph.at and words else None
            if cue is None:
                pin = next((p for p in pins if p["key"] == ph.place), None)
                cue = pin["cue"] + 0.2 if pin else s0 + 0.5
            photos.append({"src": _media(project, ph.file, comp), "xy": px(ph.place), "cue": round(cue, 3),
                           "label": ph.label, "dx": ph.dx})
            credits.append(_auto_credit(ph.file))
        item["photos"] = photos
        # a viagem acontece quando a fala fala dela: chega ao destino quando o destino é falado
        def said(ref: str, after: float | None = None) -> float | None:
            if not words:
                return None
            lab = place(ref)["label"]
            c = item_cues(words, t["start_ms"], t["start_ms"] + t["dur_ms"], [lab])[0]
            if c is None and ref in script.places and script.places[ref].label:
                c = item_cues(words, t["start_ms"], t["start_ms"] + t["dur_ms"], [script.places[ref].label])[0]
            return c
        if len(g.route) > 1:
            end = said(g.route[-1])
            start = word_cue(words, t["start_ms"], t["start_ms"] + t["dur_ms"], g.route_at) if g.route_at and words else None
            if start is None:
                first = [c for c in (said(r) for r in g.route[:-1]) if c is not None and (end is None or c < end - 0.8)]
                start = first[0] if first else (end - 2.6 if end is not None else None)
            if end is not None or start is not None:
                t0 = max(s0 + 0.25, start if start is not None else s0 + 0.25)
                t1 = min(s0 + dur - 0.2, max(t0 + 1.2, (end + 0.35) if end is not None else t0 + 2.6))
                item["route_t"] = [round(t0, 3), round(t1, 3)]
        if g.link_at:
            cue = word_cue(words, t["start_ms"], t["start_ms"] + t["dur_ms"], g.link_at)
            if cue is not None:
                link_end = min(cue + 0.8, s0 + dur - 0.15)
                item["link_t"] = [round(cue, 3), round(max(cue + 0.05, link_end), 3)]
        if sc.guide:
            from studio.stageform import resolve_beats

            item["beats"] = resolve_beats(sc, t, words)
        if g.guide_action and g.guide_at and words:
            gc = item_cues(words, t["start_ms"], t["start_ms"] + t["dur_ms"], [g.guide_at])[0]
            item["guide_cue"] = None if gc is None else round(gc - 0.2, 3)
        if g.card:
            item["card"] = _media(project, g.card, comp)
            credits.append(_auto_credit(g.card))
            at = g.card_at or (g.pins[-1] if g.pins else (g.route[-1] if g.route else None))
            if not at:
                raise StudioError(f"cena {sc.id}: cartão sem lugar (card_at, pins ou route)")
            item["card_at"] = px(at)
            pin = next((p for p in pins if p["key"] == at), None)
            sc_at = said(at)
            item["card_cue"] = (pin["cue"] + 0.25 if pin else round(sc_at + 0.2, 3) if sc_at is not None
                                else item["route_t"][1] if "route_t" in item else round(s0 + min(1.2, dur * 0.3), 3))
            if g.card_word:
                card_cue = word_cue(words, t['start_ms'], t['start_ms'] + t['dur_ms'], g.card_word)
                if card_cue is not None:
                    item['card_cue'] = round(card_cue, 3)
        for kind, names in (("outline", g.outline), ("fill", g.fill)):
            if not names:
                continue
            shp = "marine" if (kind == "outline" and g.outline_kind == "sea") else "countries"
            k = f"{shp}:{'|'.join(names)}"
            if k not in outlines:
                outlines[k] = geo.outline(shp, names, frame)
            item[kind] = k
        scenes.append(item)
    total = timeline[-1]["start_ms"] + timeline[-1]["dur_ms"]
    from studio.captions import STYLE_GROUPING, group_words

    shown = script_spelling(script, timeline, words)
    groups = group_words(shown, *STYLE_GROUPING[script.caption_style]) if words and script.caption_style != "none" else []
    return {"duration": total / 1000, "title": script.title, "vehicle": script.vehicle, "guide": script.guide,
            "runner_scale": 2.2 if any(s.get("tilt") for s in scenes) else 0.9,
            "words": [[round(w["start_ms"] / 1000, 3), round(w["end_ms"] / 1000, 3)] for w in words],
            "style": script.caption_style, "groups": groups, "outro": script.outro,
            "finale": finale_words(script, timeline, shown),
            "selo": selo_data(script, timeline, shown),
            **speech_data(project, script, timeline, words),
            "map": {"w": meta["width"], "h": meta["height"], "low": meta["low_scale"], "kmpx": meta["km_per_px"],
                    "max_zoom": script.map_max_zoom},
            "outlines": outlines, "scenes": scenes, "credit": geo.CREDIT,
            "media_credits": sorted({c for c in credits if c})}


SELO_ORDEM = ["ciencia", "historia", "filosofia", "tecnologia", "curiosidades"]


def selo_data(script: Script, timeline: list[dict], shown: list[dict]) -> dict | None:
    """Selo do Universo Palito no fim (shared/selo.js): só em vídeo com canal. Entra quando a fala diz
    "Universo Palito" na última cena; sem a frase, nos 3 s finais."""
    if not script.channel:
        return None
    from studio.channels import get

    last = timeline[-1]
    a, b = last["start_ms"], last["start_ms"] + last["dur_ms"]
    t0 = max(a, b - 3000)
    ws = [w for w in shown if a <= w["start_ms"] < b]
    for i, w in enumerate(ws[:-1]):
        if re.sub(r"\W", "", w["text"]).lower() == "universo" and re.sub(r"\W", "", ws[i + 1]["text"]).lower().startswith("palito"):
            t0 = w["start_ms"]
            break
    pers = []
    for k in SELO_ORDEM:
        bo = get(k).get("boneco", {})
        pers.append({"canal": k, "acessorios": bo.get("acessorios", []), "cor": bo.get("cor", "#2f6fd0"),
                     "energia": float(bo.get("energia", 1.0))})
    return {"t0": round(t0 / 1000, 3), "personas": pers, "canal": script.channel}


def finale_words(script: Script, timeline: list[dict], shown: list[dict], max_words: int = 12) -> list[dict]:
    """Última frase da narração com os tempos de cada palavra: vira o fechamento no centro da tela, sincronizado
    com a fala (sem tempo extra). A palavra mais longa ganha destaque."""
    last = timeline[-1]
    words = [w for w in shown if last["start_ms"] <= w["start_ms"] < last["start_ms"] + last["dur_ms"]]
    sent = [x for x in re.split(r"(?<=[.!?])\s+", script.scenes[-1].narration.strip()) if x.strip()]
    n = min(len(sent[-1].split()) if sent else len(words), max_words, len(words))
    if n < 3:
        return []
    out = [{"text": w["text"], "s": round(w["start_ms"] / 1000, 3), "e": round(w["end_ms"] / 1000, 3), "hl": False}
           for w in words[-n:]]
    k = max(range(len(out)), key=lambda i: len(re.sub(r"\W", "", out[i]["text"])))
    out[k]["hl"] = True
    return out


def speech_track(wav_path: Path, fps: int = 30) -> dict:
    """Rosto do boneco guiado pelo áudio, por quadro (30/s).

    - `mouth`: abertura (energia RMS); abre rápido e fecha um pouco mais devagar; adiantada 1 quadro, como no
      desenho animado (a boca forma a sílaba um instante antes do som).
    - `mouth_w`: largura (centroide espectral): sons agudos (i, e, s) esticam a boca; graves (o, u) arredondam."""
    import wave

    import numpy as np

    if not wav_path.exists():
        return {"mouth": [], "mouth_w": []}
    with wave.open(str(wav_path), "rb") as w:
        sr, ch, n = w.getframerate(), w.getnchannels(), w.getnframes()
        a = np.frombuffer(w.readframes(n), dtype=np.int16).astype(np.float32)
    if ch > 1:
        a = a.reshape(-1, ch).mean(axis=1)
    hop = sr // fps
    frames = len(a) // hop
    if not frames:
        return {"mouth": [], "mouth_w": []}
    blk = a[:frames * hop].reshape(frames, hop)
    rms = np.sqrt((blk ** 2).mean(axis=1) + 1e-9)
    ref = np.percentile(rms, 95) or 1.0
    v = np.clip((rms / ref - 0.08) / 0.8, 0, 1)
    env = np.zeros_like(v)
    for i, x in enumerate(v):  # ataque imediato, soltura ~0,1 s
        env[i] = x if i == 0 or x >= env[i - 1] else max(x, env[i - 1] * 0.62)
    env = np.concatenate([env[1:], env[-1:]])
    win = np.hanning(hop)
    spec = np.abs(np.fft.rfft(blk * win, axis=1))
    freqs = np.fft.rfftfreq(hop, 1 / sr)
    cen = (spec * freqs).sum(axis=1) / (spec.sum(axis=1) + 1e-9)
    voiced = env > 0.12
    if voiced.sum() > 10:
        lo, hi = np.percentile(cen[voiced], [10, 90])
        wide = np.clip((cen - lo) / max(1.0, hi - lo), 0, 1)
    else:
        wide = np.full(frames, 0.5)
    wide = np.where(voiced, wide, 0.5)
    wide = np.convolve(wide, np.ones(3) / 3, mode="same")
    wide = np.concatenate([wide[1:], wide[-1:]])
    return {"mouth": [round(float(x), 2) for x in env], "mouth_w": [round(float(x), 2) for x in wide]}


def mouth_envelope(wav_path: Path, fps: int = 30) -> list[float]:
    return speech_track(wav_path, fps)["mouth"]


def speech_data(project: Project, script: Script, timeline: list[dict], words: list[dict]) -> dict:
    """Boca (abertura e largura) e clima por cena para o boneco: {mouth, mouth_w, moods: [[t_s, mood], ...]}."""
    tr = speech_track(project.path("analysis", "narration.wav")) if words else {"mouth": [], "mouth_w": []}
    from studio.channels import persona

    return {**tr, "moods": [[round(t["start_ms"] / 1000, 3), sc.mood] for sc, t in zip(script.scenes, timeline)],
            "persona": persona(script)}


def script_spelling(script: Script, timeline: list[dict], words: list[dict]) -> list[dict]:
    """Legenda com a grafia do roteiro: alinha as palavras do Whisper às do texto narrado (mesma cena, em ordem).

    O Whisper erra nomes próprios ("Galha" por "Gália"); os tempos vêm dele, o texto vem do roteiro."""
    import difflib

    from studio.brief import _norm

    out = []
    for sc, t in zip(script.scenes, timeline):
        a, b = t["start_ms"], t["start_ms"] + t["dur_ms"]
        heard = [dict(w) for w in words if a <= w["start_ms"] < b]
        said = sc.narration.split()
        sm = difflib.SequenceMatcher(a=[_norm(w["text"]) for w in heard], b=[_norm(x) for x in said], autojunk=False)
        for op, i1, i2, j1, j2 in sm.get_opcodes():
            if op == "equal" or (op == "replace" and i2 - i1 == j2 - j1):
                for k in range(i2 - i1):
                    heard[i1 + k]["text"] = said[j1 + k]
            elif op == "replace" and i2 > i1:  # n palavras ouvidas -> m escritas: junta o texto na 1ª, apaga o resto
                heard[i1]["text"] = " ".join(said[j1:j2])
                heard[i1]["end_ms"] = heard[i2 - 1]["end_ms"]
                for k in range(i1 + 1, i2):
                    heard[k]["text"] = ""
        out += [w for w in heard if w["text"].strip()]
    return out


def _write(comp: Path, data: dict) -> None:
    index = comp / "index.html"
    html = index.read_text(encoding="utf-8").replace("__DURATION__", f"{data['duration']:.3f}")
    cw, ch = data.get("canvas") or (W, H)
    if (cw, ch) != (W, H):   # módulo em outra proporção: troca o tamanho da tela no HTML/CSS
        for a, b in (("1080px", "\x00Wpx"), ("1920px", "\x00Hpx"), ('data-width="1080"', 'data-width="\x00W"'),
                     ('data-height="1920"', 'data-height="\x00H"'), ("width=1080, height=1920", "width=\x00W, height=\x00H"),
                     ("* 1080 +", "* \x00W +")):
            html = html.replace(a, b)
        html = html.replace("\x00W", str(cw)).replace("\x00H", str(ch))
    index.write_text(html, encoding="utf-8")
    (comp / "video-data.js").write_text("window.__VIDEO__ = " + json.dumps(data, ensure_ascii=False) + ";\n",
                                        encoding="utf-8")


# ── cena geo como MÓDULO (dentro de wide/vertical): clipe renderizado à parte, com cache ─────────────────
def auto_region(script: Script, g) -> tuple[float, float, float, float]:
    """Recorte da cena: `geo.region`, senão o retângulo dos lugares citados com folga (mín. 4° de lado)."""
    if getattr(g, "region", None):
        return tuple(g.region)
    refs = [*g.look, *g.pins, *g.route, *g.link, *([g.card_at] if g.card_at else [])]
    pts = [_latlon(script, r) for r in refs]
    if not pts:
        raise StudioError("cena geo sem lugares (look/pins/route) para enquadrar")
    lats, lons = [p[0] for p in pts], [p[1] for p in pts]
    pw, ph = max(4.0, (max(lons) - min(lons)) * 0.6), max(4.0, (max(lats) - min(lats)) * 0.6)
    return (round(max(-180, min(lons) - pw), 3), round(max(-85, min(lats) - ph), 3),
            round(min(180, max(lons) + pw), 3), round(min(85, max(lats) + ph), 3))


def _geo_composition(project: Project, script: Script, i: int, t: dict, words: list[dict],
                     size: tuple[int, int]) -> tuple[Script, Path, dict]:
    """Prepara uma cena geo sem a legenda, o apresentador e o fechamento do vídeo hospedeiro."""
    sc = script.scenes[i]
    g = sc.visual.geo
    t0 = t["start_ms"]
    sub = script.model_copy(update={"format": "map", "region": auto_region(script, g), "scenes": [sc],
                                    "guide": False, "outro": "", "caption_style": "none"})
    tl = [{**t, "start_ms": 0}]
    lw = [{**w, "start_ms": w["start_ms"] - t0, "end_ms": w["end_ms"] - t0} for w in words
          if t0 <= w["start_ms"] < t0 + t["dur_ms"]]
    comp = prepare_composition(TEMPLATE, project.scratch("clips", sc.id))
    data = map_data(project, sub, tl, lw, comp, size, max_side=3 * max(size))
    data.update({"module": True, "canvas": list(size), "groups": [], "finale": [], "guide": False, "outro": "",
                 "mouth": [], "mouth_w": [], "selo": None})  # o selo é do vídeo hospedeiro, não do mapa embutido
    return sub, comp, data


def geo_clip(project: Project, script: Script, i: int, t: dict, words: list[dict], size: tuple[int, int],
             quality: str, fps: int, workers: int, log: Path) -> tuple[Path, list[tuple[int, str]]]:
    """Renderiza a cena geo como clipe e devolve o arquivo e os efeitos locais em ms."""
    sub, comp, data = _geo_composition(project, script, i, t, words, size)
    sc = script.scenes[i]
    template_hash = sha256_json({str(p.relative_to(TEMPLATES)): sha256_file(p) for d in (TEMPLATE, "shared")
                                 for p in sorted((TEMPLATES / d).rglob("*")) if p.is_file()})
    card = data["scenes"][0].get("card")
    key = sha256_json({"data": data, "t": template_hash, "q": quality, "fps": fps, "code": sha256_file(Path(__file__)),
                       "map": sha256_file(comp / "assets" / "map_full.jpg"),
                       "card": sha256_file(comp / card) if card else None})[:16]
    out = project.scratch("clips") / f"{sc.id}_{key}.mp4"
    evs = sfx_events(sub, data)
    if not out.exists():
        _write(comp, data)
        tmp = project.scratch("clips") / f"{sc.id}_tmp.mp4"
        tmp.unlink(missing_ok=True)
        hyperframes_render(comp, tmp, log, quality, workers, fps=str(fps))
        for old in project.scratch("clips").glob(f"{sc.id}_*.mp4"):
            if old != tmp:
                old.unlink()
        shutil.move(tmp, out)
    return out, evs


CLIP_QUALITY, CLIP_FPS = "standard", 30   # um cache para prévia e final


def _geo_snapshot(project: Project, script: Script, i: int, t: dict, words: list[dict], size: tuple[int, int],
                  out: Path) -> None:
    from studio.brief import SEEK_JS
    from studio.finish import _chrome

    _, comp, data = _geo_composition(project, script, i, t, words, size)
    _write(comp, data)
    index = comp / "index.html"
    index.write_text(index.read_text(encoding="utf-8").replace("</body>", SEEK_JS + "</body>"), encoding="utf-8")
    scene = data["scenes"][0]
    at = min(scene["dur"] - 0.15, max(scene["dur"] * 0.7, scene.get("card_cue", 0) + 0.35))
    w, h = size
    proc = subprocess.run([_chrome(), "--headless", "--no-sandbox", "--disable-gpu", "--hide-scrollbars",
                           f"--window-size={w},{h}", "--virtual-time-budget=3000", f"--screenshot={out}",
                           index.as_uri() + f"#t={max(0.0, at):.3f}"], capture_output=True, timeout=120)
    if proc.returncode or not out.is_file():
        raise StudioError(f"storyboard: não foi possível capturar o mapa da cena {scene['id']}")


def embed_geo(project: Project, script: Script, indices: list[int], timeline: list[dict], words: list[dict],
              comp: Path, t_shift: float, size: tuple[int, int], workers: int, log: Path,
              still: bool = False) -> tuple[list[str], list[tuple[int, str]]]:
    """Põe as cenas geo (de `indices`) dentro da composição hospedeira como clipes de vídeo (ou um quadro parado,
    no storyboard). Devolve (nomes dos clipes, para o cache do segmento) e os efeitos do mapa em ms absolutos."""
    by_id = {t["id"]: t for t in timeline}
    tags, names, evs = [], [], []
    (comp / "assets" / "clips").mkdir(parents=True, exist_ok=True)
    for n, i in enumerate(k for k in indices if script.scenes[k].visual.kind == "geo"):
        sc = script.scenes[i]
        t = by_id[sc.id]
        start, dur = t["start_ms"] / 1000 - t_shift, t["dur_ms"] / 1000
        if still:
            png = comp / "assets" / "clips" / f"{sc.id}.png"
            _geo_snapshot(project, script, i, t, words, size, png)
            tags.append(f'<img id="geo-{sc.id}" class="clip geoclip" src="assets/clips/{sc.id}.png" alt="" data-start="{start:.4f}" '
                        f'data-duration="{dur:.4f}" data-track-index="{30 + n}" />')
        else:
            clip, ev = geo_clip(project, script, i, t, words, size, CLIP_QUALITY, CLIP_FPS, workers, log)
            names.append(clip.name)
            evs += [(t["start_ms"] + ms, name) for ms, name in ev]
            shutil.copy2(clip, comp / "assets" / "clips" / f"{sc.id}.mp4")
            tags.append(f'<video id="geo-{sc.id}" class="clip geoclip" src="assets/clips/{sc.id}.mp4" muted playsinline '
                        f'data-start="{start:.4f}" data-duration="{dur:.4f}" data-track-index="{30 + n}"></video>')
    index = comp / "index.html"
    index.write_text(index.read_text(encoding="utf-8").replace("<!--__CLIPS__-->", "\n".join(tags)), encoding="utf-8")
    return names, evs


LAYOUT_JS = r"""
<script>
(function () {
  const V = window.__VIDEO__, probs = [], seen = {};
  const area = (b) => Math.max(0, b[2] - b[0]) * Math.max(0, b[3] - b[1]);
  const inter = (a, b) => Math.max(0, Math.min(a[2], b[2]) - Math.max(a[0], b[0])) * Math.max(0, Math.min(a[3], b[3]) - Math.max(a[1], b[1]));
  const skip = (a, b) => (a.id && a.id === b.id) || window.__layoutAllowOverlap?.(a.name, b.name)
                         || (a.marker && b.marker) || (a.marker && b.name === "rótulo " + a.marker) || (b.marker && a.name === "rótulo " + b.marker)
                         || ((a.name === "fechamento" || b.name === "fechamento") && (a.name === "boneco" || b.name === "boneco"));
  V.scenes.forEach((s) => {
    const ts = window.__layoutTimes ? window.__layoutTimes(s) : [s.start + s.dur * 0.55, s.start + s.dur - 0.3];
    if (!window.__layoutTimes && s.card) ts.push(s.card_cue + 0.6);
    ts.forEach((t) => {
      const bx = window.__layout(t, s);
      bx.forEach((a, i) => {
        if (!a.marker && (a.b[0] < -2 || a.b[1] < -2 || a.b[2] > 1082 || a.b[3] > 1922)) {
          const k = s.id + "|fora|" + a.name; if (!seen[k]) { seen[k] = 1; probs.push({ cena: s.id, t: +t.toFixed(2), tipo: "fora do quadro", a: a.name, caixa: a.b }); }
        }
        bx.slice(i + 1).forEach((b) => {
          if (skip(a, b)) return;
          const o = inter(a.b, b.b);
          if (o > 0.12 * Math.min(area(a.b), area(b.b))) {
            const k = s.id + "|" + [a.name, b.name].sort().join("|");
            if (!seen[k]) { seen[k] = 1; probs.push({ cena: s.id, t: +t.toFixed(2), tipo: "sobreposição", a: a.name, b: b.name }); }
          }
        });
      });
    });
  });
  const pre = document.createElement("pre"); pre.id = "__layout"; pre.textContent = JSON.stringify(probs);
  document.body.appendChild(pre);
})();
</script>
"""


def layout_check(comp: Path, log: Path) -> list[dict]:
    """Abre a composição no Chrome, percorre cada cena e lista sobreposições e elementos fora do quadro."""
    import html as _html

    from studio.finish import _chrome

    probe = comp / "_layout.html"
    probe.write_text((comp / "index.html").read_text(encoding="utf-8").replace("</body>", LAYOUT_JS + "</body>"),
                     encoding="utf-8")
    cmd = [_chrome(), "--headless", "--no-sandbox", "--disable-gpu", "--hide-scrollbars",
           f"--window-size={W},{H}", "--virtual-time-budget=8000", "--dump-dom", probe.as_uri()]
    proc = subprocess.run(cmd, capture_output=True, text=True, timeout=300, check=False)
    probe.unlink(missing_ok=True)
    m = re.search(r'<pre id="__layout">(.*?)</pre>', proc.stdout, re.S)
    if not m:
        with log.open("a", encoding="utf-8") as fh:
            fh.write(proc.stderr[-3000:])
        raise StudioError("checagem de layout da composição falhou (ver log)")
    return json.loads(_html.unescape(m.group(1)))


def storyboard_map(project: Project, script: Script, timeline: list[dict], words: list[dict], timing: str) -> dict:
    from studio.brief import SEEK_JS
    from studio.finish import _chrome
    from studio.longform import grid

    comp = prepare_composition(TEMPLATE, project.scratch("storyboard", "composition"))
    data = map_data(project, script, timeline, words, comp)
    _write(comp, data)
    index = comp / "index.html"
    index.write_text(index.read_text(encoding="utf-8").replace("</body>", SEEK_JS + "</body>"), encoding="utf-8")
    sdir = project.scratch("storyboard", "shots")
    shutil.rmtree(sdir, ignore_errors=True)
    sdir.mkdir(parents=True)
    log = project.log_path("storyboard")
    shots = []
    for i, t in enumerate(timeline):
        dur = t["dur_ms"] / 1000
        at = t["start_ms"] / 1000 + max(0.3, min(dur * 0.85, dur - 0.5))
        out = sdir / f"s{i:02d}.png"
        cmd = [_chrome(), "--headless", "--no-sandbox", "--disable-gpu", "--hide-scrollbars",
               f"--window-size={W},{H}", "--virtual-time-budget=6000", f"--screenshot={out}",
               index.as_uri() + f"#t={at:.2f}"]
        subprocess.run(cmd, capture_output=True, timeout=180, check=False)
        if not out.exists():
            raise StudioError(f"storyboard: falhou o quadro da cena {t['id']}")
        shots.append(out)
    out = project.path("previews", "storyboard.png")
    grid(shots, out, log, (270, 480), 6)
    problems = layout_check(comp, log)
    return {"project": project.slug, "storyboard": project.rel(out), "timing": timing,
            "layout_problems": problems,
            "duration_s": round((timeline[-1]["start_ms"] + timeline[-1]["dur_ms"]) / 1000, 1),
            "scenes": [{"id": t["id"], "s": round(t["dur_ms"] / 1000, 1)} for t in timeline]}


def sfx_events(script: Script, data: dict) -> list[tuple[int, str]]:
    """Efeitos sincronizados com o que o template anima (mesmos instantes)."""
    ev: list[tuple[int, str]] = []
    for k, s in enumerate(data["scenes"]):
        t0 = round(s["start"] * 1000)
        if k == 0:
            ev.append((0, "whoosh"))
            if s["heading"]:
                ev.append((t0 + 250, "boom"))
        elif s["look"] or s["span"] or s["route"]:
            ev.append((max(0, t0 - 200), "whoosh"))
        for p in s["pins"]:
            ev.append((round(p["cue"] * 1000), "hit" if p.get("kind") == "battle" else "pop"))
        if s["route"]:
            ev.append((t0 + 250, "swish"))
        if s.get("tag"):
            ev.append((t0 + 1100, "pop"))
        if s.get("card"):
            ev.append((round(s["card_cue"] * 1000), "swish"))
        if s["counter"]:
            ev += [(t0 + 100, "boom"), (t0 + 150, "hit")]
        if s.get("outline") or s.get("fill"):
            ev.append((max(0, t0 - 600), "riser"))
            ev.append((t0 + 300, "boom"))
    return sorted(ev)


def produce_map(project: Project, script: Script, nar: dict, quality: str, workers: int, force: bool,
                preview: bool = False) -> dict:
    """Mapa vertical. `preview`: prévia leve (15 fps, draft) em previews/<slug>_previa.mp4; o final (30 fps) só
    depois do ok, em output/."""
    from studio import sfx
    from studio.brief import credits_text
    from studio.draft import _contact_sheet, _loudness, build_audio
    from studio.finish import WORKSPACE

    slug = project.slug
    narration = project.path("analysis", "narration.wav")
    template_hash = sha256_json({str(p.relative_to(TEMPLATES)): sha256_file(p) for d in (TEMPLATE, "shared")
                                 for p in sorted((TEMPLATES / d).rglob("*")) if p.is_file()})
    media = [sc.visual.geo.card for sc in script.scenes if sc.visual.geo.card] + ([script.music] if script.music else [])
    media += [ph.file for sc in script.scenes for ph in sc.visual.geo.photos]
    inputs = {project.rel(narration): file_hash(narration),
              "plan/script.json": file_hash(project.path("plan", "script.json")),
              **{rel: (sha256_file(WORKSPACE / rel) if (WORKSPACE / rel).exists() else "missing") for rel in media}}
    step, fps = ("preview", 15) if preview else ("produce", FPS)
    if preview:
        quality = "draft"
    folder, stem = ("previews", f"{slug}_previa") if preview else ("output", slug)
    params = {"template": TEMPLATE, "template_hash": template_hash, "quality": quality, "v": 1, "fps": fps,
              "code": sha256_file(Path(__file__)), "sfx": sha256_file(Path(sfx.__file__)) if script.sfx or script.guide_sfx else None}
    tools = {"ffmpeg": tool_version("ffmpeg"), "hyperframes": __import__("os").environ.get("HYPERFRAMES_VERSION", "?")}
    key = cache_key(inputs, params, tools)
    out = project.path(folder, f"{stem}.mp4")
    qc_path = project.path("qc_preview.json" if preview else "qc.json")
    if not force and step_is_fresh(project, step, key) and out.exists() and qc_path.exists():
        qc = json.loads(qc_path.read_text(encoding="utf-8"))
        return {"project": slug, "cached": True, "output": project.rel(out), "qc_ok": qc["ok"]}
    log = project.log_path(step)
    log.unlink(missing_ok=True)
    with record_step(project, step, key, inputs, params, tools) as ctx:
        t0 = time.monotonic()
        comp = prepare_composition(TEMPLATE, project.scratch(step, "composition"))
        data = map_data(project, script, nar["scenes"], nar["words"], comp)
        _write(comp, data)
        try:
            layout = layout_check(comp, log)
        except StudioError as exc:
            layout = [{"erro": str(exc)}]
        voice = narration
        sfx_info = None
        guide_evs = []
        if script.guide and script.guide_sfx:
            try:
                guide_evs = sfx.guide_events(comp, log, (W, H))
            except StudioError:
                guide_evs = []
        evs = sfx.merge(sfx_events(script, data) if script.sfx else [], guide_evs, script.sfx_db, script.guide_sfx_db)
        if evs:
            voice = project.scratch(step, "voice_sfx.wav")
            sfx_info = sfx.mix(narration, evs, script.sfx_db, voice, log)
        from types import SimpleNamespace

        swell = data["finale"][0]["s"] if data["finale"] else None
        mix = SimpleNamespace(audio_cleanup="off", music=script.music, music_db=script.music_db,
                              loudness_target_lufs=script.loudness_target_lufs, true_peak_dbtp=script.true_peak_dbtp,
                              music_swell_at=swell)
        audio = project.scratch(step, "audio.m4a")
        audio_info = build_audio(mix, voice, 0, nar["duration_ms"], audio, log)
        silent = project.scratch(step, "video.mp4")
        silent.unlink(missing_ok=True)
        t_render = hyperframes_render(comp, silent, log, quality, workers, fps=str(fps))
        run_ffmpeg(["-i", str(silent), "-i", str(audio), "-map", "0:v:0", "-map", "1:a:0", "-c:v", "copy",
                    "-c:a", "copy", "-shortest", "-movflags", "+faststart", str(out)], log)
        credits = project.path(folder, "creditos_previa.txt" if preview else "creditos.txt")
        extra = "\n".join([data["credit"], *data["media_credits"]])
        credits.write_text(credits_text(script) + "\n" + extra + "\n", encoding="utf-8")
        probe = ffprobe_json(out)
        v = next((s for s in probe["streams"] if s.get("codec_type") == "video"), {})
        got_ms = round(float(probe["format"]["duration"]) * 1000)
        loud = _loudness(out, log)
        checks = {
            "resolution_1080x1920": (int(v.get("width", 0)), int(v.get("height", 0))) == (W, H),
            "duration_matches_narration": abs(got_ms - nar["duration_ms"]) <= 200,
            "video_h264_yuv420p": v.get("codec_name") == "h264" and v.get("pix_fmt") == "yuv420p",
            "loudness_near_target": abs(loud["integrated_lufs"] - script.loudness_target_lufs) <= 1.5,
            "true_peak_ok": loud["true_peak_dbtp"] <= script.true_peak_dbtp + 0.5,
            "layout_ok": not layout,
        }
        contact = project.path(folder, f"{stem}_contact.png")
        _contact_sheet(out, contact, got_ms, log, project.scratch(step))
        qc = {"project": slug, "ok": all(checks.values()), "checks": checks, "duration_ms": got_ms,
              "loudness": loud, "audio": audio_info, "sfx": sfx_info, "layout_problems": layout, "render_seconds": round(t_render, 1),
              "total_seconds": round(time.monotonic() - t0, 1), "contact_sheet": project.rel(contact),
              "credits": project.rel(credits), "size_mb": round(out.stat().st_size / 1024**2, 2), "fps": fps}
        write_json(qc_path, qc)
        ctx["outputs"] = [project.rel(out), project.rel(credits), project.rel(contact)]
        ctx["notes"] = f"dur={got_ms / 1000:.1f}s render={t_render:.0f}s qc={'OK' if qc['ok'] else 'FALHOU'}"
    return {"project": slug, "cached": False, "output": project.rel(out), "qc_ok": qc["ok"],
            "failed_checks": [k for k, ok in checks.items() if not ok], "notes": ctx["notes"],
            "credits": project.rel(credits)}

