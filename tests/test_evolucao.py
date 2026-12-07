import json

from studio import evolucao


def approve_blocks(data,tmp_path,stages):
    for key,(stage,kinds) in evolucao.BLOCKS.items():
        if stage not in stages:
            continue
        name=key+'.md'
        (tmp_path/name).write_text('fixture do contrato de rastreio')
        data['blocos'][key]={'estado':'validado','revisao':name,
            'provas':[{'path':name,'tipo':kind,'cobre':[key]} for kind in kinds]}


def test_missing_old_action_or_changed_source_blocks_closure(tmp_path):
    ids={"set:antigo","set:antigo/acao:agir","set:motion-exemplo"}
    data=evolucao.initial_state(ids,{"catalog":"a"})
    del data['cobertura']['set:antigo/acao:agir']
    data['etapas']['1']='concluida'
    report=evolucao.check(data,ids,{"catalog":"b"},tmp_path)
    assert not report['pode_fechar_1_2']
    assert report['ids_ausentes']==['set:antigo/acao:agir']
    assert report['fontes_alteradas']==['catalog']
    assert any('conclusão declarada' in error for error in report['erros'])


def test_tests_alone_do_not_certify_visuals_or_audio(tmp_path):
    ids={'set:antigo/acao:agir','som:hit'}
    data=evolucao.initial_state(ids,{})
    (tmp_path/'teste.json').write_text('{}')
    (tmp_path/'revisao.md').write_text('Escopo de revisão')
    for key in ids:
        for stage in ('1','2'):
            data['cobertura'][key]['etapa_'+stage]={
                'estado':'validado','revisao':'revisao.md',
                'provas':[{'path':'teste.json','tipo':'teste','cobre':[key]}]}
    report=evolucao.check(data,ids,{},tmp_path)
    assert report['pendentes']['1']==2 and report['pendentes']['2']==2
    assert not report['pode_fechar_1_2']
    data['etapas']['3']='em_andamento'
    assert any('avanço incompatível' in e for e in evolucao.check(data,ids,{},tmp_path)['erros'])


def test_scoped_evidence_and_review_required_and_stage1_can_close_first(tmp_path):
    ids={'set:antigo/acao:agir'}
    data=evolucao.initial_state(ids,{})
    for name in ('ficha.md','teste.json','quadros.png','revisao.md'):
        (tmp_path/name).write_text('fixture de estrutura, não prova artística')
    key=next(iter(ids))
    row=data['cobertura'][key]
    row['etapa_1']={'estado':'validado','revisao':'revisao.md',
                   'provas':[{'path':'ficha.md','tipo':'ficha','cobre':[key]}]}
    approve_blocks(data,tmp_path,{'1'})
    data['etapas']['1']='concluida'
    report=evolucao.check(data,ids,{},tmp_path)
    assert not report['erros'] and not report['pode_fechar_1_2']
    row['etapa_2']={'estado':'validado','revisao':'revisao.md','provas':[
        {'path':'teste.json','tipo':'teste','cobre':[key]},
        {'path':'quadros.png','tipo':'quadros_exportados','cobre':[key]}]}
    assert not evolucao.check(data,ids,{},tmp_path)['pode_fechar_1_2']
    approve_blocks(data,tmp_path,{'2'})
    assert evolucao.check(data,ids,{},tmp_path)['pode_fechar_1_2']
    row['etapa_2']['provas'][1]['cobre']=['outro']
    assert not evolucao.check(data,ids,{},tmp_path)['pode_fechar_1_2']


def test_initialize_never_resets_existing_work(tmp_path,monkeypatch):
    monkeypatch.setattr(evolucao,'WORKSPACE',tmp_path)
    monkeypatch.setattr(evolucao,'inventory',lambda:({'set:antigo'},{}))
    (tmp_path/evolucao.PLAN).write_text(evolucao.OBJECTIVE+' '+' '.join(evolucao.BLOCKS))
    assert evolucao.initialize()['criado']
    path=tmp_path/evolucao.STATE
    data=json.loads(path.read_text())
    data['proximo_bloco']['id']='E1-02'
    path.write_text(json.dumps(data))
    second=evolucao.initialize()
    assert not second['criado'] and not second['reiniciado']
    assert second['proximo_bloco']['id']=='E1-02'


def test_current_plan_covers_live_sources_and_has_stable_identity():
    report=evolucao.status()
    assert report['objetivo_id']==evolucao.OBJECTIVE
    assert not report['ids_ausentes'] and not report['ids_extras'] and not report['erros']
    assert report['inventario']['variante'] > 0


def test_stage5_cannot_skip_stage3_or_stage4_and_completion_needs_own_proofs(tmp_path):
    data=evolucao.initial_state(set(),{})
    approve_blocks(data,tmp_path,{'1','2'})
    data['etapas'].update({'1':'concluida','2':'concluida','5':'em_andamento'})
    assert any('avanço incompatível na etapa 5' in e for e in evolucao.check(data,set(),{},tmp_path)['erros'])
    data['etapas']['5']='aguardando'
    data['etapas']['3']='concluida'
    assert any('etapa 3: conclusão' in e for e in evolucao.check(data,set(),{},tmp_path)['erros'])


def test_real_file_signature_detects_changed_or_deleted_block(tmp_path):
    block=tmp_path/'block.html'
    block.write_text('v1')
    first=evolucao.signatures([block],tmp_path)
    block.write_text('v2')
    assert evolucao.signatures([block],tmp_path)!=first
    block.unlink()
    current=evolucao.signatures([block],tmp_path)
    report=evolucao.check(evolucao.initial_state(set(),first),set(),current,tmp_path)
    assert report['fontes_ausentes']==['block.html']
    assert not report['pode_fechar_1_2']


def test_cli_refuses_closure_while_pending(monkeypatch,capsys):
    from studio.cli import main

    monkeypatch.setattr(evolucao,'status',lambda:{'pode_fechar_1_2':False,'pendentes':{'1':1,'2':1}})
    assert main(['evolucao','status','--verificar-fechamento'])==1
    assert json.loads(capsys.readouterr().out)['pode_fechar_1_2'] is False
