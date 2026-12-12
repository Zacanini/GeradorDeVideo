import html
import json
import re
import subprocess

import pytest

from studio import brief, draft, finish, mapform, project as project_mod
from studio.brief import estimate_timeline, item_cues
from studio.contracts import Script


def _script(**kw):
    base = {"project": "t", "title": "T", "scenes": [
        {"id": "a", "narration": "um dois três quatro cinco seis", "visual": {"kind": "title", "heading": "Oi"}},
        {"id": "b", "narration": "sete oito", "visual": {"kind": "stat", "value": 5}, "sources": ["s1"]},
    ], "sources": [{"id": "s1", "title": "Fonte"}]}
    base.update(kw)
    return Script.model_validate(base)


def test_estimate_timeline_is_contiguous_and_has_minimum():
    tl = estimate_timeline(_script())
    assert tl[0]["start_ms"] == 0 and tl[1]["start_ms"] == tl[0]["dur_ms"]
    assert tl[1]["dur_ms"] >= 1500  # cena curta não some


def test_item_cues_follow_speech_order():
    words = [{"text": t, "start_ms": i * 400, "end_ms": i * 400 + 300} for i, t in enumerate(
        "como o azul se espalha e depois o azul chega de todas as direções".split())]
    cues = item_cues(words, 0, 10_000, ["Azul se espalha mais", "Ele chega de todas as direções"])
    assert cues[0] == pytest.approx(0.8) and cues[1] == pytest.approx(3.6)


def test_item_cue_missing_word_is_none():
    words = [{"text": "nada", "start_ms": 0, "end_ms": 300}]
    assert item_cues(words, 0, 1000, ["Palavra ausente"]) == [None]


def test_script_rejects_unknown_visual_kind():
    with pytest.raises(Exception):
        _script(scenes=[{"id": "a", "narration": "x", "visual": {"kind": "explosao"}}])


@pytest.fixture()
def vertical_project(tmp_path, monkeypatch):
    monkeypatch.setattr(project_mod, "WORKSPACE", tmp_path)
    monkeypatch.setattr(project_mod, "SCRATCH", tmp_path / "scratch")
    monkeypatch.setattr(finish, "WORKSPACE", tmp_path)
    brief.brief_new("vertical", "Vertical")
    return project_mod.Project("vertical")


def test_vertical_timeline_shots_say_and_embedded_geo(vertical_project, monkeypatch):
    project = vertical_project
    media = [project.path("assets", "media", name + ".svg") for name in ("primeira", "segunda")]
    for p in media:
        p.write_text('<svg xmlns="http://www.w3.org/2000/svg" width="10" height="10"/>')
        p.with_suffix(".svg.license.json").write_text('{"license":"teste","source":"fixture"}')
    files = [f"projects/vertical/{project.rel(p)}" for p in media]
    script = _script(guide=False, scenes=[
        {"id": "foto", "narration": "Primeira segunda enfim.", "visual": {"kind": "image", "shots": [
            {"file": files[0]}, {"file": files[1], "at": "segunda"}]},
         "say": [{"at": "segunda", "text": "SEGUNDA", "style": "big"}]},
        {"id": "mapa", "narration": "Chegou a Roma.", "visual": {"kind": "geo", "geo": {"pins": ["Roma"]}}},
    ], places={"Roma": {"lat": 41.9, "lon": 12.5}})
    timeline = [{"id": "foto", "start_ms": 0, "dur_ms": 4000}, {"id": "mapa", "start_ms": 4000, "dur_ms": 3000}]
    words = [{"text": "segunda", "start_ms": 1600, "end_ms": 1900}]
    comp = brief.prepare_composition(brief.TEMPLATE, project.scratch("comp"))
    data = brief.video_data(project, script, timeline, words, comp, {})
    assert data["scenes"][0]["shots"][1]["start"] == 1.35
    assert data["scenes"][0]["say"][0]["t"] == 1.6
    assert brief.script_media(script) == files
    assert "segunda.svg" in brief.credits_text(script)
    brief.write_comp(comp, data)
    # Simula o arquivo já preparado pelo módulo, sem codificar mídia.
    clip = project.scratch("mapa.mp4")
    clip.touch()
    monkeypatch.setattr(mapform, "geo_clip", lambda *args: (clip, [(300, "hit")]))
    log = project.log_path("layout")
    clips, effects = mapform.embed_geo(project, script, [0, 1], timeline, words, comp, 0, (1080, 1920), 1, log)
    assert clips == ["mapa.mp4"] and effects == [(4300, "hit")]
    assert mapform.layout_check(comp, log) == []

    index = comp / "index.html"
    probe = """
<script>
const timeline = window.__timelines.main;
const shots = document.querySelectorAll(".print");   // etapa 3: cada foto é uma impressão que cai na pilha
const opacity = (element) => +getComputedStyle(element).opacity;
const result = [1.2, 1.9, 4.8].map((t) => {
  timeline.seek(t, false);
  return [...Array.from(shots, opacity), opacity(document.querySelector(".say")),
          opacity(document.querySelector(".geoclip"))];
});
const pre = document.createElement("pre");
pre.id = "states";
pre.textContent = JSON.stringify(result);
document.body.append(pre);
</script>
"""
    original = index.read_text(encoding="utf-8")
    index.write_text(original.replace("</body>", probe + "</body>"), encoding="utf-8")
    output = subprocess.check_output([finish._chrome(), "--no-sandbox", "--disable-gpu", "--dump-dom",
                                      "--window-size=1080,1920", index.as_uri()], text=True)
    states = json.loads(html.unescape(re.search(r'<pre id="states">(.*?)</pre>', output)[1]))
    assert states[0] == [1, 0, 0, 0]
    assert states[1][:2] == [1, 1] and states[1][2] > 0.9 and states[1][3] == 0   # a anterior fica embaixo
    assert states[2][2:] == [0, 1]

    collision = "<style>#caption {top: 630px; left: 110px; right: 154px;}</style>"
    index.write_text(original.replace("</head>", collision + "</head>"), encoding="utf-8")
    problems = mapform.layout_check(comp, log)
    assert any(p["tipo"] == "sobreposição" and {p["a"], p["b"]} == {"legenda", "ênfase"} for p in problems)


def test_emphasis_replaces_underlying_message_and_set_effect_ends_with_scene(vertical_project):
    project = vertical_project
    script = _script(guide=False, caption_style='none', scenes=[
        {'id': 'quadro', 'narration': 'Olhe o céu.', 'visual': {'kind': 'set', 'set': {
            'name': 'detetive', 'events': [{'do': 'revelar', 'at': 'céu', 'text': 'OLHE O CÉU'}]}}},
        {'id': 'regra', 'narration': 'Condições e ações.', 'visual': {'kind': 'kinetic', 'text': 'Condições e regras'},
         'say': [{'at': 'ações', 'text': 'Uma mensagem principal', 'hold': 1}]},
    ])
    timing = [{'id': 'quadro', 'start_ms': 0, 'dur_ms': 3000}, {'id': 'regra', 'start_ms': 3000, 'dur_ms': 4000}]
    words = [{'text': 'céu', 'start_ms': 500, 'end_ms': 900}, {'text': 'ações', 'start_ms': 4000, 'end_ms': 4500}]
    comp = brief.prepare_composition(brief.TEMPLATE, project.scratch('exclusive-message'))
    data = brief.video_data(project, script, timing, words, comp, {})
    brief.write_comp(comp, data)
    index = comp / 'index.html'
    probe = '''<script>
const visible=e=>{let a=1;for(let n=e;n;n=n.parentElement){const s=getComputedStyle(n);a*=+s.opacity;if(s.visibility==='hidden')return false;}return a>0.5;};
const result=[2,3.2,4.6,6].map(t=>{window.__timelines.main.seek(t,false);return {
 stamp:[...document.querySelectorAll('#setfronts text')].some(visible),
 base:getComputedStyle(window.__VIDEO__.scenes[1].sceneEl).visibility,
 say:[...document.querySelectorAll('.say')].some(visible)};});
const out=document.createElement('pre');out.id='exclusive';out.textContent=JSON.stringify(result);document.body.append(out);
</script>'''
    index.write_text(index.read_text(encoding='utf-8').replace('</body>', probe+'</body>'), encoding='utf-8')
    output = subprocess.check_output([finish._chrome(), '--no-sandbox', '--disable-gpu', '--dump-dom',
                                      '--window-size=1080,1920', index.as_uri()], text=True)
    before, transition, emphasis, after = json.loads(html.unescape(re.search(r'<pre id="exclusive">(.*?)</pre>', output)[1]))
    assert before['stamp']
    assert not transition['stamp'] and not emphasis['stamp']
    assert emphasis['base'] == 'hidden' and emphasis['say']
    assert after['base'] == 'visible' and not after['say']


def test_detective_evidence_and_actor_remain_inside_the_vertical_frame(vertical_project):
    project=vertical_project
    script=_script(guide=True,caption_style='none',scenes=[{'id':'evidence','narration':'Confira as duas pistas.',
        'visual':{'kind':'set','set':{'name':'detetive','events':[
            {'do':'foto','offset_s':.1,'text':'Frase famosa'},
            {'do':'foto','offset_s':.4,'text':'Dado do mapa'}]}}}])
    comp=brief.prepare_composition(brief.TEMPLATE,project.scratch('evidence-bounds'))
    brief.write_comp(comp,brief.video_data(project,script,[{'id':'evidence','start_ms':0,'dur_ms':4000}],[],comp,{}))
    assert mapform.layout_check(comp,project.log_path('evidence-bounds')) == []


def test_vertical_cta_follows_speech_and_stays_visible_during_finale(vertical_project):
    from studio.sfx import speech_events

    narration = "Comente qual ideia mudou sua vida."
    script = _script(guide=False, caption_style="none", scenes=[{
        "id": "pergunta", "narration": narration, "visual": {"kind": "title", "heading": "Ideias"},
        "say": [{"at": "Comente", "text": "Qual ideia?", "style": "cta", "hold": 1.4}],
    }])
    timeline = [{"id": "pergunta", "start_ms": 0, "dur_ms": 4500}]
    words = [{"text": word, "start_ms": 1000 + i * 400, "end_ms": 1350 + i * 400}
             for i, word in enumerate(narration.split())]
    comp = brief.prepare_composition(brief.TEMPLATE, vertical_project.scratch("cta"))
    data = brief.video_data(vertical_project, script, timeline, words, comp, {})
    assert data["scenes"][0]["say"][0]["t"] == 1.0
    assert speech_events(script.scenes[0], timeline[0], words, False) == []
    brief.write_comp(comp, data)
    probe = """
<script>
const call = document.querySelector('#ctal .cta');
const result = [0.7, 1.65, 3].map((t) => {
  window.__timelines.main.seek(t, false);
  return [+getComputedStyle(call).opacity, +getComputedStyle(document.querySelector('#sayl')).opacity];
});
const pre = document.createElement('pre');
pre.id = 'cta-state';
pre.textContent = JSON.stringify(result);
document.body.append(pre);
</script>
"""
    index = comp / "index.html"
    index.write_text(index.read_text(encoding="utf-8").replace("</body>", probe + "</body>"), encoding="utf-8")
    output = subprocess.check_output([finish._chrome(), "--no-sandbox", "--disable-gpu", "--dump-dom",
                                      "--window-size=1080,1920", index.as_uri()], text=True)
    states = json.loads(html.unescape(re.search(r'<pre id="cta-state">(.*?)</pre>', output)[1]))
    assert states == [[0, 1], [1, 0], [0, 0]]


def test_library_glyphs_have_readable_fill_and_outline_while_moving(vertical_project):
    script = _script(guide=False, scenes=[{
        "id": "biblioteca", "narration": "O livro abriu.",
        "visual": {"kind": "set", "set": {"name": "biblioteca", "camera": "static", "events": [
            {"do": "abrir-livro", "offset_s": 0.4}
        ]}},
    }])
    timeline = [{"id": "biblioteca", "start_ms": 0, "dur_ms": 4000}]
    comp = brief.prepare_composition(brief.TEMPLATE, vertical_project.scratch("biblioteca"))
    brief.write_comp(comp, brief.video_data(vertical_project, script, timeline, [], comp, {}))
    index = comp / "index.html"
    probe = """
<script>
const glyph = document.querySelector('.livro-glyph');
const samples = [0.55, 1.25, 2.55].map((t) => {
  window.__timelines.main.seek(t, false);
  const style = getComputedStyle(glyph);
  return [glyph.getBoundingClientRect().top, +style.opacity, style.fill, style.stroke, style.paintOrder];
});
const pre = document.createElement('pre');
pre.id = 'glyph-probe';
pre.textContent = JSON.stringify(samples);
document.body.append(pre);
</script>
"""
    index.write_text(index.read_text(encoding="utf-8").replace("</body>", probe + "</body>"), encoding="utf-8")
    output = subprocess.check_output([finish._chrome(), "--no-sandbox", "--disable-gpu", "--dump-dom",
                                      "--window-size=1080,1920", index.as_uri()], text=True)
    early, moving, late = json.loads(html.unescape(re.search(r'<pre id="glyph-probe">(.*?)</pre>', output)[1]))
    assert early[1] == 0 and moving[1] > 0 and late[1] == 1
    assert late[0] < moving[0]
    assert moving[2:] == late[2:] == ["rgb(52, 32, 24)", "rgb(255, 240, 201)", "stroke"]


def test_vertical_preview_and_final_use_independent_outputs_and_cache(vertical_project, monkeypatch):
    project = vertical_project
    script = _script(guide=False, sfx=False, scenes=[
        {"id": "inicio", "narration": "Abertura", "visual": {"kind": "title", "heading": "Abertura"}},
    ])
    project_mod.write_json(project.path("plan", "script.json"), script)
    project_mod.write_json(project.path("plan", "narration.json"), {
        "scenes": [{"id": "inicio", "start_ms": 0, "dur_ms": 2000}], "words": [], "duration_ms": 2000,
    })
    project.path("analysis", "narration.wav").touch()
    monkeypatch.setattr(brief, "stale_narration", lambda project, script: [])   # o teste é do cache do render
    renders = []

    def fake_render(comp, target, log, quality, workers, fps):
        renders.append((quality, fps))
        target.write_text(f"{quality} {fps}")
        return 0.1

    monkeypatch.setattr(brief, "hyperframes_render", fake_render)
    monkeypatch.setattr(brief, "ffprobe_json", lambda path: {
        "format": {"duration": "2"}, "streams": [{"codec_type": "video", "width": 1080, "height": 1920,
                                                  "codec_name": "h264", "pix_fmt": "yuv420p"}],
    })
    monkeypatch.setattr(draft, "build_audio", lambda *args: {})
    monkeypatch.setattr(draft, "_loudness", lambda *args: {"integrated_lufs": -14, "true_peak_dbtp": -2})
    monkeypatch.setattr(draft, "_contact_sheet", lambda video, out, *args: out.touch())
    monkeypatch.setattr(finish, "probe_layout", lambda *args: {})
    monkeypatch.setattr(mapform, "layout_check", lambda *args: [])

    final = brief.produce(project.slug)
    preview = brief.produce(project.slug, preview=True)
    assert final["qc_ok"] and preview["qc_ok"]
    assert project.path(final["output"]).read_text() == "standard 30"
    assert project.path(preview["output"]).read_text() == "draft 15"
    assert set(project.manifest().steps) == {"produce", "preview"}
    assert brief.produce(project.slug, preview=True)["cached"]
    assert brief.produce(project.slug)["cached"]
    assert renders == [("standard", "30"), ("draft", "15")]


def test_brief_com_embalagem_grava_esqueleto_e_sem_ela_avisa(tmp_path, monkeypatch):
    monkeypatch.setattr(project_mod, "WORKSPACE", tmp_path)
    monkeypatch.setattr(project_mod, "SCRATCH", tmp_path / "scratch")
    r = brief.brief_new("guerra", "Por que a Guerra do Paraguai destruiu o Paraguai?", canal="historia",
                        cartao="3 PAÍSES | CONTRA 1", pergunta="Como um país inteiro perdeu tudo?")
    assert r["retention"] == {"hook_card": ["3 PAÍSES", "CONTRA 1"], "big_question": "Como um país inteiro perdeu tudo?"}
    assert "avisos" not in r and "esqueleto" in r["next"]
    skel = Script.model_validate_json(project_mod.Project("guerra").path("plan", "script.json").read_text(encoding="utf-8"))
    assert skel.channel == "historia" and skel.retention.hook_card == ["3 PAÍSES", "CONTRA 1"] and skel.scenes == []

    r = brief.brief_new("vazio", "Sem embalagem")
    assert r["avisos"][0].startswith("embalagem antes do roteiro: defina título-contraste, cartão e grande pergunta")
    assert not project_mod.Project("vazio").path("plan", "script.json").exists()
    assert "avisos" in brief.brief_new("meio", "Só cartão", cartao="4 ATAQUES|4 FRACASSOS")

    with pytest.raises(project_mod.StudioError, match="2 linhas"):
        brief.brief_new("x1", "X", cartao="A|B|C")
    with pytest.raises(project_mod.StudioError, match="5 palavras"):
        brief.brief_new("x2", "X", cartao="um dois três|quatro cinco seis")
    assert not project_mod.Project("x2").exists()   # erro de embalagem não deixa projeto pela metade
