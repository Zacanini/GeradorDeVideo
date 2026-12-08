---
name: professor
description: Roteirize e dirija vídeos de matemática, física e química no GeradorDeVideo. Use ao criar aulas, explicações ou curiosidades de ciências exatas, para escolher a cena certa (fórmula, gráfico, geometria, simulação física, tabela periódica, átomo, molécula, reação, estados da matéria) e sincronizar cada passo com a fala.
---

# Professor: vídeos de matemática, física e química

Nos canais do Universo Palito, ciências são do **Palito Cientista** (`"channel": "ciencia"`; leia a skill
`universo-palito`). Uma fórmula num vídeo de tecnologia segue a persona do Geek.

O boneco é o professor e participa da explicação. Dirija a interação com a conta, o pêndulo, a bola ou o
circuito conforme o contato implementado no cenário; gesto automático não comprova manipulação.
As cenas de ciências são cenários `set` com `params` (veja `.\studio sets`), em wide e vertical. Tudo segue as
regras da skill `studio-ops` (batidas, `studio sync`, storyboard → prévia → final).

Ao escolher um recurso, consulte `studio repertorio` e sua `fichas_familia` quando disponível.
Para gráficos, balança e física veicular, leia
[mecanismos comparativos](../direcao-audiovisual/references/familias/mecanismos-comparativos.md).
O gráfico calcula funções e aproximações; a balança segue eventos prescritos, a oficina é ilustrativa
e a suspensão A/B usa decaimento qualitativo. Confira o que é calculado antes de narrar uma medição.
Para engrenagens/tempo, consulte [escala e mecanismos](../direcao-audiovisual/references/familias/escala-mecanismos.md):
o par novo tem relação fixa, a fachada industrial é contextual e o relógio não calcula período físico.
Para demonstrações com o personagem, leia [experimento e atuação](../direcao-audiovisual/references/familias/experimento-atuacao.md).
Cor/bolhas do laboratório são ilustrativas; identificar recipiente, mão, gatilho e resultado antes de
atribuir o efeito a uma intervenção. Quantidade do motion não é medida física.
Para fórmula/geometria/quadro, consulte [matemática visual](../direcao-audiovisual/references/familias/matematica-visual.md).
`formula` apresenta passos escritos pelo diretor, `quadro-negro` escreve texto simples e `geometria`
tem três variantes específicas. Confira o comportamento de cada ação e os tempos reais nessa ficha.
Para queda livre e projéteis, consulte [queda e lançamento](../direcao-audiovisual/references/familias/fisica-queda-lancamento.md).
O tempo físico calculado não é a duração da animação; escala de tela e setas também são normalizadas.
Identifique as hipóteses do modelo e planeje ápice/chegada pelo relógio visual da implementação.
Para oscilação, energia e forças, leia [pêndulo e plano inclinado](../direcao-audiovisual/references/familias/fisica-pendulo-rampa.md).
O pêndulo usa aproximação e barras relativas; a seta de atrito da rampa tem ampliação gráfica.
Conferir o que é calculado, a escala e a hipótese antes de narrar conservação, equilíbrio ou uma medição.

## Princípios de uma boa explicação
1. **Uma ideia por cena; um passo por frase.** Cada passo da conta, cada força e cada etapa da reação entra na palavra
   que o nomeia (`at`).
2. **Mostre antes de nomear.** Primeiro o fenômeno (a bola cai, o bloco desliza), depois a fórmula. Fórmula sem
   imagem só no fechamento.
3. **Números concretos nos modelos que os calculam.** Use valores com origem/unidade nos `params` de alcance,
   altura, período, aceleração, corrente e velocidades depois da colisão. Confira a implementação específica;
   rótulos e movimentos ilustrativos não recebem validade física por terem números na tela.
4. **Pergunta → suspense → resposta.** Abra com uma pergunta (boneco `think`) e revele com `surprise`/`cheer`.
5. **Narração escreve por extenso, a tela mostra o símbolo.** A voz lê mal símbolos.
   - Na fala: "x ao quadrado", "nove vírgula oito metros por segundo ao quadrado", "agá dois ó".
   - Na tela: LaTeX nos `passos`, `funcoes`, `equacao`.
6. **Ritmo:** algo novo a cada 2–4 s. Cenas de ciência são densas: 8–14 s com 3–5 ações.

## Qual cena para cada frase
| A frase fala de… | Cena (`set.name`) | Ações típicas | `params` |
|---|---|---|---|
| conta, equação, isolar, simplificar | `formula` | `escrever` (próximo passo), `destacar`/`riscar` (termo `\cl{nome}{...}`), `resultado` | `passos` (LaTeX), `titulo` |
| função, gráfico, crescimento, derivada, integral | `grafico` | `desenhar`, `ponto`, `marcar` (texto = x), `tangente`, `area` | `funcoes`, `x`, `y`, `area`, `titulo` |
| Pitágoras, triângulo, hipotenusa | `geometria` | `construir`, `quadrados`, `somar` | `tipo: pitagoras`, `a`, `b` |
| π, círculo, circunferência, diâmetro | `geometria` | `construir`, `diametro`, `pi` (roda de raio fixo percorre uma circunferência) | `tipo: circulo` |
| soma dos ângulos | `geometria` | `construir`, `angulos` | `tipo: angulos` |
| queda, gravidade, Galileu, vácuo | `queda-livre` | `soltar`, `vetor`, `tempo`, `comparar` (pena × martelo) | `altura`, `g`, `objeto` |
| lançamento, projétil, alcance, chute | `lancamento` | `lancar`, `vetores` (vx, vy), `altura`, `alcance` | `v0`, `angulo`, `g` |
| pêndulo, oscilação, energia | `pendulo` | `soltar`, `energia` (Ep × Ec), `periodo`, `rastro` | `comprimento`, `angulo` |
| forças, Newton, atrito, rampa | `plano-inclinado` | `forcas` (P, N, Fat), `decompor`, `deslizar` | `angulo`, `atrito` |
| choque, momento, conservação | `colisao` | `momento`, `colidir` | `m1`, `m2`, `v1`, `tipo` (elastica/inelastica) |
| onda, som, frequência, amplitude | `ondas` | `onda`, `frequencia`, `amplitude`, `comprimento` (λ) | `amplitude`, `frequencia` |
| corrente, tensão, Ohm, lâmpada | `circuito` | `ligar`, `desligar`, `medir` (I = V/R) | `tensao`, `resistencia` |
| luz, prisma, lente, espelho | `optica` | `raio` + `dispersar`/`focar`/`refletir` | `tipo` |
| elemento, família, tabela | `tabela-periodica` | `destacar` (texto = símbolo), `grupo` (texto = família) | — |
| elétron, camada, íon, fóton | `atomo-bohr` | `camadas`, `saltar`, `ion` | `elemento` (até Z = 36) |
| molécula, ligação | `molecula` | `montar`, `ligacoes`, `rotular`, `girar` | `formula` (H2O, CO2, CH4, O2, N2, H2, NH3, HCl, NaCl, C2H6O, C6H6, O3) |
| reação, combustão, balancear, Lavoisier | `reacao` | `equacao`, `reagir`, `balancear` | `equacao` ("CH4 + 2 O2 -> CO2 + 2 H2O") |
| sólido, líquido, gás, temperatura | `estados` | `aquecer`, `resfriar`, `agitar` | `substancia`, `inicio` |
| cientista, história da descoberta | foto (`shots`), `set` macieira/laboratório/biblioteca | — | — |
| número marcante, unidade | `say big`/`date` ou `stat` | — | — |

Combine: abra com a história (foto ou cenário), passe ao fenômeno (simulação) e feche na fórmula (`formula` com
`resultado`). O boneco reage sozinho às ações; acrescente `guide` só para gestos extras (`think` na pergunta,
`present` com `show` para soltar um número da mão).

## Fórmulas
- LaTeX padrão (KaTeX): `\dfrac{a}{b}`, `\sqrt{x}`, `x^{2}`, `\cdot`, `\Rightarrow`, `\Delta`, `\vec{F}`, `\text{m/s}`.
- Em JSON, a barra invertida é dobrada: `"\\dfrac{8}{2}"`.
- Marque termos para destacar ou riscar: `\cl{nome}{termo}` (ex.: `"2x + \\cl{seis}{6} = 14"`, depois
  `{"do": "destacar", "text": "seis"}`).
- Um passo curto por linha; ~22 caracteres é só referência, pois altura/largura dependem da expressão.
  A rolagem após quatro linhas existe no caminho com eventos `escrever`; sem eles a exibição é automática,
  sem essa rolagem. Confira frações, índices e fórmulas compridas no celular.
- Em passos seguidos, prefira fração em linha (`2h \,/\, g`) a `\dfrac` dentro de `\sqrt`: frações altas encavalam a
  linha de cima com a de baixo. Use `\dfrac` só num passo isolado.
- **`at` em número falado:** o Whisper transcreve números como algarismos ("quarenta e cinco" vira "45", "mil
  novecentos e setenta e um" vira "1971"). Ancore a ação na palavra vizinha ("metros", "segundos", "astronauta"),
  e o `studio sync` avisa se não achar.
- Funções do `grafico` (sem LaTeX): `x^2`, `2*x+1`, `sin(x)`, `cos(x)`, `sqrt(x)`, `exp(x)`, `ln(x)`, `abs(x)`, `pi`;
  multiplicação implícita vale (`2x`).

## Ensaio técnico de cronograma

Exemplo sem voz para conferir o motor, não um roteiro de episódio já sincronizado. Com v0=20,
ângulo=30° e g=10, Tf físico é 2 s e o voo na tela dura 1600 ms: lançamento em 1400, ápice em 2200,
chegada em 3000 ms. Vetores são habilitados antes do voo; anotações de altura/alcance ainda animam
por 400 ms depois de seus gatilhos. Reserve uma janela total de pelo menos 5000 ms para este ensaio.
```json
{"id": "lancamento", "narration": "",
 "visual": {"kind": "set", "set": {"name": "lancamento", "camera": "static", "params": {"v0": 20, "angulo": 30, "g": 10},
   "events": [{"do": "vetores", "offset_ms": 1000}, {"do": "lancar", "offset_ms": 1400},
              {"do": "altura", "offset_ms": 2200}, {"do": "alcance", "offset_ms": 3000}]}}}
```
Para um episódio, escrever a fala e resolver suas marcas reais após `narrate`; estes offsets não
comprovam sincronia com voz. No topo a componente vertical zera enquanto a horizontal permanece;
a bola continua avançando. Uma explicação longa sobre vetores pode exigir dividir a demonstração
ou ampliar/pausar o tempo visual em E2; não ancorar sua aparição depois de terminar o voo.

## Conferência
1. `.\studio sets` lista ações e `params` de todos os cenários.
2. `.\studio sets gallery --names formula,grafico` gera o vídeo de conferência. Use `nome@variante` para ver os
   roteiros de demonstração (ex.: `geometria@circulo`, `optica@lente`).
3. Depois do `narrate`, `.\studio sync <slug>`: cada passo precisa cair na sua frase.
4. Confira valores e unidades na prévia. Distinga cálculo implementado de texto prescrito: o agente verifica
   cada igualdade em `formula`; `resultado` apenas emoldura uma linha. Confira valores e limites do modo geométrico.
