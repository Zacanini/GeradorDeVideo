"""Papéis de retenção nos cortes de vídeo longo (Clip.retention → shared/retention.js)."""
import pytest
from pydantic import ValidationError

from studio.contracts import Clip
from studio.finish import clip_retention_data
from studio.timeline import map_time_forward


def _clip(**ret):
    return Clip(id="c1", source_in_ms=10_000, source_out_ms=40_000, title="t", rationale="r", retention=ret)


def test_contrato_valida_papeis():
    c = _clip(hook=["3 PAÍSES", "CONTRA 1"], stamps=[{"at_ms": 12_000, "text": "1865"}],
              beats=[{"role": "regancho", "at_ms": 20_000, "text": "MAS..."}])
    assert c.retention.hook_ms == 1800
    with pytest.raises(ValidationError):
        _clip(beats=[{"role": "gancho", "at_ms": 0}])
    with pytest.raises(ValidationError):
        _clip(hook=["a", "b", "c", "d"])


def test_tempos_vao_para_a_linha_final_com_cortes():
    keep = [(10_000, 20_000), (25_000, 40_000)]   # corta 20–25 s do original
    c = _clip(hook=["A", "B"], stamps=[{"at_ms": 26_000, "text": "1866"}],
              beats=[{"role": "pergunta_publico", "at_ms": 22_000, "duration_ms": 2000, "text": "E você?"},
                     {"role": "finta", "at_ms": 39_800, "text": "ERRADO"}])
    d = clip_retention_data(c.retention, lambda t: map_time_forward(t, keep), 25_000, "#ff8a1f")
    assert d["hook"] == {"lines": ["A", "B"], "t1": 1800}
    assert d["stamps"] == [{"t": 11_000, "text": "1866"}]
    # instante cortado vai para o começo do próximo pedaço; finta colada no fim (< 500 ms) sai
    assert [(c["role"], c["t"], c["end"]) for c in d["cues"]] == [("pergunta_publico", 10_000, 12_000)]
    assert d["accent"] == "#ff8a1f" and d["checklist"] is None


def test_sem_nada_vira_none():
    assert clip_retention_data(None, lambda t: t, 10_000) is None
    c = _clip()
    assert clip_retention_data(c.retention, lambda t: t, 10_000) is None
