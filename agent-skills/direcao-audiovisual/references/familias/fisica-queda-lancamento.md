# Queda e lançamento — relógio físico, tempo de tela e representação

Ficha E1-01, 2026-11-29. Recursos existentes `queda-livre` e `lancamento`: dois cenários/oito ações,
dez IDs editoriais, sem novas variantes ou motor. Fonte efetiva: código/contrato/catálogo locais.
**E2 permanece pendente.** Não apresentar uma animação comprimida como medição em tempo real.

## Escolher pelo fenômeno da fala

| A ideia da fala | Candidato | Hipóteses e resultado permitido |
|---|---|---|
| Soltar um objeto, mostrar aceleração e calcular tempo | `queda-livre` | Queda a partir do repouso, gravidade constante; sem resistência do ar. Tempo calculado e movimento de tela têm relógios diferentes |
| Pena e martelo juntos no vácuo | `queda-livre`/`comparar` | Dois desenhos descem com a mesma duração/easing. Não há massas, arrasto, modo “com ar” ou experimento medido |
| Decompor movimento e relacionar ângulo, alcance e altura | `lancamento` | Projétil sem arrasto/vento, gravidade constante, saída e chegada no mesmo nível |
| Derivar uma expressão ou comparar funções | `formula`/`grafico`, fichas [matemática](matematica-visual.md) e [comparativos](mecanismos-comparativos.md) | Complementos do mesmo acervo; texto/função não substitui a representação do fenômeno |

Identifique sistema, grandezas, unidades e hipótese antes de selecionar ações. Mostre primeiro qual
objeto se move e a direção positiva; localize a informação que a fala nomeia (seta, ápice, chegada,
altura, alcance). No topo do lançamento, a componente vertical é zero, mas a horizontal permanece:
evitar “a bola para” quando a fala quer dizer apenas que para de subir.

Uma comparação entre gravidades/alturas/velocidades exige declarar o que é mantido. Os cenários
normalizam distâncias e setas para caber no quadro; não usar tamanho em pixels ou duração aparente
como medida comparável entre cenas. Para comparação quantitativa com mesma escala/relógio, registrar
a lacuna em vez de alegar que duas animações independentes compartilham a mesma régua.

## Queda livre: tempo calculado, descida visual fixa

Parâmetros: `altura` padrão 45 m, `g` padrão 9,8 m/s², `objeto` bola/pedra/maca (varia o desenho).
Calcula `T=sqrt(2h/g)`. O percurso da bola é fixo: x=1140, y=164→878, em **1500 ms** após o primeiro
`soltar`, com progresso quadrático. Altura/gravidade alteram T e rótulos, não esse percurso/duração.
Antes da soltura fica no alto; depois permanece embaixo. Não há lançamento inicial, colisão física ou
quique calculado. A troca bola/pedra/maçã não muda massa nem aerodinâmica.

| Ação | O que muda | Direção e limite |
|---|---|---|
| `soltar` | Primeira ocorrência define início da descida. Seis posições fantasmas são reveladas entre 1/7 e 6/7 do percurso; etiquetas marcam frações de T | Não há reinício por repetição. No fim dos 1500 ms há escala 1→1,2→1, uma trilha de 160 ms, não restituição física |
| `vetor` | Primeira ocorrência habilita v crescente e g de tamanho prescrito, acompanhando a bola | Não lê grandeza/unidade do evento; depois da chegada a seta de v permanece no máximo visual, não indica repouso pós-impacto |
| `tempo` | Escreve a fórmula e aproximação de T em KaTeX | Não cria cronômetro nem muda a descida. h é mostrado sem decimais, g/T com uma casa, apesar do cálculo usar os valores completos |
| `comparar` | Cria pena/martelo visíveis desde evento−400 ms; ambos descem por 1500 ms, com easing power2.in; mostra “no vácuo” | Independente de `soltar`; não remove a bola principal, que pode ficar no alto. Repetir cria novos pares, sem limpar os anteriores |

O vetor g ainda recebe um segmento de 10 unidades antes de `vetor`, pois seu início é y−10 e o
destino y. O helper desenha segmentos ≥2 e seu rótulo: visibilidade pré-gatilho é lacuna FIS-02,
não afirmar que todas as setas só surgem na palavra. Não prometer g numericamente proporcional ou
velocidade em m/s: comprimentos são prescritos (v:20→180, g:100 após habilitar).

**Exemplo de orçamento:** h=20/g=10 implica T=2 s físicos; soltar em 1200 ms chega na tela em
2700 ms e o pulso de escala termina em 2860 ms. A voz pode explicar o valor calculado com o modelo
identificado, mas não dizer “passaram dois segundos” acompanhando esses 1500 ms como cronômetro.
Reservar leitura da fórmula depois de `tempo`; o helper KaTeX tem duração por quantidade de átomos.
Para narrar repouso após contato, cortar/reenquadrar a seta persistente ou corrigir seu estado em E2.

## Lançamento: trajetória calculada, escala adaptada

Parâmetros: `v0` padrão 20 m/s, `angulo` padrão 45°, `g` padrão 9,8 m/s².
O exemplo DEMO existente usa 50°; distinguir valores do exemplo dos padrões do catálogo.
Calcula R=v0²·sin(2θ)/g, H=v0²·sin²θ/(2g), Tf=2·v0·sinθ/g.
Usa x=v0·cosθ·t e y=v0·sinθ·t−g·t²/2, com t=u·Tf. A animação percorre u=0→1 em
**clamp(450·Tf,1600,2800) ms**; ápice em metade desse tempo visual. Não há pausa no ápice.

Saída fixa [660,812]; escala comum min(700/max(0,001,R),560/max(0,001,H)). A escala é recalculada
por cena, logo variar v0 pode alterar os valores sem aumentar a parábola em pixels. Rastro tem 60
segmentos até a posição corrente. Não há alvo externo, altura inicial ajustável, arrasto, vento ou
colisão/rolagem após chegada. A bola fica no ponto final.

| Ação | O que muda | Direção e limite |
|---|---|---|
| `lancar` | Primeira ocorrência inicia o percurso; bola aparece desde evento−400 ms, rastro cresce durante o voo | Reação automática kick não comprova contato do pé/mão. Origem da bola é fixa, não segue a anatomia do Guide |
| `vetores` | Primeira ocorrência habilita vx/vy enquanto 0<u<1; vx constante, vy encolhe, zera e inverte | Não aparecem antes do movimento nem após chegada. O helper esconde setas com comprimento <2, inclusive vy perto do ápice |
| `altura` | Chave vertical/linha horizontal e H numérico são mostrados com pop de 400 ms no ponto calculado do ápice | É anotação estática: dispará-la não leva a bola ao alto. Usar a metade do tempo visual, não Tf/2 de relógio de tela |
| `alcance` | Chave e valor R surgem sob a trajetória com pop de 400 ms | Não mede choque. Pode aparecer antes da chegada se o evento for antecipado; escolher conforme a pergunta da fala |

Comprimentos dos vetores são normalizados por 90/v0, com fator 1,4; não representam uma régua
absoluta de m/s entre cenas. Parâmetros iniciais v0/ângulo são arredondados sem decimais na placa,
H/R com uma casa. Verificar se precisão e unidades narradas correspondem aos valores exibidos.

**Exemplo de orçamento:** v0=20, θ=30°, g=10 resulta R≈34,6 m, H=5 m e Tf=2 s. Duração visual
1600 ms: lançar em 1400 ms, ápice em 2200 ms, chegada em 3000 ms. Vetores podem ser habilitados antes
do lançamento para acompanhar o voo; altura em 2200 e alcance em 3000 são gatilhos da anotação, que
ainda animam por 400 ms. Dar leitura após essas entradas; “altura” no instante do ápice não garante
que o valor estará plenamente legível enquanto a bola estiver ali.

## Contrato, composição, som e reuso

`set.name` é o nome base; exemplos vêm dos DEMOs existentes no repertório. `texts` e `event.text`
não trocam estes objetos/valores. Eventos de movimento/vetores usam a primeira ocorrência encontrada
na lista, sem ordená-la por tempo; `tempo`, `comparar`, `altura` e `alcance` usam handlers que podem
criar elementos sobrepostos por repetição. Ordenar âncoras/offsets e evitar repetição sem necessidade.

Ambos usam conversão `+valor || padrão`; zero/inválido pode virar padrão e negativos não são
barrados ali. Ângulo zero vira 45°, não tiro horizontal. O contrato genérico valida nomes de
parâmetros/ações, sem domínio físico/duração desses ramos. Usar valores finitos positivos e, para
este lançamento, ângulo estritamente entre 0 e 90°. Intervalo suportado com robustez exige FIS-01;
não declarar comportamento correto em extremos só porque o nome do parâmetro foi aceito.

Preservar os dois recursos científicos existentes; os motion de comparação/atuação não os substituem
como cálculos de cinemática. A ficha de fórmula serve para derivação; mapas/fotos servem para contexto.
Vertical/wide são formatos aceitos; `map`/`stage` não recebem Set por escrever seu nome no roteiro.
Conferir composição inteira, trajetória/setas, texto KaTeX, chão, personagem e legenda durante todo o
movimento. Foco do catálogo é [1150,520] na queda, [1100,520] no lançamento; não garante enquadramento
completo após câmera. Spots não são pontos de contato com os objetos.

SFX de ações são disparados na âncora/offset pelo compilador; `a` do catálogo é atraso da reação do
Guide, não atraso do som. Em `comparar`, land toca no início, embora a chegada seja +1500 ms: registrar
correção FIS-04 antes de prometer som de impacto sincronizado. Whoosh acompanha soltar/lançar;
pop/tick de vetores/dados não comprovam sincronia da fala ou contato físico. Conferir manual Guide,
que pode interferir nas reações automáticas, e declarar escuta efetivamente realizada.

| ID | Pendência E2 | Evidência proporcional |
|---|---|---|
| FIS-01 | Tipos/domínio, arredondamento e tempos físicos versus de tela | Casos calculados, inválidos explícitos e parâmetros reais compilados |
| FIS-02 | Primeira ocorrência, setas pré/pós-evento, coexistência e repetição | Seek em ordens distintas, instantes de soltura/ápice/chegada e estados após o movimento |
| FIS-03 | Normalização espacial, trajetória, vetores e interpretação | Sequência temporal/quadros exportados com mesma escala quando houver comparação quantitativa |
| FIS-04 | Som de impacto, contato e atuação do Palito | Marcas de áudio, escuta e quadros do contato no instante correspondente |
| FIS-05 | Celular/wide, textos/fórmulas, câmera e uso integrado | Voz existente, anotações sem cobrir o fenômeno, fronteiras entre módulos |
| FIS-06 | Custo local e cache | Medição proporcional, reconstrução e reuso de resultados válidos |

Fontes primárias consultadas em 2026-11-29: OpenStax, [queda livre](https://openstax.org/books/university-physics-volume-1/pages/3-5-free-fall)
e [projéteis](https://openstax.org/books/university-physics-volume-1/pages/4-3-projectile-motion), para
hipóteses/equações; não certificam o motor local. Fontes efetivas: sets-fisica.js, helpers sets.js,
catalog.json, contracts.py/sets.py e templates vertical/wide. Roteiro anterior ciência-pena-martelo foi
consultado só para confrontar uso existente, sem alterar ou reaprovar episódio/final. Provas em
`.data/auditorias/integracao-acervo/familias/fisica-queda-lancamento*`. Sem novo render/download/escuta.
