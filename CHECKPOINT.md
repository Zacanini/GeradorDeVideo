# Checkpoint — 2026-11-25

## Retomada atual — Universo Palito, Fase 1 no `main`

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
