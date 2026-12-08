"""`studio images`: busca e baixa imagens do Wikimedia Commons com a licença registrada.

- `studio images search <slug> "<consulta>"` lista candidatas (qualquer licença; `--free-only` = domínio público, CC0, CC BY,
  CC BY-SA) e monta `previews/images_<consulta>.png` com miniaturas numeradas: o agente escolhe olhando uma imagem só.
- `studio images get <slug> "File:..." --name <nome>` baixa (1920 px de largura) para `assets/media/<nome>.<ext>` e
  grava `<arquivo>.license.json` (licença, autor, página de origem). Sem isso o render recusa a mídia (regra 6).

Acesso à rede: só o Commons (commons / upload / thumb.wikimedia.org), com User-Agent genérico.
"""

from __future__ import annotations

import html
import json
import re
import time
import urllib.parse
import urllib.request
from pathlib import Path

from studio.contracts import now_iso
from studio.project import Project, StudioError

API = "https://commons.wikimedia.org/w/api.php"
UA = "video-studio/0.1 (local private tool; python-urllib)"
WIDTH = 1920       # largura baixada (tamanho padrão de miniatura do Commons; cobre 1080p com zoom leve)
THUMB = 330        # miniatura para a folha de escolha
# Tamanhos de miniatura que o Commons serve do cache (https://w.wiki/GHai). Original e tamanhos fora da lista
# levam 429/400 ("Too many requests ... use thumbnail images in sizes listed").
STD_WIDTHS = (20, 40, 60, 120, 250, 330, 500, 960, 1280, 1920)
ALLOWED_HOSTS = ("commons.wikimedia.org", "upload.wikimedia.org", "thumb.wikimedia.org")
META = "LicenseShortName|LicenseUrl|Artist|Credit|ImageDescription|ObjectName|DateTimeOriginal|UsageTerms|AttributionRequired"


def license_ok(short: str) -> bool:
    """Só licenças livres para reuso com atribuição; nada NC/ND, nada 'fair use'."""
    s = short.lower().strip()
    if not s or any(x in s for x in ("nc", "-nd", " nd", "fair use", "non-free")):
        return False
    return bool(re.search(r"public domain|^pd\b|^pd-|cc0|cc[- ]by(-sa)?[- ]\d|^cc[- ]by(-sa)?$", s))


def clean(text: str) -> str:
    text = re.sub(r"<[^>]+>", " ", text or "")
    return re.sub(r"\s+", " ", html.unescape(text)).strip()


def tidy_author(text: str) -> str:
    """Tira assinaturas de wiki ("( talk ) 23:07, 26 March 2009 (UTC)") e espaços do campo Artist."""
    text = re.sub(r"\(\s*talk\s*\)", "", text or "", flags=re.I)
    text = re.sub(r"\d{1,2}:\d{2},? \d{1,2} \w+ \d{4} \(UTC\)", "", text)
    return re.sub(r"\s+", " ", text).strip(" ,;-")


def _get(url: str, timeout: int = 30) -> bytes:
    host = urllib.parse.urlparse(url).netloc
    if host not in ALLOWED_HOSTS:
        raise StudioError(f"host fora da lista permitida: {host}")
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    for attempt in range(3):
        try:
            with urllib.request.urlopen(req, timeout=timeout) as r:
                return r.read()
        except urllib.error.HTTPError as exc:
            if exc.code in (429, 503) and attempt < 2:
                time.sleep(2 + attempt * 3)
                continue
            raise StudioError(f"Commons respondeu {exc.code} para {url}") from exc
        except urllib.error.URLError as exc:
            raise StudioError(f"sem acesso ao Commons: {exc.reason}") from exc
    raise StudioError("Commons indisponível")


def _api(params: dict) -> dict:
    q = {"action": "query", "format": "json", "formatversion": "2", **params}
    return json.loads(_get(API + "?" + urllib.parse.urlencode(q)))


def _entry(page: dict) -> dict | None:
    info = (page.get("imageinfo") or [None])[0]
    if not info:
        return None
    meta = {k: clean(v.get("value", "")) if isinstance(v, dict) else "" for k, v in (info.get("extmetadata") or {}).items()}
    return {
        "title": page["title"],
        "width": info.get("width"), "height": info.get("height"), "mime": info.get("mime"),
        "license": meta.get("LicenseShortName", ""), "license_url": meta.get("LicenseUrl", ""),
        "author": tidy_author(meta.get("Artist", ""))[:160], "credit": meta.get("Credit", "")[:200],
        "description": meta.get("ImageDescription", "")[:240], "date": meta.get("DateTimeOriginal", "")[:40],
        "page": info.get("descriptionurl", ""), "url": info.get("thumburl") or info.get("url"),
        "original": info.get("url"),
    }


def std_width(want: int, original: int | None) -> int:
    """Maior tamanho padrão <= o pedido e < a largura original (pedir >= o original devolve o arquivo original)."""
    cap = min(want, (original - 1) if original else want)
    ok = [w for w in STD_WIDTHS if w <= cap]
    return ok[-1] if ok else STD_WIDTHS[0]


def _thumb(url: str, width: int) -> str:
    # .../thumb/a/ab/Nome.jpg/1920px-Nome.jpg -> 330px; original (sem /thumb/) fica como está
    return re.sub(r"/(\d+)px-", f"/{width}px-", url) if "/thumb/" in url else url


def search(slug: str, query: str, limit: int = 12, min_width: int = 1200, free_only: bool = False,
           sheet: bool = True) -> dict:
    project = Project(slug).require()
    data = _api({"generator": "search", "gsrsearch": f"filetype:bitmap {query}", "gsrnamespace": "6",
                 "gsrlimit": str(min(50, limit * 3)), "prop": "imageinfo", "iiprop": "url|size|mime|extmetadata",
                 "iiurlwidth": str(WIDTH), "iiextmetadatafilter": META, "iiextmetadatalanguage": "pt"})
    pages = sorted(data.get("query", {}).get("pages", []), key=lambda p: p.get("index", 0))
    found, skipped = [], {"licenca": 0, "pequena": 0, "formato": 0}
    for p in pages:
        e = _entry(p)
        if not e:
            continue
        if e["mime"] not in ("image/jpeg", "image/png", "image/webp", "image/tiff"):
            skipped["formato"] += 1
        elif free_only and not license_ok(e["license"]):
            skipped["licenca"] += 1
        elif (e["width"] or 0) < min_width:
            skipped["pequena"] += 1
        else:
            found.append(e)
        if len(found) >= limit:
            break
    sheet = _sheet(project, query, found) if found and sheet else None
    return {"project": slug, "query": query, "sheet": sheet, "skipped": skipped,
            "results": [{"n": i + 1, "title": e["title"], "size": f"{e['width']}x{e['height']}",
                         "license": e["license"], "author": e["author"][:60], "date": e["date"],
                         "description": e["description"][:120]} for i, e in enumerate(found)]}


def _sheet(project: Project, query: str, items: list[dict]) -> str:
    import cv2
    import numpy as np

    tw, th, per_row = 330, 220, 4
    tiles = []
    for i, e in enumerate(items):
        tile = np.full((th, tw, 3), 30, np.uint8)
        try:
            buf = np.frombuffer(_get(_thumb(e["url"], THUMB)), np.uint8)
            img = cv2.imdecode(buf, cv2.IMREAD_COLOR)
            if img is not None:
                h, w = img.shape[:2]
                s = min(tw / w, th / h)
                img = cv2.resize(img, (max(1, int(w * s)), max(1, int(h * s))), interpolation=cv2.INTER_AREA)
                y0, x0 = (th - img.shape[0]) // 2, (tw - img.shape[1]) // 2
                tile[y0:y0 + img.shape[0], x0:x0 + img.shape[1]] = img
        except StudioError:
            pass
        cv2.rectangle(tile, (0, 0), (46, 36), (0, 212, 255), -1)
        cv2.putText(tile, str(i + 1), (6, 28), cv2.FONT_HERSHEY_SIMPLEX, 0.9, (17, 17, 17), 2, cv2.LINE_AA)
        tiles.append(tile)
    while len(tiles) % per_row:
        tiles.append(np.full((th, tw, 3), 30, np.uint8))
    pad = lambda t: cv2.copyMakeBorder(t, 4, 4, 4, 4, cv2.BORDER_CONSTANT, value=(12, 12, 12))  # noqa: E731
    rows = [np.hstack([pad(t) for t in tiles[r:r + per_row]]) for r in range(0, len(tiles), per_row)]
    name = re.sub(r"[^a-z0-9]+", "-", query.lower()).strip("-")[:40] or "busca"
    out = project.path("previews", f"images_{name}.png")
    out.parent.mkdir(parents=True, exist_ok=True)
    cv2.imwrite(str(out), np.vstack(rows))
    return project.rel(out)


def find(slug: str, queries: list[str], limit: int = 6, sheets: bool = False) -> dict:
    """Várias buscas de uma vez (um container, sem subir o Docker a cada consulta). Saída compacta."""
    out = {}
    for q in queries:
        try:
            r = search(slug, q, limit=limit, sheet=sheets)
            out[q] = [f"{x['n']}|{x['title'][5:]}|{x['size']}|{x['date'][:10]}" for x in r["results"]]
            if sheets and r["sheet"]:
                out[q].append("sheet: " + r["sheet"])
        except StudioError as exc:
            out[q] = [f"erro: {exc}"]
    return {"project": slug, "results": out}


def fetch(slug: str, picks: list[dict]) -> dict:
    """Baixa várias de uma vez. Cada pick pode indicar uma largura menor em `width`."""
    done, failed = [], []
    for p in picks:
        try:
            title = p.get("title")
            if not title:
                res = search(slug, p["query"], limit=max(6, int(p.get("n", 1))), sheet=False)["results"]
                title = res[int(p.get("n", 1)) - 1]["title"]
            done.append(get(slug, title, p["name"], width=p.get("width", WIDTH))["file"])
        except (StudioError, IndexError, KeyError) as exc:
            failed.append({"name": p.get("name"), "erro": str(exc)[:120]})
    return {"project": slug, "fetched": done, "failed": failed}


def get(slug: str, title: str, name: str, width: int = WIDTH) -> dict:
    project = Project(slug).require()
    if not re.fullmatch(r"[a-z0-9][a-z0-9-]{0,50}", name):
        raise StudioError("--name: use minúsculas, números e hífens")
    if type(width) is not int or not 1 <= width <= WIDTH:
        raise StudioError(f"width: use uma largura inteira entre 1 e {WIDTH}")
    title = title if title.startswith("File:") else "File:" + title
    data = _api({"titles": title, "prop": "imageinfo", "iiprop": "url|size|mime|extmetadata",
                 "iiurlwidth": str(width), "iiextmetadatafilter": META, "iiextmetadatalanguage": "pt"})
    pages = data.get("query", {}).get("pages", [])
    e = _entry(pages[0]) if pages else None
    if not e:
        raise StudioError(f"arquivo não encontrado no Commons: {title}")
    sw = std_width(width, e["width"])
    if sw != width or "/thumb/" not in (e["url"] or ""):   # menor que o pedido: miniatura padrão, nunca o original
        data = _api({"titles": title, "prop": "imageinfo", "iiprop": "url|size|mime|extmetadata",
                     "iiurlwidth": str(sw), "iiextmetadatafilter": META, "iiextmetadatalanguage": "pt"})
        e = _entry(data["query"]["pages"][0]) or e
    ext = {"image/png": ".png", "image/webp": ".webp", "image/svg+xml": ".png"}.get(e["mime"], ".jpg")   # SVG: miniatura PNG
    if e["mime"] == "image/tiff":  # o Commons entrega a miniatura em JPEG
        ext = ".jpg"
    out = project.path("assets", "media", name + ext)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_bytes(_get(e["url"], timeout=120))
    author = e["author"] or e["credit"] or "autor desconhecido"
    lic = {"license": e["license"], "license_url": e["license_url"], "author": author, "source": e["page"],
           "title": e["title"], "credit_line": f"{author} · {e['license']} · Wikimedia Commons",
           "original_size": f"{e['width']}x{e['height']}", "fetched": now_iso()}
    Path(str(out) + ".license.json").write_text(json.dumps(lic, ensure_ascii=False, indent=2), encoding="utf-8")
    return {"project": slug, "file": f"projects/{slug}/assets/media/{out.name}", "license": e["license"],
            "author": author[:80], "bytes": out.stat().st_size}
