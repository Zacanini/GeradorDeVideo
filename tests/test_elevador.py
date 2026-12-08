"""Cenário `elevador-cabine`: contrato, ordem dos estados e leitura de quadros no Chromium (sem render de vídeo)."""
import html
import json
import re
import subprocess

import pytest

from studio import brief, finish, project as project_mod, repertorio, sets
from studio.contracts import Script
from studio.project import StudioError

EVENTS = [("descer", 600), ("soltar", 2200), ("vetor", 3200), ("pular", 5000), ("parada", 8200)]


def scene(events=EVENTS, **params):
    return {"id": "elevador", "narration": "A cabine desce, o cabo arrebenta e eu pulo.",
            "visual": {"kind": "set", "set": {"name": "elevador-cabine", "camera": "static", "params": params,
                                              "events": [{"do": a, "offset_ms": ms} for a, ms in events]}}}


def script_of(sc, fmt="vertical"):
    return Script.model_validate({"project": "demo", "title": "Elevador", "format": fmt, "guide": True,
                                  "caption_style": "none", "scenes": [sc]})


def test_catalog_entry_actions_params_and_example_are_consistent():
    meta = sets.catalog()["elevador-cabine"]
    assert list(meta["acoes"]) == ["descer", "soltar", "vetor", "pular", "parada"]
    assert set(meta["params"]) == {"velocidade", "rotulo_impacto", "rotulo_descer", "rotulo_queda", "rotulo_pulo", "rotulo_parada"}
    example = repertorio.example_scene("elevador-cabine")
    assert [e["do"] for e in example["visual"]["set"]["events"]] == list(meta["acoes"])
    sets.check(script_of(example))
    card = repertorio.ficha("elevador-cabine")
    assert {"mecanismo-causal", "palito-experimento"} <= set(card["receitas_candidatas"])
    assert card["fichas_familia"][0]["id"] == "elevador-queda"
    assert (project_mod.WORKSPACE / card["fichas_familia"][0]["path"]).is_file()


def test_discovery_routes_elevator_terms_to_the_family_sheet():
    for text in ("elevador", "queda livre cabine teto", "parada brusca"):
        rows = {r["id"]: r for r in repertorio.query(text=text)["candidatos"]}
        assert rows["set:elevador-cabine"]["fichas_familia"][0]["id"] == "elevador-queda"


@pytest.mark.parametrize("events,message", [
    ([("soltar", 2000), ("descer", 4000)], "ordem descer, soltar, pular, parada"),
    ([("descer", 500), ("soltar", 1000)], "pelo menos 0,8 s|pelo menos 0.8 s"),
    ([("descer", 500), ("soltar", 2000), ("pular", 2500)], "pelo menos 1 s"),
    ([("descer", 500), ("soltar", 2000), ("pular", 4000), ("parada", 5000)], "pelo menos 1,6 s|pelo menos 1.6 s"),
    ([("descer", 500), ("soltar", 2000), ("soltar", 3000)], "uma única vez"),
    ([("descer", 500), ("pular", 2000)], "'pular' exige 'soltar'"),
    ([("vetor", 500), ("soltar", 2000)], "'vetor' deve vir depois"),
])
def test_state_order_and_minimum_gaps_fail_before_render(events, message):
    script = script_of(scene(events))
    try:
        sets.check(script)
        with pytest.raises(StudioError, match=message):
            sets.scene_set(script.scenes[0], {"start_ms": 0, "dur_ms": 12000}, [])
    except StudioError as exc:   # validação estática da ordem/repetição
        assert re.search(message, str(exc))


@pytest.mark.parametrize("params", [{"velocidade": 0}, {"velocidade": 900}, {"velocidade": True}, {"rotulo_impacto": ""},
                                    {"rotulo_impacto": "x" * 13}, {"rotulo_queda": "x" * 25}, {"desconhecido": 1}])
def test_params_are_validated(params):
    with pytest.raises(StudioError):
        sets.check(script_of(scene(**params)))


def test_event_outside_scene_is_rejected_and_anchor_times_are_integer_ms():
    script = script_of(scene())
    with pytest.raises(StudioError, match="fora da cena"):
        sets.scene_set(script.scenes[0], {"start_ms": 0, "dur_ms": 8000}, [])
    compiled = sets.scene_set(script.scenes[0], {"start_ms": 1000, "dur_ms": 12000}, [], t_shift=1)
    assert [e["t"] for e in compiled["events"]] == [0.6, 2.2, 3.2, 5.0, 8.2]
    assert compiled["params"]["velocidade"] == 87 and compiled["params"]["rotulo_impacto"] == "IMPACTO"
    assert compiled["spots"]["frente"][1] > 1500   # apresentador estacionado fora de quadro


@pytest.fixture
def comp(tmp_path, monkeypatch):
    monkeypatch.setattr(project_mod, "WORKSPACE", tmp_path)
    monkeypatch.setattr(project_mod, "SCRATCH", tmp_path / "scratch")
    monkeypatch.setattr(finish, "WORKSPACE", tmp_path)

    def build(fmt="vertical", sc=None):
        script = script_of(sc or scene(), fmt)
        sets.check(script)
        folder = brief.prepare_composition("documentary-v1" if fmt == "wide" else brief.TEMPLATE, tmp_path / fmt)
        data = brief.video_data(project_mod.Project("demo"), script, [{"id": "elevador", "start_ms": 0, "dur_ms": 12000}], [], folder, {})
        if fmt == "wide":
            data.update(width=1920, height=1080, offset=0)
        brief.write_comp(folder, data)
        return folder
    return build


def probe(folder, js):
    script = """<script>try { const result=(()=>{%s})();
const out=document.createElement('pre');out.id='elevator-result';out.textContent=JSON.stringify(result);document.body.append(out);
} catch(e) {document.body.append('PROBE_ERROR:'+e.stack);}</script>""" % js
    path = folder / "_elevador_probe.html"
    path.write_text((folder / "index.html").read_text("utf-8").replace("</body>", script + "</body>"), "utf-8")
    out = subprocess.check_output([finish._chrome(), "--no-sandbox", "--disable-gpu", "--allow-file-access-from-files",
                                   "--virtual-time-budget=800", "--dump-dom", path.as_uri()], text=True, stderr=subprocess.DEVNULL)
    match = re.search(r'<pre id="elevator-result">(.*?)</pre>', out)
    assert match, out[-3000:]
    return json.loads(html.unescape(match[1]))


READ = """const tl=window.__timelines.main;
const read=t=>{tl.seek(t,false);const e=document.querySelector('[data-elevador]');
 return {t,state:e.dataset.elevador,speed:+e.dataset.speed,gap:+e.dataset.gap,y:+e.dataset.palitoY,sy:+e.dataset.palitoSy,
  head:+e.dataset.headTop,items:e.dataset.itemY.split(',').map(Number)};};"""


@pytest.mark.parametrize("fmt", ["vertical", "wide"])
def test_four_states_follow_the_event_clock_and_are_seek_independent(comp, fmt):
    folder = comp(fmt)
    r = probe(folder, READ + """
const times=[0.3,1.6,3.0,4.8,5.8,6.5,7.6,8.1,8.6,9.6];
const first=times.map(read);
read(11);read(.1);
const again=times.map(read);
return {first,same:JSON.stringify(first)===JSON.stringify(again)};""")
    assert r["same"]
    s = {x["t"]: x for x in r["first"]}
    assert s[0.3]["state"] == "parado" and s[0.3]["speed"] == 0                            # antes de descer: cabine parada
    assert s[1.6]["state"] == "descendo" and 0 < s[1.6]["speed"] <= 230                    # estado 1: cruzeiro
    assert s[1.6]["y"] > 600 and s[1.6]["items"][0] > 700                                  # Palito em pé e objetos no chão
    assert s[3.0]["state"] == "queda" and s[3.0]["speed"] > 230                            # estado 2: acelera
    assert s[3.0]["y"] < 600 and s[3.0]["items"][0] < 700                                  # Palito e maçã descolaram do chão
    assert s[4.8]["y"] < s[1.6]["y"] - 40 and s[6.5]["speed"] > s[3.0]["speed"]
    assert s[5.8]["state"] == "pulo" and abs(s[5.8]["head"] - 250) <= 14                   # cabeça no teto: pular (5,0) + 750 ms = 5,75 s
    assert s[6.5]["state"] == "pulo" and s[6.5]["head"] > s[5.8]["head"] + 20               # depois do TOC desce devagar
    assert s[8.1]["gap"] > 0 and s[8.6]["gap"] == 0 and s[8.6]["speed"] == 0               # parada no fundo do poço
    assert s[8.6]["state"] == "parada" and s[8.6]["sy"] < 0.75                             # Palito achatado
    assert s[9.6]["y"] > 700 and all(y > 700 for y in s[9.6]["items"])                      # tudo no chão da cabine


def test_labels_and_markers_appear_only_when_scripted(comp):
    events = [("descer", 600), ("soltar", 2200), ("pular", 5000), ("parada", 8200)]    # sem `vetor`
    folder = comp("vertical", scene(events))
    r = probe(folder, """const tl=window.__timelines.main;
const seen=t=>{tl.seek(t,false);const root=document.querySelector('[data-elevador]').closest('svg.setworld');
 return [...root.querySelectorAll('text')].map(e=>[e.textContent,+e.getAttribute('opacity')]);};
return {fall:seen(4.0),toc:seen(6.0),stop:seen(8.9)};""")
    shown = lambda rows, label: any(t == label and o > 0.5 for t, o in rows)
    assert not any("km/h" in t and o > 0 for t, o in r["fall"])                           # sem `vetor`, sem rótulo de velocidade
    assert shown(r["fall"], "QUEDA LIVRE") and shown(r["toc"], "TOC!") and not shown(r["fall"], "TOC!")
    assert shown(r["stop"], "IMPACTO") and shown(r["stop"], "PARADA BRUSCA") and not shown(r["toc"], "IMPACTO")
