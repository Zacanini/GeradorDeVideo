# Inventário para decidir implementação

Conferido em 2026-11-28 no código de trabalho, incluindo alterações preexistentes. A lista descreve suporte,
não atesta qualidade visual ou custo. Antes de implementar, confirme os arquivos atuais e o catálogo.

## Tamanho e descoberta do acervo

O catálogo atual registra **64 cenários `set` e 222 ações**: 58 cenários anteriores (incluindo `elevador-cabine`,
de 2026-11-30) e seis componentes `motion-*` adicionados na parte 2. As ações pertencem aos cenários; não representam 222 tipos independentes
de animação. Mapas, fotos, gráficos, textos e atuação do apresentador também existem fora dessa contagem.
O lock HyperFrames contém 41 arquivos HTML de blocos/exemplos vendorizados, com integração variável.

`studio repertorio` consulta antigos e novos pela mesma fonte; `studio sets` lista o registro executável
e `studio motion list` é só um recorte dos seis exemplos. `studio broll` consulta palavras-chave e mostra
receitas candidatas do catálogo inteiro. Essas sugestões ajudam a localizar recursos: a escolha criativa
continua com o agente diretor, que lê a receita pertinente, escreve o plano/roteiro e confere o resultado.
Renderizar executa o roteiro gravado; não seleciona automaticamente outra cena mais adequada.

Orientação, descoberta e compatibilidade do acervo pertencem às partes 1 e 2, reabertas por cobertura
incompleta. A parte 3 trabalha o acabamento após essa integração. O índice deve permitir localizar
candidatos e ler só as fichas relevantes, com limites e estado de revisão explícitos.
Inventário registrado e revisão visual são estados diferentes; os 57 cenários anteriores não receberam
nova aprovação artística pela validação dos seis componentes da parte 2.

| Capacidade | Evidência local | Limite que muda a decisão |
|---|---|---|
| Fotos e cortes por palavra | `src/studio/contracts.py`: `Visual`, `Shot`; templates explainer/documentary | Primeira foto abre a cena; zoom/foco não é anotação espacial nem prova de ação |
| Ênfase/data/nome/CTA | `Say`: `big`, `date`, `name`, `cta` | Não há `say.style: stat`; texto central pode competir com o mecanismo |
| Câmera de cenário | `SetScene.camera` e `camera_moves`; `shared/sets/sets.js` | Presets antigos e alvos do mundo por palavra/ms, zoom 0,75–2,5; movimentos sem sobreposição. Conferir enquadramento por formato |
| Atuação e profundidade | `GuideBeat`, `reach`, `shared/guide.js`, pontos de `catalog.json` | IK do braço direito e contato específico em `motion-experimento`; posse genérica de qualquer objeto continua ausente |
| Fenômenos desenhados | `src/studio/sets.py`, `shared/sets/sets-*.js` | Ações são específicas; não chamar uma ação não registrada |
| Mapas atuais | `GeoStep`, `src/studio/geo.py`, `src/studio/mapform.py` | Contorno/preenchimento de países/mares; sem camada própria de rios, segmento de fronteira ou globo |
| Comparação | `Visual.kind: compare` | Listas em duas colunas; não cria duas simulações |
| Gráfico/cronologia | `Visual.chart/timeline`, documentary-v1 | Uso atual wide; não presumir compositor universal |
| Som | `src/studio/sfx.py`, canal de sons do Guide | Síntese/sons existentes; qualidade e sincronismo exigem escuta/marcas reais |
| Planejamento | `studio direcao`, `plan/direction.json` | Não anima, não altera o roteiro, não entra automaticamente na fila |
| Seis receitas executáveis | `src/studio/motion.py`, `sets-motion.js`, catálogo `motion-*` | Acervo/ROI, correntes, suspensão A/B, engrenagens, garrafa/recipiente e confluência contínua. Modelos concretos; ver [contrato](componentes.md) |

Os cenários `set` são aceitos em vertical/wide. `src/studio/sets.py:check` rejeita `set` em `map`/`stage`.
A proposta de linguagem híbrida não remove essa restrição atual; a parte de compositor/cartografia terá
de resolver a mistura antes de prometê-la no roteiro.

## Catálogo instalado versus integração

`templates/hyperframes/blocks/hyperframes.lock.json` registra hashes dos arquivos vendorizados. Ele não
é um registro de cenas do `studio`. Conferências úteis desta etapa:

- `compositions/components/marker-highlight.html`: anima marca sobre texto próprio. Não marca polígonos da foto.
- `compositions/components/chart-story.html`: fonte implementada de gráfico com variáveis; precisa de adaptação
  ao contrato/timing/áudio do projeto antes de ser acessível por uma receita no roteiro.
- `compositions/components/camera-rig-depth-stack.html`: exemplo de montagem, não câmera pronta universal.
- `compositions/components/svg-stroke-trace.html` e `whiteboard-ink.html`: fontes para traço progressivo;
  seleção de geometria e semântica dos traços continuam trabalho do diretor/implementador.
- `compositions/components/zoom-through-transition.html`: fonte para transição, ainda sem campo homônimo em `Visual`.

## Cenários concretos para primeiros pilotos

| Cenário | Ações registradas | Lacuna relevante |
|---|---|---|
| `confluencia-rio` | sedimentos, fluxo, misturar, temperatura, densidade | Propriedades revelam rótulos; não demonstram cada mecanismo. Revisar trajetória de troca entre correntes |
| `dunas-lagoas` | chover, encher, secar, vento, mover | Pode evoluir enquadramentos/etapas sem repetir a mesma visão para todo processo |
| `perseguicao-jogo` | perseguir, bloquear, despistar, intensificar, cercar, pneus | Reutilizar grade não garante demonstrações visualmente distintas |
| `oficina-jogo` | rodar, forcas, suspensao, impacto, pneus | Representação ilustrativa; não comprova implementação física de um jogo |
| `elevador-cabine` | descer, soltar, vetor, pular, parada | Palito próprio dentro da cabine (apresentador fora de quadro); queda qualitativa, rótulo km/h normalizado; ordem e folgas validadas. Ver [ficha](familias/elevador-queda.md) |
| `quadro-negro` | escrever, formula, sublinhar, apagar | Útil para dedução; não substitui imagem do objeto real citado |
| `macieira` | cair, balancar, ideia, por-do-sol | Ações conhecidas; não existe `pegar` genérico |

## Custo e evidência de prontidão

Classifique provisoriamente transformações/traços SVG como leves e máscaras/cenas simultâneas como
potencialmente mais caras. Isso é hipótese para seleção, não benchmark. Na parte 2, compare mesma duração,
resolução, fps, workers e máquina; registre tempo, pico de RAM, cache frio/quente e diferenças visuais.
Não estime desempenho pelo número de estrelas, tamanho do arquivo ou aparência de uma demo externa.

Uma receita nasce como especificação. Para declarar suporte novo, ligue campos aceitos do roteiro ao
componente, valide parâmetros, examine frames críticos e seek fora de ordem, confira áudio/layout e
registre o custo. As seis implementações específicas da parte 2 já têm essa trilha de validação na auditoria
`motion-parte2`; para outras geometrias/mecanismos, `implementation: adaptar/novo` continua necessário.

## Papéis de retenção (motor, 2026-12-12)

Componente comum `templates/hyperframes/shared/retention.js` + `retention.css`, usado por `explainer-v1`
(vertical), `map-v2` (map) e `documentary-v1` (wide). Dados: `src/studio/retention.py` a partir de
`Scene.roles/cue/stamp` e `Script.retention` (ms absolutos; o wide soma `offset`). O roteiro declara; o motor desenha:
- `retention.hook_card`: cartão de conflito no quadro 0 (versais, branco + cor do canal, contorno e base escura),
  sai em ~2 s ou antes do 1º `say` da cena 0; som `hit`.
- `stamp`: etiqueta creme de data/lugar no canto (vertical: sob a faixa do topo; map-v2: no lugar do selo de data
  pequeno, cede ao ano grande; wide: canto superior direito); fica até a próxima cena com stamp.
- `retention.checklist`: cartão com itens que entram e ganham ✓ na palavra `at` (som `swish` + `tick`), item da vez
  destacado; no map-v2 sai de cena enquanto há título ou número grande; no wide é um painel lateral pequeno.
- `finta`: carimbo vermelho (`cue.text` ou ERRADO) batendo na palavra, som `hit`; sem `guide` na cena, o boneco
  faz `surprise` no mesmo instante (`stageform.resolve_beats`).
- `pergunta_publico`: tela escurece levemente + "?" grande + texto curto do cue, som `pop`. A pausa vem da fala
  (pergunta e resposta em frases separadas; `hold_ms` 600–900 na cena da pergunta se a resposta vier na seguinte).
- `regancho`: punch de câmera + clarão curto + cartão na cor do canal (`cue.text`), som `whoosh`.
- `plantio`/`pagamento`: cartão pequeno com alfinete, mesmo texto; no pagamento volta com brilho.
- Revisão: `studio revisar` bloqueia/avisa pelos papéis e gera `previews/revisao_retencao.png` (um quadro por
  efeito); o storyboard de map e wide gera `previews/storyboard_retencao.png`.
