"""Integração do catálogo inteiro, sem produzir episódios ou aprovar estética."""
import html
import json
import re
import subprocess

import cv2
import numpy as np
import pytest

from studio import brief, finish, project as project_mod, repertorio, sets
from studio.contracts import Script
from studio.project import StudioError


def test_editorial_coverage_uses_all_registered_sets_and_actions():
    report = repertorio.coverage()
    assert report["cenarios"] == 64 and report["acoes"] == 222
    assert not report["sem_associacao_a_receita"] and not report["referencias_inexistentes"]
    for name, meta in sets.catalog().items():
        card = repertorio.ficha(name)
        assert card["acoes"] is meta["acoes"]
        assert card["params"] == meta.get("params", {})
        assert card["receitas_candidatas"]


def test_queries_include_existing_and_new_resources_without_new_only_bias():
    ids = {r["id"] for r in repertorio.query(recipe="comparacao-controlada")["candidatos"]}
    assert {"set:balanca", "set:queda-livre", "set:motion-comparacao"} <= ids
    assert [c["id"] for c in repertorio.query(fmt="map")["candidatos"]] == ["mapa:v2"]   # formato map: só a ficha do mapa novo
    assert repertorio.ficha("pendulo")["revisao_visual"] == "sem_nova_auditoria_nesta_evolucao"
    assert repertorio.query(name="set:geometria@circulo")["exemplo"]["visual"]["set"]["params"]["tipo"] == "circulo"


def test_explicit_card_cannot_silently_ignore_filters_and_report_keeps_variant():
    with pytest.raises(StudioError,match="filtros sem --id"):
        repertorio.query(name="set:pendulo",fmt="map")
    scene=repertorio.example_scene('geometria@circulo')
    script=Script.model_validate({'project':'test','title':'Círculo','scenes':[scene]})
    resource=repertorio.script_resources(script,[scene['id']])[0]
    assert resource['params']['tipo']=='circulo'
    assert resource['eventos'][0]['do']=='construir' and resource['eventos'][0]['offset_ms']==1400


def test_river_family_discovery_routes_both_resources_and_preserves_variant_behavior():
    for text in ('rios', 'confluência', 'sedimentos'):
        candidates = repertorio.query(text=text)['candidatos']
        rivers = {row['id']: row for row in candidates if row['fichas_familia']}
        assert {'set:confluencia-rio', 'set:motion-fluxo'} <= rivers.keys()
        assert rivers['set:confluencia-rio']['fichas_familia'] == rivers['set:motion-fluxo']['fichas_familia']
    for mode in ('sedimentos', 'propriedades', 'mistura'):
        card = repertorio.ficha('confluencia-rio@' + mode)
        spec = card['exemplo']['visual']['set']
        assert spec['params']['mode'] == mode
        script = Script.model_validate({'project':'rios', 'title':'Rios', 'scenes':[card['exemplo']]})
        sets.check(script)
        if mode == 'propriedades':
            assert {e['do'] for e in spec['events']} == {'temperatura', 'densidade', 'fluxo'}
        assert (project_mod.WORKSPACE / card['fichas_familia'][0]['path']).is_file()


def test_comparison_family_routes_existing_and_new_without_inventing_modes():
    expected = {'set:oficina-jogo', 'set:balanca', 'set:grafico', 'set:motion-comparacao'}
    for word in ('amortecimento', 'comparativo'):
        rows = {row['id']:row for row in repertorio.query(recipe='comparacao-controlada',text=word)['candidatos']}
        assert expected <= rows.keys()
        guides = [rows[key]['fichas_familia'] for key in expected]
        assert all(guide == guides[0] for guide in guides)
        assert (project_mod.WORKSPACE / guides[0][0]['path']).is_file()
    # Oficina não usa mode no JS; não criar variantes de capacidade inexistentes.
    assert repertorio.ficha('oficina-jogo')['variantes_exemplo'] == []
    graph = repertorio.example_scene('grafico')['visual']['set']
    assert len(graph['params']['funcoes']) == sum(e['do']=='desenhar' for e in graph['events']) == 2
    assert not repertorio.query(recipe='comparacao-controlada',text='amortecimento',fmt='map')['candidatos']


def test_scale_family_routes_existing_and_new_and_report_preserves_camera_path():
    expected={'set:fabrica','set:relogio','set:motion-escala'}
    rows={r['id']:r for r in repertorio.query(recipe='escala-contexto',text='engrenagens')['candidatos']}
    assert expected <= rows.keys()
    assert all(rows[key]['fichas_familia'][0]['id']=='escala-mecanismos' for key in expected)
    assert (project_mod.WORKSPACE / rows['set:fabrica']['fichas_familia'][0]['path']).is_file()
    scene=repertorio.example_scene('motion-escala')
    script=Script.model_validate({'project':'escala','title':'Detalhe','scenes':[scene]})
    resource=repertorio.script_resources(script,[scene['id']])[0]
    assert resource['camera']=='static'
    assert resource['camera_moves']==[{'offset_ms':1900,'duration_ms':1000,'focus':[998.,480.],'zoom':1.35}]
    assert resource['fichas_familia']==rows['set:motion-escala']['fichas_familia']


def test_archive_discovery_and_image_report_use_existing_contract():
    rows={r['id']:r for r in repertorio.query(text='acervo')['candidatos']}
    assert {'set:motion-acervo','set:detetive','visual:image'} <= rows.keys()
    evidence={r['id'] for r in repertorio.query(recipe='acervo-evidencia',text='acervo')['candidatos']}
    assert {'set:motion-acervo','visual:image'} <= evidence
    assert 'set:detetive' not in evidence
    card=repertorio.query(name='visual:image')
    assert card['formatos']==['vertical','wide'] and 'shots' in card['campos_contrato']
    assert not repertorio.query(fmt='map',text='acervo')['candidatos']
    scene={'id':'foto','narration':'Documento','visual':{'kind':'image','file':'real.png',
        'focus':[.2,.6],'shots':[{'file':'real.png'},{'file':'outro.png','at':'Documento'}]}}
    script=Script.model_validate({'project':'acervo','title':'Foto','scenes':[scene]})
    resource=repertorio.script_resources(script,['foto'])[0]
    assert resource['id']=='visual:image' and resource['visual']['focus']==[.2,.6]
    assert resource['visual']['shots'][1]['file']=='outro.png'
    assert resource['fichas_familia']==card['fichas_familia']


def test_experiment_family_preserves_variants_guide_and_contact_sequence():
    rows={r['id']:r for r in repertorio.query(recipe='palito-experimento',text='contato')['candidatos']}
    assert {'set:motion-experimento','set:laboratorio','set:rotinas-jogo','apresentador:reach'} <= rows.keys()
    for mode in ('rua','porta'):
        card=repertorio.ficha('rotinas-jogo@'+mode)
        assert card['exemplo']['visual']['set']['params']['mode']==mode
    reach=repertorio.query(name='apresentador:reach')
    assert 'point_to' in reach['campos_contrato']
    scene=repertorio.example_scene('motion-experimento')
    scene['guide']=[{'act':'point','at':'Demonstração'}]
    script=Script.model_validate({'project':'experimento','title':'Contato','scenes':[scene]})
    sets.check(script)
    result=repertorio.script_resources(script,[scene['id']])[0]
    assert result['guide']==[{'act':'point','at':'Demonstração'}]
    assert result['acoes']==['preparar','pegar','transportar','verter','concluir']


def test_pendulum_and_ramp_discovery_preserves_shared_guide_and_parameters():
    rows={r['id']:r for r in repertorio.query(recipe='mecanismo-causal',text='energia atrito')['candidatos']}
    expected={'set:pendulo','set:plano-inclinado'}
    assert expected <= rows.keys()
    assert rows['set:pendulo']['fichas_familia']==rows['set:plano-inclinado']['fichas_familia']
    assert rows['set:pendulo']['fichas_familia'][0]['id']=='fisica-pendulo-rampa'
    for name in ('pendulo','plano-inclinado'):
        scene=repertorio.example_scene(name)
        script=Script.model_validate({'project':'mecanica','title':'Modelo','scenes':[scene]})
        sets.check(script)
        compiled=sets.scene_set(script.scenes[0],{'start_ms':0,'dur_ms':15000},[])
        resource=repertorio.script_resources(script,[scene['id']])[0]
        assert resource['params']==compiled['params']
        assert resource['acoes']==[event['do'] for event in compiled['events']]
    assert repertorio.ficha('plano-inclinado')['exemplo']['visual']['set']['params']['atrito']==0.2
    assert not repertorio.query(recipe='mecanismo-causal',text='energia atrito',fmt='map')['candidatos']


def test_kinematics_family_exposes_same_guide_and_preserves_event_clock():
    rows={r['id']:r for r in repertorio.query(recipe='mecanismo-causal',text='cinemática')['candidatos']}
    expected={'set:queda-livre','set:lancamento'}
    assert expected <= rows.keys()
    assert all(rows[key]['fichas_familia'][0]['id']=='fisica-queda-lancamento' for key in expected)
    assert rows['set:queda-livre']['fichas_familia']==rows['set:lancamento']['fichas_familia']
    for name in ('queda-livre','lancamento'):
        scene=repertorio.example_scene(name)
        script=Script.model_validate({'project':'cinematica','title':'Movimento','scenes':[scene]})
        sets.check(script)
        resource=repertorio.script_resources(script,[scene['id']])[0]
        assert resource['acoes']==[e['do'] for e in scene['visual']['set']['events']]
        assert resource['params']==sets.params_of(sets.catalog()[name],scene['visual']['set']['params'])
    scene={'id':'queda','narration':'A pedra cai','visual':{'kind':'set','set':{
        'name':'queda-livre','params':{'altura':20,'g':10,'objeto':'pedra'},
        'events':[{'do':'soltar','offset_ms':1500},{'do':'tempo','offset_ms':4000}]}}}
    script=Script.model_validate({'project':'cinematica','title':'Movimento','scenes':[scene]})
    sets.check(script)
    compiled=sets.scene_set(script.scenes[0],{'start_ms':1000,'dur_ms':6000},[],t_shift=1)
    assert [event['t'] for event in compiled['events']]==[1.5,4]
    assert compiled['params']=={'altura':20,'g':10,'objeto':'pedra'}
    assert not repertorio.query(recipe='mecanismo-causal',text='cinemática',fmt='map')['candidatos']


def test_math_family_routes_three_existing_sets_and_preserves_authored_content():
    rows={r['id']:r for r in repertorio.query(text='álgebra')['candidatos']}
    expected={'set:formula','set:geometria','set:quadro-negro'}
    assert expected <= rows.keys()
    assert all(rows[key]['fichas_familia'][0]['id']=='matematica-visual' for key in expected)
    assert repertorio.example_scene('geometria')['visual']['set'] == repertorio.example_scene('geometria@pitagoras')['visual']['set']
    for mode, actions in {'pitagoras':{'construir','quadrados','somar'},
                          'circulo':{'construir','diametro','pi'},
                          'angulos':{'construir','angulos'}}.items():
        card=repertorio.query(name='set:geometria@'+mode)
        scene=card['exemplo']
        script=Script.model_validate({'project':'matematica','title':'Figura','scenes':[scene]})
        sets.check(script)
        resource=repertorio.script_resources(script,[scene['id']])[0]
        assert resource['params']['tipo']==mode and set(resource['acoes'])==actions
    scene={'id':'quadro','narration':'Duas ideias','visual':{'kind':'set','set':{
        'name':'quadro-negro','texts':['Hipótese inicial'],
        'events':[{'do':'escrever','text':'Consequência','offset_ms':1400}]}}}
    script=Script.model_validate({'project':'matematica','title':'Lousa','scenes':[scene]})
    sets.check(script)
    resource=repertorio.script_resources(script,['quadro'])[0]
    assert resource['texts']==['Hipótese inicial']
    assert resource['eventos'][0]['text']=='Consequência'
    assert not repertorio.query(text='álgebra',fmt='map')['candidatos']


def test_transition_sources_are_references_not_executable_script_resources():
    result=repertorio.query(recipe='transicao-continua',text='transicao')
    assert {r['id'] for r in result['candidatos']}=={'set:motion-transicao'}
    refs=result['referencias_para_adaptacao']
    assert len(refs)==3 and all(not r['pronto_para_roteiro'] for r in refs)
    for ref in refs:
        assert repertorio.query(name=ref['id'])==ref
        assert (project_mod.WORKSPACE / ref['fonte']).is_file()
        assert ref['integracao']=='vendorizado_nao_integrado'
    with pytest.raises(StudioError):
        repertorio.query(name='bloco:../../fora.html')
    with pytest.raises(ValueError):
        Script.model_validate({'project':'test','title':'Passagem','scenes':[
            {'id':'p','narration':'Passagem','visual':{'kind':'image','file':'x.png','trans':'radial'}}]})


@pytest.mark.parametrize("fmt", ["vertical", "wide"])
def test_all_sets_and_existing_variants_mount_and_execute_without_browser_errors(tmp_path, monkeypatch, fmt):
    monkeypatch.setattr(project_mod, "WORKSPACE", tmp_path)
    monkeypatch.setattr(project_mod, "SCRATCH", tmp_path / "scratch")
    monkeypatch.setattr(finish, "WORKSPACE", tmp_path)
    media=tmp_path/"fixture.png"
    cv2.imwrite(str(media),np.full((400,800,3),140,np.uint8))
    media.with_suffix('.png.license.json').write_text(json.dumps({"license":"original-test","source":"test","author":"Teste"}))
    names=list(sets.catalog())+sorted(n for n in sets.DEMO if '@' in n)
    scenes=[repertorio.example_scene(n,'fixture.png') for n in names]
    for i,scene in enumerate(scenes):
        scene['id']=f's{i}'
    script=Script.model_validate({"project":"repertorio-test","title":"Acervo completo","format":fmt,
                                 "guide":True,"caption_style":"none","scenes":scenes})
    sets.check(script)
    comp=brief.prepare_composition('documentary-v1' if fmt=='wide' else brief.TEMPLATE,tmp_path/'comp')
    timeline=[]; samples=[]; start=0
    for scene in script.scenes:
        events=scene.visual.set.events
        duration=max(e.offset_ms or 0 for e in events)+3500
        timeline.append({'id':scene.id,'start_ms':start,'dur_ms':duration})
        samples.extend((start+(e.offset_ms or 0)+800)/1000 for e in events)
        start+=duration
    data=brief.video_data(project_mod.Project('repertorio-test'),script,timeline,[],comp,{})
    data.update(finale=[],last_word=None,selo=None,offset=0)
    brief.write_comp(comp,data)
    js="""<script>try{const expected=%s,missing=expected.filter(n=>!window.Sets.REG[n]),extra=Object.keys(window.Sets.REG).filter(n=>!expected.includes(n));
for(const t of %s)window.__timelines.main.seek(t,false);
const p=document.createElement('pre');p.id='audit-result';p.textContent=JSON.stringify({missing,extra,errors:window.auditErrors||[],samples:%d});document.body.append(p);
}catch(e){document.body.append('AUDIT_ERROR:'+e.stack);}</script>""" % (json.dumps(list(sets.catalog())),json.dumps(samples),len(samples))
    index=(comp/'index.html').read_text('utf-8').replace('<head>',"<head><script>window.auditErrors=[];window.addEventListener('error',e=>auditErrors.push(e.message));</script>")
    probe=comp/'audit.html'
    probe.write_text(index.replace('</body>',js+'</body>'),'utf-8')
    raw=subprocess.check_output([finish._chrome(),'--no-sandbox','--disable-gpu','--allow-file-access-from-files',
        '--virtual-time-budget=1000','--dump-dom',probe.as_uri()],text=True,stderr=subprocess.DEVNULL,timeout=120)
    match=re.search(r'<pre id="audit-result">(.*?)</pre>',raw)
    assert match,raw[-1800:]
    result=json.loads(html.unescape(match[1]))
    assert not result['missing'] and not result['extra'] and not result['errors'],result
    assert result["samples"] >= 222
