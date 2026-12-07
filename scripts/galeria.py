"""Galeria local das prévias e dos vídeos finais (roda no Windows, só biblioteca padrão do Python).

Uso: `.\\galeria` na raiz do repositório. Abre http://localhost:8765 no navegador.
Lê `projects/` e salva marcadores de postagem/rejeição em `universo-palito/publicacoes.csv`.
"""
from __future__ import annotations

import csv
import datetime
import json
import mimetypes
import os
import subprocess
import sys
import threading
import time
import urllib.request
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

ROOT = Path(__file__).resolve().parent.parent
PROJECTS = ROOT / "projects"


# Registro de publicações: uma linha por vídeo, data em cada rede onde saiu (vazio = não publicado).
# CSV simples: abre no Excel e vai para o git (é o histórico do canal).
PUB_CSV = ROOT / "universo-palito" / "publicacoes.csv"
REDES = ["youtube", "tiktok", "instagram"]
CAMPOS = ["slug", *REDES, "rejeitado", "obs"]
TRAVA = threading.Lock()


def ler_publicacoes() -> dict[str, dict]:
    if not PUB_CSV.exists():
        return {}
    with PUB_CSV.open(encoding="utf-8-sig", newline="") as f:
        return {l["slug"]: l for l in csv.DictReader(f) if l.get("slug")}


def _marcar(slug: str, campo: str, ligado: bool) -> dict:
    with TRAVA:
        tab = ler_publicacoes()
        lin = tab.setdefault(slug, {"slug": slug, **{k: "" for k in CAMPOS if k != "slug"}})
        lin[campo] = datetime.date.today().isoformat() if ligado else ""
        PUB_CSV.parent.mkdir(parents=True, exist_ok=True)
        with PUB_CSV.open("w", encoding="utf-8-sig", newline="") as f:
            w = csv.DictWriter(f, fieldnames=CAMPOS, extrasaction="ignore", delimiter=",")
            w.writeheader()
            for k in sorted(tab):
                w.writerow({c: tab[k].get(c, "") for c in CAMPOS})
        return lin.copy()


def marcar(slug: str, rede: str, ligado: bool) -> dict:
    lin = _marcar(slug, rede, ligado)
    return {k: lin.get(k, "") for k in REDES}


def marcar_rejeitado(slug: str, ligado: bool) -> dict:
    lin = _marcar(slug, "rejeitado", ligado)
    return {"rejeitado": lin.get("rejeitado", "")}


def _json(p: Path) -> dict:
    try:
        return json.loads(p.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}


def _tags(v) -> str:
    return " ".join(v) if isinstance(v, list) else (v or "")


def _videos(d: Path, slug: str) -> list[dict]:
    out = []
    for pasta, tipo in (("output", "Final"), ("previews", "Prévia")):
        for f in sorted((d / pasta).glob("*.mp4")):
            leve = f.stem.endswith(("_remoto", "_remota"))   # não pegar "terremoto"
            if f.name.startswith("_"):      # cópia de envio pelo celular, repetida
                continue
            nome = f"{tipo} leve (celular)" if leve else tipo
            st = f.stat()
            out.append({"nome": nome, "arquivo": f.name, "caminho": str(f), "mb": round(st.st_size / 1e6, 1),
                        "mtime": st.st_mtime, "leve": leve})
    out.sort(key=lambda v: (v["leve"], v["nome"] != "Final"))
    return out


def _thumb(d: Path, slug: str) -> str | None:
    for p in (d / "output" / "capa.jpg", d / "output" / f"{slug}_contact.png",
              d / "previews" / f"{slug}_previa_contact.png", d / "previews" / "storyboard.png"):
        if p.exists():
            return str(p)
    return None


def projetos() -> list[dict]:
    lista, pubs = [], ler_publicacoes()
    for d in PROJECTS.iterdir() if PROJECTS.exists() else []:
        if not d.is_dir():
            continue
        vids = _videos(d, d.name)
        if not vids:
            continue
        sc = _json(d / "plan" / "script.json")
        pub = _json(d / "output" / "publicacao.json")
        rascunho = sc.get("publicacao") or {}
        yt = pub.get("youtube") or {}
        textos = []
        if yt:
            textos.append({"rede": "YouTube", "texto": f"{yt.get('titulo', '')}\n\n{yt.get('descricao', '')}\n\n"
                                                       f"{_tags(yt.get('hashtags'))}".strip()})
        for rede, chave in (("Instagram", "instagram"), ("TikTok", "tiktok")):
            r = pub.get(chave) or {}
            if r:
                textos.append({"rede": rede, "texto": f"{r.get('legenda', '')}\n\n{_tags(r.get('hashtags'))}".strip()})
        lista.append({
            "slug": d.name,
            "titulo": yt.get("titulo") or rascunho.get("titulo") or sc.get("title") or d.name,
            "resumo": rascunho.get("resumo") or sc.get("hook") or "",
            "canal": sc.get("channel") or "outros",
            "formato": sc.get("format") or "",
            "pasta": str(d),
            "thumb": _thumb(d, d.name),
            "videos": vids,
            "textos": textos,
            "tem_final": any(v["nome"] == "Final" for v in vids) and bool(pub),
            "mtime": max(v["mtime"] for v in vids),
            "pub": {k: (pubs.get(d.name) or {}).get(k, "") for k in REDES},
            "rejeitado": (pubs.get(d.name) or {}).get("rejeitado", ""),
        })
    lista.sort(key=lambda p: -p["mtime"])
    return lista


ULTIMO = [time.time()]   # último sinal de vida da página (ou do player)


def _seguro(caminho: str) -> Path | None:
    try:
        p = Path(caminho).resolve()
    except (OSError, ValueError):
        return None
    return p if p.is_file() and PROJECTS.resolve() in p.parents else None


class H(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def _send(self, code: int, body: bytes, tipo: str):
        self.send_response(code)
        self.send_header("Content-Type", tipo)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        ULTIMO[0] = time.time()
        u = urlparse(self.path)
        if u.path in ("/api/ping", "/api/vivo"):
            return self._send(200, b"galeria", "text/plain")
        if u.path == "/":
            return self._send(200, PAGINA.encode("utf-8"), "text/html; charset=utf-8")
        if u.path == "/api/projetos":
            return self._send(200, json.dumps(projetos(), ensure_ascii=False).encode("utf-8"),
                              "application/json; charset=utf-8")
        if u.path.startswith("/arquivo/"):
            p = _seguro(parse_qs(u.query).get("p", [""])[0])
            if not p:
                return self._send(404, b"nao encontrado", "text/plain")
            return self._arquivo(p)
        self._send(404, b"nao encontrado", "text/plain")

    def _arquivo(self, p: Path):
        tam = p.stat().st_size
        tipo = mimetypes.guess_type(p.name)[0] or "application/octet-stream"
        ini, fim, code = 0, tam - 1, 200
        rng = self.headers.get("Range", "")
        if rng.startswith("bytes="):
            a, _, b = rng[6:].split(",")[0].partition("-")
            if a:
                ini, fim = int(a), (int(b) if b else tam - 1)
            elif b:
                ini = max(0, tam - int(b))
            fim = min(fim, tam - 1)
            code = 206
        self.send_response(code)
        self.send_header("Content-Type", tipo)
        self.send_header("Accept-Ranges", "bytes")
        self.send_header("Content-Length", str(fim - ini + 1))
        if code == 206:
            self.send_header("Content-Range", f"bytes {ini}-{fim}/{tam}")
        self.end_headers()
        with p.open("rb") as f:
            f.seek(ini)
            falta = fim - ini + 1
            while falta > 0:
                bloco = f.read(min(1 << 20, falta))
                if not bloco:
                    break
                self.wfile.write(bloco)
                falta -= len(bloco)

    def do_POST(self):
        u = urlparse(self.path)
        n = int(self.headers.get("Content-Length") or 0)
        dados = json.loads(self.rfile.read(n) or b"{}")
        if u.path in ("/api/publicado", "/api/rejeitado"):
            slug, rede = str(dados.get("slug", "")), dados.get("rede")
            if (u.path == "/api/publicado" and rede not in REDES) or slug in ("", ".", "..") or not (PROJECTS / slug).is_dir() or "/" in slug or "\\" in slug:
                return self._send(400, b"{}", "application/json")
            if u.path == "/api/rejeitado":
                return self._send(200, json.dumps(marcar_rejeitado(slug, bool(dados.get("ligado")))).encode(), "application/json")
            return self._send(200, json.dumps(marcar(slug, rede, bool(dados.get("ligado")))).encode(), "application/json")
        p = _seguro(dados.get("p", ""))
        if not p:
            return self._send(404, b"{}", "application/json")
        if u.path == "/api/abrir":
            os.startfile(str(p))                      # player padrão do Windows
        elif u.path == "/api/pasta":
            subprocess.Popen(["explorer", "/select,", str(p)])
        else:
            return self._send(404, b"{}", "application/json")
        self._send(200, b"{}", "application/json")

    def handle_one_request(self):
        try:
            super().handle_one_request()
        except (ConnectionResetError, ConnectionAbortedError, BrokenPipeError):
            pass                                      # o player fecha a conexão ao pular no vídeo


PAGINA = r"""<!doctype html>
<html lang="pt-BR"><head><meta charset="utf-8"><title>Galeria — Universo Palito</title>
<meta name="viewport" content="width=device-width,initial-scale=1">
<style>
:root{--bg:#111316;--card:#1b1e23;--line:#2b3037;--txt:#e9ecef;--sub:#9aa3ad;--acc:#f5b041}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--txt);font:14px/1.45 system-ui,Segoe UI,sans-serif}
header{position:sticky;top:0;z-index:2;background:var(--bg);border-bottom:1px solid var(--line);padding:10px 16px;
 display:flex;flex-direction:column;gap:8px}
.linha{display:flex;gap:10px;flex-wrap:wrap;align-items:center}
.grupo{display:flex;gap:5px;flex-wrap:wrap;align-items:center;padding-right:10px;border-right:1px solid var(--line)}
.grupo:last-child{border-right:0}.grupo>b{color:var(--sub);font-size:11px;font-weight:600;text-transform:uppercase;letter-spacing:.04em;margin-right:2px}
.chip.off{opacity:.45}.chip i{font-style:normal;font-size:11px;opacity:.75;margin-left:4px}
.tag.ag{background:#2d4a63;color:#cfe6ff}.tag.falta{background:transparent;border:1px dashed #4a525c;color:#7d8791}
h1{font-size:17px;margin:0 12px 0 0}
input{background:var(--card);border:1px solid var(--line);color:var(--txt);border-radius:8px;padding:7px 10px;width:220px}
.chip{background:var(--card);border:1px solid var(--line);color:var(--sub);border-radius:20px;padding:5px 12px;cursor:pointer}
.chip.on{color:#111;background:var(--acc);border-color:var(--acc)}
body{display:flex;flex-direction:column;height:100vh}
main{display:grid;grid-template-columns:minmax(0,1fr) min(460px,48vw);gap:0;flex:1;min-height:0}
#grade{overflow:auto;padding:16px;display:grid;grid-template-columns:repeat(auto-fill,minmax(170px,1fr));gap:14px;align-content:start;grid-auto-rows:max-content}
.c{background:var(--card);border:1px solid var(--line);border-radius:10px;overflow:hidden;cursor:pointer}
.c.sel{outline:2px solid var(--acc)}
.c img,.c .sem{width:100%;aspect-ratio:9/16;object-fit:cover;display:block;background:#000}
.c .sem{display:flex;align-items:center;justify-content:center;color:var(--sub)}
.c .t{padding:8px 9px 10px;font-weight:600;font-size:13px}
.c .m{color:var(--sub);font-size:11.5px;font-weight:400;margin-top:3px}
.tag{display:inline-block;font-size:10.5px;border-radius:4px;padding:1px 6px;margin-right:4px;background:#2c3440;color:#cfd6dd}
.tag.f{background:#1f5133;color:#b7f0c8}.tag.p{background:#4a2f72;color:#e3d2ff}
.tag.r{background:#5b2830;color:#ffced2}
.pubs{display:flex;gap:8px;flex-wrap:wrap;margin:10px 0}.pubs label{background:var(--card);border:1px solid var(--line);border-radius:8px;
 padding:7px 10px;cursor:pointer;display:flex;gap:6px;align-items:center}.pubs label.on{border-color:#9b6cff;background:#2a2040}
.pubs small{color:var(--sub)}.pubs input{width:auto;margin:0}
.pubs label.rejeitado.on{border-color:#db6c79;background:#402027}
#det{border-left:1px solid var(--line);overflow:auto;padding:16px}
#det h2{font-size:16px;margin:0 0 6px}
video{width:100%;max-height:56vh;background:#000;border-radius:8px}
.v{border:1px solid var(--line);border-radius:8px;padding:8px 10px;margin:8px 0;display:flex;flex-wrap:wrap;gap:6px;align-items:center}
.v.on{border-color:var(--acc)}
.v b{flex:1 1 100%;font-size:13px}.v small{color:var(--sub);flex:1 1 100%;word-break:break-all}
button{background:#2c3440;border:0;color:var(--txt);border-radius:6px;padding:6px 10px;cursor:pointer;font-size:12.5px}
button:hover{background:#3a4452}
.drag{cursor:grab;background:#3b3220;color:#ffd98a}
pre{white-space:pre-wrap;background:var(--card);border:1px solid var(--line);border-radius:8px;padding:10px;font:12.5px/1.45 system-ui}
.sub{color:var(--sub)}#aviso{position:fixed;bottom:16px;left:50%;transform:translateX(-50%);background:var(--acc);color:#111;
 padding:7px 14px;border-radius:8px;display:none;font-weight:600}
@media (max-width:760px){body{display:block;height:auto}main{grid-template-columns:1fr;height:auto}#det{border-left:0;border-top:1px solid var(--line)}}
</style></head><body>
<header><div class="linha"><h1>🎬 Galeria</h1><input id="q" placeholder="Buscar título ou pasta…">
<button onclick="carregar()">↻ Atualizar</button><button onclick="limpar()">Limpar filtros</button><span id="total" class="sub"></span></div>
<div class="linha" id="filtros"></div></header>
<main><section id="grade"></section><aside id="det"><p class="sub">Escolha um vídeo à esquerda.</p></aside></main>
<div id="aviso"></div>
<script>
const CAN={outros:"Outros",ciencia:"Ciência",historia:"História",filosofia:"Filosofia",tecnologia:"Tecnologia",curiosidades:"Curiosidades"};
let P=[],sel=null;
const F0={estado:"",pub:"",rede:"",canal:""};
let F=Object.assign({},F0,JSON.parse(localStorage.getItem("galeria-filtros")||"{}"));
const REDES=[["youtube","YouTube","YT"],["tiktok","TikTok","TT"],["instagram","Instagram","IG"]];
const npub=p=>REDES.filter(([k])=>p.pub[k]).length;
const HOJE=new Date().toISOString().slice(0,10);
const dm=d=>d.slice(8,10)+"/"+d.slice(5,7);
const selos=p=>(p.rejeitado?'<span class="tag r">REPROVADO</span>':'')+(!p.tem_final||p.rejeitado?REDES.filter(([k])=>p.pub[k]):REDES).map(([k,n,s])=>{const d=p.pub[k];
 if(!d)return `<span class="tag falta" title="${n}: não publicado">${s}</span>`;
 return d>HOJE?`<span class="tag ag" title="${n}: agendado para ${d}">${s} ⏱ ${dm(d)}</span>`:`<span class="tag p" title="${n}: publicado em ${d}">${s} ✓</span>`}).join("");
async function publicado(rede,ligado){const r=await fetch("/api/publicado",{method:"POST",body:JSON.stringify({slug:P_SEL.slug,rede,ligado})});
 if(!r.ok)return aviso("Não deu para salvar");P_SEL.pub=await r.json();grade();detalhe(P_SEL);aviso(ligado?"Marcado como publicado":"Desmarcado")}
async function rejeitar(ligado){const p=P_SEL;try{
 const r=await fetch("/api/rejeitado",{method:"POST",body:JSON.stringify({slug:p.slug,ligado})});
 if(!r.ok)throw new Error();p.rejeitado=(await r.json()).rejeitado;grade();if(sel===p.slug)detalhe(p);
 aviso(ligado?"Marcado como rejeitado":"Rejeição desmarcada")
 }catch(e){if(sel===p.slug)detalhe(p);aviso("Não deu para salvar")}}
const url=p=>"/arquivo/"+encodeURIComponent(p.split(/[\\/]/).pop())+"?p="+encodeURIComponent(p);
const esc=s=>(s||"").replace(/[&<>"]/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[c]));
const data=t=>new Date(t*1000).toLocaleString("pt-BR",{day:"2-digit",month:"2-digit",hour:"2-digit",minute:"2-digit"});
function aviso(t){const a=document.getElementById("aviso");a.textContent=t;a.style.display="block";setTimeout(()=>a.style.display="none",1600)}
async function copiar(t,msg){try{await navigator.clipboard.writeText(t)}catch(e){const x=document.createElement("textarea");x.value=t;document.body.append(x);x.select();document.execCommand("copy");x.remove()}aviso(msg||"Copiado")}
const post=(r,p)=>fetch(r,{method:"POST",body:JSON.stringify({p})});
async function carregar(){P=await (await fetch("/api/projetos")).json();grade();if(sel){const s=P.find(p=>p.slug===sel);if(s)detalhe(s)}}
const ESTADOS=[["","Tudo"],["final","Finais"],["previa","Prévias"],["rejeitado","Reprovados"]];
const PUBS=[["","Tanto faz"],["sim","Publicados"],["nao","Não publicados"],["agendado","Agendados"]];
const REDES_F=[["","Qualquer rede"],...REDES.map(([k,n])=>[k,n])];
function nas(p){return F.rede?[F.rede]:REDES.map(r=>r[0])}
function passa(p){
 if(F.estado){if(F.estado==="rejeitado"){if(!p.rejeitado)return false}
  else if(p.rejeitado||(F.estado==="final")!==p.tem_final)return false}
 if(F.canal&&p.canal!==F.canal)return false;
 if(F.pub){const ds=nas(p).map(k=>p.pub[k]||"");
  if(F.pub==="sim"&&!(F.rede?ds[0]:ds.some(Boolean)))return false;
  if(F.pub==="nao"&&(!p.tem_final||p.rejeitado||(F.rede?ds[0]:ds.some(Boolean))))return false;
  if(F.pub==="agendado"&&!ds.some(d=>d>HOJE))return false}
 const q=document.getElementById("q").value.toLowerCase();
 return !q||(p.titulo+" "+p.slug).toLowerCase().includes(q)}
function conta(campo,val){const v=F[campo];F[campo]=val;const n=P.filter(p=>passa(p)).length;F[campo]=v;return n}
function grupo(nome,campo,ops,rot){return `<span class="grupo"><b>${nome}</b>`+ops.map(([k,n])=>{const c=conta(campo,k);
 return `<span class="chip ${F[campo]===k?"on":""} ${c?"":"off"}" onclick="filtrar('${campo}','${k}')">${rot?rot(k,n):n}<i>${c}</i></span>`}).join("")+"</span>"}
function filtros(){const cs=[...new Set(P.map(p=>p.canal))].sort();
 document.getElementById("filtros").innerHTML=grupo("Estado","estado",ESTADOS)+grupo("Publicação","pub",PUBS)
  +(F.pub?grupo("Em","rede",REDES_F,(k,n)=>k?n:({sim:"Alguma rede",nao:"Nenhuma rede",agendado:"Qualquer rede"}[F.pub])):"")+grupo("Canal","canal",[["","Todos"],...cs.map(c=>[c,CAN[c]||c])])}
function filtrar(campo,val){F[campo]=val;if(campo==="pub"&&val==="nao"&&F.estado!=="final")F.estado="";
 localStorage.setItem("galeria-filtros",JSON.stringify(F));grade()}
function limpar(){F=Object.assign({},F0);document.getElementById("q").value="";localStorage.removeItem("galeria-filtros");grade()}
function grade(){filtros();const l=P.filter(p=>passa(p));
 document.getElementById("total").textContent=`${l.length} de ${P.length} vídeos`;
 document.getElementById("grade").innerHTML=l.map(p=>`<div class="c ${p.slug===sel?"sel":""}" onclick="escolher('${p.slug}')">
 ${p.thumb?`<img loading="lazy" src="${url(p.thumb)}">`:`<div class="sem">sem capa</div>`}
 <div class="t">${esc(p.titulo)}<div class="m">${p.tem_final?'<span class="tag f">FINAL</span>':'<span class="tag">PRÉVIA</span>'}
 ${esc(CAN[p.canal]||p.canal)} · ${data(p.mtime)}<div style="margin-top:4px">${selos(p)}</div></div></div></div>`).join("")||'<p class="sub">Nada encontrado.</p>'}
function escolher(s){sel=s;grade();detalhe(P.find(p=>p.slug===s))}
function detalhe(p){const v0=p.videos[0];
 document.getElementById("det").innerHTML=`<h2>${esc(p.titulo)}</h2>
 <div class="sub">${esc(CAN[p.canal]||p.canal)} · ${esc(p.formato)} · <code>${esc(p.slug)}</code></div>
 <p>${esc(p.resumo)}</p>
 <div class="pubs"><label class="rejeitado ${p.rejeitado?"on":""}">
 <input type="checkbox" ${p.rejeitado?"checked":""} onchange="this.disabled=true;rejeitar(this.checked)"> Rejeitado</label></div>
 <div class="pubs"><b style="flex:1 1 100%">Publicado em:</b>${REDES.map(([k,n])=>`<label class="${p.pub[k]?"on":""}">
 <input type="checkbox" ${p.pub[k]?"checked":""} onchange="publicado('${k}',this.checked)"> ${n}${p.pub[k]?` <small>${p.pub[k].split("-").reverse().join("/")}</small>`:""}</label>`).join("")}</div>
 <video id="player" controls preload="metadata" src="${url(v0.caminho)}"></video>
 ${p.videos.map((v,i)=>`<div class="v ${i?"":"on"}" data-i="${i}"><b>${esc(v.nome)} · ${v.mb} MB · ${data(v.mtime)}</b>
 <small>${esc(v.caminho)}</small>
 <button onclick="tocar(${i})">▶ Ver aqui</button><button onclick="post('/api/abrir',P_SEL.videos[${i}].caminho)">Abrir no player</button>
 <button onclick="post('/api/pasta',P_SEL.videos[${i}].caminho)">Mostrar na pasta</button>
 <button onclick="copiar(P_SEL.videos[${i}].caminho,'Caminho copiado')">Copiar caminho</button>
 <button class="drag" draggable="true" data-i="${i}" title="Arraste para a área de trabalho ou uma pasta">⇲ Arrastar</button></div>`).join("")}
 <p><button onclick="copiar(P_SEL.pasta,'Caminho da pasta copiado')">Copiar caminho da pasta</button></p>
 ${p.textos.length?p.textos.map((t,i)=>`<h3>${t.rede} <button onclick="copiar(P_SEL.textos[${i}].texto)">Copiar</button></h3><pre>${esc(t.texto)}</pre>`).join("")
 :'<p class="sub">Textos de publicação ainda não gerados (saem com o final, no <code>studio pacote</code>).</p>'}`;
 window.P_SEL=p;
 document.querySelectorAll(".drag").forEach(b=>b.addEventListener("dragstart",e=>{const v=p.videos[+b.dataset.i];
  e.dataTransfer.setData("DownloadURL","video/mp4:"+v.arquivo+":"+location.origin+url(v.caminho));
  e.dataTransfer.setData("text/plain",v.caminho)}))}
function tocar(i){document.getElementById("player").src=url(P_SEL.videos[i].caminho);document.getElementById("player").play();
 document.querySelectorAll(".v").forEach(e=>e.classList.toggle("on",+e.dataset.i===i))}
document.getElementById("q").addEventListener("input",grade);carregar();
setInterval(()=>fetch("/api/vivo").catch(()=>{}),20000);
</script></body></html>"""


def _ja_aberta(p: int) -> bool:
    try:
        with urllib.request.urlopen(f"http://127.0.0.1:{p}/api/ping", timeout=1) as r:
            return r.read() == b"galeria"
    except OSError:
        return False


def _avisa(msg: str):
    if sys.stdout:            # pythonw (atalho) não tem console
        print(msg)


def main():
    porta = next((int(a) for a in sys.argv[1:] if a.isdigit()), 8765)
    navegador = "--sem-navegador" not in sys.argv
    srv = None
    for p in range(porta, porta + 10):
        if _ja_aberta(p):     # já rodando: só abre a página de novo
            if navegador:
                webbrowser.open(f"http://localhost:{p}")
            return
        try:
            srv = ThreadingHTTPServer(("127.0.0.1", p), H)
            break
        except OSError:
            continue
    if srv is None:
        sys.exit("Nenhuma porta livre entre %d e %d" % (porta, porta + 9))
    end = f"http://localhost:{srv.server_address[1]}"
    _avisa(f"Galeria em {end}  (Ctrl+C para fechar)")
    if navegador:
        threading.Timer(0.6, webbrowser.open, [end]).start()
    if "--auto-fechar" in sys.argv:   # atalho: desliga sozinho ~3 min depois que a aba fecha
        def vigia():
            while time.time() - ULTIMO[0] < 180:
                time.sleep(15)
            srv.shutdown()
        threading.Thread(target=vigia, daemon=True).start()
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
