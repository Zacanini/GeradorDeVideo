# Método de direção: decisões que mudam a imagem

## Brief de um trecho

Registre o que o público já sabe, o que passará a entender e qual imagem permitirá perceber essa mudança.
Defina uma regra visual para o episódio, por exemplo: "acervo ocupa a atenção no contexto; cartoon mostra
o mecanismo; a cor da corrente permanece igual nos dois". Isso decide o tratamento de cada entrada.
O formato e a persona oficiais são entradas, não escolhas a refazer.

Para um vídeo novo, siga `universo-palito` e `engajamento-shorts`: promessa, demonstração e pergunta final
precisam tratar da mesma ideia. Para um trecho técnico de desenvolvimento, mantenha a narração existente
para não atribuir ao motion ganhos que vieram de um roteiro novo.

## Da frase ao plano

Use esta cadeia na nota de trabalho:

`fala → pergunta do espectador → sujeito/verbo → mudança observável → receita → enquadramento → aceitação`

Exemplo: "turbulência vai trocando água" → como cruza? → duas correntes trocam pequenas porções → trajetórias
atravessam a interface e continuam identificáveis → mecanismo causal → aproximação na região de contato →
revisor acompanha um marcador cruzando sem confundir deslocamento da água com movimento da câmera.

Contraprova: retire os textos. A ação ainda comunica parte da relação? Se só restaram duas formas iguais,
a solução era uma lista animada. Textos podem ser o sujeito de uma frase/citação; nesse caso o teste é
seu conteúdo e hierarquia, e não exigir uma simulação onde ela não cabe.

## Composição e câmera

Nomeie o foco principal e a região que permite lê-lo. Antes de aproximar, mostre um marco reconhecível;
durante a aproximação, conserve esse marco ou faça um corte de correspondência; ao chegar, pare o suficiente
para a ação ser lida. O movimento deve ter destino e motivo. Adicionar oscilação ao quadro inteiro não
substitui a troca de informação.

O mesmo cenário pode sustentar vários planos quando cada um mostra uma etapa, escala ou evidência diferente.
Se três planos repetem sujeito no centro, mesma escala e mesmo gesto, examine se a terceira entrada traz
algo além de outro título. Não imponha contagens de layouts como prova de variedade.

No vertical, faça composição própria: uma comparação lateral pode precisar ser sequencial. Não encolha
tudo para manter o layout wide. Use as zonas seguras reais do template, reserve o corredor da legenda e
a trajetória dos braços/objetos do Palito. Teste letras e números também durante o movimento. Como
referência de contraste, adote 4,5:1 para texto informativo; o critério da W3C (W1) vem de interfaces e
não constitui certificação do vídeo. Mesmo um número aprovado precisa ser lido no quadro de celular.

## Atuação

Escreva ação, alvo, contato e reação. "O Palito aponta" deixa a decisão quase toda no template; "mede a
altura, vê a marca ultrapassar o limite e recua" descreve uma encenação. Confira se o rig e o cenário
têm essas ações. `guide.prop` é texto/emoji na mão, não um sistema genérico de pegar objetos de cena.

Uma persona séria continua legível por postura, pausa e escala do gesto; aumentar energia não significa
comemorar. Não atribua emoção nova ao Kokoro por configuração imaginária. A bíblia e os climas existentes
continuam mandando na interpretação.

## Tempo e som

Faça o instante narrativo coincidir com o evento relevante: na palavra "bate", em geral importa o contato,
não o começo de uma viagem de dois segundos. Registre isso na batida. Use ms inteiros para previsão;
depois alinhe com o áudio real e só converta a segundos na fronteira da API GSAP existente.

Os tempos nas receitas são pontos de partida locais, não medidas universais de atenção. Dê pausa de
leitura quando o dado exige. Uma pausa sem conteúdo novo pode ser deliberada; justifique-a no plano e
trate os alertas do QC sem disfarçá-la com um flash.

Planeje o som com `ação/material/instante/função`: contato metálico curto comunica impacto; ruído contínuo
suave pode estabelecer um ambiente; silêncio de efeito protege a palavra decisiva. Ouça o conjunto para
avaliar mascaramento. Contar SFX ou olhar forma de onda não prova qualidade sonora. O repertório atual
e os canais do boneco/vídeo são a primeira opção; Freesound e APIs presentes no upstream não são requisito.

## Passagem ao responsável pela implementação

Entregue estado inicial/final, âncoras, intervalos previstos, composição, fontes do assunto, receita,
recurso existente que será usado, lacuna exata e teste de aceitação. Separe os seguintes resultados:

- Planejamento: o plano é específico e consistente com a fala.
- Implementação: os campos acionam o comportamento e os frames demonstram o contrato.
- Exportação: o arquivo final preserva imagem, movimento e som revisados.

Mantenha um trecho de referência e uma versão de comparação com a mesma narração. Registre qualidade
por evidência: qual causa ficou visível, qual informação passou a caber, qual interação mudou a compreensão.
Meça tempo/RAM local com os mesmos parâmetros quando houver novo componente. O objetivo não é aumentar
eventos por segundo; é permitir ao público perceber a ideia com menos esforço.
