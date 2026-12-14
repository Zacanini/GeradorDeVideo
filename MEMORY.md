# MEMORY.md — memória compartilhada do projeto (qualquer harness: Claude Code, Codex, outros)

Este arquivo guarda o que NÃO dá para deduzir do código nem do git: quem é o usuário, como ele quer trabalhar, o que
foi combinado, as decisões de gosto e o estado da conversa. Regras técnicas ficam no `AGENTS.md`; arquitetura e ADRs
no `ARCHITECTURE.md`; o ponto exato de retomada no `CHECKPOINT.md`.

## Como usar e manter (obrigatório para todo agente)
1. **No início de toda sessão**, leia, nesta ordem: `AGENTS.md`, este arquivo e `CHECKPOINT.md`.
2. **No fim de cada resposta** em que algo durável mudou, atualize este arquivo antes de responder ao usuário:
   - uma preferência nova;
   - uma correção ("não faça X");
   - uma decisão de gosto ou de produto;
   - uma aprovação de download ou serviço;
   - mudança de fase ou de prioridade.

   Se nada mudou, não mexa.
3. **Formato:** uma linha por fato, na seção certa, com data (AAAA-MM-DD) quando for decisão. Não duplique: edite a
   linha existente. Apague o que ficou falso. Mantenha curto (alvo < 200 linhas).
   **Assine cada linha nova ou alterada:** `(AAAA-MM-DD, <modelo> — <harness>)`, ex.:
   `(2026-12-07, Claude Opus 5.5 — Claude Code)`. Linhas antigas sem assinatura são anteriores à regra.
4. **Não guarde aqui:** código, caminhos de função (mudam), passo a passo de tarefas (vai no `CHECKPOINT.md`), segredos.
5. **Mudou o estado do trabalho** (onde paramos, próximo passo)? Atualize o `CHECKPOINT.md`.
6. Os commits seguem `AGENTS.md`; este arquivo pode ir junto no commit da tarefa.

## O usuário
- Fala português do Brasil; responder sempre em PT-BR, direto, sem enrolação.
  - (2026-12-10, Claude Opus 5.5 — Claude Code) Pronúncia de marca: "Nvidia" no Brasil é "êni-vídia" (o Kokoro
    falava "Vidía"). Dicionário `PRONUNCIA` em `src/studio/prosody.py` muda só a fala; legenda mantém a grafia.
    Usuário ouviu "Êni vídia" e aprovou. Nome difícil novo: testar grafias e conferir com o Whisper.
  - (2026-12-10, Claude Opus 5.5 — Claude Code) Corrigiu o agente por responder em inglês no meio de uma sessão
    longa: TODA mensagem ao usuário em PT-BR, inclusive avisos curtos de andamento.
- Acompanha muitas vezes pelo celular (Remote Control):
  - mande a cópia leve vertical (480×854, H.264/AAC) no player embutido na conversa, com folhas de contato ou
    storyboards quando houver revisão visual;
  - termine cada mensagem com UMA pergunta e as opções numeradas.
- Usa Claude Code e Codex no mesmo repositório (Windows + PowerShell; CLI `.\studio`).
- Objetivo de negócio: canal de YouTube/TikTok/Instagram com vídeos do zero (história, política, matemática,
  curiosidades, geografia) e cortes de filmes, séries e lives. Quer conteúdo criativo, envolvente e monetizável.

## Combinados (regras de convivência)
- **Recursos externos só grátis e SEM cadastro** (2026-11-23). Antes de baixar, LISTE o que será baixado e para quê,
  e espere o ok; depois vendorize no repo. Nada de HeyGen, logins, APIs pagas.
  - **Autorizado em 2026-11-23:** download das 11 imagens do Wikimedia Commons listadas em `projects/brasil-em-dois-minutos/plan/picks.json`, para o B-roll do short sobre a história do Brasil.
  - **Autorizado em 2026-11-24:** download das dez imagens do Wikimedia Commons listadas em `projects/roma-engenharia-da-agua/plan/acervo-lapidacao-serie.md`, para a segunda prévia dos cinco shorts de história das invenções.
  - **Autorizado e baixado em 2026-12-07:** Natural Earth estados/províncias e rios (naciscdn.org) e NASA Black Marble 2016 (Terra à noite, assets.science.nasa.gov), em `/models/geo`, para o mapa novo. (2026-12-07, Claude Opus 5.5 — Claude Code)
  - **Autorizado e baixado em 2026-12-07:** NASA Blue Marble com batimetria (oceano claro): mundo 2 km + blocos B1, B2, C1, C2 (~290 MB) em `/models/geo`. Os outros 4 blocos só quando um tema pedir (perguntar antes). (2026-12-07, Claude Opus 5.5 — Claude Code)
  - **Exceção paga: RunPod (usuário, 2026-12-13).** Ideia dele: alugar GPU na RunPod para voz (e o que mais
    precisar de GPU) — "não tem problema ser pago, é barato e ganha performance, qualidade e tempo". O usuário cria
    a conta, põe crédito e a chave (no `.env`, fora do git); o agente não mexe em cadastro/pagamento. Avisar o tempo
    de máquina antes de cada uso e desligar o Pod ao terminar. Não vale para outros serviços pagos. Plano técnico
    anterior: `PLANO_ESTUDIO_HIBRIDO_GPU.md`. Disco: ele vai mover vídeos antigos para o Google Drive.
    (2026-12-13, Claude Opus 5.5 — Claude Code)
  - **Autorizado em 2026-11-29 (permanente):** baixar imagens E vídeos grátis, sem cadastro, para os vídeos do zero; sem pedir ok a cada vez. Registrar origem (`.license.json`) e informar o que entrou.
- **Teste dos 5 vídeos (2026-11-29/30):** o usuário aprovou 5 temas e o desenho A/B Sonnet × Opus (roteiro do Opus em 2 vídeos, do Sonnet em 2; revisão sempre por subagente Opus novo; um agente e uma fila por vez). Detalhes e ponto de retomada no CHECKPOINT. O usuário quer economia de tokens e ver vídeo logo; pausou a auditoria E1/E2.
  - **Telemetria:** não rodar o "beacon" `hyperframes events` das skills HyperFrames.
- **Direitos autorais:** o usuário decide sobre usar filmes, séries, lives, imagens e documentários de terceiros.
  - Não fazer ressalvas, não desaconselhar e não restringir fontes por licença.
  - Só registrar a origem tecnicamente (`rights`, `.license.json`), sem comentário.
- **Músicas:** manter as atuais (Kevin MacLeod em `library/music`), salvo pedido.
- **Vídeos:**
  - só renderizar quando ele pedir ("não precisa gerar vídeo agora" vale até ele pedir);
  - prévia rápida (`produce --preview`) antes do final.
- **Ciclo de qualidade:** storyboard sem `layout_problems` e com `pacing` ok → prévia → final só com ok dele.
- Commits pequenos, em português, sem mídia. Não versionar `.claude/`, `.agents/` (cópias geradas) nem `projects/`.

- (2026-11-30) **Um agente Opus por vez, nunca vários em paralelo** (consumiu 20% da janela de 5 h do usuário). Fila serial.
  O que o agente principal pode fazer sozinho enquanto o subagente trabalha, faz em sequência; só espera quando depende do
  subagente ou de uma execução. Não parar para esperar comando do usuário no lote noturno. Cobrança dele: o lote dos 10
  não pode ficar parado esperando; enfileirar e avançar.

- **Orquestração do lote (2026-11-30, decisão do usuário):** o usuário concluiu que o Sonnet 5.5 não sustenta a fábrica de vídeos (o dia inteiro sem 1 final; um chat comandado pelo Opus já tinha feito 15 vídeos numa noite). Quem orquestra o lote deve ser **Claude Opus** (outra sessão) ou Codex; Sonnet só executa tarefas pontuais. Ponto de retomada completo no topo do `CHECKPOINT.md` ("HANDOFF 2026-11-30").
- **Lote de 30/11 fechado (2026-12-01, Opus):** 14 finais com pacote (nada publicado); império e católico aprovados pelo usuário em 01/12. Lições técnicas: o template de mapa ignora `say`; conferir se o áudio contém a narração atual; um `say` esconde o painel compare/bullets/stat. Detalhes no CHECKPOINT.
- **Orquestrador não pode ficar parado nem relatar de memória:** conferir `.data/fila/eventos.log` e `fila status` antes de responder; reiniciar o trabalhador se `PARADO`; rodar `studio storyboard` depois de cada edição do roteiro antes de enfileirar; fazer sozinho o que não depende de subagente.

- **Postagem em lote (2026-12-05, usuário):** não quer postar um por um. Postagem feita pelo Claude no Chrome com
  prompt gerado pelo agente (`.data/postagem/prompt-youtube.md` e `prompt-tiktok.md`): TODOS os finais pendentes
  (pacote pronto, não postados nem rejeitados em `publicacoes.csv`), 3 agora e o resto agendado 3 por dia
  (12h/16h/20h Brasília), com caminhos de vídeo/capa, título/descrição/legenda e relatório final obrigatório
  (publicado/agendado com data). Rodada de 05/12: 35 no YouTube e 34 no TikTok, de 06 a 16/12. Ao receber o relatório,
  marcar as datas no `publicacoes.csv`.
  Limite descoberto: nenhum Claude (Chrome nem navegador lateral, nem controle de tela) escolhe arquivo do PC. O
  usuário sobe os vídeos de `.data/postagem/youtube/` (numerados, 15 por lote); o Claude do Chrome preenche os
  rascunhos com `prompt-youtube-rascunhos.md` e as capas anexadas de `.data/postagem/capas-youtube/`. Shorts aceitam
  miniatura própria no Studio. TikTok web: 1 envio por vez, usuário vê depois. Não recarregar o Studio durante envios.

## Boneco apresentador (identidade dos vídeos)
- Entra em TODO vídeo feito do zero: vertical, wide, map, stage, inclusive os do zero que usam cenas de filme como
  assunto.
- NUNCA entra em cortes de filme ou vídeo longo nem no short-polish. Se pedirem "versão com boneco", é um vídeo do zero
  à parte.
- Estilo: traço fino, cabeça redonda, movimento fluido e humano, objetos surgindo da mão (números, fórmulas), rosto
  e boca seguindo a fala e o clima.
- Ele é o PROTAGONISTA (2026-11-23): deve andar pela tela, ter profundidade e interagir com o cenário. Não fica só
  apontando para fotos.
- Sons próprios (passos, aparecer da mão etc.), separados dos efeitos do vídeo.

## Gosto e direção criativa (o que ele aprovou ou criticou)
- **Teste cego de vozes na GPU (2026-12-13, Claude Opus 5.5 — Claude Code):** favoritas F, A, E; Kokoro (B) não
  entrou. A = Qwen3-TTS 1.7B clonando a voz dele: MELHOR fala, pronúncia e entonação, mas ele não gostou do timbre
  (parecido demais com o dele). F = Chatterbox clonando: começa bem e deriva para sotaque de Portugal (mesma queixa
  do teste antigo). E = Qwen3-TTS voz pronta + instrução: estranha, "chapada", lenta demais. C (Qwen design) e D (F5
  pt-br) não agradaram. Direção: motor Qwen3-TTS clone com OUTRO timbre de referência.
- **Método do GPT DESCONTINUADO e nova ordem da evolução (2026-12-07, Claude Opus 5.5 — Claude Code):** o usuário encerrou a auditoria item por item das etapas 1/2 (caro demais: ~106 de 386 itens em 2 dias, com prova e revisão por ID). Fichas e histórico ficam como referência. Prioridade do usuário: etapa 5 (mapa novo) e depois a 3 (acabamento). O mapa novo MESCLA o globo/atlas já aprovado com o estilo de animação de mapa e câmera de 5 vídeos de referência que ele enviou (só nas cenas de mapa). Etapa 1 fica enxuta (fichas curtas do catálogo, uma sessão); etapas 2 e 4 viram prova na produção e comparação antes/depois do mesmo trecho.
- **Mapa novo, 1ª versão (2026-12-07, Claude Opus 5.5 — Claude Code):** o usuário achou "até boa" para começar, mas ainda longe das referências, principalmente nos territórios, que nelas parecem mais profissionais. Não quer o halo azul em volta do globo (desligado).
- **Mapa novo, acabamento (2026-12-07, Claude Opus 5.5 — Claude Code):** o usuário mandou fazer os blocos 2 (bandeiras, cascata, foco) e 3 (elementos das refs. 6 e 7) e exigiu que o sistema SEMPRE saiba usar os recursos. Por isso: tudo é campo do contrato, aparece em `studio repertorio --id mapa:v2` e nas skills (produção, direção, qualidade), e vídeo de mapa novo deve usar `map_engine: "v2"` (o padrão do contrato segue v1 só para não mudar episódios antigos).
- **Correções do usuário no mapa novo (2026-12-07, Claude Opus 5.5 — Claude Code):** (1) bandeiras iguais não servem para distinguir territórios (Colômbia, Equador e Venezuela pareceram o mesmo país); (2) lugar de que se fala tem que aparecer pintado (faltou a Espanha) e os recursos do mapa têm que ser usados em toda cena para dar vida ao vídeo. Pediu que isso não se repita: o sistema agora cobra os dois no storyboard e para a fila.
- **Referências de edição (2026-12-07, Claude Opus 5.5 — Claude Code):** o usuário mandou 4 shorts para copiar estilo de edição, ideias de som e jeito de engajar — NUNCA o layout nem os temas deles. Pediu os blocos de acabamento (foto, Palito, cenários, transições) junto com a análise. Usa VPN no Windows: com ela ligada o Docker fica sem internet (downloads, bandeiras); pedir para desligar quando precisar.
- **Acabamento aprovado (2026-12-08, Claude Opus 5.5 — Claude Code):** o usuário aprovou foto como objeto (impressões empilhadas), Palito maior reagindo, luz comum nos cenários e passagens chicote/meio-tom; pediu seguir com trilha nas pausas e CTA encenado (feitos).
- **Mais 2 referências de mapa (2026-12-07, Claude Opus 5.5 — Claude Code):** o usuário mandou "Mapa Que Mexe" (bichos brasileiros que viraram praga) e "Professor Bigodão" (qual a maior do Brasil) como modelo, pelos elementos que podemos usar. Análise na ficha de estilo de mapa.
- **Assinatura por modelo (2026-12-07, Claude Opus 5.5 — Claude Code):** o usuário quer saber qual modelo fez cada mudança: toda entrada do MEMORY e do CHECKPOINT leva data + modelo + harness (regra no AGENTS).
- ~~Melhorias em espera (2026-11-30)~~: espera encerrada em 2026-12-07; melhorias retomadas pelo mapa novo (ver "Método do GPT DESCONTINUADO" acima). (2026-12-07, Claude Opus 5.5 — Claude Code)
- **Continuidade e confiança (2026-11-28):** usuário exige plano integral de recuperação que preserve o mesmo objetivo, decisões e entregas, sem transformar retomada em tarefa nova nem fazê-lo repetir o histórico. Controlar cobertura, pendências, evidências e critérios de conclusão fora da conversa; explicitar próximo bloco e limitações. Não atribuir a falha de condução à janela de contexto nem pedir confiança em promessas sem comprovação.
- **Validação por blocos (2026-11-29):** usuário validou as seis famílias iniciais e matemática visual; queda/lancamento entregue/revisada editorialmente, aguardando validação antes de pêndulo/plano inclinado. Pediu lista do que falta, mantida junto do controle. Demais IDs seguem obrigatórios; HTML vendorizado não equivale a recurso integrado. Galeria Rejeitado concluída/testada e postagens preservadas. Mesmo plano, sem nova produção; E1/E2 globais reabertas.
- **Correção de escopo exigida pelo usuário (2026-11-28):** integrar e avaliar o acervo existente era obrigação das etapas 1 e 2, não tarefa extra da etapa 3. Usuário reprovou a conclusão baseada em seis exemplos e a impressão de bibliotecas/skills separadas. Etapas 1 e 2 reabertas; um catálogo/motor para antigos e novos, com orientação e evidência de uso integrado antes de avançar ao acabamento. Os seis componentes e suas evidências são entrega parcial, não conclusão global. Finais existentes preservados.
- **Plano integrado e implementação por partes AUTORIZADOS (2026-11-27):** ordem: (1) receitas/direção com Huashu e Shotcraft; (2) componentes HyperFrames/GSAP e reaproveitamento local; (3) ilustração/acabamento Anidoodle/Motionsmith; (4) comparação antes/depois com revisor independente; (5) atlas/globo. Usuário pediu começar a implementação com capricho, pesquisa/fontes atualizadas e skills/receitas que ensinem decisões profissionais; rejeita etapas superficiais. Registrar evidência e próximo passo de cada parte. Instalar pacotes, baixar mídia ou renderizar continua sujeito ao escopo/regras do projeto.
- **Manter o escopo da evolução (2026-11-27):** usuário cobrou retomar as bibliotecas de motion e repositórios da pesquisa original ao sentir perda de foco. Agentes/globo são partes do plano, não substituem direção, componentes de motion, ilustração, personagem e som. Manter o plano integrado; aprovação da ordem não é instalação irrestrita de repositórios.
- **Qualidade visual e pesquisa (2026-11-27):** usuário considerou os últimos 15 vídeos muito simples e trouxe `C:/Users/Matheus/Downloads/pesquisa-motion-design-gerador-videos.md`. O prompt embutido é referência; a autorização posterior de implementar por partes veio diretamente do usuário. QC limpo e correções técnicas do lote 4 v2 não equivalem à satisfação estética do usuário.
- **Mapas híbridos e cache APROVADOS (2026-11-27):** globo nas apresentações e atlas detalhado nas explicações; rios e fronteiras claramente traçados quando forem assunto. Reaproveitar modelo 3D pronto (sugeriu NASA), evitando realismo pesado. Escolhida opção 3: biblioteca de movimentos reutilizáveis como padrão, movimentos novos quando fizerem diferença e cache para reutilização. Aprovação da abordagem, sem pedido de download/render nesta conversa.
- **Skills + agente revisor independente APROVADOS (2026-11-27):** um agente principal assume direção, cartografia, áudio e outras funções usando a skill da etapa; agente independente faz revisão delimitada, com contexto focado e consumo contido. Substitui a restrição antiga sem subagentes; sem equipe paralela permanente. Implementação por partes autorizada depois; produção de novos vídeos continua separada.
- **Lote 4 APROVADO e produção autorizada (2026-11-25):** todos os 15 recortes apresentados pelo Codex: 5 curiosidades do Brasil (Investigador), 5 histórias brasileiras com mapas/animações (Viajante) e 5 GTA VI (Geek; bugs, física, polícia, animações e Leonida). Usuário pediu capricho e economia de tokens; produzir e revisar autonomamente pela fila, com cache e relatórios compactos. Reforçou roteiro rico em informações, animações variadas, elementos e mapas com efeitos visuais/sonoros pertinentes. Sinal de audiência relatado: cerca de 8 publicações, Brasil/mapas em destaque e cerca de 1.500 views em "Por que o Brasil fala português?".
- **Favorito até agora:** os shorts verticais de mapa (formato `map`, ex.: anibal-alpes); a última versão do mapa é a
  melhor.
- **Referência de estilo:** documentário narrado dinâmico (estudado do vídeo "Cleópatra"; projeto `ref-estilo`).
  - Ritmo de ~18 cortes por minuto e fala de ~170 palavras por minuto.
  - Imagem casada com a palavra; textos grandes de ênfase; abertura forte com música que chama atenção.
- **Críticas que viraram regra:**
  - imagens que não combinam com a fala;
  - começo sem graça;
  - fotos "aleatórias";
  - texto só na legenda;
  - boneco parado;
  - demora (≈1 h) para ver o resultado;
  - B-roll pouco criativo;
  - módulos que "não conversam" (formato deve ser só proporção e tempo; qualquer cena em qualquer formato).
- **Sincronia fala × visual (2026-11-23):** cada frase com ideia nova precisa de visual novo na palavra-chave.
  - Mapa só enquanto se fala de lugar ou viagem (crítica do mapa do Newton: o boneco andava enquanto se falava da
    mãe e dos relógios, e Cambridge chegou sem nada de colégio).
  - Agentes devem usar as ferramentas sem medo e rodar `studio sync`.
- **Lapidação do short do Brasil (2026-11-23):** o usuário quer que o sistema sinalize imagem repetida ou fora de assunto mesmo quando muda o zoom. Deslocamento pede mapa com partida, destino e elemento coerente na rota (navio, tropas ou cavalaria quando couber). Uma troca de enquadramento não conta como B-roll novo.
  - Revisar também quadros do mapa embutido. A primeira execução da lapidação revelou que os ícones ficavam invisíveis sem um fechamento próprio no mapa. Foi corrigido e coberto por teste no Chromium para tropas, frota e cavalaria.
- **Direção padrão dos vídeos do zero (2026-11-23):** combinar imagens e B-roll ligados à fala, ilustrações animadas em 2D, o boneco atuando e interagindo com a cena, e mapas com participação do boneco nas batidas de lugar ou deslocamento.
- **Imagens para vídeos: sempre permitido baixar (2026-11-24),** de fontes grátis e sem cadastro (Wikimedia
  Commons via `studio images`), sem pedir. Outros downloads continuam pedindo o ok.
- **Pessoa citada mostra o rosto (2026-11-24):** o usuário cobrou retratos de quem é citado. O `studio sync` acusa
  "pessoa sem rosto".
- **Legenda nunca pode ficar coberta** por cenário, boneco ou elemento (2026-11-23).
- **Engajamento em shorts (2026-11-23):** os vídeos para YouTube, Instagram e TikTok devem trazer chamadas naturais durante ou no fim. Alternar comentário, curtida e acompanhamento. Integrar a chamada à história e à narração com a skill `engajamento-shorts` e o cartão `cta` do vertical.
  - A primeira série de cinco shorts de história das invenções foi entregue em prévia para revisão. As chamadas alternam perguntas específicas, curtida e incentivo a seguir a série.
- **Cenários desenhados (cena `set`):** só CARTOON (2026-11-23); ele dispensou a versão 3D. São 30 cenários com
  ações por palavra; o boneco atua dentro deles.
- **Revisão da série de história (2026-11-24):** o usuário aprovou as cenas cartoon e sua sincronia. Pediu os cinco shorts com mais acervo real, montagem variada mesmo entre arquivos diferentes e mapas com efeitos mais ricos e pertinentes. Texto animado deve continuar legível ao atravessar janelas claras e fundos escuros, com checagem no tamanho de celular.

## Métricas do canal (YouTube, 24/nov–6/dez/2026)
- Leitura de 2026-12-07 (11,7 mil views, 93 inscritos, 89% Feed do Shorts). Amostra pequena e misturada com a data de postagem: trate como tendência. (2026-12-07, Claude Opus 5.5 — Claude Code)
  - Vencedor claro: "Por que o Brasil… (e os vizinhos não)?" em mapa de história: português 1.436 views, católico 1.234, não se dividiu 1.042. Esses vídeos também foram os únicos compartilhados (4–11 cada). A mediana do resto ficou em ~200.
  - Ciência com número surpreendente (nuvem = 500 t) e "por que o Brasil não tem…" (terremoto: 67% assistido) seguram bem.
  - Tecnologia do dia a dia converte inscrito: GPS de Einstein 11/mil views, senha 6/mil.
  - Fracos: GTA VI, filósofo como personagem (Diógenes), curiosidade de geografia sem pergunta forte (Brasília, Oiapoque, fronteira com a França).
  - Vídeos de 100–125 s não perdem para os de 60–80 s: tiveram mediana de 55% assistido contra 45%.
  - Postar 12 vídeos em 2 dias diluiu o alcance. Os dias sem postagem (2–4/dez) zeraram o feed. Prefira constância diária.
  - Todas as curvas caem forte no fim: o final ainda vaza audiência, então o encerramento em loop é prioridade.
- Leitura de 2026-12-11 (28 dias até 10/12): média assistida 46 s ≈ 50%; só 6 comentários em 11,7 mil views
  (CTA no fim não funciona); 74% homens; 55+ assiste 70%; TV 9% das views. Melhor retenção: GPS 98% (afirmação
  forte com "seu"); piores: pena×martelo 33%, vombate 29%, Acre 29% (aberturas lentas ou enigmáticas).
  Diagnóstico e regras de gancho: `agent-skills/engajamento-shorts/references/ganchos-referencias-2026-12.md`.
  (2026-12-11, Claude Opus 5.5 — Claude Code)
- Pedido do usuário (2026-12-11): melhorar ganchos/engajamento a partir de 4 referências (loop em cascata,
  embalagem por contraste, cartão de conflito no quadro 0, checklist que se acumula, fim que rima com o começo) e
  fazer vídeos longos de ~15 min com o Palito presente mas fora do foco. (2026-12-11, Claude Opus 5.5 — Claude Code)
- Estrutura aprovada (2026-12-11): conhecimento de retenção em 5 camadas — (1) embalagem no brief + moldes por
  canal, (2) papéis de retenção no roteiro (`roles`, `cue`, `stamp`, `retention`), (3) motor desenha os papéis,
  (4) `revisar` barra o que faltar, (5) métricas importadas ajustam as regras. (2026-12-11, Claude Opus 5.5 — Claude Code)
- Madrugada 2026-12-11→12: usuário liberou ATÉ 2 subagentes simultâneos (substitui o "um por vez" de 30/11 nesta
  tarefa) e modo autônomo total para o 1º vídeo longo: `historia-guerra-paraguai-longo`, wide 16:9 tela cheia,
  ~15 min, título "3 países contra 1: a guerra que desenhou a fronteira do Brasil". Exigência: roteiro impecável,
  imagens certas na hora certa, bandeiras e fronteiras sem erro, sem exagero de riscos/setas, B-roll no padrão.
  Depois do final: cortes curtos a partir do longo, com efeitos novos. (2026-12-11, Claude Opus 5.5 — Claude Code)
- Longo da Guerra do Paraguai (2026-12-12): com a regra das 3 rodadas atingida, o usuário escolheu "mais uma
  rodada" (4 reganchos + assinatura) em vez de soltar o final como estava: prefere qualidade a pressa. Final e 5 cortes
  verticais aprovados pelo agente (modo autônomo); nada postado. (2026-12-12, Claude Opus 5.5 — Claude Code)
- Mix aprovado para os próximos 15 vídeos (usuário, 2026-12-07): 7 de História (Brasil × vizinhos, no mapa v2), 3 "Por que o Brasil (não) tem…?", 3 de Ciência com conta surpreendente e 2 de Tecnologia. A Tecnologia agora trata de assuntos atuais e fofocas das big techs de IA (Nvidia, Anthropic, OpenAI, Meta, Grok), checados em fontes primárias. Notícia envelhece: produzir e postar estes primeiro. Evitar escândalos de conteúdo sexual (ex.: deepfakes do Grok). (2026-12-07, Claude Opus 5.5 — Claude Code)

## Estado do produto (resumo; detalhes no CHECKPOINT.md)
- **Evolução audiovisual, parte 1 CONCLUÍDA (2026-11-27):** skill de direção com seis receitas, fontes e inventário do motor; contrato/CLI para validar planos sem render. Trinta verificações passaram e revisão independente aprovou o planejamento após exercícios em GTA/Acre e correção de prontidão. Skills sincronizadas nos dois agentes. Qualidade dos novos componentes visuais só será comprovada na parte 2; finais anteriores preservados.
- **Fase 3**, produção do zero. Formatos: `vertical`, `wide` (16:9 por capítulos), `map`, `stage`. Mais
  long-to-shorts e short-polish (Fases 1–2).
- **Já existe:**
  - narração Kokoro com prosódia por clima;
  - boneco v3 com sons;
  - fechamento sincronizado;
  - mapa como módulo;
  - planejador de B-roll;
  - fotos na palavra (`shots`) e ênfases (`say`);
  - 30 cenários `set`;
  - 39 blocos HyperFrames vendorizados.
- **Vertical atualizado (2026-11-23):** `shots`, `say`, prévia separada a 15 fps, checagem de layout e legenda que desvia do boneco. Primeiro teste com mídia real entregue no projeto `brasil-em-dois-minutos`, em revisão.
  - A prévia lapidada passou no QC e foi entregue para revisão em formato compatível com o Remote. O storyboard vertical passou a sinalizar violações das zonas seguras antes da exportação.
  - O usuário aprovou a prévia revisada do Brasil e pediu uma skill local para comparar o conteúdo visível com a fala. `agent-skills/revisao-visual` orienta a inspeção pelo agente e complementa `studio sync`. A amostra neste projeto está em `plan/revisao-visual.md`. O vídeo final passou no QC e foi entregue com cópia leve para o Remote em `output/`.
- **Em teste:** demo do Newton (`projects/newton`, wide cinema) com os cenários macieira, quadro-negro e detetive;
  prévia enviada em 2026-11-23, aguardando a opinião.
- **Série de história das invenções (2026-11-24):** o usuário encerrou os cinco shorts nas prévias v2 lapidadas e pediu que fiquem como estão, sem render final. Cópias para celular e quadros de conferência entregues. A decisão vale para esta série.
- **Envio ao celular:** o usuário quer receber TUDO o que for gerado (vídeos e imagens de conferência) (2026-11-23).
  - No short do Brasil, o link local não carregou no Remote. O usuário confirmou que o player embutido na conversa abriu a cópia MP4 de 5,3 MB (480×854, H.264/AAC). Usar esse caminho para revisão remota.
- **Branch `feat/ciencias`:** juntada ao `main` em 2026-11-24 (`f91fcf4`). Desde então todos (Claude e Codex)
  trabalham no `main`; a worktree `D:\GeradorDeVideo-ciencias` ficou obsoleta.
- **Ciências (2026-11-23):** o usuário aprovou matemática, física e química como cenários com o boneco atuando, e o
  KaTeX para as fórmulas. Estão no `main`; a skill `professor` orienta os roteiros.
- **Universo Palito (2026-11-24):** os vídeos do zero se dividem em 5 séries, uma por Palito (no código, `channel`):
  - Ciência com Palito: o cientista;
  - História com Palito: o viajante do tempo;
  - Filosofia com Palito: o pensador;
  - Tecnologia com Palito: o geek futurista;
  - Curiosidades com Palito: o investigador.

  O mesmo boneco ganha uma persona por canal, que afeta roteiro, voz, visual, ritmo e publicação. Não vale para
  cortes ou polish. Bíblias v1 APROVADAS em 2026-11-24, em `universo-palito/biblias.md` (fonte oficial das personas).
  Decisões:
  - nomes "O Palito Cientista / Viajante do Tempo / Pensador / Geek / Investigador", sem nome próprio;
  - só Kokoro com vozes masculinas por enquanto: `pm_alex` e `pm_santa`, com velocidade e pausas por persona;
  - humor: Investigador > Cientista ≈ Viajante ≈ Geek > Pensador.
  - 2026-11-24: o usuário achou o Viajante e o Pensador lentos e sem emoção, com as piadas sem entonação. Mais
    ritmo e entonação para os dois; toda piada tem de soar como piada (clima `playful`). Voz nova APROVADA
    no mesmo dia.
  - 2026-11-24: o usuário notou que, em todas as vozes, as perguntas não soavam como pergunta (nem as exclamações).
    Pediu para lapidar nos próximos vídeos. Feita a curva de pergunta e exclamação; amostra aprovada, MAS ao ouvir as prévias reais ele achou
    estranho ("gás hélio"); a versão suave também foi reprovada: "a original, as editadas estão inviáveis". Curva
    DESLIGADA; voz original do Kokoro (com a entonação por clima do Viajante/Pensador, que segue aprovada).
  - **CANAL ÚNICO (decisão do usuário, 2026-11-24):** YouTube, TikTok, Instagram e qualquer outra rede têm UM canal
    só, "Universo Palito", com os 5 Palitos. Substitui o plano antigo de 5 canais no YouTube. Cada Palito vira uma
    série (playlist no YouTube); a legenda de cada vídeo diz qual Palito apresenta e leva `#universopalito`.
  - Capa do canal no YouTube (`studio canais banner`, 5 Palitos entrando num portal) APROVADA em 2026-11-24.
  - **Assinatura no fim (pedido do usuário, 2026-11-24):** todo vídeo novo termina com a fala "Esse foi mais um
    vídeo do Universo Palito!" antes da pergunta + selo visual do canal (os 5 Palitos) que entra nessa fala.
    O usuário escolheu fala + selo. Os 15 do lote 2 ficaram sem (já finais).
  - Registro do que foi publicado e onde: `universo-palito/publicacoes.csv` (marcado pelo usuário na galeria,
    `.\galeria`); é a fonte para saber o que já saiu em cada rede. Em 2026-11-24 ele já publicou 4 (YouTube e
    TikTok): pena-martelo, marco-aurelio, alexandre-grande, tordesilhas.
    TikTok criado pelo usuário em 2026-11-24: "Universo Palito", @umiverso_palito, com o avatar dos 5 e a bio sugerida.
  - Fase 1 implementada no `main` (2026-11-24): `channel` no roteiro, fichas em `universo-palito/canais/`,
    `studio canais`, acessórios por persona no boneco e skill `universo-palito`. A worktree de ciências foi apagada.
  - Vozes e jaleco v2 aprovados. Primeiro vídeo concluído: `ciencia-pena-martelo` (Palito Cientista), final aprovado
    em 2026-11-24.
- **Próximos assuntos levantados:** matemática como módulo, dicionário de pronúncia, fluxo de publicação, adotar blocos
  de transição e texto nos templates.

## Otimização do fluxo (decidido pelo usuário, 2026-11-24)
- **Plano da versão híbrida preparado (2026-11-30):** a pedido do usuário, proposta consolidada em `PLANO_ESTUDIO_HIBRIDO_GPU.md`, com fases, critérios de saída, custo, recuperação e acervo evolutivo. Próximo passo proposto é isolar a cópia e implementar a base local; plano não equivale à aprovação de contratação, downloads, publicação de imagem ou execução paga.
- **Acervo que cresce durante a produção — nova versão (2026-11-30):** usuário quer interpretar as falas e suas ações, buscar correspondência no acervo e, quando faltar, criar o recurso adequado com execução na nuvem, incluindo animações integradas ao mapa (ex.: rio animado). Incorporar recursos aprovados ao mesmo acervo para reutilização nos vídeos seguintes, combinando código editável e mídia gerada por IA; requisito da arquitetura em discussão.
- **GPU na nuvem em avaliação (2026-11-30):** usuário propõe uma nova versão isolada/clone do estúdio para arquitetura híbrida, sem limitar uso de GPU, com motores de voz e modelos de geração de animação substituíveis, orquestrados pelo Claude Code/Codex local. Escolheu AMBOS: animações editáveis geradas por código e vídeos animados gerados por IA, combinados no mesmo sistema. Quer avaliar também manter tarefas de CPU no notebook. Discussão de arquitetura; nenhum clone criado e nenhuma contratação, instalação, download de modelo ou execução paga autorizados.
- Gargalo medido: CPU do notebook (Ryzen 7 5700U, 15 W) e o Chrome do render sem GPU no Docker; mapa em
  perspectiva leva ~55 min por vídeo de 76 s em qualidade final.
- Fila de produção: FEITA (`studio fila`, 2026-11-24); executa voz, storyboard e render em sequência enquanto o agente principal escreve. **Atualização 2026-11-27:** skills por função na produção e agente independente na revisão aprovados; a proibição antiga de qualquer subagente foi substituída por essa divisão, preservando economia de tokens e um render por vez.
- Toda prévia (vertical, wide e map) em 15 fps e qualidade leve; qualidade final só depois do ok. FEITO também no
  mapa (2026-11-24): o mapa agora precisa de render final à parte depois do ok.
- Whisper fica como está (é dos passos mais rápidos). Busca de imagens em lote: adiada.
- **Lote 3 CONCLUÍDO (2026-11-25):** 15 temas aprovados pelo usuário, produzidos no modo autônomo; 15/15 finais com capa e textos. O usuário aprovou como estavam 5 vídeos que sobraram com trecho parado de 5,3 a 6,3 s (meta 5 s) após 3 rodadas: folga pequena acima da meta é aceitável para ele. Nada postado; ele perguntou sobre postar no YouTube/TikTok (pendente).
- **Lote 4 v2 CONCLUÍDO (2026-11-26):** após o usuário reprovar os 15 finais por falhas visuais e escolher a opção 2, os três blocos foram corrigidos com revisão de roteiro/direção. Os 15 novos finais passaram em QC e conferência visual dirigida; versões v1 preservadas, nada publicado. Links, evidências e estado exato em `CHECKPOINT.md` e `.data/auditorias/lote4-v2/aprovacoes.json`. A aprovação antiga continua revogada; a entrega válida é a v2.
- **Consumo de tokens (2026-11-26):** usuário considerou o gasto do Codex inviável em comparação ao Claude. Evitar consultas e comentários repetidos durante renders; aguardar resultados mecanicamente, corrigir em lote e ler só relatórios compactos. Preservar o capricho e os caches, sem reabrir planejamento aprovado.
- **CORREÇÃO do usuário (2026-12-08): UM agente por vez, sempre.** No lote de 15, rodei 2–4 produtores Opus em paralelo, mais revisores. O limite de 5 h estourou duas vezes e o usuário ficou muito decepcionado. A regra já estava escrita ("um agente e um `fila run` por vez"); a fila existe para isso. Não repetir: um produtor por vez, e o próximo só começa quando o anterior entregar. (2026-12-08, Claude Opus 5.5 — Claude Code)
  **Atualização do usuário (2026-12-08, mesmo dia):** liberou ATÉ 2 subagentes produtores em paralelo para criação (nunca mais que 2; revisão das prévias fica com o orquestrador; continua um `fila run` só). (2026-12-08, Claude Opus 5.5 — Claude Code)
- **MODO AUTÔNOMO (2026-11-24):** o usuário aprova só os TEMAS. Prévia, revisão (`studio revisar` + skill
  `qualidade-palito`), correção (até 3 rodadas) e aprovação do final são do agente; publicar continua com ele.
- **Padrão caprichado em TODO vídeo (2026-11-24):** o nível dos mais caprichados do lote 2 (dados, B-roll, animações,
  cenários 2D com o boneco, imagens de pessoas/lugares/eventos, mapa interativo, ápice e engajamento conferidos).
  Problemas que ele viu nos mapas: alfinete fora de hora, boneco correndo antes de sair do lugar, rotas antigas
  que ficavam, cara do boneco contra o clima da fala. Corrigidos no template em 2026-11-24.
- Modelo: o usuário prefere seguir no **Opus** (2026-11-24), mesmo com o Sonnet mais barato. Economizar tokens pelo
  método (relatórios compactos, poucas imagens pequenas), não trocando de modelo.
- Teste da Radeon no Docker (`/dev/dxg` + Mesa d3d12, já visíveis no container): fazer DEPOIS dos renders do
  lote 2, comparando 10 s de mapa com e sem GPU.

## Dicas de ambiente que já custaram tempo
- No Bash do Windows:
  - `MSYS_NO_PATHCONV=1` antes de `docker compose run` ou `./studio.cmd`;
  - heredoc com aspas quebra patches: escreva o script em `.tmp/*.py` e rode;
  - loop com docker lendo stdin: use `read -u 3`.
- FFmpeg, Chromium e HyperFrames só existem no container (`.\studio`, `docker compose run`), não no host.
- Ao usar o Python do host com texto acentuado, use `PYTHONIOENCODING=utf-8`.
- **Lote noturno de 10 vídeos (2026-11-30):** o usuário aprovou 10 temas (3 história, 2 ciência, 2 tecnologia, 2 curiosidades, 1 filosofia; lista no CHECKPOINT) para produzir de madrugada com Opus em roteiro/direção/revisão e Sonnet na execução, um por vez, sem publicar. Exigência dele: nos vídeos de mapa as bordas nunca podem aparecer vazias; sistema e skill devem travar zoom/pan ao limite do mapa. Voz metalizada corrigida (cap de 0,8 semitom, entonação 0,6).
