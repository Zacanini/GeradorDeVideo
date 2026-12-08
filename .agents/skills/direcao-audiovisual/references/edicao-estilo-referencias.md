# Estilo de edição das referências do usuário (cenas fora do mapa)

**(2026-12-07, Claude Opus 5.5 — Claude Code)** Quatro shorts enviados pelo usuário para copiar **estilo de edição,
ideias de som e jeito de engajar** — NÃO o layout nem os temas. Projetos `ref-edicao-1..4` (rights test-only, nunca
publicar), folhas de 1 quadro/s em `projects/ref-edicao-N/previews/seg_*.png`.

| # | Canal / vídeo | Duração | Mundo visual |
|---|---|---|---|
| 1 | Lipe Digital — "recurso do Google Flow" | 38 s | papel claro com grade de pontos, interface desenhada em linha, UMA cor de destaque (verde) |
| 2 | Cobaia — "não joga fora esse notebook" | 59 s | palco escuro vermelho/preto, personagem 3D, notebook vermelho como protagonista |
| 3 | Stupy Doo — "la consola más potente" | 158 s | objetos ilustrados sobre um piso de madeira, sombra azul chapada, câmera que anda por uma linha do tempo |
| 4 | Como era antes — "acordar às 2 da manhã" | 112 s | caderno sobre mesa de madeira, lápis desenhando ao vivo, mascote pequeno (parecido com o Palito) |

## 1. Descoberta principal: um mundo só, que vai se enchendo
Nenhuma das quatro troca de "slide". Cada vídeo tem **um material** (papel, piso, caderno, palco) que fica o vídeo
inteiro, e as informações **vão se acumulando nele** enquanto a voz fala: a lista cresce, o desenho ganha peças, o
item anterior continua lá (o espectador vê o raciocínio inteiro montado). O detector de cortes do `studio study`
achou 0–2 cortes por vídeo: a sensação de ritmo vem do que **entra e muda** (a cada 0,7–1,5 s), não do corte.

## 2. Texto que é falado
- O título/frase da cena é **escrito palavra por palavra junto com a voz** no topo (1, 3, 4), não só legenda embaixo.
- A palavra-chave muda de fonte/cor: itálico serifado verde (1), vermelho condensado (2), cor do dado (3), vermelho
  à mão (4). Uma cor por sentido, o vídeo todo.
- Correção visível: **riscar** o que estava errado e escrever ao lado (4), carimbo "NÃO ERA ISSO" (1), X vermelho (2).
- Número sempre animado: contador que corre (1 s → 17 s → 24 s com X, 2), "0 → 2 → 5 pilhas" (3), "4 tentativas" (1).

## 3. Imagem real como objeto do mundo
Foto/documento real entra **como coisa física**: colada com fita, com legenda escrita à mão (4); mapa antigo preso
com alfinetes vermelhos e etiquetas (4); tela real dentro do notebook (2); gravação "minha reação real" tremida e
borrada como prova (2). Nunca um cartão flutuando num fundo liso.

## 4. Protagonista e continuidade
Um objeto ou personagem atravessa o vídeo: notebook vermelho (2), Game Boy que volta como referência (3), mascote no
canto (4). Rótulos que viram "régua" e seguem na tela para comparar depois ("Virtual Boy: 770K vendas", 3).
Moldura de série no topo: "DIA 06/30" + barra de progresso (2); "// 02 - antes · TENTATIVA 1" (1).

## 5. Transições
Quase não há corte seco: (a) a câmera anda pelo mesmo mundo (3); (b) página nova/papel que entra por cima (4);
(c) varredura de meio-tom na cor de destaque (1, aos 14 s); (d) chicote com borrão de movimento (2).

## 6. Engajamento (chamada para ação desenhada)
- Gancho em 1–2 s com conflito: "PARE" + lata de lixo (2), "por que ninguém tá falando" (1), "se você acordasse às 2
  da manhã" com relógio (4), contradição "a mais potente quase nunca vende" (3).
- CTA encenado, não só falado: caixa de comentário digitando a palavra-chave "FLUXO" e respostas em cascata (1);
  avatar + seguir + coração + comentário "NOTEBOOK" com promessa de mandar no direct (2); botão "INSCREVER-SE"
  clicado pelo lápis virando "INSCRITO" (4).
- **Fim que volta ao começo** (loop): termina no calendário do início (2) e no primeiro console (3).

## 7. Som (medido, `.tmp/sfx_scan.py` e `.tmp/sfx_ours.py`)
| | Refs 1–4 | Nossos (nuvem, senha, máquina) |
|---|---|---|
| Fala | 3,0–3,2 palavras/s, sem respiro longo | 2,4–2,8 palavras/s |
| Efeitos fora do início das palavras | 2,1–3,5 a cada 10 s | 3,2–4,3 a cada 10 s (densidade parecida) |
| Pausas (nível vs. pico da fala) | trilha audível: 15–24 dB abaixo | quase silêncio: 25–28 dB abaixo |
Conclusão: o que falta não é efeito, é **cama contínua** (a trilha não pode sumir nos respiros) e fala mais
corrida. Velocidade de voz é da persona (`universo-palito/biblias.md`): só muda com o usuário.
Cada efeito nas refs acompanha um evento visível (carimbo, X, pop, lápis riscando, número correndo).

## 8. O que entra no Palito (sem copiar layout/tema)
- **(a) Foto como objeto:** a foto real vira impressão com borda, fita e legenda escrita, que cai no "mundo" e
  fica empilhada (a próxima entra por cima); o fundo da cena é a própria foto desfocada (nunca metade vazia).
- **(b) Palito atua:** maior, perto do objeto, aponta/segura/reage ao que entra.
- **(c) Material comum:** uma luz, uma textura (grão de papel) e uma sombra iguais em todos os cenários.
- **(d) Transições do mundo:** folha nova por cima, meio-tom na cor de destaque, chicote com borrão.
- Depois: cama de trilha sem buraco nas pausas; CTA encenado (comentário digitando a palavra-chave, botão de
  seguir clicado); fim que volta ao começo; frase do topo escrita junto com a voz; riscar e corrigir.
