# Matemática visual — texto, transformação algébrica e figura

Ficha E1-01, 2026-11-29. Recursos existentes: `formula`, `geometria` e `quadro-negro`.
Três cenários, 14 ações e três variantes já registradas: 20 IDs editoriais, sem novo componente.
Fonte da capacidade: contrato/catálogo e JS efetivos. **Toda certificação E2 permanece pendente.**

## Escolha a compreensão que a imagem precisa construir

| A fala precisa… | Candidato | Responsabilidade do diretor |
|---|---|---|
| Escrever uma frase, lei ou hipótese, marcar e apagar | `quadro-negro` | Texto simples, sequência curta e espaço na lousa; fórmula em Unicode não vira LaTeX |
| Resolver uma equação ou expor uma derivação por etapas | `formula` | Escrever e conferir cada igualdade previamente; o motor apresenta os passos, não resolve álgebra |
| Relacionar catetos, hipotenusa e áreas dos quadrados | `geometria`, tipo `pitagoras` | Escolher catetos positivos, explicitar ângulo reto e unidade; números calculados não são medição externa |
| Relacionar circunferência e diâmetro por rolamento | `geometria`, tipo `circulo` | Distinguir distância de uma volta, diâmetro e aproximação de π; raio e percurso são do desenho fixo |
| Juntar os três ângulos de um triângulo numa reta | `geometria`, tipo `angulos` | Acompanhar os três setores coloridos do triângulo fixo até o mesmo vértice |
| Comparar curvas ou investigar inclinação/área | `grafico`, [ficha anterior](mecanismos-comparativos.md) | Outra capacidade do mesmo acervo; esta auditoria não a certifica novamente |

Pergunta → construção visível → relação → conclusão. Uma fórmula pode concluir um fenômeno ou ser o
objeto de uma explicação algébrica. Na álgebra, mostre qual operação foi aplicada aos dois lados e a
igualdade resultante; trocar uma linha por outra não demonstra sozinho equivalência. Em geometria,
localize os lados/ângulos antes de revelar números. Preserve uma associação de cores por grandeza.
Leia os símbolos por extenso na voz e use termos/unidades consistentes na tela. Reserve leitura estável
após a escrita; câmera e brilhos não devem competir com a operação que se pretende compreender.

## Formula: passos prescritos com KaTeX

Entrada: `params.passos` (lista de strings LaTeX) e `params.titulo`. Cada string ocupa uma linha própria.
`texts` não é lido aqui; `event.text` de escrever/resultado não muda a fórmula. Não há solver, verificação
de igualdade, derivação simbólica nem passagem automática de termos de um lado ao outro.

| Ação/caminho | Comportamento observado na fonte | Orientação |
|---|---|---|
| Existe algum `escrever` | Primeiro passo começa automaticamente em início+200 ms; cada evento revela o próximo | Para N passos, planejar N−1 avanços. O primeiro evento não escreve a primeira linha; evento excedente não faz nada |
| Nenhum `escrever` | Todos os passos são agendados a partir de início+400 ms, separados por 900 ms | Esse caminho não rola as linhas. Marcação/resultado antecipados podem visar linha ainda não legível |
| `escrever` | Linha anterior vai a opacidade 0,45 em 300 ms; a partir do quinto passo o grupo sobe 128 unidades em 450 ms, começando 100 ms antes do evento | Conferir frações, índices, linha ativa e rastreio dos termos durante a rolagem. Número de caracteres não garante largura |
| `destacar` | Procura, de trás para frente, a linha mais recente já considerada mostrada com a classe do termo e aplica brilho/escala | `event.text` é o nome do marcador, não o valor do termo; aguardar leitura da linha certa |
| `riscar` | Mesma procura; traço vermelho cresce em 350 ms e termo fica a opacidade 0,45 em mais 300 ms | Risco é anotação visual: não altera a expressão nem efetua cancelamento matemático |
| `resultado` | Restaura a opacidade da última linha considerada mostrada, desenha moldura em 600 ms e solta brilhos | Não calcula nem verifica o resultado. Disparar após a última igualdade estar visível e compreensível |

Marque um termo com `\cl{nome}{termo}` no LaTeX; em JSON escreva `"\\cl{seis}{6}"`.
O helper converte o nome em classe KaTeX. Use identificadores simples com letras ASCII, números,
underscore ou hífen; um nome desconhecido não produz marcação. Se o mesmo nome aparece em várias
linhas, o seletor usa a mais recente já considerada mostrada; não prometer identificação semântica.

O helper usa `renderToString`, `throwOnError:false`, `trust:true`, `strict:"ignore"`, saída HTML.
Erro de LaTeX pode aparecer como texto/erro colorido sem abortar. Sem KaTeX, aparece o código-fonte.
Há KaTeX local nos templates vertical/wide; documentação atual não prova compatibilidade da versão
vendorizada. Conferir a expressão efetiva, seus átomos e o enquadramento com a fonte local.

`writeTex` anima átomos em 300 ms com stagger limitado por 120 ms e 900 ms/número de partes; os
900 ms não são um contrato de término exato. A janela é 860×130 unidades por linha, fonte 82,
espaçamento 128; não há ajuste automático de tamanho. Frações altas e expressões extensas exigem
quadros intermediários e leitura de celular, não uma regra fixa de “22 caracteres”.

**Exemplo editorial:** resolver três x mais seis igual a vinte e um. Conferir antes os passos
`3x + \cl{seis}{6} = 21`, `3x = 21 - 6`, `3x = 15`, `x = 15/3 = 5`.
Primeira linha automática; destacar seis quando a voz o localiza, três avanços nas três operações
seguintes, resultado após ler cinco. A voz explica subtrair seis dos dois lados e dividir ambos por três.
Não animar o termo atravessando o sinal de igualdade se essa ação não foi implementada. Tempos finais
dependem da voz; reservar a revelação de cada linha e uma pausa para acompanhar a mudança.

## Geometria: três modos e ações compatíveis

`params.tipo` seleciona `pitagoras`, `circulo` ou `angulos`; `a`/`b` só alteram Pitágoras.
Usar no roteiro `name:"geometria"` com esses parâmetros. IDs `geometria@...` são atalhos de exemplo
da consulta/galeria, não nomes de cenário para copiar no contrato. `construir` usa o primeiro evento
encontrado, ou início+400 ms se ausente; o desenho dura 1200 ms. Não há régua/compasso ou mão que trace
cada segmento: é revelação do traço. Eventos devem ser ordenados e compatíveis com o modo.
Na consulta, o exemplo genérico `geometria` reutiliza a demonstração existente de Pitágoras, conforme
o tipo padrão do catálogo; abrir `@circulo`/`@angulos` para obter as outras sequências compatíveis.

| Modo/ação | O que efetivamente acontece | Orçamento e limite |
|---|---|---|
| Pitágoras: `construir` | Triângulo retângulo com catetos a/b; c=Math.hypot(a,b), escala comum min(52,300/max(a,b)); marca de 90° e rótulos | Ângulo reto começa a aparecer em +1100 ms, letras em +1200 ms. Não é triângulo arbitrário |
| Pitágoras: `quadrados` | Três quadrados dos lados, com áreas numéricas de a², b² e a²+b²; aparecem escalonados de 450 ms com pop de 500 ms | Terceiro termina a trilha nominal em evento+1400 ms. Áreas arredondadas a duas casas; não há ladrilhos se rearranjando |
| Pitágoras: `somar` | Escreve igualdade numérica a²+b²=c² e c arredondado; brilhos começam em +1000 ms | Soma não transporta os quadrados para formar outro. Conferir precisão/unidades e leitura da fórmula |
| Círculo: `construir` | Desenha círculo de raio fixo 100, centro inicial [700,560] | `a`/`b` não ajustam raio ou diâmetro. Não atribuir a pixels uma unidade física |
| Círculo: `diametro` | Diâmetro azul aparece em 300 ms, rótulo d em +200 ms | Rótulo é ocultado perto de `pi` (ou três segundos depois sem `pi`); não é régua que mede automaticamente |
| Círculo: `pi` | Roda translada 2πr e gira uma volta em 3200 ms; traço registra percurso, marcas 1d/2d/3d aparecem | Fórmula C=πd≈3,14d começa em +3300 ms, ainda precisa terminar a escrita e ser lida. Não cortar em +3200 ms |
| Ângulos: `construir` | Triângulo fixo [700,600]/[1240,600]/[1010,260], com setores calculados e cores fixas | Setores começam a aparecer em +1200 ms. Não há parâmetros para escolher três medidas |
| Ângulos: `angulos` | Setores convergem para [960,735] em três movimentos de 1000 ms escalonados de 350 ms | Último chega em +1700 ms; fórmula α+β+γ=180° começa em +1600 ms. Conferir coexistência e correspondência das cores |

`quadrados`/`angulos` e o percurso `pi` usam a primeira ocorrência encontrada, não uma nova demonstração
por repetição. `somar`, rótulo de `pi` e `diametro` têm handlers próprios; repetir pode sobrepor efeitos.
Não existe reinício ou troca de tipo durante a mesma cena. As ações dos outros modos podem passar na
checagem genérica sem mudar a figura: aceitar o nome de uma ação não prova que o modo a executa.

`a`/`b` são convertidos por `+valor || padrão`: zero/texto inválido podem cair no padrão; negativos não
são barrados ali. `tipo` desconhecido cai no ramo de ângulos. O contrato genérico valida nomes de
parâmetros/ações, sem essas restrições por modo. Usar positivos finitos e tipo explícito; validação
tipada e ações compatíveis são lacuna MAT-01, não capacidade já entregue.

**Exemplo editorial:** numa roda, primeiro localizar d; depois acompanhar uma volta e comparar a linha
percorrida com três diâmetros mais um pequeno restante. Planejar construir → diâmetro → pi, com a
primeira figura e o diâmetro legíveis antes do rolamento. Depois dos 3200 ms de percurso, ainda dar
tempo para a fórmula que começa em +3300 ms e para sua leitura. Não afirmar que o raio foi parametrizado.

## Quadro-negro: escrita simples e encenação de aula

`set.texts` contém linhas iniciais visíveis; não há `params` próprios. As falas/textos dos eventos
usam SVG simples, sem parser KaTeX. O desenho decorativo do globo na mesa não é o globo do plano E5.

- `escrever`: acrescenta `event.text` (ou “...”) na próxima linha; fonte 66, entrelinhas 82, revelação
  por recorte em min(1800,250+70×caracteres) ms. A largura do recorte é limitada; isso não reduz o texto.
- `formula`: escreve `event.text` (ou E=mc²) em amarelo, 900 ms. Se o quadro está vazio, fonte 140 no
  centro e contador passa a quatro; com conteúdo, fonte 96 e posição limitada ao fundo. Não calcula.
- `sublinhar`: cerca o último item e desenha uma seta; primeira trilha 700 ms, segunda começa em
  +600 ms e dura 500 ms. Não seleciona palavra pelo texto do evento nem qualquer linha anterior.
- `apagar`: move apagador por 1100 ms, oculta em +1150 ms, apaga filhos do grupo com fade de 900 ms
  e stagger de 50 ms a partir de +100 ms; zera contador/lista para as próximas entradas. Não remover
  nós ou assumir duração universal de limpeza; medir com a quantidade real de itens.

Não há rolagem nem quebra automática de texto. Reservar frases curtas e limpar/abrir outra cena antes
de lotar. Após fórmula grande, novas linhas podem ficar baixas; verificar leitura e ordem de entrada.
Giz, apagador e reação do Guide são animações do cenário; não comprovar contato pela mão apontando.

## Composição, reuso e aceitação E2

Preservar os três papéis no mesmo motor: lousa de texto para contexto, KaTeX para raciocínio prescrito,
figura para a relação geométrica implementada. Não criar uma segunda lousa para contornar diferenças.
Palito ativo, de preferência ao lado da informação; posição frente [600,1000,2.25] em formula/geometria,
spots quadro/frente/mesa no quadro-negro. Câmera pode aproximar, mas deve manter catetos/diâmetro/setores
e sinais legíveis; legenda fica fora da câmera. Validar nos dois formatos, inclusive durante rolagem.
Sons e reações vêm das ações no catálogo; um sparkle/hit não demonstra que a igualdade foi conferida.

| ID | Pendência | Evidência proporcional |
|---|---|---|
| MAT-01 | Tipos/limites e ações por modo; passos vazios/índices/nome de termo | Contrato real, inválidos claros, compatibilidade dos roteiros existentes |
| MAT-02 | Auto/manual, primeira linha, rolagem, marcações, resultado e apagar | Sequência temporal, seeks em ordens diferentes e fronteiras com eventos repetidos |
| MAT-03 | Precisão geométrica, áreas, sinais/ângulos e correspondências | Casos calculados, quadros de movimento e conclusão; não só ausência de erro JS |
| MAT-04 | KaTeX, recorte/overflow, contraste e personagem | Exportação/celular/wide, escrita intermediária, fórmulas altas, figura inteira e legendas |
| MAT-05 | Voz/âncoras, som, uso misto, custo e cache | Trecho com voz existente, escuta declarada, integração e medição local |

Esta ficha contribui parcialmente a E1-01/02/03. Não certifica E2 nem o restante do acervo.
Fontes primárias consultadas em 2026-11-29: [opções KaTeX](https://katex.org/docs/options.html) e
[funções suportadas](https://katex.org/docs/supported.html), como referência do mecanismo, não prova
da versão local. Fontes efetivas: contracts.py/sets.py/catalog.json, sets-matematica.js, sets-ciencia.js,
helpers sets.js e templates explainer/documentary. Sem pacote novo, render, download ou escuta.
