# Ganchos e retenção — diagnóstico do canal + 4 referências (2026-12-11)

(2026-12-11, Claude Opus 5.5 — Claude Code). Base: export do YouTube Studio de 13/11–11/12/2026 (dados até 10/12)
e 4 vídeos enviados pelo usuário, baixados só para análise em `projects/ref-gancho-1..4` (rights test-only), com
transcrição e folha de quadros a cada 3 s em `previews/folha-3s.png`.

## 1. O que os números dizem

| Métrica (28 dias) | Valor | Leitura |
|---|---|---|
| Visualizações / horas | 11,7 mil / 81 h (16,8 mil / 130 h com todos os formatos) | 98% vem do Feed do Shorts; busca = 8% |
| Duração média | 46 s ≈ 50% do vídeo | Shorts que crescem costumam passar de 70–80% |
| Curtidas | 37 por mil views | ok |
| Compartilhamentos | 29 no total, quase todos de "Por que o Brasil…" | o tema compartilhável é o de identidade nacional |
| Comentários | **6 em 11,7 mil views** | a chamada no fim não funciona |
| Inscritos | +30 líquidos | |
| CTR da miniatura | 1,9% (busca 1,7%) | baixo; só pesa na busca e na página do canal |

Público: 74% homens; 25–44 anos = 44% das views; **55+ assiste 70% do vídeo** (13–17 só 42%). TV = 9% das views
(com 1,47 pessoa por tela), computador assiste 1:12. Portugal assiste 1:58 em média. Esse público mais velho, de TV
e de computador, é o que sustenta um vídeo longo.

Retenção por vídeo (assistido ÷ duração):
- **Topo:** GPS de Einstein 98% ("O seu GPS só acerta porque Einstein estava certo": afirmação forte + "seu"),
  República 69%, terremoto 67%, holandeses 64%, imperador 60%.
- **Mais views, retenção média:** português × espanhol (1.436 views, 38%), católico (1.234, 51%), não se dividiu
  (1.042, 50%). A embalagem (título-pergunta com contraste Brasil × vizinhos) traz gente; a abertura não segura.
- **Fundo:** pena × martelo 33% (18 s de 54: pergunta que todo mundo já sabe responder, "Hipótese do dia…" lento),
  vombate 29% (abertura enigmática: "Seis cubinhos no chão. Anotei…"), Acre 29%.
- Dias seguidos sem postagem zeram o feed (2–4/dez); 9–10/dez já caindo de novo.

## 2. O que cada referência ensina

1. **Loop do vício (heliocosta.jr, 108 s, plano único, fundo preto minimalista).** Quatro passos em cascata:
   **o que está em jogo** (personagem para torcer + risco + urgência) → **a grande pergunta** → **a finta** (quebra o
   que o público supõe: ele espera A, mostra B) → **novo gancho** imediato. Truque de plantar e pagar: "guarda essa
   carta, ela volta no passo 4". Visual: um ícone-mapa do roteiro (o ∞ com os passos 1–4) volta a cada passo,
   como barra de progresso. CTA: "comenta ARSENAL" com recompensa.
2. **Templates de título (follow.curious, 60 s, 10 cortes/min).** Prova numérica no 1º segundo (1.139.350 views).
   Título reaproveitável: "<Figura>: o homem que <feito absurdo>". Cada batida tem 1 manchete curta com a
   palavra-chave em caixa. CTA de palavra-chave com recompensa ("comente TEMPLATE").
3. **Monte Castelo (OlhaOMapa, 74 s, plano único sobre satélite) — o mais próximo do nosso formato.**
   - Quadro 0: cartão gigante "4 ATAQUES / 4 FRACASSOS" + "~9 mil km de casa" sobre o satélite. O conflito já está
     na tela antes da 1ª palavra terminar.
   - Carimbo de data fixo no canto, legenda de 2–3 palavras com destaque laranja, unidades/ícones e setas no
     terreno real, perfil de relevo quando o argumento é altura.
   - **Checklist que se acumula** ("treinar no inverno ✓, subir o paredão de noite ✓, tomar o Belvedere ✓…"):
     o público vê o plano avançar e fica para ver o último item.
   - Pergunta ao público no meio ("Como você tomaria esse morro?") e **novo gancho aos ~55%** ("Mas por que as
     quatro primeiras falharam?").
   - **Fim que rima com o começo** ("Na quinta vez, os alemães não seguraram"): emenda no loop do Shorts.
4. **Embalagem (orafaelcezar, 103 s, câmera na mão).** O título/capa decide mais que o roteiro. Fórmula do
   contraste: **o simples + o absurdo** ("pobres assistindo a esporte de rico"). Quebra de padrão prende porque o
   cérebro quer explicar a contradição.

## 3. Regras propostas para o roteiro (shorts)

1. **Embalagem antes do roteiro.** Título = contraste ou número absurdo, de preferência no molde que já venceu:
   "Por que o Brasil X e os vizinhos Y?". Testar: "N tentativas, N fracassos", "<número>: <consequência pessoal>".
2. **Quadro 0 = cartão de conflito** (até 5 palavras, 2 linhas, ex.: "422 MIL ENTRARAM / 10 MIL VOLTARAM") sobre a
   imagem do assunto. A 1ª frase fala o conflito, nunca contexto ("Ajusta o relógio", "Hipótese do dia" saem).
3. **Em jogo + grande pergunta até 5 s.** "Seu/você" quando couber (GPS).
4. **Uma finta por vídeo:** a resposta óbvia é errada, e isso aparece na tela (riscar, carimbo "ERRADO").
5. **Novo gancho entre 45% e 60%** ("Mas por que…?", "Só que tem um detalhe…").
6. **Pergunta ao público no meio**, com 1 s de pausa antes da resposta: é aí que o comentário nasce, não no fim.
   A chamada final passa a ser de palavra-chave com recompensa: "comenta o nome do seu estado que o próximo mapa
   é dele".
7. **Plantar e pagar:** um objeto/número mostrado no início que volta no fim.
8. **Última frase rima com a primeira** (fecha o loop); nada depois da revelação além da chamada curta.

## 4. Lacunas do motor (para implementar)

- `hook_card`: cartão de conflito no quadro 0 (vertical e map v2).
- `checklist`/placar que se acumula no map v2 e no vertical (itens com ✓ na palavra).
- Carimbo de data fixo no canto do map v2 (hoje o ano é grande e central).
- Pausa de pergunta ao público (beat com congelamento + "?").
- `revisar`: acusar abertura sem conflito nos 2 primeiros s, ausência de novo gancho entre 45–60% e fim que não
  ecoa o começo.

## 5. Vídeo longo (12–15 min) com o Palito como apresentador secundário

- Formato `wide` por capítulos (ADR 037) com cenas `geo`. Lacuna: o map v2 só sai em 1080×1920; falta o modo
  módulo 16:9 dele (o map v1 já tem).
- Piloto sugerido: juntar a série que venceu ("Por que o Brasil…": português, católico, não se dividiu,
  imperador, holandeses, Cisplatina, Acre) em **"Como o Brasil virou o Brasil — em mapas"**: abertura fria de
  30–45 s com a cena mais forte + grande pergunta ("como um país desse tamanho não se partiu?") + promessa do fim;
  7 capítulos de ~2 min, cada um com o loop de 4 passos; novo gancho a cada 60–90 s; checklist/linha do tempo que
  atravessa o vídeo inteiro; o fim responde à pergunta da abertura.
- Palito: abre, apresenta cada capítulo, reage no canto do mapa nas fintas e fecha (~10–15% da tela). O corpo é
  mapa, acervo e documentos.
- Os shorts já publicados apontam para o longo (vídeo relacionado do Shorts) e o longo dá horas de exibição.
