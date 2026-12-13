"""map-v2 (etapa 5): escolha do template, distância da rota, trechos de mapa parado e estados do Natural Earth."""
from __future__ import annotations

import pytest

from studio import geo, mapform
from studio.contracts import Script


def _script(**extra) -> Script:
    base = {"project": "t", "title": "t", "format": "map", "region": [-60, -35, -35, 0],
            "places": {"Rio": {"lat": -22.9, "lon": -43.2}, "Lisboa": {"lat": 38.7, "lon": -9.1}},
            "scenes": [{"id": "a", "narration": "ola", "visual": {"kind": "geo", "geo": {"look": ["Rio"]}}}]}
    base.update(extra)
    return Script.model_validate(base)


def test_template_for_v2_e_o_padrao():
    assert mapform.template_for(_script()) == "map-v2"
    assert mapform.template_for(_script(map_engine="v1")) == "map-v1"


def test_km_lisboa_rio():
    d = mapform._km((38.72, -9.14), (-22.91, -43.17))
    assert 7600 < d < 7800


def test_setas_exigem_lugares_conhecidos():
    s = _script(scenes=[{"id": "a", "narration": "ola", "visual": {"kind": "geo", "geo": {
        "look": ["Rio"], "arrows": [["Rio", "Madri"]]}}}])
    with pytest.raises(Exception):
        mapform.check(s)


def test_idle_gaps_acusa_trecho_parado_e_ignora_rota_andando():
    data = {"duration": 12.0, "scenes": [
        {"start": 0.0, "pins": [{"cue": 1.0}], "photos": []},
        {"start": 6.0, "pins": [], "photos": [], "route_t": [6.2, 11.8]},
    ]}
    gaps = mapform.idle_gaps(data)
    assert gaps == [{"inicio": 1.0, "fim": 6.0, "s": 5.0}]


@pytest.mark.skipif(not (geo.GEO_DIR / "states" / "data.shp").exists(), reason="Natural Earth admin-1 ausente")
def test_estados_filtra_so_os_pedidos():
    frame = geo.Frame((-75.0, -35.0, -30.0, 6.0), 20.0)
    one = geo.states("BRA", frame, ["rio grande do sul"])
    assert list(one) == ["Rio Grande do Sul"]
    assert len(geo.states("BRA", frame)) == 27
    with pytest.raises(Exception):
        geo.states("BRA", frame, ["Atlantida"])


@pytest.mark.skipif(not (geo.GEO_DIR / "countries" / "data.shp").exists(), reason="Natural Earth ausente")
def test_formas_vetoriais_lisas_com_nome_em_portugues():
    br = geo.vector_shapes("countries", ["Brazil"])
    assert len(br) == 1 and br[0]["label"].lower() in {"brasil", "brazil"}
    lon, lat = br[0]["c"]
    assert -60 < lon < -45 and -15 < lat < -5          # centro dentro do Brasil
    assert all(len(r) >= 3 for r in br[0]["rings"])


def test_oceano_turquesa_nao_mexe_na_terra():
    import numpy as np

    img = np.array([[[120, 40, 10], [30, 110, 90]]], np.uint8)   # BGR: mar azul, terra verde
    out = geo.turquoise(img)
    assert out[0, 0, 1] > img[0, 0, 1]                  # mar ganhou verde (turquesa)
    assert (out[0, 1] == img[0, 1]).all()               # terra igual


# ── acabamento (blocos 2 e 3): bandeiras, cascata, foco, marcadores, pódio, mancha, clones ──

def test_campos_do_mapa_novo_recusados_no_v1_com_mensagem_clara():
    s = _script(map_engine="v1", places={"Rio": {"lat": -22.9, "lon": -43.2}}, scenes=[{"id": "a", "narration": "ola", "visual": {
        "kind": "geo", "geo": {"look": ["Rio"], "markers": [{"place": "Rio", "value": "1º"}]}}}])
    with pytest.raises(Exception, match="map_engine"):
        mapform.check(s)
    mapform.check(s.model_copy(update={"map_engine": "v2"}))


def test_foco_e_bandeira_exigem_territorio_e_lugares_conhecidos():
    base = {"look": ["Rio"]}
    for extra in ({"focus": ["Pará"]}, {"fill_flag": True}):
        s = _script(map_engine="v2", scenes=[{"id": "a", "narration": "ola", "visual": {"kind": "geo", "geo": {**base, **extra}}}])
        with pytest.raises(Exception):
            mapform.check(s)
    s = _script(map_engine="v2", scenes=[{"id": "a", "narration": "ola", "visual": {"kind": "geo", "geo": {
        "look": ["Rio"], "spread": {"place": "Rio", "km": 300, "toward": "Recife"}}}}])
    with pytest.raises(Exception, match="Recife"):
        mapform.check(s)


def test_candidatos_de_bandeira_cobrem_pais_e_estado():
    from studio import flags

    pais = flags.candidates({"name": "Brazil", "label": "Brasil", "en": "Brazil"})
    assert pais[0] == "File:Flag of Brazil.svg"
    est = flags.candidates({"name": "Pará", "label": "Pará", "en": "Pará"})
    assert "File:Bandeira do Pará.svg" in est and "File:Bandeira de Pará.svg" in est
    assert flags.slug_of("Rio Grande do Sul") == "rio-grande-do-sul"


def test_bandeira_sem_rede_cai_na_cor(monkeypatch, tmp_path):
    from studio import flags
    from studio.project import StudioError

    class P:  # projeto mínimo: só o caminho da mídia
        slug = "x"
        def path(self, *parts):
            return tmp_path.joinpath(*parts)

    def offline(titles):
        raise StudioError("sem acesso ao Commons")
    monkeypatch.setattr(flags, "_find_title", offline)
    got, faltam = flags.ensure(P(), [{"name": "Pará", "label": "Pará", "en": "Pará"}])
    assert got == {} and "Pará" in faltam[0]


def test_mapa_parado_conta_marcadores_podio_e_mancha():
    data = {"duration": 10.0, "scenes": [
        {"start": 0.0, "pins": [], "photos": [],
         "markers": [{"t": 2.0, "reveal_t": 4.0, "cross_t": None}], "podium": [{"t": 6.0}],
         "spread": {"t": 7.5, "grow": 2.5}},
    ]}
    assert mapform.idle_gaps(data) == []


def test_ficha_mapa_v2_vem_do_contrato_e_aparece_na_busca():
    from studio import repertorio

    f = repertorio.query(name="mapa:v2")
    assert f["como_ligar"]["map_engine"] == "v2"
    for campo in ("fill_flag", "fill_cascade", "focus", "markers", "podium", "spread", "swarm", "arrow_style", "token_image"):
        assert campo in f["campos_contrato"]
    assert "crown" in f["subcampos"]["markers"]
    achados = repertorio.query(text="ranking dos estados com bandeira")["candidatos"]
    assert any(c["id"] == "mapa:v2" for c in achados)


# ── ponderações do usuário (2026-12-07): bandeiras iguais, território em foco sem pintura, portões da fila ──

def test_bandeiras_parecidas_viram_grupo(tmp_path):
    import cv2
    import numpy as np
    from studio import flags

    def flag(name, rows):   # listras horizontais (BGR)
        img = np.zeros((40, 60, 3), np.uint8)
        h = 40 // len(rows)
        for k, c in enumerate(rows):
            img[k * h:(k + 1) * h] = c
        p = tmp_path / f"{name}.png"
        cv2.imwrite(str(p), img)
        return p
    Y, B, R, W, G = (0, 220, 250), (160, 60, 20), (40, 40, 220), (250, 250, 250), (40, 150, 0)
    paths = {"Colombia": flag("co", [Y, Y, B, R]), "Ecuador": flag("ec", [Y, Y, B, R]),
             "Venezuela": flag("ve", [Y, B, R]), "Russia": flag("ru", [W, B, R]), "Nigeria": flag("ng", [G, W, G])}
    groups = flags.similar_groups(paths)
    assert len(groups) == 1 and set(groups[0]) == {"Colombia", "Ecuador", "Venezuela"}


@pytest.mark.skipif(not (geo.GEO_DIR / "countries" / "data.shp").exists(), reason="Natural Earth ausente")
def test_pais_em_foco_sem_pintura_bloqueia_e_preposicao_nao_vira_estado():
    s = _script(map_engine="v2", map_borders=["BRA"],
                places={"Espanha": {"lat": 40.0, "lon": -3.7, "kind": "region"}, "Rio": {"lat": -22.9, "lon": -43.2}},
                scenes=[{"id": "a", "narration": "Napoleão foi para a Espanha.", "visual": {"kind": "geo", "geo": {"pins": ["Espanha"]}}},
                        {"id": "b", "narration": "Napoleão foi para a Espanha.", "visual": {"kind": "geo", "geo": {
                            "pins": ["Espanha"], "fill": ["Spain"], "fill_flag": True}}}])
    r = mapform.map_opportunities(s)
    assert len(r["bloqueios"]) == 1 and "cena a" in r["bloqueios"][0] and "Espanha" in r["bloqueios"][0]
    assert not any("Pará" in a for a in r["avisos"])      # "para" (preposição) não é o estado do Pará


def test_fila_para_no_mapa_parado_e_no_territorio_sem_pintura():
    from studio.fila import _resumo

    _, motivo = _resumo("storyboard", {"layout_problems": [], "mapa_parado": [{"inicio": 1, "fim": 5, "s": 4}],
                                       "mapa_direcao": {"bloqueios": ["cena a: 'Espanha' ..."], "avisos": []}})
    assert "mapa parado" in motivo and "sem pintura" in motivo
    _, ok = _resumo("storyboard", {"layout_problems": [], "mapa_parado": [], "mapa_direcao": {"bloqueios": [], "avisos": ["x"]}})
    assert ok is None


def test_mapa_v2_desenha_chamada_encenada():
    """map-v2 desenha a caixa de comentário/seguir (cta_box) e põe o som nos mesmos instantes."""
    from pathlib import Path

    from studio import mapform

    html = (Path(__file__).resolve().parents[1] / "templates/hyperframes/map-v2/index.html").read_text(encoding="utf-8")
    assert "V.cta_box" in html and "drawCta(t)" in html
    assert "fboxes: fl ? flagBoxes(G, x.sh.rings)" in html   # bandeira por pedaço (ultramar)
    assert "W360 / 2" in html   # enquadramento pelo caminho curto (antimeridiano)
    data = {"scenes": [], "cta_box": {"kind": "comentario", "text": "RIO", "t": 10.0, "end": 12.0}}
    ev = mapform.sfx_events(None, data)
    assert (10500, "tick") in ev and any(n == "pop" for _, n in ev)


def test_marcadores_do_mapa_v2_contam_como_novidade():
    """revisar/sync: marcador, seta e foco do v2 são acontecimentos (senão o capricho acusa trecho parado falso)."""
    from studio.sync import scene_events

    s = _script(scenes=[{"id": "a", "narration": "o rio virou capital e depois perdeu",
                         "visual": {"kind": "geo", "geo": {"look": ["Rio"], "markers": [
                             {"place": "Rio", "icon": "🏛️", "at": "capital", "cross_at": "perdeu"}]}}}])
    words = [{"text": w, "word": w, "start_ms": 400 * i, "end_ms": 400 * i + 300} for i, w in
             enumerate("o rio virou capital e depois perdeu".split())]
    t = {"id": "a", "start_ms": 0, "dur_ms": 3000}
    ev, _ = scene_events(s, s.scenes[0], t, words, "")
    assert any("marcador" in d and "entra" in d for _, d in ev) and any("ganha X" in d for _, d in ev)


def test_legenda_descarta_alucinacao_do_whisper_no_fim():
    """'Obrigado.' ouvido no silêncio final não está no roteiro: não vai para a legenda nem para o fechamento."""
    s = _script(scenes=[{"id": "a", "narration": "agora você sabe",
                         "visual": {"kind": "geo", "geo": {"look": ["Rio"]}}}])
    words = [{"text": w, "start_ms": 300 * i, "end_ms": 300 * i + 200} for i, w in
             enumerate(["agora", "você", "sabe.", "Obrigado."])]
    got = mapform.script_spelling(s, [{"id": "a", "start_ms": 0, "dur_ms": 2000}], words)
    assert [w["text"] for w in got] == ["agora", "você", "sabe"]


def test_legenda_nao_perde_a_primeira_palavra_da_cena():
    """O Whisper adianta o início da 1ª palavra para o silêncio da cena anterior ("Em" começa antes do corte):
    ela continua na cena dela, começando no corte, e a cena anterior não a apaga como alucinação."""
    s = _script(scenes=[{"id": "a", "narration": "Todos são presos.", "visual": {"kind": "geo", "geo": {"look": ["Rio"]}}},
                        {"id": "b", "narration": "Em dezembro, López invade.", "visual": {"kind": "geo", "geo": {"look": ["Rio"]}}},
                        {"id": "c", "narration": "O Tratado fala.", "visual": {"kind": "geo", "geo": {"look": ["Rio"]}}}])
    tl = [{"id": "a", "start_ms": 0, "dur_ms": 2000}, {"id": "b", "start_ms": 2000, "dur_ms": 3000},
          {"id": "c", "start_ms": 5000, "dur_ms": 2000}]
    words = [{"text": t, "start_ms": a, "end_ms": b} for t, a, b in [
        ("Todos", 100, 400), ("são", 400, 700), ("presos.", 700, 1500),
        ("Em", 1690, 2130), ("dezembro,", 2130, 2800), ("López", 2900, 3300), ("invade.", 3300, 4500),
        ("O", 4100, 4905), ("Tratado", 5100, 5500), ("fala.", 5500, 6000)]]
    got = mapform.script_spelling(s, tl, words)
    assert [w["text"] for w in got] == ["Todos", "são", "presos.", "Em", "dezembro,", "López", "invade.",
                                        "O", "Tratado", "fala."]
    em, o = got[3], got[7]
    assert em["start_ms"] == 2000 and em["end_ms"] == 2130
    assert o["start_ms"] == 5000 and o["end_ms"] == 5120


def test_caixa_de_comentario_conta_como_novidade_no_mapa():
    data = {"duration": 8.0, "scenes": [{"start": 2.0}],
            "cta_box": {"kind": "comentario", "text": "RIO", "t": 5.0, "end": 10.0}}
    assert mapform.idle_gaps(data, limit=4.0) == []


def test_fechamento_conta_letras_quando_whisper_junta_palavras():
    s = _script(scenes=[{"id": "a", "narration": "Comenta: ponte ou barco. Agora você sabe por que não tem ponte.",
                         "visual": {"kind": "geo", "geo": {"look": ["Rio"]}}}])
    ws = "Comenta ponte ou barco. Agora você sabe porque não tem ponte.".split()
    shown = [{"text": w, "start_ms": 300 * i, "end_ms": 300 * i + 200} for i, w in enumerate(ws)]
    got = mapform.finale_words(s, [{"id": "a", "start_ms": 0, "dur_ms": 9000}], shown)
    assert got[0]["text"] == "Agora"


def test_foto_da_pilha_do_vertical_enquadra_pelo_foco():
    """Sem esta regra a foto entra no tamanho natural e só o canto superior esquerdo aparece (elefante virava céu)."""
    from pathlib import Path
    html = (Path(__file__).resolve().parents[1] / "templates/hyperframes/explainer-v1/index.html").read_text(encoding="utf-8")
    assert ".print .ph img { position: absolute; inset: 0; width: 100%; height: 100%; object-fit: cover; }" in html


def test_pronuncia_muda_so_a_fala_e_so_as_cenas_afetadas():
    from studio import brief, prosody
    assert prosody.falado("A Nvidia e a NVIDIA anunciaram.") == "A Êni vídia e a Êni vídia anunciaram."
    assert prosody.falado("Sem marca aqui.") == "Sem marca aqui."
    # cena sem a palavra mantém a chave antiga (não regrava); com a palavra, muda
    assert brief._voice_key("Sem marca aqui.", "v", 1.0) == brief._voice_key("Sem marca aqui.", "v", 1.0)
    assert brief._voice_key("A Nvidia.", "v", 1.0) != brief._voice_key("A Nvidiaa.", "v", 1.0)
