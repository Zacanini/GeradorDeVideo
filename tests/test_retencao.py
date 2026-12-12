"""Papéis de retenção: dados do motor (retention.py), sons, reação do boneco, checagens do `revisar` e o componente
comum shared/retention.js no Chromium."""

import html
import json
import re
import shutil
import subprocess
from pathlib import Path

import pytest

from studio.contracts import Script
from studio.retention import cue_moments, reaction_beats, retention_data, scene_sfx, sfx_events
from studio.revisar import _retencao

ROOT = Path(__file__).resolve().parents[1]


def _script(fmt="vertical", **kw):
    scenes = kw.pop("scenes", None) or [
        {"id": "a", "roles": ["gancho"], "stamp": "1944 · Itália", "narration": "Quatro ataques ao morro, quatro fracassos.",
         "visual": {"kind": "kinetic", "text": "x"}},
        {"id": "b", "roles": ["finta", "plantio"], "cue": {"at": "neve", "text": "MAPA"}, "narration": "Todos culpam a neve.",
         "visual": {"kind": "kinetic", "text": "x"}},
        {"id": "c", "roles": ["regancho"], "cue": {"at": "porque", "text": "MAS POR QUÊ?"},
         "narration": "Mas porque falharam?", "visual": {"kind": "kinetic", "text": "x"}},
        {"id": "d", "roles": ["pergunta_publico", "pagamento"], "cue": {"text": "E VOCÊ?"}, "narration": "Como você subiria?",
         "visual": {"kind": "kinetic", "text": "x"}},
        {"id": "e", "roles": ["eco_final"], "narration": "Na quinta vez, o morro caiu: chega de fracassos.",
         "visual": {"kind": "kinetic", "text": "x"}},
    ]
    data = {"project": "t", "title": "T", "format": fmt, "scenes": scenes,
            "retention": {"hook_card": ["4 ataques", "4 fracassos"], "big_question": "Por que falharam?",
                          "checklist": {"title": "Plano", "items": [{"text": "Treinar", "scene": "b", "at": "neve"},
                                                                   {"text": "Subir", "scene": "d"}]}}}
    data.update(kw)
    return Script.model_validate(data)


def _tl(n, dur=4000):
    return [{"id": i, "start_ms": k * dur, "dur_ms": dur} for k, i in enumerate("abcdefghij"[:n])]


WORDS = [{"text": "neve.", "start_ms": 5500, "end_ms": 5900}, {"text": "porque", "start_ms": 8600, "end_ms": 8900}]


def test_dados_de_retencao_em_ms_absolutos():
    s = _script()
    d = retention_data(s, _tl(5), WORDS)
    assert d["hook"] == {"lines": ["4 ATAQUES", "4 FRACASSOS"], "t1": 2200}
    assert d["stamps"] == [{"t": 0, "text": "1944 · Itália"}]
    assert [i["t"] for i in d["checklist"]["items"]] == [5500, 12300]   # palavra `at`; sem palavra: início + 0,3 s
    roles = {c["role"]: c for c in d["cues"]}
    assert roles["finta"]["t"] == 5500 and roles["finta"]["text"] == "MAPA" and roles["finta"]["react"]
    assert roles["regancho"]["t"] == 8600
    assert roles["pagamento"]["text"] == "E VOCÊ?"
    assert all(isinstance(v, int) for c in d["cues"] for v in (c["t"], c["end"]))
    assert retention_data(_script(retention={}, scenes=[{"id": "a", "narration": "x", "visual": {"kind": "kinetic", "text": "x"}}]),
                          _tl(1), []) is None


def test_sons_quadros_e_reacao_do_boneco():
    s = _script()
    d = retention_data(s, _tl(5), WORDS)
    ev = sfx_events(d)
    assert (5500, "tick") in ev and (5500, "hit") in ev and (8380, "whoosh") in ev and (60, "hit") in ev
    assert {n for _, n in sfx_events(d, cues=False)} == {"hit", "swish", "tick"}   # só cartão e lista
    assert scene_sfx(s.scenes[1], _tl(5)[1], WORDS)[0] == (5500, "hit")
    labs = [lab for lab, _ in cue_moments(d)]
    for need in ("hook_card", "finta", "regancho", "pergunta_publico", "checklist"):
        assert need in labs
    beats = reaction_beats(s.scenes[1], _tl(5)[1], WORDS)
    assert beats and beats[0]["act"] == "surprise" and abs(beats[0]["t"] - 5.45) < 1e-6
    assert reaction_beats(s.scenes[2], _tl(5)[2], WORDS) == []


def test_revisar_bloqueia_papeis_ausentes_e_fora_de_lugar():
    ok = _script()
    probs, av = _retencao(ok, _tl(5, 4000), WORDS)   # regancho em 8,6 s de 20 s = 43%: fora da janela
    assert any("regancho" in p["detalhe"] for p in probs)
    probs, av = _retencao(ok, _tl(5, 4000), [{"text": "porque", "start_ms": 10000, "end_ms": 10300}])
    assert probs == [] and av == []
    nada = _script(retention={}, scenes=[{"id": "a", "narration": "Olá a todos.", "visual": {"kind": "kinetic", "text": "x"}},
                                         {"id": "b", "roles": ["eco_final"], "narration": "Tchau mesmo.",
                                          "visual": {"kind": "kinetic", "text": "x"}}])
    probs, av = _retencao(nada, _tl(2), [])
    det = " | ".join(p["detalhe"] for p in probs)
    assert "gancho" in det and "hook_card" in det and "regancho" in det and "não retoma" in det
    assert any("finta" in a for a in av)


def test_revisar_avisa_pergunta_plantio_e_lista():
    s = _script(scenes=[
        {"id": "a", "roles": ["gancho", "pergunta_publico"], "narration": "Quatro ataques.", "visual": {"kind": "kinetic", "text": "x"}},
        {"id": "b", "roles": ["plantio"], "cue": {"text": "MAPA"}, "narration": "x", "visual": {"kind": "kinetic", "text": "x"}},
        {"id": "c", "roles": ["regancho"], "narration": "y", "visual": {"kind": "kinetic", "text": "x"}},
        {"id": "d", "roles": ["eco_final"], "narration": "Quatro ataques depois.", "visual": {"kind": "kinetic", "text": "x"}}],
        retention={"hook_card": ["A"], "checklist": {"items": [{"text": "2", "scene": "c"}, {"text": "1", "scene": "b"}]}})
    tl = [{"id": "a", "start_ms": 0, "dur_ms": 4000}, {"id": "b", "start_ms": 4000, "dur_ms": 6000},
          {"id": "c", "start_ms": 10000, "dur_ms": 4000}, {"id": "d", "start_ms": 14000, "dur_ms": 4000}]
    probs, av = _retencao(s, tl, [])
    assert probs == []   # regancho em 10 s de 18 s = 56%
    texto = " | ".join(av)
    assert "pergunta ao público em 0%" in texto and "sem `pagamento`" in texto and "fora da ordem" in texto


def test_wide_exige_regancho_a_cada_90s_e_por_capitulo():
    cena = lambda i, **k: {"id": i, "narration": "Quatro ataques.", "visual": {"kind": "kinetic", "text": "x"}, **k}
    s = _script("wide", scenes=[cena("a", roles=["gancho"]), cena("cap1", visual={"kind": "chapter", "heading": "Um"}),
                                cena("b"), cena("c", roles=["regancho"]), cena("cap2", visual={"kind": "chapter", "heading": "Dois"}),
                                cena("d", roles=["eco_final"])], retention={"hook_card": ["A", "B"]})
    tl = [{"id": x, "start_ms": k * 40000, "dur_ms": 40000} for k, x in enumerate(["a", "cap1", "b", "c", "cap2", "d"])]
    probs, _ = _retencao(s, tl, [])
    det = " | ".join(p["detalhe"] for p in probs)
    assert "capítulo 2" in det and "capítulo 1" not in det
    assert "s sem `regancho`" in det   # de 120 s ao fim (240 s): 120 s sem novo gancho


def test_templates_usam_o_componente_comum():
    for name in ("explainer-v1", "map-v2", "documentary-v1"):
        h = (ROOT / "templates/hyperframes" / name / "index.html").read_text(encoding="utf-8")
        assert "shared/retention.js" in h and "shared/retention.css" in h and "V.retention" in h and "RET.render(" in h


def _chrome():
    from studio import finish

    try:
        c = finish._chrome()
    except Exception:
        return None
    return c if c and (Path(c).exists() or shutil.which(c)) else None


@pytest.mark.skipif(_chrome() is None, reason="Chromium ausente (rode no container)")
def test_componente_no_chromium(tmp_path):
    """Cartão no quadro 0, lista com ✓ na palavra, finta e pergunta visíveis no instante certo, carimbo persistente."""
    shutil.copytree(ROOT / "templates/hyperframes/shared", tmp_path / "shared",
                    ignore=shutil.ignore_patterns("vendor", "sets"))
    d = retention_data(_script(), _tl(5), WORDS)
    probe = """<script>
try {
const out = {}; const root = document.getElementById('root');
const R = Retention(root, %s, { W: 1080, H: 1920, punch: root });
const op = (sel) => { const e = document.querySelector(sel); return e ? +e.style.opacity : -1; };
const shot = (t) => { R.render(t); const b = []; R.boxes((n, e) => { const r = e.getBoundingClientRect(); b.push([n, Math.round(r.left), Math.round(r.top), Math.round(r.right), Math.round(r.bottom)]); });
  return { hook: op('.ret-hook'), stamp: op('.ret-stamp'), list: op('.ret-list'), finta: op('.ret-finta'), ask: op('.ret-ask'),
           on: document.querySelectorAll('.ret-row.on').length, boxes: b, scale: root.style.scale }; };
out.t0 = shot(0); out.t3 = shot(3); out.t57 = shot(5.7); out.t87 = shot(8.7); out.t13 = shot(13.2);
const pre = document.createElement('pre'); pre.id = 'ret' + '-out'; pre.textContent = JSON.stringify(out); document.body.appendChild(pre);
} catch (e) { const pre = document.createElement('pre'); pre.id = 'ret' + '-out'; pre.textContent = JSON.stringify({ err: String(e.stack) }); document.body.appendChild(pre); }
</script>""" % json.dumps(d)
    page = tmp_path / "p.html"
    page.write_text('<!doctype html><html><head><meta charset="utf-8"><link rel="stylesheet" href="shared/retention.css"><script src="shared/retention.js">'
                    '</script></head><body style="margin:0;width:1080px;height:1920px;background:#234">'
                    '<div id="root" style="position:relative;width:1080px;height:1920px"></div>' + probe + "</body></html>",
                    encoding="utf-8")
    txt = subprocess.check_output([_chrome(), "--headless", "--no-sandbox", "--disable-gpu", "--allow-file-access-from-files",
                                   "--window-size=1080,1920", "--virtual-time-budget=800", "--dump-dom", page.as_uri()],
                                  text=True, encoding="utf-8", stderr=subprocess.DEVNULL, timeout=120)
    m = re.search(r'<pre id="ret-out">(.*?)</pre>', txt, re.S)
    assert m, txt[-2000:]
    o = json.loads(html.unescape(m[1]))
    assert "err" not in o, o.get("err")
    assert o["t0"]["hook"] == 1 and o["t3"]["hook"] == 0   # quadro 0 cheio; some em ~2 s
    assert o["t0"]["stamp"] > 0 and o["t13"]["stamp"] == 1   # carimbo fica
    assert o["t57"]["finta"] > 0.9 and o["t57"]["on"] == 1 and o["t13"]["on"] == 2
    assert o["t13"]["ask"] > 0.9 and o["t87"]["scale"] not in ("", "1")   # pergunta e punch do regancho
    hook = [b for b in o["t0"]["boxes"] if b[0] == "cartão de conflito"][0]
    assert 0 <= hook[1] and hook[3] <= 1080   # cabe na largura
    for b in o["t13"]["boxes"]:
        assert b[2] >= 220 and b[4] <= 1520, b   # fora das faixas de interface do topo e do rodapé
