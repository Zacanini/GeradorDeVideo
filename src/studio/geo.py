"""Dados geográficos locais para o estilo "mapa" (ADR-042).

- `studio geo pull` baixa uma vez para `/models/geo` (volume, fora do repo):
  * NASA Blue Marble Next Generation, julho/2004, relevo sem batimetria (domínio público, crédito "NASA Earth
    Observatory"): blocos 500 m/px de 90°x90° (21600 px) e a versão mundial de 2 km/px.
  * Natural Earth (domínio público): países, terra, litoral, mares, cidades, estados/províncias e rios (shapefiles).
  * NASA Black Marble 2016 (domínio público, crédito "NASA Earth Observatory"): Terra à noite, 3 km/px.
  O sha256 de cada arquivo fica em `/models/geo/manifest.json` (fixado na 1ª baixa, conferido depois).
- `basemap()` recorta a região do roteiro, escurece, pinta o mar quase preto (máscara da terra do Natural Earth) e
  corrige a projeção (equiretangular com paralelo padrão no centro: 1 grau de longitude = cos(lat) graus de latitude).
- `read_shapes()` lê .shp/.dbf (polígonos e linhas) sem dependências extras.
"""

from __future__ import annotations

import hashlib
import json
import math
import os
import struct
import urllib.parse
import urllib.request
import zipfile
from pathlib import Path

from studio.project import StudioError

GEO_DIR = Path(os.environ.get("STUDIO_MODELS_DIR", "/models")) / "geo"
UA = "video-studio/0.1 (local private tool; python-urllib)"
ALLOWED_HOSTS = ("assets.science.nasa.gov", "naciscdn.org")
BMNG = "https://assets.science.nasa.gov/content/dam/science/esd/eo/images/bmng/bmng-topography/july/"
NE = "https://naciscdn.org/naturalearth/"
PX_PER_DEG = 240                     # blocos 21600 px / 90°
TILE_DEG = 90
TILES = {f"{c}{r}": (-180 + TILE_DEG * i, 90 - TILE_DEG * (r - 1))   # nome -> (lon oeste, lat norte)
         for i, c in enumerate("ABCD") for r in (1, 2)}
WORLD = "world.topo.200407.3x21600x10800.jpg"                       # 2 km/px, mundo todo
# Versão com batimetria (relevo do fundo do mar, oceano claro): usada pelo map-v2 quando baixada (`geo pull --bathy`).
BATHY = "https://assets.science.nasa.gov/content/dam/science/esd/eo/images/bmng/bmng-topography-bathymetry/july/"
WORLD_BATHY = "world.topo.bathy.200407.3x21600x10800.jpg"
NE_FILES = {
    "countries": "10m/cultural/ne_10m_admin_0_countries.zip",
    "land": "10m/physical/ne_10m_land.zip",
    "coastline": "10m/physical/ne_10m_coastline.zip",
    "marine": "10m/physical/ne_10m_geography_marine_polys.zip",
    "places": "10m/cultural/ne_10m_populated_places_simple.zip",
    "states": "10m/cultural/ne_10m_admin_1_states_provinces.zip",      # estados/províncias (mapa novo)
    "rivers": "10m/physical/ne_10m_rivers_lake_centerlines.zip",       # rios e lagos (mapa novo)
}
# NASA Black Marble 2016 (Terra à noite, 3 km/px, domínio público), variante noturna do mapa novo.
NIGHT_URL = ("https://assets.science.nasa.gov/content/dam/science/esd/eo/images/imagerecords/144000/144898/"
             "BlackMarble_2016_3km.jpg")
NIGHT = "BlackMarble_2016_3km.jpg"
DEFAULT_TILES = ("B1", "C1")         # Europa, África do Norte, Oriente Médio, Atlântico Norte
OCEAN = (15, 7, 5)                   # BGR do mar (#05070f)
CREDIT = "Mapa: NASA Earth Observatory (Blue Marble) · Natural Earth"


def tile_name(t: str, bathy: bool = False) -> str:
    return f"world.topo.{'bathy.' if bathy else ''}200407.3x21600x21600.{t}.jpg"


def _download(url: str, dst: Path, manifest: dict, log: list) -> None:
    host = urllib.parse.urlparse(url).netloc
    if host not in ALLOWED_HOSTS:
        raise StudioError(f"host fora da lista permitida: {host}")
    if dst.exists() and dst.name in manifest:
        return
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    tmp = dst.with_suffix(dst.suffix + ".part")
    h = hashlib.sha256()
    with urllib.request.urlopen(req, timeout=60) as r, tmp.open("wb") as f:
        while chunk := r.read(1 << 20):
            h.update(chunk)
            f.write(chunk)
    tmp.replace(dst)
    manifest[dst.name] = {"url": url, "sha256": h.hexdigest(), "bytes": dst.stat().st_size}
    log.append(dst.name)


def pull(tiles: list[str] | None = None, bathy: bool = False) -> dict:
    """Baixa o que faltar (blocos pedidos + mundo + Natural Earth) e confere o sha256 do que já existe."""
    GEO_DIR.mkdir(parents=True, exist_ok=True)
    mpath = GEO_DIR / "manifest.json"
    manifest = json.loads(mpath.read_text(encoding="utf-8")) if mpath.exists() else {}
    tiles = [t.upper() for t in (tiles or DEFAULT_TILES)]
    bad = [t for t in tiles if t not in TILES]
    if bad:
        raise StudioError(f"bloco desconhecido: {bad} (use {sorted(TILES)})")
    got: list[str] = []
    base = BATHY if bathy else BMNG
    for t in tiles:
        _download(base + tile_name(t, bathy), GEO_DIR / tile_name(t, bathy), manifest, got)
    _download(BMNG + WORLD, GEO_DIR / WORLD, manifest, got)
    if bathy:
        _download(BATHY + WORLD_BATHY, GEO_DIR / WORLD_BATHY, manifest, got)
    _download(NIGHT_URL, GEO_DIR / NIGHT, manifest, got)
    for key, rel in NE_FILES.items():
        z = GEO_DIR / Path(rel).name
        _download(NE + rel, z, manifest, got)
        out = GEO_DIR / key
        if not out.exists():
            with zipfile.ZipFile(z) as zf:
                for n in zf.namelist():
                    if n.lower().endswith((".shp", ".dbf", ".prj")):
                        out.mkdir(exist_ok=True)
                        (out / ("data" + Path(n).suffix.lower())).write_bytes(zf.read(n))
    mpath.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    for name in set(manifest) - set(got):          # confere o que já estava baixado
        p = GEO_DIR / name
        if p.exists() and p.stat().st_size != manifest[name]["bytes"]:
            raise StudioError(f"{name}: tamanho diferente do manifest; apague e rode geo pull de novo")
    return {"dir": str(GEO_DIR), "baixados": got,
            "blocos": sorted(t for t in TILES if (GEO_DIR / tile_name(t)).exists()),
            "blocos_batimetria": sorted(t for t in TILES if (GEO_DIR / tile_name(t, True)).exists()),
            "total_mb": round(sum(v["bytes"] for v in manifest.values()) / 1e6, 1)}


# ── shapefile mínimo (tipos 3 = linha, 5 = polígono; 1 = ponto) ────────────────────────────────────────────────

def _dbf(path: Path) -> list[dict]:
    b = path.read_bytes()
    n, hlen, rlen = struct.unpack("<IHH", b[4:12])
    fields, off = [], 32
    while b[off] != 0x0D:
        name = b[off:off + 11].split(b"\0")[0].decode("latin-1")
        fields.append((name, b[off + 11:off + 12].decode(), b[off + 16]))
        off += 32
    rows = []
    for i in range(n):
        rec, pos = b[hlen + i * rlen + 1: hlen + (i + 1) * rlen], 0
        row = {}
        for name, typ, ln in fields:
            raw = rec[pos:pos + ln]
            pos += ln
            txt = raw.decode("utf-8", errors="replace").replace(chr(0), "").strip()
            if typ in "NF":
                try:
                    row[name] = float(txt) if txt else None
                except ValueError:
                    row[name] = None
            else:
                row[name] = txt
        rows.append(row)
    return rows


def read_shapes(key: str) -> list[tuple[dict, list[list[tuple[float, float]]]]]:
    """[(atributos, [anel/linha de (lon, lat)])] de /models/geo/<key>/data.shp."""
    base = GEO_DIR / key
    if not (base / "data.shp").exists():
        raise StudioError(f"Natural Earth '{key}' ausente: rode `studio geo pull`")
    b = (base / "data.shp").read_bytes()
    attrs = _dbf(base / "data.dbf")
    out, off, i = [], 100, 0
    while off < len(b):
        _, clen = struct.unpack(">II", b[off:off + 8])
        rec = b[off + 8: off + 8 + clen * 2]
        off += 8 + clen * 2
        typ = struct.unpack("<i", rec[:4])[0]
        parts: list[list[tuple[float, float]]] = []
        if typ in (3, 5):
            nparts, npts = struct.unpack("<ii", rec[36:44])
            idx = list(struct.unpack(f"<{nparts}i", rec[44:44 + 4 * nparts])) + [npts]
            p0 = 44 + 4 * nparts
            pts = struct.unpack(f"<{2 * npts}d", rec[p0:p0 + 16 * npts])
            for a, z in zip(idx, idx[1:]):
                parts.append([(pts[2 * k], pts[2 * k + 1]) for k in range(a, z)])
        elif typ == 1:
            parts.append([struct.unpack("<dd", rec[4:20])])
        out.append((attrs[i] if i < len(attrs) else {}, parts))
        i += 1
    return out


# ── mapa base de uma região ────────────────────────────────────────────────────────────────────────────────────

class Frame:
    """Projeção da região: (lon, lat) -> pixel no mapa base recortado."""

    def __init__(self, bbox: tuple[float, float, float, float], scale: float):
        self.w_lon, self.s_lat, self.e_lon, self.n_lat = bbox
        self.k = math.cos(math.radians((self.s_lat + self.n_lat) / 2))   # paralelo padrão no centro
        self.scale = scale                                                # px por grau de latitude
        self.width = round((self.e_lon - self.w_lon) * self.k * scale)
        self.height = round((self.n_lat - self.s_lat) * scale)

    def xy(self, lon: float, lat: float) -> tuple[float, float]:
        return (lon - self.w_lon) * self.k * self.scale, (self.n_lat - lat) * self.scale

    def km_per_px(self) -> float:
        return 111.32 / self.scale


def _crop_native(bbox: tuple[float, float, float, float], reduction: int = 1, bathy: bool = False):
    """Recorte equiretangular na resolução solicitada, juntando os blocos necessários."""
    import cv2
    import numpy as np

    w, s, e, n = bbox
    density = PX_PER_DEG / reduction
    color_mode = {1: cv2.IMREAD_COLOR, 2: cv2.IMREAD_REDUCED_COLOR_2,
                  4: cv2.IMREAD_REDUCED_COLOR_4, 8: cv2.IMREAD_REDUCED_COLOR_8}[reduction]
    # Use a mesma grade de pixels para o recorte e os tiles. Arredondar
    # distâncias com origens diferentes pode somar um pixel nas emendas.
    left, right = round((w + 180) * density), round((e + 180) * density)
    top, bottom = round((90 - n) * density), round((90 - s) * density)
    canvas = np.zeros((bottom - top, right - left, 3), np.uint8)
    canvas[:] = OCEAN
    for t, (tw, tn) in TILES.items():
        te, ts = tw + TILE_DEG, tn - TILE_DEG
        if te <= w or tw >= e or ts >= n or tn <= s:
            continue
        p = GEO_DIR / tile_name(t, bathy)
        if not p.exists():
            flag = " --bathy" if bathy else ""
            raise StudioError(f"bloco {t} da NASA ausente para esta região: rode `studio geo pull --tiles {t}{flag}`")
        img = cv2.imread(str(p), color_mode)
        tile_x, tile_y = round((tw + 180) * density), round((90 - tn) * density)
        x0, x1 = max(left, tile_x), min(right, tile_x + img.shape[1])
        y0, y1 = max(top, tile_y), min(bottom, tile_y + img.shape[0])
        canvas[y0 - top:y1 - top, x0 - left:x1 - left] = img[y0 - tile_y:y1 - tile_y, x0 - tile_x:x1 - tile_x]
        del img
    return canvas


def land_mask(frame: Frame, feather: int = 3):
    import cv2
    import numpy as np

    mask = np.zeros((frame.height, frame.width), np.uint8)
    w, s, e, n = frame.w_lon, frame.s_lat, frame.e_lon, frame.n_lat
    for _, rings in read_shapes("land"):
        for ring in rings:
            xs = [p[0] for p in ring]
            ys = [p[1] for p in ring]
            if max(xs) < w or min(xs) > e or max(ys) < s or min(ys) > n:
                continue
            pts = np.array([frame.xy(lon, lat) for lon, lat in ring], np.float32)
            cv2.fillPoly(mask, [np.round(pts * 4).astype(np.int32)], 255, lineType=cv2.LINE_AA, shift=2)
    if feather:
        mask = cv2.GaussianBlur(mask, (0, 0), feather)
    return mask


def basemap(bbox: tuple[float, float, float, float], out_dir: Path, max_side: int = 14000,
            darken: float = 0.78) -> dict:
    """Gera <out_dir>/map_full.jpg (detalhe) e map_low.jpg (visão geral) + frame.json."""
    import cv2
    import numpy as np

    w, s, e, n = bbox
    if not (-180 <= w < e <= 180 and -85 <= s < n <= 85):
        raise StudioError(f"bbox inválido: {bbox} (oeste, sul, leste, norte)")
    k = math.cos(math.radians((s + n) / 2))
    scale = min(PX_PER_DEG, max_side / max((e - w) * k, n - s))
    # Abre o JPEG na menor resolução que ainda preserva o detalhe do mapa de saída.
    reduction = next(factor for factor in (8, 4, 2, 1) if PX_PER_DEG / factor >= scale)
    native = _crop_native(bbox, reduction)
    frame = Frame(bbox, scale)
    img = cv2.resize(native, (frame.width, frame.height), interpolation=cv2.INTER_AREA)
    del native
    mask = land_mask(frame).astype(np.float32)[..., None] / 255.0
    land = img.astype(np.float32) * darken
    ocean = np.empty_like(land)
    ocean[:] = OCEAN
    img = (land * mask + ocean * (1 - mask)).astype(np.uint8)
    out_dir.mkdir(parents=True, exist_ok=True)
    cv2.imwrite(str(out_dir / "map_full.jpg"), img, [cv2.IMWRITE_JPEG_QUALITY, 88])
    low_scale = min(1.0, 3000 / max(frame.width, frame.height))
    low = cv2.resize(img, (round(frame.width * low_scale), round(frame.height * low_scale)), interpolation=cv2.INTER_AREA)
    cv2.imwrite(str(out_dir / "map_low.jpg"), low, [cv2.IMWRITE_JPEG_QUALITY, 90])
    meta = {"bbox": list(bbox), "scale": scale, "k": frame.k, "width": frame.width, "height": frame.height,
            "low_scale": low_scale, "km_per_px": frame.km_per_px(), "credit": CREDIT}
    (out_dir / "frame.json").write_text(json.dumps(meta, indent=2), encoding="utf-8")
    return meta


def vivid(img, sat: float = 1.3, gain: float = 1.12):
    """Satélite mais vivo (map-v2): satura e clareia um pouco, como nas referências de mapa."""
    import cv2
    import numpy as np

    hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV).astype(np.float32)
    hsv[..., 1] = np.clip(hsv[..., 1] * sat, 0, 255)
    hsv[..., 2] = np.clip(hsv[..., 2] * gain, 0, 255)
    return cv2.cvtColor(hsv.astype(np.uint8), cv2.COLOR_HSV2BGR)


def turquoise(img, k: float = 0.75):
    """Oceano mais turquesa e claro (ref. Mapa Que Mexe): onde o azul domina, puxa o verde e clareia.
    A terra (verde/marrom) fica como está."""
    import numpy as np

    f = img.astype(np.float32)
    b, g, r = f[..., 0], f[..., 1], f[..., 2]
    w = np.clip((b - np.maximum(r, g) * 1.05) / 40.0, 0, 1)           # 0 na terra, 1 no mar aberto
    g2 = g + (b - g) * 0.55 * k * w
    b2 = b * (1 + 0.12 * k * w) + 14 * k * w
    r2 = r + 6 * k * w
    return np.clip(np.stack([b2, g2, r2], -1), 0, 255).astype(np.uint8)


GLOBE_VERSION = 4   # 2: oceano com batimetria; 3-4: oceano turquesa


def globe_textures(bbox: tuple[float, float, float, float], out_dir: Path, max_side: int = 5000) -> list[dict]:
    """Texturas do map-v2 em níveis (tipo mipmap), equiretangulares e sem escurecer:
    mundo inteiro (4096/2048/1024 px de largura) + a região do vídeo (até `max_side` px, 1/2 e 1/4).
    Devolve [{file, lonW, latN, ppd}] (ppd = pixels por grau). Cache por recorte em `out_dir`."""
    import cv2

    meta_p = out_dir / "levels.json"
    if meta_p.exists():
        return json.loads(meta_p.read_text(encoding="utf-8"))
    out_dir.mkdir(parents=True, exist_ok=True)
    levels = []
    wfile = WORLD_BATHY if (GEO_DIR / WORLD_BATHY).exists() else WORLD
    world = cv2.resize(cv2.imread(str(GEO_DIR / wfile), cv2.IMREAD_REDUCED_COLOR_2), (4096, 2048),
                       interpolation=cv2.INTER_AREA)                    # reduz antes de tratar a cor (memória)
    world = turquoise(vivid(world)) if wfile == WORLD_BATHY else vivid(world)
    for w in (4096, 2048, 1024):
        f = f"world_{w}.jpg"
        cv2.imwrite(str(out_dir / f), cv2.resize(world, (w, w // 2), interpolation=cv2.INTER_AREA),
                    [cv2.IMWRITE_JPEG_QUALITY, 88])
        levels.append({"file": f, "lonW": -180.0, "latN": 90.0, "ppd": w / 360})
    del world
    w, s, e, n = bbox
    ppd = min(120.0, max_side / max(e - w, n - s))
    reduction = next(r for r in (8, 4, 2, 1) if PX_PER_DEG / r >= ppd)
    size = (round((e - w) * ppd), round((n - s) * ppd))
    try:   # oceano claro (batimetria) se os blocos da região foram baixados; senão a textura antiga
        reg = turquoise(vivid(cv2.resize(_crop_native(bbox, reduction, bathy=True), size, interpolation=cv2.INTER_AREA)))
    except StudioError:
        reg = vivid(cv2.resize(_crop_native(bbox, reduction), size, interpolation=cv2.INTER_AREA))
    for f_ in (1, 2, 4):
        f = f"region_{f_}.jpg"
        im = reg if f_ == 1 else cv2.resize(reg, (size[0] // f_, size[1] // f_), interpolation=cv2.INTER_AREA)
        cv2.imwrite(str(out_dir / f), im, [cv2.IMWRITE_JPEG_QUALITY, 88])
        levels.append({"file": f, "lonW": w, "latN": n, "ppd": round(ppd / f_, 4)})
    meta_p.write_text(json.dumps(levels, indent=2), encoding="utf-8")
    return levels


GROUPS = {  # atalhos: um nome -> as partes do Natural Earth
    "mediterraneo": ["Mediterranean Sea", "Tyrrhenian Sea", "Golfe du Lion", "Adriatic Sea", "Ionian Sea",
                     "Balearic Sea", "Aegean Sea", "Gulf of Gabès", "Gulf of Sidra", "Sea of Crete", "Ligurian Sea",
                     "Alboran Sea", "Strait of Gibraltar"],
}
NAME_FIELDS = ("NAME", "NAME_LONG", "ADMIN", "NAME_PT", "ISO_A3", "ADM0_A3", "name", "name_en", "name_pt")


def _attr(attrs: dict, name: str) -> str:
    """Atributo do .dbf sem depender de maiúsculas (o Natural Earth usa as duas formas entre camadas)."""
    for k, v in attrs.items():
        if k.lower() == name.lower():
            return str(v or "")
    return ""


def _norm(x: str) -> str:
    import unicodedata

    return unicodedata.normalize("NFKD", str(x)).encode("ascii", "ignore").decode().lower().strip()


def _ring_area_centroid(r) -> tuple[float, float, float]:
    """(área com sinal, cx, cy) de um anel lon/lat pela fórmula do cadarço."""
    a = cx = cy = 0.0
    for (x0, y0), (x1, y1) in zip(r, r[1:] + r[:1]):
        f = x0 * y1 - x1 * y0
        a += f
        cx += (x0 + x1) * f
        cy += (y0 + y1) * f
    if abs(a) < 1e-12:
        return 0.0, r[0][0], r[0][1]
    return a / 2, cx / (3 * a), cy / (3 * a)


def vector_shapes(key: str, names: list[str] | None = None, country: str | None = None,
                  tol: float = 0.012, min_area: float = 0.015) -> list[dict]:
    """Polígonos VETORIAIS do Natural Earth em lon/lat, simplificados (map-v2: bordas lisas em qualquer zoom).

    `key`: countries | states. `names` por qualquer campo de nome (sem acento/maiúsculas); `country` (ISO3) filtra
    estados. Devolve [{name, label, en, rings: [[[lon, lat], ...]], c: [lon, lat]}]; ilhotas menores que `min_area`
    (graus²) saem, exceto o maior anel. `label` usa o nome em português quando o Natural Earth tem."""
    import cv2
    import numpy as np

    groups = {_norm(x) for n in (names or []) for x in GROUPS.get(_norm(n), [n])}
    missing = set(groups)
    out = []
    for attrs, rings in read_shapes(key):
        if country and _attr(attrs, "adm0_a3").upper() != country.upper():
            continue
        vals = {_norm(v) for k, v in attrs.items() if k.lower() in {f.lower() for f in NAME_FIELDS} and v}
        hit = groups & vals
        if groups and not hit:
            continue
        missing -= hit
        keep = []
        areas = [abs(_ring_area_centroid(r)[0]) for r in rings]
        big = max(range(len(rings)), key=lambda k: areas[k]) if rings else -1
        for k, r in enumerate(rings):
            if len(r) < 3 or (k != big and areas[k] < min_area):
                continue
            arr = np.array(r, np.float32).reshape(-1, 1, 2)
            simp = cv2.approxPolyDP(arr, tol, True).reshape(-1, 2)
            if len(simp) >= 3:
                keep.append([[round(float(x), 4), round(float(y), 4)] for x, y in simp])
        if not keep:
            continue
        _, cx, cy = _ring_area_centroid([tuple(q) for q in rings[big]]) if big >= 0 else (0, 0, 0)
        name = _attr(attrs, "name") or _attr(attrs, "NAME")
        label = _attr(attrs, "name_pt") or name
        en = _attr(attrs, "name_en") if key == "states" else (_attr(attrs, "ADMIN") or _attr(attrs, "NAME_EN"))
        out.append({"name": name, "label": label, "en": en or name, "kind": key, "rings": keep,
                    "c": [round(cx, 3), round(cy, 3)]})
    if missing:
        raise StudioError(f"não achei no Natural Earth ({key}): {sorted(missing)}")
    return out


def states(country: str, frame: Frame, names: list[str] | None = None, down: int = 2) -> dict[str, list[str]]:
    """Estados/províncias (Natural Earth admin-1) de um país (ISO3, ex. BRA), cada um SEPARADO (com as divisas):
    {nome: [caminhos SVG em px do mapa base]}. `names` filtra (sem acento/maiúsculas); vazio = todos."""
    import cv2
    import numpy as np
    import unicodedata

    def norm(x: str) -> str:
        return unicodedata.normalize("NFKD", x).encode("ascii", "ignore").decode().lower().strip()

    wanted = {norm(n): n for n in (names or [])}
    missing = dict(wanted)
    out: dict[str, list[str]] = {}
    for attrs, rings in read_shapes("states"):
        if _attr(attrs, "adm0_a3").upper() != country.upper():
            continue
        nm = _attr(attrs, "name")
        if wanted and norm(nm) not in wanted:
            continue
        pts = [np.array([frame.xy(lon, lat) for lon, lat in ring], np.float32) for ring in rings if len(ring) >= 3]
        if not pts:
            continue
        allp = np.concatenate(pts)
        x0, y0 = np.floor(allp.min(0)) - 4
        x1, y1 = np.ceil(allp.max(0)) + 4
        w, h = int((x1 - x0) / down) + 2, int((y1 - y0) / down) + 2
        if w * h > 40_000_000:
            raise StudioError(f"estado grande demais para o recorte: {nm}")
        mask = np.zeros((h, w), np.uint8)
        cv2.fillPoly(mask, [np.round((q - [x0, y0]) / down).astype(np.int32) for q in pts], 255)
        contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        paths = []
        for c in contours:
            if cv2.contourArea(c) < 6:
                continue
            c = cv2.approxPolyDP(c, 0.6, True).reshape(-1, 2) * down + [x0, y0]
            paths.append("M" + "L".join(f"{x:.0f},{y:.0f}" for x, y in c.tolist()) + "Z")
        out[nm] = paths
        missing.pop(norm(nm), None)
    if missing:
        raise StudioError(f"estado/província não achado em {country} (Natural Earth): {sorted(missing.values())}")
    return out


def outline(key: str, names: list[str], frame: Frame, down: int = 3) -> list[str]:
    """Polígonos (países ou mares) por nome, UNIDOS (sem as divisas internas) -> caminhos SVG em px do mapa base.

    Rasteriza em 1/`down` da escala, junta as partes e extrai o contorno externo (cv2.findContours)."""
    import cv2
    import numpy as np

    wanted = {x.lower() for n in names for x in GROUPS.get(n.lower().replace("â", "a").replace("é", "e"), [n])}
    found: set[str] = set()
    mask = np.zeros((frame.height // down + 2, frame.width // down + 2), np.uint8)
    for attrs, rings in read_shapes(key):
        hit = next((str(attrs.get(f, "")).lower() for f in NAME_FIELDS if str(attrs.get(f, "")).lower() in wanted), None)
        if not hit:
            continue
        found.add(hit)
        polys = [np.round(np.array([frame.xy(lon, lat) for lon, lat in ring], np.float32) / down).astype(np.int32)
                 for ring in rings if len(ring) >= 3]
        cv2.fillPoly(mask, polys, 255)
    missing = wanted - found
    if missing:
        raise StudioError(f"não achei no Natural Earth ({key}): {sorted(missing)}")
    mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, np.ones((3, 3), np.uint8))
    contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    paths = []
    for c in contours:
        if cv2.contourArea(c) < 40:
            continue
        c = cv2.approxPolyDP(c, 0.8, True).reshape(-1, 2) * down
        paths.append("M" + "L".join(f"{x},{y}" for x, y in c.tolist()) + "Z")
    return paths
