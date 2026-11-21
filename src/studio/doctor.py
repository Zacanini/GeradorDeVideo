"""`studio doctor`: inventário do ambiente de execução (dentro do container).

Cada verificação devolve status OK / WARN / FAIL. FAIL torna o exit code 1.
Nenhuma verificação faz download ou acesso à rede.
"""

from __future__ import annotations

import os
import shutil
import subprocess
from importlib import metadata
from pathlib import Path

from studio import __version__

OK, WARN, FAIL = "OK", "WARN", "FAIL"

WHISPER_REPOS = {
    "large-v3": "Systran/faster-whisper-large-v3",
    "large-v3-turbo": "mobiuslabsgmbh/faster-whisper-large-v3-turbo",
    "medium": "Systran/faster-whisper-medium",
    "small": "Systran/faster-whisper-small",
}


def _run(cmd: list[str], timeout: int = 20) -> tuple[int, str]:
    try:
        proc = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout, check=False)
        return proc.returncode, (proc.stdout or proc.stderr).strip()
    except (OSError, subprocess.TimeoutExpired) as exc:
        return -1, str(exc)


def _check(name: str, status: str, detail: str) -> dict:
    return {"name": name, "status": status, "detail": detail}


def _binary_version(name: str, cmd: list[str]) -> dict:
    if not shutil.which(cmd[0]) and not Path(cmd[0]).exists():
        return _check(name, FAIL, "não encontrado no PATH")
    code, out = _run(cmd)
    first = out.splitlines()[0] if out else ""
    return _check(name, OK if code == 0 else FAIL, first or f"exit {code}")


def _python_pkg(dist: str) -> dict:
    try:
        return _check(f"py:{dist}", OK, metadata.version(dist))
    except metadata.PackageNotFoundError:
        return _check(f"py:{dist}", FAIL, "não instalado")


def _ctranslate2_int8() -> dict:
    try:
        import ctranslate2

        types = sorted(ctranslate2.get_supported_compute_types("cpu"))
        status = OK if "int8" in types else WARN
        return _check("ctranslate2:cpu", status, "compute types: " + ", ".join(types))
    except Exception as exc:  # noqa: BLE001 - relatório, não falhar o doctor inteiro
        return _check("ctranslate2:cpu", FAIL, repr(exc))


def _chrome_headless_shell() -> dict:
    root = Path.home() / ".cache" / "puppeteer" / "chrome-headless-shell"
    found = sorted(root.rglob("chrome-headless-shell")) if root.exists() else []
    found = [p for p in found if p.is_file()]
    if not found:
        return _check("chrome-headless-shell", FAIL, f"não encontrado em {root}")
    expected = os.environ.get("CHROME_HEADLESS_SHELL", "?")
    return _check("chrome-headless-shell", OK, f"{expected} ({found[0]})")


def _whisper_model(env: str = "STUDIO_WHISPER_MODEL", default: str = "large-v3-turbo") -> dict:
    model = os.environ.get(env, default)
    try:  # tabela oficial nome->repositório do faster-whisper
        from faster_whisper.utils import _MODELS as fw_models
    except Exception:  # noqa: BLE001
        fw_models = WHISPER_REPOS
    repo = fw_models.get(model)
    hf_home = Path(os.environ.get("HF_HOME", Path.home() / ".cache" / "huggingface"))
    name = "whisper:" + ("analysis" if env == "STUDIO_WHISPER_MODEL" else "captions")
    if repo is None:
        return _check(name, WARN, f"modelo '{model}' sem repositório conhecido")
    snap_dir = hf_home / "hub" / f"models--{repo.replace('/', '--')}" / "snapshots"
    bins = list(snap_dir.rglob("model.bin")) if snap_dir.exists() else []
    if not bins:
        return _check(name, WARN, f"{model} ainda não baixado ({repo}); rode `studio models pull {model}`")
    size_gb = bins[0].stat().st_size / 1024**3
    return _check(name, OK, f"{model} presente ({size_gb:.2f} GB)")


def _mount_fstype(path: str) -> str:
    best, fstype = "", "?"
    try:
        for line in Path("/proc/mounts").read_text().splitlines():
            parts = line.split()
            if len(parts) >= 3 and path.startswith(parts[1]) and len(parts[1]) > len(best):
                best, fstype = parts[1], parts[2]
    except OSError:
        pass
    return fstype


def _workspace_fs() -> dict:
    # Repo no D: (Windows) chega via bind mount 9P/drvfs: leitura sequencial de mídia é aceitável,
    # muitos arquivos pequenos não. Temporários pesados devem ir para /scratch (volume Linux).
    fstype = _mount_fstype("/workspace")
    windows_bind = fstype in {"9p", "drvfs", "fuse.grpcfuse", "virtiofs", "cifs", "fakeowner"}
    note = " (bind do Windows: use /scratch para temporários)" if windows_bind else ""
    return _check("workspace-fs", OK, f"/workspace em {fstype}{note}")


def _memory() -> dict:
    total_kb = 0
    for line in Path("/proc/meminfo").read_text().splitlines():
        if line.startswith("MemTotal:"):
            total_kb = int(line.split()[1])
    limit = "sem limite"
    cg = Path("/sys/fs/cgroup/memory.max")
    if cg.exists():
        raw = cg.read_text().strip()
        if raw != "max":
            limit = f"{int(raw) / 1024**3:.1f} GB"
    total_gb = total_kb / 1024**2
    status = OK if total_gb >= 7.5 else WARN
    return _check("memory", status, f"VM {total_gb:.1f} GB, limite do container {limit}")


def _cpus() -> dict:
    n = len(os.sched_getaffinity(0))
    threads = os.environ.get("STUDIO_THREADS", "?")
    return _check("cpu", OK, f"{n} CPUs visíveis, STUDIO_THREADS={threads}")


def _disk(path: str, min_gb: float) -> dict:
    p = Path(path)
    if not p.exists():
        return _check(f"disk:{path}", FAIL, "não existe")
    free_gb = shutil.disk_usage(p).free / 1024**3
    writable = os.access(p, os.W_OK)
    status = OK if writable and free_gb >= min_gb else (WARN if writable else FAIL)
    return _check(f"disk:{path}", status, f"{free_gb:.1f} GB livres, gravável={writable}")


def _shm() -> dict:
    total_mb = shutil.disk_usage("/dev/shm").total / 1024**2
    return _check("/dev/shm", OK if total_mb >= 512 else WARN, f"{total_mb:.0f} MB (Chrome precisa >= 512 MB)")


def run() -> dict:
    checks = [
        _check("studio", OK, __version__),
        _binary_version("ffmpeg", ["ffmpeg", "-hide_banner", "-version"]),
        _binary_version("ffprobe", ["ffprobe", "-hide_banner", "-version"]),
        _binary_version("node", ["node", "--version"]),
        _binary_version("hyperframes", ["hyperframes", "--version"]),
        _binary_version("chromium", ["chromium", "--version"]),
        _chrome_headless_shell(),
        _python_pkg("faster-whisper"),
        _python_pkg("ctranslate2"),
        _ctranslate2_int8(),
        _whisper_model(),
        _whisper_model("STUDIO_CAPTION_MODEL", "large-v3"),
        _workspace_fs(),
        _memory(),
        _cpus(),
        _shm(),
        _disk("/workspace", 10),
        _disk("/models", 5),
        _disk("/scratch", 10),
    ]
    ok = not any(c["status"] == FAIL for c in checks)
    return {"ok": ok, "checks": checks}


def format_text(report: dict) -> str:
    width = max(len(c["name"]) for c in report["checks"])
    lines = [f"[{c['status']:<4}] {c['name']:<{width}}  {c['detail']}" for c in report["checks"]]
    lines.append("")
    lines.append("RESULTADO: " + ("OK" if report["ok"] else "FALHOU"))
    return "\n".join(lines)
