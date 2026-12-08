# Contrato do plano de direção v1

Arquivo: `projects/<slug>/plan/direction.json`. Modelos: `src/studio/direction.py`.
É um artefato editorial complementar ao roteiro. **Não é uma segunda timeline executável:** a implementação
continua nos contratos existentes, com reconstrução da edição conforme `AGENTS.md`. Campos de direção
não devem ser colados em `script.json` como se fossem aceitos pelo renderer.

## Escopo e tempos

- `schema_version`: 1; `project`: slug igual ao roteiro.
- `scope`: `trecho` ou `completo`; `scene_ids`: cenas cobertas. Completo exige todas e somente as cenas do roteiro.
  Trecho nunca aprova as demais cenas. Os ids devem ser únicos e cada cena declarada deve ter algum plano.
- `timing`: `estimado`. A v1 verifica as âncoras textuais, não carrega nem comprova o alinhamento de áudio.
- `thesis`: compreensão esperada; `visual_rule`: linguagem escolhida e motivo; `continuity`: relação entre planos.
- `shots`: planos em ordem de exibição dentro de cada cena. `start_ms`/`end_ms` são **ms inteiros locais à
  cena do roteiro**, com intervalo `[start_ms, end_ms)`. A cena seguinte reinicia em zero. Não use floats,
  booleanos ou segundos convertidos por aproximação num corte crítico.

Antes da voz, as previsões só organizam a encenação. Depois de narrar, confira `sync`/marcas reais e ajuste
o roteiro, sem conservar estimativas incompatíveis. A v1 não resolve duração real, repetição fonética,
pausas de leitura ou ritmo. Não declare `timing: aligned`: esse modo ainda não existe.

## Plano (`shot`)

| Campo | Decisão exigida |
|---|---|
| `id`, `scene_id`, `recipe` | Identidade estável, cena do roteiro e id do catálogo editorial |
| `start_ms`, `end_ms` | Intervalo previsto local à cena |
| `intent` | Pergunta/compreensão que o plano resolve |
| `subject`, `visual_action` | O que se vê e qual ação muda seu estado |
| `composition` | Foco, referência espacial, proporção e regiões protegidas de legenda/personagem |
| `camera` | Partida, destino e motivo; inclua parada ou corte quando essa for a escolha |
| `guide` | Intenção, alvo, contato/reação; observação quando o documento precisar de protagonismo |
| `audio` | Ação/material/instante/função; silêncio intencional é decisão válida |
| `exit_state` | Estado informativo na saída e quais elementos terminam/persistem |
| `implementation` | `existente`, `adaptar` ou `novo` |
| `implementation_evidence` | Campos/arquivo/cenário específicos; ser instalado no catálogo não basta |
| `limitations` | Lista de lacunas. Obrigatória e não vazia para adaptar/novo |
| `acceptance` | Evidências observáveis que um revisor precisa encontrar |
| `beats` | Ações com intervalos e âncoras da fala |

Em cada batida, `at` pode ser uma palavra ou frase curta **contígua na narração**, ignorando acento/caixa e
pontuação; `occurrence` é 1 por padrão e identifica repetições. Essa seleção não se traduz automaticamente
para o `word_cue` dos templates. Na implementação, prefira uma palavra única no trecho e verifique como o
motor a encontra. `action` descreve o acontecimento e `evidence` descreve o que precisa ficar visível.

Planos preservam a ordem das cenas do roteiro. Batidas ficam contidas no plano e em ordem de início. Sobreposição intencional entre batidas é possível
(mão se move enquanto a roda gira); planos sucessivos da mesma cena não se sobrepõem na v1. Uma transição
com duas cenas simultâneas é descrita em texto e precisa de implementação específica no compositor.

## O que o comando verifica

```powershell
.\studio direcao <slug>
.\studio direcao curiosidades-encontro-aguas --plano agent-skills/direcao-audiovisual/assets/encontro-direcao.json
```

Não altera arquivos, voz, cache ou fila. Exit 0 significa estrutura válida; exit 1 significa erro de
leitura/estrutura/referência. Lacunas de implementação são retornadas separadamente e fazem
`pronto_para_storyboard` falso, mesmo com exit 0. Limitação declarada também bloqueia prontidão quando
o plano diz `implementation: existente`; intervalos descobertos entre planos bloqueiam prontidão até
serem cobertos por um plano (inclusive uma espera intencional). Os relatórios sempre mantêm `aprovacao_visual: nao_realizada`.

`estrutura_ok` não é um linter semântico. Um texto vazio é rejeitado; um texto genérico não vazio pode
passar, e cabe ao revisor rejeitá-lo. O comando também não comprova que `implementation: existente` é
verdade, que os fatos estão corretos ou que a imagem é legível. `pronto_para_storyboard` significa apenas
ausência de erro estrutural e de lacuna **declarada**, sujeito à conferência do implementador/revisor.

## Exemplo positivo e negativo

O exemplo em `assets/encontro-direcao.json` usa narração existente e âncoras reais. Sua estrutura passa;
as lacunas precisam aparecer como trabalho restante. Essa é uma saída correta da parte 1.

Exemplo negativo: âncora `explodiu` quando a fala diz `misturam`; plano 0–3000 ms com batida terminando
em 4000 ms; `scope: completo` cobrindo só uma cena; `recipe: globo-automatico` inexistente. Cada caso
deve ser rejeitado pelo comando. Nenhum deles pede um render para descobrir o problema.
