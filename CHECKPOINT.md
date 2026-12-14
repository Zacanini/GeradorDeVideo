# Checkpoint — ATUAL: mapa novo (etapa 5) a partir de vídeos de referência
**(2026-12-07, Claude Opus 5.5 — Claude Code)** · Troca de agente: GPT — Codex (evolução, até 2026-11-29) e
Claude Opus — Claude Code (produção, 30/11–05/12) → Claude Opus 5.5 — Claude Code.

> Este bloco vale mais que todos os de baixo, que são histórico.

## 2026-12-13 — RunPod (GPU alugada): passo 1 em andamento (Claude Opus 5.5 — Claude Code)
- Guerra do Paraguai: longo + 5 cortes prontos; o usuário posta ele mesmo.
- Próximo vídeo: ~30 min, CINEMATOGRÁFICO, história do Brasil, pouco mapa, Palito só em pontas. Tema a definir
  (Canudos foi RECUSADO: "pouco engajante"). Disco: ele vai mover vídeos antigos para o Google Drive.
- RunPod autorizada (AGENTS regra 8). Plano em 5 passos: (1) conexão, (2) teste cego de vozes (Qwen3-TTS,
  Chatterbox Multilingual, F5 pt-br × Kokoro), (3) medir render nuvem × notebook (`--browser-gpu` e `--gpu`/NVENC
  na nuvem; no PC é `--no-browser-gpu`), (4) ferramentas de GPU — INDISPENSÁVEIS para o usuário: ampliação de fotos
  (Real-ESRGAN), profundidade 2.5D (Depth Anything), clipes curtos (Wan2.2), Whisper na GPU, (5) produzir.
- Feito no passo 1 (sem custo, nada publicado): `studio nuvem` (`src/studio/nuvem.py`, API REST v2 conferida na doc;
  Pod nasce com `stopAt`; `desligar` apaga o Pod e recusa se há resultado não trazido), `tests/test_nuvem.py`,
  `docker/cloud/` (estúdio + sshd), workflow manual `.github/workflows/imagem-nuvem.yml` (monta e publica no GHCR
  privado). `openssh-client rsync` entraram no Dockerfile do estúdio: a imagem local precisa ser reconstruída.
- Plano fixo: `PLANO_RUNPOD.md` (fases 0–5). Push feito (repo é PÚBLICO); workflow montou
  `ghcr.io/zacanini/video-studio-nuvem:latest`, que saiu PÚBLICO (só ferramentas, sem código nem segredo) → não
  precisa de credencial de registro na RunPod.
- FASE 1 FEITA (2026-12-13 22:41–22:57 UTC, RTX A4000 a US$ 0,25/h ≈ US$ 0,07): ligar → SSH → enviar →
  `rodar -- doctor` → trazer → desligar funcionou; a conta ficou sem máquinas. Medições: NVENC funciona (h264/hevc/av1);
  cota real de CPU = 6,8 (o `nproc` mostra 80 da máquina hospedeira; escolher placa com muitos vCPU para render, ex.
  RTX 3090 com 32+); RAM 34 GB no container. `enviar` levou 7min40 (upload lento de casa; `library/` = 354 MB).
  Corrigido na imagem da nuvem: link do chrome-headless-shell para o root e STUDIO_THREADS pela cota do cgroup.
  Comandos da nuvem precisam de `STUDIO_NETWORK_MODE=bridge` (o estúdio roda sem rede por padrão).
- Disco fixo ADIADO (usuário concordou: só quando a produção justificar). `enviar` agora manda o código sem
  library/ e só a mídia citada no plano; trilhas com link público são baixadas na fonte (hash conferido). 19 s.
- FASE 2 RODADA (2026-12-13 23:39–23:48 UTC, RTX 4090 a US$ 0,89/h ≈ US$ 0,13): referência = voz do PRÓPRIO
  usuário (`projects/teste-vozes-gpu/ref/`, original em `inbox/minha-voz.m4a`). Motores: Qwen3-TTS 1.7B custom,
  design e clone; Chatterbox Multilingual (clone); F5-TTS pt-br (firstpixel, clone); Kokoro pm_santa de referência.
  Instalar cada motor leva ~15 s e gerar 5 frases ~1 min. Correções no Pod: Chatterbox precisa `setuptools<81`;
  F5 precisa das libs compartilhadas do FFmpeg (libavcodec59 etc.) — levar para a imagem/script.
  Cegos em `projects/teste-vozes-gpu/cego/voz-A..F.mp3` (mesmo volume); gabarito em `gabarito.json` (não revelar
  antes da escolha). Enviados ao usuário.
- ESCOLHA (gabarito A=qwen-clone, B=kokoro, C=qwen-design, D=f5, E=qwen-custom, F=chatterbox): vencedor técnico =
  Qwen3-TTS clone (A), mas com outro timbre (ver MEMORY, gosto). PRÓXIMO proposto: rodada 2 = "desenhar e congelar"
  — Qwen VoiceDesign gera ~6 timbres por descrição; cada um vira referência fixa e é clonado nas 5 frases (voz
  estável em 30 min); usuário escolhe. ~US$ 0,15. Pedir ok antes.
- Usuário ampliou: 6 vozes = 1 por Palito (com sotaque regional sugerido) + narrador geral; APROVOU elenco com 2
  versões cada (sotaque × neutro; narrador grave × caloroso). RODADO 2026-12-14 00:31–00:42 UTC (RTX 4090,
  ≈ US$ 0,16; nuvem acumulada ≈ US$ 0,34). Script `docker/cloud/vozes/elenco.py` (VoiceDesign → ref congelada →
  Base clona). Cegos em `projects/teste-vozes-gpu/cego-elenco/<persona>-1|2.mp3`; gabarito em
  `gabarito-elenco.json` (não revelar antes). Inteligibilidade Whisper 0,90–1,00. `rsync` agora com
  `--omit-dir-times --no-perms` (código 23 no disco do Windows travava o `desligar`).
- RESULTADO: as 12 vozes desenhadas saíram TODAS com sotaque de Portugal (o VoiceDesign puxa para PT-PT; o clone
  copia o sotaque da referência — a voz A, clonada da voz brasileira do usuário, saiu brasileira). Decisão: referências
  de VOZES BRASILEIRAS REAIS. Usuário autorizou baixar do LibriVox (domínio público): 13 candidatos recortados
  (10–16 s, frases inteiras, com .txt e .license.json) em `library/voices/elenco-candidatos/` (cópias para ouvir em
  `ouvir/`), da Antologia Brasileira vol. 1. Enviados ao usuário para o elenco (mlaura e rachel-moraes sem trecho).
- Usuário NÃO gostou das vozes do LibriVox (leitura lenta, ~125 palavras/min). Mandou 6 reels de referência
  (`projects/ref-vozes-reels/`; estilo: reels 1–5 ~215 palavras/min sem pausas, bom para shorts; reel 6 contação de
  história ~174 palavras/min com pausas antes das revelações e muita variação de tom = modelo do vídeo longo).
  Informou que os DONOS AUTORIZARAM o uso das vozes, com a condição de variar um pouco (registro em
  `plan/consentimento.json`). Rodado 2026-12-14 02:08–02:40 UTC (4090, ≈ US$ 0,47; ~17 min ociosos porque o meu
  acompanhamento falhou — criado `studio nuvem esperar`, que espera o processo acabar). Demucs separou a voz da
  música; rubberband com formantes deslocados fez 2 variações (grave/aguda) por reel; Qwen3-TTS Base clonou nas 3
  frases. Áudios em `projects/ref-vozes-reels/ouvir/reelN-grave|aguda.mp3`, enviados. Nuvem acumulada ≈ US$ 0,81.
- PRÓXIMO: usuário escolhe vozes por personagem; atualizar a bíblia (com ok) e integrar o Qwen3-TTS clone ao
  `narrate` pela nuvem (refs congeladas em `library/voices/`).

## MADRUGADA 2026-12-12 — modo autônomo, 1º vídeo longo (Claude Opus 5.5 — Claude Code)
- Tema aprovado: `historia-guerra-paraguai-longo`, wide 16:9, "3 países contra 1: a guerra que desenhou a fronteira
  do Brasil". Roteiro gerado por `projects/historia-guerra-paraguai-longo/plan/build_script.py` (fonte única; editar
  lá e rodar `python -I build_script.py`): 90 cenas, ~1.850 palavras, 7 capítulos, papéis de retenção, checklist,
  stamps, zonas históricas (faixa Apa–Branco), bandeira imperial via `flag_files`. Imagens: `plan/picks1.json`.
- Subagentes: camadas 1–2 FEITAS (commits 2a4bc86, e9c9984). Camadas 3–4 (motor + revisar) e mapa v2 16:9 no wide
  (+ `zones`, `flag_files`) em andamento por subagentes.
- Depois: narrate → storyboard → prévia → revisão → final → pacote → cortes curtos do longo.
- (2026-12-12 01:25, Claude Opus 5.5 — Claude Code) PAROU POR LIMITE DE USO. Estado: roteiro + `direction.json`
  válidos (`studio direcao` estrutura_ok); 39 imagens conferidas em `previews/folha-midia.png` (a imagem do "tratado"
  do Commons era o de 1882 → trocada por `tratado-ilustracao.png`, ilustração própria marcada como tal); pronúncias
  novas em `prosody.PRONUNCIA` (não commitadas). `studio narrate` rodou em segundo plano numa versão anterior do
  roteiro (cache por texto: rodar de novo). Subagentes do motor (camadas 3–4: commits 22b3047, 21890f5; mapa v2 16:9 +
  `zones`/`flag_files`) podem ter deixado mudanças NÃO commitadas: conferir `git status` e os relatórios antes de
  seguir. Retomar: `studio narrate` → `studio storyboard` (wide) → conferir mapa 16:9 → prévia → revisão → final →
  pacote → cortes curtos. Faixa Apa–Branco é aproximada (borda sul = fronteira atual do Apa).
- (2026-12-12 03:00, Claude Opus 5.5 — Claude Code) Retomado. Camadas 3–4 FEITAS (componente
  `shared/retention.js`, `revisar._retencao`; commits 22b3047…f9dfccb). Mapa v2 16:9 no wide FEITO (46c4d5e, fc0b22e;
  `zones`, `flag_files`; render ~6,6 s por s de mapa, com cache). Pendências do motor: 2 linhas no `brief.py`
  (sons do cartão/lista e storyboard de retenção no vertical); título da cena 0 aparece atrás do cartão no map-v2.
  Longo: 95 cenas, ~2.030 palavras; narrate + storyboard em andamento.
- (2026-12-12, Claude Opus 5.5 — Claude Code) O Windows Update reiniciou o PC às 03:29 e de novo às 04:29 (o mesmo
  aconteceu em 09/12 às 03:31). Narração completa (782,9 s, em cache); storyboard parou no capítulo 4
  (`storyboard_c00..c04.png`), faltam c05–c07. Retomar: `.\studio storyboard historia-guerra-paraguai-longo`
  (refaz só o que falta por cache) → conferir folhas → prévia.
- (2026-12-12 ~11h, Claude Opus 5.5 — Claude Code) Retomado a pedido. Usuário pediu trilha e efeitos certos (o
  horizontal antigo usava `pad-estudio`, zumbido sintético, e efeitos cartunescos). Feito: `music_cues` (trilha por
  capítulo, faixas igualadas a −20 LUFS) e `sfx_theme: "documentario"` (74dfdaf); legenda do wide com a grafia do
  roteiro, mapa 16:9 abre o zoom até caber marcadores (8261ba2). Roteiro revisado pelas folhas (anacronismo "MS" em
  1864, monumento ≠ retrato, cartões sobre o documento, focos de retrato, lugares falados viram alfinete). Prévia em
  render (`previews/historia-guerra-paraguai-longo_previa.mp4`).
- (2026-12-12 tarde, Claude Opus 5.5 — Claude Code) Prévias: rodada 1 enviada ao usuário; rodada 2
  (`previews/rodada2_previa.mp4`, folha `previews/folha-rodada2-10s.png`) com mapa contínuo (c0b2603) reprovou só
  no crédito sob o punch. Rodada 3 em render com: crédito fora do punch e título da foto escondido durante a ênfase
  central (b5cafea); tratado num quadro 16:9 próprio (`assets/media/tratado-quadro.png`, fonte
  `plan/tratado-quadro.html`) para não ficar sob carimbo/lista; marcador no início do `regancho5`.
  Cortes curtos: `Clip.retention` (cartão de conflito, carimbos, finta/regancho/pergunta/plantio no short-v1, mesmo
  `shared/retention.js`; teste `tests/test_clip_retention.py`). Plano: master LIMPO (caption_style none, copiar para
  `output/<slug>_limpo.mp4`, depois voltar a legenda e reproduzir o final por cache de segmentos) → projeto
  long-to-shorts `historia-guerra-paraguai-cortes` → transcript.json trocado pelas palavras da narração com a grafia
  do roteiro → 5 clips (tempos do longo): abertura 0–30,6; Antônio João 184,9–214,8 + 702,2–716,4 (remove o meio);
  Riachuelo 274,4–311,4; Curupaiti 395,7–435,8 (fecha na pergunta ao público); Hayes 659,7–677,1 + 732,7–752,3.
- (2026-12-12 fim de tarde, Claude Opus 5.5 — Claude Code) Rodada 3: QC limpo (`previews/rodada3_leve.mp4` enviada;
  folha `previews/folha-rodada3-10s.png`). `studio revisar` = "revisar" (178 itens, quase todos heurísticas de short:
  "fala fora do mapa", trechos parados de 5–10 s em pinturas). Reais e pendentes: 4 trechos > 90 s sem regancho
  (0–162, 234–353, 353–460, 653–783; cap. 7 sem regancho) e a última cena sem a assinatura "Esse foi mais um vídeo
  do Universo Palito!" — ambos mudam a narração (novo render completo, ~1,5 h). Já corrigidos no roteiro sem mudar a
  fala (entram no final): climas de finta-um/antonio-joao-hoje, palavras `at` não achadas, `route_at` de Cerro Corá,
  título "balões" (2 linhas se sobrepunham). Regra das 3 rodadas atingida: final ESPERA o ok do usuário.
- (2026-12-12 noite, Claude Opus 5.5 — Claude Code) Usuário pediu "mais uma rodada". FEITO: 4 reganchos novos
  (regancho-aposta, -sul, -cilada, -juiz; nenhum trecho > 90 s, cap. 7 coberto) e a assinatura na cena `cta`. Final
  QC ok; `studio revisar --final` só com heurísticas de short e a velocidade 1.0 (mantida). Pacote do longo:
  miniatura 16:9 (`output/miniatura.jpg`), capítulos na descrição, créditos agrupados por licença (ef10bdf).
  BUG ACHADO E CORRIGIDO (0abaf65): a legenda perdia a 1ª palavra de quase toda cena (91 de 2.105 no longo; afeta
  todos os formatos, vídeos antigos também). Longo re-renderizando com a legenda certa
  (`.\studio produce historia-guerra-paraguai-longo`; o mestre limpo não muda).
  Cortes: projeto `historia-guerra-paraguai-cortes` (fonte `inbox/historia-guerra-paraguai-limpo.mp4`, mestre sem
  legenda); plano e legendas gerados por `projects/historia-guerra-paraguai-longo/plan/cortes_plan.py` (rodar no
  container; tempos por id de cena, `pad_out_ms` 0 para não vazar a fala seguinte, números por extenso repartidos em
  palavras). 5 clips em `output/` com QC ok e quadros conferidos (abertura 30,6 s; antonio-joao 45 s; riachuelo
  37 s; curupaiti 40 s; hayes 55 s); cópias leves em `leves/` enviadas. Carimbo do short-v1 centrado sob o título
  (a1d2bfa). Final novo com a legenda certa: QC ok, 817,1 s (render 3443 s); cópias em `previews/final_leve.mp4` (720p) e `previews/final_celular.mp4` (540p, enviada). (2026-12-13, Claude Opus 5.5 — Claude Code)
  PRÓXIMO: só postar, com o ok do usuário (longo + 5 cortes; textos em `output/publicacao.md`).

## AGORA: ganchos/engajamento + vídeo longo (2026-12-11, Claude Opus 5.5 — Claude Code)
- Feito: análise do export do YouTube (28 dias) e de 4 referências (`projects/ref-gancho-1..4`, test-only, com
  transcrição e `previews/folha-3s.png`). Diagnóstico, regras e lacunas do motor em
  `agent-skills/engajamento-shorts/references/ganchos-referencias-2026-12.md` (skill ainda não alterada).
- Rede: `studio fetch` falhou por DNS com a rede padrão; funcionou com `$env:STUDIO_NETWORK_MODE="bridge"`.
- PRÓXIMO PASSO (decisão do usuário): (1) passar as regras para as skills e o `revisar`; (2) motor: `hook_card`,
  checklist acumulado, carimbo de data, pausa de pergunta; (3) refazer 2 shorts fracos (pena×martelo, vombate) e
  comparar retenção; (4) piloto longo "Como o Brasil virou o Brasil — em mapas" (wide + map v2 em 16:9).

## Situação
- **LOTE DE 15 EM PRODUÇÃO (2026-12-08, Claude Opus 5.5 — Claude Code):** temas aprovados; brief, regras e lições em
  `.data/lote-2026-12-08/brief.md`. **UM agente produtor por vez** (correção do usuário) + um `fila run`. Revisão das
  prévias: o orquestrador faz (`studio revisar` + folha de quadros), sem agente revisor extra.
  - Nvidia: FINAL + pacote prontos. Rio: prévia aprovada, final na fila. Japoneses: cena "resposta" reenquadrada
    (Brasil+EUA), final na fila (conferir essa cena na folha do final). Cripto: rodada 2 na fila (prévia).
  - (2026-12-10, Claude Opus 5.5 — Claude Code) FINAIS aprovados (9): Nvidia, Rio, Cripto, Paraguai, Italianos,
    Guianas, Japoneses, Brasil×Argentina, Independência. Na fila: finais Amazonas e Neve; prévia peso do ar.
    Produtores: Sertão (12) e raios (14). Falta começar: mar salgado (15). Correções do motor map v2 nesta rodada:
    bandeira por pedaço (ultramar), enquadramento pelo antimeridiano, cta_box conta como novidade, alucinação do
    Whisper no fim sai da legenda, fechamento conta letras. O limite de 5 h estourou 3 vezes: produtores com teto
    de ~100 mil tokens.
    (2026-12-10 01:35, Claude Opus 5.5 — Claude Code) BUG do vertical corrigido: foto da pilha (explainer-v1) entrava no
    tamanho natural e só o canto superior esquerdo aparecia. Cripto e Nvidia voltaram à fila para refazer o final;
    peso do ar aprovado na prévia, final na fila. Produtores: raios (14) e mar salgado (15).
    (2026-12-10 02:20, Claude Opus 5.5 — Claude Code) PAUSA PARA DESLIGAR O PC. Para retomar:
    1. Abrir o Docker Desktop (C:\Users\Matheus\AppData\Local\Programs\DockerDesktop\Docker Desktop.exe) e rodar
       `.\studio fila run --esperar 21600` em segundo plano: os pedidos pendentes estão salvos em `.data/fila/*.json`
       e um render interrompido recomeça do zero (voz e storyboard ficam em cache).
    2. Pendentes na fila: finais de peso do ar, Cripto e Nvidia (refazer por causa das fotos e da pronúncia).
       Neve: final pronto (conferir folha). Sertão: prévia saiu LIMPA, conferir folha e mandar o final.
    3. Mar salgado: produtor TERMINOU, prévia na fila (conferir fórmula com acento e "+90%" do RN, dado de 2007).
    3b. Produtor interrompido: raios (`ciencia-raios-brasil`). O trabalho
       está em `projects/<slug>/plan/` (script, narration, direction, notas-producao.md). Retomar com produtor novo
       que leia as notas e siga até storyboard limpo + `fila add`.
    4. Depois: revisar cada prévia/final, aprovar e fechar o lote.
    (2026-12-11 19:55, Claude Opus 5.5 — Claude Code) RETOMADO. Finais aprovados: + Neve, + Peso do ar (10 no total
    com Amazonas pendente de conferir a folha). Na fila: finais Cripto, Nvidia (pronúncia "Êni vídia"), Sertão;
    prévias mar salgado e raios (storyboard limpo, fechado por mim após o produtor cair por erro de conexão).
    (2026-12-11 20:50, Claude Opus 5.5 — Claude Code) LOTE 2026-12-08 CONCLUÍDO: 15/15 finais aprovados, com pacote
    (capa + textos) em `projects/<slug>/output/`. Nada publicado: publicação só com o ok do usuário.
    Melhoria possível (não feita): raios é o mais fraco no visual (2 fotos; explicação só com marcadores, o map v2
    não tem nuvem em corte). Alterações de código desta rodada ainda NÃO commitadas (branch mapa-v2).
    (2026-12-11 21:30, Claude Opus 5.5 — Claude Code) Commits feitos na `mapa-v2` (e4573f7, 3dbb70d), sem push e
    sem merge na `main`. Fila parada, sem container rodando. PRÓXIMO PASSO (decisão do usuário): qual vídeo
    publicar primeiro, merge da `mapa-v2` na `main`, melhorar o visual de raios ou próximo lote. Testes: 2 falhas
    antigas e alheias ao lote (`test_evolucao` da auditoria descontinuada e `test_galeria`).
    Lição: parar o `fila run` pelo Windows não derruba o container; conferir `docker ps` e usar `docker stop`.
  - Motor: mapa v2 é o padrão do contrato; v2 agora desenha a `cta_box`; `revisar`/`sync` contam os eventos do v2
    (antes acusavam "trecho parado" falso).
- **Produção:** lote de 30/11 fechado (14 finais com pacote). Postagem em lote de 05/12 agendada até 16/12
  (YouTube/TikTok); `universo-palito/publicacoes.csv` é a fonte do que saiu. Nenhum vídeo em andamento.
- **Evolução audiovisual:** o método do GPT (auditoria por ID das etapas 1/2, matriz `EVOLUCAO_AUDIOVISUAL.json`,
  `--verificar-fechamento` obrigatório) foi **DESCONTINUADO pelo usuário** por custo. Ficou em 106/386 itens E1
  (9ª família pêndulo/rampa feita, não registrada). As fichas em `agent-skills/direcao-audiovisual/references/`
  seguem válidas como referência. Não retomar a matriz.
- **Nova ordem:** (1) etapa 5 — mapa novo; (2) etapa 3 — acabamento; etapa 1 enxuta (fichas curtas do catálogo,
  uma sessão) quando couber; etapas 2/4 viram prova na produção e antes/depois do mesmo trecho.

## Etapa 5 — mapa novo (em andamento)
Objetivo: mesclar o globo/atlas já aprovado (globo nas aberturas, atlas detalhado nas explicações, rios e
fronteiras traçados, movimentos reutilizáveis + cache) com o estilo de animação de mapa e de câmera de 5 vídeos de
referência enviados pelo usuário. O estilo vale só nas cenas de mapa.

Referências (o usuário as enviou para análise em 2026-12-07):
1. https://www.instagram.com/reel/DgZ83F7iOeQ/
2. https://www.instagram.com/reel/DgcfWyBhZQZ/
3. https://youtube.com/shorts/UKYQ6joiojQ
4. https://youtube.com/shorts/ndQGS3q2a_g
5. https://youtube.com/shorts/7lH3MtLOZpQ

Passos:
1. Baixar com `studio fetch` em projetos `ref-mapa-1..5` (só análise; nunca publicar).
2. Extrair quadros densos e cortes, montar folhas de contato e medir câmera (zoom, inclinação, giro, velocidade).
3. Escrever a ficha de estilo `agent-skills/direcao-audiovisual/references/mapa-estilo-referencias.md`:
   câmera, traçado de rotas/fronteiras, rótulos, relevo, transições, som.
4. Propor ao usuário o desenho do mapa novo (motor atual `templates/hyperframes/map-v1/` + `src/studio/mapform.py`)
   e um trecho de teste antes/depois com um vídeo de mapa já postado.

**Feito (2026-12-07, Claude Opus 5.5 — Claude Code):** passos 1–3. Os 5 vídeos estão em `projects/ref-mapa-1..5`
(rights test-only). Ficha pronta: `agent-skills/direcao-audiovisual/references/mapa-estilo-referencias.md`.
Achado central: as referências são plano-sequência (zero cortes), com algo novo no mapa a cada 1,5–2 s. A ref. 5
tem o mesmo tema de `historia-brasil-unidade` (comparação em `ref-mapa-5/previews/nosso-unidade.png`).
**Dados baixados (2026-12-07, Claude Opus 5.5 — Claude Code), com ok do usuário:** `studio geo pull` agora
inclui Natural Earth estados/províncias (`states`, 4.596 polígonos, 27 do Brasil) e rios (`rivers`, 1.473
linhas), de naciscdn.org, e NASA Black Marble 2016 3 km (`BlackMarble_2016_3km.jpg`, 13500×6750), de
assets.science.nasa.gov. Tudo em `/models/geo` (volume Docker), com sha256 no manifest.
**Custo do globo MEDIDO (2026-12-07, Claude Opus 5.5 — Claude Code):** núcleo `templates/hyperframes/map-v2/earth.js`
(projeção ortográfica por pixel em canvas, texturas em níveis tipo mipmap: mundo 8192/4096/2048 + região a
120/60/30 px por grau, saturação +30%; fundo em meia resolução, vetores em resolução cheia). Teste
`.tmp/bench_globe.py` (voo globo → Brasil + preenchimento): ~37 s fixos por render + 0,068 s/quadro com 6 workers.
Vídeo de 104 s ≈ 4 min, contra 521 s do map-v1 (`historia-brasil-unidade`). Risco descartado.
**map-v2 CONSTRUÍDO, 1ª versão (2026-12-07, Claude Opus 5.5 — Claude Code):** `map_engine: "v2"` no roteiro usa
`templates/hyperframes/map-v2/` (mesmo roteiro do v1): globo na abertura e no fecho, satélite colorido, câmera
contínua, sem tilt e sem borda vazia; `fill_color`, `fill_style: listrado`, `fill_anim: relogio`, `states` +
`states_country`, `map_borders`, `arrows`/`arrow_at`/`arrow_color`, `tag: "{km}"`, ano grande com régua, retratos
em moldura dourada, documento em pergaminho, Palito maior, alerta `mapa_parado` (>2,5 s) no storyboard.
Texturas esperam `window.__hf.buildReady`. Testes: `tests/test_mapv2.py` + mapform/contracts/sync (45 ok).
Teste real: `projects/teste-mapa-v2` (cópia do unidade, rights test-only): prévia QC ok, render 230 s contra 487 s
do v1; `previews/antes-depois-35s.mp4` enviado ao usuário. O roteiro antigo ainda tem 16 trechos parados.
**Retorno do usuário (2026-12-07, Claude Opus 5.5 — Claude Code):** "até boa" para 1ª versão, mas longe das
referências, sobretudo nos territórios. Halo azul do globo DESLIGADO (`opts.atmosphere`). Seta refeita (corpo
afinando + ponta larga, contorno branco; antes parecia uma "salsicha"); conferida em storyboard e depois engrossada
(mín. 16 px) sem nova conferência. **Próxima sessão = acabamento dos territórios**, nesta ordem: bordas lisas
(vetor direto do Natural Earth em vez do contorno rasterizado), peça levantada com lateral (extrusão), contorno
brilhante, bandeira como textura, nome dentro do território; satélite mais nítido de perto. Comparar storyboard
com as referências antes de renderizar.
**Referências 6 e 7 (2026-12-07, Claude Opus 5.5 — Claude Code):** pedidas e baixadas pelo usuário
(`projects/ref-mapa-6` Mapa Que Mexe, `ref-mapa-7` Professor Bigodão; test-only). Análise e lista de trabalho nas
seções 9–10 de `mapa-estilo-referencias.md`. Maior ganho: oceano claro com relevo do fundo do mar (NASA Blue
Marble topo.bathy: mundo 2 km = 27 MB; blocos de 500 m ≈ 65 MB cada, mesmo site) — BAIXADO com ok do usuário
(2026-12-07): mundo + B1, B2, C1, C2 (`studio geo pull --tiles ... --bathy`). `globe_textures` usa a batimetria
quando há blocos para a região (senão a textura antiga); GLOBE_VERSION 2. Conferido no storyboard do teste:
oceano azul com relevo do fundo do mar. Ainda mais escuro que o turquesa da ref. 6 (ajuste de cor fica no acabamento).
Outros: bandeira desbotada no estado, cascata de estados, marcador com logo + valor + coroa, caixa "?", pódio,
recortes viajando/clonando, mancha que se espalha, voo com borrão, leque de rotas.
**Bloco 1 do acabamento FEITO (2026-12-07, Claude Opus 5.5 — Claude Code):** territórios do map-v2 agora usam
polígonos vetoriais do Natural Earth em lon/lat (`geo.vector_shapes`, dados em `V.shapes`), sem o contorno
rasterizado serrilhado; peça levantada (sombra + lateral empilhada, DEP 20 px, pulo de mola), brilho de borda na cor,
topo com degradê de luz, contorno branco; nome dentro do território (`fill_labels`, nome em português do NE; não repete
nome que um alfinete já diz); oceano turquesa (`geo.turquoise`, GLOBE_VERSION 4). Storyboard do teste sem problema de
layout; 47 testes ok. Pendências vistas: rótulo de região ("BRASIL" do alfinete) ainda sai espaçado; nome do território
pode ficar sob a plaquinha do retrato; espessura ainda discreta de longe. **Próximo: bloco 2 (bandeiras)**, depois
bloco 3 (elementos das refs. 6 e 7) e prévia antes/depois nova.
**Blocos 2 e 3 do acabamento + pendências do bloco 1 FEITOS (2026-12-07, Claude Opus 5.5 — Claude Code):**
campos novos da cena `geo` (só `map_engine: "v2"`; o v1 recusa com mensagem): `fill_flag` (bandeira desbotada,
`src/studio/flags.py` busca no Commons e guarda em `assets/media/bandeira-*.png` com licença; `studio geo flags <slug>`
COM REDE antes do storyboard, que roda offline e avisa `bandeiras_faltando`), `fill_cascade` (cada território na
palavra; os não falados em onda), `focus`/`focus_at` (resto vira cinza translúcido), `states: ["*"]`, `arrow_style:
"tracejado"` (leque), `markers` (imagem/emoji, valor, coroa, caixa "?" com `reveal_at`, X com `cross_at`, halo),
`podium` (topo, até `clear`; câmera desce o quadro), `spread` (mancha geodésica + seta de velocidade), `swarm`
(clones que sobem com o `counter`), `token_image`/`token_halo` (recorte ou figurinha na rota); `map_motion_blur`
(borrão automático nos voos). Território igual na cena seguinte continua no lugar. Nomes desviam de fotos,
marcadores, alfinetes e legenda; com 9+ territórios só os grandes levam nome. Rótulo de região sem espaços.
Marcador espera a câmera chegar. SEEK do storyboard refaz a busca quando `__hf.buildReady` resolve (as bandeiras
não saíam). Sistema sabe usar: `studio repertorio --id mapa:v2` (ficha gerada do contrato, aparece em buscas por
mapa/ranking/bandeira), skills producao-video/qualidade-palito/direcao-audiovisual, ficha de estilo §11, ADR-066;
`revisar` conta os recursos novos. Testes: `tests/test_mapv2.py` (15) + repertório atualizado.
Provas: `projects/teste-mapa-v2` (todas as cenas com recurso novo onde a fala pede; storyboard sem problema de
layout) e `projects/teste-mapa-v2-ranking` (novo, 24 s, Censo 2022: pódio, foco, coroa, "?", X, clones; layout
limpo). Prévia antiga guardada em `teste-mapa-v2/previews/antes_teste-mapa-v2_previa.mp4`.
**Prévias renderizadas e enviadas (2026-12-07, Claude Opus 5.5 — Claude Code):** `teste-mapa-v2_previa.mp4` (104 s,
render 272 s, QC ok), `antes-depois-acabamento.mp4` (16–58 s, antes × depois) e `teste-mapa-v2-ranking/previews/
ranking_remoto.mp4` (24 s, render ~160 s, QC ok). Corrigido depois da 1ª prévia do ranking: foco seguido de foco
mantém o resto apagado no voo (`focus_carry`); `at` do pódio não achado na fala cai no fim da cena (o Whisper
escreve números como "44"); revelação da caixa "?" fica na palavra mesmo quando a entrada espera a câmera.
**Retorno do usuário sobre as prévias (2026-12-07, Claude Opus 5.5 — Claude Code) e correções no SISTEMA:**
(1) Colômbia/Equador/Venezuela com a "mesma bandeira" → `flags.signature` (eixo das listras + sequência de cores,
HSV 24x16, emendas de 1 linha descartadas) agrupa bandeiras que se confundem; cena com ≤ 8 territórios troca por
uma cor por território (`flag_off`/`shape_color`) e o storyboard avisa `bandeiras_parecidas`. (2) Espanha em foco
sem pintura e recursos pouco usados → `mapform.map_opportunities`: país/estado em foco (alfinete de região, look)
sem `fill`/`states` = `mapa_direcao.bloqueios`; citado só na fala = aviso (minúsculas com acento: "para" ≠ Pará).
A fila PARA no storyboard com `mapa_parado`, bloqueios de mapa ou bandeira faltando. Também: `fill_at` (território
entra numa palavra); `guide_at` com palavra curta ("paz", "eu") era ignorado em silêncio → agora cai no `word_cue`.
Rótulo de região (BRASIL, COLÔMBIA) agora desvia do marcador e entra na checagem de layout (antes era ignorado).
Roteiro do teste reescrito com recursos em toda cena (18 países hispânicos em cascata + foco no Brasil no gancho,
Portugal/Brasil/Espanha com bandeira, coroa cortada "sem rei", união cortada, Pedro com estados e link, acordo e
escravidão no pacto, república nos Farrapos, sorte × decisão no fim). Storyboard FINAL do teste: 0 bloqueios,
0 mapa parado, layout limpo, sem bandeira faltando (render não pedido). A rede dos containers caiu (host acessa;
Docker não, nem após reiniciar o Docker Desktop): as 10 bandeiras novas foram baixadas pelo host com
`python .tmp/host_flags.py <slug> .tmp/miss.json` (mesmo `flags.ensure`/`images.get`, licença gravada; a lista vem de
`.tmp/terr.py` no container). Se a rede do Docker seguir fora, investigar firewall/VPN do Windows.
Testes: 74 ok (mapv2, repertório, mapform, contracts, sync, fila). Sem render novo (usuário não pediu).
**Pendente (antigo):** o roteiro do teste ainda tinha 14 trechos de `mapa_parado` (densidade do roteiro antigo, não do motor);
sprites desenhados (tropas/prédios) não feitos; mancha não respeita litoral (cobre mar); `map_engine` padrão segue
v1. **Próximo:** retorno do usuário sobre as prévias; depois etapa 3 (acabamento geral) e etapa 1 enxuta.

## >>> PONTO DE RETOMADA (2026-12-08, Claude Opus 5.5 — Claude Code) <<<
- Branch `mapa-v2` (NÃO juntado à main, nada enviado): 6f74835/e91fba9 mapa novo; d0998e3/b9c7546 acabamento vertical.
- Aguardando o usuário escolher: (1) eu sugerir temas, (2) ele mandar temas ou (3) fechar pendências da etapa 3
  antes. Recomendação dada: produzir 2 vídeos reais (1 de mapa História com `map_engine: "v2"`, 1 vertical
  Ciência/Curiosidades com fotos, cenários e `cta_box`) pelo fluxo normal (skill producao-video, `studio fila`,
  revisor independente); nada publicado.
- Ambiente: VPN do usuário (OpenVPN) corta a internet do Docker — pedir para desligar antes de downloads
  (`studio fetch`, `studio geo flags` com `$env:STUDIO_NETWORK_MODE='bridge'`). Plano B das bandeiras:
  `.tmp/terr.py` (container, lista) + `python .tmp/host_flags.py <slug> .tmp/miss.json` (host). Docker Desktop travou
  por sockets órfãos após kills forçados: renomear as pastas %LOCALAPPDATA%\Docker\run e %LOCALAPPDATA%\docker-secrets-engine
  (juntas) e reabrir. Não matar o Docker à força.
- Testes: 278 ok; `test_galeria` (falha antiga, UI da galeria) e `test_evolucao` ("fontes mudaram", matriz do
  método descontinuado) falham desde antes — não são regressão.
- Projetos só de teste (nunca publicar): `teste-mapa-v2`, `teste-mapa-v2-ranking`, `teste-acabamento`,
  `ref-mapa-1..7`, `ref-edicao-1..4`.

## Etapa 3 — acabamento (iniciada 2026-12-07, Claude Opus 5.5 — Claude Code)
Mapa novo commitado no branch `mapa-v2` (6f74835 código, e91fba9 docs); não juntado à main.
Diagnóstico pelas folhas dos finais verticais (nuvem, senha, máquina de experiências):
(1) cena de foto = sempre o mesmo cartão arredondado no terço de cima sobre fundo azul-escuro liso; a metade de
baixo da tela fica vazia (só legenda) — parece slide; (2) Palito pequeno (~80 px) e parado no canto, sem
interagir com a foto; (3) cenários 2D chapados (cor lisa, sem luz/sombra/textura) e de estilos diferentes entre si
(palco, fábrica, sala, parlamento); (4) transições e fundo iguais em todas as cenas.
**Referências de edição e blocos (a)–(d) FEITOS (2026-12-07/08, Claude Opus 5.5 — Claude Code):** usuário mandou 4
shorts (estilo de edição, sons, engajamento; NÃO layout/tema) e pediu os blocos junto. Baixados em
`projects/ref-edicao-1..4` (test-only; VPN do usuário bloqueava a rede do Docker — ele desligou). Ficha:
`agent-skills/direcao-audiovisual/references/edicao-estilo-referencias.md` (mundo que se acumula, texto falado,
foto como objeto, protagonista, transições, CTA encenado, loop; som medido: fala 3,0–3,2 pal/s contra nossos
2,4–2,8; efeitos parecidos; nossas pausas quase mudas, as deles com cama 15–24 dB abaixo). Implementado no
`explainer-v1` (ADR-067): (a) pilha de impressões + fundo da própria foto desfocado; (b) Palito 2,25 reagindo a
cada foto; (c) `.setlight` comum + grão/vinheta; (d) passagens chicote/meio-tom/deslize com som igual.
Prova: `projects/teste-acabamento` (cópia da nuvem), storyboard sem problema, prévia QC ok (294 s de render),
`previews/antes-depois-acabamento.mp4` (0–45 s) e `teste-acabamento_remoto.mp4` enviados.
**Usuário APROVOU os blocos (a)–(d) (2026-12-08) e mandou seguir. FEITOS (Claude Opus 5.5 — Claude Code):**
trilha nas pausas = `finish.DUCK["leve"]` (ratio 3, release 250 ms) em todos os vídeos do zero (`music_duck`); cortes
seguem "forte"; com `music_db` −19 as pausas foram de −37 a −32 dB (refs −25 a −34); skills mandam −18 a −20.
CTA encenado = `Script.cta_box` (comentario/seguir) + `cta_text` + `cta_at` (`brief.cta_box`, som tick/pop em
`sfx.events`); conferido no teste ("500 TONELADAS" digitado, publicar, respostas em cascata).
**Falta da etapa 3 (balanço 2026-12-08, Claude Opus 5.5 — Claude Code):** (1) cenas de texto do vertical (title,
kinetic, bullets, stat, quote, compare, timeline, chart) ainda são "slides" sobre fundo liso — levar a elas o "mundo que
se acumula"; (2) formato wide (documentary-v1) não recebeu foto como objeto/passagens; (3) revisão visual dos 63
cenários com a luz nova (só os do vídeo da nuvem foram vistos); (4) fim que volta ao começo, frase do topo escrita com
a voz, riscar/corrigir; (5) `map_engine` padrão ainda v1. Recomendação dada ao usuário: produzir 2–3 vídeos reais
agora (um de mapa v2, um vertical) como prova da etapa e para achar lacunas reais, antes de mais motor.
**Pendente (lista antiga):** fim que volta ao começo; frase do topo escrita junto com a voz; riscar/corrigir; ritmo de fala é da
persona (só com o usuário). Testes: `test_galeria` já falhava antes desta etapa (UI da galeria, não investigado);
`test_evolucao` acusa "fontes mudaram" (matriz do método descontinuado). Commit não feito (branch `mapa-v2`).
Proposta ao usuário (antiga): blocos (a) composição da cena de foto (tela cheia, Ken Burns, recortes, foto
"na mão" do Palito, legenda integrada), (b) Palito maior e atuando sobre a imagem, (c) passe de luz/sombra/textura
comum nos cenários, (d) transições variadas — com storyboard antes/depois de um vídeo publicado. Pedi vídeos de
referência do estilo não-mapa (o mapa só ficou bom com as referências dele).

---
# (Histórico) HANDOFF 2026-11-30 (noite, ~19h30 local): lote dos 10 em revisão
> **Quem retomar (Claude Opus, Codex ou outro): leia este bloco primeiro; ele vale mais que os blocos antigos abaixo.**
> O usuário decidiu (2026-11-30) que a orquestração do lote deve ser tocada por **Claude Opus em outra sessão**, não por Sonnet. Não reinicie nada: só continue.

> **ATUALIZAÇÃO 2026-12-01 manhã (Claude Opus):** usuário APROVOU as prévias do império e do católico ("problemas pequenos nas imagens de pessoas, passa"); finais PRONTOS e enviados (14/14 do lote de 30/11). Sistema corrigido: `stale_narration` (brief.py) faz o storyboard alertar e o `produce` recusar narração desatualizada; sync alerta `say ignorado no mapa`; testes novos em tests/test_sync.py; lições na skill qualidade-palito §5. CORREÇÃO: a 'lição' de que `final` sem `storyboard` reaproveita composição antiga estava ERRADA (o render usa o script.json na chave de cache); removida. `studio evolucao status` acusa 'fontes mudaram' por explainer-v1/map-v1 (mudança anterior da trava de bordas), não reinicializado.
> **ATUALIZAÇÃO 2026-12-01 ~01h45 local (Claude Opus) — LOTE FECHADO NO QUE CABIA AO AGENTE:** 12 FINAIS prontos, com pacote e enviados ao usuário: pix, filosofia, vacina, fronteira, apollo, elevador, amazônia, buraco, senha, sem-terremoto, nuvem, unidade. ESPERAM O USUÁRIO: `historia-imperio-vizinhos` (3 rodadas; bloqueante da 3ª corrigido; prévia nova enviada; restam oceano escuro na travessia 16–18 s e 1 quadro vazio a 10,9 s) e `historia-brasil-catolico` (3 rodadas). Antes de publicar: conferir DOI De Brigard (filosofia) e URLs febraban-doc/bcb-lancamento (pix). Fusos/Acre (11º tema) não iniciado. Nada publicado.
> **ATUALIZAÇÃO 2026-12-01 ~01h20 local (Claude Opus):** 11 FINAIS prontos e enviados ao usuário (pix, filosofia, vacina, fronteira, apollo, elevador, amazônia, buraco, senha, sem-terremoto, nuvem); unidade refazendo o final (counter MEDO na elite). Império: rodada 3 REPROVADA (1 bloqueante, já corrigido, prévia enviada) → ESPERA O USUÁRIO. Católico: espera o usuário. Nada publicado. Lições novas: (5) **o template de mapa (map-v1) ignora `say`** — em vídeos de mapa use counter/tag/photos; (7) conferir a folha do FINAL antes de enviar (pegou pino cortado e cena vazia).
> **ATUALIZAÇÃO 2026-11-30 ~22h30 local (Claude Opus):** FINAL pronto: pix (enviado ao usuário). APROVADOS e na fila do final: filosofia, vacina, fronteira, apollo, sem-terremoto (com renarração de 'Primeira pista'), elevador (renarrado; o áudio antigo não tinha a frase corrigida), unidade. Em revisão (prévia na fila → rodada 3): império, amazônia, buraco, nuvem, senha (rodada 2→3). Católico espera o usuário. Lições: (1) conferir se o áudio contém a narração atual (script $TEMP/chk.py compara palavras); (2) `say` grande esconde o painel compare/bullets/stat enquanto aparece; (3) não rodar storyboard manual enquanto a fila roda o MESMO projeto (dá erro); (4) checar storyboard pela saída bruta: erro de validação não vira JSON.
> **ATUALIZAÇÃO 2026-11-30 ~20h45 (Claude Opus, sessão de retomada):** 4 bloqueados destravados (fronteira sem heading; filosofia RENARRADA — o áudio não tinha a frase nova; senha com say; unidade sem tag). Rodada 2 feita em império, amazônia, vacina, buraco, nuvem, terremoto, fronteira, apollo (todos REPROVADOS, correções aplicadas, storyboard limpo, reenfileirados) e **pix APROVADO → final+pacote na fila**. Elevador em rodada 3. Fila monitorada por evento (Monitor no eventos.log). Lição: em cena geo os gestos válidos são point/wave/cheer/think/shrug/surprise/show/count/explain; storyboards em paralelo deixam o render de mapa ~3× mais lento.

## Situação em uma frase
10 vídeos do zero têm roteiro, direção, imagens, prévia leve e **rodada 1 de revisão independente (todos REPROVADOS com ajustes pequenos, ajustes já aplicados)**. Nenhum final, nenhum pacote, nada publicado. Os 15 finais do lote 3 (anterior) seguem prontos e fora deste lote.

## Estado por vídeo (projects/<slug>/; cada `plan/revisao-visual.md` tem o histórico e o que ficou pendente)
| Vídeo (slug) | Estado | O que falta |
|---|---|---|
| `historia-imperio-vizinhos` | prévia limpa após correções | revisor independente rodada 2 |
| `historia-amazonia-tordesilhas` | prévia limpa após correções | rodada 2; pendências: Santo Ildefonso 1777 (exige fonte nova), 124 s (alvo 90–120), Brasil preenchido repetido, cena `aldeias` parada |
| `historia-revolta-vacina` | reenfileirada (storyboard→leve) | rodada 2; cena `saude` voltou a `playful` (o `revisar` exige 1 piada); pendentes: legibilidade dos `say` sobre charges, relógio do `legado` invadindo `fiocruz`, cena `doencas` só texto, URL exata da fonte `coc` |
| `ciencia-buraco-terra` | storyboard acusou 2 alertas; âncora trocada para "fundo" e foto camadas devolvida em `kola`: **reconferir `plan/sync.md`** | rodada 2; falta IMAGEM do túnel atravessando a Terra (queda/centro) e Terra cortada na borda em `calor` |
| `ciencia-peso-nuvem` | prévia limpa após correções | rodada 2; pendências: escada→chuva, transições 10,5 s e 19,8 s |
| `tecnologia-pix-ted` | prévia limpa após correções | rodada 2; conferir placas da `historia`, contador "R$ 999" em `limite`, rótulos SPI/chaves; trocar URLs febraban-doc e bcb-lancamento antes do pacote |
| `tecnologia-senha-123456` | **BLOQUEADO no storyboard**: `hipotese` "frase sem visual 78.5–83.4 s" (tirei o `say` e ficou sem evento) | pôr um `say` curto ou evento dentro desse trecho (âncora = palavra transcrita; números viram dígitos) e reenfileirar; depois rodada 2 |
| `curiosidades-brasil-sem-terremoto` | prévia limpa após correções | rodada 2; pendências: imagens repetidas (sismograma, catarina-iss), vento×arco-íris, rótulos pequenos, bordas escuras chile/atlantico |
| `curiosidades-fronteira-10-paises` | **BLOQUEADO**: layout `gancho` título × contador "10 VIZINHOS" (t=1 s); sync: âncora "dez" (Whisper escreve "10"; script já usa "vizinhos", reconferir) | tirar o `heading` do gancho ou o contador; reenfileirar; rodada 2. Borda do mapa: revisor não viu borda vazia |
| `filosofia-maquina-experiencias` | **BLOQUEADO**: `teste` âncora "quase" não está na fala | usar palavra realmente falada (ex.: "estudantes"/"ficou"); reenfileirar; rodada 2. Fonte do 54% (De Brigard) sem DOI conferido |
| `historia-brasil-unidade` | **BLOQUEADO**: layout `pacto` rótulo RIO GRANDE DO SUL × etiqueta PACTO (t≈61 s) | tirar `tag` ou ajustar `span_km`; reenfileirar; rodada 2. Pendentes: foto Debret em `elite`, variar enquadramento `farrapos-dez`; conferir pronúncia Madri/Sétimo/Bolívar |
| `ciencia-elevador-queda` | prévia limpa | revisor independente **rodada 3 (última)** |
| `tecnologia-celular-apollo` | prévia limpa (cena `estimativa` agora `playful`) | rodada 2; pendências: transições 53/66/71 s, fotos repetidas em `relogio` |
| `historia-brasil-catolico` | 3 rodadas gastas | **espera o usuário** |
| 11º tema (fusos/Acre) | não iniciado | opcional, no fim |

## Como continuar (comandos exatos; Windows/PowerShell, raiz do repo)
1. `Get-Content .data\fila\eventos.log -Tail 30` e `.\studio fila status` — ver o que a fila fez. O relógio do log está ~3 h à frente do relógio local. O trabalhador (`fila run --esperar N`) **encerra sozinho** quando ocioso (evento `PARADO`): reinicie com `Start-Process powershell -ArgumentList '-NoProfile','-Command','cd D:\GeradorDeVideo; .\studio fila run --esperar 900' -WindowStyle Hidden`.
2. Desbloquear os 4 projetos marcados BLOQUEADO (editar `plan/script.json`, rodar `.\studio storyboard <slug>` para conferir, depois `.\studio fila add <slug> --etapas storyboard,preview,revisar,leve`). `fila add` enquanto o MESMO projeto ainda roda é perdido.
3. Revisão independente: UM agente por vez, `Agent` com `subagent_type: general-purpose`, `model: opus`, NÃO fork; prompt: revisor independente, `direcao-audiovisual/references/revisao.md` + `revisao-visual`, abrir a folha `previews/revisao.png` UMA vez, devolver veredito + lista numerada com cena/tempo/correção, sem editar arquivos, máx. 400 palavras (~85–95 mil tokens, ~1 min cada). Aplicar as correções, registrar uma linha em `plan/revisao-visual.md`, reenfileirar. Máx. 3 rodadas por vídeo; sem veredito limpo na 3ª, espera o usuário.
4. Aprovado (revisor independente + `revisar` limpo): `.\studio fila add <slug> --etapas final,revisar,pacote,leve`; mandar ao usuário prévia leve/capa (`SendUserFile`) avisando que passou na qualidade. **Nunca publicar.**
5. Atualizar este arquivo e o `MEMORY.md` após cada bloco.

## Lições operacionais deste dia (evitar repetir)
- **Fila ociosa não avisa.** Conferir `eventos.log`/`fila status` antes de qualquer relatório; reiniciar o trabalhador se `PARADO`. O Docker só mostra container enquanto uma prévia renderiza (prévia vertical ~4–6 min, mapa ~6+ min).
- **Toda correção no roteiro pode quebrar o storyboard** (âncora inexistente, estilo inválido, sobreposição). Depois de editar, rodar `.\studio storyboard <slug>` e só então enfileirar. Whisper transcreve números como dígitos (âncora "dez"/"trinta"/"setenta"/"mil" falha) e erra nomes estrangeiros. Estilos de `say` válidos: big, date, name, cta (não existe `tag`). Mapas não aceitam `say cta`; `tag_at` não existe; `guide_action` válidos: talk, idle, point, reach, wave, think, shrug, surprise, cheer, present, hold2, count, dance, crouch, kick, run.
- **Persona Geek (tecnologia):** só happy/excited; `humor médio` exige 1 cena `playful` (o `revisar` cobra).
- **Orçamento:** 10 agentes Opus em paralelo gastaram 20% da janela de 5 h; o usuário quer UM por vez. Roteiro+direção ~200–275 mil tokens por vídeo; revisão independente ~90 mil.
- **Borda do mapa** (exigência do usuário): clamp em `templates/hyperframes/map-v1/index.html`; conferido em quadros reais só na Amazônia (22,7 s e 66,2 s): topo é oceano escuro, sem borda vazia. Conferir nos mapas restantes (fronteiras, unidade, imperador).
- Frame em tamanho real (PowerShell): `docker compose run --rm -T --entrypoint ffmpeg studio -y -ss <t> -i /workspace/projects/<slug>/previews/<slug>_previa.mp4 -frames:v 1 /workspace/projects/<slug>/previews/_f.png` (no Git Bash o caminho é convertido e falha).

## Para o Codex (ou qualquer agente sem este contexto)
Este repositório é a memória: `AGENTS.md` → `MEMORY.md` → este arquivo. Tudo acima é executável só com a CLI `.\studio`; o trabalho de cada vídeo está em `projects/<slug>/plan/` (`script.json`, `direction.json`, `fontes.md`, `revisao-visual.md`, `sync.md`) e `projects/<slug>/previews/` (`revisao.json`, `revisao.png`, `*_previa.mp4`). Sem subagentes, aplique o mesmo protocolo de revisão (folha de quadros, fontes, lista de problemas com cena/tempo/correção); a revisão não pode ser do mesmo agente que escreveu o roteiro.

---
# Checkpoint — etapas 1 e 2 reabertas: integrar o acervo inteiro
- **LOTE NOTURNO DE 10 VÍDEOS (2026-11-30, noite) — PONTO DE RETOMADA ATUAL.** O usuário aprovou os 10 temas e vai dormir; de manhã quer ver o resultado (prévias leves, veredito do revisor, tokens, pacote). **Temas aprovados:** (1) História: por que o Brasil teve imperador enquanto vizinhos viraram república; (2) História: como a Amazônia virou brasileira se Tordesilhas dava quase tudo à Espanha; (3) História: Revolta da Vacina (usar os dados mais confiáveis, de livros de história); (4) Ciência: cair num buraco que atravessa a Terra, quanto tempo (42 min, deixar claras as hipóteses: sem atrito e densidade uniforme); (5) Ciência: quanto pesa uma nuvem (~500 t); (6) Tecnologia: Pix instantâneo × TED; (7) Tecnologia: quanto um computador leva para quebrar a senha 123456; (8) Curiosidades: por que o Brasil não tem terremoto forte nem furacão; (9) Curiosidades: o Brasil faz fronteira com 10 países da América do Sul, quais 2 ficaram de fora; (10) Filosofia: máquina de experiências (Nozick). O tema dos fusos/Acre é o 11º (opcional, no fim). **Padrão:** Opus (subagente, `model: opus`, `general-purpose`, NÃO fork) faz roteiro+direção e a revisão independente; Sonnet executa; um agente e um `fila run` por vez; imagens só grátis (Commons, `images find --queries lista.json --sheets` com LISTA DE STRINGS, `images fetch --picks` com {name,query,n}, `$env:STUDIO_NETWORK_MODE='bridge'`, repetir em 429); máx. 3 rodadas de revisão, se não limpar espera o usuário; NADA publicado; sem cena nova de motor (só acervo; declarar lacunas). Reportar de manhã tokens por etapa. Seguir `agent-skills/producao-video/SKILL.md`.
- **EXIGÊNCIA NOVA DO USUÁRIO (mapas): as bordas do mapa nunca podem aparecer vazias.** Em algumas cenas map, no movimento de câmera o enquadramento sai do limite da cobertura do mapa e mostra borda sem nada. O sistema (template `templates/hyperframes/map-v1/index.html`, `src/studio/mapform.py`) e as skills (`direcao-audiovisual`, `qualidade-palito`, `producao-video`) precisam controlar o zoom/pan para NUNCA mostrar o que o mapa não cobre. Fazer ANTES ou junto dos vídeos de mapa do lote (1, 2, 9): verificar como `span_km`/`look`/`tilt` limitam a câmera, criar a trava (clamp ao limite dos tiles) e um aviso no storyboard/`revisar`, atualizar skills em `agent-skills/` e `scripts\sync-skills.cmd`, e conferir quadros das bordas (achado do revisor do vídeo 1: faixa de mapa sem carregar na borda a ~20 s no padroado).
- **STATUS DOS 4 VÍDEOS DO TESTE (todos só prévia, nada final nem publicado; o usuário ainda não viu nenhum):** A1 `historia-brasil-catolico` (Opus roteiro): revisor Opus #2 REPROVOU a prévia v5 (rodada 2 de 3); correções aplicadas ao script (Itália pinada no gancho, "Igreja e governo, cada um no seu canto", Rui Barbosa rotulado busto, tráfico span 12500, irmandades guide `62`, régua com `say` 203 mi × 59 mi, população do Censo 2022 em fontes.md), storyboard limpo, PRÉVIA v6 ENFILEIRADA; FALTA: atualizar `plan/direction.json` (revisor achou o plano desatualizado: relógio no gancho, Viajante andando em São Paulo, 4,8 milhões, 62 saindo da mão, fechamento 'Igreja ou censo?', documento do imperio-casa) e rodar `studio direcao`, depois revisor Opus #3 (última rodada). B1 `historia-brasil-unidade` (Sonnet): 16 cenas, 1 trecho parado (gran-colombia, corrigido com fill) a renarrar/prever. A4 `tecnologia-celular-apollo` (Sonnet, 15 cenas, direction.json validado estrutura_ok; falta humor 'playful' na virada e trecho parado em licao: ajustados no script). A3 `ciencia-elevador-queda` (Opus roteiro; cena nova `elevador-cabine` criada e integrada em `velocidade` e `teto`; fila terminou com 1 trecho parado em freio, corrigido com say). Um comando de fundo (narrate+storyboard desses 3 projetos corrigidos) estava rodando: conferir layout_problems/sync de cada um e então `studio fila add <slug> --etapas preview,revisar,leve` e `Start-Process powershell ... fila run --esperar 120`. Revisor Opus ainda NÃO passou no elevador, Apollo e unidade. Mandar ao usuário as prévias leves (`previews/_previa_remota.mp4`, SendUserFile) quando limpas.
- **VOZ (2026-11-30):** o som metalizado vinha de `voz.entonacao` (historia 1.4, filosofia 1.1) com rubberband por frase. Corrigido no sistema: `PITCH_CAP_ST = 0.8` em `src/studio/prosody.py` (VERSION 4), `entonacao` 0.6 nos dois canais. Só os vídeos 1 e 2 foram renarrados; não renarrar antigos. Testes de canais passaram. Persona Geek só aceita climas happy/excited; nas anotações `at` de say/guide/motion use a palavra TRANSCRITA (números viram dígitos: '90', '62'; evitar 'quilobytes' ← escrever 'quilobaites'; nomes estrangeiros como Houston/Eagle saem errados na legenda: evitar).
- **Cena nova `elevador-cabine`** (ficha `references/familias/elevador-queda.md`, `sets-elevador.js`, `tests/test_elevador.py`): eventos descer/soltar/pular/parada/vetor, sem `guide`; 6 IDs pendentes em E1/E2 (auditoria PAUSADA). O checador de layout do `explainer-v1` agora ignora o boneco estacionado abaixo do quadro.
- **Lições novas:** palco com boneco colide com legenda no CTA (usar `cidade-moderna` com noite+construir); `motion-acervo` põe o rótulo na faixa da legenda (usar image shots); `counter` do map só inteiros; `pins` só de palavras faladas; `direction.json` `timing` só 'estimado' e âncoras com a palavra do roteiro; `conferir_voz` com 'não reconhecidas' em termos estrangeiros é falso positivo.
- **VOZ (2026-11-30):** o som fino/metalizado vinha de `voz.entonacao` do canal (historia 1.4, filosofia 1.1) que desloca o tom por frase com rubberband (climas excited/playful chegavam a +2 semitons). Corrigido no sistema: `PITCH_CAP_ST = 0.8` em `src/studio/prosody.py` (VERSION 4) e `entonacao` 0.6 nos dois canais. Só os vídeos 1 (católico) e 2 (unidade) foram renarrados; A1 e B1 reenfileirados (preview,revisar,leve). Elevador (`ciencia-elevador-queda`): roteiro+direção do Opus prontos (15 cenas, 17 imagens em plan/queries.json, lacunas: sem cena de cabine nem Palito flutuando); falta imagens, narrate, storyboard, revisor Opus.

## Ponto de retomada — qualidade audiovisual (2026-11-29)

- **Consulta paralela sobre Runpod (2026-11-30):** documentação oficial e código local inspecionados; integração viável via API/CLI + SSH e imagem própria. Render atual força `--no-browser-gpu`, Whisper força CPU e há encode `libx264`; migração exige configuração e benchmark, não só subir a imagem atual. Proposta em avaliação: Pod por lote, cache de modelos persistente, retorno verificado de artefatos e parada automática; comparar render de mapa/HTML e voz antes de adotar. Nenhum recurso contratado, instalado ou executado na nuvem; produção do Claude e pausa E1/E2 preservadas.
- **Direção proposta para a nova versão (2026-11-30):** usuário sugere clone isolado e motores substituíveis para voz/animação. Proposta consolidada em `PLANO_ESTUDIO_HIBRIDO_GPU.md`, fases 0–7 com critérios de saída, ainda sem criação de clone ou implementação. Próximo passo proposto: fase 0 (snapshot incluindo mudanças pendentes, cópia isolada e volumes/fila próprios), depois fase 1 (contratos e executor local). Destino sugerido `D:\GeradorDeVideo-GPU`, sem criação neste turno. Orçamento de compute/armazenamento e modelos iniciais seguem por definir antes da primeira execução paga; prazo de desligamento independente do notebook precisa ser comprovado. Não altera a produção do Claude nem a pausa E1/E2.
- **Animação da nova versão — escolha do usuário (2026-11-30):** opção 3, AMBOS juntos: cenas editáveis por código e clipes de animação gerados por modelos, combináveis na mesma timeline com narração, Palito e elementos gráficos. A arquitetura deve permitir escolher o motor por cena/camada, registrar parâmetros/versões e reaproveitar cache; escolha de escopo, sem autorização de execução paga.
- **Acervo evolutivo — requisito da nova versão (2026-11-30):** usuário pede fala → intenção/ação visual → busca no catálogo único → adaptação/criação quando faltar correspondência → validação técnica/visual/semântica → uso e incorporação do aprovado ao catálogo. Incluir animações sobre o mapa, como traçado/fluxo de rio sincronizado à fala; geografia baseada em dados, com efeitos/código ou clipes gerados conforme a necessidade. Guardar componentes parametrizáveis e mídia com origem, versões, exemplos e limites; geração deve ter orçamento/tentativas delimitados. Evolução do acervo durante a produção, sem tratar arquivo gerado como integração validada nem alterar o objetivo E1/E2 atual. Ainda especificação, sem clone, código de integração ou execução na nuvem.
- **PLANO INTEGRAL DO MESMO TRABALHO:** `PLANO_EVOLUCAO_AUDIOVISUAL.md`, objetivo estável `evolucao-audiovisual-2026-11`. Decisões/etapas originais preservadas. Estado por ID, provas e entregáveis em `EVOLUCAO_AUDIOVISUAL.json`; consultar `studio evolucao status`, sem reiniciar. Esta é a referência de retomada após mudança de contexto ou de agente.
- **TESTE DOS 5 VÍDEOS NOVOS (2026-11-29/30) — PONTO DE RETOMADA ATUAL.** Usuário, incomodado com a demora para ver vídeo, pausou a auditoria E1/E2 e pediu 5 vídeos reais para testar a nova skill de direção. **Temas aprovados:** (1) Brasil não se dividiu como a América espanhola [B1, slug `historia-brasil-unidade`]; (2) elevador em queda livre, sobrevive? [A2, ciência, a criar]; (3) celular × computador da Apollo 11 [B2, tecnologia, a criar]; (4) Brasil maior país católico [A1, slug `historia-brasil-catolico`]; (5) fusos do Brasil/Acre [decidido pelo resultado, curiosidades]. **Desenho A/B:** grupo A (católico, elevador) = roteiro+direção por subagente Opus; grupo B (unidade, Apollo) = roteiro por mim (Sonnet); execução sempre Sonnet; revisão independente sempre por subagente Opus NOVO (não fork: fork herda modelo e contexto). Um agente por vez, um `fila run` por vez, nunca render em paralelo. Ordem: católico → unidade → elevador → Apollo → fusos. Registrar tokens por etapa e reportar ao usuário a cada vídeo final. Nada publicado; o usuário ainda não viu nenhum vídeo (mandar `previews/_previa_remota.mp4` pelo SendUserFile).
- **A1 `historia-brasil-catolico` (16 cenas map):** roteiro/direção do Opus (226.859 tokens, 75 chamadas, 13 min). Imagens (14) baixadas. 1º revisor Opus: REPROVADO (roteiro 7,5 / direção 5 / legibilidade 6; 114.524 tokens, 12 chamadas) apesar do `revisar` limpo. Correções aplicadas: contadores sem número falso (`100 MILHÕES` + sub 100,2), "em número, nenhum país tem tantos", missa dividida em `missa` + `missa-reza` (cartão grande da pintura), Rugendas/batismo/Pátio do Colégio como cartões document, CTA "batismo ou declaração", imperio dividido (`imperio` + `imperio-casa`), direction.json alinhado (backups `plan/script.v1.bak.json`, `plan/direction.v1.bak.json`). O Viajante NÃO anda no mapa (token colidia com cartão/marcador de São Paulo): limite declarado. Storyboard limpo e `studio direcao` estrutura_ok. **A prévia v4 foi enfileirada e o `fila run` estava rodando em segundo plano** (conferir `.data/fila/eventos.log` e `previews/revisao.json`). **Próximo passo A1:** veredito limpo → chamar 2º revisor Opus NOVO (briefing só com caminhos: protocolo `agent-skills/direcao-audiovisual/references/revisao.md`, evidências `previews/revisao.png`, script, direction, `plan/fontes.md`; saída: veredito, achados com severidade e correção, não verificado, notas) → corrigir (máx. 3 rodadas) → `studio fila add historia-brasil-catolico --etapas final,revisar,pacote,leve` → relatório ao usuário (incluir a capa: usuário acha que as capas convertem mal).
- **B1 `historia-brasil-unidade` (12 cenas):** roteiro v2 corrigido (pinos só de lugares falados, contador `8510 MIL`, retrato do Napoleão baixado, lugar renomeado "Rio Grande do Sul"); 8 imagens em assets/media. A voz antiga é obsoleta: PRECISA `narrate` de novo → `storyboard` → corrigir `layout_problems`/sync → `fila add` (só depois que a fila do A1 terminar) → revisor Opus novo. Backup `plan/script.v1.bak.json`. Falta pesquisa/roteiro de A2, B2 e do 5º.
- **Lições do teste (valem para os próximos):** `counter` do map só lê inteiros (mostra "101,2"): usar `100 MILHÕES` e o decimal no `counter_sub`; pino em `pins` precisa ser FALADO na cena (senão `revisar` acusa); `card` exige `card_at` ou `pins`; cartão, tropas e token guide colidem entre si (o storyboard acusa); alertas de "pessoa sem rosto" para Estado/América/Grã-Colômbia são falsos, mas a fila PARA no storyboard por eles: reescrever a frase; imagens: Commons dá 429 (repetir) e o DNS exige `$env:STUDIO_NETWORK_MODE='bridge'` (usar `images find --queries lista.json --sheets`, olhar as grades, `images fetch --picks` com {name,query,n}); `revisar` limpo NÃO basta: o revisor Opus achou número falso, fotos ilegíveis e direção repetida. `set` não existe no formato map.
- **Planilha do YouTube (`C:/Users/Matheus/Downloads/1- analise palitos.xlsx`, 5 dias):** 4.513 views, 9 inscritos; melhores: Brasil fala português (1.426), pena×martelo (1.128, o feed puxou), GPS×Einstein (retenção 42%), Pernambuco de 108 s (41%); fracos: Marco Aurélio, Oiapoque. Gancho com contraste/número funciona. Capas pesam pouco no feed de Shorts mas convertem mal (CTR 1–4%): melhorar o padrão de capa (texto curto, número) no pacote.
- **Auditoria E1/E2 PAUSADA — confirmado pelo usuário em 2026-11-30.** Aguardar os vídeos/testes atribuídos ao Claude; retomar melhorias somente quando o usuário pedir, considerando os resultados. Estado preservado em 106/386 E1; a 9ª família pêndulo/rampa tem ficha/material de revisão, mas não está registrada na cobertura do JSON. Ao retomar, conferir conclusão/versão do parecer e alterações feitas durante os testes antes de registrar esses nove IDs. A revisão do agente Codex foi interrompida pelo limite de uso; não relançá-la durante a espera. Produção do Claude e demais registros deste checkpoint preservados.
- **SKILLS REORGANIZADAS (2026-11-29, a pedido do usuário):** nova skill `producao-video` (roteiro do tema ao pacote, ligando as demais); `direcao-audiovisual` ganhou índice por família e a distinção executável / só referência / lacuna. Sem mudança de código, nenhum vídeo renderizado. Usuário quer testar a evolução com 5 vídeos novos; temas propostos (pêndulo, ângulo de lançamento, diferencial, Nilo, Aquiles) AINDA NÃO APROVADOS. Não retomar a auditoria E1/E2 antes disso; a 9ª família (pêndulo/rampa) tem ficha e revisão, falta registrar no JSON.
- **GALERIA PALITO (2026-11-29):** intercalada a pedido do usuário e concluída antes de retomar acervo. `scripts/galeria.py` tem caixa Rejeitado reversível, selo vermelho e filtro Rejeitados; salva coluna própria no CSV de publicações, preservando datas/obs. Três testes isolados passaram, incluindo interface Chromium; sem rejeitar vídeos reais. Evidência em `.data/auditorias/galeria-rejeitados.*`. Nenhum processo da galeria estava aberto; ao abrir pelo atalho, usa o código atualizado.
- **RIOS VALIDADO PELO USUÁRIO:** após esclarecer que a ficha orienta o sistema, usuário disse "Muito bom então! Pode prosseguir" (2026-11-28). Os 12 IDs editoriais, provas/revisão e RIO-01..05 permanecem preservados; E2 pendente. Não reiniciar essa família ou interpretar aprovação editorial como aprovação do motor/final.
- **MECANISMOS COMPARATIVOS VALIDADO PELO USUÁRIO:** "sim, prosseguir" (2026-11-28). Seus 18 IDs E1 e os 12 de rios permanecem preservados; CMP-01..06/RIO-01..05 ainda exigem E2. Mesmo plano, sem refazer fichas validadas.
- **ESCALA VALIDADO PELO USUÁRIO:** "Sim, mas antes..." autorizou continuar e intercalar o marcador da galeria. Seus 12 IDs e as famílias anteriores permanecem preservados; acumulado 42 IDs E1, E2 pendente.
- **ACERVO VALIDADO PELO USUÁRIO:** "1. Sim, prosseguir" (2026-11-29). Nove IDs E1 e provas preservados, acumulado anterior 51; ACR-01..05 mantêm E2 pendente. Sem reabrir fotos/finais ou refazer famílias.
- **EXPERIMENTO VALIDADO PELO USUÁRIO:** "sim, pode prosseguir, me liste o que falta" (2026-11-29). Seus 20 IDs/provas/revisão e EXP-01..05 permanecem preservados, E2 pendente. Quinta ficha não precisa ser refeita.
- **CONTINUIDADE/TRANSIÇÕES VALIDADA PELO USUÁRIO:** "Sim valido" e depois "Pode continuar" (2026-11-29). Seus cinco IDs E1, parecer/testes e TRA-01..05 preservados em `.data/auditorias/integracao-acervo/familias/continuidade-transicoes*`; blocos locais ainda não integrados. As seis famílias iniciais totalizavam 76/386 E1, sem fechar nenhuma etapa global.
- **MATEMÁTICA VISUAL VALIDADA PELO USUÁRIO:** opção1 (2026-11-29). Vinte IDs e provas/revisão preservados em `.data/auditorias/integracao-acervo/familias/matematica-visual*`; MAT-01..05 e toda E2 pendentes. Acumulado anterior96/386 E1; não refazer família.
- **PARADA PARA VALIDAÇÃO E1-01: queda/lancamento.** Ficha `agent-skills/direcao-audiovisual/references/familias/fisica-queda-lancamento.md`; auditoria/provas/revisão em `.data/auditorias/integracao-acervo/familias/fisica-queda-lancamento*`. Dois cenários/oito ações, dez IDs E1 revisados planejamento_apto, dois exercícios novos. Explicita tempo físico versus visual, escalas normalizadas, setas antes/depois do movimento e som de impacto antecipado. Skills/consulta integradas; exemplo contraditório antigo na Professor corrigido para ensaio técnico sem voz e reconferido. Sem renderer novo/alteração de episódios. 54 testes em33,24s,56 cópias skills,13 hashes e44 links conferidos; JSON do exemplo válido. Só10 registros E1 alterados,376 anteriores e toda E2 preservados. Acumulado106/386,280 E1/386 E2 pendentes. FIS-01..06 abertos. Usuário valida esta oitava família; depois pêndulo/plano inclinado (período/energia, forças/atrito e relógios). Etapas1/2 globais reabertas; demais IDs obrigatórios.
- **LISTA DO QUE FALTA:** `.data/auditorias/integracao-acervo/pendencias-evolucao.md` e `.json`, derivada do controle após esta entrega, com todos os IDs restantes e critérios E1..E5. Próximo agente deve consultá-la junto do status, preservando esta mesma evolução.
- **CONTROLE DE FECHAMENTO:** etapas 1/2 reabertas; 3/4/5 aguardam suas dependências. O comando confronta inventário real, variantes, assinaturas de arquivos e provas/revisões dos recursos e dos blocos E1-01..E5-01. Não afirmar conclusão com base nos testes anteriores. Fechamento exige `studio evolucao status --verificar-fechamento` e revisão independente do escopo inteiro.

### Contexto e evidências parciais preservados

- **CORREÇÃO DO USUÁRIO (2026-11-28):** o acervo existente deveria ter sido o ponto de partida das etapas 1 e 2. Foi incorreto declará-las concluídas globalmente com evidências concentradas nos seis novos componentes e empurrar descoberta/orientação do restante para a etapa 3. Etapas 1 e 2 REABERTAS. Não avançar ao acabamento antes de corrigir a cobertura integrada. Existem um motor Sets e um catálogo com 63 cenários/217 ações; a lacuna foi de cobertura editorial/técnica, não dois renderizadores.
- **Correção inicial implementada:** `studio repertorio` é uma projeção do catálogo executável único, com antigos e novos, fichas e exemplos/variantes derivados dos demos existentes. Não copia as ações para um segundo banco. As seis receitas foram desvinculadas da equivalência um-para-um com `motion-*`; skills orientam consultar o repertório inteiro. `broll` mostra receitas candidatas e `direcao` expõe recursos lidos do roteiro real. Associações são preliminares, não aprovação artística ou seletor semântico automático.
- **Verificação da correção inicial:** 109 regressões passaram; 32 testes dirigidos passaram após os ajustes finais. Montagem/execução dos 63 cenários e variantes em Chromium vertical/wide, sem erros capturados; não é aprovação artística das 217 ações. Consultas reais, diagnóstico e revisão independente em `.data/auditorias/integracao-acervo/`. As duas observações do revisor (filtros com ID e parâmetros de variantes) foram corrigidas e rechecadas. Nenhum vídeo renderizado nesta correção.
- **Retomada exata das etapas 1 e 2:** usar o repertório unificado para revisar por família a adequação das ações à fala, composição, variantes, contatos do Palito, limitações, exemplos, custo e evidências. Completar cobertura dos módulos fora de `set` e distinguir blocos vendorizados de recursos integrados. Testes de montagem/execução em Chromium não substituem avaliação do mecanismo, legibilidade ou movimento. Registrar matriz de cobertura e casos reais antigos+novos antes de fechar as etapas. Só depois: acabamento comum da etapa 3, comparação editorial da 4 e atlas/globo da 5. Preservar episódios/finais existentes, sem novo lote/renderização em massa por esta correção.

- **Entrega parcial anterior da etapa 2 preservada:** seis cenários `motion-*` em Sets/Guide, CLI `studio motion list|demo|compare`, parâmetros tipados, eventos por palavra/ms inteiro, câmera por alvo e contato da garrafa na mão do mesmo frame. Suas evidências continuam válidas para o material examinado; não concluem a integração do acervo inteiro.
- **Verificação atual:** 93 testes passaram em 59,28 s (`tests/test_motion.py tests/test_sets.py tests/test_brief.py tests/test_direction.py tests/test_contracts.py tests/test_longform.py .tmp/test_direction_skill_validation.py`). Corrigidos engrenamento, rodas no obstáculo, pega/jato, cabeçalho/rosto, continuidade da mão nas trocas de reach, recorte independente dos painéis e troca de rótulos sem sobreposição. Fixture de crédito usa `author`, conforme o motor. Não há nova mudança de código planejada nesta parte.
- **Revisão independente final:** `revisao-final-independente.md` declara `visual_apto` nas amostras dos MP4s finais: 18 verticais, 18 wide, 3 de cada versão antes/depois e um quadro em 6400 ms; sem bloqueantes observados. Código/sondas anteriores em `revisao-independente/`. A continuidade de IK também passou na composição real (delta0 nas fronteiras medidas); houve testes nos dois formatos. Áudio validado tecnicamente e PCM idêntico na comparação; sem escuta artística ou inspeção de todos os frames.
- **Entrega/evidências:** `.data/auditorias/motion-parte2/ENTREGA.md`, `validacao-autor.json`, `qa-exportacoes.json`, `qa-cache.json`, `continuidade.json`, `layout-autor.json` e métodos. Galeria vertical: `2a73770c5c83b106dca7/vertical-remoto.mp4`; wide: `d633fd506dd3c542c014/wide-remoto.mp4`; comparação de 6,6 s com voz existente: `fc9fb45f55bea2735775/antes-depois-remoto.mp4`. Tudo sob a auditoria motion-parte2. 42 s por galeria, 15 fps, dois workers: 171,550 s vertical e 167,301 s wide; cache ~1 s, sem alterar mtime dos vídeos. Quatro verificações de entrega passaram além dos 93 testes. Lint mantém diagnóstico de fontes estáticas/avisos herdados; compilador resolve fontes locais. Não declarar lint integralmente limpo.
- **Etapa 3 aguardando integração:** quando 1 e 2 estiverem comprovadas no acervo inteiro, pesquisar/aplicar ilustração e acabamento de Anidoodle/Motionsmith na base existente, preservando personas/rig. Descoberta e orientação de uso não são pendência a empurrar para essa etapa. Downloads novos seguem AGENTS; sem reabrir finais antigos automaticamente.

- **IMPLEMENTAÇÃO POR PARTES AUTORIZADA:** usuário pediu começar, com pesquisa/fontes atualizadas, skills que ensinem decisões profissionais e receitas detalhadas; sem execução superficial. Começamos pela parte 1 da ordem aprovada (direção + especificação das receitas). Nenhum vídeo novo foi produzido ou final anterior alterado.
- **Entrega parcial anterior da etapa 1:** `agent-skills/direcao-audiovisual/` contém skill, seis receitas detalhadas, método, inventário real do motor, contrato, fontes primárias e exemplo em Encontro das Águas. `src/studio/direction.py` e comando `studio direcao` validam planos contra cenas/ordem/âncoras/intervalos em ms; não animam nem aprovam imagem/áudio. AGENTS e skills de operação/qualidade/persona integrados; cópias Claude/Codex sincronizadas (30 cópias de arquivos conferidas por hash, zero divergências). As aplicações visuais foram entregues depois, na parte 2.
- **Verificação da parte 1:** Docker iniciado pelo executável instalado e `studio doctor` OK. `scripts/test.cmd tests/test_direction.py tests/test_contracts.py .tmp/test_direction_skill_validation.py --tb=short`: 30 passaram (6,75 s), incluindo validador oficial `skill-creator` dentro da imagem, sem instalar dependências no host. Links locais e sintaxe Python/JSON conferidos; exemplo validado contra roteiro real. Revisão independente concluiu **planejamento_apto**, sem bloqueantes abertos; identificou e retestou uma correção de prontidão com limitações declaradas. Exercícios em GTA (cerco/pneus) e Acre (tratado/condicoes) passaram estruturalmente, com lacunas técnicas preservadas. Revisor executou 26 testes e mais 2 verificações de integridade, sem alterar projetos. Relatório: `.data/auditorias/direcao-parte1/revisao-independente.md`; sondas/hashes e `validacao-autor.json` na mesma pasta. Visual/movimento/áudio/desempenho de novos componentes NÃO foram validados nesta parte.
- **Situação das partes:** 1) direção/uso do acervo reaberto; 2) integração/validação do acervo reaberta, com seis exemplos entregues; 3) acabamento aguarda correção de 1/2; 4) comparação editorial ampla pendente; 5) atlas/globo pendente.
- **Plano e ordem APROVADOS:** 1) selecionar primeiras receitas com Huashu/Shotcraft; 2) implementar na base HyperFrames/GSAP aproveitando componentes locais; 3) melhorar ilustração/acabamento com Anidoodle/Motionsmith; 4) validar o mesmo trecho antes/depois com revisor independente; 5) integrar atlas/globo à biblioteca de cenas. A conclusão global das etapas 1 e 2 foi reaberta nesta correção.
- **Papel dos repositórios no plano aprovado:** Huashu → gramáticas explicativas e composição nas skills + demonstrações adaptadas; Shotcraft → receitas de planos/câmera/transições e som convertidas em componentes HyperFrames; Anidoodle → ilustração, texturas e objetos consistentes, sem substituir automaticamente o rig do Palito; Motionsmith → curvas/tipografia/SFX e inspeção, efeitos pesados só após benchmark; iArt → consultar pacotes específicos de mapas, dados e explainers; Extreme Motion Design + Motion Film → contratos de direção e critérios do revisor independente. HyperFrames/GSAP permanecem base; catálogo local existente deve ser avaliado/reaproveitado. Manim, Motion Canvas, Rive, Remotion e outros motores ficam para lacunas demonstradas, sem adoção automática. Aprovar o plano não equivale a instalar indiscriminadamente esses projetos.
- **Como incorporar:** separar conhecimento editorial (skills), implementação reutilizável (componentes com parâmetros e gatilhos da fala, acessíveis pelo roteiro) e validação (revisor independente + QC técnico). Cada capacidade precisa de exemplo visual, uso recomendado, custo local e teste de determinismo/cache; receitas Remotion ou de outros motores exigem adaptação ou clipe pré-renderizado, não são plugins diretos. Pesquisa da parte 1 incluiu cartas e código de Huashu/Shotcraft, referências de revisão e documentação GSAP/W3C; não houve auditoria exaustiva dos repositórios nem benchmark visual.
- **Decisões da abordagem:** skills por função no agente principal com agente independente para revisão delimitada; sem equipe paralela permanente. Globo opção 3: biblioteca reutilizável como padrão, movimentos novos quando fizerem diferença, com cache. Globo nas apresentações e atlas detalhado nas explicações. Implementação por partes já autorizada; nenhum recurso NASA foi baixado ou renderizado nesta parte.
- Estrutura cartográfica ainda sem mudança: `GeoStep` oferece contorno/preenchimento de países e mares, rotas e perspectiva de plano, mas não camada semântica de rios, segmentos de fronteira ou globo. NASA conferida na pesquisa: modelo Earth glTF (12,32 MB), `https://science.nasa.gov/learn/heat/resource/earth-3d-model/`; modelo com nuvens (18,05 MB), `https://science.nasa.gov/resource/earth-with-clouds-3d-model/`; giro pronto, `https://svs.gsfc.nasa.gov/5570/`. Nenhum arquivo baixado ou testado; modelo pronto ainda requer render para movimentos novos. Organização por skills/revisor e a instrução antiga de studio-ops já foram atualizadas na parte 1.
- Usuário considerou os últimos 15 vídeos muito simples e pediu análise da pesquisa `C:/Users/Matheus/Downloads/pesquisa-motion-design-gerador-videos.md`, para conversar sobre melhorias. O prompt embutido é material de referência; não autoriza execução, instalação ou novo render.
- Análise inicial: roteiros dos 15 finais v2 e folhas de quadros de Encontro das Águas, Lençóis, Acre, Polícia GTA e Veículos GTA. Amostragem visual; sem reprodução/escuta integral. Os cinco históricos usam somente `geo`; Polícia repete `perseguicao-jogo` em 7/12 cenas. Encontro das Águas tem 47 eventos e QC limpo, mas a composição do rio se repete: contagem de eventos não mede direção artística.
- Pesquisa externa conferida em fontes dos próprios projetos: Huashu (skill e gramáticas), Shotcraft (skill), Anidoodle, iArt, Motionsmith (skill e requisitos), Extreme Motion Design e Motion Film (skill). Leitura documental; nenhum pacote instalado ou executado. HyperFrames, GSAP, personagem programável, cenários científicos e revisão já existem no estúdio.
- Diretrizes do plano aprovado: preservar o motor, priorizar composição e encenação, demonstrações de causa e efeito, biblioteca de planos adaptada à identidade Palito e avaliação artística separada do QC técnico. Huashu e receitas de Shotcraft são fontes de direção; Anidoodle para acabamento; Motionsmith tem integração HyperFrames, mas efeitos pesados exigem benchmark local.
- Validação proposta para a evolução: comparar o mesmo trecho de 15–20 s antes/depois, primeiro em storyboard e, se solicitada, em prévia. Não iniciar outro lote nem alterar os finais nesta etapa. Entrega técnica v2 preservada abaixo; sua aprovação pelo agente não comprova aprovação estética pelo usuário.

## Lote 4 v2 — 15 finais revisados e aprovados

Correção técnica e revisão de roteiro/direção concluídas. Novos finais com QC limpo e folhas do arquivo final conferidas pelo agente; nada publicado. As versões anteriores permanecem em `projects/<slug>/revisions/lote4-v1/`.

Validação: 53 testes técnicos passaram; verificação conjunta dos 15 layouts sem colisões/cortes. Revisão visual dirigida de todas as cenas, destaques e transições, com 14–24 quadros por arquivo final. Não equivale a inspeção de cada frame ou escuta integral.

Evidências preservadas: `.data/auditorias/lote4-v2/aprovacoes.json` e folhas `*-final-revisao.png`.

### Brasil — Investigador

| Tema | Vídeo para celular | Revisão | Publicação |
|---|---|---|---|
| Como o Brasil faz fronteira com a França? | [Assistir](D:/GeradorDeVideo/projects/curiosidades-fronteira-franca/output/curiosidades-fronteira-franca_remoto.mp4) | [24 quadros](D:/GeradorDeVideo/.data/auditorias/lote4-v2/curiosidades-fronteira-franca-final-revisao.png) | [Textos](D:/GeradorDeVideo/projects/curiosidades-fronteira-franca/output/publicacao.md) · [Capa](D:/GeradorDeVideo/projects/curiosidades-fronteira-franca/output/capa.jpg) |
| O Brasil continua depois do Oiapoque? | [Assistir](D:/GeradorDeVideo/projects/curiosidades-caburai/output/curiosidades-caburai_remoto.mp4) | [24 quadros](D:/GeradorDeVideo/.data/auditorias/lote4-v2/curiosidades-caburai-final-revisao.png) | [Textos](D:/GeradorDeVideo/projects/curiosidades-caburai/output/publicacao.md) · [Capa](D:/GeradorDeVideo/projects/curiosidades-caburai/output/capa.jpg) |
| Por que esses rios correm lado a lado? | [Assistir](D:/GeradorDeVideo/projects/curiosidades-encontro-aguas/output/curiosidades-encontro-aguas_remoto.mp4) | [24 quadros](D:/GeradorDeVideo/.data/auditorias/lote4-v2/curiosidades-encontro-aguas-final-revisao.png) | [Textos](D:/GeradorDeVideo/projects/curiosidades-encontro-aguas/output/publicacao.md) · [Capa](D:/GeradorDeVideo/projects/curiosidades-encontro-aguas/output/capa.jpg) |
| Quem enche as lagoas dos Lençóis Maranhenses? | [Assistir](D:/GeradorDeVideo/projects/curiosidades-lencois/output/curiosidades-lencois_remoto.mp4) | [24 quadros](D:/GeradorDeVideo/.data/auditorias/lote4-v2/curiosidades-lencois-final-revisao.png) | [Textos](D:/GeradorDeVideo/projects/curiosidades-lencois/output/publicacao.md) · [Capa](D:/GeradorDeVideo/projects/curiosidades-lencois/output/capa.jpg) |
| Brasília foi desenhada para parecer um avião? | [Assistir](D:/GeradorDeVideo/projects/curiosidades-brasilia-aviao/output/curiosidades-brasilia-aviao_remoto.mp4) | [23 quadros](D:/GeradorDeVideo/.data/auditorias/lote4-v2/curiosidades-brasilia-aviao-final-revisao.png) | [Textos](D:/GeradorDeVideo/projects/curiosidades-brasilia-aviao/output/publicacao.md) · [Capa](D:/GeradorDeVideo/projects/curiosidades-brasilia-aviao/output/capa.jpg) |

### História e mapas — Viajante

| Tema | Vídeo para celular | Revisão | Publicação |
|---|---|---|---|
| Como o Acre entrou no mapa do Brasil? | [Assistir](D:/GeradorDeVideo/projects/historia-acre/output/historia-acre_remoto.mp4) | [14 quadros](D:/GeradorDeVideo/.data/auditorias/lote4-v2/historia-acre-final-revisao.png) | [Textos](D:/GeradorDeVideo/projects/historia-acre/output/publicacao.md) · [Capa](D:/GeradorDeVideo/projects/historia-acre/output/capa.jpg) |
| Como a Cisplatina virou o Uruguai? | [Assistir](D:/GeradorDeVideo/projects/historia-cisplatina/output/historia-cisplatina_remoto.mp4) | [20 quadros](D:/GeradorDeVideo/.data/auditorias/lote4-v2/historia-cisplatina-final-revisao.png) | [Textos](D:/GeradorDeVideo/projects/historia-cisplatina/output/publicacao.md) · [Capa](D:/GeradorDeVideo/projects/historia-cisplatina/output/capa.jpg) |
| O projeto francês em São Luís | [Assistir](D:/GeradorDeVideo/projects/historia-franca-equinocial/output/historia-franca-equinocial_remoto.mp4) | [22 quadros](D:/GeradorDeVideo/.data/auditorias/lote4-v2/historia-franca-equinocial-final-revisao.png) | [Textos](D:/GeradorDeVideo/projects/historia-franca-equinocial/output/publicacao.md) · [Capa](D:/GeradorDeVideo/projects/historia-franca-equinocial/output/capa.jpg) |
| Por que os holandeses ocuparam Pernambuco? | [Assistir](D:/GeradorDeVideo/projects/historia-pernambuco-holandes/output/historia-pernambuco-holandes_remoto.mp4) | [24 quadros](D:/GeradorDeVideo/.data/auditorias/lote4-v2/historia-pernambuco-holandes-final-revisao.png) | [Textos](D:/GeradorDeVideo/projects/historia-pernambuco-holandes/output/publicacao.md) · [Capa](D:/GeradorDeVideo/projects/historia-pernambuco-holandes/output/capa.jpg) |
| A fuga que trouxe a corte portuguesa ao Brasil | [Assistir](D:/GeradorDeVideo/projects/historia-corte-atlantico/output/historia-corte-atlantico_remoto.mp4) | [24 quadros](D:/GeradorDeVideo/.data/auditorias/lote4-v2/historia-corte-atlantico-final-revisao.png) | [Textos](D:/GeradorDeVideo/projects/historia-corte-atlantico/output/publicacao.md) · [Capa](D:/GeradorDeVideo/projects/historia-corte-atlantico/output/capa.jpg) |

### GTA VI — Geek

| Tema | Vídeo para celular | Revisão | Publicação |
|---|---|---|---|
| Quando o clima de GTA VI parou de mudar | [Assistir](D:/GeradorDeVideo/projects/tecnologia-gta-clima/output/tecnologia-gta-clima_remoto.mp4) | [24 quadros](D:/GeradorDeVideo/.data/auditorias/lote4-v2/tecnologia-gta-clima-final-revisao.png) | [Textos](D:/GeradorDeVideo/projects/tecnologia-gta-clima/output/publicacao.md) · [Capa](D:/GeradorDeVideo/projects/tecnologia-gta-clima/output/capa.jpg) |
| O que mudou na física dos veículos de GTA VI? | [Assistir](D:/GeradorDeVideo/projects/tecnologia-gta-veiculos/output/tecnologia-gta-veiculos_remoto.mp4) | [24 quadros](D:/GeradorDeVideo/.data/auditorias/lote4-v2/tecnologia-gta-veiculos-final-revisao.png) | [Textos](D:/GeradorDeVideo/projects/tecnologia-gta-veiculos/output/publicacao.md) · [Capa](D:/GeradorDeVideo/projects/tecnologia-gta-veiculos/output/capa.jpg) |
| Como a polícia de GTA VI decide perseguir você? | [Assistir](D:/GeradorDeVideo/projects/tecnologia-gta-policia/output/tecnologia-gta-policia_remoto.mp4) | [24 quadros](D:/GeradorDeVideo/.data/auditorias/lote4-v2/tecnologia-gta-policia-final-revisao.png) | [Textos](D:/GeradorDeVideo/projects/tecnologia-gta-policia/output/publicacao.md) · [Capa](D:/GeradorDeVideo/projects/tecnologia-gta-policia/output/capa.jpg) |
| O trabalho escondido nos personagens de GTA VI | [Assistir](D:/GeradorDeVideo/projects/tecnologia-gta-animacoes/output/tecnologia-gta-animacoes_remoto.mp4) | [24 quadros](D:/GeradorDeVideo/.data/auditorias/lote4-v2/tecnologia-gta-animacoes-final-revisao.png) | [Textos](D:/GeradorDeVideo/projects/tecnologia-gta-animacoes/output/publicacao.md) · [Capa](D:/GeradorDeVideo/projects/tecnologia-gta-animacoes/output/capa.jpg) |
| GTA VI vai além de Vice City: conheça Leonida | [Assistir](D:/GeradorDeVideo/projects/tecnologia-gta-leonida/output/tecnologia-gta-leonida_remoto.mp4) | [24 quadros](D:/GeradorDeVideo/.data/auditorias/lote4-v2/tecnologia-gta-leonida-final-revisao.png) | [Textos](D:/GeradorDeVideo/projects/tecnologia-gta-leonida/output/publicacao.md) · [Capa](D:/GeradorDeVideo/projects/tecnologia-gta-leonida/output/capa.jpg) |

### Correções principais

- Cartões de mapa contidos; fotos, documentos, rótulos, tropas e personagem separados. Símbolos e objetos terminam na cena correspondente.
- Transições sem carimbos/legendas sobrepostos; gestos do apresentador contidos no quadro; comparação e ênfase deixam de disputar a mesma área.
- Roteiros/direção revisados: mecanismos específicos, fotos e recortes ligados à fala, cartografia de acervo identificada e documentos ampliados. Voz válida reaproveitada em cache.
- QC mede os elementos antes omitidos e revisa todas as cenas. Instruções de qualidade atualizadas e sincronizadas para Codex e Claude.

### Imagens novas utilizadas

- Rockstar Games, gratuitas: fauna do Grassrivers, estrada/fauna de Mount Kalaga e atividades nas Leonida Keys.
- Wikimedia Commons: corrida Gulf Racing, trabalho nos boxes da F1 e mapa sul-americano de Joseph Meyer (1834). Fontes/autores em `.license.json` e nos créditos dos vídeos.

## Histórico da auditoria e correção do lote 4 (v1 reprovada)
- **RETOMADA AUTORIZADA — opção 2:** corrigir layout/QC e revisar roteiro/direção. Pilotos Acre e Polícia primeiro; validar os defeitos com regressões e quadros dirigidos antes de aplicar ao restante do lote. Preservar v1. Não reutilizar a aprovação antiga nem os helpers antigos de autoria. Produção/revisão autônomas autorizadas; publicar continua dependendo do usuário.
- Usuário assistiu e reprovou a qualidade: sobreposições e elementos saindo da tela. Os 15 finais existem, mas o status anterior de prontos/aprovados está revogado. Arquivos preservados; nada publicado.
- **Correção v2 em execução:** v1 preservada em `projects/<slug>/revisions/lote4-v1`; motor de layout/transições e cobertura do QC corrigidos (53 testes passaram; verificação conjunta dos 15 layouts limpa). Roteiro/direção dos 15 revisados. Acervo GTA conferido; quatro imagens oficiais gratuitas adicionais (fauna do pântano, estrada/fauna de Kalaga e atividades nas Keys), todas com `.license.json`. Acre: prévia de 96 s aprovada após 14 quadros reais e QC limpo, final enfileirado. Polícia: primeira prévia limpa e 21 quadros conferidos; recorte da abordagem ajustado, segunda prévia enfileirada. Outros 13 com direção revisada e prévias na fila. Aprovação v1 continua revogada. Evidência de cada aprovação v2, com folha preservada: `.data/auditorias/lote4-v2/aprovacoes.json`. Só registros `final` desse arquivo estão prontos. 15 finais v2 concluídos e aprovados; ponto de retomada atual e links acima.
- **Cobertura:** 300 quadros extraídos das prévias reais (20 por vídeo, incluindo destaques, cartões e transições) e seis ampliações. Amostragem dirigida, sem alegar inspeção de cada frame ou escuta integral.
- Evidências: [painel com seis defeitos](D:/GeradorDeVideo/.data/auditorias/lote4-2026-11-26/evidencias.png); [achados estruturados](D:/GeradorDeVideo/.data/auditorias/lote4-2026-11-26/auditoria.json). Cada folha completa está vinculada pelo nome do vídeo abaixo.

### Por que o QC deu limpo
1. `map-v1/index.html:110`: cartões `.gshow` em 110 px e `white-space: nowrap`, sem limite de largura nem ajuste ao quadro. `guide.js:434` anima posição/escala/rotação sem conter o texto nas bordas.
2. `map-v1/index.html:820`: a medição de layout ignora os cartões/objetos do `#gshow` e as fotos/rótulos fotográficos do mapa; por isso os cortes e colisões vistos não entraram no relatório.
3. `explainer-v1/index.html:597`: permite sobreposição de ênfase com texto da cena/foto/cenário. `mapform.py:480` também ignora colisões entre objetos com o mesmo nome genérico.
4. `revisar.py:246`: sem suspeitas, a folha tende a mostrar só abertura, 60% e fecho; não todos os destaques e transições. A revisão visual anterior do agente foi insuficiente e aprovou o lote indevidamente.
5. Os testes de catálogo/sincronia/ritmo não demonstram legibilidade ou boa direção. Contar disparos e trocas não garante que cada ação explique a fala.

### Defeitos por vídeo e propostas
P1 = leitura/visibilidade comprometida; P2 = direção, demonstração ou coerência a refazer. P2 não significa nova aprovação.

| Prévia / folha de quadros | Prioridade | Tempos (s) | Defeito observado | Melhoria proposta |
|---|---|---|---|---|
| [Como o Brasil faz fronteira com a França?](D:/GeradorDeVideo/.data/auditorias/lote4-2026-11-26/curiosidades-fronteira-franca.png) | P1 | 13,600; 21,867; 58,067 | Ênfase sobre o comparativo da Guiana; carimbo DESCARTADO invade a entrada do planeta; boneco passa pela legenda da foto na transição. | Dar exclusividade ao comparativo, encerrar o carimbo com sua cena e manter o boneco numa faixa protegida nas trocas. |
| [O Brasil continua depois do Oiapoque?](D:/GeradorDeVideo/.data/auditorias/lote4-2026-11-26/curiosidades-caburai.png) | P1 | 36,000; 45,200 | A frase sobre ser mais ao norte cobre os cartões de latitude; 1998 aparece em duas camadas grandes. | Destacar a coluna correspondente, sem texto por cima; apresentar o ano uma única vez e ampliar o mapa local. |
| [Por que esses rios correm lado a lado?](D:/GeradorDeVideo/.data/auditorias/lote4-2026-11-26/curiosidades-encontro-aguas.png) | P1 | 29,800; 38,400; 46,800 | Títulos grandes ocupam a área dos rótulos e das entradas dos rios; o mesmo desenho se repete durante mecanismos diferentes. | Reservar cabeçalho fora do desenho e mostrar velocidade, temperatura e mistura com mudanças visuais próprias, sincronizadas com a fala. |
| [Quem enche as lagoas dos Lençóis Maranhenses?](D:/GeradorDeVideo/.data/auditorias/lote4-2026-11-26/curiosidades-lencois.png) | P1 | 17,467; 19,467; 44,467 | Carimbo OLHE O CÉU atravessa a frase; persiste na entrada da cena seguinte; o boneco transita entre cenário e foto atravessando conteúdo. | Um único destaque por vez, saída do carimbo antes da troca e trajetória do personagem fora da área das imagens/legendas. |
| [Brasília foi desenhada para parecer um avião?](D:/GeradorDeVideo/.data/auditorias/lote4-2026-11-26/curiosidades-brasilia-aviao.png) | P2 | 24,867; 31,800; 46,267 | Destaques disputam espaço com o desenho dos eixos; o croqui/aéreo se repetem e o personagem cruza a foto na mudança de cenário. | Desenhar os eixos em área maior, com um traço por fala; usar realce sobre o croqui e reduzir textos centrais e repetições. |
| [Como o Acre entrou no mapa do Brasil?](D:/GeradorDeVideo/.data/auditorias/lote4-2026-11-26/historia-acre.png) | P1 | 08,067; 15,667; 64,400; 74,267; 89,867 | Cartões CONTROLE EM DISPUTA, SOBERANIA BOLIVIANA e DINHEIRO + TERRITÓRIO + FERROVIA ficam cortados; outros cartões cobrem fotos/documentos. | Conter cartões na área segura, quebrar frases em até duas linhas e separar cartão, retrato/documento, data e personagem. |
| [Como a Cisplatina virou o Uruguai?](D:/GeradorDeVideo/.data/auditorias/lote4-2026-11-26/historia-cisplatina.png) | P1 | 69,067; 75,400; 84,600 | ESTADO INDEPENDENTE, POSIÇÃO ESTRATÉGICA e FRONTEIRAS TÊM HISTÓRIA saem pelas laterais; Viajante cobre a foto na caminhada. | Cartões com largura limitada e posição fixa; deslocar foto e corredor do personagem; mostrar a transformação territorial, não apenas pontos. |
| [O projeto francês em São Luís](D:/GeradorDeVideo/.data/auditorias/lote4-2026-11-26/historia-franca-equinocial.png) | P1 | 42,400; 60,467; 66,133; 85,600 | ROUPA FRANCESA · 1614, FIM DO PROJETO COLONIAL e CAMADAS DE HISTÓRIA cortados; cartões passam sobre os retratos. | Limitar texto e escala, separar o retrato do cartão e limpar símbolos de batalha quando a narrativa passa a cidade/patrimônio. |
| [Por que os holandeses ocuparam Pernambuco?](D:/GeradorDeVideo/.data/auditorias/lote4-2026-11-26/historia-pernambuco-holandes.png) | P1 | 14,933; 49,867; 87,333; 95,333 | Cartões de terras/escravidão e ocupação/controle cortados; PORTO + CIDADE disputa a mesma região da foto e do Viajante. | Cartões curtos em área reservada, foto maior fora da rota do boneco e focos separados para açúcar, porto e ocupação. |
| [A fuga que trouxe a corte portuguesa ao Brasil](D:/GeradorDeVideo/.data/auditorias/lote4-2026-11-26/historia-corte-atlantico.png) | P1 | 24,733; 31,267; 58,933; 81,333 | UM GOVERNO EM VIAGEM, SEMANAS NO ATLÂNTICO e desembarque cortados; cartão/personagem cobrem a foto do Paço. | Conter cartões; alternar visão geral da travessia, aproximação da chegada e documento em tamanho legível, com o personagem ao lado. |
| [Quando o clima de GTA VI parou de mudar](D:/GeradorDeVideo/.data/auditorias/lote4-2026-11-26/tecnologia-gta-clima.png) | P1 | 20,400; 54,000 | Vamos à nota oficial se sobrepõe a Atualização oficial/data; Sem causa inventada se sobrepõe a Causa interna não divulgada. | Substituir a cartela anterior em vez de sobrepor frases; demonstrar clima travado versus transição, com qualificação curta e fora do centro. |
| [O que mudou na física dos veículos de GTA VI?](D:/GeradorDeVideo/.data/auditorias/lote4-2026-11-26/tecnologia-gta-veiculos.png) | P2 | 18,600; 44,600; 70,800 | Destaques dominam o espaço de mecanismos pequenos; fotos de veículos são usadas onde a fala pede entender uma ação física. | Ampliar veículo/avião e setas; demonstrar suspensão, impacto e forças em etapas. Manter títulos fora da área do mecanismo. |
| [Como a polícia de GTA VI decide perseguir você?](D:/GeradorDeVideo/.data/auditorias/lote4-2026-11-26/tecnologia-gta-policia.png) | P1 | 44,400; 57,067; 66,200; 69,600 | Não é uma mente humana cobre Condições/regras/Escolha de ações; os destaques cobrem o comparativo; foto de abordagem ilustra ataque aos pneus sem mostrar a ação. | Trocar cartelas em sequência; realçar uma coluna de cada vez; mostrar bloqueio, cerco e pneu em demonstrações visuais distintas. |
| [O trabalho escondido nos personagens de GTA VI](D:/GeradorDeVideo/.data/auditorias/lote4-2026-11-26/tecnologia-gta-animacoes.png) | P2 | 03,667; 29,600–37,400; 53,067 | Olha a calçada acompanha uma vista aérea sem personagens em destaque; a porta não discrimina as ações; fábrica genérica aparece na fala sobre coerência do mundo. | Enquadrar NPCs; dividir aproximação, mão/maçaneta, abertura e passagem; substituir fábrica por uma interação pertinente à fala. |
| [GTA VI vai além de Vice City: conheça Leonida](D:/GeradorDeVideo/.data/auditorias/lote4-2026-11-26/tecnologia-gta-leonida.png) | P1 | 11,333; 65,867; 73,000 | Texto grande repete o aviso do guia; Não representa distâncias e Perceba as mudanças cobrem os nomes das regiões. | Um aviso pequeno e persistente; preservar a leitura do guia, destacar uma região por vez e usar imagens/miniaturas correspondentes. |

### Ordem recomendada de correção (ainda não executada)
1. Corrigir o componente comum dos cartões de mapa: largura máxima, quebra/ajuste de texto com tamanho legível, margens seguras durante todo o voo/escala e região fixa sem cobrir foto, data ou personagem.
2. Corrigir composição dos verticais: uma mensagem principal por vez; retirar/ocultar a anterior; reservar espaço para os rótulos dos diagramas; encerrar efeitos com sua cena; impedir que o boneco atravesse conteúdo durante transições.
3. Ampliar QC: registrar cartões e fotos do mapa, identificar elementos individualmente, retirar permissões genéricas de sobreposição e testar início/meio/pico/fim das animações e cenas vizinhas simultâneas.
4. Validar dois pilotos — Acre e Polícia — nos trechos defeituosos, antes de estender ao lote. Depois revisar direção: transformação territorial nos históricos, demonstrações de mecanismos/ações no GTA e menos repetição de fotos/cartelas.
5. Monitorar a fila mecanicamente; reunir resultados e quadros em lote. O agente intervém após resultados concretos, sem ficar consultando porcentagens. Isso economiza tokens sem reduzir a revisão necessária.

### Arquivos da entrega anterior (preservados; não são uma aprovação atual)

| Vídeo | Cópia leve | Final | Capa | Publicação |
|---|---|---|---|---|
| Como o Brasil faz fronteira com a França? | [Assistir](D:/GeradorDeVideo/projects/curiosidades-fronteira-franca/output/curiosidades-fronteira-franca_remoto.mp4) | [MP4](D:/GeradorDeVideo/projects/curiosidades-fronteira-franca/output/curiosidades-fronteira-franca.mp4) | [Capa](D:/GeradorDeVideo/projects/curiosidades-fronteira-franca/output/capa.jpg) | [Textos](D:/GeradorDeVideo/projects/curiosidades-fronteira-franca/output/publicacao.md) |
| O Brasil continua depois do Oiapoque? | [Assistir](D:/GeradorDeVideo/projects/curiosidades-caburai/output/curiosidades-caburai_remoto.mp4) | [MP4](D:/GeradorDeVideo/projects/curiosidades-caburai/output/curiosidades-caburai.mp4) | [Capa](D:/GeradorDeVideo/projects/curiosidades-caburai/output/capa.jpg) | [Textos](D:/GeradorDeVideo/projects/curiosidades-caburai/output/publicacao.md) |
| Por que esses rios correm lado a lado? | [Assistir](D:/GeradorDeVideo/projects/curiosidades-encontro-aguas/output/curiosidades-encontro-aguas_remoto.mp4) | [MP4](D:/GeradorDeVideo/projects/curiosidades-encontro-aguas/output/curiosidades-encontro-aguas.mp4) | [Capa](D:/GeradorDeVideo/projects/curiosidades-encontro-aguas/output/capa.jpg) | [Textos](D:/GeradorDeVideo/projects/curiosidades-encontro-aguas/output/publicacao.md) |
| Quem enche as lagoas dos Lençóis Maranhenses? | [Assistir](D:/GeradorDeVideo/projects/curiosidades-lencois/output/curiosidades-lencois_remoto.mp4) | [MP4](D:/GeradorDeVideo/projects/curiosidades-lencois/output/curiosidades-lencois.mp4) | [Capa](D:/GeradorDeVideo/projects/curiosidades-lencois/output/capa.jpg) | [Textos](D:/GeradorDeVideo/projects/curiosidades-lencois/output/publicacao.md) |
| Brasília foi desenhada para parecer um avião? | [Assistir](D:/GeradorDeVideo/projects/curiosidades-brasilia-aviao/output/curiosidades-brasilia-aviao_remoto.mp4) | [MP4](D:/GeradorDeVideo/projects/curiosidades-brasilia-aviao/output/curiosidades-brasilia-aviao.mp4) | [Capa](D:/GeradorDeVideo/projects/curiosidades-brasilia-aviao/output/capa.jpg) | [Textos](D:/GeradorDeVideo/projects/curiosidades-brasilia-aviao/output/publicacao.md) |
| Como o Acre entrou no mapa do Brasil? | [Assistir](D:/GeradorDeVideo/projects/historia-acre/output/historia-acre_remoto.mp4) | [MP4](D:/GeradorDeVideo/projects/historia-acre/output/historia-acre.mp4) | [Capa](D:/GeradorDeVideo/projects/historia-acre/output/capa.jpg) | [Textos](D:/GeradorDeVideo/projects/historia-acre/output/publicacao.md) |
| Como a Cisplatina virou o Uruguai? | [Assistir](D:/GeradorDeVideo/projects/historia-cisplatina/output/historia-cisplatina_remoto.mp4) | [MP4](D:/GeradorDeVideo/projects/historia-cisplatina/output/historia-cisplatina.mp4) | [Capa](D:/GeradorDeVideo/projects/historia-cisplatina/output/capa.jpg) | [Textos](D:/GeradorDeVideo/projects/historia-cisplatina/output/publicacao.md) |
| O projeto francês em São Luís | [Assistir](D:/GeradorDeVideo/projects/historia-franca-equinocial/output/historia-franca-equinocial_remoto.mp4) | [MP4](D:/GeradorDeVideo/projects/historia-franca-equinocial/output/historia-franca-equinocial.mp4) | [Capa](D:/GeradorDeVideo/projects/historia-franca-equinocial/output/capa.jpg) | [Textos](D:/GeradorDeVideo/projects/historia-franca-equinocial/output/publicacao.md) |
| Por que os holandeses ocuparam Pernambuco? | [Assistir](D:/GeradorDeVideo/projects/historia-pernambuco-holandes/output/historia-pernambuco-holandes_remoto.mp4) | [MP4](D:/GeradorDeVideo/projects/historia-pernambuco-holandes/output/historia-pernambuco-holandes.mp4) | [Capa](D:/GeradorDeVideo/projects/historia-pernambuco-holandes/output/capa.jpg) | [Textos](D:/GeradorDeVideo/projects/historia-pernambuco-holandes/output/publicacao.md) |
| A fuga que trouxe a corte portuguesa ao Brasil | [Assistir](D:/GeradorDeVideo/projects/historia-corte-atlantico/output/historia-corte-atlantico_remoto.mp4) | [MP4](D:/GeradorDeVideo/projects/historia-corte-atlantico/output/historia-corte-atlantico.mp4) | [Capa](D:/GeradorDeVideo/projects/historia-corte-atlantico/output/capa.jpg) | [Textos](D:/GeradorDeVideo/projects/historia-corte-atlantico/output/publicacao.md) |
| Quando o clima de GTA VI parou de mudar | [Assistir](D:/GeradorDeVideo/projects/tecnologia-gta-clima/output/tecnologia-gta-clima_remoto.mp4) | [MP4](D:/GeradorDeVideo/projects/tecnologia-gta-clima/output/tecnologia-gta-clima.mp4) | [Capa](D:/GeradorDeVideo/projects/tecnologia-gta-clima/output/capa.jpg) | [Textos](D:/GeradorDeVideo/projects/tecnologia-gta-clima/output/publicacao.md) |
| O que mudou na física dos veículos de GTA VI? | [Assistir](D:/GeradorDeVideo/projects/tecnologia-gta-veiculos/output/tecnologia-gta-veiculos_remoto.mp4) | [MP4](D:/GeradorDeVideo/projects/tecnologia-gta-veiculos/output/tecnologia-gta-veiculos.mp4) | [Capa](D:/GeradorDeVideo/projects/tecnologia-gta-veiculos/output/capa.jpg) | [Textos](D:/GeradorDeVideo/projects/tecnologia-gta-veiculos/output/publicacao.md) |
| Como a polícia de GTA VI decide perseguir você? | [Assistir](D:/GeradorDeVideo/projects/tecnologia-gta-policia/output/tecnologia-gta-policia_remoto.mp4) | [MP4](D:/GeradorDeVideo/projects/tecnologia-gta-policia/output/tecnologia-gta-policia.mp4) | [Capa](D:/GeradorDeVideo/projects/tecnologia-gta-policia/output/capa.jpg) | [Textos](D:/GeradorDeVideo/projects/tecnologia-gta-policia/output/publicacao.md) |
| O trabalho escondido nos personagens de GTA VI | [Assistir](D:/GeradorDeVideo/projects/tecnologia-gta-animacoes/output/tecnologia-gta-animacoes_remoto.mp4) | [MP4](D:/GeradorDeVideo/projects/tecnologia-gta-animacoes/output/tecnologia-gta-animacoes.mp4) | [Capa](D:/GeradorDeVideo/projects/tecnologia-gta-animacoes/output/capa.jpg) | [Textos](D:/GeradorDeVideo/projects/tecnologia-gta-animacoes/output/publicacao.md) |
| GTA VI vai além de Vice City: conheça Leonida | [Assistir](D:/GeradorDeVideo/projects/tecnologia-gta-leonida/output/tecnologia-gta-leonida_remoto.mp4) | [MP4](D:/GeradorDeVideo/projects/tecnologia-gta-leonida/output/tecnologia-gta-leonida.mp4) | [Capa](D:/GeradorDeVideo/projects/tecnologia-gta-leonida/output/capa.jpg) | [Textos](D:/GeradorDeVideo/projects/tecnologia-gta-leonida/output/publicacao.md) |

### Contexto editorial preservado
- Documentos e skills de persona, engajamento e qualidade relidos pelo Codex. Usuário confirmou GTA VI (lançamento), abrangendo bugs, física e detalhes do mundo. Reforçou riqueza de informação, animação, elementos e efeitos visuais/sonoros como padrão; em seguida aprovou os 15 temas e autorizou a produção completa.
- Distribuição e recortes aprovados: 5 curiosidades do Brasil (Investigador), 5 histórias brasileiras com mapas/animações (Viajante) e 5 GTA VI (Geek). Fase atual: produção e revisão autônoma; próximo passo é finalizar somente os episódios com prévia limpa e folha conferida.
- Base: relato de cerca de 8 publicações, melhor resposta em Brasil/mapas e cerca de 1.500 views em "Por que o Brasil fala português?". Cadernos dos três Palitos conferidos para evitar repetição.
- Pesquisa web inicial feita em 2026-11-25: Rockstar confirma jogo disponível; notas oficiais de 23/11 confirmam correções em clima, autosave, chamadas/missões e nível de procurado. Entrevistas originais da TechRadar com desenvolvedores dão base para física veicular, animação e polícia. Encontrada referência de YouTube da Gazeta sobre bugs (18/11, índice mostrou 61.738 views/1.300 likes; métricas não verificadas ao vivo e vídeo não inspecionado). Não usar esse índice como comprovação do bug nem como métrica atual.
- Recortes propostos — Investigador: fronteira Brasil–França; extremo norte no Caburaí; encontro Negro/Solimões; lagoas dos Lençóis; origem do desenho de Brasília (cruz/avião).
- Recortes propostos — Viajante: incorporação do Acre; Cisplatina/Uruguai; França Equinocial em São Luís; ocupação holandesa de Pernambuco; fuga e travessia da corte portuguesa (Lisboa–Salvador–Rio).
- Recortes propostos — Geek: bugs de lançamento já corrigidos e suas versões; física dos veículos; comportamento policial; animações de NPCs; regiões de Leonida. Mapas de jogo devem ser esquemáticos e identificados, sem tratar locais fictícios como coordenadas terrestres verificadas. Mecanismos internos só quando documentados; explicações gerais identificadas como gerais.
- Fontes-base Brasil: IBGE (Caburaí); INPA (Encontro das Águas); ICMBio (Lençóis); inventário IPHAN do conjunto cultural da República (croqui de Lucio Costa); France Diplomatie (fronteira); Arquivo Nacional (Cisplatina, cronologia de 1808); acervos/órgãos oficiais do Acre; IPHAN/Prefeitura de São Luís; Prefeitura do Recife/BN (ocupação e mapas históricos). Conferir pormenores antes da escrita.
- Fontes-chave GTA: https://www.rockstargames.com/VI ; https://www.rockstargames.com/VI/only-in-leonida ; https://support.rockstargames.com/articles/sN5pEdFYZdlvijKXd6xpJ/grand-theft-auto-vi-launch-updates-ps5-xbox-series-x-or-s ; referência de tendência https://www.youtube.com/watch?v=CiwUc-IfKbU . Atualizar versão/patch e referências antes do roteiro e da publicação.

## Histórico — Universo Palito, Fase 1 e lote 3

**LOTE 3 CONCLUÍDO (2026-11-25): 15/15 finais.** Resumo para o usuário:
- **10 aprovados pelo agente, finais prontos e enviados** (vídeo, capa, `publicacao.md`, caderno, cópia leve): mola, cancelamento de ruído,
  ovo no espelho, vombate, janela do avião, dilema do bonde, Diógenes e Alexandre, piscina de amido, zíper, Sísifo.
- **Os outros 5 foram APROVADOS pelo usuário em 2026-11-25 como estavam** (trecho parado de 5,3 a 6,3 s): aniversário,
  tela de toque, trégua de Natal, Mona Lisa e Titanic. Finais, capas e textos prontos e enviados. **LOTE 3 COMPLETO: 15/15.**
- Bug corrigido no motor: o selo do Universo Palito aparecia dentro dos mapas embutidos no vertical (`68d9c74`).
- Lições na skill `qualidade-palito` (seção 4). Nada foi postado.
- Tabela por vídeo logo abaixo; rodadas detalhadas em `projects/<slug>/plan/revisao-visual.md`.
- **Brasil em dois minutos (2026-11-25):** pacote feito a pedido do usuário para postar (`channel: historia` e
  `publicacao` adicionados ao roteiro; capa e textos em `output/`). O crédito da pintura de Frans Post vinha
  vandalizado do Commons, com uma ofensa no nome do autor, e estava gravado no vídeo: corrigido no `.license.json` e
  final refeito SEM o canal no roteiro (para manter a voz e o boneco aprovados em 2026-11-23). O pacote agora tira os
  links das fontes quando a descrição do YouTube passa de 5.000 caracteres.


| Nº | Palito | Tema e gancho aprovado |
|---:|---|---|
| 1 | Cientista | Mola em queda. Qual ponta começa a cair primeiro? |
| 2 | Cientista | Paradoxo do aniversário. O Cientista aposta um bolo que duas pessoas numa turma de 23 fazem aniversário no mesmo dia. |
| 3 | Cientista | Piscina de água e amido. O que acontece quando o Palito para de correr? |
| 4 | Viajante do Tempo | Trégua de Natal de 1914. Uma canção atravessa as trincheiras da Frente Ocidental. |
| 5 | Viajante do Tempo | Roubo da Mona Lisa em 1911. Por que fizeram fila no Louvre para ver uma parede vazia? |
| 6 | Viajante do Tempo | Resgate do Titanic. Acompanhar o Carpathia do pedido de socorro até o primeiro bote. |
| 7 | Pensador | Dilema do bonde de Philippa Foot. Você puxaria a alavanca e como explicaria sua escolha? |
| 8 | Pensador | Diógenes e Alexandre. Por que, segundo o relato antigo, o filósofo só queria que o rei saísse da frente do sol? |
| 9 | Pensador | Sísifo e Albert Camus. A pedra rola de volta, e o Pensador acompanha Sísifo na descida. |
| 10 | Geek | Cancelamento de ruído. Como o fone usa som para reduzir o ronco do ônibus? |
| 11 | Geek | Tela sensível ao toque. Por que o celular responde ao dedo e ignora a tampa de uma caneta? |
| 12 | Geek | Zíper emperrado. O Geek encolhe e entra no cursor para descobrir onde o forro da mochila prendeu. |
| 13 | Investigador | Ovo escondido no espelho. Como o reflexo aparece de lado se há uma folha de papel entre o ovo e o vidro? |
| 14 | Investigador | Cocô cúbico do vombate. Onde se formam os cantos dos cubinhos? |
| 15 | Investigador | Furinho da janela do avião. Qual camada tem o furo e para que ele serve? |

### Produção do lote 3 (modo autônomo, madrugada de 2026-11-25)

Slugs: `ciencia-mola-queda`, `ciencia-aniversario`, `ciencia-piscina-amido`, `curiosidades-ovo-espelho`,
`curiosidades-vombate`, `curiosidades-janela-aviao`, `tecnologia-cancelamento-ruido`, `tecnologia-tela-toque`,
`tecnologia-ziper`, `filosofia-dilema-bonde`, `filosofia-diogenes-alexandre`, `filosofia-sisifo-camus`,
`historia-tregua-natal`, `historia-mona-lisa`, `historia-titanic-carpathia` (mapas: direto ao final).
Uma linha por rodada em `projects/<slug>/plan/revisao-visual.md`.

| Vídeo | Estado | Rodadas | O que o revisor pegou |
|---|---|---:|---|
| ciencia-mola-queda | FINAL pronto e enviado | 2 | 5,7 s parado na cena da bola |
| tecnologia-cancelamento-ruido | FINAL pronto e enviado | 1 (+storyboard) | imagens sustentadas > 6,5 s no storyboard |
| ciencia-aniversario | FINAL pronto e enviado (aprovado pelo usuário) | 3 | CTA parado 6,4 → 6,4 → 5,6 s (meta 5 s); 'duzentas' em conferir_voz é falso alarme |
| curiosidades-ovo-espelho | FINAL pronto e enviado | 3 | CTA parado 6,6 s (2x); quadro de pistas vazio e repetido |
| tecnologia-tela-toque | FINAL pronto e enviado (aprovado pelo usuário) | 3 | CTA parado 5,7 s (2x); depois 5,4 s na cena do CERN |
| curiosidades-vombate | FINAL pronto e enviado | 1 (+3 storyboard) | sobreposições de foto/boneco; selo do canal dentro do mapa embutido (bug corrigido) |
| curiosidades-janela-aviao | FINAL pronto e enviado | 2 (+3 storyboard) | 5,3 s parado; quadro de pistas repetido 4x; giz cortado |
| filosofia-dilema-bonde | FINAL pronto e enviado | 1 (+3 storyboard) | imagens sustentadas (Kant 10 s, carro 13 s); 106 s → dividido em cenas |
| filosofia-diogenes-alexandre | FINAL pronto e enviado | 1 (+3 storyboard) | imagens sustentadas; 'Grande' sem rosto; placas fora do quadro |
| ciencia-piscina-amido | FINAL pronto e enviado | 3 (+3 storyboard) | imagens sustentadas; 5,0 s parado (colete) |
| tecnologia-ziper | FINAL pronto e enviado | 3 (+1 storyboard) | CTA parado 9 s → 6,2 s ('Download' em inglês não é reconhecido) |
| filosofia-sisifo-camus | FINAL pronto e enviado | 2 (+2 storyboard) | imagens sustentadas (Camus 11 s); 5,5 s parado no mito; 'Corinto' sem rosto |
| historia-tregua-natal | FINAL pronto e enviado (aprovado pelo usuário) | 3 (+2 storyboard) | alfinete fora de hora; fim parado 7,1 s; canção 6,0 s; memorial 5,6 s |
| historia-mona-lisa | FINAL pronto e enviado (aprovado pelo usuário) | 3 (+3 storyboard) | rótulo x etiqueta; 5,3 s parado (trem; depois museu fechado) |
| historia-titanic-carpathia | FINAL pronto e enviado (aprovado pelo usuário) | 3 (+3 storyboard) | mar aberto preto (corrigido com a costa); 6,3 s parado na cena do vapor |

Notas: Commons dá 429 com frequência (repetir o `fetch`); DNS do compose falha sem `STUDIO_NETWORK_MODE=bridge`.
Ajudante novo: `.tmp/folha.sh <slug> <t...>` (quadros da prévia numa tira, rodar no container).

Decisões tomadas sozinho (modo autônomo):
- Sem rosto disponível no Commons → a pessoa não é nomeada (Amar Bose, Gideon Sundback, Judith Jarvis Thomson,
  Picasso, E. A. Johnson); Philippa Foot aparece pela casa com placa azul em Oxford.
- Titanic/Carpathia: tragédia sem piada na história; a única fala `playful` é a autoironia do Viajante no fim
  ("Cheguei atrasado de novo"), para cumprir o padrão sem brincar com as vítimas.
- Pensador: a meta de humor é baixa; piadas curtas e secas (segunda-feira de Sísifo, mão na alavanca, lamparina).
- Mapas: Viajante andando (`token: guide`) no Sena (Mona Lisa), na terra de ninguém (trégua) e no trecho final
  rumo ao Titanic.

### Detalhes iniciais dos 15 temas do lote 3

#### 🧪 O Palito Cientista

**1. Quando você solta uma mola, qual ponta cai primeiro?**

> “Vou soltar a mola. Fica de olho na ponta de baixo. Um, dois… soltei. Pera. Por que ela ainda tá lá?”

O Cientista volta o vídeo em câmera lenta e marca a altura das duas pontas. Dá para ver o instante em que a de cima já caiu e a de baixo ainda está parada. [Veritasium · 36,6 milhões](https://www.youtube.com/watch?v=k5s1cMNTmGs)

**2. Eu apostaria um bolo que duas pessoas dessa sala fazem aniversário juntas**

> “Tem vinte e três Palitos nessa sala. Eu só ganho o bolo se dois fizerem aniversário no mesmo dia. Quem aceita a aposta?”

Ele começa comparando todo mundo com o próprio aniversário. A virada vem quando dois convidados lá no fundo descobrem que nasceram em 8 de maio. A aposta valia para qualquer dupla. [Ciência Todo Dia · 2,1 milhões](https://www.youtube.com/watch?v=8Bro3EKbS3g)

**3. A piscina que dá para atravessar correndo. E se eu parar?**

> “Primeiro passo, beleza. Segundo passo, beleza. Vou parar aqui no meio pra explicar como funcio… Ih. Afundei.”

Com uma perna presa na mistura de água e amido, o Cientista compara a pancada rápida do pé com a pressão lenta de quem fica parado. [Dylan Ayres · 45,9 milhões](https://www.youtube.com/watch?v=KV8MtCA7FoQ)

#### ⏳ O Palito Viajante do Tempo

**4. O Natal em que soldados inimigos saíram das trincheiras**

> “Frente Ocidental, dezembro de 1914. Da trincheira alemã vem uma canção de Natal. Do lado britânico, alguém responde. Quem vai se levantar primeiro?”

O Viajante atravessa no mapa a curta distância entre as duas linhas e acompanha um dos encontros daquela trégua. [Zack D. Films · 9,7 milhões](https://www.youtube.com/watch?v=u0SlTUkF8bs)

**5. Por que as pessoas fizeram fila para ver a Mona Lisa depois que ela sumiu?**

> “Paris, 1911. Consegui entrar no Louvre. Tem gente se espremendo na minha frente. Dei a volta pra ver o quadro… e estão todos olhando pra uma parede vazia.”

O Viajante segue o caminho da pintura de Paris a Florença enquanto as manchetes espalham seu rosto pelo mundo. [Zack D. Films · 18,1 milhões](https://www.youtube.com/watch?v=R5t0dOzYjzo)

**6. Quem ouviu o Titanic pedir socorro?**

> “Atlântico Norte, abril de 1912. A gente está a bordo do Carpathia. O operador de rádio recebe a posição do Titanic. O capitão muda o rumo.”

O mapa acompanha o navio de resgate durante a madrugada até o momento em que a tripulação avista o primeiro bote. É uma entrada diferente para quem já conhece o iceberg. [Vídeo sobre o iceberg · 44,6 milhões](https://www.youtube.com/watch?v=0x_DLYgs-PU) · [Relato do capitão do Carpathia](https://www.encyclopedia-titanica.org/captains-official-reports.html)

#### 💭 O Palito Pensador

**7. Você puxaria a alavanca? E conseguiria explicar por quê?**

> “Tem cinco pessoas num trilho. Uma no outro. Minha mão já está na alavanca. Antes de puxar… o que eu diria à pessoa que está sozinha?”

O Pensador encena o dilema de Philippa Foot com um trenzinho de mesa. A pergunta que rende conversa vem depois do voto de cada um: qual foi o motivo da escolha? [Dilema do bonde em vídeo curto · 32,3 milhões](https://www.youtube.com/watch?v=-N_RZJUAQY4)

**8. O homem que só queria que Alexandre saísse da frente**

> “Se o homem mais poderoso que você conhece oferecesse qualquer coisa, o que você pediria? Na história contada sobre Diógenes, bastava Alexandre dar um passo pro lado.”

A sombra do rei cobre o filósofo inteiro. Quando o sol volta, fica a pergunta sobre qual dos dois dependia mais do que o outro podia oferecer. [Short brasileiro sobre Diógenes e Alexandre · 1 milhão](https://www.youtube.com/watch?v=gzafyFEKUyY)

**9. A pedra caiu de novo. Por que Camus imaginou Sísifo feliz?**

> “A pedra escapou lá do alto. Sísifo vai ter que empurrar tudo de novo. Mas olha aquele pedacinho da história em que ele desce o morro de mãos vazias.”

O Pensador deixa a pedra rolar para fora da tela e acompanha Sísifo na descida. É nesse intervalo que entra a leitura de Albert Camus sobre o que ainda cabe ao personagem escolher. [Meme no TikTok](https://www.tiktok.com/@onkelyt/video/7250366791237553414) · [Registro de 2,1 milhões em três semanas](https://knowyourmeme.com/memes/one-must-imagine-sisyphus-happy)

#### 🎧 O Palito Geek

**10. Seu fone faz barulho para você ouvir silêncio**

> “O motor do ônibus tá roncando. Liguei o cancelamento e o ronco quase sumiu. O mais esquisito? Meu fone acabou de fazer mais som.”

O Geek amplia as duas ondas junto ao ouvido. Depois alguém bate palma no corredor, e dá para ouvir por que o fone lida melhor com o ronco constante. [Zack D. Films · 7 milhões](https://www.youtube.com/watch?v=b41hUGwlqMM)

**11. Como o celular sabe onde seu dedo encostou?**

> “Meu dedo abre o aplicativo. A tampa de uma caneta, apertando o mesmo lugar, não abre nada. O que essa tela sentiu no meu dedo?”

O Geek mergulha sob o vidro e acende os pontos da grade que detectam a mudança elétrica causada pelo toque. [Zack D. Films · 14 milhões](https://www.youtube.com/watch?v=7wT2IXU1nVs)

**12. O que tem dentro de um zíper emperrado?**

> “Prendi o forro da mochila no zíper. Puxei com mais força. Agora tenho uma mochila fechada e uma missão lá dentro.”

O Geek encolhe, entra no cursor e mostra os dois caminhos por onde chegam os dentes. O público vê exatamente onde o tecido pegou. [Zack D. Films · 12,1 milhões](https://www.youtube.com/watch?v=Sz5Erz3MAME)

#### 🔎 O Palito Investigador

**13. Como o espelho sabe que tem um ovo atrás do papel?**

> “Encostei o papel no espelho. Segurei o ovo aqui na frente. Daqui eu só vejo papel. Dá um passo pro lado comigo… Quem contou pro espelho que tinha um ovo?”

O Investigador congela a imagem e pede um palpite. Depois segue com a lupa o caminho da luz até a parte descoberta do vidro. [TikTok que iniciou a brincadeira · mais de 21 milhões em um mês](https://knowyourmeme.com/memes/how-does-the-mirror-know-theres-an-object-there)

**14. Quem deixou esses cubinhos no chão da Austrália?**

> “Seis cubinhos no chão. Anotei ‘alguém perdeu os dados’. Aí chegou um vombate. Pode riscar a minha primeira hipótese.”

Depois de revelar que os cubos são cocô, sobra um mistério melhor ainda: onde aparecem os cantos? A investigação segue para dentro do intestino do bicho. [Veritasium · 1,2 milhão](https://www.youtube.com/watch?v=iRach9lpIlg)

**15. Quem fez um furinho na janela do avião?**

> “Assento da janela. A lupa achou um furinho perto da borda. Olhei a janela da frente… outro, no mesmo lugar. Tá. Isso alguém fez de propósito.”

O Investigador separa as camadas da janela em cena até descobrir qual delas tem o furo e o que ele faz com a pressão entre os painéis. [Zack D. Films · 27,9 milhões](https://www.youtube.com/watch?v=a7_aQ8KqbVQ)

### Contexto técnico da etapa anterior

- Teste da Radeon pendente. Para o lote 3, usar a fila e a assinatura de encerramento.
  FEITOS em 2026-11-24: `studio fila` (add/run/status/cancel, portão no storyboard, eventos em
  `.data/fila/eventos.log`) e prévia leve do mapa (15 fps em previews/). A prévia leve do mapa ainda não passou
  por um render real: confira no primeiro mapa do lote 3.
  Ajudantes locais (não versionados, em `.tmp/`): `shot.py <slug> <t...>` tira quadros do storyboard (rodar no
  container); `montage.sh` monta folha de imagens. A fila substitui o antigo `.tmp/pipe.sh`. Ele começou a publicar: veja `universo-palito/publicacoes.csv`.
- **LOTE 2 CONCLUÍDO (2026-11-24): 15 vídeos, 3 por Palito, temas APROVADOS pelo usuário.** Prévias primeiro; finais
  só com o ok. Pedido do usuário: o mais engajado e sincronizado, com animações, imagens em boa definição e roteiro
  caprichado.
  - Curiosidades (FEITO, prévias enviadas): `curiosidades-krakatoa`, `curiosidades-danca-1518`,
    `curiosidades-proibido-morrer`.
  - FEITOS (prévias enviadas, voz original): tecnologia-disquete-salvar, tecnologia-primeiro-bug,
    tecnologia-gps-einstein, ciencia-monty-hall, ciencia-0999-igual-1, ciencia-papel-lua, filosofia-caverna-platao,
    filosofia-marco-aurelio, filosofia-eterno-retorno, historia-alexandre-grande (mapa novo; render em output/).
  - Mapa reformado (FEITO): perspectiva (`map_tilt`/`geo.tilt`), fotos nos lugares (`geo.photos`), boneco da
    persona andando no mapa (`token: guide`), países do Natural Earth voltaram a funcionar (nulos no .dbf).
  - FEITOS (2026-11-24, prévias 14 e 15 enviadas): historia-tordesilhas, historia-napoleao-russia (render final em
    output/, cópia leve em previews/_previa_remota.mp4). LOTE 2 COMPLETO: 15/15 prévias enviadas.
    Ressalva vista no contato do Napoleão: o selo de data fica em "7 SET. 1812" na retirada e no fim.
  - FINAIS DO LOTE 2 PRONTOS (2026-11-24): os 15 com output/<slug>.mp4, capa, publicacao.md (canal único,
    #universopalito), caderno e cópia leve output/<slug>_remoto.mp4; todos enviados. Nada postado: o usuário marca
    o que publicar na galeria (universo-palito/publicacoes.csv).
  - FEITO: assinatura do fim (fala "Esse foi mais um vídeo do Universo Palito!" + selo `shared/selo.js`) para os
    próximos vídeos; `canais check` cobra a frase.
  - OTIMIZAÇÃO (pedido do usuário, depois dos 2 renders): (1) teste Radeon no Docker, 10 s de mapa com/sem GPU;
    (2) fila de produção sem subagentes; (3) toda prévia em 15 fps leve (inclusive map, que hoje sai final).
    Whisper fica; busca de imagens em lote fica para depois. Detalhes no MEMORY.md.
  - Regras de voz: curva de pergunta DESLIGADA (usuário reprovou v2 e v3); entonação por clima do Viajante/Pensador
    segue (aprovada). Não religar sem pedido.
  - Voz: a curva de pergunta foi REPROVADA ("gás hélio"); desligada (`prosody.CURVES = False`). Prévias refeitas.
  - Tecnologia (padrão de sempre): disquete como ícone de salvar; a mariposa de Grace Hopper (1947, com o mito de que a
    palavra "bug" já existia); GPS e relatividade (~10 km/dia de erro sem a correção).
  - Ciência = MATEMÁTICA (fórmula ou matemático): Monty Hall; por que 0,999… = 1; dobrar papel 42 vezes chega à Lua.
  - Filosofia (a fundo num filósofo, CAPRICHADO em ilustrações, B-roll e imagens): Caverna de Platão; Marco Aurélio e
    o estoicismo; Nietzsche e o eterno retorno.
  - História (MAPA com animações, imagens pequenas no mapa para pessoas e lugares, jogada de câmera, efeitos sonoros,
    trilha, boneco percorrendo o mapa em perspectiva): Alexandre, o Grande; Tordesilhas (por que o Brasil fala
    português); Napoleão na Rússia. ANTES: implementar fotos nos lugares do mapa e câmera em perspectiva.
  - Bug a corrigir no mapa: em latitude alta (Svalbard, 78°N) a cena geo sai preta (só aparece o rótulo). Em
    Longyearbyen troquei por imagens.
  - Ferramentas de sessão: `.tmp/pipe.sh <slug> check|narrate|board|preview`, `.tmp/montage.sh` (folha de imagens),
    `.tmp/shot.py` (quadro do storyboard). Commons: se o DNS falhar no compose, use `STUDIO_NETWORK_MODE=bridge`.


- **2026-11-24:** o trabalho pendente do Codex (série de história nas prévias v2, `geo.link_at`, contraste da
  biblioteca, canal romano) foi commitado em `42dd09a`. A branch `feat/ciencias` foi juntada ao `main` em `f91fcf4`.
  Conflitos resolvidos mantendo os dois lados:
  - `catalog.json` com 49 cenários;
  - `sets.css`;
  - ARCHITECTURE: o ADR de ciências virou **060**, porque o 053 já era do Codex;
  - CHECKPOINT.

  129 testes passando no `main`.
- **A partir de agora, tudo no `main`** (`D:\GeradorDeVideo`). A worktree `D:\GeradorDeVideo-ciencias` foi apagada a
  pedido do usuário (2026-11-24).
- **Universo Palito:** bíblias v1 APROVADAS em `universo-palito/biblias.md`, a fonte oficial das 5 personas.
- **Fase 1 FEITA (2026-11-24):**
  - **Roteiro:** `Script.channel`; `load_script` aplica a ficha (`studio/channels.py`) em voice, speed, look, music e
    `hold_ms` × pausa, só onde o roteiro não definiu.
  - **Fichas:** os 5 canais em `universo-palito/canais/*.json`, com voz, acessórios, cor, energia, cenários
    preferidos, trilha, bordões, CTA e publicação.
  - **CLI:** `studio canais [list|show|suggest]`; `studio brief --canal`; o storyboard avisa quando falta canal.
  - **Boneco:** `guide.js` desenha os acessórios (goggles + jaleco; chapéu + relógio; cachecol + livro;
    headset + VR; boné + lupa) e multiplica a energia. A persona chega por `speech_data` → `Guide.speech`, nos 4
    formatos.
  - **Skill nova** `universo-palito`. AGENTS, `studio-ops`, `professor`, `engajamento-shorts` e `revisao-visual`
    apontam para ela. ADR 061.
  - 133 testes passando. Imagem dos 5 Palitos enviada ao usuário (`.tmp/universo/personas_v1.jpg`; página de teste em
    `.tmp/personas_inline.html`).
- **Ajustes de 2026-11-24:**
  - jaleco v2 do Cientista (abas abertas, gola, bolso e mangas; óculos na testa), aprovado pelo usuário;
  - teste de vozes: `studio voices personas`, que fala a `amostra` de cada ficha (abertura da bomba atômica) com voz,
    velocidade, clima e pausa da persona. Áudios em `projects/teste-vozes-personas/previews/vozes/`; cópias com imagem
    em `.tmp/universo/voz_*.mp4`, enviadas ao usuário. **Aguardando o retorno dele sobre as vozes.**
- **Vozes aprovadas pelo usuário (2026-11-24).**
- **Piloto de Ciência (2026-11-24):** projeto `ciencia-pena-martelo` ("Pena ou martelo: qual cai primeiro?"), vertical,
  `channel: ciencia`.
  - 10 cenas e 53 s: laboratório, estados (o ar), queda-livre (Pisa e vácuo), fórmula, planeta-terra (Lua) e CTA.
  - Um bordão ("Hipótese do dia").
  - Storyboard sem problemas de layout, `studio sync` sem alertas, QC da prévia ok.
  - Cópia leve `previews/ciencia-pena-martelo_previa_remota.mp4` enviada. **Aguardando o retorno do usuário;
    final só com o ok dele.**
  - Correções no motor: limite do boneco no vertical em x 615..1305 (antes encostava na borda esquerda).
  - Skill `professor`: frações em linha nos passos; `at` não deve cair em número falado.
- **Piloto v2 (2026-11-24),** depois da cobrança do usuário (chamada sobreposta e falta de rostos):
  - **Template:** cartão de CTA acima do fechamento; o layout passa a amostrar o fechamento.
  - **Sync:** novo alerta "pessoa sem rosto"; `broll` não confunde "David" com a cidade.
  - **Imagens:** `studio images get` usa miniaturas em tamanho padrão (o Commons dá 429 para o original);
    `STD_WIDTHS` em `images.py`.
  - **Mídia nova:** retratos de Galileu (Sustermans) e de David Scott, e Scott na Lua (NASA), todos em domínio público.
  - **Regra nova (AGENTS 8):** baixar imagens para vídeos é sempre permitido.
  - Prévia v2 aprovada. **FINAL renderizado (2026-11-24):** `output/ciencia-pena-martelo.mp4` (1080×1920, 30 fps,
    53 s, QC ok), com `.srt`, créditos e folha de contato. Cópia leve `output/ciencia-pena-martelo_remoto.mp4`
    enviada. **O primeiro vídeo do Universo Palito está concluído.**
- **Lote de 4 vídeos (2026-11-24): APROVADO.** Finais de Natron e QWERTY gerados e enviados (`output/<slug>.mp4`
  e `_remoto.mp4`). O usuário achou o Viajante e o Pensador sem emoção, com as piadas sem entonação. Feito:
  entonação por frase (`intonation` + clima `playful`), Viajante speed 1.03 / pausa 1.05 / entonação 1.4,
  Pensador 0.95 / 1.25 / 1.1. O usuário aprovou a voz nova; **os 4 finais estão prontos e enviados**
  (`output/<slug>.mp4` e `_remoto.mp4`, QC ok). Lote ENCERRADO.
- **Prosódia v2 (2026-11-24, aprovada):** curva de pergunta e exclamação em todas as vozes.
- **Fase 2 do Universo Palito FEITA (2026-11-24):** `studio canais check` (também no storyboard), caderno de
  continuidade (`studio canais caderno`, `universo-palito/continuidade/`), `studio pacote` (capa + textos). Os 5
  vídeos prontos ganharam `publicacao` no roteiro, capa e textos em `output/`, e estão registrados no caderno. Capas
  enviadas ao usuário.
- **Marca (2026-11-24):** fotos de perfil em `universo-palito/marca/` (`studio canais avatar`): 5 para os canais do
  YouTube e `avatar-universo.png` (os 5 juntos). ATUALIZADO 2026-11-24: canal ÚNICO "Universo Palito" em todas as
  redes (avatar-universo; os individuais viram capa de série). Descrição única em
  `universo-palito/marca/descricoes.md`. Enviadas: **aguardando a opinião do usuário** sobre capas, perfis e textos. Depois: Fase 3 (crossover), Fase 4 (publicação), revisão das
  galerias de ciências. Temas escolhidos por ele ("vai com as estrelas"):
  - `historia-guerra-38-minutos` (Viajante, Zanzibar 1896, 64 s);
  - `filosofia-navio-de-teseu` (Pensador, 71 s);
  - `curiosidades-lago-natron` (Investigador, 51 s);
  - `tecnologia-teclado-qwerty` (Geek, 50 s).

  Todas passaram no storyboard, no sync sem alertas e no QC. Cópias em `previews/<slug>_previa_remota.mp4`.
- **Correções no sistema durante o lote:**
  - broll: continentes como lugares; impérios e reinos não são pessoas;
  - balança, mapa do tesouro e contador do relógio cabem no vertical;
  - margem do boneco no vertical em x 660..1260;
  - lições em `revisao-visual` e `studio-ops`.
- **Histórico (antes do teste de vozes):** mostrar ao usuário e, com o ok dele:
  - teste de vozes das 5 personas (`studio voices`, curto);
  - primeiro vídeo-piloto com canal; sugestão: um vertical de Ciência com o Palito Cientista usando os cenários de
    física.
- **Depois, nesta ordem:**
  - Fase 2: checagem automática do roteiro contra a bíblia, caderno de continuidade, thumbnails e metadados;
  - Fase 3: crossover;
  - Fase 4: publicação;
  - no final, a revisão visual das ciências: galeria em `library/sets-gallery/ciencias-2026-11-24/`; a worktree foi
    apagada e a branch `feat/ciencias` continua no git, já juntada.

## Ciências — matemática, física e química (branch `feat/ciencias`, juntada ao `main` em `f91fcf4`)

### Onde fica
- Tudo no `main` desde o merge `f91fcf4`. O texto abaixo é o histórico da branch.

### Objetivo
Versão do estúdio que faz vídeos de matemática, física e química no estilo do projeto: boneco protagonista atuando
dentro das cenas, cartoon 2D, sincronizado com a fala, em vertical e 16:9.

### Plano (aprovado pelo usuário: "Aprovado, começar")
1. **Feito:** baixar e vendorizar o KaTeX.
2. **Feito:** `params` por cenário.
3. **Feito:** matemática.
4. **Feito:** física.
5. **Feito:** química.
6. **Feito:** galeria + correções.
7. **Feito:** skill `professor`, docs, testes, commit.
8. **PRÓXIMO, depende do usuário:** vídeo de demonstração com narração (sugestão: vertical de física, ~60 s).
9. Depois: merge da `feat/ciencias` no `main` (combinar com o usuário; o Codex trabalha no `main`).

### Concluído (commit `64c0d62` na branch)
- **KaTeX 0.16.22** (npm, MIT): `katex.min.js`, `katex.min.css`, 20 fontes woff2 e LICENSE em
  `templates/hyperframes/shared/vendor/katex/` (596 KB).
- **Contrato e Python:**
  - `SetScene.params: dict[str, Any]` em `contracts.py`;
  - `sets.check` recusa parâmetro desconhecido;
  - `sets.params_of` junta os padrões do catálogo (`"params": {chave: [padrão, descrição]}`) ao roteiro;
  - `scene_set` envia `params` ao template;
  - `listing()` mostra os params;
  - `contracts/script.schema.json` regenerado (`studio schemas`).
- **Catálogo** `templates/hyperframes/shared/sets/catalog.json`: +16 cenários, 47 no total (30 meus + 1 do Codex de
  cultivo/aldeia + 16). Todos com `spots` (`frente` [600,1000,2.25]), ações, reação `r`, atraso `a` e som.
- **Kit no motor** `sets.js`:
  - `k.tex(layer, x, y, latex, {w,h,size,color,align})` (KaTeX em `foreignObject`; `\cl{nome}{...}` vira
    `\htmlClass{cl-nome}`);
  - `k.writeTex` (termo a termo), `k.glowTex`, `k.strikeTex`;
  - `k.arrow(layer, cor, rótulo)` devolve `{g, set(x1,y1,x2,y2)}`; o rótulo some com a seta zerada;
  - `k.P` = params.
- **CSS** em `sets.css`: `.settex`, termos inline-block e `#caption` com z-index 9.
- **`sets-matematica.js`:**
  - leitor de expressões `Sets.parseExpr`, sem eval, com multiplicação implícita;
  - `formula`: passos, destacar/riscar com `\cl`, resultado; até 4 linhas e depois rola; fonte 82;
  - `grafico`: desenhar, ponto, marcar, area (integral numérica), tangente; rótulos das funções no canto
    superior esquerdo;
  - `geometria` com `tipo` pitagoras (construir/quadrados/somar), circulo (construir/diametro/pi: roda r = 100
    rolando de x = 700) e angulos (construir/angulos: cunhas de r = 110 encaixam em 180°).
- **`sets-fisica.js`:**
  - `queda-livre`: soltar, vetor, tempo, comparar (pena/martelo só aparecem na ação);
  - `lancamento`: lancar, vetores, altura, alcance;
  - `pendulo`: soltar, energia, periodo, rastro;
  - `plano-inclinado`: forcas, decompor, deslizar;
  - `colisao`: colidir, momento; elástica/inelástica; trilho de x = 700 a 1380;
  - `ondas`: onda, frequencia, amplitude, comprimento;
  - `circuito`: ligar, desligar, medir;
  - `optica`: prisma/lente/espelho, com raio, dispersar, focar e refletir.
- **`sets-quimica.js`:**
  - `tabela-periodica`: 118 elementos em PT, ações destacar (símbolo) e grupo (família); dados expostos em
    `Sets.elements`;
  - `atomo-bohr`: camadas, saltar, ion; títulos centralizados em x = 960;
  - `molecula`: 12 moléculas em `Sets.molecules`; montar, ligacoes, girar, rotular;
  - `reacao`: equacao, reagir, balancear; lê "CH4 + 2 O2 -> CO2 + 2 H2O";
  - `estados`: aquecer, resfriar, agitar.
- **Templates:** `documentary-v1` e `explainer-v1` carregam o KaTeX (css + js) e
  `sets-matematica/fisica/quimica.js`.
- **Galeria:** `sets.gallery` aceita `nome@variante` e usa `sets.DEMO` (params e plano de ações por cenário).
  No vertical cria áudio mudo (o template exige `assets/audio.m4a`). Saídas em `library/sets-gallery/`.
- **Skill nova** `agent-skills/professor/SKILL.md`, sincronizada (`scripts\sync-skills.cmd`):
  - princípios: uma ideia por cena, mostrar antes de nomear, números reais;
  - fala por extenso e símbolo só na tela;
  - tabela frase → cena;
  - regras de LaTeX no JSON (barra dobrada);
  - funções aceitas no gráfico;
  - exemplo e conferência.
- **Docs:** `studio-ops` com `set.params` e o bloco "Ciências" apontando para a skill `professor`; ADR-060 e KaTeX nas
  versões fixadas do ARCHITECTURE; linha no MEMORY da branch.
- **Testes:** `tests/test_sets_ciencias.py` (catálogo, params, DEMO, validação, merge de padrões, suggest).
  `test_sets.py` agora aceita de 40 a 80 cenários.

### Validações feitas
- `pytest`: 127 passando, na worktree.
- Checagem de JS no Chrome sem tela, percorrendo 242 s da galeria de ciências: zero erros.
- Galeria 16:9 dos 22 roteiros (16 cenários + variantes) renderizada e conferida quadro a quadro. Correções
  aplicadas e re-renderizadas: formula, grafico, geometria ×3, queda-livre, lancamento, colisao.
- Contas conferidas:
  - colisão elástica m1 = 2, m2 = 1, v1 = 3 → v1' = 1, v2' = 4, p = 6;
  - colisão inelástica → v' = 2;
  - lançamento v0 = 20, θ = 50 → R = 40,2 m, H = 12 m;
  - pêndulo L = 1 → T = 2,01 s;
  - circuito 12 V / 4 Ω → 3 A;
  - balanço do CH4: C 1, H 4, O 4.
- Vertical conferido em 8: formula, grafico, lancamento, circuito, tabela, reacao, atomo, optica@prisma.
- Enviados ao usuário, em `D:\GeradorDeVideo\.tmp\ciencias\`:
  - folhas `sci_w2.png`, `sci_1.png`, `sci_2.png`, `sci_v2.png`;
  - vídeos `ciencias_16x9_remoto.mp4` e `ciencias_vertical_remoto.mp4`.

### Ajustes de 2026-11-24 (commit `d51a8b1`)
- Galeria vertical dos 8 que faltavam renderizada. Cortes de borda corrigidos:
  - câmera com zoom e pan a 35% no vertical;
  - pêndulo com barras Ep/Ec deitadas acima da trave no vertical;
  - estados com caixa e termômetro mais à esquerda.
- Plano inclinado: o vetor normal estava errado (não era perpendicular); corrigido para `(sen θ, -cos θ)`. O atrito
  tem tamanho mínimo.
- Setas: rótulo além da ponta conforme a direção, com halo branco atrás (`paint-order`).
- Colisão: carrinhos maiores; setas e textos acima deles; seta azul limitada a x 1395.
- Gráfico: título em plaquinha acima da folha; legendas em cartões ao lado do eixo y que tiver espaço.
- 127 testes passando.

### Pendências e riscos conhecidos
- **Revisão visual final das ciências: o usuário quer fazer NO FINAL**, depois do Universo Palito. Falta conferir a
  última galeria vertical (cartão da legenda do gráfico alargado), em `library/sets-gallery/galeria_vertical.*`, e
  mandar ao celular.
- Nenhum cenário de ciências foi usado ainda num vídeo com narração real: sincronia e `studio sync` não testados com
  eles.
- **Limites dos dados:** `molecula` só tem as 12 da lista; `atomo-bohr` vai até Z = 36; `reacao` não lê parênteses
  (Ca(OH)2).
- Os blocos HyperFrames vendorizados ainda carregam libs de CDN; não estão em uso nos templates.

### Regras a preservar (ver AGENTS.md e MEMORY.md)
- PT-BR. O usuário acompanha pelo celular:
  - mandar TUDO o que for gerado (vídeos em cópia leve, imagens), com SendUserFile a partir de uma pasta dentro de
    `D:\GeradorDeVideo` (ex.: `.tmp/ciencias/`);
  - terminar com uma pergunta e as opções.
- Só recursos grátis e sem cadastro; listar e esperar o ok antes de baixar. Não rodar `hyperframes events`.
- Não renderizar vídeo sem pedido. Fluxo: roteiro em batidas → narrate → storyboard → `studio sync` sem alertas →
  prévia → final com ok.
- Só cartoon (sem 3D). Boneco em todo vídeo do zero; legenda nunca coberta.
- Commits pequenos em PT, sem mídia, terminando com `Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>`.
- Bash: patches em `.tmp/*.py` via ferramenta Write (heredoc com aspas quebra); `MSYS_NO_PATHCONV=1`;
  `PYTHONIOENCODING=utf-8`.

### Universo Palito
- Ver a seção "Retomada atual" no topo.

## Série de história encerrada nas prévias v2 (Codex)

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

## Retomada 2026-11-30 manhã (lote noturno NÃO foi feito de madrugada)
- A noite foi gasta no teste A/B (católico, elevador, unidade, Apollo) e na trava de borda do mapa (código pronto; borda ainda não conferida nos quadros renderizados). Lote dos 10 só começou às ~10h.
- Prévias limpas enviadas ao usuário: elevador, Apollo, católico (católico: 3 rodadas gastas, espera o usuário). Unidade: corrigido guide act "show" -> "present", reenfileirada.
- Projetos criados (briefs): historia-revolta-vacina, ciencia-peso-nuvem, tecnologia-pix-ted, historia-imperio-vizinhos, historia-amazonia-tordesilhas, ciencia-buraco-terra (roteiro por agentes Opus em segundo plano); faltam scripts: tecnologia-senha-123456, curiosidades-brasil-sem-terremoto, curiosidades-fronteira-10-paises, filosofia-maquina-experiencias.
- Lição: nunca ficar esperando a fila; enfileirar tudo e escrever os próximos roteiros em paralelo.

### Estado 2026-11-30 (tarde) — lote dos 10, um agente por vez
- Regra do usuário: UM agente Opus por vez (roteiro/revisão), fila serial; fazer sozinho o que não depende do agente; não parar para esperar comando.
- Prévia limpa (automático) e enviada: elevador, Apollo, católico (3 rodadas gastas; espera usuário), unidade, Pix×TED, nuvem. Buraco na Terra: stall final corrigido, reenfileirado.
- Em andamento: roteiro Revolta da Vacina (agente retomado). Depois, na ordem: imperador×vizinhos, Amazônia, senha 123456, terremoto/furacão, fronteiras, máquina de experiências (rascunhos/imagens de vários já em projects/<slug>).
- Falta: revisão independente Opus (1 por vez) de todos; final+pacote dos aprovados; conferir borda do mapa em quadros renderizados; conferir fontes citadas de memória (nuvem: Wallace&Hobbs, Smithsonian; Pix: URLs BCB/FEBRABAN).

### Estado 2026-11-30 (noite) — revisão independente rodada 1 concluída
- Revisores independentes (Opus, um por vez) já passaram em: Pix×TED, nuvem, buraco, unidade, Vacina, senha, terremoto, fronteiras, imperador, Nozick, Amazônia — todos REPROVADOS na rodada 1, correções aplicadas e reenfileiradas (cada `plan/revisao-visual.md` tem a lista do que ficou pendente).
- Limpos no `revisar` automático e ainda sem revisor independente: elevador (rodada 3 = última), Apollo (rodada 2).
- Próximo passo: quando as prévias da fila saírem (`.data/fila/eventos.log`), rodar a rodada 2 de revisão independente por vídeo; os que passarem vão para `final,revisar,pacote,leve`. Nada foi publicado.
- Lição: o trabalhador da fila se encerra sozinho (`--esperar`); conferir `fila status`/`eventos.log` antes de relatar e reiniciar se `PARADO`.
- Borda do mapa: frames 22,7 s e 66,2 s da Amazônia conferidos em tamanho real — topo é oceano escuro com imagem, sem borda vazia.
