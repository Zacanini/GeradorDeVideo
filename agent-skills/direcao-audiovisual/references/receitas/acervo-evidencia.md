# Receita: acervo como evidência

**Pergunta:** qual detalhe da imagem sustenta a frase? **Estado:** `motion-acervo` implementa seleção
retangular ligada à foto e aproximação; anotações livres ainda exigem adaptação.
Contrato/exemplos em [componentes](../componentes.md). Fontes H2 e S1 em [fontes](../fontes.md).

## Escolha e preparo

Leia [acervo, foco e anotação](../familias/acervo-foco-anotacao.md) para escolher entre imagem existente,
ROI do motion e encenação do detetive. O nome `foto` do detetive não importa fotografia externa.

Use para mostrar um documento, objeto, lugar ou pessoa cuja aparência acrescente evidência. Uma vista
aérea de uma cidade localiza a cena, mas não demonstra alguém abrindo uma porta. A fala que descreve
uma ação exige essa ação no recorte ou uma demonstração separada. Não use o procedimento para fazer uma
foto atual parecer registro de um evento histórico: identifique o papel da imagem.

Antes de montar, inspecione o arquivo, seu assunto e o detalhe pretendido. Anote o retângulo de interesse
em coordenadas da imagem original, o recorte que preserva contexto e a maior ampliação ainda legível.
Uma pessoa com rosto minúsculo não vira retrato identificável apenas por receber uma legenda.

## Construção do plano

1. **Estabelecer:** mostre a imagem com contexto suficiente para reconhecer o sujeito. Planeje inicialmente
   700–1200 ms de reconhecimento, ajustando à fala. A imagem pode estar visível já no primeiro frame.
2. **Selecionar:** na palavra do detalhe, isole uma única região com recorte, contorno ou máscara. O traço
   deve terminar antes da pausa de leitura. Não cubra o próprio detalhe com um título.
3. **Examinar:** aproxime até o detalhe passar a ser o foco. Mantenha um marco reconhecível ou uma miniatura
   de contexto se o recorte perder localização. Deixe a câmera estabilizar durante a informação difícil.
4. **Concluir:** o público deve conseguir responder o que foi demonstrado. Retorne ao contexto apenas se
   a próxima frase precisar dele; caso contrário, corte no estado informativo já alcançado.

No vertical, dimensione o detalhe pelo tamanho em celular, não por uma porcentagem fixa da tela. A foto
pode ocupar a maior parte da área útil; Palito e legenda recebem espaço próprio. No wide, um recorte
lateral pode funcionar, desde que o documento não vire uma miniatura para abrir espaço para enfeites.

## Palito, texto e som

O Investigador pode observar o detalhe e confirmar a pista; o Viajante relaciona data/lugar e documento.
A reação vem depois de o detalhe aparecer. Um gesto lateral pequeno é aceitável quando o documento é
o protagonista daquele plano. Isso não deve virar a encenação de todo o vídeo.

Mostre texto adicional só quando ele identifica algo que a imagem não resolve. Decida se a ênfase
substitui ou acompanha a legenda; não coloque duas mensagens grandes sobre a mesma região. Para som,
use um ruído discreto de papel ou seleção apenas se o movimento o justificar. Sem impacto a cada palavra.

## Ponte com o motor

Hoje `visual.kind: "image"`, `file`, `motion`, `focus` e `shots` permitem escolher foco e cortar na fala.
A primeira foto de `shots` abre a cena; o `at` dessa primeira foto não adia sua entrada. `focus` não é
um zoom com retângulo-alvo arbitrário. `marker-highlight` instalado destaca **texto próprio**, não uma
área de qualquer foto. Marcar um rio sinuoso ou circular um detalhe exigirá outra implementação.

Para adaptar, vincule anotação à transformação da própria imagem. Ao testar, mude a proporção e confira
se o traço ainda aponta para o detalhe. Use coordenadas da mídia, convertidas após crop/escala; coordenadas
soltas da tela tendem a errar quando o reenquadramento muda.

## Exemplo e aceitação

No mapa de época do Acre: estabelecer o documento → selecionar a região relevante → aproximar a legenda
original → voltar ao mapa explicativo, identificando o que é acervo e o que é reconstrução. A geometria
histórica precisa de fonte própria; a técnica de motion não a fornece.

- Com a narração em pausa, um revisor localiza o detalhe sem precisar ler o plano de direção.
- O recorte mostra o elemento citado, sem confundir nome do arquivo com identidade confirmada.
- A anotação acompanha a mídia durante a câmera e desaparece com ela.
- O texto de fonte e a legenda seguem legíveis durante entrada, aproximação e saída.

**Contraprova:** aplicar zoom numa foto genérica e acrescentar o nome do mecanismo não demonstra o mecanismo.
**Custo previsto:** baixo para cortes/transformações; máscaras e anotações dependem de implementação e medição.
