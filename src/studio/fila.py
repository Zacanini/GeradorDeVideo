"""Fila de produção: a parte mecânica (voz, storyboard, prévia, final, pacote) roda em sequência, um vídeo por vez,
enquanto o agente escreve o próximo roteiro. Sem subagentes: o agente principal enfileira e acompanha.

- `studio fila add <slug> [--etapas narrate,storyboard,preview,leve]`: cria um trabalho (um arquivo por trabalho em
  `.data/fila/`, gravado de forma atômica).
- `studio fila run [--esperar 300]`: o trabalhador. Pega o trabalho pendente mais antigo, roda as etapas em ordem
  (cada uma é um `python -m studio ...` à parte) e para no primeiro problema. Sem trabalho, espera `--esperar`
  segundos por um novo e sai. Um trabalhador por vez (renders lado a lado travam).
- `studio fila status` / `studio fila cancel <id>`.

Eventos (uma linha cada) em `.data/fila/eventos.log`, para acompanhar com Monitor:
`PRONTO <slug> <etapa>` (revisar: com o veredito), `REVISAR <slug> storyboard: ...`, `ERRO <slug> <etapa>: ...`, `FIM <slug>`, `PARADO`.
A etapa `storyboard` é um portão: com `layout_problems`, zona segura ruim ou alerta de sincronia, o trabalho para em
"revisar" e a prévia não é renderizada; corrija o roteiro e enfileire de novo.
"""

from __future__ import annotations

import json
import os
import subprocess
import sys
import time
from datetime import datetime
from pathlib import Path

from studio.project import WORKSPACE, Project, StudioError

DIR = WORKSPACE / ".data" / "fila"
ETAPAS = ("narrate", "storyboard", "preview", "revisar", "final", "pacote", "leve")
PADRAO = ("narrate", "storyboard", "preview", "revisar", "leve")
VIVO_S = 90          # sem batimento há mais que isso, o trabalhador é dado como parado


def _agora() -> str:
    return datetime.now().isoformat(timespec="seconds")


def _grava(p: Path, data: dict) -> None:
    tmp = p.with_suffix(".tmp")
    tmp.write_text(json.dumps(data, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    os.replace(tmp, p)


def _le(p: Path) -> dict | None:
    try:
        return json.loads(p.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None


def _trabalhos() -> list[tuple[Path, dict]]:
    DIR.mkdir(parents=True, exist_ok=True)
    out = []
    for p in sorted(DIR.glob("t*.json")):
        d = _le(p)
        if d:
            out.append((p, d))
    return out


def _evento(linha: str) -> None:
    DIR.mkdir(parents=True, exist_ok=True)
    with (DIR / "eventos.log").open("a", encoding="utf-8") as f:
        f.write(f"{datetime.now():%H:%M} {linha}\n")


def trabalhador_vivo() -> bool:
    d = _le(DIR / "vivo.json")
    return bool(d) and time.time() - d.get("batida", 0) < VIVO_S


def add(slug: str, etapas: list[str] | None = None) -> dict:
    Project(slug).require()
    etapas = list(etapas or PADRAO)
    ruins = [e for e in etapas if e not in ETAPAS]
    if ruins:
        raise StudioError(f"etapa desconhecida: {', '.join(ruins)} (use {', '.join(ETAPAS)})")
    if "preview" in etapas and "final" in etapas:
        raise StudioError("prévia e final no mesmo trabalho: o final só sai depois do ok do usuário")
    for _, d in _trabalhos():
        if d["slug"] == slug and d["estado"] in ("pendente", "rodando"):
            raise StudioError(f"{slug} já está na fila ({d['id']}, {d['estado']})")
    tid = f"t{datetime.now():%Y%m%d%H%M%S%f}"[:21]
    job = {"id": tid, "slug": slug, "etapas": etapas, "estado": "pendente", "criado": _agora(), "resultados": {}}
    _grava(DIR / f"{tid}.json", job)
    pend = sum(1 for _, d in _trabalhos() if d["estado"] == "pendente")
    return {"id": tid, "slug": slug, "etapas": etapas, "na_frente": pend - 1, "trabalhador_rodando": trabalhador_vivo(),
            "dica": None if trabalhador_vivo() else "inicie o trabalhador em segundo plano: studio fila run"}


def cancel(tid: str) -> dict:
    p = DIR / f"{tid}.json"
    d = _le(p)
    if not d:
        raise StudioError(f"trabalho {tid} não existe")
    if d["estado"] != "pendente":
        raise StudioError(f"{tid} está {d['estado']}: só dá para cancelar pendente")
    d["estado"] = "cancelado"
    _grava(p, d)
    return {"id": tid, "estado": "cancelado"}


def _resumo(etapa: str, d: dict) -> tuple[dict, str | None]:
    """Guarda só o que importa de cada etapa e diz se o trabalho deve parar (motivo)."""
    if etapa == "narrate":
        return {"duracao_s": round((d.get("duration_ms") or 0) / 1000, 1)}, None
    if etapa == "storyboard":
        sz = d.get("safe_zones") or {}
        r = {"duracao_s": d.get("duration_s"), "layout": d.get("layout_problems") or [],
             "zona_segura_ok": sz.get("ok", True), "sync": (d.get("sync") or {}).get("alertas") or [],
             "persona": d.get("persona_alertas") or [], "storyboard": d.get("storyboard") or d.get("output"),
             # mapa novo: trecho parado, território em foco sem pintura, bandeira que não baixou
             "mapa_parado": d.get("mapa_parado") or [],
             "mapa_bloqueios": (d.get("mapa_direcao") or {}).get("bloqueios") or [],
             "bandeiras_faltando": (d.get("bandeiras_faltando") or {}).get("itens") or []}
        motivo = []
        if r["layout"]:
            motivo.append(f"{len(r['layout'])} problema(s) de layout")
        if not r["zona_segura_ok"]:
            motivo.append("zona segura")
        if r["sync"]:
            motivo.append(f"{len(r['sync'])} alerta(s) de sincronia")
        if r["mapa_parado"]:
            motivo.append(f"{len(r['mapa_parado'])} trecho(s) de mapa parado")
        if r["mapa_bloqueios"]:
            motivo.append(f"{len(r['mapa_bloqueios'])} território(s) em foco sem pintura")
        if r["bandeiras_faltando"]:
            motivo.append("bandeiras faltando (studio geo flags com rede)")
        return r, ("; ".join(motivo) or None)
    if etapa in ("preview", "final"):
        r = {k: d.get(k) for k in ("output", "qc_ok", "failed_checks", "notes", "cached")}
        return r, (f"QC falhou: {', '.join(d.get('failed_checks') or [])}" if d.get("qc_ok") is False else None)
    if etapa == "revisar":   # o relatório não para a fila: o agente lê e decide (corrigir ou aprovar)
        return {"veredito": d.get("veredito"), "problemas": len(d.get("problemas") or []),
                "avisos": len(d.get("avisos") or []), "relatorio": "previews/revisao.json", "quadros": d.get("quadros")}, None
    if etapa == "pacote":
        return {"capa": d.get("capa"), "textos": d.get("textos"), "alertas": d.get("alertas") or []}, None
    return d, None


def _leve(slug: str, origem: str) -> dict:
    pr = Project(slug)
    if origem == "final":
        src, dst = pr.path("output", f"{slug}.mp4"), pr.path("output", f"{slug}_remoto.mp4")
    else:
        src, dst = pr.path("previews", f"{slug}_previa.mp4"), pr.path("previews", "_previa_remota.mp4")
    if not src.exists():
        raise StudioError(f"sem vídeo para a cópia leve: {pr.rel(src)}")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(src), "-vf", "scale=480:854", "-c:v", "libx264", "-crf", "28",
                    "-preset", "veryfast", "-c:a", "aac", "-b:a", "96k", "-movflags", "+faststart", str(dst)],
                   check=True, capture_output=True, timeout=600)
    return {"output": pr.rel(dst), "mb": round(dst.stat().st_size / 1e6, 1)}


def _roda(slug: str, etapa: str, etapas: list[str], log: Path) -> dict:
    if etapa == "leve":
        return _leve(slug, "final" if "final" in etapas else "preview")
    args = {"narrate": ["narrate", slug], "storyboard": ["storyboard", slug],
            "preview": ["produce", slug, "--preview"], "final": ["produce", slug], "pacote": ["pacote", slug],
            "revisar": ["revisar", slug] + (["--final"] if "final" in etapas else [])}[etapa]
    with log.open("a", encoding="utf-8") as lf:
        lf.write(f"\n== {_agora()} {' '.join(args)}\n")
        lf.flush()
        p = subprocess.run([sys.executable, "-m", "studio", *args], stdout=subprocess.PIPE, stderr=lf, text=True,
                           encoding="utf-8", errors="replace")
    out = p.stdout or ""
    if p.returncode != 0:
        raise StudioError((out.strip().splitlines() or [f"saiu com código {p.returncode}"])[-1][:300])
    i = out.find("{")
    try:
        return json.loads(out[i:]) if i >= 0 else {}
    except ValueError:
        return {"saida": out[-500:]}


def run(esperar: int = 300) -> dict:
    if trabalhador_vivo():
        raise StudioError("já há um trabalhador rodando (renders lado a lado travam)")
    DIR.mkdir(parents=True, exist_ok=True)
    for p, d in _trabalhos():                 # trabalho que ficou "rodando" de um trabalhador que morreu volta à fila
        if d["estado"] == "rodando":
            d["estado"] = "pendente"
            _grava(p, d)
    feitos, ocioso = [], time.time()
    stop = {"v": False}

    def batida(slug: str = "", etapa: str = ""):
        _grava(DIR / "vivo.json", {"pid": os.getpid(), "batida": time.time(), "slug": slug, "etapa": etapa})

    import threading

    def pulso():
        while not stop["v"]:
            d = _le(DIR / "vivo.json") or {}
            batida(d.get("slug", ""), d.get("etapa", ""))
            time.sleep(20)

    batida()
    threading.Thread(target=pulso, daemon=True).start()
    try:
        while True:
            pend = [(p, d) for p, d in _trabalhos() if d["estado"] == "pendente"]
            if not pend:
                if time.time() - ocioso > esperar:
                    break
                time.sleep(5)
                continue
            p, job = pend[0]
            job.update(estado="rodando", inicio=_agora())
            _grava(p, job)
            log = DIR / f"{job['id']}.log"
            for etapa in job["etapas"]:
                batida(job["slug"], etapa)
                t0 = time.monotonic()
                try:
                    res = _roda(job["slug"], etapa, job["etapas"], log)
                    resumo, motivo = _resumo(etapa, res)
                except Exception as exc:  # noqa: BLE001 - qualquer falha vira estado do trabalho
                    resumo, motivo = {"erro": str(exc)[:400]}, None
                    job["resultados"][etapa] = {**resumo, "segundos": round(time.monotonic() - t0)}
                    job.update(estado="erro", erro=f"{etapa}: {str(exc)[:300]}")
                    _evento(f"ERRO {job['slug']} {etapa}: {str(exc)[:200]}")
                    break
                job["resultados"][etapa] = {**resumo, "segundos": round(time.monotonic() - t0)}
                _grava(p, job)
                if motivo:
                    job.update(estado="revisar", erro=f"{etapa}: {motivo}")
                    _evento(f"REVISAR {job['slug']} {etapa}: {motivo}")
                    break
                _evento(f"PRONTO {job['slug']} {etapa}" + (f" {resumo.get('veredito')} ({resumo.get('problemas')} problema(s))"
                                                           if etapa == "revisar" else ""))
            else:
                job["estado"] = "ok"
                _evento(f"FIM {job['slug']}")
            job["fim"] = _agora()
            _grava(p, job)
            feitos.append({"id": job["id"], "slug": job["slug"], "estado": job["estado"]})
            batida()
            ocioso = time.time()
    finally:
        stop["v"] = True
        (DIR / "vivo.json").unlink(missing_ok=True)
        _evento("PARADO")
    return {"feitos": feitos}


def status(n: int = 20) -> dict:
    jobs = [d for _, d in _trabalhos()]
    w = _le(DIR / "vivo.json") if trabalhador_vivo() else None
    lista = []
    for d in jobs[-n:]:
        seg = sum(r.get("segundos", 0) for r in d.get("resultados", {}).values())
        lista.append({"id": d["id"], "slug": d["slug"], "estado": d["estado"], "etapas": d["etapas"],
                      "feitas": list(d.get("resultados", {})), "minutos": round(seg / 60, 1),
                      **({"erro": d["erro"]} if d.get("erro") else {}),
                      **({"resultados": d["resultados"]} if d["estado"] in ("revisar", "erro") else {})})
    return {"trabalhador": ({"rodando": True, "slug": w.get("slug"), "etapa": w.get("etapa")} if w else {"rodando": False}),
            "pendentes": sum(1 for d in jobs if d["estado"] == "pendente"), "trabalhos": lista}
