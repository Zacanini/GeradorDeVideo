"""Formato map (ADR-042): short vertical com câmera voando sobre mapa de satélite (template map-v1).

O roteiro (`format: "map"`) declara `region` (recorte do mapa base), `places` (lugares com lat/lon) e cenas `geo`
(câmera, alfinetes, rota, link + etiqueta, cartão com imagem, número grande, contornos). Tudo é convertido para
pixels do mapa base aqui; o template só interpola câmera e desenha (determinístico por tempo).
"""

from __future__ import annotations

import functools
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


def template_for(script: Script) -> str:
    """map-v2 (globo + região) é o padrão; map-v1 só quando o roteiro pede `map_engine: v1` (vídeos antigos)."""
    return TEMPLATE if getattr(script, "map_engine", "v2") == "v1" else "map-v2"
W, H = 1080, 1920
FPS = 30
SCENE_EDGE_MS = 250   # palavra que termina até isto antes do corte da cena já é da cena seguinte (Whisper adianta o início)


def check(script: Script) -> None:
    if not script.region:
        raise StudioError("format map: informe `region` [oeste, sul, leste, norte]")
    w, s, e, n = script.region
    bad = [sc.id for sc in script.scenes if sc.visual.kind != "geo"]
    if bad:
        raise StudioError(f"format map: todas as cenas são `geo` (fora do padrão: {', '.join(bad)})")
    for name, p in script.places.items():   # v2: a Terra inteira tem textura (fora da região, a do mundo)
        if script.map_engine != "v2" and not (w <= p.lon <= e and s <= p.lat <= n):
            raise StudioError(f"lugar '{name}' fora de `region`")
    for sc in script.scenes:
        g = sc.visual.geo
        for ref in [*g.look, *g.pins, *g.route, *g.link, *([g.card_at] if g.card_at else []),
                    *[r for ar in g.arrows for r in ar], *[m.place for m in g.markers],
                    *([g.spread.place] + ([g.spread.toward] if g.spread.toward else []) if g.spread else []),
                    *([g.swarm.place] if g.swarm else [])]:
            if not ref.startswith("@") and ref not in script.places:
                raise StudioError(f"cena {sc.id}: lugar '{ref}' não está em `places`")
        if script.map_engine != "v2":
            used = [f for f in V2_ONLY if getattr(g, f)]
            if used:
                raise StudioError(f"cena {sc.id}: {', '.join(used)} só existe(m) no mapa novo; use `map_engine: \"v2\"`")
        if g.focus and not (g.fill or g.states):
            raise StudioError(f"cena {sc.id}: `focus` precisa de `fill` ou `states` na mesma cena")
        if g.fill_flag and not (g.fill or g.states):
            raise StudioError(f"cena {sc.id}: `fill_flag` precisa de `fill` ou `states` na mesma cena")


# campos de GeoStep que só o template map-v2 desenha
V2_ONLY = ("arrows", "fill_flag", "fill_cascade", "focus", "markers", "podium", "spread", "swarm", "token_image",
           "token_halo", "zones")


def _latlon(script: Script, ref: str) -> tuple[float, float]:
    if ref.startswith("@"):
        try:
            lat, lon = (float(x) for x in ref[1:].split(","))
        except ValueError as exc:
            raise StudioError(f"ponto inválido '{ref}' (use @lat,lon)") from exc
        return lat, lon
    p = script.places[ref]
    return p.lat, p.lon


def _km(a: tuple[float, float], b: tuple[float, float]) -> float:
    """Distância de círculo máximo em km entre (lat, lon)."""
    la1, lo1, la2, lo2 = map(math.radians, (*a, *b))
    h = math.sin((la2 - la1) / 2) ** 2 + math.cos(la1) * math.cos(la2) * math.sin((lo2 - lo1) / 2) ** 2
    return 2 * 6371.0 * math.asin(math.sqrt(h))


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


def _is_v2(comp: Path) -> bool:
    """A composição foi montada com o template map-v2? (cena geo embutida em wide/vertical segue no map-v1)."""
    index = comp / "index.html"
    return index.exists() and "map-v2" in index.read_text(encoding="utf-8")[:400]


def map_data(project: Project, script: Script, timeline: list[dict], words: list[dict], comp: Path,
             size: tuple[int, int] = (W, H), max_side: int = 14000) -> dict:
    from studio import geo
    from studio.brief import _auto_credit, _media, cta_box, item_cues, word_cue

    bdir, meta = basemap(project, script, size, max_side)
    (comp / "assets").mkdir(exist_ok=True)
    levels = []
    if _is_v2(comp):
        gdir = bdir.parent / f"globe-v{geo.GLOBE_VERSION}-{bdir.name}"
        for L in geo.globe_textures(tuple(meta["bbox"]), gdir):
            shutil.copy2(gdir / L["file"], comp / "assets" / L["file"])
            levels.append({"id": "tex_" + L["file"].split(".")[0], "src": "assets/" + L["file"],
                           "lonW": L["lonW"], "latN": L["latN"], "ppd": L["ppd"]})
    else:
        for f in ("map_full.jpg", "map_low.jpg"):
            shutil.copy2(bdir / f, comp / "assets" / f)
    frame = geo.Frame(tuple(meta["bbox"]), meta["scale"])
    v2 = _is_v2(comp)
    shapes: dict[str, list[dict]] = {}   # map-v2: polígonos vetoriais em lon/lat (bordas lisas, nomes)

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
    flags: dict[str, str] = {}      # map-v2: nome do território -> bandeira (assets da composição)
    faltas: list[str] = []          # bandeiras que não deu para baixar (o território usa a cor)
    parecidas: list[str] = []       # cenas em que bandeiras iguais viraram cores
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
            if gc is None:   # palavra curta ("paz", "eu"): item_cues só olha palavras de 4+ letras
                gc = word_cue(words, t["start_ms"], t["start_ms"] + t["dur_ms"], g.guide_at)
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
        if g.states:
            k = f"states:{g.states_country}:{'|'.join(g.states)}"
            names = None if g.states == ["*"] else g.states          # "*" = todos os estados do país
            if v2 and k not in shapes:
                shapes[k] = geo.vector_shapes("states", names, country=g.states_country)
            elif not v2 and k not in outlines:
                outlines[k] = [d for paths in geo.states(g.states_country, frame, names).values() for d in paths]
            item["states"] = k
        item.update(fill_color=g.fill_color, fill_style=g.fill_style, fill_anim=g.fill_anim, fill_labels=g.fill_labels)
        if g.arrows:
            item["arrows"] = [[px(a), px(b)] for a, b in g.arrows]
            item["arrow_color"] = g.arrow_color
            cue = word_cue(words, t["start_ms"], t["start_ms"] + t["dur_ms"], g.arrow_at) if g.arrow_at and words else None
            item["arrow_t"] = round(cue if cue is not None else s0 + 0.5, 3)
        if "{km}" in g.tag:
            refs = g.link if len(g.link) == 2 else g.route
            if len(refs) >= 2:
                pts = [_latlon(script, r) for r in refs]
                dist = sum(_km(a, b) for a, b in zip(pts, pts[1:]))
                item["tag"] = g.tag.replace("{km}", f"{round(dist, -1):,.0f} km".replace(",", "."))
        for kind, names in (("outline", g.outline), ("fill", g.fill)):
            if not names:
                continue
            shp = "marine" if (kind == "outline" and g.outline_kind == "sea") else "countries"
            k = f"{shp}:{'|'.join(names)}"
            if v2 and kind == "fill":
                if k not in shapes:
                    shapes[k] = geo.vector_shapes(shp, names)
            elif k not in outlines:
                outlines[k] = geo.outline(shp, names, frame)
            item[kind] = k
        if v2:
            _v2_extras(project, script, g, item, t, words, shapes, comp, px, credits, flags, faltas, parecidas)
        scenes.append(item)
    # território igual na cena seguinte continua no lugar (sem sair e entrar de novo a cada cena)
    for a, b in zip(scenes, scenes[1:]):
        for key in ("fill", "states"):
            if a.get(key) and a.get(key) == b.get(key):
                a[f"{key}_keep_out"] = b[f"{key}_keep_in"] = True
                if a.get("focus") and b.get("focus"):   # foco seguido de foco: o resto continua apagado no voo
                    b["focus_carry"] = True
    borders = []
    for iso in getattr(script, "map_borders", []) or []:
        k = f"borders:{iso}"
        if v2:
            shapes[k] = geo.vector_shapes("states", None, country=iso, tol=0.02)
        else:
            outlines[k] = [d for paths in geo.states(iso, frame).values() for d in paths]
        borders.append(k)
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
            "cta_box": cta_box(script, timeline, words),
            **speech_data(project, script, timeline, words),
            "map": {"w": meta["width"], "h": meta["height"], "low": meta["low_scale"], "kmpx": meta["km_per_px"],
                    "max_zoom": script.map_max_zoom, "bbox": list(meta["bbox"]), "scale": frame.scale, "k": frame.k,
                    "levels": levels},
            "outlines": outlines, "shapes": shapes, "borders": borders, "scenes": scenes, "credit": geo.CREDIT,
            "flags": flags, "flag_missing": faltas, "flag_similar": parecidas, "motion_blur": script.map_motion_blur,
            "media_credits": sorted({c for c in credits if c})}


def _is_cutout(path: Path) -> bool:
    """PNG com fundo transparente (recorte): anda solto no mapa; foto comum vira figurinha redonda."""
    import cv2

    img = cv2.imread(str(path), cv2.IMREAD_UNCHANGED)
    if img is None or img.ndim < 3 or img.shape[2] < 4:
        return False
    a = img[:, :, 3]
    h, w = a.shape
    return int(a[0, 0]) + int(a[0, w - 1]) + int(a[h - 1, 0]) + int(a[h - 1, w - 1]) < 80


def _v2_extras(project: Project, script: Script, g, item: dict, t: dict, words: list[dict], shapes: dict,
               comp: Path, px, credits: list, flags: dict, faltas: list,
               parecidas: list) -> None:
    """Campos do mapa novo numa cena: bandeiras, cascata, foco, setas tracejadas, marcadores, pódio, mancha,
    clones e recorte na rota. Tempos em s absolutos, ancorados na palavra falada quando houver."""
    from studio import flags as flagmod
    from studio.brief import _auto_credit, _media, word_cue
    from studio.finish import licensed_file
    from studio.geo import _norm as norm

    a_ms, b_ms = t["start_ms"], t["start_ms"] + t["dur_ms"]
    s0 = a_ms / 1000

    def cue(word: str, default: float) -> float:
        c = word_cue(words, a_ms, b_ms, word) if word and words else None
        return round(c if c is not None else default, 3)

    def media(rel: str) -> dict:
        credits.append(_auto_credit(rel))
        return {"src": _media(project, rel, comp), "cutout": _is_cutout(licensed_file(rel))}

    def place_said(ref: str) -> float | None:
        p = script.places.get(ref)
        lab = (p.label if p and p.label else ref) if p else ""
        return word_cue(words, a_ms, b_ms, lab) if lab and words else None

    item["arrow_style"] = g.arrow_style
    item["fill_flag"] = g.fill_flag
    keys = [k for k in (item.get("fill"), item.get("states")) if k and k in shapes]
    terr = [sh for k in keys for sh in shapes[k]]
    base = cue(g.fill_at, s0 + 0.2) if g.fill_at else s0 + 0.2
    if g.fill_at and terr and not g.fill_cascade:   # todos juntos, na palavra
        item["shape_t"] = {sh["name"]: base for sh in terr}
    # cascata: cada território quando o nome é falado; os não falados em sequência rápida, na ordem do roteiro
    if g.fill_cascade and terr:
        order = [norm(n) for n in (*g.fill, *g.states)]
        rank = lambda sh: min([order.index(x) for x in (norm(sh["name"]), norm(sh["label"])) if x in order] or [99])
        seq, cues = 0, {}
        for sh in sorted(terr, key=lambda sh: (rank(sh), -sh["c"][1])):   # não citados: de norte a sul
            c = None
            if words:
                for nm in dict.fromkeys((sh["label"], sh["name"])):
                    c = word_cue(words, a_ms, b_ms, nm)
                    if c is not None:
                        break
            if c is None:
                c = base + min(0.18, 2.4 / len(terr)) * seq   # muitos (27 estados): a onda toda em ~2,5 s
                seq += 1
            cues[sh["name"]] = round(max(s0, c - 0.1), 3)
        item["shape_t"] = cues
    if g.focus and terr:
        want = {norm(f) for f in g.focus}
        item["focus"] = [sh["name"] for sh in terr if norm(sh["name"]) in want or norm(sh["label"]) in want]
        if not item["focus"]:
            raise StudioError(f"`focus` {g.focus}: nenhum desses está em fill/states da cena")
        item["focus_t"] = cue(g.focus_at, s0 + 1.0)
    if g.fill_flag and terr:
        got, miss = flagmod.ensure(project, terr, getattr(script, "flag_files", None))
        for name, rel in got.items():
            if name not in flags:
                flags[name] = _media(project, rel, comp)
                credits.append(_auto_credit(rel))
        faltas += [m for m in miss if m not in faltas]
        # bandeiras que se confundem (Colômbia, Equador, Venezuela): numa cena que distingue poucos territórios,
        # cada um ganha uma cor própria no lugar da bandeira. Em visão geral (9+) a bandeira é só decoração.
        groups = flagmod.similar_groups({n: licensed_file(r) for n, r in got.items()}) if len(terr) <= 8 else []
        if groups:
            item["flag_off"] = True
            pal = [c for c in ("amarelo", "vermelho", "azul", "verde", "laranja", "roxo") if c != (g.fill_color or "amarelo")]
            item["shape_color"] = {sh["name"]: (pal[n % len(pal)] if n else (g.fill_color or "amarelo")) for n, sh in enumerate(terr)}
            parecidas.append(f"cena {item['id']}: bandeiras parecidas ({', '.join(' = '.join(x) for x in groups)}); "
                             "usei uma cor por território")
    if g.markers:
        out = []
        for n, m in enumerate(g.markers):
            said = place_said(m.place)
            t0 = cue(m.at, said if said is not None else s0 + 0.5 + 0.5 * n)
            mk = {"xy": px(m.place), "icon": m.icon, "value": m.value, "t": t0, "crown": m.crown,
                  "mystery": m.mystery, "halo": m.halo,
                  "reveal_t": cue(m.reveal_at, t0 + 1.5) if m.mystery else None,
                  "cross_t": cue(m.cross_at, -1) if m.cross_at else None}
            if m.image:
                mk.update(media(m.image))
            out.append(mk)
        item["markers"] = out
    if g.podium:
        item["podium"] = []
        for n, e in enumerate(sorted(g.podium, key=lambda e: -e.rank)):   # 3º, 2º, 1º: suspense até o 1º
            # `at` não achado na fala (ex.: o Whisper escreveu "44"): no fim da cena, para não estragar o suspense
            late = s0 + t["dur_ms"] / 1000 - 1.2
            pe = {"rank": e.rank, "label": e.label, "value": e.value, "t": cue(e.at, late if e.at else s0 + 0.4 + 0.6 * n)}
            if e.image:
                pe.update(media(e.image))
            item["podium"].append(pe)
    if g.spread:
        sp = g.spread
        lat, lon = _latlon(script, sp.place)
        item["spread"] = {"lon": lon, "lat": lat, "km": sp.km, "label": sp.label, "color": sp.color or "vermelho",
                          "t": cue(sp.at, s0 + 0.3), "grow": sp.grow_s,
                          "toward": list(reversed(_latlon(script, sp.toward))) if sp.toward else None}
    if g.swarm:
        sw = g.swarm
        lat, lon = _latlon(script, sw.place)
        d = {"lon": lon, "lat": lat, "n": sw.n, "km": sw.km, "emoji": sw.emoji or "🐾", "halo": sw.halo,
             "t": cue(sw.at, s0 + 0.4)}
        if sw.image:
            d.update(media(sw.image))
        item["swarm"] = d
    if g.token_image:
        item["token_media"] = media(g.token_image)
    item["token_halo"] = g.token_halo
    if g.zones:
        _zones(project, g, item, s0, cue, comp, px, credits, flags)


def _zones(project: Project, g, item: dict, s0: float, cue, comp: Path, px, credits: list, flags: dict) -> None:
    """Zonas livres (fronteira de época, área disputada): peça como os territórios, entrada na palavra `at`, X em
    `cross_at`. Cena só com zonas (sem look/pins/rota) enquadra as zonas."""
    from studio.brief import _auto_credit, _media
    from studio.geo import _ring_area_centroid

    out = []
    for n, z in enumerate(g.zones):
        ring = [[round(lon, 4), round(lat, 4)] for lon, lat in z.coords]
        _, cx, cy = _ring_area_centroid([tuple(q) for q in ring])
        zd = {"name": z.name, "label": "" if z.label in ("", "-") else z.label.upper(), "rings": [ring],
              "c": [round(cx, 4), round(cy, 4)], "color": z.color or g.fill_color or "amarelo", "style": z.style,
              "t": cue(z.at, s0 + 0.4 + 0.5 * n), "cross_t": cue(z.cross_at, -1) if z.cross_at else None, "flag": None}
        if z.flag:
            key = "zona:" + z.name
            flags[key] = _media(project, z.flag, comp)
            credits.append(_auto_credit(z.flag))
            zd["flag"] = key
        out.append(zd)
    item["zones"] = out
    if not (item["look"] or item["pins"] or item["route"] or item["link"]):
        pts = [q for z in out for q in z["rings"][0]]
        lons, lats = [q[0] for q in pts], [q[1] for q in pts]
        item["look"] = [px(f"@{la},{lo}") for lo, la in ((min(lons), min(lats)), (max(lons), max(lats)))]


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
    if sent:   # conta pelas LETRAS da frase: o Whisper junta ("por que" -> "porque") ou separa palavras
        alvo, got, k = len(re.sub(r"\W", "", sent[-1])), 0, 0
        while k < len(words) and got < alvo:
            k += 1
            got += len(re.sub(r"\W", "", words[-k]["text"]))
        n = min(k, max_words)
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

    from studio.retention import retention_data

    return {**tr, "moods": [[round(t["start_ms"] / 1000, 3), sc.mood] for sc, t in zip(script.scenes, timeline)],
            "persona": persona(script),
            "retention": retention_data(script, timeline, words)}   # papéis de retenção (shared/retention.js)


def script_spelling(script: Script, timeline: list[dict], words: list[dict]) -> list[dict]:
    """Legenda com a grafia do roteiro: alinha as palavras do Whisper às do texto narrado (mesma cena, em ordem).

    O Whisper erra nomes próprios ("Galha" por "Gália"); os tempos vêm dele, o texto vem do roteiro."""
    import difflib

    import bisect

    from studio.brief import _norm

    starts = [t["start_ms"] for t in timeline]
    owner: dict[int, list[dict]] = {}
    for w in words:   # o Whisper puxa o início da 1ª palavra da cena para o silêncio anterior: decide pelo fim
        i = max(0, bisect.bisect_right(starts, w["end_ms"] + SCENE_EDGE_MS) - 1)
        owner.setdefault(i, []).append(w)
    out = []
    for i, (sc, t) in enumerate(zip(script.scenes, timeline)):
        a = t["start_ms"]   # a fala da cena só começa na cena (cada trecho de voz é emendado no início dela)
        heard = [dict(w, start_ms=max(w["start_ms"], a), end_ms=max(w["end_ms"], max(w["start_ms"], a) + 120))
                 for w in owner.get(i, [])]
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
        ops = sm.get_opcodes()
        for op in {id(o): o for o in (ops[:1] + ops[-1:])}.values():   # sobra nas pontas que o roteiro não tem:
            if op[0] == "delete":                                      # alucinação do Whisper no silêncio
                for k in range(op[1], op[2]):                          # ("Obrigado.", "Legendas...")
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
    refs = [*g.look, *g.pins, *g.route, *g.link, *([g.card_at] if g.card_at else []),
            *[r for ar in g.arrows for r in ar], *[m.place for m in g.markers], *[ph.place for ph in g.photos]]
    pts = [_latlon(script, r) for r in refs] + [(lat, lon) for z in g.zones for lon, lat in z.coords]
    if not pts:
        raise StudioError("cena geo sem lugares (look/pins/route/zones) para enquadrar")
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
    comp = prepare_composition(template_for(script), project.scratch("clips", sc.id))
    data = map_data(project, sub, tl, lw, comp, size, max_side=3 * max(size))
    data.update({"module": True, "canvas": list(size), "groups": [], "finale": [], "guide": False, "outro": "",
                 "mouth": [], "mouth_w": [], "selo": None, "cta_box": None, "retention": None})  # o selo é do vídeo hospedeiro, não do mapa embutido
    if _is_v2(comp):
        data["host_zones"] = host_zones(script, size)
        data["prev_view"] = _prev_view(script, i, data)
    return sub, comp, data


def host_zones(script: Script, size: tuple[int, int]) -> list[dict]:
    """Áreas que o vídeo HOSPEDEIRO ocupa por cima do mapa (legenda, boneco): fotos, cartões e nomes desviam delas
    e a checagem de layout acusa o que cair em cima. Só no 16:9 (documentary-v1)."""
    if size[0] <= size[1]:
        return []
    out = []
    if script.caption_style != "none":
        out.append({"name": "legenda do vídeo", "b": [250, 885, 1670, 1030]})
    if script.guide:
        out.append({"name": "boneco do vídeo", "b": [0, 650, 270, 1080]})
    return out


def _prev_view(script: Script, i: int, data: dict) -> dict | None:
    """O clipe começa no enquadramento final do ÚLTIMO mapa mostrado (plano contínuo, mesmo com fotos/cartões no
    meio); só a 1ª cena geo do vídeo abre no globo."""
    from studio import geo

    prev = [j for j in range(i) if script.scenes[j].visual.kind == "geo"]
    if not prev:
        return None
    g = script.scenes[prev[-1]].visual.geo
    m = data["map"]
    frame = geo.Frame(tuple(m["bbox"]), m["scale"])

    def px(ref: str) -> list[float]:
        lat, lon = _latlon(script, ref)
        x, y = frame.xy(lon, lat)
        return [round(x, 1), round(y, 1)]

    look = [px(r) for r in g.look]
    if not (look or g.pins or g.route or g.link) and g.zones:
        pts = [(lat, lon) for z in g.zones for lon, lat in z.coords]
        look = [px(f"@{min(p[0] for p in pts)},{min(p[1] for p in pts)}"),
                px(f"@{max(p[0] for p in pts)},{max(p[1] for p in pts)}")]
    return {"look": look, "span": (g.span_km / m["kmpx"]) if g.span_km else None, "follow": g.follow,
            "route": [px(r) for r in g.route], "pins": [px(r) for r in g.pins], "link": [px(r) for r in g.link],
            "markers": [px(m.place) for m in g.markers]}


def geo_guide_beats(sc, t: dict, words: list[dict]) -> list[dict]:
    """`guide_action`/`guide_at` de uma cena geo embutida viram ação do boneco do HOSPEDEIRO (ADR 046), no formato
    de `stageform.resolve_beats` (tempo absoluto). Sem ação pedida, ele aponta para o mapa quando a cena entra."""
    from studio.brief import item_cues, word_cue

    if sc.visual.kind != "geo" or sc.guide:
        return []
    g = sc.visual.geo
    a_ms, b_ms = t["start_ms"], t["start_ms"] + t["dur_ms"]
    s0 = a_ms / 1000
    beat = {"prop": None, "place": None, "spot": "", "sound": None}
    if not g.guide_action:
        return [{**beat, "t": round(s0 + 0.6, 3), "act": "point", "hold": 1.3, "show": None,
                 "to": [1150, 430], "point_to": "show"}]
    at = None
    if g.guide_at and words:
        at = item_cues(words, a_ms, b_ms, [g.guide_at])[0]
        if at is None:
            at = word_cue(words, a_ms, b_ms, g.guide_at)
    t0 = (at - 0.2) if at is not None else s0 + 0.3
    act = g.guide_action
    return [{**beat, "t": round(max(0.0, t0), 3), "act": act, "hold": 1.6, "show": g.guide_show or None,
             "to": [1150, 430] if act == "point" or g.guide_show else None,
             "point_to": "show" if act == "point" else ""}]


def geo_clip(project: Project, script: Script, i: int, t: dict, words: list[dict], size: tuple[int, int],
             quality: str, fps: int, workers: int, log: Path, info: dict | None = None) -> tuple[Path, list[tuple[int, str]]]:
    """Renderiza a cena geo como clipe e devolve o arquivo e os efeitos locais em ms (`info["data"]`: dados do mapa,
    para os alertas do storyboard)."""
    sub, comp, data = _geo_composition(project, script, i, t, words, size)
    if info is not None:
        info["data"] = data
    sc = script.scenes[i]
    template_hash = sha256_json({str(p.relative_to(TEMPLATES)): sha256_file(p) for d in (template_for(script), "shared")
                                 for p in sorted((TEMPLATES / d).rglob("*")) if p.is_file()})
    # tudo que a composição lê de assets/ (mapa base ou texturas do globo, cartão, fotos, bandeiras, recortes)
    assets = {str(p.relative_to(comp)): sha256_file(p) for p in sorted((comp / "assets").rglob("*")) if p.is_file()}
    key = sha256_json({"data": data, "t": template_hash, "q": quality, "fps": fps, "code": sha256_file(Path(__file__)),
                       "assets": assets})[:16]
    out = project.scratch("clips") / f"{sc.id}_{key}.mp4"
    evs = sfx_events(sub, data)
    if not out.exists():
        _write(comp, data)
        tmp = project.scratch("clips") / f"{sc.id}_tmp.mp4"
        tmp.unlink(missing_ok=True)
        took = hyperframes_render(comp, tmp, log, quality, workers, fps=str(fps))
        if info is not None:
            info["render_s"] = round(took, 1)
        with log.open("a", encoding="utf-8") as fh:
            fh.write(f"[geo] cena {sc.id}: {t['dur_ms'] / 1000:.1f}s de mapa em {took:.0f}s "
                     f"({took / max(0.1, t['dur_ms'] / 1000):.1f} s/s, {size[0]}x{size[1]})\n")
        for old in project.scratch("clips").glob(f"{sc.id}_*.mp4"):
            if old != tmp:
                old.unlink()
        shutil.move(tmp, out)
    return out, evs


CLIP_QUALITY, CLIP_FPS = "standard", 30   # um cache para prévia e final


def _geo_snapshot(project: Project, script: Script, i: int, t: dict, words: list[dict], size: tuple[int, int],
                  out: Path, log: Path | None = None) -> tuple[dict, list[dict]]:
    """Quadro parado da cena geo (storyboard) + checagem de layout do mapa (só map-v2, com `log`)."""
    from studio.brief import SEEK_JS
    from studio.finish import _chrome

    _, comp, data = _geo_composition(project, script, i, t, words, size)
    _write(comp, data)
    v2 = _is_v2(comp)
    problems = layout_check(comp, log, size) if v2 and log is not None else []
    index = comp / "index.html"
    index.write_text(index.read_text(encoding="utf-8").replace("</body>", SEEK_JS + "</body>"), encoding="utf-8")
    scene = data["scenes"][0]
    at = min(scene["dur"] - 0.15, max(scene["dur"] * 0.7, scene.get("card_cue", 0) + 0.35))
    w, h = size
    proc = subprocess.run([_chrome(), "--headless", "--no-sandbox", "--disable-gpu", "--allow-file-access-from-files", "--hide-scrollbars",
                           f"--window-size={w},{h}", f"--virtual-time-budget={6000 if v2 else 3000}", f"--screenshot={out}",
                           index.as_uri() + f"#t={max(0.0, at):.3f}"], capture_output=True, timeout=180)
    if proc.returncode or not out.is_file():
        raise StudioError(f"storyboard: não foi possível capturar o mapa da cena {scene['id']}")
    return data, problems


def _report_geo(report: dict, sc, t: dict, data: dict, problems: list[dict]) -> None:
    """Alertas do mapa embutido (mesmas regras do formato map), com tempos ABSOLUTOS do vídeo hospedeiro."""
    s0 = t["start_ms"] / 1000
    for gap in idle_gaps(data):
        report.setdefault("mapa_parado", []).append(
            {"cena": sc.id, "inicio": round(s0 + gap["inicio"], 1), "fim": round(s0 + gap["fim"], 1), "s": gap["s"]})
    for k_in, k_out in (("flag_missing", "bandeiras_faltando"), ("flag_similar", "bandeiras_parecidas")):
        for x in data.get(k_in) or []:
            if x not in report.setdefault(k_out, []):
                report[k_out].append(x)
    for p in problems:
        report.setdefault("layout", []).append({**p, "cena": sc.id, "t": round(s0 + p.get("t", 0), 2), "mapa": True})


def embed_geo(project: Project, script: Script, indices: list[int], timeline: list[dict], words: list[dict],
              comp: Path, t_shift: float, size: tuple[int, int], workers: int, log: Path,
              still: bool = False, report: dict | None = None) -> tuple[list[str], list[tuple[int, str]]]:
    """Põe as cenas geo (de `indices`) dentro da composição hospedeira como clipes de vídeo (ou um quadro parado,
    no storyboard). Devolve (nomes dos clipes, para o cache do segmento) e os efeitos do mapa em ms absolutos.
    `report`: recebe os alertas do mapa (mapa_parado, bandeiras, layout no storyboard, tempo de render)."""
    by_id = {t["id"]: t for t in timeline}
    tags, names, evs = [], [], []
    (comp / "assets" / "clips").mkdir(parents=True, exist_ok=True)
    for n, i in enumerate(k for k in indices if script.scenes[k].visual.kind == "geo"):
        sc = script.scenes[i]
        t = by_id[sc.id]
        start, dur = t["start_ms"] / 1000 - t_shift, t["dur_ms"] / 1000
        if still:
            png = comp / "assets" / "clips" / f"{sc.id}.png"
            data, probs = _geo_snapshot(project, script, i, t, words, size, png, log if report is not None else None)
            if report is not None:
                _report_geo(report, sc, t, data, probs)
            tags.append(f'<img id="geo-{sc.id}" class="clip geoclip" src="assets/clips/{sc.id}.png" alt="" data-start="{start:.4f}" '
                        f'data-duration="{dur:.4f}" data-track-index="{30 + n}" />')
        else:
            info: dict = {}
            clip, ev = geo_clip(project, script, i, t, words, size, CLIP_QUALITY, CLIP_FPS, workers, log, info)
            if report is not None and info.get("data"):
                _report_geo(report, sc, t, info["data"], [])
                if "render_s" in info:
                    report.setdefault("render", []).append({"cena": sc.id, "s_video": dur, "s_render": info["render_s"]})
            names.append(clip.name)
            evs += [(t["start_ms"] + ms, name) for ms, name in ev]
            shutil.copy2(clip, comp / "assets" / "clips" / f"{sc.id}.mp4")
            # vizinha também geo (mesmo segmento): troca seca, plano contínuo (o template não funde pelo escuro)
            geo_at = lambda k: 0 <= k < len(script.scenes) and k in indices and script.scenes[k].visual.kind == "geo"
            near = (' data-prev-geo="1"' if geo_at(i - 1) else "") + (' data-next-geo="1"' if geo_at(i + 1) else "")
            tags.append(f'<video id="geo-{sc.id}" class="clip geoclip" src="assets/clips/{sc.id}.mp4" muted playsinline '
                        f'data-start="{start:.4f}" data-duration="{dur:.4f}" data-track-index="{30 + n}"{near}></video>')
    index = comp / "index.html"
    index.write_text(index.read_text(encoding="utf-8").replace("<!--__CLIPS__-->", "\n".join(tags)), encoding="utf-8")
    return names, evs


LAYOUT_JS = r"""
<script>
(function () {
  const V = window.__VIDEO__, probs = [], seen = {};
  const CW = (V.canvas || [1080, 1920])[0], CH = (V.canvas || [1080, 1920])[1];
  const area = (b) => Math.max(0, b[2] - b[0]) * Math.max(0, b[3] - b[1]);
  const inter = (a, b) => Math.max(0, Math.min(a[2], b[2]) - Math.max(a[0], b[0])) * Math.max(0, Math.min(a[3], b[3]) - Math.max(a[1], b[1]));
  const skip = (a, b) => (a.id && a.id === b.id) || window.__layoutAllowOverlap?.(a.name, b.name)
                         || (a.marker && b.marker) || (a.marker && b.name === "rótulo " + a.marker) || (b.marker && a.name === "rótulo " + b.marker)
                         || (a.host && b.host)
                         || ((a.name === "fechamento" || b.name === "fechamento") && (a.name === "boneco" || b.name === "boneco"));
  V.scenes.forEach((s) => {
    const ts = window.__layoutTimes ? window.__layoutTimes(s) : [s.start + s.dur * 0.55, s.start + s.dur - 0.3];
    if (!window.__layoutTimes && s.card) ts.push(s.card_cue + 0.6);
    ts.forEach((t) => {
      const bx = window.__layout(t, s);
      bx.forEach((a, i) => {
        if (!a.marker && !a.host && (a.b[0] < -2 || a.b[1] < -2 || a.b[2] > CW + 2 || a.b[3] > CH + 2)) {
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


def layout_check(comp: Path, log: Path, size: tuple[int, int] = (W, H)) -> list[dict]:
    """Abre a composição no Chrome, percorre cada cena e lista sobreposições e elementos fora do quadro."""
    import html as _html

    from studio.finish import _chrome

    probe = comp / "_layout.html"
    probe.write_text((comp / "index.html").read_text(encoding="utf-8").replace("</body>", LAYOUT_JS + "</body>"),
                     encoding="utf-8")
    cmd = [_chrome(), "--headless", "--no-sandbox", "--disable-gpu", "--allow-file-access-from-files", "--hide-scrollbars",
           f"--window-size={size[0]},{size[1]}", "--virtual-time-budget=8000", "--dump-dom", probe.as_uri()]
    proc = subprocess.run(cmd, capture_output=True, text=True, timeout=300, check=False)
    probe.unlink(missing_ok=True)
    m = re.search(r'<pre id="__layout">(.*?)</pre>', proc.stdout, re.S)
    if not m:
        with log.open("a", encoding="utf-8") as fh:
            fh.write(proc.stderr[-3000:])
        raise StudioError("checagem de layout da composição falhou (ver log)")
    return json.loads(_html.unescape(m.group(1)))


IDLE_MAX_S = 2.5   # map-v2: nada novo no mapa por mais que isto vira alerta (as referências mudam a cada 1,5–2 s)


def idle_gaps(data: dict, limit: float = IDLE_MAX_S) -> list[dict]:
    """Trechos em que o mapa não muda: entre eventos visíveis (início de cena, alfinete, foto, cartão, rota andando,
    linha de comparação, número, ano). A legenda e o boneco não contam: o assunto é o MAPA."""
    ev: list[float] = []
    moving: list[tuple[float, float]] = []
    for sc in data["scenes"]:
        ev.append(sc["start"])
        ev += [p["cue"] for p in sc.get("pins", [])] + [ph["cue"] for ph in sc.get("photos", [])]
        if sc.get("card_cue") is not None:
            ev.append(sc["card_cue"])
        for key in ("route_t", "link_t"):
            if sc.get(key):
                moving.append(tuple(sc[key]))
                ev += list(sc[key])
        if sc.get("guide_cue") is not None:
            ev.append(sc["guide_cue"])
        if sc.get("arrow_t") is not None:
            ev += [sc["arrow_t"] + 0.3 * n for n in range(len(sc.get("arrows", [])))]
        if sc.get("fill") or sc.get("states") or sc.get("outline"):
            ev.append(sc["start"] + 0.6)
        ev += list((sc.get("shape_t") or {}).values())
        if sc.get("focus_t") is not None:
            ev.append(sc["focus_t"])
        for mk in sc.get("markers", []):
            ev += [x for x in (mk["t"], mk.get("reveal_t"), mk.get("cross_t")) if x is not None and x >= 0]
        ev += [p["t"] for p in sc.get("podium", [])]
        for z in sc.get("zones", []):
            ev += [x for x in (z["t"], z.get("cross_t")) if x is not None and x >= 0]
        for key, dur in (("spread", "grow"), ("swarm", None)):
            fx = sc.get(key)
            if fx:
                moving.append((fx["t"], fx["t"] + (fx[dur] if dur else 2.2)))
                ev.append(fx["t"])
    cb = data.get("cta_box")   # a caixa de comentário entrando e digitando também é novidade na tela
    if cb:
        ev += [cb["t"], cb["t"] + 0.5 + min(0.09, 0.9 / max(1, len(cb["text"]))) * len(cb["text"])]
    ev.append(data["duration"])
    ev = sorted(e for e in ev if e is not None)
    out = []
    for a, b in zip(ev, ev[1:]):
        if b - a <= limit:
            continue
        if any(m0 <= a + 0.1 and m1 >= b - 0.1 for m0, m1 in moving):
            continue
        out.append({"inicio": round(a, 1), "fim": round(b, 1), "s": round(b - a, 1)})
    return out


@functools.lru_cache(maxsize=4)
def _territory_names(key: str, country: str | None = None) -> tuple[tuple[str, frozenset, str], ...]:
    """(nome de exibição, {formas normalizadas do nome}) de cada país/estado do Natural Earth."""
    from studio import geo

    fields = ("NAME", "NAME_LONG", "ADMIN", "NAME_PT", "name", "name_pt", "name_en")
    out = []
    for attrs, _ in geo.read_shapes(key):
        iso = geo._attr(attrs, "adm0_a3").upper()
        if country and iso != country.upper():
            continue
        # minúsculas COM acento: "Pará" não casa com a preposição "para"
        names = {_low(v) for k, v in attrs.items() if k in fields and v and len(geo._norm(v)) >= 4}
        if names:
            out.append((geo._attr(attrs, "name_pt") or geo._attr(attrs, "NAME_PT") or geo._attr(attrs, "name")
                        or geo._attr(attrs, "NAME"), frozenset(names), iso))
    return tuple(out)


def _low(x: str) -> str:
    import unicodedata

    return unicodedata.normalize("NFC", str(x)).lower().strip()


def map_opportunities(script: Script) -> dict:
    """Mapa novo: país/estado que a cena aponta (alfinete de região, `look`) e não pinta é BLOQUEIO (a referência
    sempre mostra o território; ex.: falar da Espanha com a Espanha apagada). Citado só na fala e não pintado: aviso.
    Pintar = `fill`/`states` da cena (com `fill_flag` quando a identidade importa)."""
    from studio import geo

    if script.map_engine != "v2":
        return {"bloqueios": [], "avisos": []}
    countries = _territory_names("countries")
    br = set(script.map_borders) | {sc.visual.geo.states_country for sc in script.scenes
                                     if sc.visual.kind == "geo" and sc.visual.geo.states}
    states = [x for c in sorted(br) for x in _territory_names("states", c)]
    index = list(countries) + states
    bloq, avisos = [], []
    for sc in script.scenes:
        if sc.visual.kind != "geo":
            continue
        g = sc.visual.geo
        want = {_low(n) for n in (*g.fill, *g.states)}
        painted = {lab for lab, names, _ in index if names & want}
        if g.states:   # estados pintados = o país deles também está na tela
            painted |= {lab for lab, _, iso in countries if iso == g.states_country.upper()}
        if g.states == ["*"]:
            painted |= {lab for lab, _, _ in _territory_names("states", g.states_country)}
        focus = {ref for ref in (*g.pins, *g.look) if ref in script.places and script.places[ref].kind == "region"}
        for ref in sorted(focus):
            p = script.places[ref]
            key = _low(p.label or ref)
            hit = next((lab for lab, names, _ in index if key in names), None)
            if hit and hit not in painted:
                bloq.append(f"cena {sc.id}: '{p.label or ref}' está em foco e não foi pintado "
                            "(fill/states, com fill_flag se a identidade importa)")
        text = " " + " ".join(_low(w) for w in re.findall(r"\w+", sc.narration)) + " "
        said = sorted({lab for lab, names, _ in index if lab not in painted and any(f" {n} " in text for n in names)})
        if said:
            avisos.append(f"cena {sc.id}: fala cita {', '.join(said)} sem pintar (considere fill/states)")
    return {"bloqueios": bloq, "avisos": avisos}


def storyboard_map(project: Project, script: Script, timeline: list[dict], words: list[dict], timing: str) -> dict:
    from studio.brief import SEEK_JS
    from studio.finish import _chrome
    from studio.longform import grid

    comp = prepare_composition(template_for(script), project.scratch("storyboard", "composition"))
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
        cmd = [_chrome(), "--headless", "--no-sandbox", "--disable-gpu", "--allow-file-access-from-files", "--hide-scrollbars",
               f"--window-size={W},{H}", "--virtual-time-budget=6000", f"--screenshot={out}",
               index.as_uri() + f"#t={at:.2f}"]
        subprocess.run(cmd, capture_output=True, timeout=180, check=False)
        if not out.exists():
            raise StudioError(f"storyboard: falhou o quadro da cena {t['id']}")
        shots.append(out)
    out = project.path("previews", "storyboard.png")
    grid(shots, out, log, (270, 480), 6)
    from studio.retention import cue_moments, cue_shots

    efeitos = cue_moments(data.get("retention"))   # um quadro em cada efeito de retenção (cartão, finta, lista...)
    rshots = cue_shots(index, [(lab, ms / 1000) for lab, ms in efeitos], sdir, (W, H), 6000)
    if rshots:
        grid(rshots, project.path("previews", "storyboard_retencao.png"), log, (270, 480), 6)
    problems = layout_check(comp, log)
    extra = {"mapa_parado": idle_gaps(data), "mapa_direcao": map_opportunities(script)} if _is_v2(comp) else {}
    if data.get("flag_similar"):
        extra["bandeiras_parecidas"] = data["flag_similar"]
    if data.get("flag_missing"):
        extra["bandeiras_faltando"] = {"itens": data["flag_missing"][:12], "corrigir":
            f"$env:STUDIO_NETWORK_MODE='bridge'; .\\studio geo flags {project.slug}  (depois refaça o storyboard)"}
    if rshots:
        extra["storyboard_retencao"] = {"folha": project.rel(project.path("previews", "storyboard_retencao.png")),
                                        "efeitos": [f"{lab} {ms / 1000:.1f}s" for lab, ms in efeitos]}
    return {"project": project.slug, "storyboard": project.rel(out), "timing": timing,
            "layout_problems": problems, **extra,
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
        for z in s.get("zones", []):   # zona livre: entra com estalo, riscada com impacto
            ev.append((round(z["t"] * 1000), "pop"))
            if z.get("cross_t") is not None and z["cross_t"] >= 0:
                ev.append((round(z["cross_t"] * 1000), "hit"))
    cb = data.get("cta_box")   # chamada encenada (mesmos instantes do template)
    if cb:
        tp = cb["t"] + 0.5 + min(0.09, 0.9 / max(1, len(cb["text"]))) * len(cb["text"]) + 0.25
        ev += ([(round((cb["t"] + 0.5) * 1000), "tick"), (round(tp * 1000), "pop")] if cb["kind"] == "comentario"
               else [(round((cb["t"] + 0.9) * 1000), "pop")])
    from studio.retention import sfx_events as retention_sfx

    ev += retention_sfx(data.get("retention"))   # cartão de conflito, ✓ da lista, carimbo da finta...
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
    template_hash = sha256_json({str(p.relative_to(TEMPLATES)): sha256_file(p) for d in (template_for(script), "shared")
                                 for p in sorted((TEMPLATES / d).rglob("*")) if p.is_file()})
    media = [sc.visual.geo.card for sc in script.scenes if sc.visual.geo.card] + ([script.music] if script.music else [])
    media += [ph.file for sc in script.scenes for ph in sc.visual.geo.photos]
    media += list(script.flag_files.values()) + [z.flag for sc in script.scenes for z in sc.visual.geo.zones if z.flag]
    inputs = {project.rel(narration): file_hash(narration),
              "plan/script.json": file_hash(project.path("plan", "script.json")),
              **{rel: (sha256_file(WORKSPACE / rel) if (WORKSPACE / rel).exists() else "missing") for rel in media}}
    step, fps = ("preview", 15) if preview else ("produce", FPS)
    if preview:
        quality = "draft"
    folder, stem = ("previews", f"{slug}_previa") if preview else ("output", slug)
    params = {"template": template_for(script), "template_hash": template_hash, "quality": quality, "v": 1, "fps": fps,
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
        comp = prepare_composition(template_for(script), project.scratch(step, "composition"))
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
        mix = SimpleNamespace(audio_cleanup="off", music_duck="leve", music=script.music, music_db=script.music_db,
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

