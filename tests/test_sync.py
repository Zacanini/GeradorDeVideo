from studio.contracts import Script
from studio.sync import check, sentence_times


def _words(text, t0_ms=0, step=300):
    return [{"text": w, "start_ms": t0_ms + i * step, "end_ms": t0_ms + i * step + 250} for i, w in enumerate(text.split())]


def _script(scenes):
    return Script.model_validate({"project": "t", "title": "T", "format": "wide",
                                  "places": {"cambridge": {"lat": 52.2, "lon": 0.12, "label": "Cambridge"},
                                             "woolsthorpe": {"lat": 52.8, "lon": -0.63, "label": "Woolsthorpe"}},
                                  "scenes": scenes})


NARR = ("A mãe se casou de novo e deixou Isaac com a avó. Ele cresceu sozinho construindo relógios de sol e moinhos. "
        "Até que entrou no Trinity College em Cambridge.")


def test_sentences_get_real_times_from_words():
    t = {"start_ms": 1000, "dur_ms": 9000}
    s = sentence_times(NARR, _words(NARR, 1000), t)
    assert [x[0][:6] for x in s] == ["A mãe ", "Ele cr", "Até qu"]
    assert s[0][1] == 1.0 and s[1][1] > s[0][2] - 0.01 and s[2][2] <= 10.0


def test_geo_scene_flags_sentences_without_place_and_lonely_phrases():
    sc = _script([{"id": "infancia", "narration": NARR,
                   "visual": {"kind": "geo", "geo": {"route": ["woolsthorpe", "cambridge"], "token": "guide"}}}])
    words = _words(NARR, step=400)
    res = check(sc, [{"id": "infancia", "start_ms": 0, "dur_ms": len(words) * 400}], words)
    kinds = [(a["tipo"], a["detalhe"][:8]) for a in res["alerts"]]
    assert ("fala fora do mapa", "“A mãe s") in kinds and ("fala fora do mapa", "“Ele cre") in kinds
    assert not any(t == "fala fora do mapa" and d.startswith("“Até") for t, d in kinds)
    assert any(t == "frase sem visual" for t, _ in kinds)
    last = res["rows"][-1]
    assert any("rota até Cambridge" in v for v in last["visual"])


def test_well_synced_scene_has_no_alerts_and_missing_word_is_reported():
    text = "A maçã caiu na cabeça dele. E veio a ideia genial."
    words = _words(text)
    ok = _script([{"id": "maca", "narration": text, "visual": {"kind": "set", "set": {"name": "macieira", "events": [
        {"do": "cair", "at": "caiu"}, {"do": "ideia", "at": "ideia"}]}}}])
    assert check(ok, [{"id": "maca", "start_ms": 0, "dur_ms": 4000}], words)["alerts"] == []
    bad = _script([{"id": "maca", "narration": text, "visual": {"kind": "set", "set": {"name": "macieira", "events": [
        {"do": "cair", "at": "despencou"}]}}}])
    alerts = check(bad, [{"id": "maca", "start_ms": 0, "dur_ms": 4000}], words)["alerts"]
    assert any(a["tipo"] == "palavra não encontrada" and "despencou" in a["detalhe"] for a in alerts)
