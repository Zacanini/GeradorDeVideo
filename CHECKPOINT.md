# Checkpoint — 2026-11-23 (antes do /compact)

## Objetivo
Estúdio local de vídeo (D:\GeradorDeVideo, CLI `.\studio`, Docker, PowerShell). Fase atual: formato **map**
(short vertical "câmera sobre mapa de satélite") e o **boneco palito apresentador**, que será o narrador de todos
os vídeos feitos do zero.

## Regras a preservar
- AGENTS.md, em especial:
  - nunca alterar `source/`;
  - tempos em ms inteiros;
  - cache por hash;
  - pedir aprovação para downloads pesados, APIs pagas, rede fora do setup, apagar arquivos e publicar;
  - não passar strings do usuário para o shell.
- Commits pequenos, em português, sem mídia, terminando com `Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>`.
- Responder em PT-BR. O usuário acompanha pelo celular (Remote Control):
  - enviar vídeos com SendUserFile em cópia 720p (`previews/*_celular.mp4`);
  - terminar a mensagem com uma pergunta e as opções.
- Sem ressalvas de direitos autorais (memória `feedback-no-copyright-moralizing`).
- Onde o boneco entra (memória `project-guide-presenter`):
  - **entra** em todo vídeo do zero (vertical, wide, map, stage e vídeos do zero sobre um filme);
  - **não entra** em cortes de filme ou vídeo longo nem no short-polish. Uma versão "com boneco" desses é um vídeo do zero à parte.
- Kokoro é o único motor de voz:
  - Chatterbox e Qwen foram removidos, com pesos apagados e imagem reconstruída;
  - treinar o Kokoro não é viável aqui (sem código de treino, sem GPU).
- Revisar **antes do render**: o `storyboard` devolve `layout_problems`. Corrigir até ficar vazio e só depois rodar o `produce`.

## Concluído (commits)
| Commit | O que entrou |
|---|---|
| cf2a08e | Formato map v1 + `studio geo pull` (NASA Blue Marble 500 m/px + Natural Earth em `/models/geo`); Chatterbox removido |
| 97034c2 | v2: legendas word-highlight com a grafia do roteiro, câmera viva, batalhas, data, sfx (`pop`), globo inteiro (8 blocos) |
| 78dde8d | v3: tokens temáticos na rota (`troops`, `elephants`…), `weather`, 1º boneco; Qwen removido; produce com 6 workers |
| 253ae17 | Diretor do boneco por eventos; tropas param antes do destino |
| a187fb5 | Fechamento sincronizado com a última frase (sem tempo extra); boneco fino; `layout_check` (storyboard + QC `layout_ok`); cartão escolhe entre 18 posições; rótulo do destino do lado oposto à chegada |
| f4987b0 | guide.js v2 (IK nas pernas, poses com mistura, gestos abertos, caminhada, props, show, símbolos); `Scene.guide` (ações por palavra); formato **stage** (stage-v1) |

**Músicas:** 12 trilhas de Kevin MacLeod (CC BY 4.0) em `library/music`, cada uma com `.license.json`, todas completas e verificadas.

## Validações feitas
- 96 testes passando (`.\scripts\test.cmd`).
- **anibal-alpes** (map), 67,5 s:
  - QC ok, `layout_problems: []`, render ~215–230 s;
  - versão v5 enviada; o usuário aprovou o final ("ficou excelente").
- **boneco-teste** (stage), 44 s:
  - 14 ações, render 62 s, enviado;
  - usuário: "estão boas, quase perfeitas".

## Etapa atual / onde paramos
- Boneco v3 + prosódia (ADR-044), sons do boneco (ADR-045) e boneco no vertical/wide (ADR-046) feitos.
- Fechamento sincronizado no vertical/wide (ADR-047) e estilo de referência estudado + look cinema (ADR-048) feitos.
- Próximo: vídeo-demonstração completo no estilo (roteiro novo com 15+ visuais/min); `layout_check` no vertical/wide; template de matemática.
- O usuário aprovou as animações do boneco.
- Próximo passo combinado: **levar o boneco aos formatos do zero vertical (explainer-v1) e wide (documentary-v1)**.

## Falta fazer
1. Boneco em `explainer-v1` e `documentary-v1`:
   - carregar `shared/guide.js` e passar `mouth`, `words` e `beats` de `Scene.guide`;
   - diretor automático: título com pergunta → `think`; `stat` → `show` do número; `image` → `point`; final → `cheer`/`wave`;
   - definir posição e escala sem colidir com legenda e texto;
   - estender a checagem de layout.
2. Fechamento sincronizado e `layout_check` também em vertical e wide (hoje só no map).
3. Matemática: template "câmera sobre números" (reta numérica, plano, fórmulas saindo da mão do boneco).
4. Pendências menores:
   - o storyboard do stage mostra a caminhada só em quadros parados;
   - otimizar o render (8 workers? qualidade draft para prévia);
   - dicionário de pronúncia e mistura de vozes do Kokoro;
   - vídeo do zero sobre Turing/Enigma usando cenas de "O Jogo da Imitação" (precisa de uma cena de "trecho de vídeo" no template).

## Arquivos principais
- **Geo e mapa base:** `src/studio/geo.py` (pull, shapefile mínimo, mapa base, `outline` com união por raster, `GROUPS["mediterraneo"]`).
- **Formato map:** `src/studio/mapform.py`:
  - `check`, `tall_region`, `basemap` (cache em `/scratch`), `map_data`;
  - `script_spelling`, `finale_words`, `mouth_envelope`;
  - `LAYOUT_JS` / `layout_check`, `storyboard_map`, `sfx_events`;
  - `produce_map` (trilha sobe no fechamento).
- **Formato stage:** `src/studio/stageform.py` (`resolve_beats`, `stage_data`, `storyboard_stage`, `produce_stage`).
- **Templates:** `templates/hyperframes/map-v1/index.html`, `templates/hyperframes/stage-v1/index.html`,
  `templates/hyperframes/shared/guide.js` (copiado para cada composição por `render.prepare_composition`).
- **Contratos:** `src/studio/contracts.py`:
  - novos modelos `Place`, `GeoStep`, `GuideBeat`, `GuideAct`;
  - novos campos `Scene.guide`, `Script.region/places/vehicle/guide/outro`;
  - formatos `map` e `stage`.
- **Outros módulos alterados:**
  - `src/studio/brief.py`: despacho dos formatos map e stage, `TAIL_MS`;
  - `src/studio/sfx.py`: som `pop`;
  - `src/studio/finish.py`: `music_graph(swell_at)`;
  - `src/studio/draft.py`: passa `music_swell_at`;
  - `src/studio/voices.py`: só Kokoro;
  - `src/studio/cli.py`: `geo pull`; produce com `--workers 6`.
- **Docker, docs e testes:**
  - `docker/studio/Dockerfile` sem venvs de TTS;
  - `ARCHITECTURE.md` (ADR-042 map, ADR-043 apresentador, versões NASA e Natural Earth);
  - `agent-skills/studio-ops/SKILL.md` (seções "Apresentador" e "Formato mapa"; sincronizar com `scripts\sync-skills.cmd`);
  - `tests/test_mapform.py`.
- **Projetos:**
  - `projects/anibal-alpes` (map; script com tokens, weather, guide, outro, música heroic-age);
  - `projects/boneco-teste` (stage);
  - `projects/ref-mapa-short` (referência do estilo: short do Odisseu, test-only);
  - `projects/jogo-imitacao` (5 cortes prontos).

## Decisões técnicas
- **Templates sem estado:** `render(t)` puro, tudo em função do tempo. Isso permite render paralelo e checar o layout em qualquer instante (`window.__layout(t)`).
- **Mapa:**
  - projeção equirretangular com paralelo padrão no centro;
  - região esticada para 9:16;
  - mar pintado pela máscara de terra do Natural Earth;
  - camada de imagem low e full conforme o zoom.
- **Boneco:**
  - pés na página = `home {x, y, s}`;
  - ações por `beats`, voltando a `talk` depois do `hold`;
  - boca pelo RMS da narração a 30 fps.
- **Fechamento:** a última frase da narração vai para o centro durante a própria fala; a trilha sobe +7 dB a partir dela.

## Próximo passo exato depois do /compact
Começar o item 1 de "Falta fazer":
1. Ler `templates/hyperframes/explainer-v1/index.html` e `brief.video_data`.
2. Plugar `guide.js` com diretor automático e `Scene.guide`.
3. Testar com um roteiro vertical curto do zero: storyboard → `layout_problems` vazio → produce.
4. Enviar a cópia 720p e fazer o commit.
