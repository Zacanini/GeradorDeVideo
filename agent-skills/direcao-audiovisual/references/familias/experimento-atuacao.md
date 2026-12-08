# Experimento e atuação — intenção, contato e consequência

Ficha E1-01, 2026-11-29. `motion-experimento`, `laboratorio`, `rotinas-jogo`, `apresentador:reach`.
Três cenários/14 ações, uma ação do Guide e dois modos existentes explicitados em DEMO: 20 IDs E1.
Não cria animações novas. **E2 permanece pendente**; rig completo, demais gestos e áudio têm cobertura própria.

## Escolher o acontecimento

| Pergunta da fala | Candidato | O que não prometer |
|---|---|---|
| Situar um laboratório e encenar surpresa/descoberta | `laboratorio` | Não calcula química, não faz o Palito pegar ou misturar os frascos |
| Decompor aproximação, alcance e passagem por uma porta | `rotinas-jogo`, mode porta | Figurante e braço desenhados pelo cenário, separados do apresentador |
| Pegar uma garrafa específica, transportá-la e verter num receptor | `motion-experimento` | Não aceita outro objeto, outra pega ou uma reação química arbitrária |
| Fazer a mão direita tentar chegar a um alvo já fornecido | `reach` do Guide, no caminho Set | Não concede posse, colisão, força, pega ou alvo 3D genéricos |

Planeje sujeito/objeto, estado anterior, preparação, contato, consequência, leitura e reação. A fala
precisa distinguir “apontar para o frasco” de “pegar o frasco”. Uma explosão automática ao lado do
apresentador não prova intervenção dele. Preserve a persona; a ficha não altera as bíblias dos canais.

## Laboratório anterior

Sem parâmetros de reagentes, temperatura, massa ou equação no catálogo. `descoberta.text` fornece
um rótulo curto; `set.texts` não é lido por esse desenho, apesar da indicação genérica do catálogo.

| Ação | Efeito real após o gatilho | Limite |
|---|---|---|
| `borbulhar` | Aumenta ritmo das bolhas ao longo de 500 ms; cada ocorrência soma intensidade. Líquidos mudam de cor por 1200 ms, começando em +300/+500 ms; vapor entra e sai até +2800 ms | Bolhas já existem antes; cores são prescritas, não diagnóstico de reagentes ou temperatura |
| `explodir` | Nuvem expande por 450 ms, sai entre +1200/+2800 ms; clarão/tremor e marca escura no frasco | Frasco não é quebrado nem há cálculo de pressão; tremor depende do caminho de câmera |
| `faisca` | Arco entre bobinas por 1600 ms, geometria determinística amostrada a 30 Hz, mais clarão | Não liga circuito, não mede corrente/tensão ou descarga real |
| `descoberta` | Halo entra em 400 ms, líquido fica dourado em 500 ms, estrelas e rótulo opcional | Celebração visual, não verificação de hipótese pelo sistema |

Repetir eventos pode acumular intensidade, rótulos e efeitos; não assumir reset da bancada.
Spots bancada/fundo. Reações think/surprise/surprise/cheer; SFX bubble/boom/zap/sparkle, a conferir
em escuta. Sem ligação entre mão e frasco. Como em escala, `camera_moves` não aplica o tremor dos presets.

## Rotinas anteriores: rua e porta

`params.mode` padrão rua. JS reconhece porta como caminho especial; o validador antigo só confere
nome do parâmetro, não enumera valores. `@rua` e `@porta` são exemplos desses caminhos, não novos cenários.
`event.text` não personaliza os rótulos fixos da explicação.

| Ação | Mudança real | Modo/limite |
|---|---|---|
| `caminhar` | Progressão de 1800 ms movimenta quatro figurantes na rua; no modo porta desloca um figurante em direção à porta | São figuras do cenário, não caminhada do Guide. Pernas não são articuladas individualmente |
| `alcancar` | Em 500 ms revela braço fixo entre figura/maçaneta; muda rótulo de etapa | Braço só aparece em porta e some conforme a abertura; não usa IK nem a mão do apresentador |
| `porta` | Em 1400 ms estreita o retângulo da porta, desloca a figura e reduz sua opacidade em porta | Sugere abrir/atravessar; não gira dobradiça nem calcula colisão. Retângulo também pode estreitar em rua |
| `gesto` | Nenhum ramo do JS usa esse gatilho para modificar os figurantes | Pode gerar reação point/SFX do Guide via catálogo; não inventar gesto específico do NPC |
| `resumir` | Troca rótulo por “1 + 2 + 3: uma ação contínua” | Rótulo só visível no modo porta; não executa etapas faltantes |

As demais etapas do rótulo dependem de haver progresso de alcançar/abrir; o texto não prova contato.
Cada ação procura a primeira ocorrência na lista: repetir não reinicia uma tentativa. Usar cenas
separadas para novas tentativas. Spots frente/painel/porta/rua são posições do apresentador; não mudam
a geometria do figurante. Reações point; SFX pop em caminhar/porta/gesto, swish em alcançar/resumir.

## Novo: garrafa em motion-experimento

Parâmetros: título até 44 caracteres e `quantidade` 0,1..1 (padrão 0,65). Garrafa, pega, recipiente,
trajetória e mão são específicos. Quantidade é fração do nível ilustrativo máximo, não litros/volume conservado.
Manter `guide:true`, spots/corpo alcançáveis e o braço sem oclusão. O validador não certifica o contato.

| Ação obrigatória | Efeito | Tempo/condição |
|---|---|---|
| `preparar` | Reação reach leva mão ao foco do recipiente de origem | Preparação vem da direção do Guide; a garrafa ainda tem posição própria |
| `pegar` | Em 450 ms transfere posição da garrafa para a mão direita calculada | Pega fixa; não resolve agarrar superfície/colisão |
| `transportar` | Em 1300 ms desloca alvo da mão para o receptor, afastando horizontalmente antes de elevar | Mesmos spots no catálogo; não é transporte com caminhada genérica |
| `verter` | Em 650 ms inclina garrafa até -110°, remove tampa e revela jato; nível sobe em até 1800 ms | Jato parte da geometria da boca; fluxo/nível prescritos, sem esvaziamento físico da origem |
| `concluir` | Congela enchimento e em 700 ms retorna garrafa à vertical, reduzindo jato | Continua na posição de destino/mão; não retorna à bancada nem recoloca a tampa |

A sequência inteira é obrigatória e sem repetições. Validação de tempos: pelo menos 450 ms de pegar
a transportar, 1300 ms de transportar a verter e 650 ms de verter a concluir. Este último mínimo não
garante atingir a quantidade-alvo: enchimento usa até 1800 ms e para na marca concluir. Planejar pelo
menos esses 1800 ms se a fala promete nível final completo, além de tempo de leitura.

O cenário calcula alvo antes do Guide; depois de renderizar o personagem, `afterGuide` posiciona
garrafa/jato com a mão do mesmo quadro. Sem mão disponível usa alvo de fallback: garrafa movendo não
prova que foi pega. Câmera, corpo e objeto precisam compartilhar projeção. Som bubble em concluir;
os demais eventos não declaram SFX próprio. Conferir mão/rosto, recipiente, jato, legenda e saída.
O exemplo técnico usa câmera static. Presets com parallax transformam frente e Guide de formas
diferentes; não assumir contato preservado ao trocar a câmera. O caminho por alvos aplica transformação
comum, mas ainda precisa de verificação de alcance/oclusão nos quadros. Registrar isso em EXP-03/04.

## Guide reach: alcance, não posse

O contrato GuideBeat aceita reach, mas não tem `target:[x,y]` público genérico. Em cenas Set, Guide.direct
fornece alvo pelo foco do cenário, ou pelo destino de show quando aplicável. Ações manuais próximas
(janela de 800 ms) podem suprimir reações automáticas do cenário; `studio direcao` expõe agora o guide
manual para permitir esse confronto. Não remover as reações reach do motion por gestos decorativos.

O rig usa braço direito de dois segmentos, comprimentos locais 22/21; limita distância a um intervalo
alcançável, considerando posição, escala e espelhamento. Se alvo está longe, o braço chega ao limite,
não ao objeto. Blend inicial de 350 ms; fases reach consecutivas evitam reiniciar esse blend. Sob
override externo de pose/posição o ramo de IK não roda. Não alterar escala/spot sem rever contato.

Na direção vertical/wide fora de Set, os caminhos manuais atribuem alvo a point, não a reach.
Nos templates stage e map, beats reach também não recebem esse alvo por esses caminhos. Assim o nome
é aceito no contrato mas pode ficar na pose-base compartilhada com point, sem alcance ao objeto.
Não prometer IK genérico em todos os formatos. `prop`/`show` exibem texto/emoji/elemento de mão, não
pegam um objeto do cenário. O resto do rig/gestos continua pendente de auditoria própria.

## Reaproveitamento e uso real

Preservar os três papéis e a infraestrutura do Guide. Laboratório serve de contexto/efeito; rotinas
explicam decomposição ilustrada; motion demonstra pega/transporte/despejo específicos. Não duplicar
rig ou criar outro laboratório para uma ação que já exista; registrar a lacuna quando for outro objeto.

No roteiro `tecnologia-gta-animacoes`, gancho/sigla/olhar/piada usam gesto, sem efeito específico nos
figurantes. A cena detalhe tem porta/maçaneta, mas o braço é desenhado pelo cenário, não mão do Guide.
No roteiro `ciencia-pena-martelo`, cenas pergunta/hipótese/Terra usam laboratório enquanto a fala trata
de queda: bolhas/faísca não demonstram a queda. Outro cenário ou evidência é necessário para esse verbo;
não reabrir finais automaticamente por esta ficha. O motion possui evidência parcial anterior de
contato nos exemplos, não certificação do acervo inteiro ou escuta artística.

| ID | Pendência E2 | Aceitação proporcional |
|---|---|---|
| EXP-01 | Efeitos/repetições do laboratório e rótulo real | Antes/no/depois, cores/clarão/legenda, seek, sem atribuir química ausente |
| EXP-02 | Modos/ação sem efeito/contato ilustrado das rotinas | Rua/porta, etapas e rótulos, enquadramento e diferença entre NPC/Guide |
| EXP-03 | Sequência/nível da garrafa, mão do mesmo quadro, pega/jato/oclusão | Tempos limítrofes, quantidade interrompida/completa, exportação vertical/wide e fronteiras |
| EXP-04 | Reach: alvo, limite, override/manual e projeção | Alvo alcançável/inalcançável, formatos/câmera, continuidade e pose sem alvo |
| EXP-05 | Som, fala, custo/cache e uso conjunto | Marcas reais, escuta declarada, medição local e caso misto com voz existente |

## Fontes

Consulta em 2026-11-29, sem novos downloads. [Ryan Juckett, Two-Bone IK](https://www.ryanjuckett.com/analytic-two-bone-ik-in-2d/)
fundamenta alcance limitado e transformação de coordenadas; não certifica o rig local ou contato.
Fontes locais: catálogo, sets-ciencia/brasil-games/motion/sets.js, guide.js, contratos e resolução de
eventos/direção; templates vertical/wide/map/stage. Provas/hashes em auditorias/integracao-acervo/familias.
