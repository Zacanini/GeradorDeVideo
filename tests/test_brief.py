import pytest

from studio.brief import estimate_timeline, item_cues
from studio.contracts import Script


def _script(**kw):
    base = {"project": "t", "title": "T", "scenes": [
        {"id": "a", "narration": "um dois três quatro cinco seis", "visual": {"kind": "title", "heading": "Oi"}},
        {"id": "b", "narration": "sete oito", "visual": {"kind": "stat", "value": 5}, "sources": ["s1"]},
    ], "sources": [{"id": "s1", "title": "Fonte"}]}
    base.update(kw)
    return Script.model_validate(base)


def test_estimate_timeline_is_contiguous_and_has_minimum():
    tl = estimate_timeline(_script())
    assert tl[0]["start_ms"] == 0 and tl[1]["start_ms"] == tl[0]["dur_ms"]
    assert tl[1]["dur_ms"] >= 1500  # cena curta não some


def test_item_cues_follow_speech_order():
    words = [{"text": t, "start_ms": i * 400, "end_ms": i * 400 + 300} for i, t in enumerate(
        "como o azul se espalha e depois o azul chega de todas as direções".split())]
    cues = item_cues(words, 0, 10_000, ["Azul se espalha mais", "Ele chega de todas as direções"])
    assert cues[0] == pytest.approx(0.8) and cues[1] == pytest.approx(3.6)


def test_item_cue_missing_word_is_none():
    words = [{"text": "nada", "start_ms": 0, "end_ms": 300}]
    assert item_cues(words, 0, 1000, ["Palavra ausente"]) == [None]


def test_script_rejects_unknown_visual_kind():
    with pytest.raises(Exception):
        _script(scenes=[{"id": "a", "narration": "x", "visual": {"kind": "explosao"}}])
