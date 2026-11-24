"""Galeria local das prévias e dos vídeos finais (roda no Windows, só biblioteca padrão do Python).

Uso: `.\\galeria` na raiz do repositório. Abre http://localhost:8765 no navegador.
Só lê `projects/`; as únicas ações são abrir o vídeo no player do Windows e mostrar o arquivo no Explorer.
"""
from __future__ import annotations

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
            leve = "remot" in f.name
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
    lista = []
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
header{position:sticky;top:0;z-index:2;background:var(--bg);border-bottom:1px solid var(--line);padding:12px 16px;
 display:flex;gap:10px;flex-wrap:wrap;align-items:center}
h1{font-size:17px;margin:0 12px 0 0}
input{background:var(--card);border:1px solid var(--line);color:var(--txt);border-radius:8px;padding:7px 10px;width:220px}
.chip{background:var(--card);border:1px solid var(--line);color:var(--sub);border-radius:20px;padding:5px 12px;cursor:pointer}
.chip.on{color:#111;background:var(--acc);border-color:var(--acc)}
main{display:grid;grid-template-columns:minmax(0,1fr) min(460px,48vw);gap:0;height:calc(100vh - 58px)}
#grade{overflow:auto;padding:16px;display:grid;grid-template-columns:repeat(auto-fill,minmax(170px,1fr));gap:14px;align-content:start;grid-auto-rows:max-content}
.c{background:var(--card);border:1px solid var(--line);border-radius:10px;overflow:hidden;cursor:pointer}
.c.sel{outline:2px solid var(--acc)}
.c img,.c .sem{width:100%;aspect-ratio:9/16;object-fit:cover;display:block;background:#000}
.c .sem{display:flex;align-items:center;justify-content:center;color:var(--sub)}
.c .t{padding:8px 9px 10px;font-weight:600;font-size:13px}
.c .m{color:var(--sub);font-size:11.5px;font-weight:400;margin-top:3px}
.tag{display:inline-block;font-size:10.5px;border-radius:4px;padding:1px 6px;margin-right:4px;background:#2c3440;color:#cfd6dd}
.tag.f{background:#1f5133;color:#b7f0c8}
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
@media (max-width:760px){main{grid-template-columns:1fr;height:auto}#det{border-left:0;border-top:1px solid var(--line)}}
</style></head><body>
<header><h1>🎬 Galeria</h1><input id="q" placeholder="Buscar título ou pasta…">
<span id="tipos"></span><span id="chips"></span><button onclick="carregar()">↻ Atualizar</button></header>
<main><section id="grade"></section><aside id="det"><p class="sub">Escolha um vídeo à esquerda.</p></aside></main>
<div id="aviso"></div>
<script>
const CAN={outros:"Outros",ciencia:"Ciência",historia:"História",filosofia:"Filosofia",tecnologia:"Tecnologia",curiosidades:"Curiosidades"};
let P=[],filtro="",tipo="",sel=null;
const url=p=>"/arquivo/"+encodeURIComponent(p.split(/[\\/]/).pop())+"?p="+encodeURIComponent(p);
const esc=s=>(s||"").replace(/[&<>"]/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[c]));
const data=t=>new Date(t*1000).toLocaleString("pt-BR",{day:"2-digit",month:"2-digit",hour:"2-digit",minute:"2-digit"});
function aviso(t){const a=document.getElementById("aviso");a.textContent=t;a.style.display="block";setTimeout(()=>a.style.display="none",1600)}
async function copiar(t,msg){try{await navigator.clipboard.writeText(t)}catch(e){const x=document.createElement("textarea");x.value=t;document.body.append(x);x.select();document.execCommand("copy");x.remove()}aviso(msg||"Copiado")}
const post=(r,p)=>fetch(r,{method:"POST",body:JSON.stringify({p})});
async function carregar(){P=await (await fetch("/api/projetos")).json();tipos();chips();grade();if(sel){const s=P.find(p=>p.slug===sel);if(s)detalhe(s)}}
function tipos(){document.getElementById("tipos").innerHTML=[["","Prévias e finais"],["previa","Só prévias"],["final","Só finais"]]
 .map(([k,n])=>`<span class="chip ${k===tipo?"on":""}" onclick="tipo='${k}';tipos();grade()">${n}</span>`).join(" ")+' <span class="sub">|</span> '}
function chips(){const cs=[...new Set(P.map(p=>p.canal))];document.getElementById("chips").innerHTML=
 ["",...cs].map(c=>`<span class="chip ${c===filtro?"on":""}" onclick="filtro='${c}';chips();grade()">${c?(CAN[c]||c):"Todos"}</span>`).join(" ")}
function grade(){const q=document.getElementById("q").value.toLowerCase();
 const l=P.filter(p=>(!filtro||p.canal===filtro)&&(!tipo||(tipo==="final")===p.tem_final)&&(!q||(p.titulo+" "+p.slug).toLowerCase().includes(q)));
 document.getElementById("grade").innerHTML=l.map(p=>`<div class="c ${p.slug===sel?"sel":""}" onclick="escolher('${p.slug}')">
 ${p.thumb?`<img loading="lazy" src="${url(p.thumb)}">`:`<div class="sem">sem capa</div>`}
 <div class="t">${esc(p.titulo)}<div class="m">${p.tem_final?'<span class="tag f">FINAL</span>':'<span class="tag">PRÉVIA</span>'}
 ${esc(CAN[p.canal]||p.canal)} · ${data(p.mtime)}</div></div></div>`).join("")||'<p class="sub">Nada encontrado.</p>'}
function escolher(s){sel=s;grade();detalhe(P.find(p=>p.slug===s))}
function detalhe(p){const v0=p.videos[0];
 document.getElementById("det").innerHTML=`<h2>${esc(p.titulo)}</h2>
 <div class="sub">${esc(CAN[p.canal]||p.canal)} · ${esc(p.formato)} · <code>${esc(p.slug)}</code></div>
 <p>${esc(p.resumo)}</p><video id="player" controls preload="metadata" src="${url(v0.caminho)}"></video>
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
