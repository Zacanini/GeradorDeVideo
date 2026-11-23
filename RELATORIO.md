# Relatório do estúdio — 2026-11-23

Estúdio local de vídeo operado por agentes (Claude Code / Codex). O agente decide (roteiro, cortes, direção) e a CLI
`.\studio` executa tudo em Docker, de forma determinística, com cache por hash. Não usa GPU nem APIs pagas.

## Em que fase estamos
| Fase (blueprint) | Situação |
|---|---|
| 0 — Fundação (Docker, CLI, doctor, skills) | ✅ concluída |
| 1 — Cortes de vídeo longo (long-to-shorts) | ✅ ponta a ponta, testada em 2 vídeos reais |
| 2 — Acabamento (legendas, áudio, rosto, cor, B-roll, QC) | ✅ concluída |
| 3 — Produção do zero (roteiro, narração, motion) | 🟡 **fase atual**: formatos prontos; falta o boneco em vertical e wide |
| 4 — Otimização (benchmarks, A/B, métricas, Laya) | ⏳ não iniciada |

## O que a aplicação já faz

### 1. Cortes de vídeo longo → shorts verticais
- `fetch` baixa por URL (yt-dlp, até 4K vertical) ou `new --source` usa um arquivo local.
- `ingest` e `transcribe`: Whisper large-v3-turbo no vídeo todo (~1× a duração). Depois `captions` roda o large-v3,
  mais preciso, só nos cortes.
- `candidates` pré-seleciona trechos pela energia vocal e pela densidade de fala. O agente lê o resumo e escolhe.
- `draft` monta cada corte:
  - 9:16 com blur-fill ou enquadramento por rosto, decidido cena a cena;
  - legenda em 3 estilos (word-highlight, karaokê, minimal) e marca por arquivo;
  - loudnorm em 2 passadas (−14 LUFS) e trilha com ducking;
  - QC automático (zonas seguras medidas no Chrome).

### 2. Polimento de short cru (short-polish)
- Corta pausas e silêncios.
- Punch-in nas emendas.
- Cor leve automática e look por marca.
- Áudio limpo.
- B-roll licenciado.
- Callouts animados: lower-third, palavra-chave, contador.
- Cobre a legenda gravada no original.
- `compare` gera o antes/depois lado a lado.

### 3. Vídeos do zero (brief-to-video)
- **Fluxo:** roteiro por cenas com fontes (`plan/script.json`) → `storyboard` (revisão barata) → `narrate` → `produce`.
- **Formatos:**
  - **vertical** (`explainer-v1`, shorts): título, kinetic, bullets, stat, quote, imagem, comparação.
  - **wide** 16:9 (`documentary-v1`, YouTube 3–15 min):
    - capítulos renderizados com cache cada um;
    - timeline, gráfico, mapa por imagem;
    - fotos do Commons em Ken Burns com grão e vinheta.
  - **map** (`map-v1`, short "câmera sobre o mapa"):
    - satélite NASA 500 m/px do globo inteiro;
    - rotas com ícones temáticos (tropas, elefantes…) e clima (chuva, neve, tempestade);
    - batalhas, cartões de imagem e datas;
    - legenda word-highlight e trilha que sobe no fechamento sincronizado com a última frase.
  - **stage** (`stage-v1`): só o boneco num palco escuro, para testar animações e fazer vídeos de fala.
- **Checagem antes do render:** o storyboard devolve `layout_problems` (sobreposições, fora do quadro). Corrige-se antes de gastar render.
- **Mídia:**
  - imagens do Wikimedia Commons (`images search/get`) e trechos de filmes e séries, com origem registrada;
  - 12 trilhas CC BY (Kevin MacLeod) por clima;
  - efeitos sonoros sintetizados.

### 4. Voz (Kokoro, local)
- Vozes pt-br: `pf_dora`, `pm_alex`, `pm_santa`. Chatterbox e Qwen foram testados e removidos.
- **Novo — prosódia:**
  - a fala é sintetizada frase a frase;
  - pergunta um pouco mais lenta, exclamação mais viva, frase curta de impacto mais pausada;
  - pausas medidas (`.` < `?` < `...`);
  - micro-variação de ritmo, e a última frase do vídeo fecha devagar;
  - `mood` por cena ajusta velocidade e pausas.

### 5. Apresentador — boneco palito (v3, nesta sessão)
- Entra em todo vídeo do zero. Nunca entra em cortes nem no short-polish.
- **Corpo:**
  - um traço só, em curva; antebraço e cabeça seguem com atraso; o tronco compensa o braço levantado;
  - pernas com IK, caminhada sem deslizar;
  - 16 ações: falar, apontar, acenar, pensar, dar de ombros, susto, comemorar, apresentar, segurar dois objetos, contar, dançar, agachar, chutar, correr…
- **Sem tremor parado:** a aceleração mediana da mão caiu de 7,3 para 1,7 px/quadro. Com o braço parado, o pico caiu de 25 para 3,7 px.
- **Rosto:**
  - boca com abertura e largura tiradas do áudio (i/e esticam, o/u arredondam), adiantada 1 quadro;
  - sobrancelhas sobem na ênfase da fala;
  - expressão pelo clima da cena (alegre, empolgado, curioso, tenso, sério, triste) e pela ação.
- **Objetos:** saem da mão e voam (fórmulas, números) ou ficam na mão (emoji); símbolos ? ! ♪ ✨.

## Qualidade e números
- 98 testes automáticos passando.
- Render no notebook (Ryzen 5700U, sem GPU):
  - short de mapa de 67 s ≈ 3,5 min;
  - stage de 53 s ≈ 73 s;
  - cortes ≈ 2–3× a duração.
- Projetos de referência:
  - `anibal-alpes` (map, aprovado);
  - `boneco-teste` (stage, v3);
  - `jogo-imitacao` (5 cortes prontos);
  - `enem-matematica` e `engenho-cajaiba` (cortes).

## Próximos passos (ordem sugerida)
1. ✅ **Boneco nos formatos vertical e wide** (feito: diretor comum, sons do boneco):
   - diretor automático: pergunta → pensar; número → sai da mão; imagem → aponta; final → comemora;
   - posição segura em relação à legenda e aos textos;
   - checagem de layout.
2. **Fechamento sincronizado e `layout_check`** também no vertical e no wide (hoje só no map).
3. **Matemática** — template "câmera sobre números": reta numérica, plano cartesiano, fórmulas saindo da mão do boneco, passo a passo de contas.
4. **Cena de "trecho de vídeo"** nos formatos do zero, para vídeos sobre filmes, por exemplo Turing/Enigma com cenas de "O Jogo da Imitação".
5. **Voz:**
   - dicionário de pronúncia (nomes próprios, siglas);
   - mistura de vozes Kokoro para um timbre próprio do canal.
6. **Render:**
   - prévia rápida em qualidade draft;
   - testar 8 workers;
   - storyboard do stage com mini-sequências para julgar a caminhada.

## O que ainda vai contemplar (Fase 4 e além)
- Benchmarks (Laya na seleção de cortes, Parakeet como transcritor mais rápido).
- Biblioteca de exemplos anotados, A/B de templates, métricas de produtividade e qualidade.
- Publicação assistida: título, descrição, capítulos e miniatura. Publicar sempre com aprovação humana.
- Interface só se o terminal virar o gargalo.

## Riscos e limites atuais
- **Sem GPU:**
  - não dá para treinar ou ajustar o Kokoro;
  - render e transcrição dependem da CPU.
- **Kokoro não tem controle real de emoção.** A expressividade vem de ritmo, pausas e escrita (pontuação, frases curtas). Exagero soa artificial; por isso o `mood` é sutil.
- **HyperFrames é pré-1.0.** Atualizar só com teste de fumaça.
