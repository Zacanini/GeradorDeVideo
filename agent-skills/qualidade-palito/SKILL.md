---
name: qualidade-palito
description: Padrão caprichado e setor de qualidade autônomo dos vídeos do Universo Palito. Use ao planejar qualquer roteiro novo (metas de densidade, imagens, dados, cenários, mapa interativo, ápice) e depois de cada prévia da fila, para ler o `studio revisar`, corrigir e aprovar sozinho gastando poucos tokens.
---

# Qualidade Palito: todo vídeo caprichado, revisado sem depender do usuário

Decisão do usuário (2026-11-24): o padrão de TODO vídeo é o dos mais caprichados do lote 2 (Filosofia, Ciência).
Ele aprova só os **temas**; prévia, correção e aprovação do final são do agente. Publicar continua sendo dele.

## 1. Antes de escrever: o padrão caprichado (metas que o `studio revisar` mede)

| Meta | Como cumprir |
|---|---|
| ≥ 2,5 novidades na tela a cada 10 s | `shots` na palavra, `say`, ações do cenário, alfinetes, fotos no mapa, contador |
| Nenhum trecho > 5 s sem nada novo | quebre a cena longa em batidas; cada frase traz um visual |
| ≥ 4 imagens reais por minuto | rosto de TODA pessoa citada, foto do lugar, do objeto, do documento, do evento |
| ≥ 1 dado na tela | `stat`, `chart`, `timeline`, `say big/date`, `counter` no mapa |
| ≥ 1 cenário 2D com o boneco atuando (vertical) | cena `set` do catálogo (`studio sets`), com ações na palavra |
| Mapa interativo (formato map) | toda cena com rota, foto, contador, gesto ou clima, não só alfinete; o Viajante anda no mapa (`token: "guide"`) em ao menos uma cena |
| Gancho ≤ 26 palavras, impacto no 1º segundo | `say` ou foto forte na abertura |
| Ápice entre 40% e 85% | uma cena `excited`/`tense`/`sad` (ou `playful`), com efeito, zoom, batalha ou revelação |
| Fecho | "Esse foi mais um vídeo do Universo Palito!" + pergunta (o selo entra sozinho) |

**Boneco × fala:** o clima da cena (`mood`) manda na cara do boneco. Fala com morte, guerra, fome, desastre →
`serious`, `sad` ou `tense`, nunca `happy`/`excited`/`playful`. Nessas cenas não use `cheer`, `dance` ou `jump` (o
template troca por gesto calmo e tira o sorriso, mas escreva certo). Piada = `playful`.

**Mapa sem erro de hora:** todo alfinete, foto (`at`), rota (`route_at`) e gesto (`guide_at`) precisa de uma palavra
FALADA na cena; senão entra no começo da cena, fora de hora. Rota que não continua a anterior some sozinha; para
manter a viagem desenhada, comece a rota nova onde a anterior terminou. O boneco/tropa só anda enquanto a rota anda.

## 2. Depois da prévia: o ciclo de qualidade (orçamento de tokens)

A fila roda `revisar` sozinha depois da prévia (evento `PRONTO <slug> revisar <veredito> (n problema(s))`).

1. **Leia só o JSON** de `previews/revisao.json` (ou o resumo do `fila status`). Texto é barato.
2. **Abra a folha `previews/revisao.png` uma vez** (até 10 quadros pequenos: suspeitos + abertura, ápice, fecho).
   Não abra o vídeo, o storyboard inteiro nem quadros grandes, salvo um zoom num quadro duvidoso.
3. Em cada quadro, confira em 1 linha: imagem bate com a fala? texto legível e inteiro? rosto de quem é citado?
   boneco cobre algo? cara do boneco combina com a fala?
4. **Corrija só o trecho com problema** no `plan/script.json`. Avisos de capricho: corrija se der em poucas linhas
   (mais um `shot`, um `say`, um contador); `conferir_voz` com nome próprio que o Whisper erra é falso alarme comum.
5. Reenfileire (`studio fila add <slug>`; a voz das cenas que não mudaram fica em cache). Máximo **3 rodadas**. Na
   3ª ainda com problema: marque o vídeo como "precisa do usuário" no `CHECKPOINT.md` e siga para o próximo.
6. **Veredito `limpo` + folha conferida = aprovado pelo agente.** Enfileire o final:
   `studio fila add <slug> --etapas final,revisar,pacote,leve`. Mande ao usuário a cópia leve e a capa, avisando
   que já passou na qualidade. Ele só publica.

Registre em `plan/revisao-visual.md` uma linha por rodada (o que achou, o que mudou). Não copie o relatório inteiro.

## 3. O que o revisor automático NÃO pega (olhe na folha)
- imagem do assunto errado (pessoa, época ou lugar trocados);
- ritmo da piada e graça; voz "esquisita" que a transcrição entende (só o usuário ouve isso).

## 4. Lições do lote 3 (2026-11-25)
- **CTA parado é o erro mais comum.** Entre o selo ("Universo Palito") e a pergunta passam ~5 s: ponha um `say` logo
  no começo da cena final e o cartão `cta` na PRIMEIRA palavra da pergunta, não em "Comenta".
- **A primeira foto de `shots` abre a cena** (o `at` dela é ignorado): a segunda frase precisa de outro visual, senão
  o sync acusa "frase sem visual" e "imagem sustentada".
- **Palavra inglesa e número não servem de `at`** ("Download", "dezessete", "Stumpe" às vezes): ancore no vizinho.
- **Cartões curtos** no `detetive`, no `palco` e na `estrada-tempo` (≤ 12 letras); texto longo sai do quadro.
- **Mapa no mar aberto sai preto** em zoom alto: enquadre uma costa (`look` com um lugar em terra, `span_km` ~1500).
- **Mapa: alfinete só com o nome dito na cena** (o Whisper erra nomes estrangeiros; prefira foto com `at` numa
  palavra comum). Cena final do mapa com foto, país pintado e aceno, para não ficar parada.
- **Fila:** `fila add` enquanto o MESMO projeto ainda está rodando (etapa `leve`) é perdido; espere o `FIM`.
- Mapas direto ao final levam ~6 min cada; prévia vertical ~4 min.

## 5. Lições do lote de 30/11 (2026-12-01)
- **Mudou uma frase? Narre de novo.** O áudio só muda com `studio narrate`. Agora o storyboard acusa `narração
  desatualizada` e o `produce` recusa o render; na fila, inclua `narrate` nas etapas sempre que mexer em `narration`
  (o cache refaz só as cenas mudadas).
- **Vídeo `format: map` não mostra `say`.** O sync acusa `say ignorado no mapa`. Para número ou ênfase use `counter` +
  `counter_sub` (entra no começo da cena), `tag` com `link`, `photos` ou `card`. Se o número precisa entrar numa frase
  do meio, separe essa frase numa cena curta própria. Em mapa, `guide_action` só aceita point, wave, cheer, think,
  shrug, surprise, show, count e explain.
- **`say` grande esconde o painel** de `compare`/`bullets`/`stat` enquanto aparece: com painel, deixe o painel falar
  ou troque a cena por foto + `say`.
- **Confira a folha do FINAL antes de entregar** (ela pegou pino cortado e cena de mapa vazia que passaram na
  revisão). Quadro escuro de ~0,5 s numa virada de cena é a transição, não defeito.
- **Não rode `studio storyboard` à mão no MESMO projeto que a fila está processando** (dá erro na fila); outros
  projetos podem, mas deixam o render ~3× mais lento.
