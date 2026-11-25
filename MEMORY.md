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
4. **Não guarde aqui:** código, caminhos de função (mudam), passo a passo de tarefas (vai no `CHECKPOINT.md`), segredos.
5. **Mudou o estado do trabalho** (onde paramos, próximo passo)? Atualize o `CHECKPOINT.md`.
6. Os commits seguem `AGENTS.md`; este arquivo pode ir junto no commit da tarefa.

## O usuário
- Fala português do Brasil; responder sempre em PT-BR, direto, sem enrolação.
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

## Estado do produto (resumo; detalhes no CHECKPOINT.md)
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
- Gargalo medido: CPU do notebook (Ryzen 7 5700U, 15 W) e o Chrome do render sem GPU no Docker; mapa em
  perspectiva leva ~55 min por vídeo de 76 s em qualidade final.
- Fila de produção: FEITA (`studio fila`, 2026-11-24), sem subagentes (nem fork nem do zero), para economizar
  tokens. A fila só roda a
  parte mecânica (voz, storyboard, render) em sequência enquanto o agente principal escreve o próximo roteiro.
- Toda prévia (vertical, wide e map) em 15 fps e qualidade leve; qualidade final só depois do ok. FEITO também no
  mapa (2026-11-24): o mapa agora precisa de render final à parte depois do ok.
- Whisper fica como está (é dos passos mais rápidos). Busca de imagens em lote: adiada.
- **Lote 3 CONCLUÍDO (2026-11-25):** 15 temas aprovados pelo usuário, produzidos no modo autônomo; 15/15 finais com capa e textos. O usuário aprovou como estavam 5 vídeos que sobraram com trecho parado de 5,3 a 6,3 s (meta 5 s) após 3 rodadas: folga pequena acima da meta é aceitável para ele. Nada postado; ele perguntou sobre postar no YouTube/TikTok (pendente).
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
