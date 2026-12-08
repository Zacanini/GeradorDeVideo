"""Marcadores da galeria: CSV legado, publicação e rejeição independentes."""
import html
import importlib.util
import json
import re
import subprocess
import threading
import urllib.error
import urllib.request
from pathlib import Path

import pytest


ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture
def galeria(tmp_path, monkeypatch):
    spec = importlib.util.spec_from_file_location("galeria_test", ROOT / "scripts/galeria.py")
    g = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(g)
    monkeypatch.setattr(g, "PROJECTS", tmp_path / "projects")
    monkeypatch.setattr(g, "PUB_CSV", tmp_path / "publicacoes.csv")
    for slug in ("teste-um", "teste-dois"):
        out = g.PROJECTS / slug / "output"
        out.mkdir(parents=True)
        (out / "final.mp4").write_bytes(b"fixture")
    g.PUB_CSV.write_text("slug,youtube,tiktok,instagram,obs\nteste-um,2026-11-20,,2026-11-21,Manter observacao\n", encoding="utf-8")
    return g


def test_rejection_survives_posting_and_can_be_cleared_without_losing_legacy_data(galeria):
    g = galeria
    assert all(not p["rejeitado"] for p in g.projetos())
    date = g.marcar_rejeitado("teste-um", True)["rejeitado"]
    assert date and g.projetos()[0]["slug"] in {"teste-um", "teste-dois"}
    assert next(p for p in g.projetos() if p["slug"] == "teste-um")["rejeitado"] == date
    g.marcar("teste-um", "tiktok", True)
    row = g.ler_publicacoes()["teste-um"]
    assert row["rejeitado"] == date and row["youtube"] == "2026-11-20"
    assert row["instagram"] == "2026-11-21" and row["obs"] == "Manter observacao"
    tiktok_date = row["tiktok"]
    assert g.marcar_rejeitado("teste-um", False) == {"rejeitado": ""}
    assert g.ler_publicacoes()["teste-um"]["tiktok"] == tiktok_date


@pytest.fixture
def servidor(galeria):
    server = galeria.ThreadingHTTPServer(("127.0.0.1", 0), galeria.H)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        yield f"http://127.0.0.1:{server.server_port}"
    finally:
        server.shutdown()
        server.server_close()
        thread.join(timeout=3)


def test_rejection_endpoint_validates_project_and_persists_marker(galeria, servidor):
    def post(slug, ligado):
        req = urllib.request.Request(servidor + "/api/rejeitado", method="POST",
                                     data=json.dumps({"slug": slug, "ligado": ligado}).encode())
        with urllib.request.urlopen(req, timeout=5) as response:
            return json.load(response)

    assert post("teste-um", True)["rejeitado"]
    with urllib.request.urlopen(servidor + "/api/projetos", timeout=5) as response:
        assert next(p for p in json.load(response) if p["slug"] == "teste-um")["rejeitado"]
    for slug in ("..", "inexistente", "../teste-um"):
        with pytest.raises(urllib.error.HTTPError) as error:
            post(slug, True)
        assert error.value.code == 400
    assert post("teste-um", False) == {"rejeitado": ""}


def test_gallery_ui_marks_reloads_filters_and_unmarks(galeria, servidor, monkeypatch):
    from studio.finish import _chrome

    probe = r"""<script>(async()=>{try{
await carregar();escolher('teste-um');await rejeitar(true);await carregar();
tipo='rejeitados';tipos();grade();
const marcado=!!P_SEL.rejeitado&&document.querySelectorAll('#grade .c').length===1&&
 document.querySelector('#grade .tag.r').textContent==='REJEITADO'&&document.querySelector('.rejeitado input').checked;
await publicado('tiktok',true);await carregar();
const preservado=!!P_SEL.rejeitado&&!!P_SEL.pub.tiktok&&P_SEL.pub.youtube==='2026-11-20';
await rejeitar(false);const removido=document.querySelectorAll('#grade .c').length===0;
await rejeitar(true);
const out=document.createElement('pre');out.id='galeria-result';out.hidden=true;
out.textContent=JSON.stringify({marcado,preservado,removido});document.body.append(out);
}catch(e){document.body.append('GALLERY_ERROR:'+e.stack)}})();</script>"""
    monkeypatch.setattr(galeria, "PAGINA", galeria.PAGINA.replace("</body>", probe + "</body>"))
    shot = ROOT / ".data/auditorias/galeria-rejeitados.png"
    shot.parent.mkdir(parents=True, exist_ok=True)
    raw = subprocess.check_output([_chrome(), "--no-sandbox", "--disable-gpu", "--hide-scrollbars",
                                   "--window-size=1280,960", "--virtual-time-budget=3000",
                                   f"--screenshot={shot}", "--dump-dom", servidor],
                                  text=True, stderr=subprocess.DEVNULL, timeout=60)
    match = re.search(r'<pre id="galeria-result"[^>]*>(.*?)</pre>', raw)
    assert match, raw[-2000:]
    result = json.loads(html.unescape(match[1]))
    assert result == {"marcado": True, "preservado": True, "removido": True}
