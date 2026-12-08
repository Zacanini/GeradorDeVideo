# Pêndulo e plano inclinado — período, energia e forças

Ficha E1-01, 2026-11-29. Dois cenários existentes, sete ações: nove IDs editoriais.
Sem variante nova ou mudança de renderer. **E2 continua pendente.** As capacidades abaixo vêm do
JS/contrato/catálogo, não dos nomes das ações ou da semelhança do desenho com um experimento.

## Escolher pela pergunta da fala

| A fala precisa… | Candidato | O que conferir antes de dirigir |
|---|---|---|
| Relacionar comprimento e período de uma oscilação | `pendulo`, `soltar`/`periodo` | Aproximação de pequenos ângulos, g fixo e período visual limitado |
| Localizar alto/baixo e alternância de energias | `pendulo`, `energia` | Barras normalizadas, sem unidade e sem cálculo de Ec pela velocidade; não comprovar conservação física |
| Mostrar arco possível de oscilação | `pendulo`, `rastro` | Arco completo de referência, não rastro temporal da passagem da esfera |
| Distinguir peso, normal e atrito numa rampa | `plano-inclinado`, `forcas` | Direções e identidades; comprimentos do atrito foram ampliados para leitura |
| Projetar peso em eixos paralelo/perpendicular | `plano-inclinado`, `decompor` | Componentes representam o mesmo peso, não duas forças extras |
| Relacionar inclinação/atrito e aceleração ao deslizar | `plano-inclinado`, `deslizar` | Cálculo simplificado, relógio limitado, deslocamento fixado e parada prescrita |

Primeiro identifique o corpo e a pergunta. Num pêndulo, localize pivô, extremo e passagem pela posição
mais baixa antes da fórmula. Numa rampa, localize o contato e os eixos antes de decompor. Conserve
cores/nomes entre desenho, voz e expressão; uma troca de câmera não muda a pergunta física.
Para derivação ou comparação numérica, complementar com os recursos da [ficha de matemática](matematica-visual.md)
ou [gráfico/comparação](mecanismos-comparativos.md), no mesmo acervo. Os motion ilustrativos não
substituem estes cálculos; os cálculos também não validam automaticamente as proporções do desenho.

## Pêndulo: lei aproximada e oscilação amortecida prescrita

Parâmetros: `comprimento` padrão 1 m, `angulo` padrão 35°. Não há massa, gravidade ou amortecimento
parametrizáveis. O código usa g=9,8 e T=2π√(L/9,8), aproximação de pequenos ângulos; o padrão 35°
não transforma essa aproximação em lei exata para grande amplitude. Para explicar a aproximação,
preferir ângulo pequeno explícito, por exemplo 10°, sem alegar erro experimental medido.

O comprimento desenhado é clamp(260+200√L,300,560) unidades, pivô [1080,170]; não é escala linear
em metros. O período visual Tv=clamp(T,1,3,3,2) s. Depois da primeira soltura, o ângulo prescrito é
θ0·cos(2π·Δt/Tv)·exp(−0,03·Δt). Não há integração da equação não linear ou forças/tensão exibidas.
Antes da soltura a esfera fica em θ0; sem soltura permanece ali.

| Ação | Comportamento real | Direção e limite |
|---|---|---|
| `soltar` | Primeira ocorrência inicia a oscilação com envelope exponencial decrescente | Não há reinício por repetir nem contato automático da mão. O envelope desloca ligeiramente os instantes dos extremos em relação aos marcos do cosseno |
| `rastro` | Primeiro evento revela em 600 ms um arco estático de 41 amostras entre −θ0 e θ0 | Não acumula posições/velocidades; continua mostrando o arco inicial quando a amplitude diminui |
| `energia` | Cria barras Ep/Ec que se atualizam pela posição angular; entrada padrão de 400 ms | Ep=clamp((1−cosθ)/max(10⁻⁶,1−cosθ0),0,1), Ec=1−Ep. Soma gráfica fixa, sem joules, massa, velocidade ou calor calculado |
| `periodo` | Escreve T físico com duas casas em KaTeX e mostra relógio analógico em +300 ms | Ponteiro gira segundo Tv, com fase referida à soltura; sem soltura, gira desde o evento mesmo com a esfera parada. Não é leitura digital/medição do T físico |

Em vertical, as barras são horizontais acima da trave, base [1010,−10], largura máxima 330;
em wide são verticais ao lado, base [1380,760], altura máxima 380. Conferir esse conteúdo nas
transformações da câmera e nas bordas: a coordenada negativa não comprova que haverá recorte, nem
que a faixa superior ficará visível. `energia`/`periodo` repetidos criam painéis/relógios adicionais.

**Limite físico importante:** a amplitude da trajetória decresce, mas as barras sempre somam um.
Nos extremos posteriores, a barra complementar pode continuar preenchida; ela não foi derivada da
velocidade da esfera. Não usar a cena como prova de conservação mecânica exata ou dissipação/calor.
Para essa afirmação, corrigir a relação energia/movimento em E2 ou usar representação adequada.

**Exemplo de orçamento:** L=4 m implica T≈4,01 s físicos, mas Tv=3200 ms. Com soltar em 1400 ms,
a primeira passagem pela vertical ocorre em 2200 ms (Tv/4 depois); não dizer que o relógio de tela
levou o T calculado. Ao fim de Tv, a fase completa uma volta, mas a amplitude já diminuiu: não
prometer retorno ao estado inicial idêntico. Para comparar dois L, expor valores calculados ou
usar escala/relógio comuns implementados; comprimento em pixels e Tv saturado não servem como régua.

## Plano inclinado: diagrama e aceleração com limite de movimento

Parâmetros: `angulo` padrão 30°, `atrito` padrão 0,2. g=9,8 fixo; a letra m no bloco não é massa
numérica configurável. O código calcula a=max(0,9,8·(sinθ−μcosθ)). Não distingue μ estático/cinético,
nem resolve atrito de repouso por equilíbrio ou transição de contato.

A base direita é [1360,840]; largura W=min(700,520/tanθ), altura W·tanθ. Não há comprimento
de rampa em metros configurável. O bloco parte da fração 0,12 da encosta; com a>0 vai até 0,84
com progresso quadrático em VIS=clamp(√(12/a),1,4,3) s após o primeiro `deslizar`.
O número 6 implícito em √(2·6/a) não calibra 0,72 da rampa como seis metros. No fim o bloco fica
parado nessa posição, sem colisão ou força de parada; não narrar chegada à base ou equilíbrio final.

| Ação | Comportamento real | Direção e limite |
|---|---|---|
| `forcas` | Primeira ocorrência habilita P vertical, N perpendicular para fora e Fat contra descida se μ>0; acompanham o bloco | P tem 170 unidades, N=170cosθ; Fat=max(95,170·μcosθ·1,6). Atrito ampliado e com piso: não comparar módulos pela seta |
| `decompor` | Primeira ocorrência habilita componentes tracejadas paralela 170sinθ e perpendicular 170cosθ | Pode ocorrer sem `forcas`. Explicar que são projeções de P, não somar P e componentes como forças independentes |
| `deslizar` | Primeira ocorrência governa deslocamento; handler escreve expressão de a em +200 ms | Se a≤0 não se move. A fórmula pode aparecer sem movimento; repetir cria fórmulas sem reiniciar o bloco |

Ao zerar a pelo clamp, o texto ainda escreve a expressão sem max(0,…), seguida da aproximação
zero. Se μ>tanθ, a expressão literal seria negativa: essa igualdade apresentada exige correção
(DIN-03). Não ensinar equilíbrio estático por esse ramo; Fat de repouso não é sempre μN.
No ramo de deslizamento, escolher domínio positivo e narrar o modelo ideal adotado; a validade de
uma leitura quantitativa das setas continua pendente mesmo quando a aceleração está correta.

**Exemplo de orçamento:** θ=30°/μ=0,2 dá a≈3,2026 m/s², rótulo 3,2. VIS≈1936 ms. Com
deslizar em 1800 ms, atinge a posição final por volta de 3736 ms, não um ponto de chegada física.
Preparar forças e decomposição antes do movimento, sem lotar o bloco com cinco setas e legenda.
Ao parar o desenho, as forças permanecem: evitar interpretar a parada prescrita como força resultante
nula. Comparação com outro μ exige distinguir a fórmula e o tempo/escala de tela limitados.

## Contrato, composição, ator e som

Os exemplos são DEMOs existentes e usam o mesmo catálogo Sets. `texts`/`event.text` não substituem
valores, comprimento, μ, rótulos ou geometria aqui. Eventos de primeira ocorrência usam a ordem da
lista, não buscam o menor horário; escrever âncoras/offsets em ordem e não repetir para “reiniciar”.

Conversões `+valor || padrão` não validam domínio: L=0 vira 1, ângulo zero vira 35°/30°; L negativo
pode gerar NaN, μ negativo é aceito no JS. A checagem genérica valida nomes de parâmetros/ações,
sem limites físicos específicos. Planejar L positivo finito, θ pequeno explícito no pêndulo e,
na rampa, 0<θ<90° e μ≥0; esses cuidados editoriais não equivalem a validação tipada entregue.

Spots frente [600,1000,2.25]; focos [1100,420] no pêndulo e [1050,600] na rampa. Manter pivô/arco,
barras/relógio, bloco/forças e legenda legíveis durante todo o movimento, nos dois formatos aceitos
(vertical/wide). Personagem pode localizar/acompanhar a relação; apontar não prova mão puxando cabo
ou empurrando bloco. Conferir o plano/Guide manual, contato, oclusão e gesto no quadro efetivo.

Som é disparado no instante da ação pelo compilador, sem usar atraso de reação do Guide como
atraso de áudio: swish em soltar/decompor, pop em energia/forças, tick em periodo, whoosh em
deslizar; rastro não tem SFX catalogado. Tick não se repete a cada oscilação nem mede o período.
Não atribuir whoosh à chegada do bloco; não há evento próprio de impacto nesses dois cenários.

Preservar os papéis existentes: oscilação, diagrama de forças e escrita de derivação são capacidades
distintas do mesmo acervo. [Relógio/câmera/engrenagens](escala-mecanismos.md) não calculam esse período;
[queda/lançamento](fisica-queda-lancamento.md) têm outros relógios e hipóteses.

| ID | Pendência E2 | Evidência proporcional |
|---|---|---|
| DIN-01 | Domínios, tipos, padrões e precisão | Parâmetros reais, inválidos claros e compatibilidade dos roteiros |
| DIN-02 | Período/amortecimento/energia/rastro/relógio coerentes | Casos calculados, sequência temporal, extremos e seeks em ordens diferentes |
| DIN-03 | Atrito estático/cinético, clamp/fórmula e comprimentos das forças | Estados de repouso/deslizamento e componentes/resultante conferidos |
| DIN-04 | Movimento, primeira ocorrência, repetição e parada prescrita | Fronteiras de eventos, trajetória e estado pós-movimento |
| DIN-05 | Celular/wide, câmera, atuação, KaTeX e áudio | Quadros exportados, voz existente, escuta e integração sem oclusões |
| DIN-06 | Desempenho, cache e reconstrução | Medição proporcional e reuso de resultados válidos |

Fontes primárias consultadas em 2026-11-29: OpenStax [pêndulos](https://openstax.org/books/university-physics-volume-1/pages/15-4-pendulums)
e [atrito](https://openstax.org/books/university-physics-volume-1/pages/6-2-friction), para hipóteses/equações;
não certificam o código local. Fontes efetivas: sets-fisica.js, helpers sets.js, catálogo, contracts.py,
sets.py/sfx.py/Guide e templates vertical/wide. Sem render, pacote novo, download, escuta ou nova produção.
