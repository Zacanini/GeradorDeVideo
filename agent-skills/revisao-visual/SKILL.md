---
name: revisao-visual
description: Revise a correspondência entre fala e imagem em vídeos do GeradorDeVideo. Use na lapidação ou antes de entregar uma prévia para detectar B-roll fora de contexto, repetição de assunto ou ausência de ação nos mapas.
---

# Revisão visual de vídeos

Ao revisar contas, figuras ou lousas, consulte [matemática visual](../direcao-audiovisual/references/familias/matematica-visual.md):
confronte cada igualdade com a fala, o modo geométrico com suas ações e a legibilidade durante escrita/rolagem.
Resultado emoldurado não comprova cálculo; gesto automático não comprova giz em contato com a mão.
Para queda/projéteis, use [queda e lançamento](../direcao-audiovisual/references/familias/fisica-queda-lancamento.md):
confira tempo físico versus visual, chegada/ápice, persistência das setas e sons de contato no instante real.
Para pêndulo ou rampa, use [pêndulo e plano inclinado](../direcao-audiovisual/references/familias/fisica-pendulo-rampa.md):
confira relógio, amortecimento versus energia, proporções das setas e o estado após parar o bloco.

Compare o que o espectador vê com a ideia que ele ouve. Em vídeo do zero, confira também a persona do canal com a
lista "Conferência da persona" da skill `universo-palito`: acessórios do boneco, tom, humor e bordão.
Pessoa citada pelo nome sem o rosto na tela é falha: mostre um retrato na fala do nome.
No vertical, olhe também o fechamento (o último segundo): a frase final grande, o cartão de chamada e o boneco não
podem se cobrir. Comece SEMPRE pelo `studio revisar <slug>` (relatório curto + `previews/revisao.png`) e siga o orçamento de tokens da
skill `qualidade-palito`; só abra mais quadros onde o relatório ou a folha apontarem dúvida. Use a capacidade visual do agente para abrir imagens e quadros do projeto. O `studio sync` fornece os tempos e os alertas estruturais. Use o relatório como índice para localizar as batidas.

## Inspecione as batidas

1. Use `plan/sync.md` para localizar frase e intervalo. Consulte `plan/script.json` para identificar a mídia, o recorte e o que deve aparecer na batida. Se ainda não houver narração, use o roteiro e os tempos estimados do storyboard.
2. Abra `previews/storyboard.png` para localizar as cenas e inspecione a mídia ou o quadro em tamanho legível nos pontos que exigem confirmação. Em cenas com mais de uma ideia, veja os quadros de cada batida, inclusive antes e depois da troca. Com uma prévia disponível, confira nela os recortes, as sobreposições e os movimentos que o storyboard estático não mostra. Use os quadros de conferência existentes ou extraia o trecho necessário com o FFmpeg do Docker.
3. Descreva o conteúdo visível e compare com o sujeito, a ação e o contexto da frase. Veja se a imagem é de fato do assunto ou se funciona como ilustração identificável pelo espectador. Consulte os créditos e as fontes do roteiro quando a identidade, o lugar ou a época não puderem ser confirmados pelo quadro.
4. Em mapas de deslocamento, compare quadros de partida, percurso e chegada. Confira sentido, rótulos, legibilidade e se navio, tropas, cavalaria ou outro elemento visível fazem a ação narrada. Nas fotos, conte o assunto que o recorte realmente mostra. Ampliações da mesma imagem só acrescentam informação se revelarem um detalhe pertinente à fala.

Compare também batidas vizinhas. Quando dois arquivos usam praticamente a mesma silhueta e composição, confira se o segundo mostra algo novo. Marque onde uma foto real de lugar, objeto ou documento acrescenta contexto. Diferencie visualmente foto atual, documento, réplica e reconstituição quando isso importar à fala.

Revise texto e símbolos em movimento no início, no meio e no fim do efeito. Na biblioteca, abra um quadro em que as letras cruzam a janela clara. Verifique texto e contorno contra o fundo claro e a parede escura, no tamanho de celular. Use esse mesmo critério para números, fórmulas e objetos exibidos pelo boneco.

## Registre e corrija

Em passagens, consulte [continuidade e transições](../direcao-audiovisual/references/familias/continuidade-transicoes.md).
Confira começo/fim, legenda e identidade do objeto; o brilho/blur da passagem não explica por si a nova ideia.
Não aprovar um bloco disponível no disco como se já aparecesse na produção normal.

Em alcance/manipulação, consulte [experimento e atuação](../direcao-audiovisual/references/familias/experimento-atuacao.md).
Verifique se braço e objeto pertencem ao mesmo personagem, se a mão chega e se a consequência começa
no contato. Reação de apontar, brilho no frasco ou rótulo de etapa não comprova manipulação.

Em acervo/anotação, consulte [a ficha compartilhada](../direcao-audiovisual/references/familias/acervo-foco-anotacao.md).
Compare rótulo fixo na tela com ROI que acompanha a foto. Lupa do detetive amplia seu próprio desenho,
sem ampliar fotografia; carimbo não é verificação do fato. Confira o crédito correto a cada troca de imagem.

Em comparações com oficina, balança, gráfico ou suspensão A/B, consulte a
[ficha de mecanismos comparativos](../direcao-audiovisual/references/familias/mecanismos-comparativos.md).
Confira a mesma escala/relógio e a mudança no objeto. A balança deve ser lida como encenação, a oficina
não calcula dois carros e `mode` nela não muda o desenho; curva, área e tangente têm limites numéricos.
Registre quando a fala promete mais do que a ação implementada mostra.
Em fábrica, relógio e aproximações de engrenagens, use
[escala e mecanismos](../direcao-audiovisual/references/familias/escala-mecanismos.md).
Verifique se o detalhe narrado existe antes do zoom; parar ponteiros não para pêndulo/contador, e
engrenagens na fachada não demonstram qualquer mecanismo nomeado pela fala.

Registre em `plan/revisao-visual.md` a versão inspecionada, a cobertura da revisão e os trechos que pedem ação. Para cada problema, anote cena, tempo, frase ou ideia, o que aparece e a correção. Distinga **incompatível** de **não confirmado**. Se o agente não conseguir abrir a mídia, marque a batida como não verificada e indique o quadro que falta. Nome de arquivo ou descrição de metadados não confirmam o conteúdo visível.

Quando a tarefa inclui lapidação, corrija no plano, reaproveite a mídia autorizada e reveja as batidas alteradas antes de entregar. Siga `AGENTS.md` para alterações, rede e renders. Quando a prévia já foi aprovada, registre novos achados e leve mudanças editoriais ao usuário antes de aplicá-las à versão aprovada.

Exemplo. A urna de Marajó sustenta a frase sobre cerâmica. Se o mesmo quadro continuar durante a fala sobre plantar e pescar, dê a essas ações uma ilustração própria e reserve a urna para a batida sobre a cerâmica.

## Armadilhas já vistas nos vídeos do Universo Palito (2026-11-24)
- **Cenário de outra cultura não serve.** Um castelo medieval europeu para o palácio de um sultão em Zanzibar engana o
  espectador. Prefira foto do lugar, um cenário neutro (campo de batalha, mapa) ou só texto.
- **O cenário não pode afirmar o que a fala não diz.** "Água a 40 °C" com o rótulo "GASOSO" está errado. Confira os
  rótulos automáticos dos cenários de ciência (estado, contas, unidades).
- **Texto padrão de cenário escapa.** A placa da pirâmide mostrava "3.000 a.C.", que era texto de demonstração. Dê
  `text` às ações que exibem texto.
- **Gesto com símbolo cobre legenda e título.** Os gestos `shrug` (?), `think` (???) e `surprise` (!) soltam um símbolo
  acima da cabeça. Perto de foto ou legenda, use `point` ou `wave`.
- **Cena de foto fala devagar.** Com o Pensador, uma foto aguenta uma frase só. Divida a cena ou dê `say` à segunda
  frase.

