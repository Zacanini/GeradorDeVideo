# Checkpoint — 2026-11-24

## Retomada atual — Série de história encerrada nas prévias v2

- **Decisão do usuário de 2026-11-24:** manter os cinco vídeos como entregues, nas prévias v2, sem ajustes nem render final. A série está encerrada e a próxima sessão pode seguir para o novo pedido.
- `engajamento-shorts` disponível para Codex e Claude. A regra está em `AGENTS.md`; `say.style: "cta"` foi integrado ao vertical e ao schema.
- Cinco roteiros verticais da série de história das invenções passaram no storyboard. Projetos: `roma-engenharia-da-agua`, `eratostenes-sombra-da-terra`, `gutenberg-letras-moveis`, `newton-segredo-da-luz`, `harrison-relogio-no-mar`.
- As cinco prévias v1 passaram no `qc_preview.json` e estão preservadas em `previews/<slug>_previa_remota.mp4` (480×854, H.264/AAC). O usuário pediu nova lapidação das cinco. Roteiros v1 arquivados em `plan/script.previa-v1.json`.
- Corrigido o contraste das letras da biblioteca. Quadro verificado em `newton-segredo-da-luz/previews/biblioteca-contraste.png`. Regras atualizadas em `AGENTS.md`, `revisao-visual`, `studio-ops` e `engajamento-shorts`.
- Revisões incluem fluxo de água em Roma, comparação de cidades acionada pela fala em Eratóstenes, mapa de Mogúncia e rota do H4 pela Madeira. O usuário autorizou o lote de `roma-engenharia-da-agua/plan/acervo-lapidacao-serie.md`. As dez imagens foram importadas com créditos no host Windows porque o Docker não resolveu o DNS do Wikimedia Commons. Newton ganhou duas novas batidas de narração para a biblioteca e a folha de rosto de *Opticks*.
- As cinco prévias v2 passaram na sincronia, no layout e nas oito checagens de `qc_preview.json`. Duração de 85,2 a 95,6 s. As cópias para o celular estão em `previews/<slug>_previa_lapidada_remota.mp4` (480×854, H.264/AAC, 3,6 a 4,1 MB). Os quadros de conferência foram extraídos dessas cópias em `previews/revisao-lapidacao-v2.png` e avaliados em `plan/revisao-visual.md`.
- Roteiros usados: `projects/<slug>/plan/script.json`. Os MP4s de prévia em 1080×1920 estão em `projects/<slug>/previews/<slug>_previa.mp4`. A pasta de cada projeto também tem `plan/sync.md` e `previews/creditos_previa.txt`.
- O encontro entre uma legenda e a chamada de Gutenberg levou ao ajuste de posicionamento no `explainer-v1`: a legenda mede o cartão além da trajetória do boneco.
- **Código e documentação:** `geo.link_at` está no contrato, no mapa e no `studio sync`. A animação do canal romano e o contraste da biblioteca estão nos cenários compartilhados. O ADR 059 em `ARCHITECTURE.md` registra essas mudanças. As skills `revisao-visual`, `studio-ops` e `engajamento-shorts` foram atualizadas e sincronizadas. Na última execução da suíte local, passaram 123 testes, com a integração de ingestão fora da execução.
- **Worktrees:** as alterações desta etapa estão no diretório de trabalho de `main` em `D:\GeradorDeVideo`, sem commit. Conteúdo e mídia de `projects/` ficam locais. O desenvolvimento de matemática, física e química tem worktree separado em `D:\GeradorDeVideo-ciencias`, na branch `feat/ciencias`. Para localizar as alterações desta etapa a partir de lá, consulte o workspace principal.

## Produção concluída — Brasil em dois minutos

- Novo projeto `projects/brasil-em-dois-minutos`, short vertical de história dos povos originários à Proclamação da República. Independência (1822) e República (1889) são marcos distintos no roteiro.
- O usuário reprovou a repetição de imagens e a falta de mapas com rotas, navios e tropas na primeira prévia. O auditor novo localizou 13 alertas naquela versão, incluindo cerca de 13 s com a mesma urna, o avanço francês sem rota e a volta de Dom João sem mapa. Roteiro, tempos e relatório dessa revisão ficam em `plan/*previa-v1*` e `plan/sync.auditoria-v1.md`.
- A revisão tem 24 cenas e 2min04s, na voz `pm_alex`. Reaproveita o acervo autorizado, separa as batidas de B-roll e inclui cena 2D de cultivo, pesca e aldeia. São oito entradas de mapa, sete com rota, incluindo Castelo Branco → Lisboa, Lisboa → Salvador, Salvador → Rio, Rio → Lisboa e Recôncavo → Salvador.
- O `studio sync` marca repetição contínua mesmo com zoom, ausência de visual novo na fala e problemas de rota e token. A avaliação do assunto exato retratado numa foto continua parte da revisão editorial. O storyboard revisado passou com 31 frases sem alertas, 23,3 visuais/min e sem colisões detectadas. A suíte local passou em 120 testes, incluindo o movimento de frotas, tropas e cavalaria no Chromium. A integração de ingestão ficou fora da execução.
- A cópia original `previews/brasil-em-dois-minutos_previa_remota.mp4` foi preservada. Esse formato (480×854, H.264/AAC leve) abriu no player da conversa pelo Remote no celular.
- A prévia revisada foi exportada em `previews/brasil-em-dois-minutos_previa.mp4` com as oito checagens de `qc_preview.json` aprovadas. O storyboard agora inclui `safe_zones`. As legendas altas passaram a usar tamanho adaptativo.
- Para o Remote, usar `previews/brasil-em-dois-minutos_previa_revisada_remota.mp4` (480×854, H.264/AAC, 5,0 MB, 2min04s). `previews/mapas_previa_revisada.png` mostra a movimentação conferida em quadros do MP4.
- O usuário aprovou a prévia revisada. O render final offline de 1080×1920, 30 fps e 2min04s passou nas oito checagens de `qc.json`. O MP4, o SRT, os créditos e a folha de contato estão em `output/`. A cópia `output/brasil-em-dois-minutos_remoto.mp4` foi verificada em 480×854, H.264/AAC, 5,6 MB.
- A skill `agent-skills/revisao-visual` foi sincronizada para Codex e Claude. A aplicação em uma amostra da prévia aprovada está em `plan/revisao-visual.md`. Produção local do vídeo concluída.

## Etapa anterior — melhorias no vertical

- Implementados `shots` e `say` com efeitos sincronizados no `explainer-v1`. `produce --preview` usa 15 fps e mantém saídas, QC e cache separados do final.
- `storyboard` vertical informa `pacing`, `layout_problems` e, quando há narração, `sync`. O QC repete a checagem de layout.
- Testes cobrem trocas de foto, ênfase, encaixe de uma cena `geo` no vertical com clipe simulado, colisão de legenda e independência da prévia. Nenhum vídeo foi gerado nesta etapa, conforme pedido.
- O fluxo vertical com acervo, `shots`, `say` e cenas `geo` foi validado depois no short do Brasil e na série de história.

## Objetivo
Estúdio local de vídeo (D:\GeradorDeVideo, CLI `.\studio`, Docker, PowerShell). Fase 3 (produção do zero).
Meta atual: vídeos do zero ENVOLVENTES (16:9 e vertical), com o boneco palito como apresentador principal
interagindo com cenários. Melhor produto até agora, segundo o usuário: os shorts verticais de mapa (anibal-alpes).

## Regras a preservar
- **AGENTS.md:**
  - nunca alterar `source/`;
  - tempos em ms inteiros;
  - cache por hash;
  - aprovação para downloads pesados, APIs pagas, rede fora do setup, apagar arquivos e publicar;
  - não passar strings do usuário para o shell.
- **Commits:** pequenos, em português, sem mídia, terminando com `Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>`.
- **Comunicação:** PT-BR. O usuário acompanha pelo celular:
  - para o Remote, apresentar no player embutido uma cópia vertical leve em MP4 (480×854, H.264/AAC);
  - terminar com uma pergunta e as opções.
- **Boneco:** entra em todo vídeo do zero; nunca em cortes de filme ou vídeo longo nem no short-polish (memória `project-guide-presenter`).
- **Recursos externos** (memória `feedback-free-no-signup`):
  - só o que é grátis e SEM cadastro; listar antes de baixar;
  - HeyGen não; as músicas ficam como estão (Kevin MacLeod em `library/music`);
  - telemetria desligada: NÃO rodar o "beacon" `hyperframes events` das skills.
- **Storyboard antes de render:** `layout_problems` vazio e `pacing` ok; depois `produce --preview`; o render final só depois do ok do usuário.
- **Bash:** heredoc com aspas quebra; escrever patches em `.tmp/*.py` com a ferramenta Write. Docker no Bash: `MSYS_NO_PATHCONV=1`. Loop com docker: ler a entrada por fd 3 (`read -u 3`), senão o docker consome o stdin.

## Concluído nesta sessão (commits, em ordem)
| Commit | O que entrou |
|---|---|
| 29fea74 | Boneco v3 (sem tremor, corpo curvo, rosto por mood/fala) + `prosody.py` (voz frase a frase, `Scene.mood`) |
| b28565e | Sons do boneco (passos, corrida, appear/fly/poof, boing, bubble, sparkle/land), canal próprio, `sfx.merge` |
| a7c275a / b15802a / 4b46989 | Boneco no vertical (explainer-v1) e no wide (documentary-v1), diretor comum `Guide.direct` |
| 451a0fa / 27bb758 | Fechamento sincronizado `Guide.finale` (vertical/wide); `studio study`; `look` cinema (`shared/look-cinema.css`) |
| 691f858 | cinema: título pertence à 1ª foto, fechamento escurece a imagem, speed 1.07 |
| eaf580c | `shots` (foto na palavra), `say` (ênfase grande com soco de câmera), `images find/fetch` em lote, `produce --preview` |
| 49c5092 | **Motor único de cenas:** cena `geo` (mapa dinâmico) como módulo em wide e vertical; `studio broll` (planejador) |

105 testes passando (`.\scripts\test.cmd`).

## Arquivos-chave
- **Boneco, diretor e fechamento:** `templates/hyperframes/shared/guide.js`:
  - `Guide`, `Guide.speech`, `Guide.direct` (regras por cena, say, shots, finale);
  - `Guide.finale`, `sounds()`.
- **Visual cinema:** `templates/hyperframes/shared/look-cinema.css`.
- **Templates:**
  - `templates/hyperframes/documentary-v1/index.html` (wide): shots/say/geoclip/finale/guide, placeholder `<!--__CLIPS__-->`;
  - `templates/hyperframes/explainer-v1/index.html` (vertical): guide/finale/geoclip;
  - `templates/hyperframes/map-v1/index.html`: `V.canvas`, `V.module`.
- **`src/studio/`:**
  - `brief.py`: `word_cue`, `shot_times`, `say_times`, `video_data` com guide/finale/look, `produce(preview)`;
  - `longform.py`: `pacing`, `_speech`, `_seg_idx`, `produce_wide(preview)`, `embed_geo` por segmento;
  - `mapform.py`: `fit_region`, `auto_region`, `geo_clip`, `embed_geo`, `speech_track`, `speech_data`, `finale_words`;
  - `prosody.py`, `sfx.py` (sons do boneco, merge, `guide_events`), `study.py`, `broll.py`, `images.py` (`find`/`fetch`);
  - `contracts.py`: `Shot`, `Say`, `Scene.say`/`mood`, `GuideBeat.sound`, `GeoStep.region`, `Visual.shots`, `Script.look`/`guide_sfx`.
- **Docs:**
  - `agent-skills/studio-ops/SKILL.md`: catálogo único de cenas, estilo padrão, abertura, edição, fluxo rápido; sincronizar com `scripts\sync-skills.cmd`;
  - `ARCHITECTURE.md` (ADR-044 a 050), `RELATORIO.md`.
- **Projetos:**
  - `projects/newton`: demo wide cinema, v3 com mapa Woolsthorpe→Cambridge; prévia em `previews/newton_previa_celular.mp4`;
  - `projects/ref-estilo`: vídeo "Cleópatra" do Tinocando, test-only, estudado;
  - `projects/ceu-azul` (vertical), `projects/imperio-romano` (wide cinema), `projects/boneco-teste` (stage).

## Decisões técnicas
- **Formato = proporção + zonas seguras + ritmo; cena = módulo.**
  - O mapa `geo` em wide/vertical vira clipe (`geo_clip`, cache, `CLIP_QUALITY` standard e 30 fps, compartilhado entre storyboard, prévia e final).
  - Entra como `<video class="geoclip">`; no storyboard é um PNG.
- **Fotos e ênfases:** cada foto corta 0,25 s antes da palavra `at`; o `say` `date` sai da mão do boneco (aparece +0,3 s).
- **Prévia:** draft a 15 fps (render 529 s → ~150–200 s num vídeo de 2min20).
- **Wide por segmento:** o boneco usa tempo absoluto (`offset`); o fechamento entra só no último segmento.
- **Referência medida** (`studio study`): 18 cortes/min, plano de 2,6 s, fala de 170 palavras/min (Kokoro `speed` 1.07 ≈ 177).

## Pendências conhecidas
- No mapa do Newton, a câmera não aproximou (`span_km` 140 ignorado, mostra a Inglaterra toda), e o rótulo de Cambridge e o cartão do Trinity entram tarde.
- O retrato do Halley ficou com zoom demais.
- Boneco pequeno no 16:9; o usuário quer o boneco como PRINCIPAL: andar mais pela tela e ter profundidade.
- Legenda do wide sem `script_spelling`.

## Etapa atual / onde paramos (atualizado após o /compact)
O usuário aprovou a lista de blocos e pediu **20–30 cenários animáveis**, sem gerar vídeos agora.

Feito nesta etapa:
- **Blocos HyperFrames:** 39 blocos baixados com `hyperframes add` e vendorizados em `templates/hyperframes/blocks/`
  (+ `hyperframes.lock.json`).
  - WebGL sem GPU funciona por software: galáxia ~2,4 s/s; orbe ~7,7 s/s (lento).
  - Os blocos ainda carregam GSAP/three/lottie de CDN. Vendorizar essas libs antes de usá-los direto nos templates.
- **Cena `set` (cenários desenhados):**
  - motor: `shared/sets/sets.js` (camadas fundo/meio/frente com parallax, câmera viva também no boneco, kit de desenho,
    `draw`/`write`/`pop`, `frame(t)`, `shake`, `flash`);
  - 30 cenários em `sets-natureza.js`, `sets-ciencia.js`, `sets-historia.js` e `sets-sociedade.js`;
  - catálogo em `shared/sets/catalog.json`: spots, ações, reações, sons, palavras.
- **Diretor:** `Guide.direct` com regras de `set`:
  - anda até o ponto; vai ao `spot` exigido antes da ação;
  - reage; volta ao canto ao sair.
- **Caminhada em profundidade:** o y conta como distância, e as pernas andam indo ao fundo.
- **Python e CLI:**
  - `src/studio/sets.py`: check, `event_times`, `scene_set`, `sfx_events`, `suggest`, `listing`, `gallery`;
  - contratos `SetScene`/`SetEvent`, `GuideBeat.spot`;
  - sons novos: thunder, rumble, applause, zap, chime;
  - `pacing` conta as ações; `broll` sugere cenários;
  - CLI `studio sets [gallery --names --vertical]`.
- **Docs e testes:** skill (seção "Cenários desenhados — o diretor de cena" + tabela dos 30); ADR-051;
  `tests/test_sets.py`.

## Retomada registrada na etapa do Newton
1. Galeria conferida: os 30 no wide e 8 no vertical (ponte, pirâmide, placas, luminária, tribuna, z-order
   do vertical corrigidos).
2. Usuário decidiu: **só cartoon** (sem versão 3D).
3. Newton com cenários, só roteiro e storyboard, sem render de vídeo, a pedido. Backup em `plan/script.antes-sets.json`.
   - `maca` virou macieira (balança, a maçã cai, ideia) e a 2ª metade virou a cena `lua` (canhão + orrery);
   - `leis` virou quadro-negro: 2× escrever, fórmula da gravidade, sublinhar;
   - `rivais` virou detetive: cartões Hooke e Leibniz, fio, carimbo EMPATE.

   Narração refeita; storyboard sem problemas de layout; ritmo de 22,8 visuais/min (antes 19,7).
   Prévia gerada a pedido (`previews/newton_previa_celular.mp4`, QC ok, render 345 s) e enviada; aguardando a opinião
   do usuário.
4. Feedback da prévia (o vídeo NÃO deve ser reeditado; vale para os próximos):
   - legenda coberta pelo cenário: corrigido, a legenda agora fica acima;
   - mapa sem sincronia com a fala: rota guiada pelas palavras e checador `studio sync` (ADR-052).

   O `sync` do Newton aponta: abertura 12–15 s sem visual, infancia com 2 frases fora do mapa e "Hooke" não
   reconhecido na fala.
5. Depois, com o ok do usuário:
   - usar `set` no Newton (cena `maca` com macieira e `leis` com quadro-negro);
   - vendorizar three/lottie;
   - adotar blocos de transição e texto nos templates.

## Histórico da etapa anterior (antes do /compact)

O usuário criticou que o B-roll é pouco criativo. Ele quer:
- cenários desenhados que interajam com a narração e com o boneco: maçã caindo da árvore na cabeça do boneco; planetas e sistema solar renderizados;
- o boneco andando pela tela, com profundidade;
- transições e animações mais profissionais.

Ele aprovou baixar blocos do HyperFrames (grátis, sem cadastro, via `hyperframes add`) **desde que eu liste antes**. Já listei; **aguardando a resposta** à pergunta "aprova baixar esta lista e começar os cenários desenhados?".

Lista proposta (busca feita offline com `hyperframes catalog`, 448 itens):
- **Cenários/B-roll:** `spiral-galaxy`, `starfield`, `cosmic-orb`, `world-map`, `whiteboard-ink`, `svg-stroke-trace`, `paper-collage-reveal`, `torn-paper-rip`, `ink-bleed-reveal`, `freeze-frame-dressing`, `snow`, `falling-lines`, `lottie-character-walk`.
- **Transições:** `cinematic-zoom`, `zoom-through-transition`, `parallax-zoom`, `light-leak`, `organic-light-leak-overlay`, `ridged-burn`, `transitions-blur`, `transitions-radial`.
- **Câmera:** `camera-dolly-zoom`, `push-in`, `camera-rig-depth-stack`, `caption-parallax-layers`.
- **Texto:** `focus-blur-resolve`, `soft-blur-in`, `kinetic-center-build`, `caption-kinetic-slam`, `text-shimmer`, `marker-highlight`, `hw-arrow`, `hw-box-label`, `yt-feather-highlight`.
- **Dados/efeitos:** `bar-chart-race`, `chart-story`, `decline-chart`, `grain-overlay`, `lens-flare`, `confetti`, `curtain-reveal`.
- **Ressalva:** vários são shaders WebGPU/WebGL; nosso render não tem GPU (`--no-browser-gpu`). Testar 1–2 antes de adotar e descartar os que falharem.

Como rodar o catálogo: `docker compose run --rm -T --entrypoint hyperframes studio catalog --query "..." --json` (com `MSYS_NO_PATHCONV=1` no Bash). A pasta `.claude` NÃO está montada no container, então usar o binário `hyperframes` da imagem, não `plugin-cli.mjs`. O `add` precisa de rede e grava em `compositions/` do projeto onde roda (ver `references/install-locations.md` da skill hyperframes-registry). Plano: instalar num diretório de trabalho e vendorizar em `templates/hyperframes/blocks/`.

## Plano proposto (a fazer após o ok)
1. Instalar os blocos aprovados (`hyperframes add`), vendorizar em `templates/hyperframes/blocks/` e testar render sem GPU (descartar os que falharem). Registrar versões e origem no ARCHITECTURE.
2. **Nova cena `set` (cenários desenhados em camadas onde o boneco atua):**
   - cenários: macieira, sistema solar, quadro-negro/laboratório, biblioteca, campo de batalha, navio, cidade antiga, palco;
   - objetos com ações (`events: [{at, do}]`: cair, orbitar, abrir, disparar, escrever);
   - boneco dentro do cenário: anda, vai ao fundo (escala menor) e volta à frente, reage; câmera com parallax.

   Começar pela macieira (a maçã cai na cabeça → susto → lâmpada) e pelo sistema solar; testar no Newton (cena `maca` e `virada`/`leis`).
3. `studio broll` passa a sugerir cenários `set` por palavra-chave.
4. Skill "diretor de cena" (o que acontece no mundo, o que o boneco faz, com qual objeto); 1 cenário encenado a cada ~30 s.
5. Adotar blocos de transição, texto e câmera nos templates (módulos do motor).
6. Depois: matemática como módulo; dicionário de pronúncia; publicação.

## Retomada registrada antes dos cenários
Esperar a resposta do usuário à lista de blocos. Se aprovar:
1. testar 2 blocos (um shader, por exemplo `cinematic-zoom` ou `cosmic-orb`, e um CSS/SVG, por exemplo `whiteboard-ink`) com `hyperframes add` num diretório de trabalho em `/scratch`, renderizando sem GPU;
2. em seguida, instalar o resto e iniciar a cena `set` (macieira + sistema solar).
