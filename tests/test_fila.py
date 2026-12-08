import json

import pytest

from studio import fila
from studio.project import StudioError


@pytest.fixture
def fila_tmp(tmp_path, monkeypatch):
    monkeypatch.setattr(fila, "DIR", tmp_path / "fila")
    monkeypatch.setattr(fila.Project, "require", lambda self: self)
    return tmp_path / "fila"


def test_add_status_cancel(fila_tmp):
    r = fila.add("video-a")
    assert r["etapas"] == list(fila.PADRAO) and "revisar" in r["etapas"] and not r["trabalhador_rodando"] and r["dica"]
    with pytest.raises(StudioError):
        fila.add("video-a")                       # já na fila
    with pytest.raises(StudioError):
        fila.add("video-b", ["preview", "final"])  # final só depois do ok
    with pytest.raises(StudioError):
        fila.add("video-b", ["render"])
    b = fila.add("video-b", ["final", "pacote", "leve"])
    assert b["na_frente"] == 1
    st = fila.status()
    assert st["pendentes"] == 2 and [t["slug"] for t in st["trabalhos"]] == ["video-a", "video-b"]
    fila.cancel(r["id"])
    assert fila.status()["pendentes"] == 1
    assert json.loads((fila_tmp / f"{r['id']}.json").read_text(encoding="utf-8"))["estado"] == "cancelado"


def test_storyboard_e_portao():
    ok = {"duration_s": 60, "layout_problems": [], "safe_zones": {"ok": True}, "sync": {"alertas": []}}
    assert fila._resumo("storyboard", ok)[1] is None
    _, motivo = fila._resumo("storyboard", {**ok, "layout_problems": [{"a": 1}], "sync": {"alertas": ["x", "y"]}})
    assert "layout" in motivo and "2 alerta" in motivo
    assert fila._resumo("preview", {"qc_ok": False, "failed_checks": ["layout_ok"]})[1].startswith("QC falhou")


def test_run_para_no_portao(fila_tmp, monkeypatch):
    feitas = []

    def falso(slug, etapa, etapas, log):
        feitas.append(etapa)
        return {"layout_problems": ["sobreposição"]} if etapa == "storyboard" else {"duration_ms": 1000}
    monkeypatch.setattr(fila, "_roda", falso)
    fila.add("video-a")
    res = fila.run(esperar=0)
    assert feitas == ["narrate", "storyboard"] and res["feitos"][0]["estado"] == "revisar"
    ev = (fila_tmp / "eventos.log").read_text(encoding="utf-8")
    assert "PRONTO video-a narrate" in ev and "REVISAR video-a storyboard" in ev and "PARADO" in ev


def test_revisar_boneco_e_engajamento():
    from studio import revisar
    from studio.contracts import Script
    s = Script.model_validate({"project": "t", "title": "T", "format": "vertical", "channel": "historia", "scenes": [
        {"id": "a", "narration": "Começa aqui.", "visual": {"kind": "title", "heading": "Oi"}},
        {"id": "b", "narration": "Milhares de mortos no campo.", "mood": "happy", "visual": {"kind": "title", "heading": "X"}},
        {"id": "c", "narration": "Fim.", "visual": {"kind": "title", "heading": "Fim"}}]})
    assert any(p["cena"] == "b" for p in revisar._boneco(s))
    assert any("ápice" in a for a in revisar._engajamento(s, []))
