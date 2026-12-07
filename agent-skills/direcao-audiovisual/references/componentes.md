# Componentes executáveis — parte 2

Este documento detalha seis aplicações de referência. Para escolher entre os cenários antigos e novos,
use o [repertório único](repertorio.md). As receitas não estão limitadas aos exemplos abaixo.

Implementação original sobre Sets/Guide/GSAP locais, conferida em 2026-11-27. As seis famílias editoriais
ganharam **uma aplicação concreta cada**; escolher uma família não produz automaticamente uma animação
de qualquer assunto. Use a pergunta da fala para decidir se o modelo serve ou precisa de adaptação.

## Escolha do componente

| Receita / `set.name` | Ações `events[].do` | Parâmetros e limites |
|---|---|---|
| Acervo / `motion-acervo` | `selecionar`, `aproximar` | Exige `visual.file` local com `.license.json`; `roi:[x,y,w,h]` em 0..1, contido na mídia; `rotulo` até 38 caracteres. Retângulo e foto compartilham transformação. Sem traçar rios sinuosos |
| Mecanismo / `motion-fluxo` | `avancar`, `trocar` | `particulas` inteiro 8–96, `seed` inteiro 1–100000, `nome_a/b` até 20 caracteres. Marcadores preservam origem ao cruzar a interface; não é simulação hidrodinâmica nem mapa geográfico |
| Comparação / `motion-comparacao` | `testar` | `amortecimento_a/b` 0,2–8, `rotulo_a/b` até 25 caracteres. Mesmo obstáculo, velocidade e relógio; varia decaimento da carroceria. Modelo qualitativo; não mede um carro/jogo real |
| Escala / `motion-escala` | `girar`, `destacar` | `detalhe` até 32 caracteres. Engrenagens de 12/9 dentes, mesmo passo e rotações opostas proporcionais. Perfil estilizado, sem cálculo mecânico de dentes involutos |
| Experimento / `motion-experimento` | `preparar` → `pegar` → `transportar` → `verter` → `concluir` | Todas obrigatórias, nessa ordem; `quantidade` 0,1–1 controla altura ilustrativa. Pega fixa no braço direito, gargalo/jato na mesma matriz, nível sobe. Sem agarrar qualquer objeto ou física geral de fluido |
| Continuidade / `motion-transicao` | `transformar` | `origem/destino` até 30 caracteres. Mesma confluência esquemática, pivô e identidade de cores em duas vistas. Sem morph arbitrário entre cenas, mapa real ou globo |

Todos aceitam `titulo` até 44 caracteres, com quebra de linha. Parâmetros desconhecidos, NaN, ROI inválida
e ações duplicadas falham antes do render. Na v1 cada ação pode ocorrer **uma vez por cena**; para repetir
um experimento, faça outra cena. Nomes e ações reais: `.\studio motion list`.

Os componentes funcionam em `vertical`/`wide`; continuam inválidos em `map`/`stage`. Títulos ficam fora
da transformação de câmera; os textos ligados ao objeto acompanham seu sistema de coordenadas.

## Traduzir a direção para o roteiro

1. Escolha o componente pelo acontecimento que ele demonstra. Desenhe os estados de partida/chegada e
   posicione a legenda antes de preencher JSON. Na imagem real, confirme o detalhe e a fonte.
2. Escreva `visual.kind:"set"`, `visual.set.name`, `params` e eventos existentes. `file` fica em `visual`,
   não dentro de `set`. A fonte é lida do sidecar, preservando proporção da imagem.
3. Em produção, use `at` com palavra real e inequívoca da narração; a voz resolve o instante. `at` tem
   precedência. Âncora que falta na transcrição provoca erro nos novos componentes, em vez de inventar
   sincronismo. O storyboard antes da voz ainda usa a estimativa.
4. Para demonstração ou timing fixo, use `offset_ms` inteiro local à cena. Ele substitui `offset_s`, que
   permanece só para compatibilidade. Não converta um evento de contato em callback com estado acumulado.
5. No experimento, reserve no mínimo 450 ms de pegar até transportar, 1300 ms de transportar até verter,
   650 ms de verter até concluir; dê tempo adicional para a leitura do resultado. `concluir` encerra o
   enchimento e retorna a garrafa. Intervalos insuficientes são rejeitados.
6. Confira início, contato, ápice e saída em ambos os formatos realmente usados. `studio direcao` valida
   intenção/estrutura; a validação do roteiro e os quadros comprovam implementação/layout, separadamente.

Fragmento para um trecho com narração real:

```json
{"id":"troca","narration":"Duas correntes avançam. A turbulência troca água aos poucos.",
 "visual":{"kind":"set","set":{"name":"motion-fluxo","camera":"static",
   "params":{"nome_a":"Negro","nome_b":"Solimões","particulas":32,"seed":11},
   "events":[{"do":"avancar","at":"correntes"},{"do":"trocar","at":"turbulência"}]}}}
```

### Câmera com destino

`set.camera_moves` é uma lista de movimentos consecutivos. `focus:[x,y]` usa mundo 1920×1080, inclusive
no vertical; confira a projeção, não use coordenadas de tela como alvo. `zoom` é absoluto, entre 0,75–2,5;
`duration_ms` inteiro 1–10000. O destino permanece até o próximo movimento. A câmera transforma cenário e
Palito juntos; cabeçalho fica em overlay. Para evitar soma de movimento decorativo, use `camera:"static"`.

```json
{"camera":"static","camera_moves":[
  {"at":"contato","duration_ms":1000,"focus":[998,480],"zoom":1.35}
]}
```

Sem voz use `offset_ms:1900` no lugar de `at`. Movimentos sobrepostos ou fora da duração da cena falham.
Se o plano precisa retornar ao conjunto, acrescente outro movimento com `focus:[960,500],zoom:1`.
O alvo não garante um enquadramento bom: boneco e textos ainda precisam de conferência no celular.

### Contato do personagem

`reach` calcula o braço direito com dois segmentos e alvo do cenário. `motion-experimento` atualiza o alvo
antes do Guide e aplica a transformação da garrafa **depois** do Guide, usando a mão do mesmo frame.
Isso elimina atraso de um quadro e mantém pega/gargalo no mesmo objeto durante a inclinação. Não use
`guide.prop` para simular que pegou essa garrafa: esse campo tem outro significado no motor.

Fases consecutivas de `reach` mantêm o IK ativo: reiniciar sua entrada entre pegar/transportar/verter
faz a mão voltar à pose de base e produz um salto, mesmo com quadros intermediários aparentemente bons.
Confira também o instante imediatamente antes/depois da troca de fase. A comparação mantém o desenho
de cada condição recortado em seu próprio painel; um obstáculo que saiu de B não pode atravessar A.
Na continuidade da confluência, o rótulo anterior sai antes do próximo entrar, para preservar leitura.

## Galerias, som, custo e cache

```powershell
.\studio motion demo --format vertical
.\studio motion demo --format vertical --render --fps 15 --workers 2
.\studio motion demo --format wide --render --fps 15 --workers 2
.\studio motion compare --render --fps 15 --workers 2
```

Sem `--render`, monta composição e folha HTML. Com ele, exporta vídeo, cópia leve, quadros do MP4 e
manifesto. A galeria tem 42 s (6×7 s), sem voz nova, com efeitos locais escolhidos por evento. A comparação
isola a frase de `correntes` do Encontro das Águas e reutiliza exatamente a mesma voz nas duas versões;
não é a comparação de episódio completo da parte 4. O manifesto identifica início/duração, voz e hashes.

Saídas: `.data/auditorias/motion-parte2/<hash>/`; composições/frames em `/scratch/motion`. `script.json`
e `edit_plan.json` registram reconstrução; os projetos/finais existentes são somente leitura. Cache usa
conteúdo dos parâmetros/mídia/sidecar e código dos componentes, templates, contratos, mix e adaptação.
Repetir sem mudanças retorna `cache:true`. A voz recortada tem cache independente das correções visuais.

Compare custo com mesma duração/fps/resolução/workers, e leia `render_s`/`tempos` no manifesto. Pico do
cgroup é **da sessão inteira do container**, não a RAM exclusiva de cada componente. O benchmark é local,
com render sem GPU; não generalize para máquinas diferentes ou para os efeitos WebGL de Motionsmith.

## Aceitação por evidência

- Testes reais em Chromium cobrem os dois formatos, seek fora de ordem, imagem/ROI, fluxo cruzando,
  rodas no obstáculo, decaimento A/B, pega/gargalo, parâmetros inválidos e enquadramento dos títulos.
- Examine também quadros do MP4: instantâneo HTML não prova que a codificação/exportação ficou correta.
- Declare se houve escuta: trilha AAC presente e mesma voz por hash não comprovam mixagem artística.
- Revisão independente registra o que viu e o que ficou fora da amostra. Isso aprova o componente no
  escopo demonstrado; o próximo roteiro continua precisando de direção e revisão próprias.

Os seis exemplos técnicos completos ficam em [motion-galeria.json](../assets/motion-galeria.json).
São cenas de sete segundos cada, sem narração; o arquivo de acervo pressupõe a mídia do projeto local,
que deve ser substituída por outra fonte registrada se não estiver disponível. A CLI monta a timeline
técnica e usa fixture gerada por código quando essa imagem local falta; não baixa mídia automaticamente.
