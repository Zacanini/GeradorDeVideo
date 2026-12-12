import pytest

from studio import channels, sets
from studio.contracts import Script
from studio.project import StudioError

CANAIS = ["ciencia", "historia", "filosofia", "tecnologia", "curiosidades"]


def _script(**kw):
    return Script.model_validate({"project": "t", "title": "T", "format": "vertical",
                                  "scenes": [{"id": "a", "narration": "Olá.", "visual": {"kind": "title", "heading": "Oi"}},
                                             {"id": "b", "narration": "Tchau.", "hold_ms": 500,
                                              "visual": {"kind": "title", "heading": "Fim"}}], **kw})


def test_five_channels_with_valid_files_and_bible_sections():
    assert sorted(channels.channels()) == sorted(CANAIS)
    cat = sets.catalog()
    for k in CANAIS:
        c = channels.get(k)
        assert c["persona"].startswith("O Palito ")
        assert all(s in cat for s in c["cenarios"]), k
        assert {"abertura", "revelacao", "fechamento"} <= set(c["bordoes"]), k
        text = channels.bible_section(k)
        assert "## 0. Base comum" in text and c["secao"] in text, k
        assert "## " + str(CANAIS.index(k) + 2) + "." not in text   # só a seção do canal
    with pytest.raises(StudioError, match="não existe"):
        channels.get("culinaria")


def test_channel_fills_defaults_but_explicit_fields_win():
    s = _script(channel="filosofia")
    channels.apply(s)
    f = channels.get("filosofia")
    assert s.voice == f["voz"]["voice"] and s.speed == f["voz"]["speed"]
    assert s.music == f["roteiro"]["music"] and s.look == f["roteiro"]["look"]
    assert s.scenes[0].hold_ms == round(350 * f["voz"]["pausa"])   # padrão escalado pela pausa da persona
    assert s.scenes[1].hold_ms == 500                               # explícito fica

    s = _script(channel="historia", voice="pm_alex", speed=1.2, look="classic")
    channels.apply(s)
    assert (s.voice, s.speed, s.look) == ("pm_alex", 1.2, "classic")

    s = _script()
    channels.apply(s)
    assert s.voice == "pf_dora" and channels.persona(s) is None   # sem canal: nada muda (projetos antigos)


def test_persona_for_template_and_suggest():
    p = channels.persona(_script(channel="curiosidades"))
    assert p["nome"] == "O Palito Investigador" and p["acessorios"] == ["bone-detetive", "lupa"] and p["energia"] > 1
    assert set(a for c in channels.channels().values() for a in c["boneco"]["acessorios"]) <= channels.ACCESSORIES
    assert channels.suggest("a história do império romano")[0] == "historia"
    assert channels.suggest("o dilema ético da consciência")[0] == "filosofia"
    assert "ciencia" in channels.suggest("como funciona um buraco negro")


def test_accessories_known_by_python_are_drawn_by_guide():
    from studio.render import TEMPLATES

    js = (TEMPLATES / "shared" / "guide.js").read_text(encoding="utf-8")
    for a in channels.ACCESSORIES:
        assert f'"{a}"' in js, a


def test_every_channel_has_a_voice_sample_with_known_moods():
    moods = {"neutral", "happy", "excited", "curious", "tense", "serious", "sad"}
    for k, c in channels.channels().items():
        assert c.get("amostra"), k
        assert all(m in moods and len(t) > 5 for m, t in c["amostra"]), k


def test_commons_download_uses_standard_thumbnail_widths():
    from studio.images import STD_WIDTHS, std_width

    assert std_width(1920, 1271) == 960        # menor que o pedido: nunca o original (429 do Commons)
    assert std_width(1920, 3647) == 1920
    assert std_width(1920, None) == 1920
    assert all(std_width(1920, w) in STD_WIDTHS for w in (100, 500, 961, 1281))


def test_entonacao_por_frase():
    from studio.prosody import plan
    neutro = plan("E eu? Cheguei às dez. Perdi a guerra inteira.", "playful")
    assert all(p["pitch_st"] == 0 for p in neutro)          # sem entonação, a voz é a de antes
    piada = plan("E eu? Cheguei às dez. Perdi a guerra inteira.", "playful", tone=1.4)
    assert all(p["pitch_st"] > 0 for p in piada)             # piada sobe o tom
    assert piada[1]["pause_ms"] > neutro[1]["pause_ms"]      # pausa de comédia antes do arremate
    serio = plan("Nove horas em ponto. Os navios abriram fogo.", "serious", tone=1.4)
    assert serio[-1]["pitch_st"] < 0


def test_curva_de_pergunta_e_exclamacao():
    import numpy as np
    from studio.prosody import curve_shift, kind, plan
    assert kind("É o mesmo navio?", "?") == "sim-nao"
    assert kind("E eu?", "?") == "sim-nao"
    assert kind("Qual é o de Teseu?", "?") == "aberta"
    assert kind("Então, o que faz você ser você?", "?") == "aberta"
    assert kind("De que lado você fica?", "?") == "aberta"
    assert kind("Comenta aqui!", "!") == "exclamacao"
    assert kind("Nove horas em ponto.", ".") is None
    assert [p["curve"] for p in plan("Pensa comigo. É o mesmo navio?")] == [None, "sim-nao"]
    # voz sintética que cai no fim (como o Kokoro): a correção sobe o fim da pergunta
    sr = 24000
    t = np.arange(int(1.2 * sr)) / sr
    f = 120 * 2 ** (-5 * np.clip((t - 0.8) / 0.4, 0, 1) / 12)
    a = (0.5 * np.sin(2 * np.pi * np.cumsum(f) / sr)).astype(np.float32)
    sh = curve_shift(a, sr, "sim-nao")
    assert 2 < sh[-10:].mean() <= 3.5 and abs(sh[:30].mean()) < 0.5   # v3: subida contida


def test_conferencia_da_persona():
    s = _script(channel="curiosidades", hook="Gancho")
    al = channels.check(s)
    assert any("playful" in a for a in al)                 # Investigador tem humor alto
    assert any("cta" in a for a in al)                     # última cena sem chamada
    s2 = Script.model_validate({**s.model_dump(), "scenes": [
        {"id": "a", "narration": "Qual é o segredo do lago.", "mood": "playful", "visual": {"kind": "title", "heading": "Oi"}},
        {"id": "b", "narration": "Manda o próximo caso nos comentários?", "visual": {"kind": "title", "heading": "Fim"},
         "say": [{"at": "Manda", "text": "Manda!", "style": "cta"}]}]})
    al2 = channels.check(s2)
    assert any("não termina em" in a for a in al2)          # pergunta sem "?"
    assert not any("playful" in a or "cta" in a for a in al2)
    assert channels.check(_script())[0].startswith("vídeo do zero sem canal")


def test_episodio_do_caderno():
    s = Script.model_validate({**_script(channel="historia").model_dump(), "scenes": [
        {"id": "a", "narration": "Ajusta o relógio: ano de 1500.", "visual": {"kind": "title", "heading": "Oi"}},
        {"id": "b", "narration": "E eu? Cheguei atrasado.", "mood": "playful", "visual": {"kind": "title", "heading": "Fim"}}]})
    ep = channels.episode(s)
    assert ep["piadas"] == ["E eu? Cheguei atrasado."]
    assert "abertura" in ep["bordoes"]


def test_pacote_textos_e_creditos():
    from studio import pacote
    line = "foto.jpg: Fulano (uploader - X ) — Public domain — https://commons.wikimedia.org/wiki/File:A.jpg"
    assert pacote._short_credit(line) == "Fulano (Public domain)"
    assert pacote._full_credit(line) == "Fulano — Public domain — https://commons.wikimedia.org/wiki/File:A.jpg"
    assert pacote._tags(["historia", "#Guerra"], ["#guerra", "#fyp"]) == ["#historia", "#Guerra", "#fyp"]
    assert pacote._cover_text("Você ainda é você?", "VOCÊ?") == "VOCÊ AINDA É <b>VOCÊ?</b>"


def test_marca_cores_e_poses():
    from studio import marca
    assert marca._shade("#000000", 0.5) == "#808080" and marca._shade("#ffffff", -0.5) == "#808080"
    assert set(marca.POSE) == set(CANAIS)


def test_legenda_tiktok_do_canal_unico(tmp_path, monkeypatch):
    from studio import pacote
    s = _script(channel="curiosidades", hook="Existe um lago vermelho.")
    t = pacote.texts(type("P", (), {"path": lambda self, *p: tmp_path.joinpath(*p)})(), s, channels.get("curiosidades"))
    tk = t["tiktok"]["legenda"]
    assert "🔍 Com o Palito Investigador" in tk and "#universopalito" in tk
    for rede, campo in (("youtube", "descricao"), ("instagram", "legenda")):
        assert "Palito Investigador" in t[rede][campo] and "#universopalito" in t[rede]["hashtags"]


def test_assinatura_universo_palito_no_fim():
    from studio.mapform import selo_data
    s = _script(channel="historia")
    assert any("assinatura" in a for a in channels.check(s))
    s.scenes[-1].narration = "Esse foi mais um vídeo do Universo Palito! Qual época eu visito agora?"
    assert not any("assinatura" in a for a in channels.check(s))
    tl = [{"id": "a", "start_ms": 0, "dur_ms": 2000}, {"id": "b", "start_ms": 2000, "dur_ms": 6000}]
    shown = [{"text": "Universo", "start_ms": 4100, "end_ms": 4500}, {"text": "Palito!", "start_ms": 4500, "end_ms": 4900}]
    d = selo_data(s, tl, shown)
    assert d["t0"] == 4.1 and d["canal"] == "historia" and len(d["personas"]) == 5
    assert selo_data(s, tl, [])["t0"] == 5.0          # sem a frase: 3 s finais
    assert selo_data(_script(), tl, shown) is None   # sem canal, sem selo


def test_nome_do_canal_nao_e_pessoa():
    from studio.broll import _proper_names
    assert not any("Universo" in p for p in _proper_names("Esse foi mais um vídeo do Universo Palito! Comenta."))


def test_descricao_youtube_longa_tira_links_das_fontes(tmp_path):
    from studio import pacote
    (tmp_path / "output").mkdir()
    fontes = "\n".join(f"- [f{i}] Fonte número {i} — Editora {i} — https://exemplo.gov.br/{'x' * 250}/{i} (acesso 2026-11-23)"
                       for i in range(20))
    (tmp_path / "output" / "creditos.txt").write_text("Fontes:\n" + fontes + "\n", encoding="utf-8")
    s = _script(channel="historia", hook="O Brasil já teve imperador.")
    t = pacote.texts(type("P", (), {"path": lambda self, *p: tmp_path.joinpath(*p)})(), s, channels.get("historia"))
    yt = t["youtube"]["descricao"]
    assert len(yt) <= pacote.LIMITS["youtube_descricao"]
    assert "- Fonte número 3 — Editora 3" in yt and "exemplo.gov.br" not in yt


def test_pacote_do_video_longo_cabe_nos_limites_e_tem_capitulos(tmp_path):
    from studio import pacote
    (tmp_path / "output").mkdir()
    midia = "\n".join(f"- img{i}.jpg: Autor {i} — {'Public domain' if i % 2 else 'CC BY-SA 4.0'} — "
                      f"https://commons.wikimedia.org/wiki/File:{'x' * 60}{i}.jpg" for i in range(250))
    fontes = "\n".join(f"- [f{i}] Fonte {i} — Editora {i} — https://exemplo.org/{i}" for i in range(25))
    (tmp_path / "output" / "creditos.txt").write_text(f"Fontes:\n{fontes}\nMídia:\n{midia}\n", encoding="utf-8")
    (tmp_path / "output" / "capitulos.txt").write_text("00:00 Abertura\n00:37 O rio\n", encoding="utf-8")
    s = _script(channel="historia", hook="Três contra um.", format="wide")
    t = pacote.texts(type("P", (), {"path": lambda self, *p: tmp_path.joinpath(*p)})(), s, channels.get("historia"))
    yt = t["youtube"]["descricao"]
    assert not [a for a in t["alertas"] if "caracteres" in a], t["alertas"]
    assert "Capítulos:\n00:00 Abertura\n00:37 O rio" in yt and "#shorts" not in t["youtube"]["hashtags"]
    assert "Public domain: Autor 1; Autor 3" in yt
    assert pacote._grouped_credits(["A (PD)", "B (CC)", "A (PD)", "C"]) == ["PD: A", "CC: B", "C"]
    v = pacote.texts(type("P", (), {"path": lambda self, *p: tmp_path.joinpath(*p)})(), _script(channel="historia"),
                     channels.get("historia"))
    assert "#shorts" in v["youtube"]["hashtags"] and "Capítulos:" not in v["youtube"]["descricao"]


def test_moldes_de_gancho_e_cta_com_recompensa_em_todo_canal():
    for k in CANAIS:
        c = channels.get(k)
        g = c["ganchos"]
        assert g["titulo"] and g["pergunta"] and g["evite"], k
        assert all(1 <= len(card) <= 2 and sum(len(x.split()) for x in card) <= channels.CARD_WORDS
                   for card in g["cartao"]), k
        assert len(c["cta_recompensa"]) >= 2 and all("comenta" in x.lower() for x in c["cta_recompensa"]), k
        sh = channels.show(k)
        assert sh["ganchos"] == g and sh["cta_recompensa"] == c["cta_recompensa"] and "embalagem" in sh["embalagem"]
    assert "Por que o Brasil" in channels.get("historia")["ganchos"]["titulo"][0]
    with pytest.raises(StudioError, match="cartao"):
        channels._check("x", {**channels.get("historia"), "ganchos": {"cartao": [["UM DOIS TRÊS", "QUATRO CINCO SEIS"]]}})


def test_conferencia_acusa_embalagem_vazia():
    s = _script(channel="historia", hook="Gancho")
    assert any(a.startswith("embalagem incompleta") for a in channels.check(s))
    s2 = _script(channel="historia", hook="Gancho",
                 retention={"hook_card": ["3 PAÍSES", "CONTRA 1"], "big_question": "Como o Paraguai perdeu tudo?"})
    assert not any("embalagem" in a for a in channels.check(s2))
