# Receita: escala e contexto

**Pergunta:** onde fica o detalhe, e qual relação ele mantém com o todo? **Estado:** zoom/foco e mapas
existem; `camera_moves` aceita alvos no mundo por palavra/ms. `motion-escala` demonstra conjunto/contato
com engrenagens; globo→atlas continua posterior. Veja [contrato](../componentes.md). Fontes H3 e S2 em [fontes](../fontes.md).
Para escolher entre fábrica, relógio, engrenagens e câmera, leia a
[ficha de escala e mecanismos](../familias/escala-mecanismos.md). Aproximar não acrescenta uma peça
ausente, e os ponteiros do relógio não recebem horário civil a partir do texto de contagem.

## Quando escolher

Use para ligar mundo/região/lugar, objeto/peça ou organismo/estrutura. A transição precisa preservar a
compreensão espacial. Um zoom só acrescenta informação quando revela algo antes ilegível ou muda a
pergunta visual. Se a ideia nova não depende da anterior, um corte pode explicar melhor.

Prepare três estados: contexto reconhecível, caminho até o detalhe e detalhe com referência. O desenho
cartoon pode mudar de representação entre escalas, desde que o público perceba que é um modelo e encontre
uma correspondência clara. Não simule continuidade fotográfica onde ela não existe.

## Construção

1. **Situar:** mostre um marco que o público reconheça. No globo, continente e orientação; num objeto,
   silhueta e posição da peça. Evite iniciar com um ponto tão fechado que pareça qualquer lugar.
2. **Selecionar:** destaque o destino antes de aproximar. A câmera responde à seleção; o espectador não
   deve descobrir só na chegada por que ela se moveu.
3. **Percorrer:** use um único movimento principal com aceleração e chegada legíveis. Ao aproximar,
   o alvo não pode fugir para baixo de um título ou para fora da faixa útil.
4. **Revelar:** quando o detalhe estiver grande o suficiente, estabilize e faça a ação específica. Se
   precisa trocar a base ou o nível de dados, use um marco comum para explicitar a passagem.
5. **Relocalizar:** ao terminar, mantenha uma referência ou afaste se a próxima fala exige contexto.

Ponto de partida local: seleção 400–700 ms, viagem 800–1400 ms, leitura 1200 ms ou mais conforme a ação.
Não use isso como duração obrigatória. Zoom longo num mapa sem marcos pode causar perda de orientação;
resolva com enquadramento de partida/chegada e um rótulo que sobreviva à troca.

## Mapas e planos 2.5D

A linguagem aprovada é globo na apresentação e atlas na explicação. O globo não está integrado nesta
parte. Rotas retas entre pontos também não são rios: uma camada hidrográfica precisa seguir o percurso
geográfico e usar dados adequados à escala. Contorno atual de país não reconstrói fronteira histórica.

Em um cenário com camadas, mantenha a camada que deve ser lida nítida. Parallax separa profundidade, mas
não deve deslocar os rótulos para longe dos objetos. Evite blur dinâmico sobre toda a tela; o custo precisa
ser medido e a camada de leitura deve continuar clara.

No vertical, reconstrua a chegada pelo alvo e pelas zonas seguras. Cortar um plano wide ao meio pode
eliminar o destino ou o contexto. O Palito pode acompanhar o percurso quando isso for a ação narrada;
durante uma explicação estática do detalhe, não continue andando para cumprir uma cota de movimento.

## Ponte com o motor

`geo.look`, `span_km`, `follow`, `route_at` e `tilt` já orientam mapas. A câmera do `map-v1` é travada pela
cobertura do mapa (rotação, `tilt` e tremor incluídos): ela nunca mostra borda vazia e encolhe o `span_km` que não
couber. Declare no plano o que pode ficar cortado por isso (veja `qualidade-palito`). Em `set`, `camera` mantém os
presets antigos; `camera_moves` acrescenta alvos por batida, conforme [contrato](../componentes.md). `focus` de imagem é um ponto,
não uma lista de destinos. A câmera atual não faz automaticamente o percurso globo→atlas→rio.

`camera-rig-depth-stack` instalado contém exemplos e requer montagem; não é uma câmera pronta controlável
por qualquer roteiro. Planeje adaptação para alvo, progressão e limites por formato. Transformações de
câmera, rótulos e objetos devem usar a mesma projeção/coordenadas.

## Exemplo e aceitação

Para um rio: continente → região com o rio selecionado → percurso local com duas margens/afluente
identificáveis → explicação da confluência. A última vista pode ser um diagrama identificado, conectado
ao mapa pela posição/cor dos dois rios.

- O revisor identifica o destino antes da viagem e reconhece a chegada.
- A informação nova fica maior/mais clara, sem perder a relação com o contexto.
- Rótulos continuam presos ao local durante toda a câmera; nenhum texto relevante atravessa bordas.
- A mudança de representação é identificável e não sugere precisão geográfica inexistente.

**Contraprova:** girar o globo enquanto a fala discute um mecanismo que não depende de localização.
**Custo previsto:** baixo em transformações 2D; globo e múltiplas bases dependem de implementação/cache posterior.
