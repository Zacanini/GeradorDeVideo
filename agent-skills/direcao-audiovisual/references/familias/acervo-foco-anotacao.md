# Acervo, foco e anotação — mídia real e encenação

Ficha E1-01, 2026-11-29. `motion-acervo` (duas ações), `detetive` (quatro ações) e `visual:image`:
nove IDs editoriais. **E2 permanece pendente**; não certifica conteúdo de fotos ou todos os quadros.

## Decidir pela pergunta

| Necessidade | Escolha candidata | Limite |
|---|---|---|
| Mostrar pessoa, lugar, objeto ou documento real, ou alternar fotos na fala | `visual:image` | Inspecionar arquivo/recorte; `focus` posiciona a imagem, não seleciona um retângulo automaticamente |
| Marcar uma região retangular e aproximá-la com a fotografia | `motion-acervo` | Uma mídia/ROI por cena; não traça um rio, contorno histórico ou forma arbitrária |
| Encarnar investigação, hipótese, associação de pistas ou piada | `detetive` | Cartões com silhuetas desenhadas; não carrega fotos reais nem faz verificação factual |

Começar pelo arquivo e pela afirmação que ele sustenta. Foto atual de um objeto pode contextualizar;
não vira registro do acontecimento histórico por receber uma data. Identificar pessoa/lugar/detalhe
pelo conteúdo inspecionado, não pelo nome do arquivo. Zoom só conta como informação nova se revela
algo pertinente. O crédito/origem vai no sidecar; não supre correspondência entre imagem e fala.

## Imagem existente: visual:image

Aceita `file`, `focus`, `motion`, `heading`, `text`, `credit`, `points`, `shots`, `images`, `layout`.
O contrato `Visual`/`Shot` é a fonte desses campos; a implementação do formato decide como aparecem.
Arquivo local e origem em `.license.json`; a produção copia mídia por conteúdo e usa crédito explícito
ou obtido do sidecar. Não escrever uma URL externa como se fosse arquivo já integrado.

**Formatos:** vertical/explainer e wide/documentary compõem imagens. `map` exige cenas `geo`;
cartões/fotos de `geo` são outro contrato. `stage` monta apresentador/gestos e não compõe `visual:image`.
Não prometer foto em stage ou misturar `image` em map usando esse campo.

| Controle | O que faz | Cuidados de direção |
|---|---|---|
| `focus:[x,y]` | Posição normalizada usada no `object-position`; wide também usa origem da transformação | Não é ROI, nem ponto geográfico. Ajustar visualmente após `cover`/recorte; o contrato não garante foco válido/assunto correto |
| `motion` | in/out/left/right/up/down; auto é resolvido por sequência no compilador | Transformações de apresentação, não ação do assunto. No vertical com uma imagem sem `shots`, o fallback do template omite motion e usa in |
| `shots` | Cada foto tem file/at/heading/focus/motion/points | Só sequência em layout full; a primeira abre a cena, seu `at` não adia a entrada |
| `images` | Lista adicional legada, depois de file, dividida uniformemente | Menos controle editorial que `shots`; não associa palavra a cada imagem |
| `points` | Rótulos em posições do quadro | Não acompanham o detalhe quando só a fotografia se transforma. Não são anotação presa aos pixels |
| `layout:card` | No wide, foto em cartão com texto ao lado | Não compõe `shots` nem os pontos do ramo full; precisa file. No vertical o layout é cartão próprio do template |

`shot_times` antecipa fotos seguintes em 250 ms da palavra, com limite mínimo de 600 ms desde o início;
sem âncora encontrada interpola as entradas restantes. Impõe separação mínima de 700 ms e duração mínima
de 400 ms; cenas curtas/excesso de imagens podem ultrapassar o fim. Confirmar marcas reais e storyboard,
não tratar fallback como sincronismo perfeito. No wide, a fusão visual ainda pode começar 350 ms antes
do início resolvido; no vertical a entrada usa fusão curta de até 180 ms. Não impor igualdade de corte
entre formatos pelo mesmo JSON.

No vertical, `cover` preenche cartão e pode cortar bordas; `focus` desloca o recorte, com zoom/movimento
da imagem por trás de rótulos/crédito. Rótulos de shot aparecem com a foto; os da imagem anterior são
ocultados na troca. No wide full, pontos de shot aparecem a +600 ms; pontos gerais seguem suas cues e
podem coexistir. Evitar duplicar o mesmo rótulo nas duas listas. No card wide esses pontos não são desenhados.
No fallback vertical de uma imagem sem `shots`, `heading` também é omitido: a legenda interna usa
`text`, quando houver. Não presumir que `heading` foi exibido; a rota com `shots` explícitas transmite
o heading de cada foto. Registrar essa diferença de formato em ACR-01/02 antes de certificar o resultado.
Crédito, título, legenda e Palito precisam de área própria em cada formato, inclusive nas fusões.

## Novo: motion-acervo

`visual.file` fornece a mídia. Parâmetros: `titulo` até 44 caracteres, `rotulo` até 38;
`roi:[x,y,w,h]` normalizado na imagem original, largura/altura positivas, retângulo inteiro em 0..1.
Não escrever ROI em coordenadas do cartão ou da tela. O validador rejeita ROI fora da mídia e campos extras.

| Ação | Efeito real | Limite |
|---|---|---|
| `selecionar` | Faz o retângulo e o rótulo aparecerem com progressão de 450 ms | Revelação por opacidade; não desenha progressivamente uma linha arbitrária |
| `aproximar` | Em 1100 ms aproxima mídia e retângulo na mesma transformação, centrando na ROI | Zoom depende do maior lado normalizado, limitado a 1..2,1; não aumenta resolução/detalhe inexistente |

A imagem é ajustada inteira (`meet`) dentro de 720×480 unidades do mundo, preservando proporção;
pode haver sobra em vez do recorte `cover` da imagem comum. Depois do zoom o quadro recorta o conteúdo.
Retângulo e mídia compartilham transformação; rótulo e crédito ficam fora dessa transformação interna.
ROI pequena ainda pode permanecer pouco legível pelo teto de zoom; conferir resolução real no celular.

Selecionar antes de aproximar é decisão de direção, não sequência imposta pelo validador. Aproximar
sem selecionar pode mover a foto sem mostrar o retângulo. Cada ação ocorre uma vez por cena; nova região
ou foto exige outra cena/configuração. Não há evento de remover a marca, trocar a foto ou voltar ao plano
inteiro internamente. Câmera comum pode reenquadrar o cenário, mas não desfaz a transformação da mídia.
Palito em frente/point; selecionar declara swish. Nenhum gesto prova que pegou o documento.

## Anterior: detetive

`set.texts` cria cartões iniciais; `event.text` fornece texto de cartões/carimbo. Sem parâmetro para
foto, arquivo externo ou ROI. Mesmo se houver `visual.file`, esse desenho não o utiliza como fotografia.
Alterna cartão com silhueta fictícia e papel de texto; seis posições são reutilizadas por módulo, podendo
sobrepor cartões em narrativas longas. Distinguir investigação encenada de evidência material.

| Ação | Efeito | Entrada/saída e requisito |
|---|---|---|
| `foto` | Adiciona cartão com texto e, em posições alternadas, silhueta genérica | Entrada de 350 ms; sem text usa “?”; não carrega retrato real |
| `ligar` | Traça fio entre os dois últimos cartões criados | 800 ms; sem dois cartões não faz ligação; não calcula relação causal entre pistas |
| `lupa` | Desloca lente ilustrada ao último cartão, ou alvo padrão se não houver cartão | Viagem 1200 ms, pulsa escala da lente por 2×300 ms, começa saída até +3000 ms ou fim-400 ms; conteúdo não é ampliado |
| `revelar` | Oculta cartões previamente criados e revela carimbo de texto | 180 ms; vazio usa “CULPADO”; solicita tremor após 250 ms, duração 400 ms. Fios não são ocultados junto aos cartões |

Tremor não é aplicado quando há `camera_moves`, conforme ficha de escala. Eventos são processados em ordem
temporal na montagem; cartões criados depois de revelar podem reaparecer. Não tratar carimbo como conclusão
automática do sistema. Conferir saídas/sobreposição, lupa e corpo/legenda em E2.
Spots mesa/quadro; reações point/think/point/surprise e SFX pop/tick/swish/hit. O símbolo de pensar pode
cobrir evidência ou título; dirigir posição e tempo sem esconder o detalhe.

## Reuso e casos existentes

**Decisão:** preservar imagem comum para apresentação/sequência; usar motion somente quando uma ROI
real acrescentar informação; manter detetive como encenação. Não substituir toda foto por motion nem
transformar os cartões genéricos em acervo real. A consulta agora reúne Set e contrato image existentes.

No roteiro `curiosidades-encontro-aguas`, fotos contextualizam os rios; `naoeterno` usa duas shots,
enquanto `falsa`/`revelacao` usam o quadro de investigação. Este último declara uma só `foto` antes de
`ligar`, sem cartões iniciais: a ligação não demonstra relação alguma nesse estado. Carimbo “CONFIRMADO”
não resolve essa ausência. Registrar revisão futura, preservando o episódio/final atual.
São extratos do roteiro, não aprovação nova do conteúdo de todas as fotos ou da fala factual.

| ID | Pendência E2 | Evidência necessária |
|---|---|---|
| ACR-01 | cover/focus/points e movimento por formato; card/full | Recortes conhecidos, proporções diferentes, entrada/meio/saída e rótulo versus detalhe |
| ACR-02 | shots: âncoras ausentes, antecipações, excesso de fotos e crédito nas fusões | Palavras reais, cortes resolvidos, fronteiras/seek e quadro exportado por foto |
| ACR-03 | ROI/fit, zoom limitado, mesma transformação e crédito legível | Fonte identificada, retângulo sobre alvo real e sequência temporal nos dois formatos |
| ACR-04 | Detetive: pré-requisitos, slots, lupa/carimbo, tremor e cartões futuros | Casos com 0/1/2 cartões, repetição, câmera e retorno/seek |
| ACR-05 | Relação fala–mídia, ator/legenda, escuta e custo/cache | Inspeção do arquivo/contexto e exportação, escuta declarada e caso misto com voz existente |

## Fontes

Consulta em 2026-11-29, sem novos downloads de mídia/pacotes.
[W3C CSS Images, object-fit/position](https://www.w3.org/TR/css-images-3/#the-object-fit) distingue ajustar/
recortar conteúdo; [W3C SVG, preserveAspectRatio](https://www.w3.org/TR/SVG2/coords.html#PreserveAspectRatioAttribute)
explica enquadramento proporcional e coordenadas. Não certificam o assunto de uma fotografia.
Fontes locais: `contracts.py`, `brief.py`, `stageform.py`, `mapform.py`, `sets.py`, `motion.py`,
templates explainer/documentary e JS Sets. Hashes/escopo no diretório da auditoria desta família.
