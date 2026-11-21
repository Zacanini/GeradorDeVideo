"""Hashes estáveis para arquivos e parâmetros (chave de cache)."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

_CHUNK = 4 * 1024 * 1024


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        while chunk := fh.read(_CHUNK):
            h.update(chunk)
    return h.hexdigest()


def sha256_json(data: object) -> str:
    """Hash de parâmetros: JSON canônico (chaves ordenadas, sem espaços)."""
    canonical = json.dumps(data, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
    return hashlib.sha256(canonical.encode("utf-8")).hexdigest()
