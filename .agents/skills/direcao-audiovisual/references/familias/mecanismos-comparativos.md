# Mecanismos comparativos — escolher a grandeza antes do desenho

Ficha E1-01, 2026-11-28. Recursos: `oficina-jogo`, `balanca`, `grafico`, `motion-comparacao`.
Cobertura editorial: quatro cenários e 14 ações (18 IDs). Sem novas ações/variantes nesta ficha.
Fonte da capacidade: catálogo e JS reais, não nomes de efeitos. **Certificação E2 pendente.**

## Escolha pela pergunta

| A fala precisa… | Candidato | Resultado que se pode mostrar |
|---|---|---|
| Localizar suspensão, forças ou resposta de um carro ilustrado | `oficina-jogo` | Desenho com setas/molas e deslocamento prescrito; não cálculo físico nem comparação A/B |
| Encarnar um contraste, uma escolha ou equilíbrio | `balanca` | Um prato desce e depois equilibra por eventos; não mede massa, torque ou mérito de opiniões |
| Comparar valores, formas e inclinações de funções | `grafico` | Curvas sobre os mesmos eixos; ponto, marca, área e tangente calculados/aproximados |
| Comparar o decaimento de duas respostas ao mesmo obstáculo | `motion-comparacao` | Mesmo relógio/obstáculo, duas carrocerias com coeficientes de decaimento diferentes |
| Mostrar dados medidos ou comportamento de um jogo real | Evidência externa + módulo apropriado | Nenhum dos quatro comprova o produto real. `chart`/`compare` são outros tipos do contrato e ainda não certificados por esta ficha |

Na direção registre: grandeza, condição A/B, fator alterado, referências mantidas e conclusão permitida.
Uma animação ilustrativa pode ensinar o mecanismo sem se passar por experimento medido. Exibir números
exige origem/unidade ou identificação de convenção do modelo. Não converter posição filosófica em peso
objetivo na balança; a persona do Pensador continua aberta a perspectivas.

## Oficina anterior: oficina-jogo

**Entrada:** `params.mode` tem padrão `forcas` no catálogo, porém o JS da oficina **não lê esse parâmetro**.
Roteiros com `mode:impacto`, `forcas` ou outro valor não ganham desenhos/variantes diferentes por isso.
As mudanças vêm dos eventos. Não criar variantes `@impacto`/`@forcas` como se fossem capacidades distintas.
Rótulos e carro são fixos; `event.text` não troca veículo, legenda interna ou valor físico.

| Ação | Efeito implementado após o gatilho | Limite para a fala |
|---|---|---|
| `rodar` | Desloca o carro inteiro 25 unidades à direita em 3000 ms | Rodas não giram independentemente; carro já tem oscilação vertical decorativa de amplitude 3 antes do evento |
| `forcas` | Revela setas fixas em 1200 ms | Não calcula magnitude, direção resultante ou aceleração por força |
| `suspensao` | Revela desenho de molas em 1200 ms e o translada verticalmente com seno | Molas não articulam rodas/carroceria; fase vem do relógio da cena, não de um contato calculado |
| `impacto` | Em 500 ms leva o carro 40 unidades à esquerda e faz excursão vertical senoidal de até 22 | Sem outro corpo, obstáculo ou deformação; não é colisão resolvida |
| `pneus` | Em 1200 ms baixa o carro inteiro 10 unidades, gira 3° e revela o texto de pneu danificado | Não fura/deforma uma roda; rótulo não prova simulação de pneu |

Todos esses efeitos podem se somar. O carro é desenhado com escala 1,5; os números acima são parâmetros
da transformação no mundo gráfico, não metros/força. Eventos usam a primeira
ocorrência encontrada: não escrever várias tentativas de `impacto` na mesma cena esperando novo disparo.
O parâmetro sem efeito deve ser tratado em E2 com compatibilidade, não removido dos episódios antigos.

**Palito e som:** spots frente/painel/carro; `forcas`/`suspensao` encaminham ao spot carro e reação point.
Conferir se o corpo não cobre o componente na composição real. `rodar`/`pneus` declaram swish;
`forcas`/`suspensao`/`impacto`, pop. Isso é marca de entrada; não representa som de colisão física validado.

## Balança anterior: balanca

**Entrada:** sem parâmetros físicos no catálogo. `set.texts` fornece os dois rótulos dos pratos;
substituir o exemplo Ouro/Penas conforme a fala. Sem rótulo, o prato fica vazio. `event.text` não adiciona
massas/objetos. O desenho ajusta centro e braço ao formato, mantendo o evento prescrito.

| Ação | Efeito | Aceitação editorial |
|---|---|---|
| `pesar-esquerda` | Alvo angular -14°; desce o prato esquerdo | Encena a condição narrada; não deduz peso a partir do rótulo |
| `pesar-direita` | Alvo +14°; desce o direito | Mesmo critério; não muda a escala entre alternativas |
| `equilibrar` | Alvo 0° com acomodação oscilante | Retorna os pratos ao nível; não calcula igualdade entre massas |

A acomodação usa curva prescrita, com ultrapassagem do alvo e decaimento. Reservar aproximadamente
1200 ms e conferir assentamento antes de trocar a condição; é recomendação de leitura, não duração
física de um instrumento. Eventos repetidos são processados em ordem de tempo, diferentemente da
oficina e dos novos motions. Evitar eventos simultâneos/rápidos que tornem a conclusão ambígua.
Os pratos acompanham as extremidades da haste, mantendo sua própria orientação.

**Palito e som:** spot frente, `pesar-*`→point/land; `equilibrar`→present/chime. Numa comparação aberta,
o chime pode valorizar indevidamente um resultado; decidir sua pertinência e ouvir em E2.

## Gráfico anterior: grafico

**Entradas:** `funcoes`, `x`, `y`, `titulo`, `area`. Defaults do catálogo: `funcoes:["x^2"]`,
`x:[-4,4]`, `y:[-2,10]`, `area:[0,2]`, título vazio. `x`/`y` são intervalos do eixo, não valores do ponto.
Usar faixas crescentes, não degeneradas, com domínio válido. O contrato antigo confere nomes de
parâmetros; não garante essas condições ou a correção da expressão.

O parser local admite expressões em x (`x^2`, `2*x+1`, `sin(x)`, `exp(x)`, `ln(x)` etc.). O JS também
lê objetos `{f,nome,cor}` na lista de funções. Nomes/unidades externos precisam de composição explícita:
os eixos do componente dizem x/y, sem campo próprio de unidade. `set.texts` não muda esses eixos.

| Ação | Efeito e tempo | Seleção/limite |
|---|---|---|
| `desenhar` | Traça a próxima função, em ordem dos eventos, por 1400 ms; cartão/nome começa aos 1100 ms | Duas funções exigem dois eventos. Curvas anteriores permanecem; sem eventos só a primeira aparece automaticamente após 400 ms |
| `ponto` | Ponto percorre 8%→92% do intervalo x em 3200 ms; some depois de 4200 ms | Usa a função ativa no instante do gatilho, mesmo se outra for desenhada depois; y na tela é limitado à faixa |
| `marcar` | Mostra ponto, projeções e coordenadas; entrada 400 ms | `event.text` é um número x, vírgula aceita. Não é nome do ponto, nem seleciona outra curva |
| `area` | Revela região em 1200 ms e rótulo numérico a partir de 1100 ms | Integra a função ativa no intervalo `params.area`; soma por 400 pontos médios, não resultado simbólico exato |
| `tangente` | Percorre 15%→85% de x em 3600 ms; some depois de 4500 ms | Inclinação por diferença central, passo 0,001 vezes a largura de x; não derivação algébrica |

Para ponto/marcar/área/tangente, a função ativa é escolhida com o tempo do gatilho **mais 10 ms**:
última `desenhar` até essa marca; na ausência, usa a primeira função mesmo antes de seu traçado.
Evitar marcas a menos de 10 ms da troca de função: uma ação 5 ms antes pode selecionar a curva seguinte.
Dar nome/cor legíveis às curvas e manter os mesmos eixos para comparação. Não acrescentar eventos
`desenhar` além da lista esperando outra função. Na ausência de curva válida, o JS pode apenas não
desenhar: sucesso de montagem não valida sintaxe/domínio/resultado.

O traço usa amostragem finita; singularidades podem ser mal representadas. Ponto pode parar na borda
visual com valor numérico fora da faixa, e a região de área também sofre recorte. Integral com trechos
negativos é assinada, não soma de áreas absolutas. Evitar função fora do domínio ou intervalo cortado
até validar esses casos em E2; um rótulo calculado não basta para certificar correspondência com a figura.

**Palito e som:** frente; point em desenhar/ponto/tangente/marcar, present em area; SFX respectivamente
swish/tick/swish/pop/riser. Conferir marcadores transitórios, cartões sobre curvas e faixa da legenda.

## Novo: motion-comparacao

**Entradas:** `amortecimento_a`/`b` em 0,2..8 (0,7 e 3); rótulos A/B até 25 caracteres;
`titulo` até 44. Parâmetros tipados, finitos, sem campos extras. Os rótulos padrão “Menos/Mais” só
correspondem aos valores se A < B. Para inverter/igualar coeficientes, reescrever rótulos sem sugerir
contraste inexistente. Não são coeficientes medidos de veículos ou unidades SI.

**Ação `testar`:** inicia o mesmo deslocamento do obstáculo nos dois painéis; rodas sobem conforme
contato geométrico, enquanto a carroceria soma dois pulsos senoidais com envelopes exponenciais.
Nos dois lados são iguais geometria, velocidade do obstáculo, relógio e frequência prescrita; só muda
o coeficiente de decaimento. A resposta programada começa na roda direita (~370 ms após o gatilho),
depois na esquerda (~783 ms). Essas marcas usam o centro da roda e a borda do obstáculo; não calculam
o instante exato de contato físico considerando o raio da roda. Observar a diferença depois das duas
respostas, não só no título; a coerência do contato ainda precisa de validação em CMP-04.

É um modelo qualitativo de acomodação, sem massa/rigidez nem frequência calculada para cada amortecimento.
Não demonstra regimes subcrítico/crítico/supercrítico ou que “mais amortecimento sempre é melhor”.
Coeficientes iguais produzem respostas iguais apesar de os carros terem cores diferentes. Se a pergunta
precisa de força, aderência, deformação do pneu ou comportamento de jogo real, este modelo não responde.

Reservar a passagem das duas rodas e alguns segundos de decaimento/observação; 4000 ms após `testar`
é um ponto de partida de direção, a ajustar às diferenças escolhidas. A ação ocorre uma vez por cena;
para repetir, usar outra cena. Os mundos de A/B possuem máscaras próprias; validar seus limites em E2.
No vertical os painéis se empilham; no wide ficam lado a lado. Mesma câmera para ambos, sem valorizar
uma condição por zoom ou tempo. Palito em frente, reação point; sem SFX próprio declarado nesta ação.

## Reaproveitamento e aplicação real

**Decisão:** manter os quatro recursos, cada qual na sua pergunta. Não transformar balança ou gráfico
em nova suspensão; não criar segunda oficina A/B. Usar o gráfico para relações matemáticas, a oficina
para localizar elementos e a nova comparação para contraste qualitativo do decaimento.
Uma futura extração de desenho veicular comum pode reduzir duplicação, preservando eventos/roteiros;
não é necessária para aprovar esta orientação nem autoriza mudança dos finais.

No roteiro `tecnologia-gta-veiculos`, a oficina aparece em `gancho`, `dentro`, `pneu`, `ver` e `piada`:

- `gancho`/`dentro`: localizar camadas é uso contextual possível, mas `mode:forcas` não separa modos.
- `pneu`: a fala sobre pneu e impacto recebe deslocamento/rotação do carro e rótulo; não mostra o pneu
  deformando. Para uma demonstração dessa afirmação, falta a geometria/ação específica ou evidência real.
- `ver`: fala em comparar situações, mas só roda e desloca um carro. A suspensão A/B só é candidata se
  a explicação tratar de decaimento, com fonte/identificação ilustrativa; não prova evolução do jogo.
- `piada`: deslocamento ilustrativo pode servir à atuação humorística; não conta como experimento novo.

O demo já existente de `grafico` traça parábola e reta e depois tangente. Reaproveitar eventos por função;
não confundir seu valor em x=2 com parâmetro de carro. `balanca` já executa esquerda/direita/equilíbrio
no exemplo genérico. A galeria dos seis motions tem evidência parcial da suspensão; não cobre os outros
três nem a comparação editorial de um vídeo inteiro. Este bloco não renderiza ou altera episódios.

## Lacunas E2 e aceitação verificável

| ID | Pendência | Prova proporcional |
|---|---|---|
| CMP-01 | Parâmetro sem efeito na oficina, primeira ocorrência dos eventos, ausência de deformação/contato | Testar contrato/compatibilidade; demonstrar o efeito efetivo antes/no/depois de cada evento |
| CMP-02 | Balança é prescrita; eventos próximos/repetidos e retorno a equilíbrio | Seek fora de ordem, trajetórias dos pratos, leitura de rótulos e distinção entre metáfora/medição |
| CMP-03 | Domínio/expressão/faixas do gráfico; escolha da função ativa; recorte e aproximações | Valores conhecidos/erro, duas funções, negativos/descontinuidades e correspondência do número com o desenho |
| CMP-04 | Condições A/B, igualdade/inversão de coeficientes e contatos da suspensão | Mesmo relógio/obstáculo; medir estados, máscara e retomada; não confundir cor com diferença física |
| CMP-05 | Legibilidade/atuação/cortes/legenda e som equivalente | Quadros exportados início/contato/resultado/saída em celular/wide; marcas e escuta declarada |
| CMP-06 | Custo/cache e composição com recursos anteriores | Medição local e caso misto com voz existente; preservar evidência válida e evitar render em massa |

Montagem sem exceção não fecha essas lacunas. Este documento contribui a E1-02 (reuso) e E1-03
(conexão das skills), sem concluir esses blocos transversais. `visual:chart` e `visual:compare`, outros
cenários comparativos, demais ações do Guide e som permanecem no controle para auditoria própria.

## Fontes e limites

Consultadas em 2026-11-28; nenhum pacote, mídia ou modelo baixado.

- [NIST, seleção de desenho experimental](https://www.itl.nist.gov/div898/handbook/pri/section3/pri33.htm):
  ajuda a formular objetivo/fator/resposta da comparação; não certifica causalidade num desenho animado.
- [OpenStax, oscilações amortecidas](https://openstax.org/books/university-physics-volume-1/pages/15-5-damped-oscillations):
  distingue decaimento e regimes físicos. A frequência fixa do nosso exemplo é uma simplificação declarada.
- [OpenStax, integração numérica](https://openstax.org/books/calculus-volume-2/pages/3-6-numerical-integration):
  trata aproximação e erro; o gráfico local não calcula limite de erro automaticamente.
- Capacidade local: `sets/catalog.json`, `sets-brasil-games.js` (oficina), `sets-ciencia.js` (balança),
  `sets-matematica.js` (gráfico), `sets-motion.js` (suspensão) em `templates/hyperframes/shared/`;
  os JS e o catálogo estão na subpasta `sets/`. Contratos/eventos em `src/studio/sets.py`, `motion.py`,
  `contracts.py`. Auditoria/hash/revisão em `.data/auditorias/integracao-acervo/familias/mecanismos-comparativos*`.
