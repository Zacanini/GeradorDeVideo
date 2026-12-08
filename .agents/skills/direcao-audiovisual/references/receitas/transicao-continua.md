# Receita: transição com continuidade

**Pergunta:** o que liga a última imagem à próxima ideia? **Estado:** fusões e transições específicas
existem; `motion-transicao` preserva cores/pivô de uma confluência esquemática em duas vistas. Correspondência
arbitrária entre objetos depende de adaptação. Veja [contrato](../componentes.md). Fontes S2 e G1 em [fontes](../fontes.md).
Antes de escolher efeito ou bloco, leia [continuidade e transições](../familias/continuidade-transicoes.md).
Os templates já fazem passagens; os três blocos locais não são campos de roteiro instalados automaticamente.

## Escolha a ligação

Use um elemento comum: contorno do rio no mapa e no diagrama; objeto real e sua versão em corte;
uma forma de documento e a área que ela descreve. A ligação deve ajudar a compreender identidade,
localização ou transformação. Um efeito de passagem sem relação semântica é uma opção de montagem,
mas não deve ser contado como demonstração da nova ideia.

Defina o ponto de correspondência, sua posição, escala e orientação nos dois planos. Decida se é um
corte de correspondência, uma transformação contínua ou uma aproximação que preenche a tela. Não use
morph se a mudança de forma sugerir causalidade ou evolução histórica que não foi estabelecida.

## Construção

1. **Preparar a saída:** deixe o elemento comum numa posição onde possa ser reconhecido. Termine a
   leitura da cena antes de deslocá-lo; a saída não deve interromper a conclusão da frase.
2. **Limpar:** retire títulos e efeitos temporários que pertencem à cena anterior. A legenda acompanha
   a narração, mas carimbos e símbolos não podem atravessar por acidente.
3. **Fazer a ponte:** mantenha o ponto comum durante a troca. Se houver câmera e objeto em movimento,
   explique qual é o referencial e teste a soma das transformações. Uma transição deve ter um movimento
   principal; duas câmeras independentes costumam quebrar a continuidade.
4. **Chegar:** termine com uma composição informativa, não num estado transitório bonito porém ilegível.
   A palavra da ideia nova pode marcar a chegada ou a revelação, conforme o plano.
5. **Sustentar:** deixe a nova cena existir antes de iniciar outra passagem. Não use uma cadeia de
   movimentos para evitar o tempo necessário de compreensão.

Para um corte de correspondência, o próprio corte pode ser imediato. Para uma ponte animada simples,
comece com previsão de 350–700 ms e ajuste pela distância/escala. Esse intervalo não vale para uma viagem
geográfica longa, que exige contexto e deve usar a receita de escala. Mantenha a pausa de leitura fora
do orçamento da transição.

## Tipografia, Palito e som

O personagem pode atravessar a ponte se sua continuidade de posição/escala for intencional. Caso ele
volte a aparecer em outro cenário, entre numa posição própria, sem atravessar foto ou legenda. Não
deixe o braço de um gesto anterior sobre um documento recém-chegado.

Uma data ou rótulo pode persistir quando a nova cena ainda se refere à mesma informação. Declare essa
persistência; o resto termina com sua cena. Quem implementa precisa saber qual elemento é compartilhado
e qual é descartável. Evite copiar o texto em duas camadas simultâneas.

Um whoosh suave pode comunicar deslocamento, mas não é obrigatório. Se o movimento termina num contato,
o som pertence ao contato e não ao começo do fade. Evite som duplicado no ponto em que dois clipes se cruzam.

## Ponte com o motor

Os templates atuais fazem suas próprias entradas/saídas. Os blocos `zoom-through-transition`,
`paper-collage-reveal` e outros são fontes de implementação local, não campos aceitos por `Visual`.
Para integrar, declare a vida dos elementos e o intervalo compartilhado, use uma timeline determinística
e termine os objetos da cena anterior. `GSAP.seek()` permite avaliar um instante; callbacks com efeitos
colaterais não garantem que um seek reverso reconstrua a composição.

## Exemplo e aceitação

Mapa da confluência → corte para diagrama preservando a posição dos dois braços e suas cores → câmera
para na área de contato → começa a demonstração de mistura. O diagrama continua identificado como modelo.

- O revisor percebe qual elemento atravessou e qual ideia ele conecta.
- Nenhum carimbo, objeto ou data indesejada persiste após o término de sua cena.
- Entrada/ápice/saída têm contraste e limites seguros; o primeiro frame estável já comunica a ideia nova.
- O mesmo instante tem a mesma composição após seek em qualquer ordem; som não se duplica na emenda.

**Contraprova:** aplicar o mesmo clarão e zoom entre todas as cenas e chamar isso de progressão narrativa.
**Custo previsto:** baixo em corte/transformação; morph/máscaras e composição dupla requerem medição.
