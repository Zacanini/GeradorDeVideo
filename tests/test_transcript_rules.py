from studio.contracts import Segment, Transcript, Word
from studio.transcribe import _write_derivatives, is_suspect, mark_suspects


def test_short_legit_speech_is_not_suspect():
    # Regressão: "15%" e "280" eram marcados por compression_ratio da janela
    assert not is_suspect("15%.", 0.0, -0.34, None, 0)
    assert not is_suspect("280.", 0.0, -0.31, ("outra frase", 0), 2000)


def test_silence_hallucination_is_suspect():
    assert is_suspect("Obrigado.", 0.9, -1.2, None, 0)
    assert is_suspect("   ", 0.0, -0.1, None, 0)


def test_immediate_repetition_is_suspect_but_distant_is_not():
    assert is_suspect("Já é.", 0.0, -0.3, ("Já é.", 1000), 1200)
    assert not is_suspect("Já é.", 0.0, -0.3, ("Já é.", 1000), 9000)


def _tr(segs):
    return Transcript(engine="t", model="m", language="pt", source_sha256="0" * 64,
                      duration_ms=10_000, params={}, segments=segs)


def test_derivatives_keep_suspects_in_txt_and_drop_from_srt(tmp_path):
    segs = [
        Segment(id=0, start_ms=0, end_ms=1000, text="Olá pessoal.",
                words=[Word(start_ms=0, end_ms=400, text="Olá"), Word(start_ms=400, end_ms=1000, text="pessoal.")]),
        Segment(id=1, start_ms=1100, end_ms=1500, text="Olá pessoal."),  # repetição colada
        Segment(id=2, start_ms=5000, end_ms=6000, text="280."),
    ]
    tr = _tr(segs)
    assert mark_suspects(tr.segments) == 1
    base = tmp_path / "transcript.json"
    srt, txt, hfj = _write_derivatives(base, tr)
    txt_text = txt.read_text(encoding="utf-8")
    assert "(?) Olá pessoal." in txt_text and "280." in txt_text
    srt_text = srt.read_text(encoding="utf-8")
    assert srt_text.count("Olá pessoal.") == 1 and "280." in srt_text
    assert "00:00:05,000 --> 00:00:06,000" in srt_text
    assert '"id": "w0"' in hfj.read_text(encoding="utf-8")
