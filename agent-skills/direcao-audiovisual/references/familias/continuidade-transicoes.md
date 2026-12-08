# Continuidade e transições — relação entre planos e passagem visual

Ficha E1-01, 2026-11-29. `motion-transicao` (uma ação) e três blocos HTML locais: cinco IDs editoriais.
Compara também passagens existentes nos templates, sem certificar cada módulo por esta amostra.
**E2 continua pendente; arquivos vendorizados abaixo ainda não estão integrados ao roteiro.**

## Escolher a relação antes do efeito

| Pergunta | Recurso candidato | Limite |
|---|---|---|
| Trocar de plano/assunto mantendo leitura | Corte/fusão/entrada já existente no formato | Não demonstra identidade, causa ou transformação física entre assuntos |
| Passar entre duas vistas da mesma confluência esquemática | `motion-transicao` | Geometria e cores fixas; não transforma qualquer mapa/foto/objeto |
| Procurar uma estética de passagem ainda ausente do contrato | Blocos locais como referência de adaptação | Código de demonstração não é um campo pronto do estúdio |

Defina o que permanece reconhecível (sujeito, posição, direção, forma ou cor), o que muda e por quê.
Se não há relação pertinente, um corte pode explicar melhor. Não usar um morph para afirmar que dois
objetos ou lugares diferentes são o mesmo. Exibir a origem antes e dar leitura ao destino depois;
legenda e personagem não devem sumir com o elemento errado ou competir com clarão/máscara.

## Passagens existentes no compositor

`brief.py` atribui `trans` compilado em rodízio `fade, zoom, fade, zoom, flash` a image full/map/geo/set.
Isso é política mecânica do compilador, não decisão semântica da fala. O contrato `Visual` não tem
campo `trans` para escolher esse efeito por cena: não inventar esse parâmetro no roteiro. A adaptação
de direção por corte ainda precisa de contrato/integração em E2 se for necessária.

- **Vertical/explainer:** cena entra por deslocamento horizontal de 500 ms (exceto primeira image),
  sai por deslocamento/opacidade de 300 ms; última usa saída de 400 ms. Não lê o `s.trans` nesse ramo.
  Fotografias em shots têm passagens próprias, conforme ficha de acervo.
- **Wide/documentary:** cenas bleed entram por fade, zoom ou flash segundo `s.trans`. Em cenas após a
  primeira, o wrapper pode antecipar 500 ms para image full/map/geo/set; no Set o conteúdo interno
  ainda começa em t0, portanto essa antecipação não garante conteúdo visível. Zoom usa escala 1,12→1 e duração
  dIn+150 ms; fade usa dIn (400/500 ms); flash entra em até 200 ms com clarão de 600 ms. Conferir a
  definição de `tin` e o destino/corte real, não somar tempos presumidos à narração.
- **Set interno:** roots/frontRoot têm entrada própria de 10 ms no primeiro cenário ou 150 ms depois,
  e saída nos últimos 150 ms. Ela pode coexistir com a passagem externa. Não tratar isso como duas
  transições editoriais diferentes ou remover uma camada sem regressão.
- **Map/stage:** são pipelines próprios; não recebem os três blocos nem o morph por escrever um nome
  em `trans`. Map só aceita geo; stage compõe o apresentador. Não prometer a mesma passagem em todo formato.

Um `set.camera` é reenquadramento durante a cena; não é passagem entre duas cenas. Entrada da legenda,
fala e SFX têm suas próprias marcas. Som de swish não garante que uma transição visual ocorreu.

## Novo: motion-transicao

Parâmetros: título até 44 caracteres, `origem`/`destino` até 30 cada. São legendas de duas vistas,
não arquivos/cenários carregados. Duas correntes azul/marrom convergem num pivô fixo [960,510] e seguem
para baixo; não há dados cartográficos, escala física, margens geográficas ou globo.

**Ação `transformar`:** progressão suave de 1600 ms interpola os pontos de controle de duas curvas,
mantendo cores/origem lateral/pivô e segmento comum. O círculo cresce de raio 25 a 38; legenda de origem
se apaga na primeira metade do progresso, destino aparece na segunda, com ambos ocultos no meio exato.
Não é uma troca externa de cena: o mesmo Set altera seu desenho. Sem evento fica na primeira vista.
Ação única por cena; não há evento de voltar/reverter ou entrada de forma arbitrária. É necessário
reservar a transformação completa e uma pausa de leitura do destino antes de cortar.

Palito em frente/point, SFX swish. Foco padrão no pivô; câmera pode acompanhar, mas não é requisito
para transformar. Verificar se tronco/mão e legendas não cobrem o ponto comum durante a passagem.

## Três blocos locais: disponíveis para adaptação, não prontos para roteiro

Fontes em `templates/hyperframes/blocks/`, com hashes no lock. Não foram baixadas ou executadas nesta
auditoria. Seus scripts referenciam GSAP 3.14.2 em CDN; a produção local usa a versão fixada do estúdio.
Não abrir dependência de rede por acidente ao montar: adaptar à biblioteca local, sem novo motor.

| Arquivo | Capacidade observada na fonte | Preparação necessária |
|---|---|---|
| `compositions/components/zoom-through-transition.html` | Subcomposição montável; clona template, registra timeline pausada `zoom-through-transition`. Wipe/push da próxima superfície, recuo/blur da anterior, faixa e estrobo RGB | Conteúdo é placeholder, não recebe dois projetos do estúdio. Variáveis from-label/to-label, depth(close/standard/far), accent(blue/green/violet); substituir/montar conteúdo, escopar IDs e encaixar cronograma |
| `compositions/transitions-blur.html` | Demo wide 1920×1080 declarada 20 s, timeline `main`, três variações: blur through, directional e calm blur through | Separar cada trecho e suas dependências globais/IDs; não importar abertura/outro da demo como parte do episódio. Remover conteúdo de demonstração e adaptar corpo/legenda/áudio |
| `compositions/transitions-radial.html` | Demo wide 1920×1080 declarada 20 s, timeline `main`: circle iris, diamond iris e diagonal split | Máscaras revelam/ocultam superfícies, não calculam correspondência entre objetos. Isolar IDs, conteúdo e timelines; rever cobertura da tela/formatos |

No zoom-through, push tem duração fixa de 900 ms, início padrão 350 ms ajustado conforme duração.
Mesmo que o início seja limitado a zero, montagem mais curta que 900 ms não comporta o efeito inteiro;
o comentário de clamp não comprova ajuste da duração. Blur/estrobo têm trilhas próprias. Depth multiplica
distância/blur, sem mudar trilhas de escala; accent escolhe token da composição, com fallback neutro.
Os rótulos são texto dos placeholders, não fontes/arquivos de dois vídeos. Os dois demos maiores
compartilham IDs de cenas e timeline `main`: colar ambos na composição pode gerar colisões.

**Decisão:** manter os efeitos normais como base e o motion para seu caso semântico específico.
Os três blocos ficam classificados como referências para adaptação, sem integrar agora só por estarem
instalados. Benchmark/legibilidade/identidade podem justificar uma adaptação posterior. Isso não elimina
os IDs do controle ou certifica E2: decidir adaptar ou manter fora de produção exige evidência/revisão.

## Aceitação e pendências E2

| ID | Falta comprovar/corrigir | Evidência proporcional |
|---|---|---|
| TRA-01 | Política de efeito compilado versus roteiro/formato e sobreposição Set/externa | Contrato real, fronteiras e quadros início/meio/fim, com legenda/ator |
| TRA-02 | Transformação fixa, identidade, rótulos, duração e saída | Sequência temporal/seek, pivô/cores e pausa de leitura nos dois formatos |
| TRA-03 | Montagem/variáveis/IDs/duração/GSAP local dos três blocos | Harness isolado, fonte fixada, sem rede; escolher adaptação ou exclusão de produção documentada |
| TRA-04 | Máscaras/blur/clarões/estrobo e custo | Exportação legível no celular/wide, medição de render/cache e comparação com corte/fusão simples |
| TRA-05 | Sincronismo, áudio, personagem e uso conjunto | Voz existente, escuta declarada, passagens entre módulos e cortes reais |

Não montar biblioteca nova paralela nem declarar esses blocos prontos por leitura do HTML. Esta ficha
é contribuição parcial a E1-02/03. As seis famílias iniciais não encerram os demais cenários, ações,
variantes, tipos visuais, Guide, áudio e blocos pendentes do acervo.

## Fontes

Consulta em 2026-11-29; sem novo pacote/modelo/mídia ou beacon. [W3C CSS Masking](https://www.w3.org/TR/css-masking-1/#the-clip-path)
define recorte visível, sem inferência semântica entre assuntos. [GSAP seek](https://gsap.com/docs/v3/GSAP/Timeline/seek%28%29/)
fundamenta consulta temporal, sem certificar determinismo do código local. Fontes efetivas de capacidade:
contratos/brief, templates explainer/documentary, sets.js/sets-motion.js e os três HTML locais.
Provas/hashes/revisão em `.data/auditorias/integracao-acervo/familias/continuidade-transicoes*`.
