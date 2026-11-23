# Checkpoint — 2026-11-23 (2º /compact)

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
  - enviar vídeos com SendUserFile em cópia 720p/1280p (`previews/*_celular.mp4`);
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
- `say`/`shots` só existem no wide; o vertical ainda não tem.
- Cena geo no vertical não foi testada.
- Boneco pequeno no 16:9; o usuário quer o boneco como PRINCIPAL: andar mais pela tela e ter profundidade.
- `layout_check` (sobreposição) existe só no map.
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

## Próximo passo exato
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

## Próximo passo exato depois do /compact
Esperar a resposta do usuário à lista de blocos. Se aprovar:
1. testar 2 blocos (um shader, por exemplo `cinematic-zoom` ou `cosmic-orb`, e um CSS/SVG, por exemplo `whiteboard-ink`) com `hyperframes add` num diretório de trabalho em `/scratch`, renderizando sem GPU;
2. em seguida, instalar o resto e iniciar a cena `set` (macieira + sistema solar).
