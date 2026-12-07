from studio.contracts import Script
from studio.revisar import _capricho
from studio.revisar import _review_times


def test_document_card_is_counted_as_an_image_in_visual_coverage():
    s=Script.model_validate({'project':'test','title':'Test','format':'map','scenes':[
        {'id':'documento','narration':'Confira o tratado.', 'visual':{'kind':'geo','geo':{
            'card':'tratado.jpg','card_at':'Roma','card_layout':'document'}}}]})
    metrics,_,_=_capricho(s,[{'id':'documento','start_ms':0,'dur_ms':3000}],[])
    assert metrics['fotos']==1


def test_all_long_visual_gaps_are_reported_together(monkeypatch):
    """Uma correção deve revelar todas as pausas, sem exigir um novo render por pausa."""
    script = Script.model_validate({
        "project": "test", "title": "Test", "format": "vertical",
        "scenes": [{"id": "a", "narration": "Uma explicação.",
                    "visual": {"kind": "kinetic", "text": "Teste"}}],
    })
    monkeypatch.setattr("studio.sync.scene_events", lambda *args: ([(0, "cena"), (6, "imagem"),
                                                                  (12, "dado")], []))
    metrics, problems, _ = _capricho(script, [{"start_ms": 0, "dur_ms": 20000}], [])
    assert metrics["maior_trecho_parado_s"] == 8
    assert [(p["t"], p["tipo"]) for p in problems] == [
        (0, "trecho parado"), (6, "trecho parado"), (12, "trecho parado")]


def test_review_sheet_covers_every_scene_and_long_card():
    script=Script.model_validate({'project':'test','title':'Test','format':'map','scenes':[
        {'id':f's{i}','narration':'O acordo mudou a fronteira.', 'visual':{'kind':'geo','geo':{
            'guide_action':'show','guide_show':'Um cartão importante','guide_at':'acordo'}}} for i in range(12)]})
    timeline=[{'start_ms':i*6000,'dur_ms':6000} for i in range(12)]
    words=[{'text':'acordo','start_ms':i*6000+1000,'end_ms':i*6000+1400} for i in range(12)]
    times=_review_times(script,timeline,words)
    assert len(times)<=24
    assert all(any(i*6<=t<(i+1)*6 for t in times) for i in range(12))
    assert all(any(abs(t-(i*6+1.65))<.01 for t in times) for i in range(12))
