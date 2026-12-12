---
name: producao-video
description: Roteiro único do tema ao pacote final de um vídeo do zero do Universo Palito, ligando as skills e comandos `studio` na ordem certa. Use ao começar qualquer vídeo novo do zero, ou ao retomar um em andamento para saber qual é o próximo passo. Não use para cortes de vídeo longo nem short-polish.
---

# Do tema ao pacote: o processo em uma página

Esta skill só ordena o processo. Cada passo aponta a skill ou o comando que tem os detalhes; não repita
aqui o que elas dizem. Regras e limites vêm do `AGENTS.md` (regras 5, 8, 10, 11).

**Pré-requisito:** o usuário aprovou o TEMA. Sem tema aprovado, proponha e espere. Publicar nunca é do agente.

| # | Passo | Skill / comando | Pronto quando |
|---|---|---|---|
| 0 | Retomar | `AGENTS.md`, `MEMORY.md`, `CHECKPOINT.md`; `.\studio doctor` se houver problema de ambiente | Sabe onde o trabalho parou |
| 1 | Canal e persona | `.\studio canais suggest "tema"`, `canais show <canal>`, `canais caderno <canal>`; skill `universo-palito` | Canal escolhido, voz lida, tema não repete o caderno |
| 2 | Projeto e embalagem | `.\studio brief <slug> --title "..." --canal <canal> --cartao "..." --pergunta "..."` (cartão: linhas separadas por barra vertical; moldes em `canais show`; skill `engajamento-shorts`) | Título-contraste, cartão de conflito e grande pergunta definidos; `plan/script.json` com `retention` |
| 3 | Pesquisa | Fontes rastreáveis (título, editora, URL, data); fato sem fonte não entra | Fontes anotadas |
| 4 | Roteiro em batidas | `studio-ops` (batidas, ferramenta por tipo de frase); `universo-palito`; `engajamento-shorts` (papéis de retenção em `roles`/`cue`/`stamp`, short ou longo); `professor` se for matemática, física ou química | Uma ideia por frase, um visual por ideia, `"channel"` no roteiro, papéis de retenção declarados |
| 5 | Direção | `direcao-audiovisual`: consulta `.\studio repertorio`, escolhe receitas e ações, escreve `plan/direction.json`; `.\studio direcao <slug>` | `estrutura_ok`; lacunas do motor declaradas, não escondidas |
| 6 | Imagens e B-roll | `.\studio broll <slug>`, `.\studio images find` / `fetch` (grátis e sem cadastro, regra 8; registrar `.license.json`) | Todo substantivo concreto falado tem imagem; nada de foto genérica |
| 7 | Voz e quadros | `.\studio narrate <slug>`, `.\studio storyboard <slug>`, `.\studio sync <slug>` | `layout_problems` vazio, `safe_zones.ok` no vertical, `sync` sem alertas |
| 8 | Conferência fala × imagem | skill `revisao-visual` sobre os quadros do storyboard | Cada frase tem o visual certo |
| 9 | Prévia | `.\studio fila add <slug>`; `.\studio fila run` em segundo plano (um trabalhador só) | Prévia leve renderizada |
| 10 | Revisão | `.\studio revisar <slug>` e skill `qualidade-palito`; o revisar confere os papéis de retenção; conferir a folha de quadros; revisão independente conforme `direcao-audiovisual/references/revisao.md` | Veredito limpo + folha conferida + revisão registrada |
| 11 | Correção | Corrigir o roteiro e repetir do passo 7; até 3 rodadas | Limpo, ou espera o usuário (não aprovar na 4ª) |
| 12 | Final | `.\studio fila add <slug> --etapas final,revisar,pacote,leve` | `output/<slug>.mp4`, capa e textos |
| 13 | Entrega | Informar ao usuário: o que saiu, fontes e imagens novas, lacunas e limites. Atualizar `MEMORY.md` e `CHECKPOINT.md` se algo durável mudou | Usuário sabe o que revisar; **nada foi postado** |

## Cuidados que valem em todo o processo

- **Não renderizar sem pedido do usuário** (regra 11); aprovado o tema, a fila cuida da prévia e do final.
- **Download pesado, serviço pago ou rede fora do setup:** peça ok antes (regra 5). Imagens grátis sem cadastro
  são a exceção permitida (regra 8); registre a origem.
- **Lacuna do motor:** se a direção pede uma ação que o repertório não tem, registre em `plan/direction.json`.
  Não escreva no roteiro uma cena que o formato não suporta (ex.: `set` dentro do formato `map`).
  Em vídeos de mapa a câmera é travada na cobertura do mapa (nunca mostra borda vazia; encolhe `span_km` demais) —
  veja `qualidade-palito`; confira a borda nos quadros da prévia.
- **Mapa novo (`map_engine: "v2"`, PADRÃO do contrato desde 2026-12-08; `"v1"` só para reproduzir vídeos antigos):** globo + territórios em peça,
  bandeiras, setas, marcadores com valor/coroa/"?"/X, pódio, mancha que se espalha e clones. Antes de escrever as
  cenas, abra a ficha `studio repertorio --id mapa:v2` (tabela ideia da fala → campo, gerada do contrato) e o
  [estilo das referências](../direcao-audiovisual/references/mapa-estilo-referencias.md). Com `fill_flag`, baixe as
  bandeiras ANTES do storyboard (ele roda sem rede): `$env:STUDIO_NETWORK_MODE='bridge'; .\studio geo flags <slug>`;
  se faltar alguma, o storyboard avisa em `bandeiras_faltando`. A fila PARA no storyboard com `mapa_parado`
  (> 2,5 s sem novidade no mapa), com `mapa_direcao.bloqueios` (país/estado em foco sem estar pintado) e com
  bandeira faltando. Bandeiras iguais (Colômbia/Equador/Venezuela) viram cores sozinhas (`bandeiras_parecidas`).
- **Acabamento do vertical (etapa 3, 2026-12-07; ficha `direcao-audiovisual/references/edicao-estilo-referencias.md`):**
  fotos viram impressões empilhadas sobre o fundo da própria foto, o Palito reage a cada uma, as passagens
  (chicote/meio-tom) e os sons saem sozinhos. O roteiro decide duas coisas: (1) **trilha**: `music_db` entre −18 e
  −20 (a trilha volta nas pausas; −24/−25 deixa o vídeo mudo a cada respiro); (2) **chamada encenada** no fim:
  `cta_box: "comentario"` + `cta_text` (palavra-chave curta que a fala pede para comentar) + `cta_at` (a palavra
  "comenta"), ou `cta_box: "seguir"`.
- **Recurso sem ficha de família:** use o `studio repertorio` por intenção, leia a ação real e deixe
  explícito na revisão que o recurso não teve auditoria. Não presuma que "está no catálogo" é "está validado".
- **Economia de tokens:** não leia transcrições, logs ou vídeos inteiros; use `--json`, resumos e as folhas
  de quadros. Leia só a ficha da família que o tema pede.
- **Sem equipe permanente:** o agente principal produz; um agente independente revisa o escopo entregue.

## Onde estão os detalhes

- Comandos, formatos, cenários e boneco: `studio-ops`.
- Persona, voz, humor e chamada à ação: `universo-palito`.
- Metas de densidade e correção em rodadas: `qualidade-palito`.
- Fala × imagem: `revisao-visual`.
- Receitas, repertório e fichas por família: `direcao-audiovisual`.
- Aulas de ciências exatas: `professor`. Retenção (embalagem e papéis, short e longo): `engajamento-shorts`.
