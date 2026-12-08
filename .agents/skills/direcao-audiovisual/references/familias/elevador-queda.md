# Cabine de elevador em queda — descida, flutuação, teto e parada

Ficha de 2026-11-30. Um cenário novo, `elevador-cabine`, cinco ações, um ID editorial (`set:elevador-cabine`).
Nasceu da lacuna declarada em `projects/ciencia-elevador-queda/plan/direction.json` (sem cabine, sem Palito
flutuando, sem batida no teto; antes só pedra e carrinhos). Fonte efetiva: `sets-elevador.js`, catálogo e
`sets.py` locais. **Modelo ilustrativo e normalizado; E2 pendente.** Não apresentar como medição.

## Escolher pela pergunta da fala

| A ideia da fala | Ação | O que se vê |
|---|---|---|
| A cabine está descendo normalmente | `descer` | Poço rola para cima, LED do andar cai, vibração leve, Palito em pé no chão |
| O cabo arrebenta; “tudo flutua” | `soltar` | Faíscas e toco de cabo desfiado; cabine acelera; Palito, maçã, caneca, maleta e moedas descolam e flutuam |
| Cabine e pessoa caem juntas, na mesma velocidade | `vetor` | Duas setas `v` vermelhas de **mesmo comprimento** (cabine e Palito) e o rótulo de km/h |
| Pular no instante errado | `pular` | Palito se encolhe (200 ms), sobe (550 ms) e bate a cabeça em **pular + 750 ms** (`TOC!`, estrelas, careta) |
| A parada brusca no fundo do poço | `parada` | Laje e molas chegam à cabine; tremor, clarão, `IMPACTO`, rótulo `0 km/h`; objetos caem; Palito achatado com estrelas |

Os estados são funções do tempo (nada acumulado): `descer` → `soltar` → `pular` → `parada`, cada um no máximo
uma vez e nessa ordem; `vetor` depois de `soltar`. Sem `descer`, a cena já abre descendo; sem `parada`, não
há fundo de poço. Legenda fixa no topo mostra o estado (CABINE DESCENDO, QUEDA LIVRE, PULO CEDO DEMAIS,
PARADA BRUSCA; trocáveis por `params`: `rotulo_descer`, `rotulo_queda`, `rotulo_pulo`, `rotulo_parada`).

## Campos do `script.json`

```json
{"visual": {"kind": "set", "set": {"name": "elevador-cabine", "camera": "static",
  "params": {"velocidade": 87, "rotulo_impacto": "IMPACTO"},
  "events": [{"do": "descer", "at": "desce"}, {"do": "soltar", "at": "arrebentou"},
             {"do": "vetor", "at": "velocidade"}, {"do": "pular", "at": "pulei"}, {"do": "parada", "at": "parada"}]}}}
```

- `velocidade` (1 a 400, km/h): só o número mostrado no auge; a escala visual é normalizada (cruzeiro = 18 % do
  auge, o auge é atingido ~2,4 s depois de `soltar`). Não deriva de altura nem de `g`.
- `rotulo_impacto`: 1 a 12 caracteres. Use `camera: static` (zoom automático desalinharia o fundo do poço).
- Folgas mínimas validadas: `descer`→`soltar` 0,8 s; `soltar`→`pular` 1,0 s; `pular`→`parada` 1,6 s. Tempos em
  `offset_ms` inteiros ou `at` (âncora na fala).

## Limites a declarar na direção

- **O apresentador do roteiro fica fora de quadro** (spot `frente` em y=1800) e o Palito é desenhado pela
  própria cena, sem acessórios do canal (jaleco, óculos). Não escreva `guide` nem `say` com gesto de apontar
  nesta cena; `say` em texto grande continua válido, mas não cubra a cabine.
- Não há som de impacto no teto: o som de `pular` é um swish; `parada` toca `hit`. Contato no teto e
  tonteira sem áudio próprio (como FIS-04).
- Física qualitativa: queda livre sem arrasto, velocidade proporcional ao tempo até um teto visual. O
  tamanho da seta não é m/s. A flutuação mostra ausência de contato com o piso, não gravidade zero real.
- Só um objeto de cada tipo (maçã, caneca, maleta, três moedas); sem colisão entre eles e o Palito.
- O verbo “sobreviver” fica por conta da fala e do acervo: a cena mostra Palito achatado, não um desfecho
  médico. Para o caso real (Betty Lou Oliver, amortecimento) use fotos, não esta cena.
- Zonas seguras 9:16: legenda e rótulo de km/h ficam no topo (mundo y 40–190); `IMPACTO` e `TOC!` ficam dentro
  da cabine. Conferir contra a legenda do vídeo antes de aprovar.

| ID | Pendência E2 | Evidência proporcional |
|---|---|---|
| ELV-01 | Legibilidade em celular durante a queda e a parada (rótulos sobre clarão) | Quadros de cada estado e do clarão |
| ELV-02 | Som do contato no teto e da parada sincronizado com a voz | Marcas de áudio e escuta |
| ELV-03 | Custo local (poço, faixas e riscos por quadro) e cache | Medição proporcional |
| ELV-04 | Uso integrado com legenda, `say` e transição para o plano seguinte | Prévia do episódio |
