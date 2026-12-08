import re
import typing

import pytest

from studio import sets, sfx
from studio.contracts import GuideAct, Script
from studio.project import StudioError
from studio.render import TEMPLATES


def _script(scenes, fmt="wide"):
    return Script.model_validate({"project": "t", "title": "T", "format": fmt, "scenes": scenes})


def _set_scene(name="macieira", events=None, **kw):
    return {"id": "s", "narration": "A maçã caiu na cabeça dele e veio a ideia.",
            "visual": {"kind": "set", "set": {"name": name, "events": events or [], **kw}}}


def test_catalog_is_consistent_with_drawings_sounds_and_acts():
    js = "".join(p.read_text(encoding="utf-8") for p in (TEMPLATES / "shared" / "sets").glob("sets-*.js"))
    acts = set(typing.get_args(GuideAct))
    cat = sets.catalog()
    assert 40 <= len(cat) <= 80
    for name, m in cat.items():
        assert re.search(r'R(\["%s"\]|\.%s) =' % (re.escape(name), re.escape(name).replace("-", "_")), js), name
        assert m["start"] in m["spots"], name
        for a, x in m["acoes"].items():
            if x.get("spot"):
                sp = x["spot"]
                assert (sp[:-1] + "1" if sp.endswith("*") else sp) in m["spots"], (name, a)
            if x.get("som"):
                assert x["som"] in sfx.SOUNDS, (name, a, x["som"])
            if x.get("r"):
                assert x["r"] in acts, (name, a, x["r"])
        for sp in m["spots"].values():
            assert len(sp) == 3 and 0 < sp[2] < 4


def test_set_requires_spec_and_valid_names():
    with pytest.raises(ValueError):
        _script([{"id": "s", "narration": "x", "visual": {"kind": "set"}}])
    with pytest.raises(StudioError, match="não existe"):
        sets.check(_script([_set_scene("nada")]))
    with pytest.raises(StudioError, match="ação 'voar'"):
        sets.check(_script([_set_scene(events=[{"do": "voar"}])]))
    with pytest.raises(StudioError, match="ponto 'telhado'"):
        sets.check(_script([_set_scene(events=[{"do": "cair", "spot": "telhado"}])]))
    with pytest.raises(StudioError, match="wide e vertical"):
        sets.check(_script([_set_scene()], fmt="stage"))
    sets.check(_script([_set_scene(events=[{"do": "cair", "at": "caiu"}, {"do": "ideia", "at": "ideia"}])], fmt="vertical"))


def test_events_follow_spoken_words_and_carry_reaction():
    sc = _script([_set_scene(events=[{"do": "cair", "at": "caiu"}, {"do": "ideia", "at": "ideia"},
                                     {"do": "balancar", "offset_s": 0.5}])]).scenes[0]
    words = [{"text": w, "start_ms": 1000 + i * 300, "end_ms": 1250 + i * 300}
             for i, w in enumerate("A maçã caiu na cabeça dele e veio a ideia.".split())]
    t = {"start_ms": 1000, "dur_ms": 4000}
    assert sets.event_times(sc, t, words) == [1.6, 3.7, 1.5]
    d = sets.scene_set(sc, t, words, t_shift=1.0)
    cair = d["events"][0]
    assert cair["t"] == 0.6 and cair["spot"] == "sob" and cair["react"] == "surprise"
    assert d["start"] == "frente" and d["spots"]["sob"]
    assert (1600, "pop") in sets.sfx_events(sc, t, words)


def test_sequential_spots_walk_the_road_of_time():
    sc = _script([_set_scene("estrada-tempo", events=[{"do": "placa", "text": y} for y in ("1665", "1687", "1727")])]).scenes[0]
    d = sets.scene_set(sc, {"start_ms": 0, "dur_ms": 9000}, [])
    assert [e["spot"] for e in d["events"]] == ["marco1", "marco2", "marco3"]


def test_suggest_and_broll_offer_sets():
    assert sets.suggest("Quando a maçã caiu, Newton pensou na gravidade")[0]["set"] == "macieira"
    assert any(h["set"] == "campo-batalha" for h in sets.suggest("o canhão disparou contra o exército"))
    from studio.broll import plan

    s = _script([{"id": "a", "narration": "Os canhões abriram fogo na batalha.", "visual": {"kind": "kinetic", "text": "x"}}])
    sug = plan(s, {})["scenes"][0]["sugestoes"]
    assert any(x["tipo"].startswith("cenário") and x["set"] == "campo-batalha" and not x["coberto"] for x in sug)


def test_pacing_counts_set_actions_as_visuals():
    from studio.longform import pacing

    s = _script([_set_scene(events=[{"do": "cair", "offset_s": 1}, {"do": "balancar", "offset_s": 4},
                                    {"do": "ideia", "offset_s": 7}])])
    p = pacing(s, [{"id": "s", "start_ms": 0, "dur_ms": 10000}], max_hold_s=6)
    assert p["visuals_per_min"] == 24.0 and p["long_holds"] == []
