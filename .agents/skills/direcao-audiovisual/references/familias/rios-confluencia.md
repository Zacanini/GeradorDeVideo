# Rios e confluência — escolher pelo que a ação mostra

Ficha E1-01, 2026-11-28. Recursos: `confluencia-rio` e `motion-fluxo`, no mesmo motor Sets.
Auditoria de código, contrato, roteiro real e evidências anteriores delimitadas; **E2 permanece pendente**.
Leia esta ficha para decidir o plano, não como certificado de prontidão visual/técnica.

## Pergunta da fala e escolha

| Pergunta | Recurso candidato | O que permite concluir / limite |
|---|---|---|
| Onde Negro e Solimões se encontram? | Foto real + localização `geo` | Identidade e posição; os dois Sets abaixo são desenhos esquemáticos sem coordenadas |
| O que são as bolinhas barrentas? | `confluencia-rio`, `mode:sedimentos`, `sedimentos` + `fluxo` | Ilustra partículas em suspensão no lado Solimões; não é concentração medida |
| Quais propriedades são diferentes? | `confluencia-rio`, `mode:propriedades` | Revela os nomes; não compara valores nem demonstra por que impediriam homogeneização imediata |
| Como ocorre troca mesmo com cores distintas? | `motion-fluxo`, `avancar` + `trocar` | Marcadores de duas origens atravessam a interface; modelo qualitativo, não sedimentos nem simulação hidrodinâmica |
| Por que a mistura demora / quanto demora? | Os dois são insuficientes isoladamente | Exige explicação e fonte; animação não mede tempo, vazão, densidade ou taxa de mistura |

Não reutilizar a mesma confluência com outro título para toda nova ideia. Localização, aparência real,
sedimentos, propriedades e troca são perguntas diferentes. Manter identidade ao mudar a pergunta.

## Contratos e limites comuns

- Nomes, ações, defaults e spots: `studio repertorio --id set:<nome>` lê `sets/catalog.json`.
  Só `vertical`/`wide`; `map` não aceita `set` por contrato. Não prometer mistura no compositor de mapa.
- Não há escala, coordenadas, margens levantadas nem recorte cartográfico. A linha tracejada é uma
  referência da interface no modelo, não fronteira política ou barreira física.
- Palito: ambos acionam reação `point`; isso não move água nem prova contato da mão com a interface.
  `confluencia-rio` tem spots frente/painel; `motion-fluxo` tem frente. Posicionar sem cobrir água/legenda.
- Câmera estática/automática e movimentos por foco existem no contrato, mas não são ações de rio.
  Não contar zoom ou gesto como demonstração nova. Conferir leitura no tamanho de celular em E2.
- SFX antigos: `sedimentos`/`fluxo` → pop; demais → swish. Novas ações não declaram SFX próprio.
  Som de turbulência não pode ser usado como prova de um mecanismo ausente; escuta ainda pendente.

## Recurso anterior: confluencia-rio

**Entrada:** `params.mode` padrão `sedimentos`; caminhos reconhecidos no JS: `sedimentos`,
`propriedades`, `mistura`. Rótulos NEGRO/SOLIMÕES e geometria são fixos; `event.text` e `set.texts`
não alteram esses rótulos. Outro nome de rio exige adaptação, não texto de evento inventado.
O validador atual confere o nome do parâmetro, mas não restringe seu valor: um modo inválido cai em
comportamento parcial. Registrar correção em E2, não orientar seu uso.

| Ação real | Mudança no desenho | Modo / duração após gatilho | Classificação e limite |
|---|---|---|---|
| `sedimentos` | Opacidade das 22 bolinhas passa de 0,15 a 1 no gatilho | Todos; mudança imediata | Ilustração de sedimentos, não criação do fluxo. Sem evento, já aparecem a 1 desde o início |
| `fluxo` | Revela duas setas que transladam em velocidades diferentes | `sedimentos`/`mistura`; entrada linear 1200 ms | Indica avanço; velocidades gráficas não calibradas. Bolinhas já se movem antes desse evento |
| `fluxo` | Revela cartão “Velocidade” | `propriedades`; 300 ms | Apenas rótulo; as setas estão ocultas nesse modo |
| `temperatura` | Revela cartão “Temperatura” | Só `propriedades`; 300 ms | Contextualiza; não anima calor ou diferença numérica. Sem efeito próprio nos outros modos |
| `densidade` | Revela cartão “Densidade” | Só `propriedades`; 300 ms | Contextualiza; não compara densidades. Sem efeito próprio nos outros modos |
| `misturar` | Atenua traçado da interface, desloca lateralmente bolinhas | Todos; progressão linear 4000 ms | Sugere mistura; preenchimentos continuam separados, não chega a cor homogênea |
| `misturar` | Além do acima, revela traço de redemoinho | Só `mistura`; mesmos 4000 ms | Traço de redemoinho não segue parcelas de duas origens |

As bolinhas anteriores pertencem ao modelo de sedimentos do Solimões, com uma cor e posição inicial
desse lado. Não tratá-las como duas populações de água. No modo propriedades os cartões são grandes,
acumulam-se e cobrem o diagrama; isso pode ser aceitável para uma lista curta, mas não demonstra física.

**Variantes para consulta:** `confluencia-rio@sedimentos`, `@propriedades`, `@mistura`. São exemplos
dos três caminhos existentes, não três animações novas. Consulte cada ID completo no repertório.
Eventos repetidos usam o primeiro gatilho encontrado pelo JS; não planejar ligar/desligar a mesma ação.

## Exemplo novo: motion-fluxo

**Entradas:** `titulo` até 44 caracteres; `particulas` inteiro 8..96 (32); `seed` inteiro
1..100000 (11); `nome_a`/`nome_b` até 20 caracteres. Mesmo seed mantém a disposição dos marcadores.
Representa origem A/B pela cor, não a aparência fotográfica das águas. Fundo azul claro não representa
literalmente a água escura do Negro; explicar a convenção ou usar foto para estabelecer aparência.

| Ação real | Mudança | Tempo / aceitação |
|---|---|---|
| `avancar` | Faz marcadores descerem com relógio comum | Inicia no gatilho; cada ciclo dura cerca de 10526 ms; retorno ao topo é reciclagem gráfica |
| `trocar` | Aumenta deslocamento lateral até marcadores das duas origens cruzarem a referência | 3200 ms de progressão suave; depende da posição/fase de cada marcador, não todos cruzam juntos |

`trocar` também revela um traço de vórtice e reduz parcialmente a opacidade da interface. As cores de
origem dos marcadores permanecem. O mesmo relógio de avanço em A/B não representa a diferença real
de velocidades dos rios. A curva lateral é prescrita, não resolve turbulência, difusão ou conservação.
O retorno periódico ao topo muda a posição lateral e precisa ser examinado como emenda em E2.
Não planejar um ciclo longo como trajetória física ininterrupta de uma gota.

Usar `avancar` antes de `trocar`; para julgar o resultado, reservar pelo menos os 3200 ms da transição
após `trocar` e inspecionar marcadores dos dois lados. Ações repetidas são rejeitadas pelo validador motion.
Não existe evento para desligar/resetar a mistura. Antes de usar só `trocar`, validar o que aparece:
sem avanço o modelo ainda pode mudar lateralmente, sem representar correntes avançando.

## Aplicação ao roteiro existente, sem alterar seu final

Projeto `curiosidades-encontro-aguas`, `plan/script.json`:

- `modelo`: fala explicitamente que bolinhas são sedimentos. Preservar o papel do modelo anterior;
  trocar por marcadores A/B sem mudar a explicação confundiria grandezas.
- `diferencas`: menciona temperatura/densidade/velocidade e mistura. Hoje mostra cartões, depois
  atenua a interface. Tratar como lista contextual; para demonstrar causas, falta uma composição própria
  baseada em dados/fonte. Não inventar medições ou atribuir a mistura só à temperatura.
- `correntes`: fala de avanço e troca por turbulência. `motion-fluxo` é candidato específico melhor
  para representar a troca entre origens; não comprova sozinho a causa ou a taxa real.
- `negro`/`solimoes` e fotos de contexto já existem: aproveitá-las para distinguir água real de modelo.
  Não reabrir o final nem gerar outro episódio automaticamente por esta ficha.

Âncoras de produção: `modelo` usa “bolinhas”/“corrente”; `diferencas` usa “temperatura”/“densidade”/
“velocidade”/“mistura”; `correntes` usa “avançando”/“turbulência”. A ficha não substitui marcas de áudio.
No ensaio antigo/novo já exportado, só `correntes` foi comparada em 6600 ms com voz idêntica.
As folhas amostram 1800/3300/6000 ms e um quadro extra de 6400 ms; não cobrem todos os eventos/modos.

## Decisão de reaproveitamento e lacunas para E2

**Preservar compatibilidade e especializar por função.** Manter o anterior como ilustração de sedimentos
e lista contextual; usar o novo para troca de marcadores de origem. Não apagar nem renomear eventos
dos roteiros existentes. Não criar terceiro cenário de confluência. Uma futura consolidação do desenho
compartilhado só vale se reduzir duplicação preservando essas semânticas e passar regressões.

| ID | Correção/validação antes de certificar E2 | Evidência exigida |
|---|---|---|
| RIO-01 | Restringir `mode` anterior; explicitar combinação ação/modo e erro/fallback compatível | Testes de valores/combinações e de reconstrução dos roteiros existentes |
| RIO-02 | Definir entrada de partículas/avanço, evitar comportamento que contradiga o gatilho narrado | Sondas antes/no/depois dos gatilhos e seek fora de ordem nos dois formatos |
| RIO-03 | Rever `misturar`: não prometer homogeneização por apagar a linha; conferir reciclagem de marcadores no novo | Sequência temporal, emendas de ciclo/cena e quadros de exportação |
| RIO-04 | Palito, alvos, cartões, fonte pequena e legenda no celular/wide | Início/ápice/saída exportados com legendas reais; rever nota/nomes pequenos |
| RIO-05 | Confirmar âncoras reais, som pertinente, custo e cache de uso misto | Marcas, escuta declarada e medição local; preservar renders válidos |

Essa decisão cobre a família, é contribuição parcial a E1-02 e não fecha o bloco transversal.
Outras famílias, módulos, Guide, áudio e blocos vendorizados continuam no controle global.

## Fontes verificadas e o que sustentam

Consulta em 2026-11-28; nenhuma mídia/modelo/pacote baixado.

- [NASA Earth Observatory, Meeting of the Waters (2012)](https://science.nasa.gov/earth/earth-observatory/meeting-of-the-waters-79111/):
  distingue a origem da cor das águas e descreve mistura gradual por redemoinhos. Não calibra nosso modelo.
- [Marinho et al., Geosciences 8(7), 265 (2018)](https://www.mdpi.com/2076-3263/8/7/265),
  DOI 10.3390/geosciences8070265: estudo de campo sobre variação de sedimentos; impede tratar a confluência
  como interface uniforme/fixa. Não autoriza importar valores médios como parâmetros desta animação.
- Fontes locais da capacidade: `sets-brasil-games.js`, `sets-motion.js`, `sets/catalog.json`,
  `src/studio/sets.py`, `src/studio/motion.py`, `src/studio/contracts.py`. Caminhos de desenho são relativos
  a `templates/hyperframes/shared/sets/`. O catálogo define aceitação; o JS determina o efeito observado.
- Evidências preservadas: `.data/auditorias/motion-parte2/fc9fb45f55bea2735775/` e
  `revisao-final-independente.md` na pasta superior. Nova auditoria e hashes em
  `.data/auditorias/integracao-acervo/familias/rios-confluencia.md`.
