"""`studio fetch`: baixa um vídeo por URL (YouTube e outros sites do yt-dlp) na maior resolução e cria o projeto.

Regras:
- Exige `--rights` explícito. Use só para vídeos próprios ou licenciados; a origem fica registrada em
  `job.json` (`origin`), junto com título, canal e data.
- Uma URL por vez, nunca playlist. Download vai para /scratch (disco rápido) e é movido para `source/`.
- Sem cookies/login: vídeos privados, com restrição de idade ou de membros não são suportados.
"""

from __future__ import annotations

import json
import shutil
import subprocess
import time
from pathlib import Path
from urllib.parse import urlparse

from studio.ingest import create_project
from studio.project import SCRATCH, SLUG_RE, Project, StudioError
from studio.contracts import now_iso

YTDLP = "yt-dlp"
DEFAULT_MAX_HEIGHT = 2160


def validate_url(url: str) -> str:
    u = urlparse(url.strip())
    if u.scheme not in ("http", "https") or not u.netloc:
        raise StudioError(f"URL inválida (use http/https): {url}")
    if "list=" in (u.query or "") and "v=" not in (u.query or ""):
        raise StudioError("URL de playlist não é aceita; passe a URL de um vídeo")
    return url.strip()


def format_selector(max_height: int) -> str:
    # melhor vídeo + melhor áudio; cai para arquivo único se não houver separados.
    # O limite de resolução fica no sort (`res:` = lado MENOR), que vale para vídeo vertical (4K = 2160x3840).
    return "bv*+ba/b"


def format_sort(max_res: int) -> str:
    return f"res:{max_res},fps"


def origin_from_info(info: dict, url: str) -> dict:
    keys = ("id", "title", "uploader", "channel", "channel_url", "upload_date", "duration", "license",
            "width", "height", "fps", "vcodec", "acodec", "extractor_key")
    out = {k: info.get(k) for k in keys if info.get(k) is not None}
    out["url"] = info.get("webpage_url") or url
    out["fetched_at"] = now_iso()
    return out


def fetch(url: str, slug: str, rights: str, max_height: int = DEFAULT_MAX_HEIGHT, language: str = "pt",
          notes: str = "", mode: str = "long-to-shorts") -> dict:
    url = validate_url(url)
    if not SLUG_RE.fullmatch(slug):
        raise StudioError("slug inválido: use minúsculas, números e hífens")
    if Project(slug).exists():
        raise StudioError(f"projeto '{slug}' já existe")
    if rights not in ("confirmed", "test-only"):
        raise StudioError("--rights obrigatório: confirmed (vídeo próprio/licenciado) ou test-only")

    work = SCRATCH / "fetch" / slug
    shutil.rmtree(work, ignore_errors=True)
    work.mkdir(parents=True)
    log = work / "yt-dlp.log"
    cmd = [YTDLP, "--no-playlist", "--no-progress", "--newline", "--js-runtimes", "node",
           "-f", format_selector(max_height), "-S", format_sort(max_height), "--merge-output-format", "mkv",
           "--write-info-json", "-o", str(work / "video.%(ext)s"), "--", url]
    t0 = time.monotonic()
    with log.open("w", encoding="utf-8") as fh:
        proc = subprocess.run(cmd, stdout=fh, stderr=subprocess.STDOUT, check=False)
    seconds = time.monotonic() - t0
    if proc.returncode != 0:
        tail = log.read_text(encoding="utf-8", errors="replace").splitlines()[-12:]
        raise StudioError("yt-dlp falhou:\n" + "\n".join(tail))

    info_path = work / "video.info.json"
    info = json.loads(info_path.read_text(encoding="utf-8")) if info_path.exists() else {}
    media = [p for p in work.iterdir() if p.name.startswith("video.") and p.suffix not in (".json", ".log", ".part")]
    if not media:
        raise StudioError("download terminou mas nenhum arquivo de vídeo foi encontrado")
    src = max(media, key=lambda p: p.stat().st_size)
    origin = origin_from_info(info, url)
    size_mb = round(src.stat().st_size / 1024**2, 1)
    note = (notes + " | " if notes else "") + f"baixado de {origin['url']}"
    result = create_project(slug, src, mode, rights, language, note, move=True, origin=origin)
    proj = Project(slug)
    shutil.copy2(log, proj.path("logs", "fetch.log"))
    shutil.rmtree(work, ignore_errors=True)
    result.update({"title": origin.get("title"), "uploader": origin.get("uploader"),
                   "resolution": f"{origin.get('width')}x{origin.get('height')}", "fps": origin.get("fps"),
                   "vcodec": origin.get("vcodec"), "size_mb": size_mb, "download_seconds": round(seconds, 1)})
    return result

