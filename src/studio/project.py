"""Layout de projeto, leitura/escrita de contratos e cache de etapas."""

from __future__ import annotations

import json
import os
import re
import resource
import time
from contextlib import contextmanager
from dataclasses import dataclass, field
from pathlib import Path
from typing import Iterator, TypeVar

from pydantic import BaseModel

from studio.contracts import Job, Manifest, StepRecord, now_iso
from studio.hashing import sha256_file, sha256_json

WORKSPACE = Path(os.environ.get("STUDIO_WORKSPACE", "/workspace"))
SCRATCH = Path(os.environ.get("STUDIO_SCRATCH_DIR", "/scratch"))
SLUG_RE = re.compile(r"^[a-z0-9][a-z0-9-]{0,62}$")
SUBDIRS = ("source", "analysis", "plan", "assets", "composition", "previews", "output", "logs")

M = TypeVar("M", bound=BaseModel)


class StudioError(RuntimeError):
    """Erro esperado, exibido ao usuário/agente sem traceback."""


def write_json(path: Path, data: BaseModel | dict | list) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".tmp")
    if isinstance(data, BaseModel):
        text = data.model_dump_json(indent=2)
    else:
        text = json.dumps(data, ensure_ascii=False, indent=2)
    tmp.write_text(text + "\n", encoding="utf-8")
    tmp.replace(path)  # escrita atômica


def read_model(path: Path, model: type[M]) -> M:
    return model.model_validate_json(path.read_text(encoding="utf-8"))


@dataclass
class Project:
    slug: str
    root: Path = field(init=False)

    def __post_init__(self) -> None:
        if not SLUG_RE.match(self.slug):
            raise StudioError(f"slug inválido: {self.slug!r} (use a-z, 0-9 e '-')")
        self.root = WORKSPACE / "projects" / self.slug

    # caminhos
    def path(self, *parts: str) -> Path:
        return self.root.joinpath(*parts)

    @property
    def job_path(self) -> Path:
        return self.path("job.json")

    @property
    def manifest_path(self) -> Path:
        return self.path("manifest.json")

    def scratch(self, *parts: str) -> Path:
        p = SCRATCH / "projects" / self.slug / Path(*parts) if parts else SCRATCH / "projects" / self.slug
        p.parent.mkdir(parents=True, exist_ok=True)
        return p

    def rel(self, path: Path) -> str:
        return path.relative_to(self.root).as_posix()

    # estado
    def exists(self) -> bool:
        return self.job_path.exists()

    def require(self) -> "Project":
        if not self.exists():
            raise StudioError(f"projeto '{self.slug}' não existe (rode `studio new`)")
        return self

    def job(self) -> Job:
        return read_model(self.job_path, Job)

    def save_job(self, job: Job) -> None:
        write_json(self.job_path, job)

    def source_path(self) -> Path:
        return self.path(self.job().source)

    def manifest(self) -> Manifest:
        if self.manifest_path.exists():
            return read_model(self.manifest_path, Manifest)
        return Manifest(project=self.slug)

    def save_manifest(self, manifest: Manifest) -> None:
        write_json(self.manifest_path, manifest)

    def log_path(self, step: str) -> Path:
        p = self.path("logs", f"{step}.log")
        p.parent.mkdir(parents=True, exist_ok=True)
        return p


# ── cache de etapas ───────────────────────────────────────────────────────────
_hash_memo: dict[tuple[str, int, int], str] = {}


def file_hash(path: Path) -> str:
    """sha256 com memo por (caminho, tamanho, mtime) dentro do processo."""
    st = path.stat()
    key = (str(path), st.st_size, st.st_mtime_ns)
    if key not in _hash_memo:
        _hash_memo[key] = sha256_file(path)
    return _hash_memo[key]


def cache_key(inputs: dict[str, str], params: dict, tool_versions: dict[str, str]) -> str:
    return sha256_json({"inputs": inputs, "params": params, "tools": tool_versions})


def step_is_fresh(project: Project, name: str, key: str) -> bool:
    rec = project.manifest().steps.get(name)
    if rec is None or rec.cache_key != key:
        return False
    return all(project.path(o).exists() for o in rec.outputs)


def _peak_rss_mb() -> float:
    """Maior RSS entre este processo e filhos já encerrados (Linux: ru_maxrss em KB)."""
    me = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    kids = resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss
    return round(max(me, kids) / 1024, 1)


@contextmanager
def record_step(
    project: Project,
    name: str,
    key: str,
    inputs: dict[str, str],
    params: dict,
    tool_versions: dict[str, str],
) -> Iterator[dict]:
    """Executa uma etapa e grava StepRecord no manifest se concluir sem erro.

    O bloco preenche ctx["outputs"] (caminhos relativos ao projeto) e opcionalmente ctx["notes"].
    """
    ctx: dict = {"outputs": [], "notes": ""}
    started = now_iso()
    t0 = time.monotonic()
    yield ctx
    rec = StepRecord(
        name=name,
        cache_key=key,
        inputs=inputs,
        params=params,
        outputs=ctx["outputs"],
        tool_versions=tool_versions,
        started_at=started,
        duration_s=round(time.monotonic() - t0, 2),
        peak_rss_mb=_peak_rss_mb(),
        notes=ctx["notes"],
    )
    manifest = project.manifest()
    manifest.steps[name] = rec
    project.save_manifest(manifest)
