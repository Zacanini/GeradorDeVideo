# Receita: Palito em experimento

**Pergunta:** o que o personagem faz que ajuda a entender a ideia? **Estado:** gestos e ações específicas
existem; `motion-experimento` implementa pegar/transportar/verter uma garrafa com contato na mão.
Manipular qualquer objeto não existe como capacidade genérica. Veja [contrato](../componentes.md).
Fontes L2 e S3 em [fontes](../fontes.md).
Consulte [experimento e atuação](../familias/experimento-atuacao.md) antes de traduzir a cena em ações:
o laboratório não despeja líquido, o braço das rotinas não é a mão do Guide, e `reach` não é pega genérica.

## Defina a intenção e o papel

Leia a bíblia do canal. O Cientista testa; o Investigador examina uma pista; o Viajante participa como
testemunha de lugar/tempo; o Geek desmonta uma caixa-preta; o Pensador encena consequências sem transformar
uma visão em resposta final. São aplicações das personas oficiais, não novas personalidades.

Escreva um verbo com objeto e consequência: "apoia a régua, compara as marcas e descobre a diferença".
Se retirar o Palito não muda nada na explicação nem na história, a participação provavelmente é decorativa.
Ele pode sair do foco por um momento para preservar a leitura do objeto; protagonismo não exige ocupar
o centro de todos os frames.

## Ação em cinco estados

1. **Intenção:** olhar e postura antecipam o alvo. O objeto precisa existir no espaço em que será usado.
2. **Preparação:** personagem chega à posição, ajusta a mão ou se protege. A preparação vem antes da
   âncora de contato. Se houver trajeto, os pés devem ter tempo para chegar.
3. **Contato:** mão, objeto e resposta se encontram no mesmo instante. Um objeto colado na mão não prova
   que ela pegou um objeto do cenário; a transferência precisa ficar visualmente clara.
4. **Consequência:** o mecanismo responde. Mantenha o resultado visível antes de a reação cômica disputar atenção.
5. **Reação:** pose, olhar ou pausa mostram descoberta, dúvida ou surpresa na dose da persona. Prepare
   a próxima ação ou termine o gesto antes de trocar de cenário.

Para uma ação simples, preveja 500–900 ms de preparação, um contato curto, 1000–2500 ms de consequência e
600–1000 ms de reação. Isso é uma previsão inicial; percurso, peso e tempo de fala podem mudar tudo.
Um gesto que precisa esconder a informação por dois segundos para caber deve ser reposicionado.

## Espaço, movimento e som

Use pontos do cenário com profundidade coerente: chegar atrás da mesa muda oclusão/escala, não só y.
Descreva qual mão atua e qual elemento deve ficar na frente. No vertical, proteja legenda, braço e alvo
ao mesmo tempo. O sorriso não pode contradizer sofrimento/guerra na fala.

Associe um som ao contato quando ele ajudar a lê-lo. Passos já podem vir do canal do boneco; não duplique
uma segunda sequência de passos no canal geral. Um som de material dá mais informação que um impacto
genérico. Deixe explícito o silêncio quando o efeito atrapalharia uma palavra importante.

## Ponte com o motor

`guide.act`, `place`, `spot`, `point_to`, `prop`, `show` e eventos `set` já articulam algumas ações.
`Guide.direct` pode fazer a caminhada aos pontos e reagir a eventos do cenário. O significado de `prop`
continua sendo um objeto textual na mão; não há contrato genérico de agarrar, transferir posse e soltar.
Em `quadro-negro`, a ação `escrever` existe; em `macieira`, `cair` existe. `pegar` só é válido onde o
catálogo o registra, como `motion-experimento`; não o aplique a outros cenários por analogia.

Para ampliar o repertório, implemente alvo/mão/oclusão e relação de tempo como parte da receita. O mesmo
instante deve renderizar igual depois de saltos na timeline. A física do personagem não pode depender
de ele ter visto o frame anterior.

## Exemplo e aceitação

No laboratório, aproximar-se de um recipiente, acionar uma condição, observar a mudança e comparar com
a hipótese. Se a ação ainda não existe no cenário, registre a lacuna e uma alternativa concreta para
o planejamento; não prometa que `guide.act: "think"` realiza o experimento.

- O revisor identifica intenção, contato e reação como acontecimentos distintos.
- O objeto responde no contato correto; mãos não atravessam alvo e braços não cortam texto.
- O efeito comunica a ideia mesmo com o título removido.
- A postura/humor preserva a persona e o tom do assunto; o som reforça a ação sem duplicação.

**Contraprova:** boneco gesticulando na margem enquanto o experimento acontece sem qualquer relação com ele.
**Custo previsto:** gestos atuais são leves; contato e oclusão novos precisam de testes e amostra visual antes de escalar.
