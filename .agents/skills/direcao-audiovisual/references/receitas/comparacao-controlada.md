# Receita: comparação controlada

**Pergunta:** qual diferença importa, e sob quais condições ela pode ser comparada? **Estado:** cartões
comparativos existem; `motion-comparacao` compara duas suspensões sobre o mesmo obstáculo. Outros
objetos/modelos exigem adaptação. Veja [contrato](../componentes.md). Fontes H1 e L1 em [fontes](../fontes.md).
Para escolher entre oficina, balança, gráfico e a suspensão A/B, leia a
[ficha de mecanismos comparativos](../familias/mecanismos-comparativos.md). Ela descreve ações reais,
condições comparáveis e limitações; a associação à receita não torna os recursos intercambiáveis.

## Preparação

Escolha um eixo por vez: mesma trajetória com obstáculos diferentes, o mesmo objeto em duas condições,
ou fronteira em duas datas. Diga explicitamente se o exemplo é qualitativo, uma medição ou reconstrução.
Escalas, câmera, unidades e ponto inicial devem permitir a comparação. Se variam vários fatores juntos,
a fala precisa assumir essa limitação em vez de sugerir uma causa isolada.

Não transforme opiniões filosóficas em barras de desempenho. Para o Pensador, compare consequências e
perspectivas com a mesma dignidade visual, preservando a abertura da pergunta da persona.

## Desenho em sequência

1. Mostre a condição A com rótulo curto e objeto reconhecível. Fixe a referência, por exemplo uma linha
   de chegada ou a mesma escala geográfica.
2. Execute a ação inteira que interessa e retenha seu estado final. Não corte precisamente no resultado
   que permitiria julgar a diferença.
3. Mostre B com a mesma referência. Uma passagem por corte de correspondência conserva o lugar do objeto.
4. Destaque uma diferença de cada vez: amplitude, caminho, área, duração ou consequência. Dê contexto
   ao número quando ele existir. Rejeite "mais realista" sem evidência específica do que foi observado.
5. Conclua a relação e retire as marcações transitórias. A conclusão não deve cobrir as duas condições.

No wide, duas colunas são uma opção quando os elementos continuam grandes. No vertical, prefira A→B
ou sobreposição com contorno anterior quando duas miniaturas perderiam leitura. A visualização de
referência precisa ser identificada como anterior; uma sombra decorativa pode parecer um terceiro objeto.

Para prever um trecho de 8000 ms, reserve aproximadamente 2500 ms por demonstração e 3000 ms para reconhecer
condições/conclusão. O importante é acomodar a ação completa e sua leitura. Não acelere B para parecer
melhor que A. Em dados temporais, use o mesmo relógio ou declare a mudança de velocidade.

## Personagem, tipografia e áudio

O Palito escolhe ou testa condições conforme a persona. Um gesto alternado ajuda a localizar A/B; apontar
não substitui demonstrar o que mudou. Mantenha o personagem fora do eixo comparado e evite comemorar uma
posição num dilema que deveria permanecer aberto.

Use os mesmos estilos para condições equivalentes. Uma cor saturada e uma versão apagada podem enviesar
a leitura; destaque apenas o fator discutido. Para dados, mostre unidade e base de comparação. Os sons
de cada tentativa devem ter função equivalente; não dê impacto satisfatório só ao lado preferido.

## Ponte com o motor

`visual.kind: "compare"` serve para afirmações/listas em colunas; não instancia duas simulações.
`set.params` só admite os parâmetros declarados no cenário. Uma variante de `oficina-jogo` pode servir
de base para representar mecanismos, mas não existe um campo genérico `condition_a/condition_b`.

Na adaptação, crie duas execuções do mesmo modelo ou dois estados calculados a partir do mesmo conjunto
de parâmetros, e teste a identidade dos eixos. Quando a comparação for histórica, país atual preenchido
não substitui geometria do ano citado. Marque isso como lacuna e use documento identificado se for adequado.

Isole os mundos de A/B também no desenho. Um objeto que sai do painel não deve atravessar o outro e
sugerir uma segunda intervenção. Confira tanto o contato quanto o que acontece depois que o obstáculo
sai do campo; câmera e máscaras são parte da condição de observação.

## Exemplo e aceitação

Em física veicular, uma demonstração qualitativa pode acompanhar roda e carroceria passando pelo mesmo
obstáculo em duas configurações. O desenho explica o mecanismo geral; não comprova o comportamento de um
jogo específico. A fonte do assunto e a identificação de ilustração devem ser preservadas.

- É possível dizer qual condição mudou e quais referências permaneceram iguais.
- O resultado aparece no objeto, e não apenas num título "antes/depois".
- Tempos de reprodução, escalas e unidades não favorecem artificialmente uma condição.
- Em celular, rótulos e diferenças sobrevivem sem depender de ler um parágrafo.

**Contraprova:** duas fotos diferentes de carros usadas para concluir que a física melhorou.
**Custo previsto:** próximo de dois modelos simultâneos se houver tela dividida; versão sequencial pode ser mais leve.
