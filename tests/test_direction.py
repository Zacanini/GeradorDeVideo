import copy
import json
from pathlib import Path

import pytest
from pydantic import ValidationError

from studio import direction
from studio.contracts import Script


def _script():
    return Script.model_validate({"project": "demo", "title": "Teste", "scenes": [
        {"id": "a", "narration": "A corrente avança. A água troca de lado aos poucos.",
         "visual": {"kind": "kinetic", "text": "Água"}},
        {"id": "b", "narration": "Olhe a região.", "visual": {"kind": "kinetic", "text": "Região"}},
    ]})


def _plan():
    return {"schema_version": 1, "project": "demo", "scope": "trecho", "scene_ids": ["a"],
            "timing": "estimado", "thesis": "Observar troca", "visual_rule": "Modelo identificado",
            "continuity": "Referência espacial estável", "shots": [{
                "id": "troca", "scene_id": "a", "recipe": "mecanismo-causal", "start_ms": 0, "end_ms": 4000,
                "intent": "Ver a troca", "subject": "Corrente", "visual_action": "Marcador cruza a interface",
                "composition": "Interface central, legenda fora", "camera": "Fixa", "guide": "Observa",
                "audio": "Sem efeito", "exit_state": "Marcador no outro lado", "implementation": "existente",
                "implementation_evidence": "Fixture de teste; não comprova renderer", "limitations": [],
                "acceptance": ["Trajetória identificável"], "beats": [{
                    "start_ms": 0, "end_ms": 4000, "at": "água troca", "action": "Cruzar",
                    "evidence": "Marcador sai de uma origem e chega ao outro lado"}]}]}


def _check(data=None):
    return direction.validate(direction.DirectionPlan.model_validate(data or _plan()), _script(),
                              {"recipes": [{"id": "mecanismo-causal"}]})


def test_valid_plan_never_claims_visual_or_audio_approval():
    report = _check()
    assert report["estrutura_ok"] and report["pronto_para_storyboard"]
    assert report["aprovacao_visual"] == "nao_realizada"
    assert "alinhamento com áudio real" in report["verificacoes_pendentes"]
    assert report["scope"] == "trecho" and report["avisos"]


def test_direction_reports_actual_legacy_resource_from_script():
    from studio.contracts import Visual

    script = _script()
    script.scenes[0].narration = "A balança compara os pesos."
    script.scenes[0].visual = Visual.model_validate({"kind":"set","set":{
        "name":"balanca","events":[{"do":"pesar-esquerda","at":"pesos"}]}})
    plan = _plan()
    shot = plan["shots"][0]
    shot.update(recipe="comparacao-controlada",subject="Dois pratos",intent="Comparar as massas",
                visual_action="O prato carregado desce",implementation_evidence="set:balanca / pesar-esquerda")
    shot["beats"][0]["at"] = "pesos"
    report = direction.validate(direction.DirectionPlan.model_validate(plan),script,
                                {"recipes":[{"id":"comparacao-controlada"}]})
    assert report["estrutura_ok"]
    resource = report["recursos_do_roteiro"][0]
    assert resource["id"] == "set:balanca" and resource["acoes"] == ["pesar-esquerda"]
    assert "comparacao-controlada" in resource["receitas_candidatas"]


def test_adaptation_is_structurally_valid_but_not_ready():
    data = _plan()
    data["shots"][0].update(implementation="adaptar", limitations=["Trajetória não implementada"])
    report = _check(data)
    assert report["estrutura_ok"] and not report["pronto_para_storyboard"]
    assert report["lacunas"][0]["plano"] == "troca"


def test_declared_limitation_blocks_readiness_even_when_claimed_existing():
    data = _plan()
    data["shots"][0]["limitations"] = ["A ação existe mas o enquadramento corta seu resultado"]
    report = _check(data)
    assert report["estrutura_ok"] and not report["pronto_para_storyboard"]
    assert report["lacunas"][0]["estado"] == "existente"


@pytest.mark.parametrize("cue", ["água avança", "troca de vapor", "...", "trocar"])
def test_cue_must_exist_as_contiguous_words_not_only_related_words(cue):
    data = _plan()
    data["shots"][0]["beats"][0]["at"] = cue
    assert not _check(data)["estrutura_ok"]


def test_cue_accents_case_and_punctuation_are_normalized():
    data = _plan()
    data["shots"][0]["beats"][0]["at"] = "ÁGUA, TROCA!"
    assert _check(data)["estrutura_ok"]


def test_occurrence_is_checked():
    data = _plan()
    data["shots"][0]["beats"][0]["occurrence"] = 2
    assert not _check(data)["estrutura_ok"]


@pytest.mark.parametrize("value", [0.0, "0", False])
def test_critical_times_do_not_coerce_float_string_or_bool(value):
    data = _plan()
    data["shots"][0]["start_ms"] = value
    with pytest.raises(ValidationError):
        direction.DirectionPlan.model_validate(data)


def test_complete_scope_cannot_hide_omitted_scenes():
    data = _plan()
    data["scope"] = "completo"
    assert not _check(data)["estrutura_ok"]


def test_unknown_recipe_and_foreign_project_are_rejected():
    data = _plan()
    data["project"] = "outro"
    data["shots"][0]["recipe"] = "globo-automatico"
    assert len(_check(data)["erros"]) == 2


def test_duplicate_shot_and_overlapping_intervals_are_rejected():
    data = _plan()
    data["shots"].append(copy.deepcopy(data["shots"][0]))
    assert len(_check(data)["erros"]) == 2


def test_unplanned_interval_blocks_readiness_without_claiming_visual_judgment():
    data = _plan()
    shot = data["shots"][0]
    shot["start_ms"] = shot["beats"][0]["start_ms"] = 100
    report = _check(data)
    assert report["estrutura_ok"] and not report["pronto_para_storyboard"]


@pytest.mark.parametrize("field", ["limitations", "acceptance"])
def test_empty_items_cannot_fill_evidence_lists(field):
    data = _plan()
    data["shots"][0][field] = ["   "]
    with pytest.raises(ValidationError):
        direction.DirectionPlan.model_validate(data)


def test_shots_cannot_reorder_the_existing_narration():
    data = _plan()
    data["scene_ids"] = ["a", "b"]
    second = copy.deepcopy(data["shots"][0])
    second.update(id="regiao", scene_id="b")
    second["beats"][0]["at"] = "região"
    data["shots"].insert(0, second)
    assert "planos fora da ordem das cenas do roteiro" in _check(data)["erros"]


@pytest.mark.parametrize("change", ["outside", "empty", "invented-field", "missing-limitation"])
def test_invalid_shot_contract_is_rejected(change):
    data = _plan()
    shot = data["shots"][0]
    if change == "outside":
        shot["beats"][0]["end_ms"] = 4001
    elif change == "empty":
        shot["beats"][0]["end_ms"] = 0
    elif change == "invented-field":
        shot["camera_target"] = [100, 200]
    else:
        shot["implementation"] = "novo"
    with pytest.raises(ValidationError):
        direction.DirectionPlan.model_validate(data)


def test_cli_returns_failure_for_bad_structure_and_does_not_create_report(monkeypatch, capsys):
    from studio.cli import main

    monkeypatch.setattr(direction, "check", lambda slug, path: {"estrutura_ok": False, "erros": ["âncora ausente"]})
    assert main(["direcao", "demo"]) == 1
    assert json.loads(capsys.readouterr().out)["erros"] == ["âncora ausente"]


def test_committed_example_matches_real_script_and_reports_work_remaining():
    root = Path(__file__).resolve().parents[1]
    data = json.loads((root / "agent-skills/direcao-audiovisual/assets/encontro-direcao.json").read_text("utf-8"))
    plan = direction.DirectionPlan.model_validate(data)
    # Extratos de narração, não uma dependência de projects/ (que não é versionado).
    script = Script.model_validate({"project": plan.project, "title": "Exercício", "scenes": [
        {"id": "modelo", "narration": "Neste desenho, as bolinhas representam sedimentos. O contraste deixa visível onde cada corrente passa.",
         "visual": {"kind": "kinetic", "text": "Modelo"}},
        {"id": "correntes", "narration": "Duas correntes enormes continuam avançando. Entre elas, redemoinhos e turbulência vão trocando água aos poucos.",
         "visual": {"kind": "kinetic", "text": "Correntes"}},
    ]})
    catalog = json.loads((root / "agent-skills/direcao-audiovisual/references/receitas/catalog.json").read_text("utf-8"))
    report = direction.validate(plan, script, catalog)
    assert report["estrutura_ok"] and len(report["lacunas"]) == 2
    assert not report["pronto_para_storyboard"]
    assert all((root / "agent-skills/direcao-audiovisual/references/receitas" / r["file"]).is_file()
               for r in catalog["recipes"])
