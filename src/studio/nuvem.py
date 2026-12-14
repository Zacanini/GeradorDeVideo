"""`studio nuvem`: GPU alugada na RunPod para as etapas pesadas (voz, transcrição, render, ferramentas de GPU).

Exceção paga autorizada pelo usuário em 2026-12-13 (AGENTS regra 8). O controle fica no PC; a RunPod é uma máquina
que se liga, usa e desliga:

    studio nuvem chave                      # gera o par SSH local (.nuvem/), uma vez
    studio nuvem gpus                       # placas disponíveis e preço/hora
    studio nuvem ligar --gpu "NVIDIA GeForce RTX 4090" --minutos 90
    studio nuvem enviar <slug> [--modelos]  # código + projeto (+ /models/kokoro)
    studio nuvem rodar -- narrate <slug>    # roda `studio ...` lá, em segundo plano, com log
    studio nuvem log                        # final do log do último comando
    studio nuvem trazer <slug>              # resultados de volta (nunca mexe em source/)
    studio nuvem desligar                   # encerra a máquina (recusa se há resultado não trazido)

Rede: o estúdio roda sem internet por padrão; para estes comandos use `$env:STUDIO_NETWORK_MODE='bridge'`.

Segurança de custo: todo Pod nasce com `stopAt` (a RunPod para a máquina no prazo, mesmo com o PC desligado),
e `desligar` apaga o Pod, que então não cobra mais nada. A chave da API fica em `.env` (`RUNPOD_API_KEY`), fora do git;
o estado do Pod atual fica em `.nuvem/pod.json`.

API: REST v2 (https://api.runpod.io/v2), conferida na documentação em 2026-12-13.
"""

from __future__ import annotations

import hashlib
import json
import os
import re
import shlex
import shutil
import subprocess
import time
import urllib.error
import urllib.request
import uuid
from datetime import datetime, timedelta, timezone
from pathlib import Path

from studio.project import WORKSPACE, StudioError

API = "https://api.runpod.io/v2"
IMAGEM_PADRAO = "ghcr.io/zacanini/video-studio-nuvem:latest"
DIR = WORKSPACE / ".nuvem"
ESTADO = DIR / "pod.json"
CHAVE = DIR / "id_ed25519"
REMOTO = "/workspace"
# o que vai do repositório para a máquina (projetos vão um a um, nunca a pasta inteira)
EXCLUIR = [".git", "inbox", "projects", "models", ".data", ".nuvem", ".env", "node_modules", "__pycache__",
           ".pytest_cache", ".tmp", "*.mp4", "*.mov", "*.mkv", "*.webm"]


# ── API ──────────────────────────────────────────────────────────────────────────────────────────────────────

def chave_api() -> str:
    if os.environ.get("RUNPOD_API_KEY"):
        return os.environ["RUNPOD_API_KEY"].strip()
    env = WORKSPACE / ".env"
    if env.exists():
        for linha in env.read_text(encoding="utf-8-sig").splitlines():
            nome, _, valor = linha.partition("=")
            if nome.strip() == "RUNPOD_API_KEY" and valor.strip():
                return valor.strip().strip('"').strip("'")
    raise StudioError("falta RUNPOD_API_KEY no .env da raiz do repositório (a chave é criada no site da RunPod)")


def _req(metodo: str, caminho: str, corpo: dict | None = None, cabecalhos: dict | None = None):
    dados = json.dumps(corpo).encode() if corpo is not None else None
    req = urllib.request.Request(API + caminho, data=dados, method=metodo)
    req.add_header("Authorization", f"Bearer {chave_api()}")
    req.add_header("Content-Type", "application/json")
    for k, v in (cabecalhos or {}).items():
        req.add_header(k, v)
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            texto = r.read().decode()
    except urllib.error.HTTPError as e:
        raise StudioError(f"RunPod {metodo} {caminho}: HTTP {e.code} {e.read().decode(errors='replace')[:400]}")
    return json.loads(texto) if texto.strip() else None


def _carregar() -> dict:
    if not ESTADO.exists():
        raise StudioError("nenhuma máquina ligada (use `studio nuvem ligar`)")
    return json.loads(ESTADO.read_text(encoding="utf-8"))


def _salvar(estado: dict) -> None:
    DIR.mkdir(exist_ok=True)
    ESTADO.write_text(json.dumps(estado, ensure_ascii=False, indent=2), encoding="utf-8")


def _agora() -> datetime:
    return datetime.now(timezone.utc).replace(microsecond=0)


def _iso(t: datetime) -> str:
    return t.strftime("%Y-%m-%dT%H:%M:%SZ")


# ── comandos ─────────────────────────────────────────────────────────────────────────────────────────────────

def gpus() -> list[dict]:
    """Placas NVIDIA da Secure Cloud com estoque, da mais barata à mais cara (US$/hora, preço da API)."""
    dados = _req("GET", "/catalog/gpus?include=AVAILABILITY&product=POD")
    saida = []
    for g in dados.get("gpus", []):
        preco = (g.get("price") or {}).get("secure")
        if g.get("manufacturer") != "NVIDIA" or not g.get("secure") or not preco or g.get("availability") == "NONE":
            continue
        saida.append({"id": g["id"], "usd_hora": preco, "vram_gb": g.get("memory"), "vcpu_min": g.get("minVcpuCount"),
                      "ram_gb_min": g.get("minRam"), "estoque": g.get("availability"),
                      "datacenters": [d["id"] for d in g.get("dataCenters", []) if d.get("availability") != "NONE"]})
    return sorted(saida, key=lambda g: g["usd_hora"])


def chave() -> dict:
    """Par SSH próprio do estúdio. A pública vai para o Pod pela variável PUBLIC_KEY; a privada nunca sai do PC."""
    DIR.mkdir(exist_ok=True)
    if not CHAVE.exists():
        subprocess.run(["ssh-keygen", "-q", "-t", "ed25519", "-N", "", "-C", "studio-nuvem", "-f", str(CHAVE)],
                       check=True)
    return {"publica": CHAVE.with_suffix(".pub").read_text().strip(), "privada": str(CHAVE)}


def corpo_pod(gpu: str, minutos: int, imagem: str, disco: int, nuvem: str, publica: str,
              registro: str = "", agora: datetime | None = None) -> dict:
    if not 10 <= minutos <= 600:
        raise StudioError("--minutos entre 10 e 600 (prazo máximo da máquina)")
    corpo = {
        "name": f"studio-{(agora or _agora()):%Y%m%d-%H%M}",
        "image": imagem,
        "gpu": {"id": gpu, "count": 1},
        "cloud": nuvem,
        "disk": disco,
        "ports": ["22/tcp"],
        # vigia dentro do Pod: se ficar 15 min sem trabalho nem SSH, a própria máquina se apaga (docker/cloud/vigia.sh)
        "env": {"PUBLIC_KEY": publica, "VIGIA_MIN": os.environ.get("STUDIO_NUVEM_VIGIA_MIN", "15")},
        "stopAt": _iso((agora or _agora()) + timedelta(minutes=minutos)),
        "restarts": {"policy": "NEVER"},
    }
    if registro:
        corpo["registry"] = registro
    return corpo


def ligar(gpu: str, minutos: int = 90, imagem: str = "", disco: int = 80, nuvem: str = "SECURE",
          esperar: int = 900) -> dict:
    if ESTADO.exists():
        raise StudioError(f"já há uma máquina registrada ({_carregar()['id']}); use `estado` ou `desligar`")
    corpo = corpo_pod(gpu, minutos, imagem or os.environ.get("STUDIO_NUVEM_IMAGEM", IMAGEM_PADRAO), disco, nuvem,
                      chave()["publica"], os.environ.get("RUNPOD_REGISTRY_ID", ""))
    pod = _req("POST", "/pods", corpo, {"Idempotency-Key": uuid.uuid4().hex})
    estado = {"id": pod["id"], "gpu": gpu, "ligado_em": _iso(_agora()), "para_em": corpo["stopAt"],
              "ultimo_rodar": None, "ultimo_trazer": None}
    _salvar(estado)
    fim = time.monotonic() + esperar
    while time.monotonic() < fim:
        info = _req("GET", f"/pods/{pod['id']}")
        direto = (info.get("ssh") or {}).get("direct")
        if info.get("status") == "RUNNING" and direto:
            estado.update(host=direto["host"], porta=int(direto["port"]))
            _salvar(estado)
            return {**estado, "status": "RUNNING"}
        time.sleep(10)
    return {**estado, "status": "ainda subindo (rode `studio nuvem estado`)"}


def estado() -> dict:
    est = _carregar()
    info = _req("GET", f"/pods/{est['id']}")
    direto = (info.get("ssh") or {}).get("direct")
    if info.get("status") == "RUNNING" and direto:
        est.update(host=direto["host"], porta=int(direto["port"]))
        _salvar(est)
    custo = info.get("costPerHr") or info.get("adjustedCostPerHr")
    return {**est, "status": info.get("status"), "custo_hora": custo}


def _ssh_base(est: dict) -> list[str]:
    if not est.get("host"):
        raise StudioError("a máquina ainda não tem SSH pronto (rode `studio nuvem estado`)")
    # chave numa pasta Linux com permissão 600 (no disco do Windows o ssh recusa a chave)
    priv = Path(os.environ.get("TMPDIR", "/tmp")) / "nuvem_id_ed25519"
    shutil.copyfile(CHAVE, priv)
    priv.chmod(0o600)
    return ["ssh", "-i", str(priv), "-p", str(est["porta"]), "-o", "StrictHostKeyChecking=accept-new",
            "-o", f"UserKnownHostsFile={priv.parent / 'nuvem_known_hosts'}", "-o", "ServerAliveInterval=30"]


def _rsync(est: dict, origem: str, destino: str, excluir: list[str]) -> None:
    ssh = " ".join(shlex.quote(a) for a in _ssh_base(est))
    # pastas no disco do Windows não aceitam ajuste de data/permissão: sem isso o rsync sai com código 23
    cmd = ["rsync", "-az", "--partial", "--omit-dir-times", "--no-perms", "-e", ssh] + \
        [f"--exclude={x}" for x in excluir] + [origem, destino]
    subprocess.run(cmd, check=True)


def _remoto(est: dict, comando: str) -> subprocess.CompletedProcess:
    alvo = f"root@{est['host']}"
    return subprocess.run(_ssh_base(est) + [alvo, f". /etc/profile.d/studio.sh && cd {REMOTO} && {comando}"],
                          capture_output=True, text=True)


def midia_usada(slug: str) -> list[Path]:
    """Arquivos da library/ citados no plano do projeto (trilhas, B-roll, vozes), com o .license.json ao lado.

    Galerias e amostras nunca vão: só o que o vídeo usa. Os efeitos sonoros (library/sfx) o próprio estúdio gera.
    """
    plano = WORKSPACE / "projects" / slug / "plan"
    achados: set[Path] = set()
    for f in plano.rglob("*") if plano.is_dir() else []:
        if f.is_file() and f.suffix in (".json", ".html", ".md", ".py", ".txt") and f.stat().st_size < 20_000_000:
            for m in re.finditer(r"library/[\w./\-]+", f.read_text(encoding="utf-8", errors="ignore")):
                p = WORKSPACE / m.group(0).rstrip(".")
                if p.is_file() and not p.name.endswith(".license.json"):
                    achados.add(p)
                    lic = p.with_name(p.name + ".license.json")
                    if lic.is_file():
                        achados.add(lic)
    return sorted(achados)


def fonte_publica(arq: Path) -> str:
    """Link de origem (http/https) registrado no .license.json, se houver."""
    lic = arq.with_name(arq.name + ".license.json")
    if not lic.is_file():
        return ""
    try:
        src = json.loads(lic.read_text(encoding="utf-8")).get("source", "")
    except (ValueError, OSError):
        return ""
    return src if isinstance(src, str) and src.startswith(("http://", "https://")) else ""


def _sha256(arq: Path) -> str:
    h = hashlib.sha256()
    with arq.open("rb") as f:
        for bloco in iter(lambda: f.read(1 << 20), b""):
            h.update(bloco)
    return h.hexdigest()


def enviar(slug: str = "", modelos: bool = False) -> dict:
    """Código sempre (sem library/); com projeto, o projeto e só a mídia que ele cita.

    Mídia com link público é baixada lá, pela internet do datacenter, e conferida pelo hash; o resto sobe do PC.
    """
    est = _carregar()
    alvo = f"root@{est['host']}"
    _rsync(est, f"{WORKSPACE}/", f"{alvo}:{REMOTO}/", EXCLUIR + ["library"])
    saida: dict = {"codigo": True, "modelos": modelos}
    if slug:
        proj = WORKSPACE / "projects" / slug
        if not proj.is_dir():
            raise StudioError(f"projeto não existe: {slug}")
        _remoto(est, f"mkdir -p projects/{shlex.quote(slug)}")
        _rsync(est, f"{proj}/", f"{alvo}:{REMOTO}/projects/{slug}/", ["output/*.mp4", "previews/*.mp4", "logs"])
        baixados, subir = [], []
        for arq in midia_usada(slug):
            rel = arq.relative_to(WORKSPACE).as_posix()
            src = fonte_publica(arq)
            if src:
                d = shlex.quote(f"{REMOTO}/{rel}")
                r = _remoto(est, f"mkdir -p \"$(dirname {d})\" && curl -fsSL --max-time 180 -o {d} {shlex.quote(src)}"
                                 f" && sha256sum {d}")
                if r.returncode == 0 and r.stdout.split()[:1] == [_sha256(arq)]:
                    baixados.append(rel)
                    continue
            subir.append(rel)
        if subir:
            lista = Path(os.environ.get("TMPDIR", "/tmp")) / "nuvem_midia.txt"
            lista.write_text("\n".join(subir) + "\n", encoding="utf-8")
            ssh = " ".join(shlex.quote(a) for a in _ssh_base(est))
            subprocess.run(["rsync", "-az", "--partial", "-e", ssh, f"--files-from={lista}",
                            f"{WORKSPACE}/", f"{alvo}:{REMOTO}/"], check=True)
        saida.update(projeto=slug, midia_baixada_na_fonte=baixados, midia_enviada=subir)
    if modelos:
        _rsync(est, "/models/kokoro/", f"{alvo}:/models/kokoro/", [])
    return saida


def comando_remoto(args: list[str], quando: datetime | None = None, script: bool = False) -> tuple[str, str]:
    """Linha de shell que roda `studio <args>` (ou `bash <script do repo> <args>`) em segundo plano no Pod.

    Cada argumento vai citado (regra 7). Scripts só de dentro do repositório (`docker/cloud/...`).
    """
    if not args:
        raise StudioError("diga o comando: studio nuvem rodar -- <comando do studio>")
    if script and (args[0].startswith("/") or ".." in Path(args[0]).parts or not args[0].endswith(".sh")):
        raise StudioError("script: caminho .sh relativo ao repositório (ex.: docker/cloud/vozes/teste.sh)")
    log = f"logs/nuvem-{(quando or _agora()):%Y%m%d-%H%M%S}.log"
    linha = " ".join(shlex.quote(a) for a in (["bash", *args] if script else ["python", "-m", "studio", *args]))
    return log, f"mkdir -p logs && nohup {linha} > {log} 2>&1 < /dev/null & echo $!"


def rodar(args: list[str], script: bool = False) -> dict:
    est = _carregar()
    log, linha = comando_remoto(args, script=script)
    r = _remoto(est, linha)
    if r.returncode:
        raise StudioError(f"falhou ao iniciar: {r.stderr[-400:]}")
    est.update(ultimo_rodar=_iso(_agora()), log=log, pid=r.stdout.strip())
    _salvar(est)
    return {"rodando": args, "log": log, "pid": est["pid"]}


def log(linhas: int = 30) -> dict:
    est = _carregar()
    if not est.get("log"):
        raise StudioError("nenhum comando rodado ainda")
    r = _remoto(est, f"tail -n {int(linhas)} {shlex.quote(est['log'])}; "
                     f"kill -0 {int(est.get('pid') or 0)} 2>/dev/null && echo '[rodando]' || echo '[terminou]'")
    return {"log": est["log"], "final": r.stdout}


def esperar(minutos: int = 40, intervalo: int = 30) -> dict:
    """Espera o último `rodar`/`script` terminar (processo encerrado), para trazer e desligar sem deixar a GPU ociosa."""
    fim = time.monotonic() + minutos * 60
    while True:
        r = log(15)
        if "[terminou]" in r["final"] or time.monotonic() > fim:
            return {**r, "terminou": "[terminou]" in r["final"]}
        time.sleep(intervalo)


def trazer(slug: str) -> dict:
    est = _carregar()
    destino = WORKSPACE / "projects" / slug
    destino.mkdir(parents=True, exist_ok=True)
    # source/ é somente leitura (regra 1): nunca volta por cima do original
    _rsync(est, f"root@{est['host']}:{REMOTO}/projects/{slug}/", f"{destino}/", ["source"])
    est["ultimo_trazer"] = _iso(_agora())
    _salvar(est)
    return {"trazido": slug, "para": str(destino)}


def tarefa(slug: str, args: list[str], gpu: str, minutos: int = 45, script: bool = False, disco: int = 60,
           modelos: bool = False) -> dict:
    """Ciclo inteiro num processo só: ligar → enviar → rodar → esperar → trazer → APAGAR a máquina.

    O desligamento não depende de ninguém acompanhar: o `finally` apaga o Pod mesmo com erro, timeout ou Ctrl+C.
    Se o próprio PC cair, o `stopAt` (prazo da RunPod) e o vigia dentro do Pod param a máquina.
    """
    inicio = _agora()
    resumo: dict = {"projeto": slug, "comando": args, "gpu": gpu}
    try:
        ligado = ligar(gpu, minutos, disco=disco)
        if ligado.get("status") != "RUNNING":
            raise StudioError("a máquina não subiu a tempo")
        enviar(slug, modelos=modelos)
        rodar(args, script=script)
        r = esperar(minutos)
        resumo.update(terminou=r["terminou"], log_final=r["final"][-1500:])
        for tentativa in (1, 2):
            try:
                trazer(slug)
                resumo["trazido"] = True
                break
            except (subprocess.CalledProcessError, StudioError) as e:
                resumo["erro_trazer"] = str(e)[-300:]
    finally:
        if ESTADO.exists():
            desligar(forcar=True)
        fim = _agora()
        resumo.update(ligado_em=_iso(inicio), desligado_em=_iso(fim),
                      minutos_ligado=round((fim - inicio).total_seconds() / 60, 1))
        DIR.mkdir(exist_ok=True)
        with (DIR / "historico.jsonl").open("a", encoding="utf-8") as h:
            h.write(json.dumps(resumo, ensure_ascii=False) + "\n")
    return resumo


def desligar(forcar: bool = False) -> dict:
    est = _carregar()
    pendente = est.get("ultimo_rodar") and (not est.get("ultimo_trazer") or est["ultimo_trazer"] < est["ultimo_rodar"])
    if pendente and not forcar:
        raise StudioError("há resultado não trazido desde o último `rodar`; rode `trazer` antes ou use --forcar")
    try:
        _req("DELETE", f"/pods/{est['id']}")
    except StudioError as e:
        if "404" not in str(e):
            raise
    ESTADO.unlink()
    return {"desligado": est["id"], "ligado_em": est.get("ligado_em")}
