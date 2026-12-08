# Evolução audiovisual — plano de recuperação e continuidade

> **REPLANEJADO (2026-12-07, Claude Opus 5.5 — Claude Code):** por decisão do usuário, a auditoria item por item
> das etapas 1/2 abaixo foi descontinuada por custo. Objetivos e decisões de direção (globo/atlas, receitas,
> referências) continuam valendo; o método de fechamento por matriz não. Ordem atual: etapa 5 (mapa novo, com
> estilo de vídeos de referência) → etapa 3 → etapa 1 enxuta. Ver `AGENTS.md` e o topo do `CHECKPOINT.md`.

Objetivo estável: `evolucao-audiovisual-2026-11`. Este é o mesmo trabalho iniciado com a pesquisa
`pesquisa-motion-design-gerador-videos.md`, não um projeto novo nem substituição do plano aprovado.
Data desta consolidação: 2026-11-28.

## Objetivo original e decisões preservadas

Melhorar a clareza, variedade e qualidade audiovisual dos vídeos do Universo Palito, aproveitando
o sistema existente e corrigindo a simplicidade/repetição apontada nos últimos 15 vídeos.

- HyperFrames/GSAP e o motor existente continuam sendo a base. Antes de criar recursos, comparar o acervo.
- Um agente principal usa skills por função; um agente independente revisa escopo e evidências.
  Não criar equipe permanente de agentes ou integrações pagas para cumprir esse desenho.
- As skills devem ensinar decisões profissionais, com fontes primárias atuais, exemplos e limitações.
- Preservar as personas, o protagonismo do Palito, originais e finais anteriores. Sem novo lote/publicação
  por este plano. Recursos/downloads continuam sujeitos ao AGENTS.
- Globo nas apresentações e atlas detalhado nas explicações. Rios e fronteiras devem ser representados
  com geometria apropriada quando forem assunto. Globo opção 3: movimentos reutilizáveis, movimentos
  novos quando agregarem informação e cache. Modelo pronto pode ser reaproveitado após avaliação local.
- Huashu/Shotcraft: direção, receitas, câmera e som; HyperFrames/GSAP: execução; Anidoodle/Motionsmith:
  acabamento/ilustração/tipografia e técnicas pertinentes; iArt: consulta pontual; Extreme Motion Design
  e Motion Film: critérios de direção/revisão. Usar referências não equivale a instalar seus motores.

## Estado real de partida

As etapas 1 e 2 estão **reabertas**. Foram entregues seis aplicações com testes/demonstrações, uma skill
de direção e uma consulta inicial ao acervo compartilhado. Essas entregas são aproveitadas, mas não
comprovam a cobertura do sistema inteiro. Há um motor/catálogo Sets, não dois renderizadores.

Evidências preservadas, com escopo restrito:

- [Direção e receitas](agent-skills/direcao-audiovisual/SKILL.md).
- [Seis demonstrações](.data/auditorias/motion-parte2/ENTREGA.md).
- [Diagnóstico da integração](.data/auditorias/integracao-acervo/diagnostico.md) e
  [revisão independente inicial](.data/auditorias/integracao-acervo/revisao-independente.md).
- `studio repertorio` usa o catálogo existente; relações editoriais ainda são candidatas preliminares.
  A montagem dos cenários nos templates não é auditoria visual das ações.

O estado detalhado fica em [EVOLUCAO_AUDIOVISUAL.json](EVOLUCAO_AUDIOVISUAL.json). O comando
`studio evolucao status` confronta essa cobertura com as fontes reais e mostra o próximo bloco.
O Markdown define escopo/critérios; o JSON registra estado/evidências; CHECKPOINT aponta a retomada.

## Escopo que não pode desaparecer

1. Todos os cenários e pares cenário/ação registrados, anteriores e novos, incluindo variantes.
2. Todos os tipos de visual do contrato: mapas, imagens, gráficos, comparação, textos e demais módulos.
3. Apresentador e suas ações; canais de voz/trilha/SFX e sincronismo.
4. Todos os blocos HTML vendorizados: identificar os integrados, adaptáveis e apenas disponíveis.
   Um bloco não integrado não pode ser oferecido ao diretor como recurso pronto.
5. Os seis novos devem ser confrontados com os anteriores: manter, estender, reutilizar ou consolidar
   conforme a necessidade comprovada. Preservar compatibilidade/reconstrução dos roteiros existentes.

O inventário inicial conhecido é 63 cenários/217 ações e 41 arquivos HTML de blocos/exemplos;
o controle usa IDs reais, não esses números fixos como prova de qualidade. Ações do Guide, sons e tipos
de visual são enumerados das próprias fontes. Mudança no acervo aparece como diferença de cobertura.
As variantes já exemplificadas em `sets.DEMO` têm IDs próprios. Outras variantes descobertas na auditoria
devem ser acrescentadas com a origem e o impacto registrados, sem apagar estados ou reiniciar o trabalho.

Primeiro bloco auditado, 2026-11-28: [rios/confluência](.data/auditorias/integracao-acervo/familias/rios-confluencia.md).
Seus três modos anteriores foram explicitados como exemplos/IDs de variante: o controle passa de 381
para 384 itens, mantendo 63 cenários e 217 ações. A ficha editorial cobre 12 IDs; E2 desses recursos
continua pendente. O usuário validou a orientação e autorizou continuar para mecanismos comparativos.

Segunda família: [mecanismos comparativos](.data/auditorias/integracao-acervo/familias/mecanismos-comparativos.md),
quatro cenários/14 ações (18 IDs), sem acrescentar variantes ou reduzir o denominador. A orientação
distingue oficina ilustrativa, balança prescrita, gráfico calculado e suspensão A/B qualitativa; skills
Direção, Professor e Revisão Visual consultam a mesma ficha. E2 mantém lacunas CMP-01..06 explícitas.
Revisão independente `planejamento_apto` nos 18 IDs; acumulado 30/384 cobertos editorialmente, 354 E1 e 384 E2
pendentes nesse ponto. Usuário validou esta segunda ficha com “sim, prosseguir”. Blocos globais continuam abertos.

Terceira família: [escala e mecanismos](.data/auditorias/integracao-acervo/familias/escala-mecanismos.md),
três cenários/nove ações (12 IDs), sem novos recursos/variantes. Reaproveita câmera comum e distingue
atividade industrial, encenação temporal e relação fixa de engrenagens. O relatório de direção expõe
os movimentos de câmera escritos no roteiro. ESC-01..05 mantêm as lacunas E2; a cobertura só é registrada
após parecer independente. Parecer concluído `planejamento_apto`; 12 IDs registrados em 2026-11-29,
acumulado editorial 42/384, com 342 E1 e 384 E2 pendentes. Parada para validar esta terceira ficha;
Usuário validou escala e pediu intercalar um marcador Rejeitado na Galeria Palito: alteração concluída,
com caixa reversível, selo e filtro, antes da continuidade. Nenhum bloco global foi concluído.

Quarta família: [acervo, foco e anotação](.data/auditorias/integracao-acervo/familias/acervo-foco-anotacao.md).
Dois cenários/seis ações e o tipo image existente: nove IDs editoriais. Consulta e relatório de direção
agora incluem imagem comum junto de Sets; distinguem foto real, ROI e investigação ilustrada.
Parecer `planejamento_apto`; acumulado 51/384 nesse ponto. Usuário validou a quarta ficha e autorizou
experimento/atuação. ACR-01..05 preservam as lacunas técnicas; E1/E2 globais continuam abertos.

Quinta família: [experimento e atuação](.data/auditorias/integracao-acervo/familias/experimento-atuacao.md),
três cenários/14 ações, reach e dois modos das rotinas explicitados: 20 IDs editoriais. As duas variantes
anteriores acrescentadas elevam o controle de 384 a 386 itens, sem novas animações. Comparar contexto/efeito,
figurante do cenário, pega específica e alvo/limite do Guide. Parecer `planejamento_apto` nos 20 IDs;
acumulado 71/386, com 315 E1 e 386 E2 pendentes nesse ponto. EXP-01..05 mantêm lacunas E2. Usuário validou
esta quinta ficha e autorizou continuidade/transições, pedindo a lista de tudo que falta. As famílias
iniciais não substituem o restante da matriz: todos os demais IDs continuam obrigatórios para fechar E1/E2.

Sexta família: [continuidade e transições](.data/auditorias/integracao-acervo/familias/continuidade-transicoes.md).
Compara passagens existentes com motion-transicao (cenário/ação) e três HTML locais, cinco IDs editoriais.
Os blocos são referências para adaptação, separados dos candidatos executáveis na consulta; nenhum
renderer novo ou integração de CDN. TRA-01..05 preservam as pendências E2. A revisão e o estado verificado
ficam junto da auditoria; após esta parada, matemática visual (formula/geometria e suas variantes).
Parecer independente `planejamento_apto` nos cinco IDs; acumulado 76/386 E1, com 310 E1 e 386 E2
pendentes. Usuário validou esta sexta ficha; próximo bloco autorizado: matemática visual. Etapas globais continuam reabertas.
O balanço detalhado e os IDs restantes ficam em
[pendências da evolução](.data/auditorias/integracao-acervo/pendencias-evolucao.md).

Bloco seguinte E1-01: [matemática visual](.data/auditorias/integracao-acervo/familias/matematica-visual.md).
Inclui formula/geometria, suas três variantes anteriores e quadro-negro relacionado para confrontar
texto simples, passos KaTeX prescritos e medidas geométricas calculadas. São três cenários/14 ações e
três variantes, 20 IDs já existentes. Consulta e skills compartilham a ficha; exemplo padrão de geometria
reaproveita o DEMO do tipo padrão em vez de reunir ações de três modos. MAT-01..05 mantêm lacunas E2.
Parecer independente `planejamento_apto` nos 20 IDs; acumulado editorial 96/386, com 290 E1 e 386 E2
pendentes nesse ponto. Usuário validou matemática visual e autorizou queda/lancamento. Cobertura e critérios
globais continuam abertos; testes de integração não aprovam a imagem/áudio ainda não inspecionados.

Oitava família E1-01: [queda e lançamento](.data/auditorias/integracao-acervo/familias/fisica-queda-lancamento.md),
dois cenários/oito ações, dez IDs existentes. Orientação distingue tempos físicos/de tela, normalização
de trajetórias/vetores, hipóteses, parâmetros, soltura/ápice/chegada, atuação e SFX. Exemplo antigo da
Professor corrigido para ensaio técnico sem voz; FIS-01..06 mantêm as lacunas técnicas explícitas.
Parecer final independente `planejamento_apto` nos dez IDs, acumulado 106/386 E1; 280 E1 e 386 E2
pendentes nesse ponto. Usuário validou queda/lancamento e autorizou pêndulo/plano inclinado.
Nenhuma etapa global fechada.

Nona família E1-01: [pêndulo e plano inclinado](.data/auditorias/integracao-acervo/familias/fisica-pendulo-rampa.md),
dois cenários/sete ações, nove IDs existentes. Compara oscilação aproximada, energia relativa, período
físico/visual, projeções do peso e atrito ampliado; DIN-01..06 explicitam as lacunas E2. Skills e consulta
usam a mesma referência, sem alteração do renderer ou novo inventário.

## Etapa 1 — direção aplicada ao acervo inteiro

Entregas, nesta ordem:

- **E1-01 — fichas por família e ação.** Começar pelos rios/confluência e mecanismos comparativos,
  mantendo o restante explicitamente pendente na matriz. Classificar o que demonstra, contextualiza,
  revela ou decora; explicar quando usar, variantes, entradas, participação real do Palito e limitações.
  Cada ficha deve apontar ações reais e exemplos específicos, aproveitando a documentação já existente.
- **E1-02 — decisões de reaproveitamento.** Confrontar cada componente novo com alternativas existentes.
  Casos iniciais: fluxo/confluência; suspensão/oficina/balança/gráfico; engrenagens/fábrica/câmera;
  acervo/imagem/foco/anotação; experimento/laboratório/rotinas/Guide; continuidade/transições existentes.
  A decisão tem justificativa e fonte, não preferência pelo recurso mais novo.
- **E1-03 — skills e escolha integrada.** Vincular direção, professor, revisão visual e demais funções
  pertinentes ao mesmo repertório. Demonstrar seleção em pautas ainda não usadas nos exemplos, com
  candidatos antigos e novos e motivo da escolha. Leitura seletiva de fichas para economizar contexto.

Fecha somente com cobertura de todos os IDs da etapa, fichas/decisões verificadas e revisão independente
que confronte a matriz inteira e registre lacunas. Uma associação de nomes às seis receitas não fecha E1.

## Etapa 2 — integração e comprovação técnica

- **E2-01 — contratos e comportamento.** Conferir parâmetros/variantes, ações, limites de formato,
  âncoras reais da fala, tempos inteiros e compatibilidade dos caminhos de produção. Corrigir problemas
  encontrados sem criar outro catálogo ou duplicar funções que possam ser reutilizadas.
- **E2-02 — tempo e quadro.** Testar seek em ordens diferentes, início/contato/ápice/saída, fronteiras
  entre ações/cenas, legendas e Palito. Usar testes de comportamento pertinentes e quadros do arquivo
  exportado, legíveis no celular e no wide. Não confundir ausência de exceção com movimento correto.
- **E2-03 — som, custo e cache.** Conferir marcas de áudio e escuta quando houver julgamento sonoro;
  medir render local e cache sem reprocessar entradas válidas. Declarar cobertura da medição/escuta.
- **E2-04 — uso conjunto.** Validar casos reais que misturem recursos anteriores e novos, cobrindo
  os módulos de produção, com voz existente quando possível. Rever adequação, repetição e legibilidade.

Fecha somente com evidências técnicas/visuais/sonoras proporcionais a cada capacidade declarada e
revisão independente do conjunto. Blocos apenas vendorizados podem ficar fora de produção mediante
decisão documentada/revisada; isso não permite esconder recursos executáveis ainda não auditados.

## Etapas 3, 4 e 5 — ordem original mantida

| Etapa | Entrega | Critério de saída |
|---|---|---|
| 3 — ilustração/acabamento, E3-01 | Padrão visual compartilhado e revisão de todo o acervo, usando as referências Anidoodle/Motionsmith pertinentes | Galeria/casos de uso mostram composição, objetos, texturas, tipografia e atuação consistentes; custo medido; preservar o que já está bom |
| 4 — comparação editorial, E4-01 | Mesmo trecho antes/depois, com a mesma voz e condições comparáveis; ampliar casos conforme lacunas dos canais/módulos | Revisor avalia mudança observável na explicação, variedade e leitura; testes técnicos não viram aprovação estética do usuário |
| 5 — atlas/globo, E5-01 | Globo introdutório e atlas explicativo com rios/fronteiras; movimentos reutilizáveis e cache | Geometria/fontes, localização, sincronismo e passagem globo→atlas verificados; mistura de módulos realmente suportada pelo compositor |

E3 aguarda o fechamento comprovado de E1/E2. E4 não é substituída pela amostra técnica de 6,6 s já
entregue. E5 continua prevista; nenhum modelo NASA foi adquirido/testado nesta recuperação.

## Como continuar sem reiniciar ou mudar o objetivo

No início de cada retomada: ler AGENTS, MEMORY, o início do CHECKPOINT, este plano e
`studio evolucao status`. Confirmar o objetivo acima, o próximo ID e a última evidência. Uma pergunta
ou correção do usuário orienta o mesmo trabalho, salvo cancelamento/substituição explícitos.

Ao terminar cada bloco, atualizar o registro com **IDs cobertos, resultado, evidência, limitações e
revisão**. Informar ao usuário o que mudou, o que permanece pendente e qual é o próximo bloco.
Alterações do plano precisam indicar motivo/impacto e preservar decisões anteriores ainda válidas.

Antes de declarar o conjunto E1/E2 recuperado: executar `studio evolucao status --verificar-fechamento` e obter
revisão independente que confira tanto o escopo total quanto as provas. O controle recusa itens
ausentes, fechamento sem evidência/revisão e avanço de etapa incompatível com as dependências.
Ele verifica estrutura e rastreio; a qualidade do conteúdo continua exigindo revisão profissional.

Os blocos E1-01..E5-01 também têm registros de prova/revisão: preencher linhas de recursos não substitui
decisões de reaproveitamento, escolha em casos novos, escuta, medições e uso integrado. Cada prova informa
`path`, `tipo` e os IDs em `cobre`; cada registro exige `revisao`. Para E1, tipos de ficha/decisão/fonte;
para E2, teste e quadros exportados/sequência, ou escuta quando o recurso é sonoro. Os tipos obrigatórios
dos entregáveis transversais estão em `src/studio/evolucao.py:BLOCKS`. E4 depende de E3, e E5 de E4.
Se o código/acervo mudar, registrar a revisão da baseline e revalidar o impacto; não substituir provas
antigas por uma alegação de que continuam valendo. Arquivos ausentes no lock são detectados como ausência.

Não pedir ao usuário que reescreva o histórico, não transformar exemplos em cobertura global e não
marcar uma pendência como resolvida somente para avançar. Nenhuma promessa de memória substitui esse registro.
