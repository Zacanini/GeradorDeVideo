from studio.contracts import Script
from studio.sync import check, sentence_times
from studio.sync import scene_events


def test_historical_regions_are_places_and_do_not_request_portraits():
    from studio.broll import _gazetteer
    from studio.sync import people_alerts
    s=_script([{'id':'regioes','narration':'A expedição chegou à Banda Oriental. A coroa governava Portugal, Brasil e Algarves. Mais tarde existiu a Província Cisplatina.',
                'visual':{'kind':'kinetic','text':'Regiões históricas'}}])
    assert people_alerts(s,_gazetteer()) == []


def test_compare_and_document_events_use_the_same_spoken_cues_as_the_template():
    text='Foi fácil no começo e difícil depois.'
    s=_script([{'id':'compare','narration':text,'visual':{'kind':'compare','items':['Fácil'],'items_right':['Difícil']}},
               {'id':'doc','narration':'Em Cambridge, confira o documento.', 'visual':{'kind':'geo','geo':{
                   'card':'documento.jpg','card_at':'cambridge','card_word':'documento','card_caption':'Província Cisplatina'}}}])
    t={'start_ms':0,'dur_ms':6000}
    events,_=scene_events(s,s.scenes[0],t,_words(text))
    assert (0.3,'item “Fácil”') in events and (1.5,'item “Difícil”') in events
    events,_=scene_events(s,s.scenes[1],t,_words(s.scenes[1].narration))
    assert (1.2,'mapa: cartão') in events


def test_final_question_counts_the_words_actually_revealed_by_the_template():
    text='Esse foi o vídeo! Qual destino você quer conhecer agora?'
    s=_script([{'id':'fecho','narration':text,'visual':{'kind':'kinetic','text':'Próxima viagem'}}])
    words=_words(text);events,_=scene_events(s,s.scenes[0],{'start_ms':0,'dur_ms':5000},words)
    revealed=[x for x in events if x[1].startswith('fechamento:')]
    assert len(revealed)==6 and revealed[0][1]=='fechamento: Qual'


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


def test_reframe_across_scene_boundaries_is_still_the_same_image():
    s = _script([
        {"id": "a", "narration": "Uma urna feita de cerâmica.", "visual": {"kind": "image", "file": "urna.jpg"}},
        {"id": "b", "narration": "Povos viviam perto da água. Eles pescavam e também cultivavam a terra.", "visual": {
            "kind": "image", "shots": [{"file": "urna.jpg"}, {"file": "urna.jpg", "at": "pescavam", "motion": "out"}]},
         "guide": [{"act": "point", "at": "pescavam"}]},
    ])
    timeline = [{"id": "a", "start_ms": 0, "dur_ms": 3000}, {"id": "b", "start_ms": 3000, "dur_ms": 6000}]
    words = _words(s.scenes[0].narration, step=600) + _words(s.scenes[1].narration, t0_ms=3000, step=500)
    result = check(s, timeline, words)
    assert any(a["tipo"] == "imagem sustentada" and "9.00s" in a["detalhe"] for a in result["alerts"])
    assert any(a["tipo"] == "frase sem visual" for a in result["alerts"])
    assert any("reenquadramento" in v for row in result["rows"] for v in row["visual"])


def test_flags_missing_route_and_wrong_token_for_invasion():
    text = "As tropas avançaram de Woolsthorpe até Cambridge."
    timeline = [{"id": "a", "start_ms": 0, "dur_ms": 4200}]
    data = {"id": "a", "narration": text, "visual": {"kind": "title", "heading": "O avanço"}}
    assert any(a["tipo"] == "deslocamento sem rota" and "troops" in a["detalhe"]
               for a in check(_script([data]), timeline, _words(text))["alerts"])
    route = {"route": ["woolsthorpe", "cambridge"], "pins": ["woolsthorpe", "cambridge"]}
    data["visual"] = {"kind": "geo", "geo": {**route, "token": "ship"}}
    assert any(a["tipo"] == "token incompatível com a ação"
               for a in check(_script([data]), timeline, _words(text))["alerts"])
    data["visual"]["geo"]["token"] = "troops"
    assert check(_script([data]), timeline, _words(text))["alerts"] == []
    data["visual"]["geo"]["route"] = ["cambridge", "@52.5,-0.2", "woolsthorpe"]
    assert any(a["tipo"] == "sentido da rota invertido"
               for a in check(_script([data]), timeline, _words(text))["alerts"])


def test_movement_token_uses_cavalry_and_ignores_metaphorical_advance():
    from studio.broll import movement_token

    assert movement_token("A cavalaria avançou até Lisboa.") == "cavalry"
    assert movement_token("A frota saiu de Lisboa.") == "fleet"
    assert movement_token("A riqueza da colônia avançou para Minas Gerais.") is None


def test_person_named_without_face_is_flagged_once_and_photo_clears_it():
    from studio.broll import plan
    from studio.sync import people_alerts

    narr1 = "Em mil novecentos e setenta e um, o astronauta David Scott fez o teste na Lua."
    narr2 = "Depois, David Scott voltou para a Terra."
    gz = {"david": ("David", 8.4, -82.4)}   # a cidade de David (Panamá) não pode virar o astronauta
    sc = _script([{"id": "lua", "narration": narr1, "visual": {"kind": "title", "heading": "Lua"}},
                  {"id": "volta", "narration": narr2, "visual": {"kind": "title", "heading": "Volta"}}])
    assert not plan(sc, gz)["places"]
    al = people_alerts(sc, gz)
    assert [(a["cena"], a["tipo"]) for a in al] == [("lua", "pessoa sem rosto")]
    sc2 = _script([{"id": "lua", "narration": narr1, "visual": {"kind": "image", "shots": [
        {"file": "projects/x/assets/media/david-scott.jpg", "heading": "David Scott", "at": "Scott"}]}}])
    assert people_alerts(sc2, gz) == []


def test_game_studio_titles_and_fictional_regions_are_not_people():
    from studio.broll import plan
    from studio.sync import people_alerts

    sc = _script([{"id": "jogo", "narration": "No Gê Tê A seis, a Rockstar apresenta Vice City e Port Gellhorn. "
                  "A refinaria Allied Crystal fica em Ambrosia. O jogador explora Grassrivers e Leonida Keys. "
                  "Os dados do IBGE e do Iphan vêm de instituições.",
                  "visual": {"kind": "title", "heading": "GTA VI"}}])
    assert people_alerts(sc, {}) == []
    assert any(x["tipo"] == "foto (shot)" for x in plan(sc, {})["scenes"][0]["sugestoes"])

    person = _script([{"id": "pessoa", "narration": "O diretor David Scott explicou a animação.",
                      "visual": {"kind": "title", "heading": "Diretor"}}])
    assert people_alerts(person, {})[0]["tipo"] == "pessoa sem rosto"


class _FakeProject:
    def __init__(self, root):
        self.root = root

    def path(self, *parts):
        return self.root.joinpath(*parts)


def test_stale_narration_detects_scene_text_changed_after_narrate(tmp_path):
    from studio.brief import _voice_key, stale_narration

    scenes = [{"id": "a", "narration": "Primeira frase.", "visual": {"kind": "title"}},
              {"id": "b", "narration": "Segunda frase.", "visual": {"kind": "title"}}]
    sc = _script(scenes)
    proj = _FakeProject(tmp_path)
    (tmp_path / "plan").mkdir()
    (tmp_path / "plan" / "narration.json").write_text('{"scenes": []}', encoding="utf-8")
    vdir = tmp_path / "assets" / "voice"
    vdir.mkdir(parents=True)
    for s, last in zip(sc.scenes, (False, True)):
        key = _voice_key(s.narration, sc.voice, sc.speed, s.mood, last, sc.intonation)
        (vdir / f"{s.id}_{key}.wav").write_bytes(b"")
    assert stale_narration(proj, sc) == []
    scenes[1]["narration"] = "Segunda frase, reescrita."   # mesmo id, texto novo, sem narrar de novo
    assert stale_narration(proj, _script(scenes)) == ["b"]


def test_say_in_map_video_is_flagged_because_the_template_ignores_it():
    text = "Cambridge fica longe."
    sc = Script.model_validate({"project": "t", "title": "T", "format": "map",
                                "places": {"cambridge": {"lat": 52.2, "lon": 0.12, "label": "Cambridge"}},
                                "scenes": [{"id": "m", "narration": text, "say": [{"at": "longe", "text": "Longe"}],
                                            "visual": {"kind": "geo", "geo": {"pins": ["cambridge"]}}}]})
    alerts = check(sc, [{"id": "m", "start_ms": 0, "dur_ms": 3000}], _words(text))["alerts"]
    assert any(a["tipo"] == "say ignorado no mapa" for a in alerts)
