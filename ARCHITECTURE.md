# ARCHITECTURE.md

Referência viva. O blueprint original está em `PLANO_ESTUDIO_IA_LOCAL.md`; este documento registra
o que **foi decidido** e o que **foi medido**, e prevalece sobre o blueprint quando divergirem.

## Visão geral

```
Windows 11  ← repositório D:\GeradorDeVideo, VS Code, Claude Code / Codex (PowerShell)
└── Docker Desktop (backend WSL2, VM com 10 GB via .wslconfig)
    └── imagem video-studio/studio  (efêmera: `docker compose run --rm`)
        ├── Python 3.11 venv: CLI `studio`, faster-whisper
        ├── Node 22 + HyperFrames CLI
        ├── Chromium + chrome-headless-shell (render determinístico)
        └── FFmpeg/ffprobe estáticos (BtbN n8.0.1)
    volumes:
      D:\GeradorDeVideo → /workspace  (bind: projetos, originais, saídas finais)
      models            → /models     (named volume: modelos Whisper)
      scratch           → /scratch    (named volume: temporários pesados, disco Linux rápido)
```

Fluxo: agente → `.\studio <cmd>` → container → arquivos JSON/MP4 em `projects/<slug>/` → agente lê resumos.

## Decisões (ADR resumidas)

| # | Decisão | Motivo |
|---|---|---|
| 001 | Repositório no D: (Windows), temporários pesados no volume `/scratch` | Uso diário pelo VS Code/Explorer do Windows, sem terminal Linux. Bind de drive Windows é lento para muitos arquivos pequenos; leitura sequencial de vídeo é aceitável. Por isso frames, renders parciais e caches de trabalho ficam em `/scratch` e só os artefatos finais vão para `projects/`. Revisar se as medições mostrarem gargalo. |
| 002 | Containers efêmeros (`run --rm`), sem serviços residentes | 16 GB de RAM: nada deve ficar ocioso ocupando memória. |
| 003 | Uma imagem `studio` na Fase 0 | Simplicidade. Laya, se aprovada no benchmark, terá imagem própria (torch é pesado). |
| 004 | Orquestrador em **Python** (não TypeScript) | Quase toda a lógica (probe, transcrição, candidatos, QC, cache) é Python; Node fica só como runtime do HyperFrames. Elimina build TS e uma segunda linguagem de contratos. |
| 005 | faster-whisper como transcritor principal | Segmentos + palavras + confiança + VAD Silero, controle de modelo. Exporta para o formato de `transcript.json` do HyperFrames. A comparação com `hyperframes transcribe` será registrada abaixo. |
| 006 | **Transcrição em duas passadas**: `large-v3-turbo` no vídeo inteiro (análise) + `large-v3` só nos trechos escolhidos (legenda final) | Medido: large-v3 sequencial roda a 4,9× o tempo real (30 min ≈ 2,4 h), inviável para análise. Turbo roda a 1,08× (30 min ≈ 32 min) mas erra termos/números de matemática (concordância 85% com large-v3). A qualidade do large-v3 fica onde o público vê. `STUDIO_WHISPER_MODEL` / `STUDIO_CAPTION_MODEL`. |
| 007 | Sem aceleração de GPU | Radeon integrada não é suportada pelo CTranslate2 nem exposta ao Docker no WSL2. Encode com libx264 em CPU. |
| 016 | Saídas da CLI em JSON + `transcript.txt` compacto (`[mm:ss] texto`) | O agente lê o resumo, não o JSON com palavras; economia de tokens. |
| 017 | Enquadramento 9:16 "blur-fill" no FFmpeg; HyperFrames só para título/legenda/barra | FFmpeg faz o pesado (escala, blur em baixa resolução, loudnorm -14 LUFS) de forma rápida; o Chrome só desenha gráficos. Crop guiado por rosto fica para a Fase 2. |
| 018 | Seleção de cortes = agente lendo `transcript.txt`; `candidates` é pré-filtro | v1 (contagens absolutas) saturava em conversas: todas as janelas 86–96. **v2**: cada medida (energia vocal p75 e variação em dB do `audio_16k.wav`, fala contínua, ritmo, ganchos, resolução, perguntas, números) vira percentil dentro do próprio vídeo (posto médio nos empates); 50 = média. No ENEM, os 3 cortes escolhidos à mão caíram nas posições 2, 7 e 15 do top 15. |
| 019 | `captions` reaproveita a transcrição large-v3 se o novo corte cabe no trecho já transcrito | Ajustar pontos de corte é comum; não deve custar minutos de modelo. |
| 020 | Loudness do corte em **duas passadas** (`loudnorm` mede o trecho e aplica em modo linear) | Uma passada ficava 1,5–2 LU abaixo do alvo em cortes curtos (−16,1 LUFS num corte de 25 s, reprovado no QC). Com duas passadas: −14,1 a −14,5. |
| 021 | Enquadramento `face-auto` **por cena**: `scdet` (cortes secos) + mudanças de presença de rosto (YuNet a 5 fps, maioria em 1 s, pega dissolves) definem as cenas; cena com rosto ≥ 50% das amostras e ≥ 8% da altura recebe recorte fixo no rosto, as demais ficam em blur-fill | Recorte fixo por cena imita um operador de câmera e não treme. Tudo vira um único filtro FFmpeg com expressões no tempo (sem concatenar). Decisão salva em `plan/clips/<id>/framing.json`, editável. Fonte < 720p usa painel 4:5 em vez de 9:16 cheio, para não ampliar demais. |
| 022 | Estilos de legenda (`word-highlight`, `karaoke`, `minimal`) e marca (`brands/<nome>.json`) no mesmo template | Um template parametrizado é mais fácil de manter que três. O estilo muda o agrupamento (2/3/5 palavras) e a animação; a marca muda cores e fonte. Estilo por clip pode sobrescrever o do plano. |
| 023 | `studio fetch` com **yt-dlp** (pip, versão fixada) usando o Node da imagem para os desafios do YouTube | Fonte em alta resolução direto da URL do usuário. Exige `--rights`, registra origem (`job.origin`), sem playlists nem cookies. Download em `/scratch`, movido (não copiado) para `source/`. yt-dlp acompanha mudanças do YouTube: se quebrar, atualizar a versão no `requirements.txt` + `lock-python.cmd` + rebuild. |
| 024 | **short-polish** = cortes internos no próprio `edit_plan` (`clip.remove`), não um pipeline à parte | `studio polish` calcula pausas (lacuna entre palavras > 350 ms ou energia baixa ≥ 450 ms, relativo ao trecho), vícios (`éh`, `ãh`, `hum`…; `é`/`a` só arrastados e isolados) e repetições (`eu eu`). O draft emenda num intermediário em `/scratch` (x264 crf 14 + PCM, micro-fades de 12 ms) e remapeia legenda/zoom/B-roll para a linha final (`timeline.py`). Os mesmos cortes servem para apertar clips do long-to-shorts. |
| 025 | Zoom no template (GSAP `scale` no vídeo base), não no FFmpeg | Punch-in alternado 1,00/1,08 nas emendas (esconde o jump cut, troca no máximo a cada 1,5 s) + empurrão de +6% nas palavras ≥ 4 dB acima da mediana (no máximo 1 a cada 6 s). Origem do zoom = altura mediana do rosto. Mudar zoom não re-encoda o vídeo base. |
| 026 | Cor leve automática + look/LUT por marca | `signalstats` a 2 fps no trecho → `eq` com no máximo ±6% de brilho, contraste 1,03–1,08 e saturação até +15%; depois `look` (`warm`/`cool`/`vivid`) e `lut` (`.cube`) da marca. Antes do enquadramento, num único filtro. |
| 027 | Áudio: limpeza leve padrão + trilha com ducking, loudnorm medindo o mix final | `highpass 80 Hz + afftdn nr=10 tn=1`. Trilha de `library/music` com volume relativo à voz (`music_db`, medido em LUFS) e `sidechaincompress` com a voz como chave. As duas passadas do loudnorm medem o mix pronto. |
| 028 | Mídia de apoio só com `<arquivo>.license.json` | Regra 6 aplicada no código: `draft` recusa trilha/B-roll/LUT sem licença registrada ao lado do arquivo. |
| 029 | QC de zonas seguras com caixas reais medidas no Chrome | Antes do render, a composição é aberta no chrome-headless-shell (`--dump-dom` + script de probe) e as caixas do título e de cada bloco de legenda são comparadas com a união das áreas de UI de TikTok/Reels/Shorts (topo 220 px, rodapé ≥ 1520 px, coluna de botões x ≥ 940 entre 760–1520). Também checa rosto × texto. Legenda passou a ter margem direita de 150 px; título sai após 4 s quando o vídeo é vertical com rosto em tela cheia. |
| 030 | `studio compare`: antes/depois lado a lado | 1080x960, original à esquerda no tempo dele, final à direita; o mais curto congela no último quadro. Para revisão humana, não para publicar. |
| 031 | Callouts animados (lower-third, keyword, counter) no template, decididos pelo agente | GSAP puro, sem registry: determinístico e leve. Tempos em ms do original (como `remove`, B-roll e transcript), remapeados pelos cortes. Keyword/counter escolhem altura fora do rosto da cena (framing.json `cy`/`fh`). |
| 032 | Legenda já gravada no original: faixa desfocada (`backdrop-filter`) + nossa legenda por cima | Detecção automática só quando há UMA faixa baixa de texto presente em ≥ 30% dos quadros (não confunde com slide); senão o agente define `cover_band`. Custo: render ~2× mais lento (desfoque em software). |
| 033 | `fetch` limita resolução pelo lado menor (`-S res:N`) | Vídeo vertical 4K tem altura 3840: filtrar por `height<=2160` descartava o 4K. |
| 034 | Narração: **Kokoro-82M** via `kokoro-onnx` (Python), não pelo `hyperframes tts` | É o mesmo motor que o HyperFrames usa, mas chamado direto: cache por cena (hash de texto+voz+velocidade), controle de pt-br e sem depender do cache em `~/.cache` (efêmero no container). Modelo no volume `/models/kokoro` (`kokoro-v1.0.onnx` sha256 `7d5df8ec…a6c5`, `voices-v1.0.bin` sha256 `bca610b8…f7d`), sobrevive a rebuilds. Tempos das palavras: Whisper turbo na narração limpa. |
| 035 | Vídeo do zero = roteiro por cenas (`plan/script.json`) + template `explainer-v1` | O agente escreve cenas com narração, visual tipado e fontes; o render é determinístico. Itens de lista entram quando a narração fala a palavra deles. Storyboard (Chrome, um quadro por cena) antes de narrar, para aprovação barata. |
| 036 | Sem `filter: blur` grande em elementos animados | Render por software (WSL sem GPU): manchas com `blur(140px)` deixaram o render em 9× o tempo real; gradiente radial dá o mesmo visual a 2×. Vale também para `backdrop-filter` (faixa sobre legenda gravada). |
| 037 | Formato longo 16:9 (`"format": "wide"`, template `documentary-v1`) renderizado **por capítulo** | Um vídeo de 10 min tem ~100 cenas: numa composição só o Chrome fica lento e qualquer ajuste refaz tudo. Cada capítulo vira um segmento sem áudio, com cache pelo hash do que mostra (dados, template, mídia); os segmentos são emendados por cópia (sem reencode) e a narração mixada entra por cima. Limites de segmento em quadros inteiros (30 fps) para não haver deriva entre vídeo e áudio. Elementos contínuos (barra de progresso, fundo) são função do tempo absoluto. |
| 038 | Imagens da web só do **Wikimedia Commons**, com licença livre conferida e registrada | `studio images search/get`: domínio público, CC0, CC BY e CC BY-SA (nada NC/ND); baixa 1920 px e grava `.license.json` (licença, autor, página). O crédito aparece na tela e em `creditos.txt`. Folha de miniaturas numerada para o agente escolher olhando uma imagem só. Acesso à rede restrito aos hosts do Commons. |
| 039 | Mapas por imagem licenciada + pontos (x/y em fração ou lat/lon com `bbox` equirretangular) | Sem dependência de dados geográficos ou CDN no render; serve para mapas históricos (que não têm projeção conhecida). Pinos e rota animados no ritmo da fala. |
| 040 | Vozes neurais (Chatterbox Multilingual V3 pt-br, Qwen3-TTS 0.6B CustomVoice) em **venvs isolados** (`/opt/tts/<motor>`), chamadas por workers | Dependências incompatíveis entre si (transformers 4.46 x 4.57, torch 2.8 CPU) e com o venv principal. Workers em `src/studio/tts_workers/` (protocolo JSON, modelo carregado uma vez). Pesos em revisões fixadas no código, em `/models/tts` (5,4 GB): Chatterbox base `5bb1f6ee` (`ve.pt` `4b16d836…`, `conds.pt` `6552d705…`) + pt-br `b3952f18` (`t3_pt_br.safetensors` `074aaf65…bb6c`, confere com o model card; `s3gen_v3.pt` `f7abce4b…`); Qwen `85e237c1` (`model.safetensors` `bc3c7e78…`, `speech_tokenizer` `836b7b35…`). Código de inferência do Chatterbox pt-br = Space oficial (MIT) no commit `9e515821`. No CPU do notebook: Chatterbox ≈ 11× o tempo real, Qwen ≈ 14–15×, Kokoro ≈ 0,7–1×. `studio voices test` gera teste cego. | **Atualização:** Chatterbox removido (2026-11-23): sotaque lusitano e fala lenta no teste cego, inclusive clonando voz; Kokoro soou melhor. Qwen removido também (2026-11-23): Kokoro é o único motor; `voices test` compara vozes Kokoro.
| 041 | Visual v2 do documentary-v1: foto escurecida atrás das cenas de texto, `shots` (várias fotos por fala), grão de película (SVG rasterizado, só a posição muda), vinheta, transições em rodízio (fade/zoom/flash) e efeitos sonoros sintetizados | Tira a cara de "slide" sem mídia nova. SFX gerados pelo FFmpeg (`src/studio/sfx.py`, `library/sfx/`), eventos tirados do roteiro e da narração, mixados antes da trilha e do loudnorm. Custo: render foi de ≈2× para ≈3,5× o tempo real (filtro `saturate` nas fotos de fundo); otimização prevista: escurecer as fotos uma vez no FFmpeg. |
| 042 | Formato `map` (short vertical, template `map-v1`): câmera sobre mapa de satélite NASA Blue Marble (500 m/px) com mar pintado pela máscara de terra do Natural Earth; rotas, alfinetes, cartões, contadores e contornos desenhados por uma função `render(t)` sem estado | Estilo de shorts de história/geografia. Dados locais (`studio geo pull`, ~160 MB, domínio público, sha256 em `/models/geo/manifest.json`); recorte por região com cache, esticado para caber 9:16; projeção equirretangular com paralelo padrão no centro. Leitor de shapefile mínimo (sem dependência nova). Contornos unidos por rasterização + `findContours`. |
| 043 | Apresentador único: boneco palito em `templates/hyperframes/shared/guide.js` (copiado para toda composição), poses por função do tempo com mistura de 0,3 s, boca pelo envelope RMS da narração e ações disparadas por eventos do vídeo (diretor automático no template + `guide_action` no roteiro) | Personagem recorrente em todos os formatos sem modelo de IA; determinístico por quadro (render paralelo). |
| 044 | Prosódia da narração (`prosody.py`) e boneco v3 | Kokoro não tem controle de emoção: a fala é sintetizada frase a frase com velocidade própria (pergunta −3%, frase curta −3%, longa +2%, micro-variação ±1,5%, última frase −5%) e pausas medidas (`.` 280 ms, `?` 340, `...` 560), escaladas pelo `mood` da cena. O boneco desenha o corpo em curvas que passam pelas juntas, atrasa antebraço (70 ms) e cabeça (50 ms) e só reage à fala pela energia suavizada (o gesto é escolhido por frase e fica parado): tremor parado caiu de 25 para 3,7 px (p95). Boca com abertura (RMS) e largura (centroide espectral), adiantada 1 quadro; rosto segue `mood` e a ação. |
| 045 | Sons do boneco: mesmo motor de efeitos (`sfx.py`), canal próprio | Os instantes saem do template (`guide.sounds()`, lido no Chrome), do mesmo movimento que desenha: passo quando o pé pousa, `appear`/`fly`/`poof` quando objetos surgem da mão, `boing`, `bubble`, `sparkle`/`land`. Volume base próprio (`guide_sfx_db` −20, abaixo dos −16 do vídeo), pan pela posição na tela, e `merge` descarta som do boneco a < 180 ms de um efeito forte do vídeo e espaça os dele em ≥ 250 ms (passos ficam). `sound` por ação troca ou cala. |
| 046 | Boneco nos formatos vertical e wide com diretor comum (`Guide.direct`) | Mesmas regras nos dois templates (pergunta → pensa, `stat` → número sai da mão e vira o número grande, itens → aponta, fim → tchau); o template só expõe os elementos-alvo. No wide, renderizado por capítulo, o boneco é desenhado no tempo absoluto (`offset`) para respiração e gestos não saltarem na emenda; sons coletados por segmento e mixados uma vez. Legenda do vertical passa a usar a grafia do roteiro (`script_spelling`). |
| 047 | Fechamento sincronizado comum (`Guide.finale`) em vertical e wide | Mesmo comportamento do map: última frase no centro palavra por palavra durante a fala, conteúdo some, legenda sai, boneco vai ao meio e comemora, trilha +7 dB. No wide só o último segmento recebe as palavras (tempo local); o boneco usa tempo absoluto. |
| 048 | Estudo de estilo (`studio study`) e `look` cinema | Referência medida, não “de olho”: cortes por `scdet`, 1 quadro por plano em grades, paleta por k-means, ritmo da fala pela transcrição. Resultado vira regra de roteiro e edição na skill e um `look` (CSS em `shared/look-cinema.css`, só sobrescreve os templates). O storyboard do wide devolve `pacing` (visuais/min, planos longos) para aproximar o ritmo da referência antes do render. |
| 049 | Imagem casada com a palavra (`shots`), ênfase (`say`) e prévia rápida | Crítica do usuário à 1ª demo: fotos trocavam em tempo fixo (pareciam aleatórias), sem texto de impacto, boneco parado, ~1 h até ver. Agora cada foto corta 0,25 s antes da palavra `at` (`word_cue`, palavra exata de qualquer tamanho); `say` põe texto grande no centro na palavra, com soco de câmera, clarão e impacto, e as datas saem da mão do boneco; o diretor aponta ênfases e fotos novas. Busca de imagens em lote (`images find/fetch`, um container) e `produce --preview` (draft 15 fps): render de 529 s → 151 s num vídeo de 2min20. |
| 050 | Motor único de cenas: mapa `geo` como módulo + planejador de B-roll | Formato = proporção + zonas + ritmo; cena = módulo. O map-v1 aceita qualquer tela (`V.canvas`) e um modo módulo (sem legenda/boneco/fechamento); uma cena `geo` em wide/vertical é renderizada como clipe (cache por dados+template, qualidade fixa, servindo a storyboard/prévia/final), entra como `<video>` em fusão, e seus efeitos vão para o áudio do hospedeiro. Recorte automático pelos lugares (`auto_region`, `fit_region` para tela larga). `studio broll` lê a narração e propõe mapas (Natural Earth + exônimos PT), datas, números e fotos, marcando o que o roteiro já cobre. |
| 051 | Cenários desenhados (cena `set`) e blocos do registro HyperFrames vendorizados | Crítica do usuário: B-roll pouco criativo, boneco coadjuvante. O boneco passa a ATUAR num mundo desenhado: 30 cenários (`shared/sets/sets-*.js`, metadados em `catalog.json` lidos pelo Python e pelo template) com 3 camadas em parallax (a frente fica sobre o boneco: profundidade real), câmera viva aplicada também ao boneco, pontos nomeados (`spots`) onde ele anda (inclusive para o fundo, menor; `Guide.direct` calcula a caminhada e chega antes da ação), ações por palavra (`set.events`) com reação e som automáticos. Tudo função do tempo (GSAP + `frame(t)`), render paralelo determinístico. Vertical usa o mesmo mundo ampliado 1,2× (x 510..1410). Blocos do registro (`hyperframes add`, grátis, sem cadastro) ficam em `templates/hyperframes/blocks/` com `hyperframes.lock.json` (39 itens, 2,2 MB); WebGL funciona sem GPU (software): galáxia ~2,4 s/s, orbe ~7,7 s/s de vídeo. Técnicas reaproveitadas no motor: traço que se desenha (whiteboard-ink/svg-stroke-trace), grão (grain-overlay), confete, fonte Caveat. Galeria de conferência: `studio sets gallery`. |
| 052 | Sincronia fala × visual: `studio sync` e rota do mapa guiada pela fala | Crítica do usuário: no mapa do Newton o boneco andava a rota durante frases sobre a mãe e relógios, e Cambridge entrou sem nada que remetesse ao colégio. A rota agora começa e termina nas palavras dos lugares (`route_t`, `route_at`); o cartão entra quando o nome do lugar é falado. `studio sync` (também no storyboard) cruza cada frase com o que entra na tela e alerta frase sem visual (≥2,8 s), fala fora do mapa, `at` não encontrado e cena com muitas ideias → `plan/sync.md`. Legenda com z-index acima de cenário e boneco. Skill ganhou o roteiro em batidas e a tabela frase → ferramenta. |
| 053 | Fotos e ênfases na palavra no vertical, com prévia e checagem de layout | `explainer-v1` consome os mesmos gatilhos de `shots` e `say` do wide. `produce --preview` usa draft a 15 fps e grava prévia, SRT, créditos e folha de contato em `previews/`, com `qc_preview.json` e etapa `preview` no manifesto. Storyboard e QC usam o Chromium para medir texto, legenda e boneco em momentos da cena e das ações. Os clipes `geo` mantêm o cache compartilhado entre as etapas. |
| 054 | Legendas móveis e recortes de satélite no primeiro short vertical misto | Cada bloco mantém uma posição enquanto é falado. O template mede a trajetória do boneco e escolhe uma faixa livre. `_crop_native` encaixa os tiles numa grade de pixels única para evitar erros de arredondamento entre os hemisférios, e o cache guarda as regiões separadamente. `STUDIO_NETWORK_MODE=none` no host mantém o container offline durante storyboard e render. |
| 055 | Auditoria editorial de repetição e deslocamento | `sync` mede continuidade por arquivo, incluindo reenquadramentos entre cenas. Ele aponta deslocamentos falados sem rota, token incompatível e sentido invertido quando a fala explicita os dois extremos. O planejador `broll` sugere tokens para o contexto. Storyboards `geo` são capturados direto do navegador, e navios, tropas e cavalaria usam SVG no mapa para manter o desenho legível. |
| 056 | Preparação de mapas para cenas embutidas | Os tiles JPEG abrem na menor resolução que preserva o detalhe do mapa de saída. Mapas embutidos usam base de até três vezes o maior lado da composição e compartilham a base entre storyboard e render. O cache inclui o limite da base. |
| 057 | Zonas seguras do vertical no storyboard | O storyboard mede as caixas de texto com a mesma checagem usada no QC da prévia. Blocos altos de legenda ganham fonte compacta dentro da faixa de leitura. |
| 058 | Chamada à ação sincronizada no vertical | `say.style: "cta"` usa a palavra da narração e a duração dos demais `say`. Tem cartão próprio, permanece disponível no encerramento e entra na checagem de colisões. A skill `engajamento-shorts` orienta gancho, entrega e escolha da chamada. |
| 059 | Contraste dos efeitos em movimento e comparação geográfica | As letras da biblioteca usam preenchimento escuro, contorno claro e ordem de pintura que preserva a forma do glifo. O `geo.link_at` sincroniza o traçado da ligação entre dois lugares com a fala; o `sync` registra a batida. O cenário `canal-romano` anima a água descendo pelo canal. |
| 060 | Ciências exatas como cenários `set` com `params` (branch `feat/ciencias`) | Matemática, física e química reaproveitam o motor de cenários (camadas, câmera, boneco que atua, ações por palavra, sons, sync) em vez de um formato novo: 16 cenários (`sets-matematica.js`, `sets-fisica.js`, `sets-quimica.js`) configurados por `set.params` validados contra o catálogo. Fórmulas com KaTeX 0.16.22 vendorizado (`shared/vendor/katex`, MIT, 596 KB, offline) dentro de `foreignObject` (mesma câmera do mundo); `\\cl{nome}{...}` marca termos para destacar/riscar. Gráficos com leitor de expressões próprio (sem `eval`). Simulações analíticas e determinísticas: rótulos calculados (alcance, altura, período, aceleração, velocidades após colisão, I = V/R, balanço de átomos). Tabela periódica com 118 elementos em PT. Skill `professor` orienta o roteiro. |
| 061 | Universo Palito: canal e persona em todo vídeo do zero | O vídeo do zero declara `channel` (ciencia, historia, filosofia, tecnologia, curiosidades). A personalidade fica em texto aprovado pelo usuário (`universo-palito/biblias.md`, lido pelo agente) e a parte mecânica numa ficha por canal (`universo-palito/canais/<canal>.json`, lida por `studio/channels.py`): voz, velocidade, pausa, look, trilha, acessórios, cor, energia, cenários, bordões, CTA e publicação. `load_script` aplica os padrões só onde o roteiro não definiu (campos explícitos vencem; projetos sem canal seguem iguais). A persona chega ao boneco por `speech_data` → `Guide.speech`, que vale para os 4 formatos; `guide.js` desenha os acessórios (cabeça, corpo e mão) e multiplica a energia dos gestos. Dados fora das skills, para valer igual em qualquer agente ou modelo; uma skill `universo-palito` orienta o uso. Cortes e polish não usam canal. Próximas fases: checagem do roteiro contra a bíblia, caderno de continuidade, thumbnails, crossover e publicação. |
| 062 | Universo Palito, Fase 2: conferência, caderno, capa e textos | O editorial de publicação (título, resumo, texto da capa) é do agente, em `publicacao` no roteiro; `studio/pacote.py` só monta e valida. A capa é uma página HTML com `guide.js` (o mesmo boneco e a mesma persona do vídeo), fotografada pelo Chrome headless da imagem: dispensa ferramenta de design e fica idêntica ao vídeo. Textos por rede com limites checados, créditos lidos de `output/creditos.txt` e aviso de voz sintética. O caderno de continuidade (`universo-palito/continuidade/<canal>.json`, versionado) é gravado pelo `pacote` quando há final e lido pela conferência (`channels.check`) para não repetir piada ou título. A conferência é mecânica e aparece no storyboard; não bloqueia. Nada é postado (regra 5). |
| 063 | Modelos didáticos para Brasil e jogos (`sets-brasil-games.js`, 2026-11-25) | Nove cenários cartoon usam tempo absoluto e funções puras por quadro: confluência, dunas/lagoas, Plano Piloto, física veicular, avião, perseguição, rotinas, clima e guia de regiões. Registrados no catálogo comum e carregados em vertical/wide. As reconstituições e o guia esquemático são identificados; imagens oficiais do jogo e documentos históricos permanecem mídia de fonte, com `.license.json`. A validação de catálogo passou em seis testes; a revisão dos quadros integra o fluxo de cada episódio. |
| 064 | Zoom local opcional nos mapas (2026-11-26) | `map_max_zoom` mantém o limite anterior de 1,6 por padrão e permite ampliar a base em episódios que alternam travessias continentais e cidades próximas. O limite chega ao `map-v1` pelos dados da composição; os cinco mapas do lote 4 usam 12. Evita que um `span_km` local seja silenciosamente limitado a centenas de quilômetros. O satélite pode ficar mais suave nessa aproximação; rótulos, fotos e rotas seguem vetoriais. Testes de serialização e sincronização da composição passaram para os dois limites; enquadramento deve ser conferido nas prévias. |
| 065 | Cabine de elevador em queda (`sets-elevador.js`, 2026-11-30) | Cenário `elevador-cabine` para vídeos de física: quatro estados como funções puras do tempo (descida, queda livre com flutuação, pulo contra o teto, parada brusca) controlados por cinco ações do catálogo comum (`descer`, `soltar`, `vetor`, `pular`, `parada`). O Palito é desenhado pela própria cena (rig de IK de dois ossos, mesmo traço do apresentador) e o apresentador do roteiro fica estacionado fora de quadro (`spots.frente` em y=1800). `sets.py` valida ordem, repetição e folgas mínimas entre estados antes do render; o quadro expõe `data-*` para teste. Modelo ilustrativo e normalizado (rótulo km/h não é medição). Ficha `familias/elevador-queda.md`; testes em `tests/test_elevador.py` e `tests/test_repertorio.py`. |
| 066 | Mapa novo `map-v2` (etapa 5 replanejada, 2026-12-07) | `map_engine: "v2"` troca o chão do formato `map` pela Terra inteira (`earth.js`: projeção ortográfica por pixel em canvas, texturas NASA Blue Marble com batimetria em níveis, oceano turquesa). Dados seguem em px do recorte e viram lon/lat no template. Territórios vetoriais do Natural Earth (`geo.vector_shapes`) desenhados como peça (sombra, lateral, brilho, topo, contorno), com cor, listras ou bandeira desbotada (`flags.py`: Commons, cache no projeto com `.license.json`; `studio geo flags` com rede, storyboard/render offline avisam `bandeiras_faltando`). Cascata pela fala, foco/apagado, setas e leque tracejado, marcadores (valor, coroa, "?" e X), pódio, mancha geodésica com seta de velocidade, clones com contador, recorte na rota e borrão de movimento automático. `mapform.check` recusa campos do v2 no v1; `idle_gaps` acusa `mapa_parado`; `studio repertorio --id mapa:v2` gera a ficha do contrato. O SEEK do storyboard refaz a busca quando `__hf.buildReady` resolve. Testes em `tests/test_mapv2.py`. |
| 008 | Laya adiada para Fase 4 | Requer torch + modelo 0.8B por padrão, PT-BR ~0.50 em benchmark próprio do projeto, não reduz tokens por si. Só entra após benchmark com golden set. |
| 009 | Versões fixadas e atualização deliberada | HyperFrames é pré-1.0 com releases quase diárias. |
| 010 | `AGENTS.md` como fonte única; `CLAUDE.md` importa | Evita divergência entre Codex e Claude Code. |
| 012 | GSAP 3.15.0 embutido na imagem (`/opt/vendor`) e copiado para `vendor/` de cada composição | Templates do HyperFrames carregam GSAP de CDN; render precisa ser offline e reprodutível. |
| 013 | Telemetria desligada (`HYPERFRAMES_NO_TELEMETRY`, `DO_NOT_TRACK`, `HF_HUB_DISABLE_TELEMETRY`) | Processamento local, sem envio de uso. |
| 014 | Loudness medido com `ebur128` (não `loudnorm`) | Medição pura é ~várias vezes mais rápida; `loudnorm` fica para a normalização no render. |
| 015 | Proxy nunca amplia (altura ≤ 540 e ≤ original) | Original de 360p virava 540p à toa (176 s). |
| 011 | Wrappers `.cmd` no host (`.\studio`, `scripts\test.cmd`) + `studio doctor` no container | Host só precisa de Docker. `.cmd` roda em PowerShell sem depender da ExecutionPolicy. |

## Direção audiovisual e receitas (2026-11-27)

`agent-skills/direcao-audiovisual` contém o método, seis receitas editoriais, inventário de suporte e fontes.
`plan/direction.json` é um contrato de planejamento complementar ao roteiro, validado por `studio direcao`
(`src/studio/direction.py`): cenas/ordem, receitas, âncoras textuais e intervalos previstos em ms inteiros.
O comando é somente leitura e não altera `script.json`, fila, cache ou render. Não registra receitas como
novos tipos de cena. Estrutura válida, lacunas técnicas e aprovação visual são resultados separados;
limitações declaradas ou intervalos sem plano impedem prontidão. Áudio real/layout continuam pendentes.
Skills por função orientam o agente principal; revisão independente de escopo limitado complementa o QC.
Parte 2: seis cenários `motion-*` em `shared/sets/sets-motion.js`, sem segundo renderer ou dependência nova.
`src/studio/motion.py` valida parâmetros tipados/ações e fornece `studio motion list|demo|compare`.
`SetEvent.offset_ms` é o tempo local inteiro; âncoras são resolvidas da voz. `SetCameraMove` move mundo e
personagem juntos, mantendo cabeçalho sobreposto fora da câmera. `Guide.reach` usa IK do braço direito;
`afterGuide` posiciona o objeto com a mão do mesmo frame. Estados puros por tempo permitem seek fora de ordem.
Galerias isoladas em `.data/auditorias/motion-parte2`, temporários em `/scratch/motion`, cache por conteúdo
e hashes do código/mídia/origem. Evidência inclui MP4, quadros do MP4, tempos e testes de geometria/seek.
Os componentes não incluem atlas/globo, física geral, morph arbitrário ou composição `map` com `set`.

Correção de cobertura (2026-11-28): as etapas 1/2 foram reabertas. `studio repertorio`
(`src/studio/repertorio.py`) consulta a fonte `sets.catalog()` para antigos e novos, acrescentando relações
editoriais e exemplos derivados dos demos existentes, sem outro registro de ações. `broll` expõe essas
relações e `direcao` informa os recursos do roteiro real. Associações preliminares e testes de montagem
não representam aprovação artística de todo o acervo. Módulos fora de `set` mantêm auditoria pendente.

Continuidade dessa evolução: `PLANO_EVOLUCAO_AUDIOVISUAL.md` define objetivo/escopo/critérios;
`EVOLUCAO_AUDIOVISUAL.json` registra cobertura por ID, provas e próximo bloco. `studio evolucao status`
verifica inventário/fontes e pendências; `--verificar-fechamento` retorna erro enquanto faltam critérios
de E1/E2. Inicialização preserva estado existente. O controle também verifica variantes, arquivos reais
vendorizados, entregáveis transversais e ordem de E3/E4/E5. É rastreio estrutural, não avaliação artística
automática, e não cria outro registro executável de componentes.

## Versões fixadas

| Componente | Versão | Onde |
|---|---|---|
| Imagem base | `node:22.23.5-bookworm-slim` | `docker/studio/Dockerfile` |
| FFmpeg/ffprobe | BtbN `n8.0.1-66-g27b8d1a017` (sha256 verificado) | idem |
| Chromium | pacote Debian bookworm | idem |
| chrome-headless-shell | `158.0.8127.36` | idem |
| HyperFrames CLI | `0.9.74` | idem (`HYPERFRAMES_VERSION`) |
| Python | 3.11 (Debian bookworm) | idem |
| faster-whisper | `1.2.1` (ctranslate2 4.9.0) | `docker/studio/requirements.txt` (lock completo em `requirements.lock`) |
| pydantic | `2.14.4` | idem |
| GSAP | `3.15.0` | Dockerfile (`GSAP_VERSION`) |
| yt-dlp | `2026.10.26` (+ `yt-dlp-ejs 0.8.0`) | `requirements.txt` / `requirements.lock` |
| kokoro-onnx | `0.6.1` (+ `soundfile 0.13.1`, `espeakng-loader 0.2.4`) | `requirements.txt` / `requirements.lock` |
| Kokoro-82M | `v1.0` (onnx + voices) | volume `/models/kokoro`, sha256 no ADR-034 |
| NASA Blue Marble NG | julho/2004, `world.topo` 500 m/px (blocos B1, C1) + mundo 2 km/px | `/models/geo`, sha256 em `manifest.json` (ADR-042) |
| Natural Earth | 10m (países, terra, litoral, mares, cidades) | `/models/geo/<tema>/data.shp` (ADR-042) |
| Blocos do registro HyperFrames | 39 itens via `hyperframes add` 0.9.74 (2026-11-23), hashes em `hyperframes.lock.json` | `templates/hyperframes/blocks/` (ADR-051) |
| KaTeX | `0.16.22` (npm, MIT) | `templates/hyperframes/shared/vendor/katex/` (ADR-060) |
| OpenCV (headless) | `4.11.0.86` | `requirements.txt` / `requirements.lock` |
| Detector de rosto | YuNet `face_detection_yunet_2023mar.onnx` (sha256 verificado, 230 KB) | Dockerfile (`YUNET_URL`) |
| Modelos Whisper | `Systran/faster-whisper-large-v3` (2,88 GB), `large-v3-turbo` (1,51 GB) | volume `models` |

## Riscos conhecidos

- **Desempenho de CPU:** `large-v3` em CPU int8 pode ficar perto ou abaixo do tempo real neste Ryzen 5700U. Medir antes de prometer prazos.
- **RAM:** Chrome headless + FFmpeg + Whisper large-v3 simultâneos podem passar de 8 GB. Pipeline é serial.
- **HyperFrames pré-1.0:** APIs/flags podem mudar entre versões. Atualizar só com teste de fumaça.
- **Disco:** imagens Docker, modelos e `/scratch` ficam no VHDX do Docker no C: (≈60 GB livres); projetos ficam no D: (≈66 GB livres).
- **I/O do bind no D:**: leitura de mídia passa pela ponte Windows→Linux. Medir throughput de leitura com um vídeo real na Fase 1.
- **Alucinação do Whisper** em silêncio ("Obrigado.") e caudas repetidas: filtrar com VAD e silêncio final.
- **TTS local existe** no HyperFrames 0.9.74 (`hyperframes tts`, Kokoro-82M) — correção da análise inicial. Qualidade em PT-BR a avaliar na Fase 3.
- **Parakeet** (`hyperframes models install parakeet`) é candidato a transcritor mais rápido em CPU; avaliar contra turbo na Fase 1/4.
- **Modo batched do faster-whisper** acelera 2,2× mas gera segmentos de ~30 s e usa 5,8 GB de RAM; não adotado por ora.
- **Legenda com destaque palavra a palavra**: escala > 1,05 faz a palavra encostar na vizinha (visto no smoke).

## Medições no notebook-alvo (Ryzen 7 5700U, 16 GB, VM Docker 10 GB)

Vídeo de teste: `enem-matematica` — 29:17, 640×360 AV1 29,97 fps (VFR), AAC 44,1 kHz estéreo, 48 MB (terceiros, `test-only`).

| Medição | Resultado | Data |
|---|---|---|
| Build da imagem `studio` (do zero) | 355 s, imagem 3,82 GB | 2026-11-21 |
| `studio doctor` | OK (todas as verificações) | 2026-11-21 |
| Download large-v3 / large-v3-turbo | 2,88 GB em 179 s / 1,51 GB em 86 s | 2026-11-21 |
| `ingest` 29 min (1ª execução, versão inicial) | 285 s: probe 1 s, áudio 8 s, loudnorm 97 s, proxy 540p 176 s | 2026-11-21 |
| `ingest` repetido (cache) | 2 s | 2026-11-21 |
| Transcrição 2 min PT-BR, large-v3 int8, beam 5, 8 threads | 585 s (4,88× tempo real), RAM 3,1 GB, carga 28 s | 2026-11-21 |
| idem, large-v3 batched 8 | 270 s (2,25×), RAM 5,8 GB, 6 segmentos, concordância 0,90 | 2026-11-21 |
| idem, large-v3-turbo | 129 s (1,08×), RAM 1,7 GB, carga 11 s, concordância 0,85 | 2026-11-21 |
| Render HyperFrames 10 s 1080×1920, `standard`, 4 workers | 28,8 s (2,9× tempo real), RAM filhos 567 MB, 0,85 MB | 2026-11-21 |
| `ingest` 29 min (versão final: ebur128 + proxy sem ampliar) | loudness 15 s (antes 97 s), proxy 360p 111 s (antes 176 s) | 2026-11-21 |
| Transcrição completa 29 min, large-v3-turbo | 1758 s (1,00× tempo real), 924 segmentos, 5074 palavras | 2026-11-21 |
| Legendas large-v3 dos 3 cortes (44 + 36 + 64 s, com margem) | 197 + 208 + 320 s (4,4–5,7× tempo real) | 2026-11-21 |
| `draft` de 1 corte de 43 s | assets FFmpeg 29 s + render HyperFrames 116 s (2,7×) + QC; 22 MB | 2026-11-21 |
| `engenho-cajaiba` (22:36, 640×360 H.264 30 fps, direitos confirmados): ingest | 2,3 min (proxy 117 s) | 2026-11-21 |
| idem: transcrição completa large-v3-turbo | 1529 s (1,13× tempo real), 459 segmentos, 4137 palavras | 2026-11-21 |
| idem: legendas large-v3 dos 3 cortes (25 + 43 + 44 s) | 236 + 250 + 188 s | 2026-11-21 |
| idem: `draft` dos 3 cortes com loudnorm 2 passadas | render 85 + 140 + 129 s; QC OK nos 3 (−14,1 a −14,5 LUFS) | 2026-11-21 |
