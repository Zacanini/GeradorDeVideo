---
name: universo-palito
description: Dê a cada vídeo do zero a persona do canal do Universo Palito (Ciência, História, Filosofia, Tecnologia e Curiosidades com Palito). Use antes de escolher o tema, escrever o gancho, o roteiro, as falas do boneco, a chamada à ação e os textos de publicação de qualquer vídeo novo do GeradorDeVideo. Não use em cortes de vídeo longo nem no short-polish.
---

# Universo Palito: o canal manda no vídeo

Todo vídeo do zero pertence a uma série (no roteiro, `"channel"`). O mesmo boneco palito apresenta as cinco séries,
cada uma com uma persona. **Nas redes existe um canal só, "Universo Palito"** (YouTube, TikTok, Instagram), com os
5 Palitos; cada série vira uma playlist no YouTube.

| Canal | Persona |
|---|---|
| `ciencia` | O Palito Cientista |
| `historia` | O Palito Viajante do Tempo |
| `filosofia` | O Palito Pensador |
| `tecnologia` | O Palito Geek |
| `curiosidades` | O Palito Investigador |

A persona vale para o vídeo inteiro: tema, gancho, roteiro, humor, vocabulário, ritmo, cenas, som, chamada e
publicação. Não é um enfeite aplicado no fim.

**Fontes oficiais.** Leia sempre; nunca escreva a persona de memória.
- `universo-palito/biblias.md` é a personalidade, aprovada pelo usuário. A seção 0 é a base comum dos cinco.
- `universo-palito/canais/<canal>.json` é a ficha técnica: voz, velocidade, pausas, acessórios, cor, energia,
  cenários preferidos, trilha, bordões, CTA e publicação.
- `.\studio canais show <canal>` mostra a ficha e o trecho da bíblia (base comum + canal).

## Fluxo
1. **Defina o canal.**
   - Se o pedido não disser, rode `.\studio canais suggest "<tema>"` e escolha pela abordagem, não só pelo assunto.
     Exemplo da bomba atômica: física nuclear é ciência, a Segunda Guerra é história, o dilema ético é filosofia, o
     desenvolvimento técnico é tecnologia, fatos pouco conhecidos são curiosidades.
   - Em dúvida, pergunte ao usuário.
2. **Crie o projeto com o canal:** `.\studio brief <slug> --title "..." --canal <canal>`.
3. **Leia a persona:** `.\studio canais show <canal>`. Releia antes de cada etapa criativa se a sessão for longa.
   Leia também o caderno do canal: `.\studio canais caderno <canal>`. Ele traz os episódios já feitos, com piadas,
   bordões, cenários e imagens. Não repita piada nem tema; dá para citar um episódio anterior.
4. **Escreva o roteiro** com `"channel": "<canal>"`. Use `direcao-audiovisual` para planejar ações, planos,
   som e receitas na voz/identidade da persona; registre capacidades ainda ausentes antes do storyboard.
   - Não defina `voice`, `speed`, `look` e `music`: a ficha preenche. Defina só se o usuário pedir algo diferente.
   - O `hold_ms` de cada cena é multiplicado pela pausa da persona (o Pensador respira mais). Defina `hold_ms` só
     quando a cena precisar de um valor exato.
5. **Dirija o boneco no jeito da persona.**
   - Use os climas (`mood`) da ficha, as ações do jeito dela e os cenários preferidos dela.
   - **Piada e autoironia levam `mood: "playful"`** (ex.: "E eu? Cheguei às dez. Perdi a guerra inteira."). A voz
     fica mais viva, sobe o tom e faz uma pausa de comédia antes da última frase. Escreva a piada em 2 ou 3 frases
     curtas, com o arremate por último. Sem isso a piada sai sem entonação.
   - A entonação da persona (`voz.entonacao` na ficha) faz o tom de cada frase variar com o clima e a pontuação:
     exclamação e piada sobem, frase séria desce. Use `!` e `?` de verdade nas frases que pedem.
   - Não há curva de tom nas perguntas: o usuário reprovou (2026-11-24) e prefere a voz original do Kokoro. A
     pergunta se sustenta pela escrita: curta, terminando em `?`, com `think` ou `say` na tela.
   - Acessórios e energia entram sozinhos pelo canal.
6. **Cubra pessoas e lugares.** Rode `.\studio broll <slug>` antes do storyboard.
   - Toda pessoa citada pelo nome precisa mostrar o rosto: um retrato em `shots`, com `at` no nome. Busque com
     `.\studio images search`, depois do ok do usuário para baixar.
   - Cenário desenhado não substitui o rosto: o `studio sync` acusa "pessoa sem rosto".
6b. **História = mapa (pedido do usuário, 2026-11-24):** os vídeos do Viajante usam o formato `map` com
   `map_tilt` (perspectiva), fotos presas aos lugares para pessoas e lugares, rotas com tropas/navios, batalhas,
   datas, contadores, clima e o Viajante andando no mapa (`token: "guide"`) em algum trecho.
   Matemática fica com o Cientista (fórmula ou matemático); Filosofia mergulha num filósofo famoso com obras de
   arte, retratos e cenários variados.
7. **Escreva `publicacao` no roteiro:**
   - `titulo` (até 100 caracteres) e `resumo` (1 ou 2 frases na voz da persona);
   - `tema` (completa a frase do canal: "O Palito Viajante do Tempo vai até {tema}");
   - `hashtags` do assunto (as do canal entram sozinhas);
   - `capa`: `texto` de 2 a 6 palavras com o gancho, `destaque` (palavras em amarelo), `imagem` do assunto,
     `foco`, `acao` e `clima` do boneco.
   A conferência automática (`.\studio canais check <slug>`, que também sai no storyboard em `persona_alertas`)
   aponta: piada sem `playful`, pergunta sem `?`, CTA ausente, gancho longo, clima fora do jeito da persona, piada ou
   título repetidos do caderno, e `publicacao` vazia. O julgamento editorial continua seu.
8. **Depois do final:** `.\studio pacote <slug>` gera `output/capa.jpg` (1080x1920, com o essencial no recorte 4:5
   do feed), `output/publicacao.md` com os textos de YouTube Shorts, Reels e TikTok (fontes, créditos e aviso de
   voz sintética), e registra o episódio no caderno. Todas as redes são um canal só para os 5 (Universo Palito;
   TikTok @umiverso_palito): a legenda diz qual Palito apresenta e todas levam `#universopalito`. Confira a capa antes de entregar. Nada é postado.
9. **Siga o fluxo de sempre:** `studio-ops`, `engajamento-shorts`, `revisao-visual`, `professor` em ciências exatas.
   Some a conferência da persona abaixo.

## Escrevendo na voz da persona
- **Estrutura:** use a estrutura de episódio da bíblia (ficha: `roteiro.estrutura`) como espinha. Pode adaptar, mas
  não trocar pela de outro canal.
- **Gancho:** no estilo da persona:
  - Cientista: pergunta que parece fácil;
  - Viajante: cena viva no meio da ação;
  - Pensador: dilema;
  - Geek: mecanismo escondido do dia a dia;
  - Investigador: fato surpreendente e verdadeiro.
  - em todos: título, cartão de conflito e grande pergunta partem dos moldes do canal (ficha: `ganchos`; método na
    skill `engajamento-shorts`). O bordão de abertura nunca vem antes do conflito.
- **Bordões:** no máximo UM por vídeo, em rodízio. Confira o caderno de continuidade quando ele existir (Fase 2).
- **Humor:** na dose do canal (ficha: `roteiro.humor`). Investigador > Cientista ≈ Viajante ≈ Geek > Pensador. A piada
  serve à ideia. Em tragédia o humor sai de cena.
- **Vocabulário e ritmo:** os da bíblia ("Usa" e "Evita").
  - Cientista: frases curtas, números com escala humana;
  - Viajante: ano, lugar e quem estava lá;
  - Pensador: perguntas e pausas, várias posições, sem veredito;
  - Geek: analogias digitais, siglas traduzidas;
  - Investigador: pista → falsa pista → revelação.
- **Defeito charmoso:** aparece de vez em quando, nunca em todo vídeo e nunca atrapalhando a informação.
- **Padrão caprichado e qualidade:** siga as metas da skill `qualidade-palito` em TODO vídeo (densidade, imagens,
  dados, cenário 2D, mapa interativo, ápice, boneco × clima).
- **CTA:** no estilo do canal (ficha: `cta`), integrado à história, com a skill `engajamento-shorts`. A chamada final
  é de palavra-chave com recompensa (ficha: `cta_recompensa`).
- **Assinatura (obrigatória, usuário 2026-11-24):** a última cena diz **"Esse foi mais um vídeo do Universo Palito!"**
  logo antes da pergunta final (ex.: "... Esse foi mais um vídeo do Universo Palito! Qual época eu visito agora?
  Comenta aqui!"). Na hora em que a voz diz "Universo Palito", entra sozinho no topo o selo do canal
  (`shared/selo.js`: os 5 Palitos + UNIVERSO PALITO; o Palito do vídeo maior, acenando). Vale no vertical, wide e
  mapa; o `studio canais check` acusa quando falta a frase.
- **Precisão:** acima da piada. Nada inventado. Lenda é lenda, debate é debate, previsão é possibilidade.

## Conferência da persona (antes do storyboard e na revisão da prévia)
Leia o roteiro só pelo áudio, sem olhar as cenas, e responda:
- [ ] Dá para saber qual Palito é sem ver o boneco? Vocabulário, ritmo, humor e estrutura batem com a bíblia?
- [ ] O gancho está no estilo do canal?
- [ ] Há no máximo um bordão? A chamada combina com o canal?
- [ ] A última cena tem "Esse foi mais um vídeo do Universo Palito!" antes da pergunta?
- [ ] Nenhum item de "O que nenhum Palito faz" nem dos limites do canal foi violado?
- [ ] Cada pessoa citada aparece (retrato em `shots` na fala do nome)? `studio broll` foi rodado e o `studio sync`
  está sem "pessoa sem rosto"?
- [ ] Sem `voice`, `speed`, `look` e `music` definidos sem motivo? O storyboard mostra `"canal": "<canal>"` e não
  "ALERTA"?

Se alguma resposta for "não", reescreva antes de narrar.

## Fora do escopo
- Cortes de vídeo longo e short-polish: sem boneco e sem persona.
- Mudar a personalidade: só o usuário decide. A mudança entra primeiro em `universo-palito/biblias.md` e depois na
  ficha.
- Fases seguintes, ainda não implementadas:
  - checagem automática do roteiro contra a bíblia;
  - caderno de continuidade;
  - thumbnails;
  - crossover entre canais (dois Palitos em cena);
  - publicação automática.
