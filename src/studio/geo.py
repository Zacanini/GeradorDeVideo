"""Dados geográficos locais para o estilo "mapa" (ADR-042).

- `studio geo pull` baixa uma vez para `/models/geo` (volume, fora do repo):
  * NASA Blue Marble Next Generation, julho/2004, relevo sem batimetria (domínio público, crédito "NASA Earth
    Observatory"): blocos 500 m/px de 90°x90° (21600 px) e a versão mundial de 2 km/px.
  * Natural Earth (domínio público): países, terra, litoral, mares e cidades (shapefiles).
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
NE_FILES = {
    "countries": "10m/cultural/ne_10m_admin_0_countries.zip",
    "land": "10m/physical/ne_10m_land.zip",
    "coastline": "10m/physical/ne_10m_coastline.zip",
    "marine": "10m/physical/ne_10m_geography_marine_polys.zip",
    "places": "10m/cultural/ne_10m_populated_places_simple.zip",
}
DEFAULT_TILES = ("B1", "C1")         # Europa, África do Norte, Oriente Médio, Atlântico Norte
OCEAN = (15, 7, 5)                   # BGR do mar (#05070f)
CREDIT = "Mapa: NASA Earth Observatory (Blue Marble) · Natural Earth"


def tile_name(t: str) -> str:
    return f"world.topo.200407.3x21600x21600.{t}.jpg"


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


def pull(tiles: list[str] | None = None) -> dict:
    """Baixa o que faltar (blocos pedidos + mundo + Natural Earth) e confere o sha256 do que já existe."""
    GEO_DIR.mkdir(parents=True, exist_ok=True)
    mpath = GEO_DIR / "manifest.json"
    manifest = json.loads(mpath.read_text(encoding="utf-8")) if mpath.exists() else {}
    tiles = [t.upper() for t in (tiles or DEFAULT_TILES)]
    bad = [t for t in tiles if t not in TILES]
    if bad:
        raise StudioError(f"bloco desconhecido: {bad} (use {sorted(TILES)})")
    got: list[str] = []
    for t in tiles:
        _download(BMNG + tile_name(t), GEO_DIR / tile_name(t), manifest, got)
    _download(BMNG + WORLD, GEO_DIR / WORLD, manifest, got)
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


def _crop_native(bbox: tuple[float, float, float, float], reduction: int = 1):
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
        p = GEO_DIR / tile_name(t)
        if not p.exists():
            raise StudioError(f"bloco {t} da NASA ausente para esta região: rode `studio geo pull --tiles {t}`")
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


GROUPS = {  # atalhos: um nome -> as partes do Natural Earth
    "mediterraneo": ["Mediterranean Sea", "Tyrrhenian Sea", "Golfe du Lion", "Adriatic Sea", "Ionian Sea",
                     "Balearic Sea", "Aegean Sea", "Gulf of Gabès", "Gulf of Sidra", "Sea of Crete", "Ligurian Sea",
                     "Alboran Sea", "Strait of Gibraltar"],
}
NAME_FIELDS = ("NAME", "NAME_LONG", "ADMIN", "NAME_PT", "ISO_A3", "ADM0_A3", "name", "name_en", "name_pt")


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
