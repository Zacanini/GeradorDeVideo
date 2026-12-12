"""Trilha por trecho (music_cues) e tema de efeitos documentário."""
import pytest

from studio import sfx
from studio.contracts import Script


def _script(**kw):
    base = {"project": "t", "title": "t", "format": "wide", "scenes": [
        {"id": "a", "narration": "um", "visual": {"kind": "title", "heading": "A"}},
        {"id": "b", "narration": "dois", "visual": {"kind": "title", "heading": "B"}}]}
    base.update(kw)
    return Script.model_validate(base)


def test_music_cues_validam_cena_e_ordem():
    s = _script(music_cues=[{"scene": "a", "file": "library/music/heroic-age.mp3"},
                            {"scene": "b", "file": "library/music/dark-times.mp3"}])
    assert [c.scene for c in s.music_cues] == ["a", "b"]
    with pytest.raises(ValueError):
        _script(music_cues=[{"scene": "x", "file": "f.mp3"}])
    with pytest.raises(ValueError):
        _script(music_cues=[{"scene": "b", "file": "f.mp3"}, {"scene": "a", "file": "g.mp3"}])
    with pytest.raises(ValueError):
        _script(format="vertical", music_cues=[{"scene": "a", "file": "f.mp3"}])


def test_tema_documentario_troca_sons_de_desenho():
    evs = [(10, "pop"), (20, "boing"), (30, "whoosh"), (40, "sparkle", 0.0, -20.0), (50, "appear", 0.3, -20.0)]
    out = sfx.themed(evs, "documentario")
    assert out == [(10, "thud"), (30, "whoosh"), (50, "swish", 0.3, -20.0)]
    assert sfx.themed(evs, "padrao") == evs
    assert "thud" in sfx.SOUNDS and "thud" in sfx.GAIN
