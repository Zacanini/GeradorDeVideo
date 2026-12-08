---
name: engajamento-shorts
description: Planeje ganchos e chamadas para curtir, comentar, seguir ou se inscrever em vídeos verticais para YouTube Shorts, Reels e TikTok produzidos no GeradorDeVideo.
---

# Engajamento em vídeos verticais

Gancho, chamada e bordão seguem a persona do canal (skill `universo-palito`; ficha com `cta` e `bordoes` em
`universo-palito/canais/<canal>.json`).

1. Abra com uma imagem que já mostra o assunto e uma frase que cria uma pergunta concreta. O episódio deve responder a essa pergunta. Use mudanças visuais nas viradas da história e dê uma razão para o público continuar depois de cada resposta parcial.
2. Escolha uma ação principal por episódio. Convide a comentar com uma pergunta específica do tema, a curtir depois de uma revelação ou a acompanhar a série com uma promessa editorial clara. Alterne a ação entre episódios. Evite empilhar pedidos, interromper a abertura ou adiar a resposta prometida.
3. Coloque a chamada depois de entregar uma descoberta. Inclua-a na narração e use um `say` com `style: "cta"`, `at` com uma palavra da chamada e `text` com poucas palavras. Se a chamada for a última frase, o fechamento repete a frase grande no centro e o template sobe o cartão para cima
dele. Confira o último segundo da prévia: frase, cartão e boneco não podem se cobrir. O storyboard agora amostra o
fechamento.
4. Quando a mesma cópia vai para as três plataformas, use perguntas que funcionem em qualquer uma ou uma expressão neutra como “acompanhe a série”. Use “inscreva-se” em versões de YouTube e “siga” em versões de Instagram e TikTok.
5. No storyboard e na prévia, confira o início com o som desligado, a promessa entregue e a chamada junto da fala. Verifique a leitura no celular com a animação em andamento, inclusive se o fundo mudar. Confira o espaço da legenda, do boneco e das interfaces das plataformas. Para uma pergunta, o público deve conseguir entender o que comentar ao ver ou ouvir a batida.

## CTA encenado (vertical, 2026-12-07)
Nas referências de edição do usuário, a chamada para ação é mostrada, não só falada. Use `cta_box: "comentario"`
com `cta_text` = a palavra-chave que a fala pede para comentar (curta, até 28 caracteres) e `cta_at` = a palavra
"comenta" da última cena: a caixa digita a palavra, publica e respostas aparecem em cascata. Para pedir que sigam,
`cta_box: "seguir"`.
