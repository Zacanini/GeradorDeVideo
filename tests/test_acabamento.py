"""Etapa 3 (acabamento, 2026-12-07): passagens entre cenas e fundo desfocado da cena de foto."""
from __future__ import annotations

from studio import brief
from studio.contracts import Script


def _scene(i, kind, say=None):
    vis = {"kind": kind}
    if kind == "set":
        vis["set"] = {"name": "laboratorio"}
    if kind == "image":
        vis["file"] = "x.jpg"
    if kind == "stat":
        vis.update(value=1, suffix="cm/s")
    sc = {"id": f"s{i}", "narration": "ola", "visual": vis}
    if say:
        sc["say"] = [{"at": "ola", "text": "Uau", "style": say}]
    return sc


def test_passagens_chicote_ao_mudar_de_mundo_e_meio_tom_sem_repetir():
    s = Script.model_validate({"project": "t", "title": "t", "scenes": [
        _scene(0, "image"), _scene(1, "set"), _scene(2, "image", "big"), _scene(3, "image", "big"),
        _scene(4, "image", "big"), _scene(5, "image", "big"), _scene(6, "image")]})
    assert brief.transitions(s) == ["", "whip", "whip", "halftone", "slide", "slide", "slide"]


def test_fundo_da_foto_e_miniatura_9x16(tmp_path):
    import cv2
    import numpy as np

    (tmp_path / "assets" / "media").mkdir(parents=True)
    img = np.zeros((300, 800, 3), np.uint8)
    img[:, 350:450] = (0, 0, 255)
    cv2.imwrite(str(tmp_path / "assets/media/f.jpg"), img)
    rel = brief._ambient(tmp_path, "assets/media/f.jpg")
    assert rel == "assets/media/f-amb.jpg"
    out = cv2.imread(str(tmp_path / rel))
    assert out.shape[:2] == (64, 36) and out[32, 18, 2] > 100     # recorte central (a faixa vermelha) e 9:16


def test_chamada_encenada_entra_na_palavra_e_exige_texto():
    import pytest
    from studio.project import StudioError

    base = {"project": "t", "title": "t", "scenes": [_scene(0, "image"), _scene(1, "image")]}
    tl = [{"id": "s0", "start_ms": 0, "dur_ms": 2000}, {"id": "s1", "start_ms": 2000, "dur_ms": 3000}]
    words = [{"text": "Comenta", "start_ms": 3100, "end_ms": 3500}]
    s = Script.model_validate({**base, "cta_box": "comentario", "cta_text": "nuvem", "cta_at": "comenta"})
    assert brief.cta_box(s, tl, words) == {"kind": "comentario", "text": "NUVEM", "t": 3.1, "end": 5.0}
    assert brief.cta_box(Script.model_validate(base), tl, words) is None
    with pytest.raises(StudioError):
        brief.cta_box(Script.model_validate({**base, "cta_box": "comentario"}), tl, words)
    seguir = brief.cta_box(Script.model_validate({**base, "cta_box": "seguir"}), tl, words)
    assert seguir["t"] == 2.8   # sem palavra: 0,8 s após o início da última cena


def test_trilha_leve_volta_nas_pausas_e_cortes_seguem_fortes():
    from studio.finish import DUCK, music_graph

    assert "ratio=8" in music_graph("off", -20, 10)                       # padrão: cortes de vídeo longo
    g = music_graph("off", -20, 10, duck="leve")
    assert DUCK["leve"] in g and "release=250" in g
