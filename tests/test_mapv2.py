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


def test_template_for_escolhe_v2_so_quando_pedido():
    assert mapform.template_for(_script()) == "map-v1"
    assert mapform.template_for(_script(map_engine="v2")) == "map-v2"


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
    s = _script(places={"Rio": {"lat": -22.9, "lon": -43.2}}, scenes=[{"id": "a", "narration": "ola", "visual": {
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
