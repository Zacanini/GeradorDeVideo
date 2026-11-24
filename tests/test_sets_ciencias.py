import pytest

from studio import sets
from studio.contracts import Script
from studio.project import StudioError

SCI = ["formula", "grafico", "geometria", "queda-livre", "lancamento", "pendulo", "plano-inclinado", "colisao", "ondas",
       "circuito", "optica", "tabela-periodica", "atomo-bohr", "molecula", "reacao", "estados"]


def _script(name, params=None, events=None):
    return Script.model_validate({"project": "t", "title": "T", "format": "vertical", "scenes": [
        {"id": "s", "narration": "Veja a conta.", "visual": {"kind": "set", "set": {"name": name, "params": params or {},
                                                                                     "events": events or []}}}]})


def test_science_sets_are_in_catalog_with_params_and_demos():
    cat = sets.catalog()
    for n in SCI:
        assert n in cat, n
        for k, v in cat[n].get("params", {}).items():
            assert isinstance(v, list) and len(v) == 2, (n, k)
    for full, (params, plan) in sets.DEMO.items():
        n = full.split("@")[0]
        assert set(params) <= set(cat[n].get("params", {})), full
        assert all(a in cat[n]["acoes"] for a, _ in plan), full


def test_params_are_validated_and_merged_with_defaults():
    sets.check(_script("lancamento", {"v0": 30}, [{"do": "lancar"}]))
    with pytest.raises(StudioError, match="parâmetro"):
        sets.check(_script("lancamento", {"velocidade": 30}))
    sc = _script("lancamento", {"v0": 30}).scenes[0]
    d = sets.scene_set(sc, {"start_ms": 0, "dur_ms": 5000}, [])
    assert d["params"] == {"v0": 30, "angulo": 45, "g": 9.8}


def test_suggest_finds_science_scenes():
    assert any(h["set"] == "pendulo" for h in sets.suggest("o período do pêndulo depende do comprimento"))
    assert any(h["set"] == "reacao" for h in sets.suggest("na combustão a reação precisa ser balanceada"))
    assert any(h["set"] == "grafico" for h in sets.suggest("o gráfico da função é uma parábola"))
