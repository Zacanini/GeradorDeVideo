"""Consulta editorial do catálogo Sets existente. Não cria outro registro de componentes."""
from __future__ import annotations

import json
from typing import get_args

from studio import sets
from studio.contracts import GuideAct, GuideBeat, Visual, VisualKind
from studio.project import StudioError, WORKSPACE

# Relações editoriais; nomes, ações, parâmetros e pontos continuam exclusivamente em sets.catalog().
# Uma associação é uma candidatura de uso, não aprovação de mecanismo/contato/precisão.
RECIPE_SETS = {
    "acervo-evidencia": "motion-acervo",
    "mecanismo-causal": """motion-fluxo motion-experimento macieira sistema-solar quadro-negro laboratorio
        foguete planeta-terra vulcao tempestade fazenda fabrica mente atomo formula grafico geometria
        queda-livre lancamento pendulo plano-inclinado colisao ondas circuito optica tabela-periodica
        atomo-bohr molecula reacao estados canal-romano confluencia-rio dunas-lagoas oficina-jogo
        perseguicao-jogo rotinas-jogo clima-jogo aviao-jogo elevador-cabine bolsa""",
    "comparacao-controlada": """motion-comparacao balanca grafico queda-livre colisao estados oficina-jogo clima-jogo bolsa""",
    "escala-contexto": """motion-escala motion-acervo biblioteca campo-batalha navio-mar cidade-antiga palco
        piramides castelo planeta-terra fundo-mar acampamento cidade-moderna parlamento aldeia-rio
        estrada-tempo mapa-tesouro pre-historia detetive fabrica relogio urbanismo-piloto regioes-jogo
        sistema-solar tabela-periodica atomo-bohr molecula aviao-jogo""",
    "palito-experimento": "motion-experimento macieira laboratorio rotinas-jogo quadro-negro detetive elevador-cabine",
    "transicao-continua": "motion-transicao",
}
RECIPE_SETS = {k: tuple(v.split()) for k, v in RECIPE_SETS.items()}

# Apenas descoberta editorial. Implementações/ações/parâmetros vêm do catálogo único.
FAMILY_GUIDES = {
    "fisica-pendulo-rampa": {
        "recursos": ("pendulo", "plano-inclinado"),
        "termos": "oscilacao pendulo periodo energia potencial cinetica rampa plano inclinado forcas atrito normal decomposicao",
        "ficha": "agent-skills/direcao-audiovisual/references/familias/fisica-pendulo-rampa.md",
        "escopo": "orientação por ação; período, energia normalizada e forças ilustradas; E2 pendente",
    },
    "fisica-queda-lancamento": {
        "recursos": ("queda-livre", "lancamento"),
        "termos": "cinematica gravidade aceleracao queda lancamento projetil trajetoria vacuo tempo velocidade vetores alcance altura",
        "ficha": "agent-skills/direcao-audiovisual/references/familias/fisica-queda-lancamento.md",
        "escopo": "orientação por ação; tempo físico versus visual e limites do modelo; E2 pendente",
    },
    "elevador-queda": {
        "recursos": ("elevador-cabine",),
        "termos": "elevador cabine cabo poco queda livre flutuar flutua gravidade zero teto pulo parada brusca impacto freio seguranca velocidade",
        "ficha": "agent-skills/direcao-audiovisual/references/familias/elevador-queda.md",
        "escopo": "ficha editorial dos quatro estados; modelo ilustrativo, Palito próprio da cena; certificação E2 pendente",
    },
    "matematica-visual": {
        "recursos": ("formula", "geometria", "quadro-negro"),
        "termos": "matematica algebra equacao passos latex formula geometria pitagoras circulo diametro pi angulos lousa quadro",
        "ficha": "agent-skills/direcao-audiovisual/references/familias/matematica-visual.md",
        "escopo": "orientação por ação/variante; texto, passos prescritos e medidas calculadas; E2 pendente",
    },
    "continuidade-transicoes": {
        "recursos": ("motion-transicao", "bloco:compositions/components/zoom-through-transition.html",
                     "bloco:compositions/transitions-blur.html", "bloco:compositions/transitions-radial.html"),
        "termos": "continuidade transicao transicoes fusao fade zoom morph blur radial passagem",
        "ficha": "agent-skills/direcao-audiovisual/references/familias/continuidade-transicoes.md",
        "escopo": "orientação de continuidade; blocos locais são referências não integradas",
    },
    "experimento-atuacao": {
        "recursos": ("motion-experimento", "laboratorio", "rotinas-jogo", "apresentador:reach"),
        "termos": "experimento atuacao laboratorio garrafa pegar transportar verter mao contato alcancar porta rotinas reach",
        "ficha": "agent-skills/direcao-audiovisual/references/familias/experimento-atuacao.md",
        "escopo": "ficha editorial por ação/variante e reach; certificação técnica E2 pendente",
    },
    "acervo-foco-anotacao": {
        "recursos": ("motion-acervo", "detetive", "visual:image"),
        "termos": "acervo imagem foto fotografia documento detalhe foco anotacao evidencia pista",
        "ficha": "agent-skills/direcao-audiovisual/references/familias/acervo-foco-anotacao.md",
        "escopo": "ficha editorial: mídia real, ROI e cartões ilustrados; certificação E2 pendente",
    },
    "escala-mecanismos": {
        "recursos": ("fabrica", "relogio", "motion-escala"),
        "termos": "escala mecanismo engrenagens engrenagem fabrica relogio tempo contato detalhe camera aproximar",
        "ficha": "agent-skills/direcao-audiovisual/references/familias/escala-mecanismos.md",
        "escopo": "ficha editorial por ação e uso de câmera; certificação técnica E2 pendente",
    },
    "mecanismos-comparativos": {
        "recursos": ("oficina-jogo", "balanca", "grafico", "motion-comparacao"),
        "termos": "comparacao comparativo amortecimento suspensao veiculo pneus oscilacao balanca grafico curvas",
        "ficha": "agent-skills/direcao-audiovisual/references/familias/mecanismos-comparativos.md",
        "escopo": "ficha editorial por ação/parâmetro; certificação técnica E2 pendente",
    },
    "rios-confluencia": {
        "recursos": ("confluencia-rio", "motion-fluxo"),
        "termos": "rios rio confluencia sedimentos correntes turbulencia agua mistura",
        "ficha": "agent-skills/direcao-audiovisual/references/familias/rios-confluencia.md",
        "escopo": "ficha editorial por ação/variante; certificação técnica E2 pendente",
    },
}


# Mapa novo (map-v2). Os campos e descrições vêm do contrato (GeoStep/Script); aqui só a ponte ideia da fala -> campo.
MAPA_V2_TERMOS = """mapa mapas globo pais paises estado estados territorio territorios fronteira divisa regiao invasao
    invadiu conquista conquistou expansao espalhou espalha contagio praga epidemia migracao exportacao rota rotas viagem
    viajou navegou voo bandeira bandeiras ranking podio maior maiores primeiro lugar campeao populacao exercito tropas
    guerra imperio colonia colonizacao comercio distancia quilometros"""
MAPA_V2_USOS = [
    {"ideia": "lugar ou país citado / em foco", "campos": ["pins", "fill", "states", "fill_labels", "fill_at"]},
    {"ideia": "vários estados/países entrando um a um", "campos": ["fill_cascade", "fill_flag"]},
    {"ideia": "identidade do território (qual é qual)", "campos": ["fill_flag"]},
    {"ideia": "um território em destaque entre vários", "campos": ["focus", "focus_at"]},
    {"ideia": "território disputado / ocupado", "campos": ["fill_style: listrado", "fill_anim: relogio"]},
    {"ideia": "ataque, invasão, influência (ação de A sobre B)", "campos": ["arrows", "arrow_color"]},
    {"ideia": "saída de um lugar para vários (exportação, migração, voos)", "campos": ["arrows", "arrow_style: tracejado"]},
    {"ideia": "expansão, contágio, ocupação crescendo", "campos": ["spread (km, toward, label de velocidade)"]},
    {"ideia": "quantidade que cresce (população, exército, praga)", "campos": ["swarm + counter"]},
    {"ideia": "ranking, comparação de valores", "campos": ["markers (value, crown)", "podium"]},
    {"ideia": "suspense: quem será?", "campos": ["markers (mystery, reveal_at)"]},
    {"ideia": "o que não vale / foi descartado", "campos": ["markers (cross_at)"]},
    {"ideia": "algo/alguém viajando", "campos": ["route + token / token_image (recorte) + token_halo"]},
    {"ideia": "estado normal x problema", "campos": ["halo/token_halo verde x vermelho"]},
    {"ideia": "distância", "campos": ["link + tag '{km}'"]},
    {"ideia": "pessoa ou lugar com rosto/foto", "campos": ["photos"]},
    {"ideia": "ano/época", "campos": ["date (ano grande com régua)"]},
]


def mapa_v2() -> dict:
    from studio.contracts import GeoStep, MapMarker, MapSpread, MapSwarm, PodiumEntry, Script

    geo = {k: f.description for k, f in GeoStep.model_fields.items()}
    return {"id": "mapa:v2", "tipo": "formato", "titulo": "Mapa novo: Terra inteira, territórios em peça e ações no mapa",
            "formatos": ["map"], "como_ligar": {"map_engine": "v2", **{k: Script.model_fields[k].description
                                                                     for k in ("map_borders", "map_motion_blur")}},
            "quando_usar": MAPA_V2_USOS,
            "campos_contrato": geo,
            "subcampos": {"markers": {k: f.description for k, f in MapMarker.model_fields.items()},
                          "podium": {k: f.description for k, f in PodiumEntry.model_fields.items()},
                          "spread": {k: f.description for k, f in MapSpread.model_fields.items()},
                          "swarm": {k: f.description for k, f in MapSwarm.model_fields.items()}},
            "regras": ["Uma novidade no mapa a cada 1,5–2,5 s: `mapa_parado` acima de 2,5 s PARA a fila.",
                       "País/estado em foco (alfinete de região, look) precisa estar pintado (fill/states): senão "
                       "`mapa_direcao.bloqueios` PARA a fila.",
                       "Bandeiras iguais (Colômbia/Equador/Venezuela) viram uma cor por território sozinhas em cenas "
                       "com até 8 territórios (`bandeiras_parecidas`).",
                       "Cor tem significado e não muda de sentido no vídeo.",
                       "Pódio ocupa o topo: não combinar com `heading`/`counter` nas mesmas cenas.",
                       "Imagens (marcador, pódio, clones, recorte na rota) precisam de .license.json; PNG transparente "
                       "anda solto, foto comum vira figurinha redonda.",
                       "Bandeiras são baixadas do Commons na 1ª vez e ficam no projeto; sem rede o território usa a cor."],
            "estilo": "agent-skills/direcao-audiovisual/references/mapa-estilo-referencias.md",
            "fonte": "src/studio/contracts.py:GeoStep · templates/hyperframes/map-v2/"}


def family_guides(name: str) -> list[dict]:
    return [{"id": key, "path": value["ficha"], "escopo": value["escopo"]}
            for key, value in FAMILY_GUIDES.items() if name in value["recursos"]]


def recipes_for(name: str) -> list[str]:
    return [recipe for recipe, names in RECIPE_SETS.items() if name in names]


def coverage() -> dict:
    catalog = sets.catalog()
    classified = {n for names in RECIPE_SETS.values() for n in names}
    return {"cenarios": len(catalog), "acoes": sum(len(m["acoes"]) for m in catalog.values()),
            "sem_associacao_a_receita": sorted(set(catalog)-classified),
            "referencias_inexistentes": sorted(classified-set(catalog)),
            "fonte_componentes": "templates/hyperframes/shared/sets/catalog.json",
            "natureza": "orientacao editorial preliminar; nao certifica todos os visuais"}


def example_scene(name: str, media: str | None = None) -> dict:
    """Exemplo estrutural derivado dos demos existentes, com tempos locais inteiros."""
    full = name
    name = name.split("@")[0]
    meta = sets.catalog().get(name)
    if meta is None:
        raise StudioError(f"cenário inexistente: {name}")
    if "@" in full and full not in sets.DEMO:
        raise StudioError(f"variante inexistente: {full}")
    if name.startswith("motion-"):
        from studio.motion import examples

        scene = next(s for s in examples(media or "<MIDIA_LOCAL_COM_ORIGEM>") if s["id"] == name)
        return scene
    demo = sets.DEMO.get(full) or sets.DEMO.get(name)
    if name == "geometria" and demo is None:
        # O catálogo reúne ações de três modos; o exemplo padrão usa a variante existente do tipo padrão.
        demo = sets.DEMO[f"geometria@{meta['params']['tipo'][0]}"]
    actions = demo[1] if demo else [(action, sets.DEMO_TEXT.get(action, "")) for action in meta["acoes"]]
    return {"id": name, "narration": "", "visual": {"kind": "set", "set": {
        "name": name, "camera": "static", "params": demo[0] if demo else {},
        "texts": {"quadro-negro": ["Leis do movimento"], "detetive": ["Testemunha", "Arma"],
                  "balanca": ["Ouro", "Penas"]}.get(name, []),
        "events": [{"do": action, "offset_ms": 1400+i*3000, "text": text} for i,(action,text) in enumerate(actions)]}}}


def ficha(name: str) -> dict:
    if name.startswith("bloco:"):
        rel = name.removeprefix("bloco:")
        lock = WORKSPACE / "templates/hyperframes/blocks/hyperframes.lock.json"
        locked = json.loads(lock.read_text("utf-8"))
        if rel not in locked or not rel.endswith(".html"):
            raise StudioError(f"bloco local inexistente: {rel}")
        guides = family_guides(name)
        return {"id": name, "tipo": "bloco", "fonte": str(lock.parent.relative_to(WORKSPACE) / rel),
                "sha256_lock": locked[rel], "fichas_familia": guides,
                "integracao": "vendorizado_nao_integrado" if guides else "nao_auditada",
                "pronto_para_roteiro": False,
                "limites": ["Arquivo instalado não equivale a campo/ação aceito pelo roteiro.",
                            "Requer montagem/adaptação, assets locais e validação antes de uso em produção."]}
    if name == "mapa:v2":
        return mapa_v2()
    if name == "apresentador:reach":
        return {"id": name, "tipo": "apresentador", "acao": "reach",
                "campos_contrato": {key: value.description for key, value in GuideBeat.model_fields.items()},
                "fichas_familia": family_guides(name), "fonte": "src/studio/contracts.py:GuideBeat",
                "limites": ["IK depende de alvo fornecido pelo compositor; não agarra objetos automaticamente.",
                            "Ler limites por formato e de braço/oclusão na ficha; rig completo permanece pendente."]}
    if name == "visual:image":
        fields = ("file", "shots", "images", "focus", "motion", "points", "heading", "text", "credit", "layout")
        return {"id": name, "tipo": "image", "titulo": "Imagem e sequência de acervo",
                "formatos": ["vertical", "wide"], "receitas_candidatas": ["acervo-evidencia"],
                "campos_contrato": {key: Visual.model_fields[key].description for key in fields},
                "fichas_familia": family_guides(name), "fonte": "src/studio/contracts.py:Visual",
                "limites": ["Foco/points não equivalem a ROI ancorada à mídia.",
                            "map exige geo; stage não compõe visual image. Consultar ficha por formato."],
                "revisao_visual": "sem_nova_auditoria_nesta_evolucao"}
    full = name
    name = name.split("@")[0]
    meta = sets.catalog().get(name)
    if meta is None:
        raise StudioError(f"cenário inexistente: {name}")
    return {"id": f"set:{name}", "titulo": meta["titulo"], "receitas_candidatas": recipes_for(name),
            "temas": meta["temas"], "palavras_chave": meta.get("palavras", []),
            "formatos": ["vertical", "wide"], "acoes": meta["acoes"], "params": meta.get("params", {}),
            "spots": meta["spots"], "entrada_midia": name == "motion-acervo",
            "fichas_familia": family_guides(name),
            "uso": "Escolher uma ação que demonstre a ideia da fala; conferir seu desenho e a participação real do Palito.",
            "limites": [meta.get("textos", ""),
                "Associação à receita é candidatura; gestos de apontar não provam pegar/manipular objetos.",
                "Modelo ilustrativo não comprova por si só o fato narrado."],
            "validacao_parametros": "tipos e limites motion" if name.startswith("motion-") else "nomes do catálogo; tipos específicos dependem do cenário",
            "revisao_visual": "amostra_tecnica_parte2" if name.startswith("motion-") else "sem_nova_auditoria_nesta_evolucao",
            "custo": "medicao agrupada em .data/auditorias/motion-parte2/" if name.startswith("motion-") else "nao_medido_nesta_evolucao",
            "exemplo": example_scene(full),
            "variantes_exemplo": sorted(n for n in sets.DEMO if n.startswith(name+"@")),
            "exemplo_nota": "Estrutura para desenvolvimento, sem narração; duração deve comportar eventos. Mídia placeholder exige arquivo real com origem.",
            "fonte": "templates/hyperframes/shared/sets/catalog.json"}


def query(recipe: str | None = None, text: str = "", fmt: str | None = None, name: str | None = None) -> dict:
    if recipe and recipe not in RECIPE_SETS:
        raise StudioError(f"receita desconhecida: {recipe}")
    if name:
        if recipe or text or fmt:
            raise StudioError("--id abre uma ficha; use os filtros sem --id para consultar candidatos")
        return ficha(name.removeprefix("set:"))
    candidates = []
    words = set(sets._norm(text).split())
    for key, meta in sets.catalog().items():
        recipes = recipes_for(key)
        if recipe and recipe not in recipes:
            continue
        if fmt and fmt not in ("vertical", "wide"):
            continue
        family_terms = " ".join(v["termos"] for v in FAMILY_GUIDES.values() if key in v["recursos"])
        terms = set(sets._norm(" ".join([key, meta["titulo"], family_terms, *meta["temas"], *meta.get("palavras", []),
                                        *meta["acoes"]])).split())
        score = len(words & terms)
        if words and not score:
            continue
        candidates.append({"id": f"set:{key}", "titulo": meta["titulo"], "receitas": recipes,
                           "fichas_familia": family_guides(key),
                           "acoes": list(meta["acoes"]), "coincidencias": score,
                           "revisao_visual": "amostra_tecnica_parte2" if key.startswith("motion-") else "sem_nova_auditoria_nesta_evolucao"})
    image_terms = set(sets._norm(FAMILY_GUIDES["acervo-foco-anotacao"]["termos"]).split())
    image_score = len(words & image_terms)
    if (not recipe or recipe == "acervo-evidencia") and (not fmt or fmt in ("vertical", "wide")) and (not words or image_score):
        candidates.append({"id": "visual:image", "titulo": "Imagem e sequência de acervo",
                           "receitas": ["acervo-evidencia"], "acoes": [], "coincidencias": image_score,
                           "fichas_familia": family_guides("visual:image"),
                           "revisao_visual": "sem_nova_auditoria_nesta_evolucao"})
    reach_score = len(words & set(sets._norm(FAMILY_GUIDES["experimento-atuacao"]["termos"]).split()))
    if (not recipe or recipe == "palito-experimento") and (not fmt or fmt in ("vertical", "wide")) and (not words or reach_score):
        candidates.append({"id": "apresentador:reach", "titulo": "Alcançar alvo com a mão direita",
                           "receitas": ["palito-experimento"], "acoes": ["reach"], "coincidencias": reach_score,
                           "fichas_familia": family_guides("apresentador:reach"),
                           "revisao_visual": "sem_nova_auditoria_nesta_evolucao"})
    map_score = len(words & set(sets._norm(MAPA_V2_TERMOS).split()))
    if not recipe and (not fmt or fmt == "map") and (not words or map_score):
        candidates.append({"id": "mapa:v2", "titulo": "Mapa novo (formato map, map_engine v2)", "receitas": [],
                           "acoes": [u["ideia"] for u in MAPA_V2_USOS], "coincidencias": map_score,
                           "fichas_familia": [], "revisao_visual": "previa_teste_mapa_v2"})
    references = []
    family = FAMILY_GUIDES["continuidade-transicoes"]
    ref_score = len(words & set(sets._norm(family["termos"]).split()))
    if (not recipe or recipe == "transicao-continua") and (not words or ref_score):
        references = [ficha(key) for key in family["recursos"] if key.startswith("bloco:")]
    candidates.sort(key=lambda item: (-item["coincidencias"], item["id"]))
    return {"cobertura": coverage(), "candidatos": candidates, "referencias_para_adaptacao": references,
            "outros_modulos_existentes": {"visual_kinds": list(get_args(VisualKind)),
                "guide_acts": list(get_args(GuideAct)),
                "orientacao": "Fora de set: consultar contratos/template e skills existentes. Auditoria integrada desses módulos permanece pendente."},
            "selecao": "Filtro de catálogo para o agente diretor; não é escolha semântica automática nem aprovação visual."}


def script_resources(script, scene_ids: list[str]) -> list[dict]:
    """Traz os recursos efetivamente escritos no roteiro para a validação da direção."""
    result = []
    for scene in script.scenes:
        if scene.id not in scene_ids:
            continue
        v = scene.visual
        item = {"scene_id": scene.id, "tipo": v.kind,
                "guide": [beat.model_dump(mode="json", exclude_defaults=True) for beat in scene.guide]}
        if v.kind == "set":
            meta = sets.catalog().get(v.set.name)
            item.update(id=f"set:{v.set.name}", receitas_candidatas=recipes_for(v.set.name),
                        fichas_familia=family_guides(v.set.name),
                        acoes=[e.do for e in v.set.events],
                        params=sets.params_of(meta,v.set.params) if meta else v.set.params,
                        texts=v.set.texts,
                        eventos=[e.model_dump(exclude_defaults=True) for e in v.set.events],
                        camera=v.set.camera,
                        camera_moves=[m.model_dump(mode="json", exclude_defaults=True) for m in v.set.camera_moves])
        elif v.kind == "image":
            item.update(id="visual:image", fichas_familia=family_guides("visual:image"),
                        visual=v.model_dump(mode="json", exclude_defaults=True))
        result.append(item)
    return result
