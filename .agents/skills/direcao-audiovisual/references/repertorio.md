# Seleção pelo acervo único

O registro executável dos cenários continua em `templates/hyperframes/shared/sets/catalog.json`.
`studio repertorio` é uma projeção editorial desse registro: não duplica ações, parâmetros ou motores.
As seis receitas descrevem problemas de direção; cada receita pode aproveitar vários cenários anteriores
e novos. `references/componentes.md` documenta especificamente os seis exemplos da parte 2.

## Consulte por intenção e depois por recurso

```powershell
.\studio repertorio --receita comparacao-controlada
.\studio repertorio --consulta "gravidade" --formato vertical
.\studio repertorio --id set:pendulo
.\studio repertorio --id set:geometria@circulo
.\studio repertorio --id set:motion-comparacao
```

Uma comparação pode aproveitar `balanca`, `grafico`, `queda-livre`, `oficina-jogo` ou
`motion-comparacao`. A fala decide: massa dos pratos, leitura de curvas, queda ou amortecimento não
são intercambiáveis. Fórmulas, simulações físicas e química também têm orientação na skill `professor`.

O comando retorna ações/parâmetros/pontos diretamente do catálogo executável, associações candidatas
às receitas e exemplos estruturais derivados dos demos existentes. Usa pesquisa textual para localizar;
a avaliação semântica continua com o diretor. Não transforme a primeira coincidência em escolha automática.
`fichas_familia` encaminha à orientação por ação/variante quando já auditada. Comece por
[rios/confluência](familias/rios-confluencia.md) ao explicar encontro de rios ou troca entre correntes.
Os termos de família incluem candidatos antigos e novos na mesma consulta; não alteram o registro executável.
Para comparar respostas, massas encenadas, curvas ou suspensões, consulte
[mecanismos comparativos](familias/mecanismos-comparativos.md) e confira a grandeza que cada recurso representa.
Para revelar um detalhe mecânico ou representar passagem de tempo, leia
[escala e mecanismos](familias/escala-mecanismos.md). O relatório dos recursos do roteiro também
expõe `camera_moves` e as fichas pertinentes, para confrontar a seleção com o que foi escrito.
Para fotos e documentos, [acervo, foco e anotação](familias/acervo-foco-anotacao.md) compara
`visual:image`, `motion-acervo` e o quadro ilustrado `detetive`. `--id visual:image` abre a ficha
projetada do contrato existente; imagem agora também aparece como alternativa na consulta de acervo.
Para alcançar, pegar ou verter, consulte [experimento e atuação](familias/experimento-atuacao.md).
`--id apresentador:reach` lê o contrato GuideBeat; o relatório mostra também as ações manuais do
apresentador, que podem interferir nas reações automáticas do cenário.
Em continuidade, a [ficha compartilhada](familias/continuidade-transicoes.md) distingue os candidatos
executáveis das `referencias_para_adaptacao`. `--id bloco:<caminho-do-lock>` abre a proveniência local;
`pronto_para_roteiro:false` impede interpretar disponibilidade no disco como integração ao motor.
Para lousas e figuras, [matemática visual](familias/matematica-visual.md) compara `formula`, `geometria`
e `quadro-negro` no mesmo catálogo. O relatório expõe também `texts` do Set, junto dos parâmetros/eventos;
texto inicial e `event.text` têm funções diferentes por cenário.
Em [queda e lançamento](familias/fisica-queda-lancamento.md), os dois cenários existentes compartilham
orientação de cinemática. A consulta não converte duração de tela em tempo físico; leia hipóteses e
limitações antes de comparar parâmetros entre cenas.
Para [pêndulo e plano inclinado](familias/fisica-pendulo-rampa.md), abra os dois cenários por intenção
e confronte cada ação com seu cálculo, relógio e escala; energia relativa não é leitura em joules e
uma seta ampliada para leitura não é régua quantitativa de força.
`--id` é o modo de ficha e não pode ser combinado com filtros; assim um formato incompatível não é ignorado.

Leia a ficha dos candidatos e confronte:

1. Qual ação realmente modifica o estado que a fala descreve?
2. A geometria, os dados e a participação do Palito estão implementados nesse recurso/variante?
3. O formato comporta essa cena? `set` continua restrito a vertical/wide.
4. O exemplo precisa de mídia, texto, parâmetros de variante ou tempo adicional?
5. Qual evidência existe, e o que ainda precisa de validação neste episódio?

As fichas são uma base de descoberta. A associação à receita não certifica a representação artística,
um mecanismo físico nem contato com objetos. A ficha declara as lacunas de auditoria dos recursos
anteriores; não atribua a eles a validação recebida pelos seis exemplos novos.

## Entrega no plano e no roteiro

Registre o recurso escolhido, ação, variante/parâmetros, motivo da escolha e limitações em
`implementation_evidence`/`limitations` do plano. Escreva no roteiro os mesmos `set.name`, eventos
e parâmetros aceitos. `studio direcao` mostra `recursos_do_roteiro`, lidos do roteiro real, permitindo
ao revisor conferir a relação entre o plano e o que será executado. Isso não faz a tradução automaticamente.
O relatório inclui parâmetros efetivos e eventos, para distinguir variantes como círculo e Pitágoras.
`studio broll` também passa a mostrar as receitas candidatas das sugestões do catálogo inteiro.

Exemplos retornados não têm narração e usam ms locais para desenvolvimento. Em produção, sincronize
pelas palavras reais da fala e confira o storyboard/prévia. Mídia placeholder exige arquivo local com origem.

## O que ainda deve passar pelas etapas 1 e 2

As etapas foram reabertas por cobertura incompleta do acervo. A ligação inicial inclui os 64 cenários,
mas cada família ainda precisa de revisão editorial e evidência de adequação, sincronismo, legibilidade
e custo; montagem sem erro em Chromium não comprova essas propriedades. Os módulos fora de `set` e
os blocos apenas vendorizados também precisam de integração/avaliação específica. Não adiar essa
orientação de uso para a etapa 3 de acabamento nem declarar o acervo inteiro aprovado por esta consulta.
