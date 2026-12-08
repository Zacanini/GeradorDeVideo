# Escala e mecanismos — objeto, tempo e câmera

Ficha E1-01, 2026-11-28. `fabrica`, `relogio`, `motion-escala`: três cenários e nove ações,
12 IDs editoriais. Nenhuma ação/variante nova. **E2 continua pendente.**

## Escolha pela informação que falta

| Pergunta da fala | Candidato | O que representa / limite |
|---|---|---|
| Como situar uma fábrica e sugerir atividade industrial? | `fabrica` | Fachada, engrenagens, fumaça e caixas; contexto ilustrativo, sem linha de produção causal |
| Como marcar passagem de tempo, prazo ou suspensão? | `relogio` | Ponteiros e contador prescrito; não recebe horário civil nem mede tempo histórico |
| Como relacionar duas engrenagens e localizar sua região de encontro? | `motion-escala` | Par fixo de 12/9 dentes, giro relacionado e círculo de destaque; perfil estilizado |
| Como tornar legível uma peça que já está desenhada? | `camera_moves` do mesmo `set` | Enquadra o alvo; não cria um mecanismo/peça ausente |
| Como mostrar a cunha de um zíper, um escape de relógio ou uma engrenagem específica? | Recurso específico/evidência real, após verificar o acervo | Nenhum dos três muda automaticamente de geometria para esses assuntos |

Planeje contexto → seleção → aproximação → ação do detalhe → leitura. Só conte o movimento de câmera
como progressão se revelar informação pertinente antes ilegível. Um enquadramento novo da mesma
fachada não demonstra uma cunha ou um mecanismo interno. Rotação das peças e câmera são controles distintos.

## Fábrica anterior: fabrica

Não possui `params` de mecanismo no catálogo. Textos de eventos não trocam produtos, dentes ou fachada.
O contexto é uma fábrica industrial estilizada, não registro de uma indústria específica.

| Ação | Mudança real | Limite/tempo |
|---|---|---|
| `engrenagens` | Acrescenta velocidade às três engrenagens da fachada | Já giram antes do evento. Velocidade-base 40°/s, mais 160°/s por evento passado, multiplicada por 12/n e sinal alternado |
| `fumaca` | Fumaça já existente fica mais escura, maior e mais opaca | Muda após o primeiro gatilho elegível; não calcula poluição, combustão ou potência |
| `apito` | Jato branco aparece, expande por 600 ms e desaparece por 1000 ms a partir de +800 ms | Envelope visual de aproximadamente 1800 ms; som de entrada é whoosh, não apito real gravado |
| `esteira` | Acrescenta 180 unidades/s por evento às caixas | Caixas já avançam a 20 unidades/s; retornam por módulo 950, sem entrega/produção de objetos calculada |

Os números são convenções do mundo gráfico. Não comparar produtividade real contando essas caixas.
Os roletes têm traço, sem rotação independente calculada. `engrenagens` e `esteira` acumulam cada
evento: repetir acelera novamente, não reinicia uma tentativa. `apito` pode repetir seu envelope;
`fumaca` mantém a mudança, sem evento de desligar. Conferir fronteiras estritas t>gatilho em E2.

As três engrenagens usam dentes/centros/raios diferentes e rotação prescrita. Não tomar o conjunto
como transmissão mecanicamente correta só por girarem em sinais alternados. Fumaça, velocidade das
engrenagens e caixas não estão ligadas por modelo de energia ou capacidade de produção.

Palito: spots pátio/esteira; os eventos não atribuem manipulação de caixa ou engrenagem à mão.
Reações: point em engrenagens/esteira, shrug em fumaça, surprise em apito; SFX tick/rumble/whoosh/tick.
Conferir símbolos de reação, chaminé, caixas e legenda no celular. Apontar não aciona causalmente a máquina.

## Relógio anterior: relogio

Sem parâmetros para acertar hora, período, fuso ou comprimento do pêndulo. O texto de `girar` controla
um contador separado, não o ângulo dos ponteiros. O fundo e os mostradores são fixos.

| Ação | Efeito real | Limite/tempo |
|---|---|---|
| `girar` | Acrescenta giro rápido aos ponteiros por 2600 ms e, se houver dois números no texto, interpola um contador | Ponteiros já avançam a 6°/s (minutos) e 1/12 dessa taxa (horas). Cada giro acrescenta até 3640° ao ponteiro longo; não programa a hora do texto |
| `parar` | Congela o cálculo dos ponteiros no primeiro stop elegível da lista; solicita tremor de 300 ms, aplicado só no caminho de câmera por presets | Pêndulo continua oscilando; contador de outro evento também pode continuar. Com `camera_moves`, não há esse tremor. Não há retomada geral |
| `badalar` | Oscila sino por oito trechos de 120 ms e revela três ondas visuais | Ondas começam com espaçamento 300 ms e duram 900 ms cada; último envelope termina em +1500 ms. Não mede frequência sonora |

O pêndulo segue `14*sin(t*pi)`, com tempo absoluto, período gráfico de 2000 ms; não depende dos eventos,
comprimento, gravidade ou funcionamento dos ponteiros. Para física de pêndulo, consultar o cenário
`pendulo` e sua ficha/skill pertinente, sem certificar esse outro recurso por esta auditoria.

**Contador:** lê os dois primeiros grupos de dígitos de `event.text`, interpola inteiros por 2600 ms,
arredonda e começa a ocultar em +4000 ms ou 300 ms antes do fim da cena. Texto sem dois números não
gera contador. Datas negativas, decimais ou frases com muitos números não são interpretadas como datas/
horários completos. Usar dois inteiros não negativos deliberados; validar o resultado. “9 → 10” não
acerta os ponteiros para nove/dez horas. Sem evento de giro, continua o movimento-base.

Eventos de giro/badalada podem repetir; contadores próximos podem se sobrepor. Um giro após `parar`
pode atualizar contador sem retomar ponteiros. Evitar narrar “tudo parou” por esse evento.
Palito: frente/pêndulo; point em girar, surprise em parar/badalar; SFX tick/hit/chime. Som não confirma
que a imagem mostra o horário anunciado. Conferir contador no mostrador vertical e fora dele no wide.

## Novo: motion-escala

**Parâmetros:** `titulo` até 44 caracteres, `detalhe` até 32; default “Dentes em contato”. Não existem
parâmetros de dentes, raios, torque ou câmera dentro desses campos; a geometria é fixa.

| Ação | Efeito | Aceitação editorial |
|---|---|---|
| `girar` | Inicia giro A a 24°/s e B a -32°/s, com fases iniciais fixas | Sentidos opostos e razão 4/3; não calcula carga, torque, resistência ou desgaste |
| `destacar` | Revela círculo fixo de raio 28, centro [998,480], em 400 ms | Marca uma região de encontro; não segue um dente nem aproxima a câmera |

Centros [850,480] e [1112,5;480], raios de referência 150/112,5 e 12/9 dentes. Distância entre centros 262,5;
mesma razão de raio/dentes. Isso sustenta a relação cinemática prescrita do modelo, sem certificar
perfil involuto, contato contínuo sem interferência ou viabilidade de fabricação. O perfil é poligonal
estilizado; o círculo é uma anotação. Não vender o zoom como observação de dentes reais.
`girar`/`destacar` aceitam uma ocorrência por cena; sem girar, ficam nas fases iniciais.
Palito: frente, point; só destacar declara swish. Manter mão/cabeça fora da região selecionada.

## Câmera existente: usar sem inventar uma nova ação

`camera` aceita auto/static/push/pull/pan-left/pan-right. Presets fazem movimento suave por cena,
com parallax entre camadas; não sabem qual dente foi mencionado. `auto` não é seleção semântica do alvo.

`camera_moves` é uma lista de alvos do mundo 1920×1080, para qualquer cenário `set` aceito:

- `at` usa palavra real da fala; sem marca de voz, usar `offset_ms` inteiro local à cena.
- `duration_ms`: inteiro 1..10000; `focus:[x,y]` dentro do mundo; `zoom`: 0,75..2,5, absoluto.
- Movimentos devem ser ordenados, sem sobreposição e com tempos inteiros dentro da duração da cena. Âncora ausente
  na voz é erro; sem voz, a âncora textual também deve existir na narração.
- Com lista não vazia, a execução usa esse caminho e deixa os presets de lado. Parte de zoom 1/foco [960,500],
  interpola até o primeiro alvo e mantém o destino até o próximo; não volta automaticamente ao conjunto.
- Transformação por alvo é comum às camadas e ao Palito; o cabeçalho em overlay do motion fica fora dela.
  Legenda não acompanha a câmera. No modo por alvos não há o parallax diferenciado dos presets.
- A lista de alvos também desvia do ramo que aplica os tremores do cenário. Mesmo antes do primeiro
  alvo, `camera_moves` não aplica o tremor de `relogio.parar`. Não prometer os dois efeitos juntos;
  registrar qualquer correção de compatibilidade em E2.

O exemplo atual usa `destacar` em 1300 ms e aproximação em 1900 ms, duração 1000 ms, foco [998,480], zoom 1,35.
Reserva 600 ms entre seleção e viagem. Os números são ensaio local, não marcas de narração de um episódio.
Para voltar, escrever outro movimento completo. `studio direcao` agora expõe os movimentos do roteiro
em `recursos_do_roteiro`; relatar o preset sozinho escondia a trajetória que realmente seria executada.
Esse relatório não resolve sozinho marcas de áudio ou legibilidade.

## Reaproveitamento, uso real e limitações

**Decisão:** preservar os três cenários; fábrica para contexto industrial, relógio para encenação temporal
e par novo para relação fixa/conjunto-detalhe. Usar a câmera comum sobre o recurso adequado. Não criar
outro motor de câmera nem transformar fachada industrial em mecanismo universal. Mudanças para
generalizar geometria só se justificam por lacuna de uma fala, com compatibilidade e validação E2.

Casos existentes lidos, sem alterar seus finais/roteiros:

- `tecnologia-ziper`, cenas `cunha`/`apice`: usa fábrica para dentes/cunha/tecido travado. Engrenagens,
  caixas e fumaça não mostram a cunha de um cursor nem o tecido prendendo. É lacuna de correspondência
  fala–imagem: precisa mecanismo adequado/evidência, não só aproximar a fábrica.
- `historia-guerra-38-minutos`, `gancho`/`fim`/`atrasado`: contador de anos e “9 →10” são convenções
  distintas do mostrador. Parar/badalar não ajusta ponteiros para 9h40. A fala precisa de indicação de
  hora/duração legível compatível, sem tratar esse desenho como cronômetro da batalha.
- `filosofia-eterno-retorno`, `tudo`: relógio pode contextualizar ordem/repetição; não prova tese física.
  Preservar a persona e o caráter de pergunta do canal.

Não confundir o título de um projeto com recurso usado: `harrison-relogio-no-mar` foi consultado e
não usa esses cenários nas cenas atuais. A associação deve vir do roteiro real.

| ID | Pendência E2 | Prova necessária |
|---|---|---|
| ESC-01 | Fábrica: movimento-base, aceleração acumulada, ciclos/caixas e representação mecânica | Antes/no/depois de eventos, repetições e seek fora de ordem; não certificar transmissão pela aparência |
| ESC-02 | Relógio: stop, giro após stop, pêndulo/contador independentes e texto mal interpretado | Valores conhecidos, múltiplos eventos e fronteiras; quadros da hora/contador e sincronia real |
| ESC-03 | Par novo: fases, dentes/contato, círculo/legenda e movimento | Sequência temporal/quadros exportados em ambos formatos, sem inferir precisão industrial |
| ESC-04 | Câmera: alvo/preset, retorno, tremor suprimido por alvos, segmentos, zonas seguras e camadas | Trajetória real, determinismo e entrada/chegada/corte; não confundir captura estática com percurso |
| ESC-05 | Atuação, legenda, escuta, custo/cache e caso misto | Evidência proporcional/medição local com voz existente; preservar cache e finais anteriores |

São 12 IDs E1; câmera comum, outros cenários, mapas/globo e blocos vendorizados permanecem no controle
para auditoria proporcional. Esta ficha não fecha E1-01/02/03 nem antecipa globo/atlas da etapa 5.

## Fontes e alcance

Consulta em 2026-11-28; nenhuma mídia/modelo/pacote baixado.

- [CMU, mecanismos — engrenagens](https://www.cs.cmu.edu/~rapidproto/mechanisms/chpt7.html): relação de
  rotação/dentes e requisitos de engrenamento; não certifica nosso perfil estilizado.
- [GSAP, seek](https://gsap.com/docs/v3/GSAP/Timeline/seek%28%29/): distingue posicionar o relógio da
  timeline e callbacks; serve de base ao teste de retomada, não de prova da mecânica das peças.
- Fontes locais: `templates/hyperframes/shared/sets/{catalog.json,sets-sociedade.js,sets-ciencia.js,
  sets-motion.js,sets.js}`, `src/studio/{sets.py,motion.py,contracts.py,repertorio.py}`. São as fontes
  da capacidade efetiva. Hashes/roteiros/revisão em `.data/auditorias/integracao-acervo/familias/escala-mecanismos*`.
