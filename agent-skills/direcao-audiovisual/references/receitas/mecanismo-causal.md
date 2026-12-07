# Receita: mecanismo causal

**Pergunta:** o que provoca a mudança que a fala descreve? **Estado:** cenários específicos existem;
não há motor genérico de mecanismos. `motion-fluxo` implementa o exemplo qualitativo de troca entre
correntes; veja [parâmetros e limites](../componentes.md). Fontes H3 e L1 em [fontes](../fontes.md).

## Escolha e modelo

Use quando o verbo é misturar, comprimir, transportar, bloquear, transferir ou outro processo. Escolha
primeiro o fenômeno e a relação; depois o desenho. Uma cadeia de círculos com nomes pode comunicar
etapas, mas não mostra necessariamente como um fluido se move ou uma suspensão responde.

Escreva a simplificação física/editorial: o que o modelo representa e o que omite. Uma demonstração
qualitativa não deve mostrar velocidade, força ou temperatura com números inventados. Se a simulação
for quantitativa, declare entradas, unidades, equação e fonte. Evite atribuir o comportamento ilustrativo
a um produto real sem evidência do assunto.

## Estados e coreografia

1. **Condição inicial:** estabeleça objetos, fronteiras, caminho e estado. A aparência antes da intervenção
   deve ser comparável à de depois. Se o público precisa olhar um detalhe, aproxime antes de a ação começar.
2. **Intervenção:** faça uma ação inequívoca na âncora da fala. Nomeie a propriedade que muda. Preserve
   as demais condições necessárias para interpretar o resultado.
3. **Resposta:** anime o efeito no objeto, não apenas um indicador ao lado. Numa roda, diferencie pneu,
   eixo e carroceria; num fluxo, os marcadores acompanham a água, não a câmera.
4. **Leitura:** deixe o resultado estável por tempo suficiente para comparar com o começo. Sobreponha
   uma referência anterior discreta apenas se isso ajudar, sem criar duas cenas competindo.
5. **Conclusão:** mostre o efeito que sustenta a frase e retire elementos transitórios antes da próxima ideia.

Como previsão inicial para um plano de 6000 ms: 0–1000 estabelecer; 1000–2000 intervenção; 2000–4500 resposta;
4500–6000 leitura. Redistribua com a narração real. O contato/resultado pode precisar cair na palavra-chave,
portanto a preparação começa antes dela. Não comprima a fase de leitura para encaixar um efeito extra.

## Composição, personagem e som

Preserve o referencial: uma borda fixa, eixo ou contorno dá escala ao movimento. Vetores podem indicar
direção e sentido; a largura de setas não deve sugerir valores que não foram definidos. Use cor junto
de posição ou padrão para distinguir os agentes. Na aproximação, mantenha a legenda fora da área causal.

O Palito pode provocar a mudança quando fizer sentido na persona; caso seja observador, sua reação segue
o resultado. Não aumente seu tamanho a ponto de esconder o único contato importante. O som deve corresponder
à ação/material ou ser explicitamente uma marca didática; um fluxo lento não pede explosões cômicas.

## Ponte com o motor e lacunas

Use `set.name`, `params` existentes e `set.events` do catálogo. Em `confluencia-rio`, `sedimentos`, `fluxo`
e `misturar` têm ações próprias. `temperatura` e `densidade`, no modo de propriedades atual, revelam rótulos:
isso não implementa uma demonstração desses fatores. O fluxo e os redemoinhos atuais também não autorizam
afirmar que cada partícula cruza corretamente de uma corrente para a outra.

Na adaptação, calcule posições pelo tempo absoluto. Defina trajetórias sem estado acumulado e com seed
quando houver variação. Verifique o mesmo instante após seek crescente, decrescente e isolado. Encontre
no script a palavra de cada `event.at`; `offset_s` existente é uma compatibilidade do motor, não licença
para escrever cortes críticos em float no plano de direção.

## Exemplo e aceitação

Encontro das Águas: mostrar as duas correntes → destacar uma região de contato → acompanhar marcadores
de origem identificável atravessando a interface num modelo qualitativo → afastar para localizar essa
troca no percurso. Permanecer distinguível não significa uma barreira impermeável.

- O espectador identifica a intervenção e vê sua consequência no objeto/processo.
- Um marcador mantém identidade suficiente para acompanhar seu percurso.
- Mudanças do modelo estão coerentes com a narração e com a simplificação declarada.
- Textos, efeitos e trajetória do Palito deixam o contato visível em celular.

**Contraprova:** trocar "temperatura" por "densidade" no mesmo retângulo sem alterar o fenômeno.
**Custo previsto:** baixo/médio para SVG determinístico; física/WebGL novo exige benchmark antes da adoção.
