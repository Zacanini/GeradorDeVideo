import html
import json
import re
import subprocess

import pytest
import cv2
import numpy as np
from pydantic import ValidationError

from studio import brief, finish, motion, project as project_mod, sets
from studio.contracts import Script, SetCameraMove
from studio.project import StudioError


def sample(name, **params):
    actions = {
        "motion-acervo": [("selecionar", 700), ("aproximar", 1600)],
        "motion-fluxo": [("avancar", 400), ("trocar", 1800)],
        "motion-comparacao": [("testar", 700)],
        "motion-escala": [("girar", 300), ("destacar", 1300)],
        "motion-experimento": [("preparar", 200), ("pegar", 1400), ("transportar", 2200), ("verter", 4300), ("concluir", 6200)],
        "motion-transicao": [("transformar", 1600)],
    }
    spec = {"name": name, "camera": "static", "params": params,
            "events": [{"do": act, "offset_ms": ms} for act, ms in actions[name]]}
    if name == "motion-escala":
        spec["camera_moves"] = [{"offset_ms": 1900, "duration_ms": 1000, "focus": [998, 480], "zoom": 1.35}]
    return {"id": name, "narration": "Demonstração técnica de motion.", "visual": {"kind": "set", "set": spec}}


@pytest.fixture
def builder(tmp_path, monkeypatch):
    monkeypatch.setattr(project_mod, "WORKSPACE", tmp_path)
    monkeypatch.setattr(project_mod, "SCRATCH", tmp_path / "scratch")
    monkeypatch.setattr(finish, "WORKSPACE", tmp_path)
    media = tmp_path / "media.png"
    cv2.imwrite(str(media), np.full((400, 800, 3), (130, 106, 64), np.uint8))
    media.with_suffix(".png.license.json").write_text(json.dumps({"license": "original-test", "source": "test fixture", "author": "Autor de teste"}))

    def build(fmt="vertical", names=None, params=None):
        names = names or list(motion.PARAMS)
        scenes = [sample(n) for n in names]
        for sc in scenes:
            sc["visual"]["set"]["params"].update(params or {})
            if sc["id"] == "motion-acervo":
                sc["visual"]["file"] = "media.png"
        script = Script.model_validate({"project": "demo", "title": "Motion", "format": fmt,
                                        "guide": True, "caption_style": "none", "scenes": scenes})
        sets.check(script)
        project = project_mod.Project("demo")
        comp = brief.prepare_composition("documentary-v1" if fmt == "wide" else brief.TEMPLATE,
                                         tmp_path / (fmt + "-" + "-".join(names)))
        timing = [{"id": s.id, "start_ms": i*7000, "dur_ms": 7000} for i, s in enumerate(script.scenes)]
        data = brief.video_data(project, script, timing, [], comp, {})
        if fmt == "wide":
            data.update(width=1920, height=1080, offset=0)
        brief.write_comp(comp, data)
        return comp, script, timing
    return build


def probe(comp, js):
    script = """<script>try { const result=(()=>{%s})();
const out=document.createElement('pre');out.id='motion-result';out.textContent=JSON.stringify(result);document.body.append(out);
} catch(e) {document.body.append('PROBE_ERROR:'+e.stack);}</script>""" % js
    path = comp / "_motion_probe.html"
    path.write_text((comp / "index.html").read_text("utf-8").replace("</body>", script + "</body>"), "utf-8")
    out = subprocess.check_output([finish._chrome(), "--no-sandbox", "--disable-gpu", "--allow-file-access-from-files",
                                   "--virtual-time-budget=500", "--dump-dom", path.as_uri()], text=True, stderr=subprocess.DEVNULL)
    match = re.search(r'<pre id="motion-result">(.*?)</pre>', out)
    assert match, out[-3000:]
    return json.loads(html.unescape(match[1]))


def test_param_validation_rejects_invalid_roi_and_silent_new_fields():
    with pytest.raises(StudioError):
        motion.validate_params("motion-acervo", {"roi": [.8, .2, .5, .5]}, "file.png")
    with pytest.raises(StudioError):
        motion.validate_params("motion-fluxo", {"particulas": 10000})
    with pytest.raises(StudioError):
        motion.validate_params("motion-comparacao", {"amortecimento_a": float("nan")})
    with pytest.raises(StudioError):
        motion.validate_params("motion-experimento", {"grip_anything": True})
    with pytest.raises(StudioError):
        motion.validate_params("motion-acervo", {})


def test_repeated_actions_and_incomplete_experiment_fail_before_render():
    for name, events in [("motion-fluxo", [{"do": "trocar", "offset_ms": 500}, {"do": "trocar", "offset_ms": 4000}]),
                         ("motion-experimento", [{"do": "verter", "offset_ms": 1000}])]:
        sc = sample(name)
        sc["visual"]["set"]["events"] = events
        script = Script.model_validate({"project": "t", "title": "T", "scenes": [sc]})
        with pytest.raises(StudioError):
            sets.check(script)


def test_experiment_rejects_pouring_before_transport_finishes():
    sc = sample("motion-experimento")
    sc["visual"]["set"]["events"][3]["offset_ms"] = 2600
    scene = Script.model_validate({"project": "t", "title": "T", "scenes": [sc]}).scenes[0]
    with pytest.raises(StudioError, match="verter antes de concluir transportar"):
        sets.scene_set(scene, {"start_ms": 0, "dur_ms": 7000}, [])


def test_comparison_selects_complete_phrase_without_next_scene_word():
    tr = {"segments": [{"words": [
        {"text": "Antes.", "start_ms": 120, "end_ms": 250},
        {"text": "Duas", "start_ms": 480, "end_ms": 600},
        {"text": "correntes.", "start_ms": 620, "end_ms": 960},
        {"text": "Então", "start_ms": 1220, "end_ms": 1500}]}]}
    start, duration, words = motion._phrase_window("Duas correntes.", tr, {"start_ms": 500, "dur_ms": 900})
    assert (start, duration) == (400, 680)
    assert [w["text"] for w in words] == ["Duas", "correntes."]


def test_different_images_with_same_basename_do_not_overwrite(tmp_path, monkeypatch):
    monkeypatch.setattr(finish, "WORKSPACE", tmp_path)
    comp = tmp_path / "comp"
    result = []
    for name, value in [("a", 40), ("b", 220)]:
        parent = tmp_path / name
        parent.mkdir()
        image = parent / "photo.png"
        cv2.imwrite(str(image), np.full((10, 10, 3), value, np.uint8))
        image.with_suffix(".png.license.json").write_text(json.dumps({"license": "original-test", "source": name}))
        result.append(brief._media(project_mod.Project("t"), f"{name}/photo.png", comp))
    assert result[0] != result[1]
    assert [int(cv2.imread(str(comp / p))[0,0,0]) for p in result] == [40, 220]


@pytest.mark.parametrize("value", [0.5, False, "1000"])
def test_camera_critical_times_are_integer(value):
    with pytest.raises(ValidationError):
        SetCameraMove(offset_ms=value)


def test_camera_audio_anchor_and_segment_offset():
    sc = Script.model_validate({"project": "t", "title": "T", "scenes": [{
        **sample("motion-escala"), "narration": "Observe agora o contato.",
        "visual": {"kind": "set", "set": {"name": "motion-escala", "camera_moves": [
            {"at": "contato", "duration_ms": 800, "focus": [998, 480], "zoom": 1.4}]}}}]}).scenes[0]
    t = {"start_ms": 10000, "dur_ms": 5000}
    words = [{"text": "contato", "start_ms": 11200, "end_ms": 11600}]
    assert sets.scene_set(sc, t, words, 10)["camera_moves"][0]["t"] == 1.2
    with pytest.raises(StudioError, match="ausente no áudio"):
        sets.scene_set(sc, t, [{"text": "outro", "start_ms": 11000}], 10)


@pytest.mark.parametrize("fmt", ["vertical", "wide"])
def test_all_scenes_mount_and_seek_is_independent_of_history(builder, fmt):
    comp, _, _ = builder(fmt)
    result = probe(comp, """
const tl=window.__timelines.main;
const visible=e=>{for(let p=e;p;p=p.parentElement){if(+getComputedStyle(p).opacity<.01)return false;}return true;};
const snapshot=t=>{tl.seek(t,false);return {
 svg:[...document.querySelectorAll('#sets svg,#setfronts svg')].filter(visible).map(e=>e.outerHTML),
 guide:document.querySelector('#guide').outerHTML};};
const samples=[2.5,11,16.8,24.5,32,38.5];
return samples.map(t=>{const a=snapshot(t);snapshot(40);snapshot(.2);const b=snapshot(t);return {t,same:JSON.stringify(a)===JSON.stringify(b),shapes:document.querySelectorAll('#sets path').length};});
""")
    assert all(r["same"] and r["shapes"] for r in result), result


def test_flow_crosses_interface_and_origin_remains_identifiable(builder):
    comp, _, _ = builder(names=["motion-fluxo"])
    states = probe(comp, """
const tl=window.__timelines.main;
return [1.2,5.9].map(t=>{tl.seek(t,false);return [...document.querySelectorAll('[data-origin]')].map(e=>({id:e.dataset.marker,origin:e.dataset.origin,x:+e.getAttribute('cx')}));});
""")
    assert all(p["x"] < 960 if p["origin"] == "a" else p["x"] > 960 for p in states[0])
    assert any(p["x"] > 960 and p["origin"] == "a" for p in states[1])
    assert any(p["x"] < 960 and p["origin"] == "b" for p in states[1])


def test_comparison_uses_same_clock_and_different_decay(builder):
    comp, _, _ = builder(names=["motion-comparacao"])
    rows = probe(comp, """
const tl=window.__timelines.main; return Array.from({length:30},(_,i)=>1.6+i*.08).map(t=>{tl.seek(t,false);return [...document.querySelectorAll('[data-displacement]')].map(e=>+e.dataset.displacement);});
""")
    assert sum(b*b for a, b in rows) < sum(a*a for a, b in rows)


def test_wheels_rise_only_over_the_same_obstacle(builder):
    comp, _, _ = builder(names=["motion-comparacao"])
    rows = probe(comp, """
const tl=window.__timelines.main;
return [1.145652,1.558696,2.4].map(t=>{tl.seek(t,false);return [...document.querySelectorAll('[data-lift]')].map(e=>+e.dataset.lift);});
""")
    assert rows[0][1] > 32 and rows[0][0] == 0 and rows[0][:2] == rows[0][2:]
    assert rows[1][0] > 32 and rows[1][1] == 0
    assert rows[2] == [0, 0, 0, 0]


def test_wide_obstacle_cannot_enter_other_comparison_panel(builder):
    comp, _, _ = builder("wide", names=["motion-comparacao"])
    rows = probe(comp, """
const tl=window.__timelines.main;tl.seek(2.9,false);
return [...document.querySelectorAll('[data-lift]')].filter((_,i)=>i%2===0).map(w=>{
const g=w.parentElement,id=g.getAttribute('clip-path').slice(5,-1),clip=document.getElementById(id);
const p=g.querySelector('path[fill="#9fa999"]'),box=clip.querySelector('rect');
return {right:+box.getAttribute('x')+ +box.getAttribute('width'),left:+box.getAttribute('x'),
 obstacle:p.transform.baseVal.consolidate().matrix.e};});
""")
    assert len(rows) == 2
    assert all(r["left"] == -270 and r["right"] == 270 and r["obstacle"]+35 < r["left"] for r in rows)


def test_archive_preserves_aspect_and_keeps_annotation_in_image_coordinates(builder):
    comp, _, _ = builder(names=["motion-acervo"])
    rows = probe(comp, """
const tl=window.__timelines.main;
return [1.2,3.5].map(t=>{tl.seek(t,false);const i=document.querySelector('#sets image'),r=i.parentElement.querySelector('rect');
return {aspect:+i.getAttribute('width')/+i.getAttribute('height'),sameParent:i.parentElement===r.parentElement,
 x:(+r.getAttribute('x')-i.getAttribute('x'))/i.getAttribute('width'),z:i.parentElement.getAttribute('transform')};});
""")
    assert all(r["aspect"] == 2 and r["sameParent"] and r["x"] == .25 for r in rows)
    assert rows[0]["z"] != rows[1]["z"]


def test_archive_long_label_does_not_cover_credit(builder):
    comp, _, _ = builder(names=["motion-acervo"],params={"rotulo":"Duas correntes lado a lado na paisagem"})
    rows=probe(comp,"""
window.__timelines.main.seek(3,false);
return [...document.querySelectorAll('.L-overlay text')].slice(2).map(e=>{const b=e.getBoundingClientRect();return {y:b.top,b:b.bottom};});
""")
    assert len(rows) >= 3
    assert rows[-2]["b"] < rows[-1]["y"]


def test_transition_labels_do_not_overlap_during_the_change(builder):
    comp, _, _ = builder(names=["motion-transicao"])
    rows=probe(comp,"""
const tl=window.__timelines.main;return [1,2,2.4,2.8,5].map(t=>{tl.seek(t,false);
return [...document.querySelectorAll('#sets .L-mid text')].map(e=>+getComputedStyle(e).opacity);});
""")
    assert all(len(row) == 2 and sum(value>.01 for value in row) <= 1 for row in rows),rows


def test_experiment_attaches_object_to_current_hand_not_previous_frame(builder):
    comp, _, _ = builder(names=["motion-experimento"])
    result = probe(comp, """
const tl=window.__timelines.main; const at=t=>{tl.seek(t,false);const b=document.querySelector('[data-carried]');return {tf:b.getAttribute('transform'),hand:window.__guideHands(),amount:+document.querySelector('#sets rect[fill="#55adc8"]').getAttribute('height')};};
const a=at(4.7);at(.4);const b=at(4.7);return {a,b};
""")
    assert result["a"] == result["b"]
    assert result["a"]["amount"] > 0


def test_experiment_fixed_grip_and_spout_are_one_transform(builder):
    comp, _, _ = builder(names=["motion-experimento"])
    rows = probe(comp, """
const tl=window.__timelines.main;
return [2,4.9,5.5].map(t=>{tl.seek(t,false);const b=document.querySelector('[data-carried]'),m=b.transform.baseVal.consolidate().matrix;
const grip=new DOMPoint(0,-25).matrixTransform(m),mouth=new DOMPoint(0,-55).matrixTransform(m);
return {grip:[grip.x,grip.y],declared:b.dataset.grip.split(',').map(Number),mouth:[mouth.x,mouth.y],declaredM:b.dataset.mouth.split(',').map(Number),t};});
""")
    for r in rows:
        assert r["grip"] == pytest.approx(r["declared"], abs=.002)
        assert r["mouth"] == pytest.approx(r["declaredM"], abs=.002)
        if r["t"] > 4.3:
            assert 1015 < r["mouth"][0] < 1185 and 495 < r["mouth"][1] < 540, r


@pytest.mark.parametrize("fmt", ["vertical", "wide"])
def test_pouring_bottle_does_not_cover_presenter_face(builder, fmt):
    comp, _, _ = builder(fmt, names=["motion-experimento"])
    rows = probe(comp, """
const tl=window.__timelines.main;return [3,4,4.9,5.5,6.1,6.7].map(t=>{
tl.seek(t,false);const face=document.querySelector('#guide .hw'),bottle=document.querySelector('[data-carried] path');
const m=face.getScreenCTM(),inv=bottle.getScreenCTM().inverse(),cx=+face.getAttribute('cx'),cy=+face.getAttribute('cy'),r=+face.getAttribute('r');
let collisions=0;for(const f of [0,.4,.8,1])for(let i=0;i<32;i++){
const p=new DOMPoint(cx+r*f*Math.cos(i*Math.PI/16),cy+r*f*Math.sin(i*Math.PI/16)).matrixTransform(m).matrixTransform(inv);
if(bottle.isPointInFill(p))collisions++;}return {t,collisions};});
""")
    assert all(r["collisions"] == 0 for r in rows), rows


@pytest.mark.parametrize("fmt", ["vertical", "wide"])
def test_carried_object_stays_continuous_at_reach_phase_boundaries(builder, fmt):
    comp, _, _ = builder(fmt, names=["motion-experimento"])
    rows = probe(comp, """
const tl=window.__timelines.main;
return [1.4,2.2,4.3,6.2].map(t=>{
const at=x=>{tl.seek(x,false);return document.querySelector('[data-carried]').dataset.grip.split(',').map(Number);};
const a=at(t-.001),b=at(t);return {t,delta:Math.hypot(a[0]-b[0],a[1]-b[1])};});
""")
    assert all(r["delta"] < 1 for r in rows), rows


@pytest.mark.parametrize("fmt", ["vertical", "wide"])
def test_camera_keeps_title_inside_and_two_line_title_does_not_collide(builder, fmt):
    comp, _, _ = builder(fmt, names=["motion-escala"], params={"titulo": "Uma engrenagem explica o contato dos dentes"})
    rows = probe(comp, """
const tl=window.__timelines.main;
return [1,3.4].map(t=>{tl.seek(t,false);return [...document.querySelectorAll('.L-overlay text')].map(e=>{
const b=e.getBoundingClientRect();return {x:b.x,y:b.y,r:b.right,b:b.bottom};});});
""")
    w, h = (1080,1920) if fmt == "vertical" else (1920,1080)
    assert all(0 <= r["x"] and 0 <= r["y"] and r["r"] <= w and r["b"] <= h for row in rows for r in row)
    assert len(rows[0]) >= 4
    assert rows[0][1]["b"] < rows[0][2]["y"]
