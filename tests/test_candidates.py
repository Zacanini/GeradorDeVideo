from studio.candidates import Sentence, _pct, propose, raw_features, score_relative


def _s(start, end, text, words=None):
    return Sentence(start, end, text, words or len(text.split()))


def test_pct_is_relative_position():
    vals = [1.0, 2.0, 3.0, 4.0, 5.0]
    assert _pct(vals, 1.0) == 0.0
    assert _pct(vals, 5.0) == 1.0
    assert _pct([7.0], 7.0) == 0.5


def test_energy_feature_uses_only_sounding_blocks():
    energy = [-90.0] * 10 + [-20.0] * 10  # 1 s de silêncio + 1 s de voz
    f = raw_features([_s(0, 2000, "Olha só isso.")], energy)
    assert f["energy_db"] == -20.0
    assert f["dynamics_db"] == 0.0


def test_louder_window_ranks_higher_than_identical_quiet_one():
    text = "Uma frase comum sobre o assunto do vídeo com várias palavras."
    sents = [_s(i * 10_000, i * 10_000 + 9_000, text) for i in range(12)]
    energy = [-30.0] * 1200
    for k in range(600, 1200):  # segunda metade do vídeo com voz mais forte e variada
        energy[k] = -15.0 if k % 2 else -22.0
    cands = propose(sents, 25_000, 40_000, top=50, max_overlap=1.0, energy=energy)
    loud = [c for c in cands if c.start_ms >= 60_000]
    quiet = [c for c in cands if c.end_ms <= 60_000]
    assert loud and quiet
    assert min(c.score for c in loud) > max(c.score for c in quiet)


def test_context_starter_penalized_relative_score():
    dist: dict = {}
    base = raw_features([_s(0, 35_000, "Imagina a seguinte situação?")])
    ctx = raw_features([_s(0, 35_000, "Então a seguinte situação?")])
    assert score_relative(base, dist)[0] > score_relative(ctx, dist)[0]
