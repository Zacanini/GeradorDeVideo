---
name: studio-ops
description: Opera a CLI `studio` do video-studio (Docker) para criar projetos, ingerir vídeos, transcrever em PT-BR, renderizar com HyperFrames e consultar status/cache. Use sempre que precisar processar mídia neste repositório, checar o ambiente (doctor) ou retomar um projeto existente.
---

# studio-ops — como operar o estúdio

Toda execução mecânica passa pela CLI `studio`, que roda num container efêmero.
Na raiz do repositório (Windows/PowerShell): `.\studio <comando>`. Saída: JSON compacto.

## Comandos

| Comando | O que faz | Custo |
|---|---|---|
| `.\studio doctor` | Verifica FFmpeg, Chromium, HyperFrames, Whisper, RAM, disco | segundos |
| `.\studio new <slug> --source inbox/<arquivo> --rights confirmed\|test-only` | Cria `projects/<slug>/`, copia o original para `source/` (somente leitura) | cópia do arquivo |
| `.\studio fetch <url> <slug> --rights confirmed\|test-only [--max-height 2160] [--mode short-polish]` | Baixa o vídeo da URL (YouTube etc.) na maior resolução e cria o projeto; origem vai para `job.json` | rede: ~1–5 min; só com URL dada pelo usuário |
| `.\studio study <slug>` | Estuda o estilo de um vídeo de referência (baixe com `fetch --rights test-only`; transcreva antes para ter a fala): cortes/min, duração dos planos, paleta, ritmo da fala; grades de quadros em `previews/study_NN.png` | ~10 min para 20 min de vídeo (decodificação) |
| `.\studio sets` / `sets gallery [--names a,b]` | Catálogo dos cenários desenhados (ações, pontos do boneco) / renderiza a galeria de conferência (`library/sets-gallery/galeria.mp4` + `galeria.png`) | instantâneo / ~10 min os 30 |
| `.\studio sync <slug>` | Sincronia fala × visual: frase por frase o que entra na tela, alertas de repetição, rotas e gatilhos → `plan/sync.md`; também sai no storyboard | segundos |
| `.\studio direcao <slug> [--plano caminho.json]` | Valida `plan/direction.json` contra o roteiro: cenas, receitas, ms inteiros, âncoras e lacunas declaradas. Somente leitura; não aprova imagem/áudio nem altera fila | segundos |
| `.\studio broll <slug>` | Planejador de B-roll: lugares (com lat/lon, propõe mapa `geo`), datas, números e pessoas da narração → `plan/broll.json` + pendências por cena | segundos |
| `.\studio ingest <slug>` | probe, hash, áudio 16 kHz, loudness EBU R128, proxy ≤540p | ~5 min por 30 min de vídeo (só na 1ª vez) |
| `.\studio transcribe <slug>` | Vídeo inteiro com large-v3-turbo (análise) → `analysis/transcript.*` | ~1× tempo real (30 min ≈ 32 min) |
| `.\studio transcribe <slug> --start 5:00 --end 7:00 [--model large-v3]` | Trecho → `analysis/bench/`. Use large-v3 para legenda final de um corte | large-v3 ≈ 5× tempo real |
| `.\studio bench-compare <slug> --reference large-v3_` | Compara transcrições de trechos (concordância, tempo, RAM) | instantâneo |
| `.\studio candidates <slug>` | Janelas 25–60 s com score explicável → `analysis/candidates.md` | segundos |
| `.\studio captions <slug> [--clip id]` | Legenda large-v3 só nos clips do `plan/edit_plan.json` | ~5× a duração dos clips (reaproveita se só mover o corte) |
| `.\studio draft <slug> [--clip id] [--quality draft]` | Enquadra 9:16 (FFmpeg), compõe legenda/título (HyperFrames), QC + folha de contato | ~3,5 min por clip de 45 s |
| `.\studio framing <slug> [--clip id] [--force]` | Com `"framing": "face-auto"` no plano: decide por cena rosto (recorte) × blur-fill → `plan/clips/<id>/framing.json` | ~5 s por clip |
| `.\studio polish <slug>` | short-polish: cria o plano (vídeo todo), legenda large-v3 e calcula `remove` (pausas, vícios, repetições) | ~5× a duração do vídeo (1ª vez) |
| `.\studio brief <slug> --title "..." --canal <canal>` | Projeto de vídeo do zero (roteiro em `plan/script.json`, com `"channel"`) | instantâneo |
| `.\studio canais [list\|show <canal>\|suggest "tema"]` | Universo Palito: canais, persona (ficha + bíblia), canal sugerido para um tema | instantâneo |
| `.\studio canais check <slug>` / `caderno <canal>` | Conferência do roteiro contra a persona; episódios já feitos no canal | instantâneo |
| `.\studio canais avatar` | Fotos de perfil em `universo-palito/marca/`: os 5 Palitos juntos (canal único em todas as redes) e uma por Palito (capa de série) | ~15 s |
| `.\studio canais banner` | Capa do canal no YouTube (2560x1440, faixa do celular conferida) em `universo-palito/marca/` | ~10 s |
| `.\galeria` (ou atalho "Galeria Palito") | Galeria local no navegador (Python do Windows, sem Docker): prévias, finais, capas, textos; marca onde foi publicado em `universo-palito/publicacoes.csv`. Ao mudar `scripts/galeria.py`, reinicie a galeria aberta | instantâneo |
| `.\studio pacote <slug> [--so capa\|textos]` | Capa e textos de publicação (Shorts, Reels, TikTok); no vídeo longo (wide), também a miniatura 16:9 `output/miniatura.jpg` e os capítulos na descrição do YouTube. Registra no caderno. Não posta | ~10 s |
| `.\studio storyboard <slug>` | Um quadro por cena → `previews/storyboard.png` | ~3 s por cena |
| `.\studio narrate <slug>` | Narração Kokoro pt-br por cena + tempos das palavras (Whisper) | ~2 s por cena + ~1× a duração |
| `.\studio produce <slug>` | Mixa, anima as cenas (explainer-v1), renderiza, QC e créditos | ~2× a duração |
| `.\studio produce <slug> --preview` | Prévia (vertical, wide e mapa) em draft a 15 fps → `previews/<slug>_previa.mp4` e `qc_preview.json` | varia com o roteiro |
| `.\studio fila add <slug> [--etapas ...]` | Enfileira a parte mecânica de um vídeo (padrão: `narrate,storyboard,preview,leve`; depois do ok: `final,pacote,leve`) | instantâneo |
| `.\studio fila run [--esperar 300]` | Trabalhador da fila: um vídeo por vez, para no primeiro problema; rode em segundo plano | o tempo dos vídeos |
| `.\studio revisar <slug> [--final]` | Setor de qualidade: relatório curto (técnico, voz × roteiro, sincronia, mapa fora de hora, boneco × clima, capricho, engajamento) + `previews/revisao.png` | ~10 s |
| `.\studio fila status` / `cancel <id>` | Estado dos trabalhos (ok, revisar, erro) com o resumo de cada etapa | instantâneo |
| `.\studio geo pull [--tiles B1,C1]` | Mapa de satélite NASA (500 m/px, blocos de 90°) + Natural Earth em `/models/geo` | rede: ~400 MB (já baixado: globo inteiro) |
| `.\studio compare <slug> [--clip id]` | Vídeo antes/depois lado a lado → `output/<clip>_antes_depois.mp4` | ~10 s por clip |
| `.\studio transcript-derive <slug>` | Regenera txt/srt a partir do JSON (sem modelo) | segundos |
| `.\studio models list` / `models pull <nome>` | Modelos locais / download (rede: **pedir aprovação**) | GBs |
| `.\studio status <slug>` | Etapas concluídas, tempos, RAM | instantâneo |
| `.\studio render-smoke` | Render de teste 10 s 1080×1920 + validação | ~40 s |
| `.\studio schemas` | Exporta JSON Schemas para `contracts/` | instantâneo |
| `.\studio motion list` | Seis receitas executáveis e ações/parâmetros do catálogo | instantâneo |
| `.\studio repertorio [--receita ...] [--consulta ...] [--id set:pendulo]` | Consulta editorial ao mesmo catálogo de cenários antigos e novos; ficha/limites/exemplo | instantâneo |
| `.\studio motion demo --format vertical --render` | Galeria técnica 42 s, isolada; também `wide`; sem nova voz | medir no manifesto, cache por conteúdo |
| `.\studio motion compare --render` | Trecho Encontro das Águas, mesma voz, componentes antes/depois | medir no manifesto; não altera o final |

Todas as etapas têm cache por hash (entradas + parâmetros + versões). Repetir um comando sem mudanças
é instantâneo; use `--force` só quando quiser refazer de propósito.

## Fluxo long-to-shorts

1. Coloque o vídeo em `inbox/` (pasta ignorada pelo git) **ou**, se o usuário passar uma URL, use
   `.\studio fetch <url> <slug> --rights ...` (pula o passo 2). `--rights confirmed` para conteúdo que o usuário vai usar/publicar; `test-only` para testes.
2. `.\studio new <slug> --source inbox/<arquivo> --rights <...>` — `confirmed` ou `test-only`, conforme o usuário indicar.
3. `.\studio ingest <slug>`
4. `.\studio transcribe <slug>` (para 30 min, rode em background e acompanhe `projects/<slug>/logs/transcribe.log`).
5. `.\studio candidates <slug>` e leia `analysis/candidates.md` (ordenado por nota; 50 = média do próprio
   vídeo, com energia vocal, ritmo e ganchos relativos). É um pré-filtro: confirme lendo os trechos em
   **`analysis/transcript.txt`** (compacto, `[mm:ss] texto`) antes de decidir. Nunca o `transcript.json`.
6. Escreva `plan/edit_plan.json` (schema em `contracts/edit_plan.schema.json`): 3 clips variados, cada um
   autônomo, com `title`, `rationale` e `context_risk`. Evite trechos de propaganda e com fala sobreposta.
   Para achar o ponto exato de corte, consulte as palavras com `start_ms` no `transcript.json` só na janela
   necessária, e prefira cortar onde há ≥ 300 ms de silêncio.
7. `.\studio captions <slug>` → confira `first_words`/`last_words` na saída: se o corte pega fala de fora,
   ajuste `source_in_ms`/`source_out_ms` e rode de novo (reaproveita a transcrição).
8. `.\studio draft <slug>` → leia `qc.json` e olhe `output/<clip>_contact.png` (5 quadros) antes de
   apresentar ao usuário. Saídas: `output/<clip>.mp4` + `.srt`.
9. Apresente os cortes ao usuário para revisão humana. Nunca publique.

## Fluxo short-polish (vídeo curto cru → editado)

1. `.\studio new <slug> --source inbox/<arquivo> --mode short-polish --rights ...` (ou `fetch ... --mode short-polish`).
2. `.\studio ingest <slug>` → `.\studio polish <slug>`: confira `by_reason`, `before_s`/`after_s` e as palavras
   cortadas. O plano já vem com `face-auto`, `karaoke` e `zoom: auto`.
3. Edite `title` (curto, com `*destaque*`) e, se algum corte estiver errado, apague o item de `remove`.
4. `.\studio draft <slug>` → leia `qc.json` (`layout.safe_zones`, `layout.face`, `finish`) e o contact sheet.
5. `.\studio compare <slug>` para mostrar o antes/depois ao usuário.

## Fluxo brief-to-video (vídeo do zero, Fase 3)

Em todo vídeo do zero (short ou longo), use `agent-skills/engajamento-shorts/SKILL.md`: embalagem no brief
(`--cartao`, `--pergunta` → `retention`) e papéis de retenção nas cenas (`roles`, `cue`, `stamp`;
`retention.checklist`). No vertical, um item de `say` com `style: "cta"` insere o cartão na palavra `at`, durante o vídeo ou no encerramento.

1. `.\studio brief <slug> --title "..." --canal <canal> [--cartao "L1|L2" --pergunta "..."]` cria o projeto (sem vídeo de origem). O canal define a
   persona do boneco e os padrões de voz, ritmo, look e trilha (skill `universo-palito`).
2. Pesquise o tema e anote fontes rastreáveis (título, editora, URL, data de acesso). Fato sem fonte não entra.
3. Escreva `plan/script.json` (schema `contracts/script.schema.json`): 6–12 cenas de 4–12 s, cada uma com
   `narration` (frases curtas, números por extenso), `visual` (`title`, `kinetic`, `bullets`, `stat`, `quote`,
   `image`, `compare`; `*palavra*` = destaque) e `sources`. Para `bullets`/`compare`, cada item deve repetir
   uma palavra (≥ 4 letras) que a narração fala, assim o item aparece no instante em que é dito.
4. `.\studio storyboard <slug>` → olhe `previews/storyboard.png` e ajuste antes de narrar (barato).
5. `.\studio narrate <slug>` (Kokoro pt-br; voz `pf_dora`, `pm_alex` ou `pm_santa`; cache por cena).
   A voz é falada frase a frase (`src/studio/prosody.py`): pergunta um pouco mais lenta, exclamação mais viva,
   frase curta de impacto mais pausada, pausas medidas (`.` < `?` < `...`), micro-variação de ritmo e a última frase
   do vídeo fecha devagar. Para escrever com emoção sem exagero:
   - pontue como se fala: `...` para suspense, `?` em perguntas reais, `!` raro (só no ápice), `—` para virada;
   - frases curtas nos momentos fortes ("Roma tremeu."), longas nos trechos de contexto;
   - marque `mood` na cena quando o tom mudar (ajusta velocidade e pausas: `sad`/`serious` mais lentos, `excited` mais rápido).
6. `.\studio produce <slug>` → `output/<slug>.mp4`, `.srt`, `creditos.txt`, `qc.json`, contact sheet.
   `facts_have_sources` falha se uma cena `stat`/`quote` não tiver fonte.

## Formato longo 16:9 (YouTube, 3–15 min)

Mesmo fluxo do brief-to-video, com `"format": "wide"` no `script.json` (template `documentary-v1`, 1920x1080).
- Estrutura: cenas de abertura → `{"kind": "chapter", "heading": "...", "text": "subtítulo"}` → cenas do capítulo →
  próximo `chapter`. Cartão de capítulo pode ter `"narration": ""` e `"hold_ms": 1500` (~2,7 s).
  Um 10 min tem ~6–8 capítulos e 80–120 cenas; varie os tipos e use imagem a cada 2–3 cenas.
- Tipos extras: `timeline` (`items` + `dates`, até 6), `chart` (`items` + `values`, barras), `map` (`file` + `points`
  com `x`/`y` em 0–1, ou `lat`/`lon` + `bbox` se o mapa for equirretangular; `route: true` liga os pontos),
  `image` com `layout` `full` (tela cheia, Ken Burns; `heading` vira tarja e `text` a linha abaixo) ou `card`
  (imagem + texto ao lado), `motion` (`in`/`out`/`left`/`right`/`up`/`down`) e `focus` `[x, y]`.
  Em `timeline`, `chart` e `map` cada item/ponto deve ser falado na narração (aparece no instante dito).
- Imagens: `.\studio images search <slug> "<consulta em inglês>"` → olhe `previews/images_<consulta>.png`
  (numerada) e o JSON (licença, tamanho, data) → `.\studio images get <slug> "File:..." --name <nome>`.
  Aceita qualquer licença por padrão (`--free-only` restringe a domínio público/CC). Trechos de filmes, séries, lives e TV
  também podem ilustrar o vídeo: baixe com `fetch` e use como mídia do projeto.
  Use em `file`: `projects/<slug>/assets/media/<nome>.jpg`. O crédito na tela sai do `.license.json`.
  Para posicionar pontos num mapa, gere uma cópia com grade e olhe uma vez.
- `.\studio storyboard <slug> [--chapter N]` → `previews/storyboard_cNN.png` (c00 = abertura) e
  `layout_problems` (texto que sai do quadro ou invade a legenda): corrija antes de narrar.
- `.\studio produce <slug>` renderiza por capítulo com cache (mudou um capítulo, só ele é refeito) e gera também
  `output/capitulos.txt` (capítulos para a descrição do YouTube). Render ≈ 2× a duração na 1ª vez.
- Legenda recomendada: `"caption_style": "minimal"` (frase inteira embaixo) ou `"none"`.
- Visual: `"images": [...]` numa cena `image` full vira vários planos de ~3–4 s (ritmo; use 2–3 fotos por fala longa).
  Cenas de texto ganham foto escurecida de fundo automaticamente (`"backdrops": "auto"`); force com
  `"backdrop": "<arquivo>"` ou desligue com `"backdrop": "none"`. Efeitos sonoros: `"sfx": true`, `"sfx_db": -16`.
- Vozes: `.\studio voices test <slug> [--voices kokoro:pm_alex,kokoro:pf_dora]` gera amostras cegas em
  `previews/vozes/` (+ `gabarito.json` com tempo de geração). Só Kokoro (Chatterbox e Qwen foram testados e removidos).

## Motor único de cenas (qualquer cena em qualquer formato)

O formato (`vertical` 9:16, `wide` 16:9, `map`) define só proporção, zonas seguras e ritmo. As cenas são módulos:

| Cena | Para quê | vertical | wide | map |
|---|---|---|---|---|
| `geo` (mapa de satélite com câmera viva, rotas, tropas, clima, cartões) | todo lugar, viagem, guerra, fronteira | ✅ | ✅ | ✅ |
| `set` (cenário desenhado onde o boneco ATUA: maçã que cai, canhão, quadro-negro...) | cenas encenadas, humor, explicação | ✅ | ✅ | — |
| `image` com `shots` (foto na palavra) | pessoas, objetos, eventos | ✅ | ✅ | — |
| `say` (texto grande na palavra; data sai da mão do boneco) | datas, revelações, nomes | ✅ | ✅ | `date`/`tag` |
| `stat`, `bullets`, `compare`, `quote`, `title`, `kinetic` | números, listas, comparação | ✅ | ✅ | `counter` |
| `timeline`, `chart`, `chapter` | cronologia, dados, capítulos | — | ✅ | — |
| boneco (`guide`), fechamento sincronizado | o host | ✅ | ✅ | ✅ |

- Cena `geo` dentro de wide/vertical:
  - mesmo `geo` do formato map (`look`, `pins`, `route`, `token`, `card`, `card_at`, `weather`...);
  - os lugares vão em `places` do roteiro (lat/lon);
  - o recorte do mapa é automático pelos lugares citados (ou `geo.region`);
  - o storyboard captura um quadro direto do mapa. Prévia e final usam o clipe animado em cache; os efeitos vão para o áudio do vídeo;
  - `"token": "guide"` faz o boneco andar pela rota.
  - Use uma a cada 1–2 min em vídeos com lugares; 6–12 s cada.
- **Planejador de B-roll** (`.\studio broll <slug>`, rode depois do 1º rascunho do roteiro). Lê a narração e lista:
    - lugares com coordenadas, propondo rotas quando a fala descreve um deslocamento com lugares na mesma cena;
  - datas, que viram `say date`;
  - números, que viram `say`/`stat`;
  - pessoas e coisas, com a consulta pronta para `images find`.

  Grava `plan/broll.json`, com `places` prontos para colar no roteiro. Tudo o que vier em `pendentes` precisa de
  uma decisão: cobrir ou justificar por que não.

## Estilo padrão dos vídeos do zero: documentário narrado dinâmico

Estudado em `projects/ref-estilo` (documentário histórico de canal grande, 21 min; `.\studio study <slug>` refaz a
análise de qualquer referência: `analysis/style_study.json` + `previews/study_NN.png`). Vale para história,
política, geografia, curiosidades, ciência e matemática; muda só o `look`.

**Números da referência** (use como alvo):
- 18 cortes/min, plano mediano de 2,6 s (10% abaixo de 1 s, só 5% acima de 8 s), ritmo igual do início ao fim;
- 12 cortes nos primeiros 30 s;
- fala contínua de ~170 palavras/min, quase sem pausa longa: Kokoro `"speed": 1.07` (com a prosódia, dá ~170–175 palavras/min);
- frases de ~17 palavras (mediana), ~10 perguntas em 21 min, quase nenhuma exclamação.

**Roteiro (estrutura que segura a atenção):**
1. Abertura fria (0–60 s): comece no meio da ação com o contexto visual ("Este era o Império X quando Y morreu.").
   Monte a tensão em 4–6 frases curtas com causa e consequência e feche com a virada:
   "Mas a história muda para sempre quando…".
2. Ganchos em pergunta, 3 seguidas: "Mas por quê? O que X fez de tão impressionante? E se eu te falar que…?",
   depois "Como X…? E como Y…? Hoje, no <série>." (cartão com o nome da série).
3. Apresentação + tese em uma frase: "X foi, sem sombra de dúvidas, …". Depois, por que importa: o significado do
   nome, a ligação com a cultura pop (filmes, livros, séries) e "Mas o que você não sabe é que…".
4. Corpo em ordem cronológica, em capítulos, encadeado por conectivos de causa: "Isso porque", "E assim",
   "Enquanto isso, em…", "No entanto", "O problema é que", "Diante disso", "Mas assim que…".
   - Cada bloco termina com um gancho: "…um conflito que mudaria a história do Egito para sempre."
   - Enumere exigências e motivos: "Primeiro… Segundo… Terceiro…".
   - Uma pitada de humor seco a cada 1–2 min ("um nome chique para um governo de três homens. É coisa de romano.").
5. Fechamento: consequência histórica + legado em 2–3 frases. A ÚLTIMA frase é o fecho forte (vira o fechamento
   sincronizado na tela). Chamada curta no `outro`.
- Nunca deixe uma afirmação sem imagem: cada nome, lugar, data ou objeto falado ganha visual NA HORA em que é dito.

**Edição: a imagem casa com a palavra (o que mais pesa na qualidade)**
- `image` full com `shots`: cada foto entra na palavra que ela mostra. Exemplo:
  `{"shots": [{"file": ".../newton1689.jpg", "heading": "Isaac Newton"}, {"file": ".../orbita.png", "at": "Lua"},
  {"file": ".../prisma.jpg", "at": "luz"}]}`.
  - A 1ª foto abre a cena; as outras cortam ~0,25 s antes da palavra `at`, com whoosh.
  - Cada foto pode ter `heading` (palavra-chave enquanto ela está na tela) e `points` (nomes). No vertical a sequência troca dentro do quadro de foto; `points` usa frações desse quadro.
  - Regra: NENHUM substantivo concreto falado (pessoa, lugar, objeto, evento) fica sem a imagem dele. Foto
    "genérica bonita" não serve; se não houver imagem do que é dito, use `say` (texto grande) em vez de foto aleatória.
- `say` na cena: ênfase grande no centro, na palavra, com soco de câmera + clarão + impacto sonoro.
  - `date` (ano/número): ele SAI DA MÃO do boneco e vira o número gigante.
  - `big` (frase de impacto, 2–5 palavras, `*palavra*` em dourado): o boneco aponta.
  - `name` (nome em versais).
  - Use 1 a cada 6–10 s; na abertura, 2–3 nos primeiros 15 s.
- Ritmo: o storyboard do vertical e do wide devolve `pacing` (`visuals_per_min`, que conta fotos + ênfases; alvo 15–20) e
  `long_holds` (foto parada > 6,5 s). Corrija antes de renderizar.

**Abertura (os primeiros 20 s decidem o vídeo):**
- Primeira imagem = o lugar/tempo da história (mapa antigo, cidade), com um `say` `date` no ano.
- Até 20 s: 5+ fotos e 2–3 `say`.
- A pergunta-gancho em `say` `big` ("o maior *cientista* da história?").
- Uma imagem forte do protagonista quando ele é nomeado (`heading` com o nome).
- Trilha épica desde o 1º segundo:
  - `music` `heroic-age`, `crusade` ou `lord-of-the-land`, com `music_db` −16 a −18;
  - o ducking abaixa sozinho sob a voz, não precisa ficar em −22;
  - `sfx_db` −15.

**Boneco interagindo:** sem `guide`, ele já solta as datas, aponta as ênfases e as fotos novas e pensa nas perguntas.
Acrescente `guide` só para gestos ligados ao conteúdo: segurar o objeto citado (`prop`: "🍎"), soltar uma fórmula
(`show`), dar de ombros na piada, se assustar na reviravolta.

**Mais recursos:**
- Capítulos: `chapter` com título curto e forte ("Casos de família", "O segundo triunvirato").
- Mapas para todo deslocamento ou divisão de território (`map` com pontos, ou o formato `map`).
- Números com contexto: `stat` (o número sai da mão do boneco).
- Violência e morte: gravura P&B de domínio público em vez de imagem explícita.

**Fluxo rápido (meta: primeira prévia em ~15 min):**
0. Roteiro (rascunho) → `.\studio broll <slug>` → incorpore mapas, datas e fotos sugeridos.
1. Imagens em lote, num container só:
   - `.\studio images find <slug> --queries projects/<slug>/plan/queries.json` (lista de consultas);
   - depois `.\studio images fetch <slug> --picks projects/<slug>/plan/picks.json` (`[{name, query, n}]`).
2. `narrate` → `storyboard` → `sync`. Corrija `layout_problems`, `pacing`, `safe_zones` no vertical e os alertas de fala × visual.
3. `produce --preview` (vertical/wide, draft a 15 fps) → confira o QC e mostre a prévia ao usuário.
4. Só depois do ok: `produce` final.

**Identidade visual (`"look"`):**
- `cinema`: história, política, biografias, guerras, mitologia.
  - Serifa elegante, destaque em negrito dourado, cor quente/sépia, grão, riscos de película e vinheta pesada.
  - Capítulo "*capítulo N* / TÍTULO EM VERSAIS". Imagens: pinturas e gravuras clássicas, mapas antigos, estátuas.
- `classic`: ciência, matemática, tecnologia, curiosidades modernas.
  - Sans pesada, marca-texto amarelo, fundo azul. Mesmo ritmo e mesma estrutura de roteiro.

## Sincronia fala × visual (a lapidação — faça SEMPRE)

Use a skill local `revisao-visual` (`agent-skills/revisao-visual/SKILL.md`) para verificar o conteúdo dos quadros e sua correspondência com a fala.

Para documentais, distribua fotos de lugares, peças ou fontes históricas conforme a fala; use diagramas nas explicações e interações 2D nas ações. Confira a variedade também entre arquivos diferentes com a mesma forma. Nos mapas, faça rótulos, ligação, rota, câmera e efeitos aparecerem quando ajudam a entender a comparação ou deslocamento. Em efeitos com texto em movimento, confira o contraste no quadro em que atravessa o fundo mais claro e o mais escuro. Na biblioteca, a janela clara exige preenchimento escuro nas letras, com contorno claro para os trechos sobre a parede.

O espectador ouve uma frase e precisa VER aquela frase. Regra de ouro: **cada frase com ideia nova ganha um visual
novo no instante da palavra-chave**. Um visual "genérico" segurando várias frases de assuntos diferentes é erro, e
foi a crítica do usuário: o boneco andava no mapa enquanto se falava da mãe e dos relógios, e quando chegou a
Cambridge nada lembrava colégio.

### Roteiro em batidas (antes de escrever o JSON)
1. Quebre a narração em frases curtas. Cada frase é uma **batida**.
2. Para cada batida, escreva:
   - o assunto (quem, o quê, onde, quando, quanto);
   - a palavra-chave;
   - a ferramenta da tabela abaixo.
3. **Uma cena = um assunto.** Se a fala muda de assunto, divida a cena. Ex.: "a mãe casou de novo e o deixou com a
   avó" (foto ou `set`) | "construía relógios de sol e moinhos" (foto ou cenário) | "em 1661 entrou no Trinity
   College, em Cambridge" (mapa curto com a viagem + cartão do Trinity, ou `set` biblioteca).
4. **Mapa (`geo`) só para a frase que fala do lugar ou da viagem.** A rota começa e termina nas palavras dos lugares
   (automático; `route_at` força o início). Frases sem lugar vão para outra cena. O mapa fica curto: 4–8 s.
5. **Destino nomeado = elemento do destino na tela:** cartão (`card`), foto ou cenário. Universidade/escola → `set`
   biblioteca ou quadro-negro; batalha → campo-batalha; descoberta → laboratório ou macieira...
6. Rode `.\studio sync <slug>` depois do `narrate`; o storyboard também mostra os alertas em `sync`. Corrija TODOS
   antes da prévia:
   - **frase sem visual** → dê uma foto, ênfase, ação de cenário ou do boneco nessa frase;
   - **fala fora do mapa** → tire a frase da cena geo;
   - **palavra não encontrada** → use a palavra como o Whisper escreveu (veja `plan/sync.md`) ou uma vizinha;
   - **cena com muitas ideias** → divida a cena.
   - **imagem sustentada** → confira o tempo contínuo do arquivo; recorte ou zoom conta como continuidade, inclusive na cena seguinte.
   - **deslocamento sem rota**, **rota sem lugar citado**, **token incompatível** e **sentido da rota invertido** → confira partida, chegada e sentido. Represente o movimento falado com navio, tropas ou cavalaria quando a fonte sustentar.

### Qual ferramenta para cada tipo de frase (use sem medo; misture)
| A frase fala de… | Use | Exemplo |
|---|---|---|
| lugar, viagem, fronteira, guerra no mapa | `geo` curto (rota/alfinete/cartão) | "chegou a Cambridge" |
| pessoa com rosto conhecido | `shots` com `at` no nome + rótulo `points` | "Edmond Halley" |
| acontecimento físico, ação, piada visual | `set` com a ação no verbo | "a maçã caiu" → `cair` |
| conceito abstrato (ideia, energia, economia, justiça) | `set` (mente, átomo, bolsa, balança) | "uma bolha estourou" |
| data | `say` `date` (sai da mão do boneco) | "em 1665" |
| número | `stat` ou `say big` | "cem mil mortos" |
| lista, etapas | `bullets`/`timeline` ou `set` estrada-tempo/quadro-negro | "três leis" |
| comparação, dilema | `set` balança ou `compare` | "ouro ou penas" |
| emoção, tom (perda, ameaça, euforia) | `mood` + ação do boneco (`guide`) | "sozinho" → `sad` |
| pergunta ao público | boneco `think` + `say big` | "mas como?" |
| frase de impacto | `say big` (texto grande, soco de câmera) | "ela *cai*." |

Ritmo-alvo: algo novo na tela a cada 2–4 s; nenhum visual parado por mais de ~6 s. Não economize ferramentas: um
mesmo trecho pode ter foto + ênfase + ação do boneco.

## Cenários desenhados (cena `set`) — o diretor de cena

O boneco é o protagonista: em vez de só apontar para fotos, ele ENTRA num cenário desenhado e a história acontece com
ele (a maçã cai na cabeça dele, o canhão dispara e ele se abaixa, ele escreve a fórmula no quadro, anda pela estrada
do tempo até a placa de 1687). 30 cenários em `templates/hyperframes/shared/sets/` (catálogo em `catalog.json`,
desenho em `sets-*.js`), todos em wide e vertical.

```json
{"id": "maca", "narration": "Até que, num dia de 1666, uma maçã caiu bem na cabeça dele. E veio a ideia.",
 "visual": {"kind": "set", "set": {"name": "macieira",
   "events": [{"do": "balancar", "at": "dia"}, {"do": "cair", "at": "caiu"}, {"do": "ideia", "at": "ideia"}]}}}
```

- **Como funciona**: o mundo tem 3 camadas com parallax (fundo, meio, frente). A frente fica POR CIMA do boneco
  (sacos de areia, tribuna, mesa, arbustos), então ele passa atrás das coisas. A câmera aproxima devagar e treme nos
  impactos, e o boneco recebe a mesma câmera, porque está no cenário. Ele entra andando até o ponto inicial; quando
  uma ação exige outro ponto (`cair` → `sob` a árvore; `discurso` → `tribuna`), ele anda até lá antes, inclusive
  para o fundo, menor, com passos. Cada ação tem reação automática (susto, comemorar, apontar, se abaixar) e som do
  vídeo (boom, trovão, aplausos, giz...). No fim da cena ele volta ao canto, se a próxima não for cenário.
- **Campos**:
  - `set.events`: `{do, at, text?, spot?, offset_s?}`, um por palavra-chave, a cada 2–4 s;
  - `set.texts`: textos fixos (linhas iniciais do quadro, cartões do detetive, rótulos da balança);
  - `set.start`: ponto inicial do boneco;
  - `set.camera`: `auto` | `static` | `push` | `pull` | `pan-left` | `pan-right`.
  - `set.params`: ajustes do cenário (ciências: fórmulas em LaTeX, função do gráfico, ângulo, velocidade, equação
    química...). `studio sets` lista os parâmetros de cada um.
- **Ciências (matemática, física, química):** 16 cenários com simulação e fórmulas (KaTeX):
  - `formula`, `grafico`, `geometria`;
  - `queda-livre`, `lancamento`, `pendulo`, `plano-inclinado`, `colisao`, `ondas`, `circuito`, `optica`;
  - `tabela-periodica`, `atomo-bohr`, `molecula`, `reacao`, `estados`.

  Use a skill **`professor`** para roteirizar aulas e explicações (qual cena para cada frase, fórmulas, pronúncia).

  No `guide` da cena, `{"act": "...", "spot": "nome"}` faz o boneco andar até um ponto do cenário.
- **Quando usar**: 1 cenário a cada ~30–45 s no wide, alternando com fotos (`shots`), mapas (`geo`) e `say`. Nos
  verticais curtos, 1–2 por vídeo. É a melhor cena para o momento-chave da história (a descoberta, a batalha, a
  crise), para conceitos abstratos (átomo, mente, bolsa, balança) e para piadas visuais. Dure 6–14 s, com 2–4
  ações. `studio broll` sugere cenários pelas palavras da fala.
- **Diretor de cena** (pense assim ao roteirizar):
  1. O que ACONTECE no mundo nesta fala? Escolha o cenário e as ações.
  2. Em qual palavra? Ponha o `at`.
  3. O boneco está onde a ação acontece? Ponha o `spot` se precisar.
  4. Como ele reage? Já é automático; acrescente `guide` só para gestos extras: segurar objeto, `think`, `show`.

  Escreva a narração para o cenário: frases curtas com o verbo da ação ("caiu", "disparou", "escreveu", "despencou").
- Conferir: `.\studio sets` (lista tudo), `.\studio sets gallery --names macieira,bolsa` (vídeo de conferência + folha).

| Cenário | Temas | Ações (`do`) | Pontos do boneco |
|---|---|---|---|
| `macieira` | ciência, Newton, gravidade | `cair`, `balancar`, `ideia`, `por-do-sol` | frente, sob, longe |
| `sistema-solar` | astronomia, espaço, planetas | `orbitar`, `destacar`, `gravidade`, `cometa` | lua, longe |
| `quadro-negro` | matemática, explicação, escola | `escrever`, `formula`, `sublinhar`, `apagar` | quadro, frente, mesa |
| `laboratorio` | química, ciência, invenção | `borbulhar`, `explodir`, `faisca`, `descoberta` | bancada, fundo |
| `biblioteca` | história, filosofia, conhecimento | `abrir-livro`, `livro-cai`, `pilha` | mesa, estante |
| `aldeia-rio` | ilustração de lavoura, pesca e moradia | `cultivar`, `pescar`, `habitar` | margem, lavoura, rio, aldeia |
| `campo-batalha` | guerra, história militar, conflito | `disparar`, `avancar`, `bandeira` | trincheira, colina |
| `navio-mar` | navegação, descobrimentos, viagem | `zarpar`, `tempestade`, `terra-a-vista` | cais, ponta |
| `cidade-antiga` | Roma, Grécia, impérios | `ruir`, `fogo`, `multidao`, `faixa` | praca, escadaria |
| `palco` | revelação, ranking, entretenimento | `abrir-cortina`, `holofote`, `aplausos` | centro, lado |
| `piramides` | Egito, antiguidade, faraós | `construir`, `tempestade-areia`, `por-do-sol`, `hieroglifos` | duna, base |
| `castelo` | Idade Média, reis, feudalismo | `ponte`, `catapulta`, `estandarte`, `coroa` | estrada, portao |
| `foguete` | espaço, corrida espacial, tecnologia | `contagem`, `lancar` | pista, torre |
| `planeta-terra` | geografia, clima, globalização | `girar`, `noite`, `satelite`, `aquecer` | lua |
| `vulcao` | geologia, Pompeia, desastres | `fumaca`, `erupcao`, `lava` | vila, longe |
| `fundo-mar` | oceanos, biologia, naufrágios | `peixes`, `tubarao`, `tesouro`, `bolhas` | areia, coral |
| `acampamento` | histórias, mistério, lendas | `fogueira`, `estrela-cadente`, `sombra` | fogo, mata |
| `cidade-moderna` | economia, urbanização, sociedade | `noite`, `trafego`, `construir` | calcada, esquina |
| `bolsa` | economia, finanças, crise | `subir`, `cair`, `moedas`, `bolha` | painel, frente |
| `parlamento` | política, eleições, leis | `discurso`, `votar`, `aplausos`, `martelo` | tribuna, lado |
| `estrada-tempo` | linha do tempo, evolução, jornada | `placa` | marco0, marco1, marco2, marco3 |
| `mapa-tesouro` | exploração, descobrimentos, estratégia | `rota`, `x`, `bussola` | mesa |
| `tempestade` | clima, eletricidade, Franklin | `raio`, `chuva`, `pipa`, `arco-iris` | campo, longe |
| `fazenda` | agricultura, revolução agrícola, alimentos | `crescer`, `chuva`, `colheita`, `moinho` | cerca, celeiro |
| `fabrica` | revolução industrial, trabalho, tecnologia | `engrenagens`, `fumaca`, `apito`, `esteira` | patio, esteira |
| `pre-historia` | dinossauros, evolução, extinção | `meteoro`, `dino`, `pescoco` | pedra, longe |
| `mente` | psicologia, curiosidades, cérebro | `ideia`, `conexoes`, `engrenagens`, `esquecer` | frente |
| `detetive` | mistério, crimes, enigmas | `foto`, `ligar`, `lupa`, `revelar` | mesa, quadro |
| `atomo` | física, química, energia nuclear | `orbitar`, `dividir`, `energia` | frente |
| `relogio` | tempo, história, prazos | `girar`, `parar`, `badalar` | frente, pendulo |
| `balanca` | justiça, comparação, economia | `pesar-esquerda`, `pesar-direita`, `equilibrar` | frente |

Textos usados por ação:
- `destacar` (nome do planeta), `escrever`/`formula` (giz), `faixa`, `abrir-cortina`, `hieroglifos`, `placa` (datas
  na estrada), `subir`/`cair` (rótulo, ex. "+40%"), `bolha`, `votar` (placar), `x`, `foto`, `revelar` (carimbo);
- `girar` do relógio com "1665 → 1687" vira contador de anos; `contagem` ("3 2 1"); `bandeira` (cor);
- `abrir-livro` (título da capa).

## Apresentador (boneco palito) — onde e como

- Onde: em TODO vídeo feito do zero (brief-to-video: vertical, wide, map, stage), inclusive os do zero baseados num
  filme/live (usando cenas como assunto). NUNCA em cortes de filme/vídeo longo (long-to-shorts) nem no short-polish:
  nesses, se pedirem versão "com boneco", ela é um vídeo do zero à parte. Está em `vertical`, `wide`, `map` e `stage`
  (`"guide": true` é o padrão; `false` desliga).
- Diretor automático (`Guide.direct` em guide.js, vertical e wide): acena no começo; título/texto com "?" → pensa;
  `stat` → o número SAI DA MÃO e voa até virar o número grande, depois comemora; `bullets` → aponta cada item quando
  é falado; `compare` → aponta cada coluna; `image`/`timeline`/`chart`/`map` → aponta; `quote` e capítulo →
  apresenta (palma para cima); última palavra → tchau. Cena com `guide` próprio ignora o automático.
- Fechamento sincronizado em TODOS os formatos do zero (vertical, wide, map; sem tempo extra no vídeo): a última
  frase da narração (3–12 palavras) aparece no centro palavra por palavra enquanto é falada (a falada em destaque),
  o conteúdo esmaece e a legenda sai; o boneco anda até o meio, apresenta a frase e comemora na última palavra; a
  trilha sobe +7 dB. Escreva a última frase como fecho forte e curto. `"outro": "Siga para mais"` aparece embaixo
  depois da última palavra (opcional; deixe ~1 s de `hold_ms` na última cena se usar). No wide só o último capítulo.
- Posição: vertical no canto inferior esquerdo (pés em 1510 px, legenda vai para a direita dele); wide na margem
  esquerda (pés em 1045 px). No wide o boneco anda no tempo do vídeo inteiro (contínuo entre capítulos).
- Motor: `templates/hyperframes/shared/guide.js` v3:
  - corpo de uma peça só: traço curvo, antebraço e cabeça chegam com atraso, tronco compensa o braço;
  - sem tremor: a fala mexe o corpo pela energia suavizada; o gesto é escolhido por frase e fica parado enquanto dura;
  - pernas com IK e pés no chão; caminhada sem deslizar; símbolos ? ! ♪ ✨; objetos na mão e objetos que voam;
  - rosto: boca com abertura (energia) e largura (agudo/grave) do áudio, sobrancelhas sobem na ênfase,
    olhos apertam no sorriso. Liga nos templates com `Guide(layer, {home, beats, ...Guide.speech(V)})`.
- Sons do boneco (canal próprio, automático; `"guide_sfx": true`, volume `"guide_sfx_db": -20`):
  - saem do próprio movimento do template: passo a cada pé que pousa (andando com `place`; `run` = passos rápidos),
    `appear` + `fly` quando um objeto sai da mão (`show`), `poof` quando aparece na mão (`prop`), `boing` no susto,
    `bubble` ao pensar/dar de ombros, `sparkle` + `land` (cada pouso) ao comemorar; acenar, apontar e falar são mudos;
  - pan pela posição dele na tela; ficam abaixo dos efeitos do vídeo (`sfx_db`, padrão −16);
  - convivência automática: som do boneco colado (< 180 ms) num efeito forte do vídeo (whoosh, boom, hit, riser,
    pop, swish) é descartado, e dois sons dele não se empilham (mín. 250 ms; passos sempre ficam);
  - no roteiro, pense nos dois: efeitos do vídeo marcam o que muda NA TELA (cena, número, mapa); os do boneco marcam
    o que ELE faz. Para trocar ou calar o som de uma ação: `"sound": "appear|poof|boing|bubble|sparkle|fly|land|none"`
    no item de `guide` (ex.: objeto que surge em silêncio num momento triste → `"sound": "none"`).
- Clima por cena: `"mood"`: `neutral` (padrão), `happy`, `excited`, `curious`, `tense`, `serious`, `sad`. Ele muda
  a expressão e a energia dos gestos do boneco E o ritmo da voz. Use com parcimônia: a maioria das cenas fica
  `neutral`; marque só onde o texto muda de tom (abertura animada, pergunta, ameaça, perda, fechamento).
- Dirija por cena com `"guide": [...]` (ações sincronizadas por palavra):
  `{"act": "present", "at": "fórmula", "show": "E = mc²", "to": "top"}` — objeto sai da mão e voa;
  `{"act": "present", "at": "mapa", "prop": "🗺️"}` — segura um objeto; `{"act": "hold2", "prop": "🍎 🍊"}` — um em
  cada mão; `{"act": "point", "point_to": "right|left|up|show"}`; `think` (??? e mão no queixo), `surprise` (!),
  `shrug`, `cheer` (pula, ✨), `dance` (♪), `count`, `wave`, `crouch`, `kick`; `"place": "left|center|right"` faz ele
  andar até lá. `hold` = quanto tempo dura antes de voltar a falar. Sem `at`, usa `offset_s` desde o início da cena.
- Regra de direção: 1 ação forte a cada 2–4 s, ligada à palavra-chave; objetos/números importantes saem da mão;
  perguntas → `think`; revelação → `surprise` ou `present`; números/fórmulas (matemática) → `present` + `show`;
  comparação → `hold2`. Em todos os formatos o diretor automático já aponta/reage; use `guide` só para o que a fala
  pedir (ele substitui o automático daquela cena).
- Afinar animação: formato `"format": "stage"` (boneco sozinho, fundo escuro; `visual` `{"kind":"title","heading":
  "nome da ação"}` aparece pequeno no topo). O storyboard tira 1 quadro no meio de cada ação.

## Formato mapa (short vertical "câmera sobre o mapa")

Para história, geografia, política, notícias: `"format": "map"` (template `map-v1`, 1080x1920). A câmera voa sobre um
mapa de satélite escuro; rota tracejada com veículo na ponta, alfinetes com nome + LAT/LON, cartões com imagem,
etiqueta amarela, número grande e contorno de mar/país. Sem legenda (`"caption_style": "none"`); narração rápida
(`"speed": 1.1`), ~60–120 s, uma cena por parada/fato.
- Roteiro: `"region": [oeste, sul, leste, norte]` (cobre todos os lugares; o studio estica na vertical),
  `"places": {"Roma": {"lat": 41.9, "lon": 12.5, "label": "opcional", "side": "auto|left|right"}}`,
  `"vehicle": "ship|plane|army|dot|none"`. Todas as cenas são `{"kind": "geo", "heading": "gancho com *destaque*"
  (só na 1ª), "text": "nota de fonte (rodapé)", "geo": {...}}`.
- `geo`: `pins` (entram quando o nome é falado: escreva o nome igual na narração), `route` (lugares ou `"@lat,lon"`
  para contornar terra/costa; continua de onde a anterior parou), `follow` (câmera segue a ponta; `false` = enquadra
  a rota toda), `look` + `span_km` (enquadrar lugares; largura da vista em km), `link` `[a, b]` + `tag` (linha
  pontilhada + etiqueta, ex.: distância), `card` + `card_at` (imagem num cartão), `counter` + `counter_sub`
  ("20 ANOS", conta a partir do anterior), `outline` (mares: `"mediterraneo"` ou nomes em inglês do Natural Earth;
  com `"outline_kind": "country"`, países), `fill` (países pintados de amarelo), `clear` (apaga rotas antigas),
  `date` (selo "218 a.C." no canto, fica até mudar), `card_caption` (autor/ano sob o cartão).
- Tipos de lugar (`places.<nome>.kind`): `city` (padrão), `battle` (espadas + explosão + tremor), `region` (nome
  grande espaçado, sem alfinete: país, povo, mar) e `star` (destaque amarelo, ex.: capital/alvo).
- O que anda na rota (`token`, por cena) deve ilustrar a fala: `troops` (batalhão), `elephants`, `cavalry`,
  `knights`, `archers`, `ship`, `fleet`, `plane`, `people` (migração), `caravan`, `car`, `train`, `rocket`, `storm`
  (tempestade que se desloca), `fire`, `guide` (boneco palito correndo) ou qualquer emoji; `token_count` muda a
  formação. Clima da cena: `"weather": "rain|snow|storm|fog"` (só quando a fala justifica: neve nos Alpes etc.).
- Boneco palito apresentador (`"guide": true`, padrão; `templates/hyperframes/shared/guide.js`, reaproveitável em
  todos os formatos): mexe a boca pela energia do áudio da narração e é dirigido automaticamente pelo que acontece
  no mapa: acena na abertura, pensa se o título é pergunta, aponta para cada alfinete/rota/cartão no instante certo,
  se assusta nas batalhas e na neve/tempestade, solta o número do `counter` da mão (o número voa até o topo) e
  comemora; no final cresce no centro e se despede. Ação extra por cena: `guide_action`
  (point|wave|cheer|think|shrug|surprise|show|count|explain) + `guide_show` (texto, número, fórmula ou emoji que sai
  da mão) + `guide_at` (palavra da narração que dispara). Use `show` em números-chave que não são `counter`.
- Fechamento (automático, sem tempo extra): a última frase da narração vai para o centro enquanto é falada
  (palavra falada em amarelo), as tropas somem, o boneco vai para baixo do texto, apresenta a frase e comemora na
  última palavra; a trilha sobe +7 dB a partir daí. Termine com uma frase forte de 6–12 palavras.
  `"outro": "frase"` aparece embaixo depois da última palavra (curta: dura ~1 s).
- **Portão antes do render**: `storyboard` devolve `layout_problems` (sobreposição de cartão, rótulo, marcador,
  tropas, legenda, título, número, boneco; elementos fora do quadro). Corrija o roteiro (outro `card_at`, `span_km`,
  `look`, `side` do lugar, menos alfinetes na cena) e rode de novo até a lista ficar vazia; só então `produce`.
  O template já escolhe sozinho a posição do cartão (6 posições × 3 distâncias), o lado do rótulo do destino
  (oposto à chegada; embaixo se não couber) e para as tropas antes do marcador; o QC repete a checagem (`layout_ok`).
- Tropas/veículo param antes do marcador do destino (alfinete/batalha), a formação para em sequência e se junta.
- Cartões: o lado (acima/abaixo do lugar) é decidido uma vez pela posição no fim da cena; prefira lugares que fiquem
  no meio da tela no fim da cena (o cartão precisa de ~450 px livres acima ou abaixo).
- Trilha (`library/music`, Kevin MacLeod, CC BY 4.0, crédito automático): épica/história `heroic-age`, `achilles`,
  `crusade`, `lord-of-the-land`; mistério/tensão `curse-of-the-scarab`, `dark-times`, `echoes-of-time-v2`,
  `ossuary-6-air`; moderna/notícias `volatile-reaction`, `hitman`, `impact-lento`, `unwritten-return`.
- Ritmo que prende: algo novo a cada 2–4 s (alfinete, rota, cartão, número, etiqueta); data em toda cena com época;
  1 cartão a cada 2–3 cenas; batalhas como `battle`; feche com `outline`/`fill` e vista aberta.
- Legenda: `"caption_style": "word-highlight"` (blocos de 3 palavras, palavra falada em amarelo; o texto sai do
  roteiro, os tempos do Whisper). Som: `"sfx_db": -11` e `"music"` (trilha em `library/music`, `"music_db": -20`).
- Cobertura: o globo inteiro (8 blocos 500 m/px), até ±85° de latitude. ATENÇÃO: a cena geo em latitude alta
  (Svalbard, 78°N) ainda sai preta; use imagem de mapa nesses casos.
- **Câmera em perspectiva (2026-11-24):** `"map_tilt": 30–38` no roteiro inclina o mapa (o chão recua até o
  horizonte, com céu no topo); `geo.tilt` muda por cena (use ~18–22 nas vistas bem abertas, para não mostrar a
  borda do mapa; amplie `region` com folga). Rótulos, fotos, tropas e o boneco ficam em pé, projetados.
- **Fotos no mapa:** `geo.photos: [{file, place, at, label, dx}]` = retrato ou foto do lugar em bolinha, presa ao
  lugar, entra na palavra `at` (ou quando o lugar é falado). Use para TODA pessoa citada (conta como rosto no
  `sync`) e para lugares marcantes. `dx` (-1..1) desvia para o lado quando há duas fotos no mesmo lugar.
- **Boneco andando no mapa:** `token: "guide"` numa rota faz o próprio apresentador (com a persona) andar sobre o
  mapa, grande na perspectiva; o do canto some enquanto isso.
- **Chamada no mapa:** o formato map não tem cartão `say cta`; use `"outro": "Comenta: ..."` e a pergunta na
  última frase. O `produce --preview` do map sai leve em `previews/<slug>_previa.mp4` (15 fps, draft); o final
  (30 fps) vai para `output/` só depois do ok, com `studio produce <slug>`. Um mapa em perspectiva leva ~55 min no
  final; a prévia, cerca da metade.
- **Um render por vez:** dois `produce` em paralelo travam a captura de quadros (render parado em ~44%).
- **Rótulo x tropas:** quando o storyboard acusa rótulo sobre tropas ou fora do quadro, prefira `follow: false`
  (enquadra a rota toda), `span_km` maior, `look` com folga ou `token_count: 1`; `side` só se ainda precisar.
- Revise com `storyboard` (1 quadro por cena) antes do `produce`. Matemática ("câmera sobre números") é o próximo passo.

## Acabamento (Fase 2)

- **Enquadramento**: `"framing": "face-auto"` no `edit_plan.json` recorta no rosto nas cenas com apresentador
  e mantém blur-fill em drone/paisagem. Rode `.\studio framing <slug>` e confira a lista de cenas; para corrigir,
  edite `mode` (`face`/`blur`) ou `cx` (0–1, centro do recorte) em `plan/clips/<id>/framing.json` e rode `draft`.
- **Legenda**: `"caption_style"`: `karaoke` (padrão; 2 palavras, caixa alta, pílula), `word-highlight` (3 palavras) ou
  `minimal` (frase curta discreta). Pode ser definido por clip para sobrescrever o do plano.
- **Marca**: `"brand": "<nome>"` usa `brands/<nome>.json` (cores, fonte, `look`, `lut`). Veja `brands/README.md`.
- **Cortes internos**: `remove: [{start_ms, end_ms, reason}]` em ms do original; vale em qualquer modo.
- **Zoom**: `"zoom": "auto"` → punch-in alternado nas emendas + empurrão suave nas palavras mais fortes.
- **Cor**: `"color": "auto"` (padrão) corrige exposição/saturação de leve; `"off"` desliga.
- **Áudio**: `"audio_cleanup": "light"` (padrão) tira ruído; `"music": "library/music/x.mp3"` + `"music_db": -20`
  (a trilha abaixa sozinha sob a fala). Toda mídia de apoio leva `<arquivo>.license.json` com a origem (veja `library/README.md`).
- **B-roll**: no clip, `"broll": [{"file": "library/broll/x.mp4", "at_ms": 8000, "duration_ms": 3000, "layout": "full"|"pip"}]`
  (`at_ms` em ms do ORIGINAL, como no transcript; o draft remapeia pelos cortes).
- **Animações (callouts)**: no clip, `"callouts": [...]`, `at_ms` em ms do original:
  `{"kind": "lower-third", "text": "Nome", "sub": "Cargo"}` (quem fala, na 1ª aparição),
  `{"kind": "keyword", "text": "Se preparem!", "sub": "opcional"}` (frase-chave, no máximo 1 a cada ~10 s),
  `{"kind": "counter", "value": 600, "suffix": "ANOS"}` (número dito na fala). Keyword/counter fogem do rosto sozinhos.
- **Legenda já gravada no original**: o draft detecta uma faixa de legenda gravada e cobre com desfoque.
  Se o contact sheet mostrar legenda antiga vazando, defina `"cover_band": [y0, y1]` (px na saída 1080x1920)
  cobrindo todas as linhas dela (inclusive quando ela tem 2 linhas).
- **QC**: `text_in_safe_zones` (caixas reais medidas no Chrome contra topo/rodapé/botões do TikTok/Reels/Shorts) e
  `face_clear_of_text`. Se falhar, encurte o título/legenda ou ajuste o corte; não desligue o check.
- Pedidos do usuário como "estilo karaoke", "sem recorte no rosto", "cor da marca X" viram esses campos.

## Fila de produção (decisão do usuário, 2026-11-24)
Para produzir vários vídeos, não espere cada render: escreva o roteiro, enfileire e já comece o próximo.
Atualização do usuário (2026-11-27): o agente principal escreve e acompanha, usando skills por função;
um agente independente faz a revisão delimitada (skill `direcao-audiovisual`, referência `revisao.md`).
Essa revisão substitui a antiga proibição de qualquer subagente; não criar equipe paralela permanente.
1. Roteiro pronto e `studio canais check` limpo → `.\studio fila add <slug>` (voz, storyboard, prévia leve,
   `revisar`, cópia leve para o celular). O ciclo de correção e aprovação está na skill `qualidade-palito`.
2. Se o trabalhador não está rodando (`fila status`), inicie UM em segundo plano: `.\studio fila run`. Ele sai
   sozinho depois de `--esperar` segundos sem trabalho. Nunca dois ao mesmo tempo (renders lado a lado travam).
3. Acompanhe `.data/fila/eventos.log` com Monitor (`PRONTO`, `REVISAR`, `ERRO`, `FIM`, `PARADO`) e siga escrevendo.
4. `REVISAR ... storyboard`: o storyboard teve problema de layout, zona segura ou sincronia; a prévia NÃO foi
   feita. Veja `fila status` (resultados), corrija o roteiro e enfileire de novo (a voz em cache não refaz).
5. `FIM` → confira os quadros (skill revisao-visual) e mande `previews/_previa_remota.mp4` ao usuário.
6. Aprovado (modo autônomo: veredito limpo + folha conferida): `.\studio fila add <slug> --etapas final,revisar,pacote,leve` (final 30 fps, capa e textos,
   cópia leve `output/<slug>_remoto.mp4`).

## Lições técnicas dos vídeos de 2026-11-24
- **Entonação (Kokoro não tem emoção):** `Script.intonation` (a ficha preenche com `voz.entonacao`) dá a cada frase
  um tom em semitons pelo clima e pela pontuação (FFmpeg `rubberband`, formantes preservados). O clima `playful`
  marca piadas. Com `intonation` 0 a voz é a de antes (cache igual).
- **Pergunta e exclamação:** a curva de tom (prosódia v2/v3) foi REPROVADA pelo usuário ("gás hélio"); fica
  desligada (`prosody.CURVES = False`). Não religue sem o ok dele.
- **Legenda desvia dos textos do cenário** (contadores, placas em `#setfronts`), além do boneco e das chamadas.
- **Palavra estrangeira:** o Kokoro pronuncia mal ("typewriter") e o Whisper não a acha para o `at`. Não fale a
  palavra; mostre-a com `say`.
- **Números falados viram algarismos na transcrição:** ancore `at` na palavra vizinha. Vale também para as letras
  soltas ("Q, W, E").
- **Relógio (`relogio`):** `girar` só mostra o contador com intervalo no `text` ("1800 → 1896").
- **Mapa no vertical:** cada lugar citado na frase vira alfinete (`places` + `pins`). Senão o sync acusa "fala fora do
  mapa". Continentes já são reconhecidos como lugar.
- **Imagens do Commons:** `studio images get/fetch` pedem miniaturas em tamanho padrão (o original dá 429). Retratos
  pequenos (menos de 500 px) chegam com 330 px e ficam borrados; prefira versões maiores.

## Regras de economia de tokens

- Nunca leia `transcript.json`, `.wav`, `.mp4` ou logs inteiros. Use `transcript.txt`, `status` e o final dos logs.
- Para conferir um render, olhe os PNGs de snapshot, não o vídeo.
- Long-running (transcrição, ingest de vídeo longo): rode em background, não fique consultando em loop.

## Regras invioláveis

- `projects/<slug>/source/` é somente leitura. Nunca edite, mova ou recodifique o original no lugar.
- Projeto com `rights: test-only` **nunca** pode ter saídas publicadas.
- Downloads, serviços pagos (ex.: `hyperframes transcribe --engine heygen`, `cloud`, `publish`) e exclusões exigem aprovação do usuário.
