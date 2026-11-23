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
    w, s, e, n = region
    k = math.cos(math.radians((s + n) / 2))
    need = (e - w) * k * H / W
    if n - s >= need:
        return region
    lo, hi = (-80.0 if have_south else 0.5), 80.0
    pad = (need - (n - s)) / 2
    s2, n2 = s - pad, n + pad
    if s2 < lo:
        n2, s2 = min(hi, n2 + lo - s2), lo
    if n2 > hi:
        s2, n2 = max(lo, s2 - (n2 - hi)), hi
    return (w, round(s2, 3), e, round(n2, 3))


def basemap(project: Project, script: Script) -> tuple[Path, dict]:
    """Mapa base da região, com cache pelo recorte + código do geo.py + blocos usados."""
    from studio import geo

    south = any((geo.GEO_DIR / geo.tile_name(t)).exists() for t in ("A2", "B2", "C2", "D2"))
    region = tall_region(tuple(script.region), south)
    key = sha256_json({"region": list(region), "geo": sha256_file(Path(geo.__file__)), "v": 1})[:16]
    out = Path("/scratch/projects") / project.slug / "basemap" / key
    meta_p = out / "frame.json"
    if meta_p.exists():
        return out, json.loads(meta_p.read_text(encoding="utf-8"))
    shutil.rmtree(out.parent, ignore_errors=True)
    meta = geo.basemap(region, out)
    return out, meta


def map_data(project: Project, script: Script, timeline: list[dict], words: list[dict], comp: Path) -> dict:
    from studio import geo
    from studio.brief import _auto_credit, _media, item_cues

    bdir, meta = basemap(project, script)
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
        cues = item_cues(words, t["start_ms"], t["start_ms"] + t["dur_ms"], [p["label"] for p in pins]) if words else []
        for j, p in enumerate(pins):
            c = cues[j] if j < len(cues) and cues[j] is not None else s0 + 0.35 + 0.6 * j
            p["cue"] = round(max(s0, c - 0.15), 3)
        item = {"id": sc.id, "start": round(s0, 4), "dur": dur, "heading": sc.visual.heading, "note": sc.visual.text,
                "look": [px(r) for r in g.look], "span": (g.span_km / meta["km_per_px"]) if g.span_km else None,
                "follow": g.follow, "pins": pins, "route": [px(r) for r in g.route], "link": [px(r) for r in g.link],
                "tag": g.tag, "counter": g.counter, "counter_sub": g.counter_sub, "clear": g.clear,
                "date": g.date, "card_caption": g.card_caption, "token": g.token, "token_count": g.token_count,
                "weather": g.weather, "guide_action": g.guide_action, "guide_show": g.guide_show}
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
            item["card_cue"] = pin["cue"] + 0.25 if pin else round(s0 + min(1.2, dur * 0.3), 3)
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
            "words": [[round(w["start_ms"] / 1000, 3), round(w["end_ms"] / 1000, 3)] for w in words],
            "style": script.caption_style, "groups": groups, "outro": script.outro,
            "finale": finale_text(script.scenes[-1].narration),
            "mouth": mouth_envelope(project.path("analysis", "narration.wav")) if words else [],
            "map": {"w": meta["width"], "h": meta["height"], "low": meta["low_scale"], "kmpx": meta["km_per_px"]},
            "outlines": outlines, "scenes": scenes, "credit": geo.CREDIT,
            "media_credits": sorted({c for c in credits if c})}


def finale_text(narration: str, max_words: int = 9) -> str:
    """Última frase da narração (vira a legenda gigante do final); a palavra mais longa vai em *destaque*."""
    parts = [x.strip() for x in re.split(r"(?<=[.!?])\s+", narration.strip()) if x.strip()]
    words = (parts[-1] if parts else narration).split()
    if len(words) > max_words:
        words = ["…"] + words[-max_words:]
    k = max(range(len(words)), key=lambda i: len(re.sub(r"\W", "", words[i])))
    words[k] = f"*{words[k]}*"
    return " ".join(words)


def mouth_envelope(wav_path: Path, fps: int = 30) -> list[float]:
    """Abertura da boca do boneco por quadro: energia da narração (RMS), normalizada e suavizada."""
    import wave

    import numpy as np

    if not wav_path.exists():
        return []
    with wave.open(str(wav_path), "rb") as w:
        sr, ch, n = w.getframerate(), w.getnchannels(), w.getnframes()
        a = np.frombuffer(w.readframes(n), dtype=np.int16).astype(np.float32)
    if ch > 1:
        a = a.reshape(-1, ch).mean(axis=1)
    hop = sr // fps
    frames = len(a) // hop
    rms = np.sqrt((a[:frames * hop].reshape(frames, hop) ** 2).mean(axis=1) + 1e-9)
    ref = np.percentile(rms, 95) or 1.0
    v = np.clip((rms / ref - 0.08) / 0.8, 0, 1)
    v = np.convolve(v, np.ones(3) / 3, mode="same")
    return [round(float(x), 2) for x in v]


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
    index.write_text(index.read_text(encoding="utf-8").replace("__DURATION__", f"{data['duration']:.3f}"),
                     encoding="utf-8")
    (comp / "video-data.js").write_text("window.__VIDEO__ = " + json.dumps(data, ensure_ascii=False) + ";\n",
                                        encoding="utf-8")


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
    return {"project": project.slug, "storyboard": project.rel(out), "timing": timing,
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


def produce_map(project: Project, script: Script, nar: dict, quality: str, workers: int, force: bool) -> dict:
    from studio import sfx
    from studio.brief import credits_text
    from studio.draft import _contact_sheet, _loudness, build_audio
    from studio.finish import WORKSPACE

    slug = project.slug
    narration = project.path("analysis", "narration.wav")
    template_hash = sha256_json({str(p.relative_to(TEMPLATES)): sha256_file(p) for d in (TEMPLATE, "shared")
                                 for p in sorted((TEMPLATES / d).rglob("*")) if p.is_file()})
    media = [sc.visual.geo.card for sc in script.scenes if sc.visual.geo.card] + ([script.music] if script.music else [])
    inputs = {project.rel(narration): file_hash(narration),
              "plan/script.json": file_hash(project.path("plan", "script.json")),
              **{rel: (sha256_file(WORKSPACE / rel) if (WORKSPACE / rel).exists() else "missing") for rel in media}}
    params = {"template": TEMPLATE, "template_hash": template_hash, "quality": quality, "v": 1,
              "code": sha256_file(Path(__file__)), "sfx": sha256_file(Path(sfx.__file__)) if script.sfx else None}
    tools = {"ffmpeg": tool_version("ffmpeg"), "hyperframes": __import__("os").environ.get("HYPERFRAMES_VERSION", "?")}
    key = cache_key(inputs, params, tools)
    out = project.path("output", f"{slug}.mp4")
    if not force and step_is_fresh(project, "produce", key):
        qc = json.loads(project.path("qc.json").read_text(encoding="utf-8"))
        return {"project": slug, "cached": True, "output": project.rel(out), "qc_ok": qc["ok"]}
    log = project.log_path("produce")
    log.unlink(missing_ok=True)
    with record_step(project, "produce", key, inputs, params, tools) as ctx:
        t0 = time.monotonic()
        comp = prepare_composition(TEMPLATE, project.scratch("produce", "composition"))
        data = map_data(project, script, nar["scenes"], nar["words"], comp)
        _write(comp, data)
        voice = narration
        sfx_info = None
        if script.sfx:
            evs = sfx_events(script, data)
            if evs:
                voice = project.scratch("produce", "voice_sfx.wav")
                sfx_info = sfx.mix(narration, evs, script.sfx_db, voice, log)
        from types import SimpleNamespace

        last = nar["scenes"][-1]
        swell = (last.get("voice_at_ms", last["start_ms"]) + last.get("voice_ms", 0)) / 1000 + 0.1
        mix = SimpleNamespace(audio_cleanup="off", music=script.music, music_db=script.music_db,
                              loudness_target_lufs=script.loudness_target_lufs, true_peak_dbtp=script.true_peak_dbtp,
                              music_swell_at=swell)
        audio = project.scratch("produce", "audio.m4a")
        audio_info = build_audio(mix, voice, 0, nar["duration_ms"], audio, log)
        silent = project.scratch("produce", "video.mp4")
        silent.unlink(missing_ok=True)
        t_render = hyperframes_render(comp, silent, log, quality, workers, fps=str(FPS))
        run_ffmpeg(["-i", str(silent), "-i", str(audio), "-map", "0:v:0", "-map", "1:a:0", "-c:v", "copy",
                    "-c:a", "copy", "-shortest", "-movflags", "+faststart", str(out)], log)
        credits = project.path("output", "creditos.txt")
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
        }
        contact = project.path("output", f"{slug}_contact.png")
        _contact_sheet(out, contact, got_ms, log, project.scratch("produce"))
        qc = {"project": slug, "ok": all(checks.values()), "checks": checks, "duration_ms": got_ms,
              "loudness": loud, "audio": audio_info, "sfx": sfx_info, "render_seconds": round(t_render, 1),
              "total_seconds": round(time.monotonic() - t0, 1), "contact_sheet": project.rel(contact),
              "credits": project.rel(credits), "size_mb": round(out.stat().st_size / 1024**2, 2)}
        write_json(project.path("qc.json"), qc)
        ctx["outputs"] = [project.rel(out), project.rel(credits), project.rel(contact)]
        ctx["notes"] = f"dur={got_ms / 1000:.1f}s render={t_render:.0f}s qc={'OK' if qc['ok'] else 'FALHOU'}"
    return {"project": slug, "cached": False, "output": project.rel(out), "qc_ok": qc["ok"],
            "failed_checks": [k for k, ok in checks.items() if not ok], "notes": ctx["notes"],
            "credits": project.rel(credits)}

