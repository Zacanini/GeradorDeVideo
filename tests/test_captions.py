from studio.captions import clip_words, group_words
from studio.contracts import Segment, Transcript, Word
from studio.draft import _title_html


def _w(text, s, e):
    return {"text": text, "start_ms": s, "end_ms": e}


def test_group_respects_max_words_and_punctuation():
    words = [_w("A", 0, 100), _w("bola", 100, 300), _w("tem", 300, 400), _w("dimensões.", 400, 900),
             _w("Perfeito.", 950, 1300)]
    groups = group_words(words)
    texts = [" ".join(w["text"] for w in g["words"]) for g in groups]
    assert texts == ["A bola tem", "dimensões.", "Perfeito."]


def test_group_breaks_on_long_pause_and_fills_short_gaps():
    words = [_w("olha", 0, 200), _w("só", 200, 400), _w("depois", 2000, 2300)]
    groups = group_words(words)
    assert len(groups) == 2
    assert groups[0]["end_ms"] == 400  # pausa longa: não estica até o próximo bloco


def test_group_breaks_before_capitalized_sentence_start_and_after_comma():
    words = [_w("seguinte", 0, 300), _w("Se", 300, 400), _w("essa", 400, 600),
             _w("bola,", 600, 900), _w("ok", 900, 1000)]
    texts = [" ".join(w["text"] for w in g["words"]) for g in group_words(words)]
    assert texts == ["seguinte", "Se essa bola,", "ok"]


def test_group_breaks_on_char_limit():
    words = [_w("extraordinariamente", 0, 500), _w("difícil", 500, 900)]
    assert len(group_words(words)) == 2


def test_clip_words_relative_and_trimmed():
    tr = Transcript(engine="t", model="m", language="pt", source_sha256="0" * 64, duration_ms=0, params={},
                    segments=[Segment(id=0, start_ms=9_000, end_ms=12_000, text="antes dentro depois",
                                      words=[Word(start_ms=9_000, end_ms=9_900, text="antes"),
                                             Word(start_ms=10_100, end_ms=10_600, text="dentro"),
                                             Word(start_ms=11_800, end_ms=12_400, text="depois")])])
    words = clip_words(tr, 10_000, 12_000)
    assert [w["text"] for w in words] == ["dentro"]
    assert words[0]["start_ms"] == 100 and words[0]["end_ms"] == 600


def test_title_html_escapes_and_highlights():
    assert _title_html("A <b>bola</b> & *luz*") == "A &lt;b&gt;bola&lt;/b&gt; &amp; <b>luz</b>"
