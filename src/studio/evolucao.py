"""Estado verificável do MESMO trabalho audiovisual; não é catálogo nem renderer."""
from __future__ import annotations

import json
from pathlib import Path
from typing import get_args

from studio.project import WORKSPACE, StudioError, write_json

OBJECTIVE = "evolucao-audiovisual-2026-11"
STATE = "EVOLUCAO_AUDIOVISUAL.json"
PLAN = "PLANO_EVOLUCAO_AUDIOVISUAL.md"
BLOCKS = {
    "E1-01": ("1", {"fichas_familias"}),
    "E1-02": ("1", {"decisoes_reuso"}),
    "E1-03": ("1", {"selecao_casos_novos"}),
    "E2-01": ("2", {"contratos_comportamento"}),
    "E2-02": ("2", {"tempo_legibilidade"}),
    "E2-03": ("2", {"medicao_custo_cache","escuta"}),
    "E2-04": ("2", {"uso_integrado"}),
    "E3-01": ("3", {"galeria_acabamento","medicao_custo_cache"}),
    "E4-01": ("4", {"comparacao_mesma_voz"}),
    "E5-01": ("5", {"geometria_fontes","globo_atlas","medicao_custo_cache"}),
}


def signatures(paths: list[Path], root: Path) -> dict[str,str]:
    from studio.hashing import sha256_file

    return {str(p.relative_to(root)): sha256_file(p) if p.is_file() else "MISSING" for p in paths}


def inventory() -> tuple[set[str], dict[str, str]]:
    from studio.contracts import GuideAct, VisualKind
    from studio.sets import catalog, CATALOG, DEMO
    from studio.sfx import SOUNDS

    ids = {f"set:{name}" for name in catalog()}
    ids |= {f"set:{name}/acao:{action}" for name,meta in catalog().items() for action in meta["acoes"]}
    ids |= {f"variante:{name}" for name in DEMO if "@" in name}
    ids |= {f"visual:{kind}" for kind in get_args(VisualKind)}
    ids |= {f"apresentador:{act}" for act in get_args(GuideAct)}
    ids |= {f"som:{name}" for name in SOUNDS}
    ids |= {"apresentador:rig", "som:mixagem"}
    lock = WORKSPACE / "templates/hyperframes/blocks/hyperframes.lock.json"
    locked=json.loads(lock.read_text("utf-8"))
    ids |= {f"bloco:{p}" for p in locked if p.endswith(".html")}
    sources = [CATALOG, lock, *(lock.parent/p for p in locked),
               WORKSPACE / "src/studio/contracts.py", WORKSPACE / "src/studio/sfx.py",
               WORKSPACE / "src/studio/sets.py", WORKSPACE / "src/studio/repertorio.py",
               *sorted((WORKSPACE / "templates/hyperframes/shared/sets").glob("*.js")),
               WORKSPACE / "templates/hyperframes/shared/guide.js",
               WORKSPACE / "templates/hyperframes/explainer-v1/index.html",
               WORKSPACE / "templates/hyperframes/documentary-v1/index.html",
               WORKSPACE / "templates/hyperframes/map-v1/index.html"]
    return ids, signatures(sources,WORKSPACE)


def initial_state(ids: set[str], sources: dict) -> dict:
    return {"schema_version": 1, "objetivo_id": OBJECTIVE, "plano": PLAN,
        "etapas": {"1":"reaberta", "2":"reaberta", "3":"aguardando", "4":"aguardando", "5":"aguardando"},
        "baseline_fontes": sources,
        "blocos": {key:{"estado":"pendente","provas":[],"revisao":None} for key in BLOCKS},
        "proximo_bloco": {"id":"E1-01", "acao":"Auditar a família rios/confluência por ação; comparar recurso anterior e exemplo novo, registrar lacunas e decisão de reaproveitamento.",
            "recursos":["set:confluencia-rio","set:motion-fluxo"],
            "entrega":".data/auditorias/integracao-acervo/familias/rios-confluencia.md"},
        "historico_preservado": [
            {"path":".data/auditorias/motion-parte2/ENTREGA.md","limite":"seis aplicações e amostras; não conclusão global"},
            {"path":".data/auditorias/integracao-acervo/diagnostico.md","limite":"consulta estrutural preliminar; auditoria editorial/visual pendente"}],
        "cobertura": {key: {f"etapa_{stage}": {"estado":"pendente","provas":[],"revisao":None}
                            for stage in (1,2)} for key in sorted(ids)}}


def initialize() -> dict:
    path = WORKSPACE / STATE
    created = not path.exists()
    if created:
        _plan_identity()
        ids, sources = inventory()
        write_json(path, initial_state(ids, sources))
    return {"criado":created,"reiniciado":False,**status()}


def check(data: dict, ids: set[str], sources: dict, root: Path) -> dict:
    errors = []
    if data.get("schema_version")!=1 or set(data.get("etapas",{}))!={"1","2","3","4","5"}:
        errors.append("estrutura do plano divergente: preservar identidade e as cinco etapas")
    allowed={"pendente","reaberta","aguardando","em_andamento","concluida"}
    if any(state not in allowed for state in data.get("etapas",{}).values()):
        errors.append("estado de etapa desconhecido")
    if data.get("objetivo_id") != OBJECTIVE:
        errors.append("objetivo divergente: não tratar esta retomada como projeto novo")
    rows = data.get("cobertura", {})
    missing, extra = sorted(ids-set(rows)), sorted(set(rows)-ids)
    if missing or extra:
        errors.append("cobertura diverge do inventário real")
    drift = sorted(k for k in set(sources)|set(data.get("baseline_fontes",{}))
                   if sources.get(k) != data.get("baseline_fontes",{}).get(k))
    if drift:
        errors.append("fontes mudaram: registrar revisão da baseline e revalidar o impacto antes de fechar")
    absent=sorted(key for key,value in sources.items() if value=="MISSING")
    if absent:
        errors.append("arquivos fonte ausentes; o lock não comprova a presença dos blocos")
    pending = {"1":[],"2":[]}

    def exists(value):
        if not isinstance(value,str):
            return False
        path=(root/value).resolve()
        return path.is_relative_to(root.resolve()) and path.is_file()

    def proven(item,key,required):
        proofs=item.get("provas",[])
        return (item.get("estado") in ("validado","preservado") and exists(item.get("revisao"))
                and bool(proofs) and all(isinstance(p,dict) and exists(p.get("path")) and
                                        key in p.get("cobre",[]) for p in proofs)
                and required <= {p.get("tipo") for p in proofs if isinstance(p,dict)})

    for key in sorted(ids):
        row=rows.get(key,{})
        for stage in ("1","2"):
            item=row.get(f"etapa_{stage}",{})
            state=item.get("estado")
            proofs=item.get("provas",[])
            valid = state in ("validado","preservado","fora_producao")
            valid = valid and bool(proofs) and exists(item.get("revisao"))
            valid = valid and all(isinstance(p,dict) and exists(p.get("path")) and key in p.get("cobre",[]) for p in proofs)
            kinds={p.get("tipo") for p in proofs if isinstance(p,dict)}
            if state == "fora_producao":
                valid = valid and key.startswith("bloco:") and bool(item.get("justificativa"))
            elif stage == "1":
                valid = valid and bool(kinds & {"ficha","decisao_reuso","fonte_tecnica"})
            elif stage == "2":
                valid = valid and "teste" in kinds
                valid = valid and ("escuta" in kinds if key.startswith("som:") else
                                   bool(kinds & {"quadros_exportados","sequencia_temporal"}))
            if not valid:
                pending[stage].append(key)
    pending_blocks={str(stage):[] for stage in range(1,6)}
    for key,(stage,required) in BLOCKS.items():
        if not proven(data.get("blocos",{}).get(key,{}),key,required):
            pending_blocks[stage].append(key)
    can_close = not errors and not any(pending.values()) and not pending_blocks['1'] and not pending_blocks['2']
    for stage in ("1","2"):
        if data.get("etapas",{}).get(stage)=="concluida" and (pending[stage] or pending_blocks[stage] or errors):
            errors.append(f"etapa {stage}: conclusão declarada sem cobertura/evidência suficiente")
    for stage in ("3","4","5"):
        state=data.get("etapas",{}).get(stage)
        if state in ("em_andamento","concluida"):
            prior=all(data.get("etapas",{}).get(str(s))=="concluida" for s in range(1,int(stage)))
            if not prior or not can_close:
                errors.append(f"avanço incompatível na etapa {stage}: anteriores ainda não comprovadas")
        if state=="concluida" and pending_blocks[stage]:
            errors.append(f"etapa {stage}: conclusão declarada sem entregáveis/revisão")
    counts={prefix:sum(k.startswith(prefix+":") and "/acao:" not in k for k in ids)
            for prefix in ("set","variante","visual","apresentador","som","bloco")}
    counts["acoes_set"]=sum("/acao:" in k for k in ids)
    return {"objetivo_id":data.get("objetivo_id"),"plano":PLAN,"etapas":data.get("etapas"),
            "inventario":counts,"itens_total":len(ids),"pendentes":{s:len(v) for s,v in pending.items()},
            "pode_fechar_1_2":can_close and not errors,"erros":errors,"ids_ausentes":missing,"ids_extras":extra,
            "fontes_alteradas":drift,"fontes_ausentes":absent,"blocos_pendentes":pending_blocks,
            "proximo_bloco":data.get("proximo_bloco"),"historico_preservado":data.get("historico_preservado",[]),
            "limite":"Verificação de cobertura/rastreio; a qualidade das provas exige revisão independente do escopo inteiro."}


def _plan_identity() -> None:
    path=WORKSPACE/PLAN
    if not path.is_file():
        raise StudioError(f"plano original ausente: recuperar {PLAN}, não reiniciar o objetivo")
    text=path.read_text("utf-8")
    if OBJECTIVE not in text or any(key not in text for key in BLOCKS):
        raise StudioError("identidade/entregáveis do plano divergentes: conferir a mesma evolução antes de retomar")


def status() -> dict:
    _plan_identity()
    path=WORKSPACE/STATE
    if not path.exists():
        raise StudioError(f"estado não inicializado; leia {PLAN} e execute studio evolucao iniciar uma vez")
    data=json.loads(path.read_text("utf-8"))
    ids,sources=inventory()
    return check(data,ids,sources,WORKSPACE)
