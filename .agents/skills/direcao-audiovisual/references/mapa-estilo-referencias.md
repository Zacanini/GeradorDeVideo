# Estilo de mapa — análise dos vídeos de referência

(2026-12-07, Claude Opus 5.5 — Claude Code). Base da etapa 5 (mapa novo). Vale **só nas cenas de mapa**.

Referências enviadas pelo usuário, baixadas como `test-only` em `projects/ref-mapa-1..5` (só análise, nunca
publicar). Grades de quadros por tempo em `projects/ref-mapa-N/previews/tempo.png`; trechos densos em
`zoom-globo.png`, `navio-globo.png` (5), `preenche.png` (4), `mergulho.png` (2), `rota.png` (3).

| # | Canal | Formato | O que tem de mais forte |
|---|---|---|---|
| 1 | Terra Trend | 16:9, 6 min | satélite detalhado + contorno brilhante de baía/ilhas, números grandes, fotos e imagens geradas |
| 2 | Terra Trend | 9:16, 87 s | mergulho de câmera, bandeira como textura do estado, rotas com km, polaroids, pictograma de dados |
| 3 | Hiperfocando | 9:16, 2min46 | Terra à noite, bandeira como textura do país, rosto-emoji do país, fases numeradas, inserts 3D |
| 4 | Geobrobas | 9:16, 77 s | countryballs, preenchimento radial, listrado = disputado, bandeira/emblema no território |
| 5 | Isso Virou História | 9:16, 89 s | **globo 3D**, ano com régua, cores por grupo, províncias, retratos em moldura dourada, sprites |
| 6 | Mapa Que Mexe | 9:16, 44 s | **oceano claro com relevo do fundo do mar**, bichos recortados viajando, contador que multiplica sprites, mancha que se espalha, voo com borrão |
| 7 | Professor Bigodão | 9:16, 72 s | **estado com bandeira desbotada**, logos como marcadores com valor, pódio 1º/2º/3º fixo, caixa "?" que revela, estados em cascata |

Vídeos 6 e 7 enviados depois (2026-12-07): `projects/ref-mapa-6` e `ref-mapa-7`; trechos densos em
`voo-contagem.png`, `espalha.png` (6) e `estado-logo.png`, `bandeiras.png` (7). Também são plano-sequência.

A referência 5 trata **o mesmo tema** de `historia-brasil-unidade`: comparar `ref-mapa-5/previews/tempo.png`
com `ref-mapa-5/previews/nosso-unidade.png` mostra a distância entre os dois estilos.

## 1. Descoberta principal: plano-sequência

Os vídeos 2, 3, 4 e 5 têm **zero cortes** (o `studio study` mede 1 plano em 77–89 s). Tudo acontece com UMA
câmera viajando sobre o mapa: aproxima, afasta, desliza para outro continente, volta ao globo. O ritmo vem de
**algo novo no mapa a cada 1,5–2 s** (preenchimento, objeto, rótulo, seta), não de cortes.

## 2. Câmera

- **Globo → região:** abre no globo 3D no espaço (atmosfera azulada, estrelas escuras) e aproxima em ~1,5–2 s
  até o país (5, 0–1 s). Fecha voltando ao globo (5, 89 s).
- **Viagem entre lugares distantes:** a câmera afasta, desliza e aproxima numa curva só (5, 3,3–4,7 s:
  Brasil → Atlântico → Espanha). Trajeto intercontinental é mostrado NO GLOBO, com a rota e o navio andando
  (5, 20–26 s: Lisboa → Rio).
- **Mergulho:** zoom forte e rápido até nível de cidade, com rastro de movimento, passando do mapa temático ao
  satélite detalhado (2, 1,5–2 s).
- **Nunca parada:** deriva lenta constante entre batidas; leve rotação do mapa (2: ~5°).
- Enquadramento acompanha o assunto: quando a fala vai do Pará à Bahia, a câmera desliza junto (5, 40–46 s).

## 3. Mapa base

- Satélite **colorido e saturado**: oceano azul, terra verde e marrom, neve (4, 5). Nada de escurecer a terra.
- Variante **noite**: Terra escura com luzes das cidades (3) — bom para contraste de bandeiras.
- Satélite **detalhado** em zoom de cidade (1, 2).
- Espaço escuro em volta do globo (5).

## 4. Territórios (o coração do estilo)

- **Preenchimento chapado** com cor saturada, contorno claro e sombra (efeito de peça levantada) (5).
- **Cores com significado** e consistentes no vídeo: verde = Brasil/estável, vermelho = revolta, amarelo =
  América espanhola (5). Legenda curta quando a regra não é óbvia (4: "listrado = disputado").
- **Bandeira como textura** do país ou estado (3, 4); **emblema/lema escrito** sobre o território (4: SPQR;
  2: "LIBERTAS QUÆ SERA TAMEN").
- **Listrado** para área disputada (4).
- **Subdivisões internas** (províncias/estados) em linha fina; a província falada acende (5: Pará, Bahia,
  Maranhão, Rio Grande do Sul).
- **Contorno brilhante** (neon azul/ciano) para destacar área sem pintar (1, 2).
- Animações de entrada: **varredura radial** tipo ponteiro de relógio (4), **pulo com mola** (5), troca de cor
  propagando pelas províncias (5, 32–40 s).

## 5. Objetos sobre o mapa

- **Retratos em moldura dourada** ornamentada, com nome, grandes (~20% da largura), junto do lugar (5).
- **Documento em pergaminho** com selo para tratados e decretos (5, 60 s e 78 s).
- **Sprites ilustrados**: navio, tropas em fila, palácio/fazenda, fogo de batalha, bandeira fincada (5).
- **Setas grossas e curvas** para ação militar/política (5: França → Espanha; tropas do império).
- **Rota com veículo** andando e **distância escrita na linha** (2: 129 km, 214 km).
- **Pinos/rótulos de cidade** com ponto (2, 4).
- **Ícones em círculo** que explicam a batida (bússola, lupa, praia) (2, 3).
- **Fotos polaroid** de lugares reais sobre o mapa, com legenda (2).
- **Dados no mapa**: pictograma de pessoas com %, barras, número grande com unidade (2, 3).
- **Personagem do país** reagindo: countryballs (4) ou rosto-emoji sobre o território (3). Nosso equivalente é
  o Palito: grande, reagindo à fala, entrando e saindo com os personagens históricos.
- Inserts 3D marcados "ilustração" (3) — no nosso caso, cenários `set` ou acervo.

## 6. Texto e informação fixa

- Gancho: **pergunta grande no topo** com palavra-chave colorida (4, 5).
- **Ano grande no topo com régua** de tempo, que rola quando o ano muda (5).
- **Rótulo de batida** curto no topo, que troca a cada ideia (2: "A PRIMEIRA PISTA", "CAMINHO NOVO").
- **Progresso por fases** (3: bolinhas 1-2-3-4-coroa).
- Legenda palavra a palavra no centro-baixo, palavra atual em amarelo.
- Fecho com pergunta ao público e todos os personagens juntos (4).

## 7. O que o nosso mapa (`map-v1`) faz diferente hoje

Comparação no mesmo tema (`nosso-unidade.png`):
- terra escurecida e território em ocre translúcido: pouco contraste e pouca cor;
- trechos de 10–16 s sem mudança visível no mapa (36–52 s);
- retratos pequenos e redondos, rótulos minúsculos;
- Palito pequeno no canto, sem relação com o território;
- sem globo, sem províncias, sem ano destacado, sem setas de ação, sem sprites.

O que JÁ temos e serve: textura NASA Blue Marble, países do Natural Earth, rotas com ícones, clima, cartões,
trava de bordas, legenda palavra a palavra, eventos por palavra da fala.

## 8. Regras de direção para o mapa novo

1. Plano-sequência por padrão: cortes só para inserts (foto, cenário), voltando ao mesmo mapa.
2. Algo muda no mapa a cada ≤ 2,5 s de fala.
3. Lugar distante = viagem de câmera (afasta, desliza, aproxima); intercontinental = globo.
4. Cor tem significado e não muda de sentido no vídeo; legenda da cor quando não for óbvia.
5. Pessoa citada = retrato grande em moldura no lugar dela; tratado = pergaminho; tropa = seta ou sprite.
6. Ano no topo sempre que a história anda no tempo.
7. Texto sempre legível no celular: contorno ou base de contraste (regra do AGENTS).

## 9. Vídeos 6 e 7 — pegadas a aproveitar

**Mapa Que Mexe (6)**
- **Oceano claro e vivo, com o relevo do fundo do mar** (azul-turquesa com dorsais e fossas). É a maior diferença
  de "cara profissional" em relação ao nosso oceano azul-marinho quase preto. Fonte: NASA Blue Marble com batimetria
  (`topo.bathy`), mesmo site da textura atual.
- **Bicho/objeto recortado viajando pela rota** (foto com fundo removido e sombra), não ícone.
- **Voo com borrão de movimento** entre lugares distantes: a câmera chicoteia e o quadro borra 0,3–0,5 s.
- **Contador que multiplica**: o número sobe (0 → 102) e os recortes se clonam no mapa junto com ele.
- **Mancha que se espalha** a partir de um ponto (contágio/expansão), com os recortes marchando na frente e uma
  seta curta com a velocidade ("50 KM/ANO").
- **Leque de rotas tracejadas** saindo de um país para vários destinos.
- **Halo colorido sob o recorte** (verde = está em casa/normal, vermelho = virou problema).
- **Pessoinhas andando** pelas rotas para dizer "foi gente que levou".
- Rótulos de lugar curtos, amarelos, com sombra, e legenda pequena embaixo.

**Professor Bigodão (7)**
- **Estado com a própria bandeira como textura, desbotada** (semitransparente, deixando o relevo aparecer), com
  borda branca e leve elevação; a câmera vai de estado em estado.
- **Todos os estados ganham bandeira em cascata** para a visão geral (um após o outro, rápido).
- **Logo/rosto como marcador com valor** numa pílula ("19,6 mi"); **coroa** no primeiro colocado.
- **Pódio fixo no topo (2º, 1º, 3º)** que vai sendo preenchido: dá rumo à história de ranking.
- **Caixa "?" com coroa** que segura o suspense e depois revela.
- Revelação de marcador num **círculo de luz**; um **X vermelho** para o que não vale.
- Estado em foco saturado; os outros apagados.

## 10. O que entrou no mapa novo por causa de 6 e 7 (feito em 2026-12-07)
Todos os 8 itens estão no `map-v2` (campos abaixo). Prova: `projects/teste-mapa-v2` (história) e
`projects/teste-mapa-v2-ranking` (ranking), storyboards sem problema de layout.

## 11. Como pedir cada coisa no roteiro (`map_engine: "v2"`)
A lista completa e sempre atualizada (gerada do contrato) está em `studio repertorio --id mapa:v2`.

| A fala diz... | Campo da cena `geo` |
|---|---|
| um país/estado (citado ou em foco) | `fill` (países) / `states` (+ `states_country`, `["*"]` = todos) com `fill_color`; nome entra sozinho |
| vários entrando um a um | `fill_cascade: true` (cada um quando o nome é falado; os outros em onda) |
| qual território é qual (identidade) | `fill_flag: true` (bandeira desbotada; rode `studio geo flags <slug>` com rede antes) |
| um em destaque entre vários | `focus: [...]`, `focus_at` (o resto apaga para cinza translúcido) |
| território disputado / ocupado | `fill_style: "listrado"`, `fill_anim: "relogio"` |
| ataque, invasão, influência | `arrows: [[de, para]]`, `arrow_color` |
| saída para vários destinos (exportação, migração) | `arrows` + `arrow_style: "tracejado"` (leque) |
| expansão, contágio, ocupação crescendo | `spread: {place, km, toward, label: "50 KM/ANO", color, at}` |
| quantidade crescendo (população, exército, praga) | `swarm: {place, emoji ou image, n, km, halo}` + `counter` (sobem juntos) |
| ranking, comparação de valores | `markers: [{place, image/icon, value, crown}]` e `podium: [{rank, label, image, value, at}]` |
| suspense "quem será?" | marcador com `mystery: true` + `reveal_at` |
| o que não vale / descartado | marcador com `cross_at` |
| alguém/algo viajando | `route` + `token` ou `token_image` (recorte PNG ou figurinha redonda) + `token_halo` |
| normal × problema | `halo`/`token_halo`: verde × vermelho |

Regras práticas (as três primeiras vieram do retorno do usuário em 2026-12-07 e o sistema cobra):
- **Lugar em foco é território pintado.** Se a cena aponta um país/estado (alfinete de região, `look`), pinte-o
  (`fill`/`states`, com `fill_flag` quando a identidade importa). O storyboard BLOQUEIA a fila
  (`mapa_direcao.bloqueios`); país só citado na fala vira aviso.
- **Use os recursos em toda cena, presos à palavra.** `mapa_parado` (> 2,5 s sem novidade) também BLOQUEIA a fila.
  Antes de escrever, passe a fala frase a frase pela tabela acima; `fill_at` faz o território entrar numa palavra.
- **Bandeiras iguais não identificam.** Colômbia, Equador e Venezuela (mesmas listras e cores) e pares como
  Argentina/Nicarágua: numa cena com até 8 territórios o motor troca as bandeiras por uma cor por território e avisa
  em `bandeiras_parecidas`. Em visão geral (9+) a bandeira fica, porque é decoração.
- **`at`/`guide_at` precisam existir na fala transcrita.** Número falado pode virar algarismo ("44"): ancore na
  palavra ao lado. Pódio com `at` não achado entra no fim da cena (não estraga o suspense).
- **Pódio** ocupa o topo até um `clear`: a câmera desce o enquadramento sozinha; não use `heading`/`counter` nessas cenas.
- **Marcador** entra depois que a câmera chega (o motor adia se a palavra vier no meio do voo).
- **Território repetido** na cena seguinte (mesmo `fill`/`states`) continua no lugar, sem sair e entrar de novo.
- **Borrão de movimento** nos voos rápidos é automático (`map_motion_blur`, ligado por padrão).
- Com 9+ territórios só os grandes na tela levam nome; nomes desviam de fotos, marcadores, alfinetes e legenda.
- Imagens de marcador, pódio, clones e rota precisam de `.license.json` (as bandeiras baixadas já vêm com ela).
