"""Contrato de direção editorial. Valida o plano; não anima nem aprova o vídeo."""

from __future__ import annotations

import json
import re
import unicodedata
from pathlib import Path
from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field, StrictInt, StringConstraints, model_validator

from studio.contracts import Script
from studio.project import Project, StudioError, WORKSPACE

CATALOG = WORKSPACE / "agent-skills/direcao-audiovisual/references/receitas/catalog.json"
Text = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1)]


class _Model(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)


class Beat(_Model):
    start_ms: StrictInt = Field(ge=0)
    end_ms: StrictInt = Field(gt=0)
    at: str = Field(min_length=1)
    occurrence: StrictInt = Field(default=1, ge=1)
    action: str = Field(min_length=1)
    evidence: str = Field(min_length=1)

    @model_validator(mode="after")
    def ordered(self):
        if self.end_ms <= self.start_ms:
            raise ValueError("end_ms deve ser maior que start_ms")
        return self


class Shot(_Model):
    id: str = Field(pattern=r"^[a-z0-9][a-z0-9-]*$")
    scene_id: str
    recipe: str
    start_ms: StrictInt = Field(ge=0)
    end_ms: StrictInt = Field(gt=0)
    intent: str = Field(min_length=1)
    subject: str = Field(min_length=1)
    visual_action: str = Field(min_length=1)
    composition: str = Field(min_length=1)
    camera: str = Field(min_length=1)
    guide: str = Field(min_length=1)
    audio: str = Field(min_length=1)
    exit_state: str = Field(min_length=1)
    implementation: Literal["existente", "adaptar", "novo"]
    implementation_evidence: str = Field(min_length=1)
    limitations: list[Text]
    acceptance: list[Text] = Field(min_length=1)
    beats: list[Beat] = Field(min_length=1)

    @model_validator(mode="after")
    def timeline(self):
        if self.end_ms <= self.start_ms:
            raise ValueError("plano com duração vazia/invertida")
        for b in self.beats:
            if not self.start_ms <= b.start_ms < b.end_ms <= self.end_ms:
                raise ValueError("batida fora do intervalo do plano (ms locais à cena)")
        if [b.start_ms for b in self.beats] != sorted(b.start_ms for b in self.beats):
            raise ValueError("batidas fora de ordem")
        if self.implementation != "existente" and not self.limitations:
            raise ValueError("adaptação/capacidade nova exige lacuna explícita em limitations")
        return self


class DirectionPlan(_Model):
    schema_version: Literal[1]
    project: str
    scope: Literal["trecho", "completo"]
    scene_ids: list[Text] = Field(min_length=1)
    timing: Literal["estimado"]  # alinhamento de áudio é uma verificação posterior, não presumida
    thesis: str = Field(min_length=1)
    visual_rule: str = Field(min_length=1)
    continuity: str = Field(min_length=1)
    shots: list[Shot] = Field(min_length=1)


def _tokens(value: str) -> list[str]:
    value = unicodedata.normalize("NFD", value.lower())
    value = "".join(c for c in value if unicodedata.category(c) != "Mn")
    return re.findall(r"[a-z0-9]+", value)


def _matches(narration: str, cue: str) -> int:
    words, anchor = _tokens(narration), _tokens(cue)
    return sum(words[i:i + len(anchor)] == anchor for i in range(len(words) - len(anchor) + 1)) if anchor else 0


def validate(plan: DirectionPlan, script: Script, catalog: dict) -> dict:
    """Confronta cenas e âncoras com o roteiro; lacunas bloqueiam prontidão técnica."""
    errors, warnings, gaps = [], [], []
    scenes = {s.id: s for s in script.scenes}
    recipes = {r["id"] for r in catalog["recipes"]}
    if plan.project != script.project:
        errors.append("project diverge do roteiro")
    if len(set(plan.scene_ids)) != len(plan.scene_ids):
        errors.append("scene_ids repetidos")
    if plan.scope == "completo" and set(plan.scene_ids) != set(scenes):
        errors.append("scope completo exige todas e somente as cenas do roteiro")
    for sid in plan.scene_ids:
        if sid not in scenes:
            errors.append(f"cena inexistente: {sid}")
        if not any(s.scene_id == sid for s in plan.shots):
            errors.append(f"cena sem plano: {sid}")
    order = {sid: i for i, sid in enumerate(scenes)}
    ranked_shots = [order[s.scene_id] for s in plan.shots if s.scene_id in order]
    if ranked_shots != sorted(ranked_shots):
        errors.append("planos fora da ordem das cenas do roteiro")
    ids, last_end, unplanned = set(), {}, False
    for shot in plan.shots:
        if shot.id in ids:
            errors.append(f"id de plano repetido: {shot.id}")
        ids.add(shot.id)
        if shot.scene_id not in plan.scene_ids:
            errors.append(f"{shot.id}: cena fora do escopo declarado")
        if shot.recipe not in recipes:
            errors.append(f"{shot.id}: receita desconhecida: {shot.recipe}")
        previous = last_end.get(shot.scene_id, 0)
        if shot.start_ms < previous:
            errors.append(f"{shot.id}: planos sobrepostos/fora de ordem na mesma cena")
        elif shot.start_ms > previous:
            warnings.append(f"{shot.id}: intervalo sem plano antes de {shot.start_ms} ms")
            unplanned = True
        last_end[shot.scene_id] = shot.end_ms
        scene = scenes.get(shot.scene_id)
        for b in shot.beats:
            if scene and _matches(scene.narration, b.at) < b.occurrence:
                errors.append(f"{shot.id}: âncora '{b.at}' ocorrência {b.occurrence} não existe na fala")
            elif scene and _matches(scene.narration, b.at) > 1:
                warnings.append(f"{shot.id}: âncora repetida '{b.at}'; conferir ocorrência no áudio")
        if shot.implementation != "existente" or shot.limitations:
            gaps.append({"plano": shot.id, "estado": shot.implementation, "lacunas": shot.limitations})
    if plan.scope == "trecho":
        warnings.append("escopo parcial: este relatório não cobre o vídeo inteiro")
    from studio.repertorio import script_resources

    return {"project": plan.project, "scope": plan.scope, "planos": len(plan.shots),
            "recursos_do_roteiro": script_resources(script, plan.scene_ids),
            "estrutura_ok": not errors, "pronto_para_storyboard": not errors and not gaps and not unplanned,
            "erros": errors, "avisos": warnings, "lacunas": gaps,
            "verificacoes_pendentes": ["alinhamento com áudio real", "conferência editorial independente",
                                      "implementação declarada versus quadro real", "layout e legibilidade em movimento"],
            "aprovacao_visual": "nao_realizada"}


def check(slug: str, plan_path: str | None = None) -> dict:
    from studio.brief import load_script

    project = Project(slug).require()
    path = Path(plan_path) if plan_path else project.path("plan", "direction.json")
    if not path.is_absolute():
        path = WORKSPACE / path
    try:
        plan = DirectionPlan.model_validate_json(path.read_text(encoding="utf-8"))
        catalog = json.loads(CATALOG.read_text(encoding="utf-8"))
        return validate(plan, load_script(project), catalog)
    except (OSError, ValueError, KeyError, TypeError) as exc:
        raise StudioError(f"plano de direção inválido ou indisponível: {exc}") from exc
