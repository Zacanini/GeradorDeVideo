---
name: engajamento-shorts
description: Método de RETENÇÃO dos vídeos do zero do GeradorDeVideo, shorts (YouTube Shorts, Reels, TikTok) E vídeos longos por capítulos. Use antes de escrever o roteiro para definir a embalagem (título-contraste, cartão de conflito, grande pergunta) e declarar os papéis de retenção nas cenas (gancho, finta, regancho, pergunta ao público, plantio/pagamento, eco final, chamada de palavra-chave), e ao revisar storyboard e prévia.
---

# Retenção: embalagem + papéis no roteiro

Diagnóstico do canal, números e as 4 referências que deram origem a este método:
[ganchos-referencias-2026-12.md](references/ganchos-referencias-2026-12.md). Leia uma vez; aqui fica só a regra.
Gancho, chamada e bordão seguem a persona do canal (skill `universo-palito`). Os moldes de cada canal estão em
`studio canais show <canal>` (`ganchos` e `cta_recompensa`).

Retenção funciona em três níveis:
1. a **embalagem**, definida antes do roteiro;
2. os **papéis** declarados nas cenas, que o motor desenha;
3. a **conferência**: `studio revisar` cobra os papéis, e o agente confere a folha de quadros.

## 1. Embalagem antes do roteiro

- **Título-contraste ou número absurdo**, no molde do canal (`ganchos.titulo`). O molde que mais rendeu foi
  "Por que o Brasil X e os vizinhos Y?". Use "seu/você" quando couber: o GPS de Einstein teve 98% de retenção.
- **Cartão de conflito** (`retention.hook_card`): 1 ou 2 linhas com até 5 palavras, ex.: `["4 ATAQUES",
  "4 FRACASSOS"]`. Ele aparece no quadro 0, sobre a imagem do assunto.
- **Grande pergunta** (`retention.big_question`): a pergunta que o vídeo inteiro responde. É falada até os 5 s e
  respondida no fim.
- Defina tudo no brief: `.\studio brief <slug> --title "..." --canal historia --cartao "3 PAÍSES|CONTRA 1"
  --pergunta "Como um país inteiro perdeu tudo?"`. Esse comando grava o esqueleto de `plan/script.json` com
  `retention`. Complete as cenas sem apagar esse bloco. Sem embalagem, o brief e o `canais check` avisam.

## 2. Papéis no roteiro

Declare os papéis em `scene.roles` (uma cena pode ter mais de um). O efeito na tela é ajustado em `scene.cue`, com
`at` (palavra da fala em que o efeito entra) e `text` (texto curto). O motor desenha os papéis e o `revisar` confere
se cada um está presente e na posição certa.

| Papel | Onde (short / longo) | Como escrever | Campos |
|---|---|---|---|
| `gancho` | cena 0 / abertura fria | O conflito é falado nos 2 primeiros segundos. Nunca abra com contexto ou bordão ("Ajusta o relógio…", "Hipótese do dia…"); o bordão vem depois | `retention.hook_card` (quadro 0) |
| `em_jogo` + `pergunta` | até 5 s / até 30–45 s | Diga quem arrisca o quê e por que agora. Em seguida, faça a grande pergunta | `retention.big_question` |
| `finta` | 1 por vídeo / 1 por capítulo | Diga a resposta óbvia e derrube-a: o público espera A e o vídeo mostra B | `cue.text` = carimbo (padrão "ERRADO"); `cue.at` = palavra |
| `regancho` | entre 45% e 60% / a cada 60–90 s e no início de cada capítulo | Abra uma pergunta nova logo depois de uma resposta parcial ("Mas por que as quatro primeiras falharam?", "Só que tem um detalhe…") | `cue.text` = cartão curto (opcional) |
| `pergunta_publico` | no meio / 1 por capítulo | Faça uma pergunta específica, que se responde com uma palavra ("Como você tomaria esse morro?"). Deixe uma pausa curta e só então responda; é aí que o comentário nasce | `cue.text` = pergunta curta; `hold_ms` ≈ 1000 e a resposta na cena seguinte |
| `plantio` → `pagamento` | início → fim / vídeo inteiro | Mostre um objeto ou número no começo ("guarda esse número") e faça-o voltar no fim | `cue.text` = o objeto, igual nas duas cenas |
| `eco_final` | última frase de conteúdo | A última frase rima com a primeira e fecha o loop. Depois da revelação, só a chamada curta e a assinatura | — |
| `cta` | última cena | Use a palavra-chave com recompensa da ficha (`cta_recompensa`), ex.: "comenta o nome do seu estado, que o próximo mapa é dele" | `cta_box`, `cta_text`, `say` `style: "cta"` |

Dois apoios não são papéis:
- **`stamp`**: carimbo de data e lugar no canto (ex.: `"24/05/1866 · Tuiuti"`). Fica na tela até a próxima cena
  que tenha `stamp`. Use quando o tempo ou o lugar mudar (história, mapa).
- **`retention.checklist`**: lista com ✓ que se acumula na tela. Cada item é marcado na cena (`scene`) e na palavra
  (`at`) indicadas. No short, use um plano de 3 a 5 passos. No longo, ela atravessa os capítulos. O público fica
  para ver o último item.

```json
"retention": {"hook_card": ["4 ATAQUES", "4 FRACASSOS"], "big_question": "Por que só a quinta deu certo?",
              "checklist": {"title": "O plano", "items": [{"text": "Subir de noite", "scene": "meio", "at": "noite"}]}},
"scenes": [
  {"id": "abre", "roles": ["gancho", "em_jogo", "pergunta"], "stamp": "fev/1945 · Monte Castelo", "narration": "..."},
  {"id": "obvio", "roles": ["finta"], "cue": {"at": "coragem", "text": "ERRADO"}, "narration": "..."},
  {"id": "meio", "roles": ["pergunta_publico", "regancho"], "cue": {"text": "E você, subiria?"}, "hold_ms": 1000, "narration": "..."},
  {"id": "fim", "roles": ["pagamento", "eco_final", "cta"], "narration": "... Esse foi mais um vídeo do Universo Palito! Comenta ..."}
]
```

A assinatura ("Esse foi mais um vídeo do Universo Palito!") continua obrigatória antes da chamada (`universo-palito`).

## 3. Vídeo longo: dois níveis

- **Nível do vídeo:** a abertura fria de 30 a 45 s traz a cena mais forte, a grande pergunta e a promessa do fim.
  Plantio e checklist atravessam os capítulos. O fim paga a pergunta da abertura (`pagamento` + `eco_final`).
- **Nível do capítulo:** cada capítulo repete o loop gancho → finta → regancho. A primeira cena do capítulo tem
  `regancho`. Ponha um novo `regancho` a cada 60 a 90 s de fala, inclusive no meio de um capítulo longo.
- O Palito abre, apresenta cada capítulo, reage nas fintas e fecha. O corpo do vídeo é mapa, acervo e documentos.

## 4. Chamada ao público

- Escolha **uma** ação principal por episódio e alterne a ação entre episódios. Não empilhe pedidos nem
  interrompa a abertura. A chamada vem depois de entregar a descoberta.
- O comentário nasce no `pergunta_publico` do meio. A chamada final é de palavra-chave com recompensa
  (`cta_recompensa` da ficha), e não uma pergunta solta.
- Ponha a chamada na narração e num `say` com `style: "cta"` (`at` = palavra da chamada, `text` com poucas
  palavras). Se ela for a última frase, o fechamento repete a frase grande e o cartão sobe acima dela. Confira o
  último segundo: frase, cartão e boneco não podem se cobrir.
- Para a mesma cópia nas três plataformas, use perguntas neutras ou "acompanhe a série". Escreva "inscreva-se" no
  YouTube e "siga" no Instagram e no TikTok.

### CTA encenado (vertical, 2026-12-07)
Nas referências de edição do usuário, a chamada para ação aparece na tela, não é só falada. Use
`cta_box: "comentario"` com estes campos:
- `cta_text`: a palavra-chave da fala, curta (até 28 caracteres);
- `cta_at`: a palavra "comenta" da última cena.

A caixa digita a palavra, publica, e as respostas aparecem em cascata. Para pedir que sigam, use
`cta_box: "seguir"`.

## 5. Conferência (storyboard e prévia)

- Assista ao início **sem som**. O cartão e a primeira imagem precisam dizer o conflito sozinhos.
- Confira estes pontos:
  - o carimbo da finta, o regancho e a pausa da pergunta caem na palavra certa;
  - a checklist ganha o ✓ na hora em que o item é dito;
  - a promessa do gancho é cumprida.
- Leia no tamanho de celular, com a animação em andamento e sobre fundos que mudam. Respeite o espaço da legenda,
  do boneco e das interfaces das plataformas.
- O `studio revisar` cobra os papéis que faltam ou estão fora de posição. Corrija o roteiro e não esconda o alerta.
