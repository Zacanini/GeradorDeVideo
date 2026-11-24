---
name: professor
description: Roteirize e dirija vídeos de matemática, física e química no GeradorDeVideo. Use ao criar aulas, explicações ou curiosidades de ciências exatas, para escolher a cena certa (fórmula, gráfico, geometria, simulação física, tabela periódica, átomo, molécula, reação, estados da matéria) e sincronizar cada passo com a fala.
---

# Professor: vídeos de matemática, física e química

Nos canais do Universo Palito, ciências são do **Palito Cientista** (`"channel": "ciencia"`; leia a skill
`universo-palito`). Uma fórmula num vídeo de tecnologia segue a persona do Geek.

O boneco é o professor e atua dentro da ciência: escreve a conta, solta o pêndulo, lança a bola, liga o circuito.
As cenas de ciências são cenários `set` com `params` (veja `.\studio sets`), em wide e vertical. Tudo segue as
regras da skill `studio-ops` (batidas, `studio sync`, storyboard → prévia → final).

## Princípios de uma boa explicação
1. **Uma ideia por cena; um passo por frase.** Cada passo da conta, cada força e cada etapa da reação entra na palavra
   que o nomeia (`at`).
2. **Mostre antes de nomear.** Primeiro o fenômeno (a bola cai, o bloco desliza), depois a fórmula. Fórmula sem
   imagem só no fechamento.
3. **Números concretos.** Use valores reais nos `params`. Os rótulos saem calculados: alcance, altura, período,
   aceleração, corrente, velocidades depois da colisão.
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
| π, círculo, circunferência, diâmetro | `geometria` | `construir`, `diametro`, `pi` (a roda rola e mede 3,14 d) | `tipo: circulo` |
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
- Um passo por linha, curto (cabe ~22 caracteres de fórmula por linha no vertical). A lousa mostra até 4 linhas e
  depois rola.
- Em passos seguidos, prefira fração em linha (`2h \,/\, g`) a `\dfrac` dentro de `\sqrt`: frações altas encavalam a
  linha de cima com a de baixo. Use `\dfrac` só num passo isolado.
- **`at` em número falado:** o Whisper transcreve números como algarismos ("quarenta e cinco" vira "45", "mil
  novecentos e setenta e um" vira "1971"). Ancore a ação na palavra vizinha ("metros", "segundos", "astronauta"),
  e o `studio sync` avisa se não achar.
- Funções do `grafico` (sem LaTeX): `x^2`, `2*x+1`, `sin(x)`, `cos(x)`, `sqrt(x)`, `exp(x)`, `ln(x)`, `abs(x)`, `pi`;
  multiplicação implícita vale (`2x`).

## Exemplo de cena
```json
{"id": "lancamento", "narration": "Se você chutar a bola a quarenta e cinco graus, ela sobe, para no alto e desce. Na horizontal, a velocidade nunca muda.",
 "visual": {"kind": "set", "set": {"name": "lancamento", "params": {"v0": 20, "angulo": 45},
   "events": [{"do": "lancar", "at": "chutar"}, {"do": "altura", "at": "alto"}, {"do": "vetores", "at": "horizontal"}]}}}
```

## Conferência
1. `.\studio sets` lista ações e `params` de todos os cenários.
2. `.\studio sets gallery --names formula,grafico` gera o vídeo de conferência. Use `nome@variante` para ver os
   roteiros de demonstração (ex.: `geometria@circulo`, `optica@lente`).
3. Depois do `narrate`, `.\studio sync <slug>`: cada passo precisa cair na sua frase.
4. Confira valores e unidades na prévia: as contas são calculadas pelos `params`, então params errados geram rótulos
   errados.
