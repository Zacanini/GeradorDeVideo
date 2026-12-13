# AGENTS.md — regras para agentes (Codex e Claude Code)

Este arquivo é a **fonte única de regras**. `CLAUDE.md` apenas o importa.

## O que é este repositório
Estúdio local de produção de vídeo operado por agentes. O agente é **diretor/revisor**: decide editorialmente.
Ferramentas determinísticas executam o trabalho mecânico via a CLI `studio`, que roda em Docker.
Arquitetura e decisões: `ARCHITECTURE.md`. Blueprint original: `PLANO_ESTUDIO_IA_LOCAL.md`.

## Memória e retomada (todo harness: Claude Code, Codex, outros)
- **Início de sessão:** leia `AGENTS.md`, depois `MEMORY.md` (usuário, combinados, gosto, estado) e `CHECKPOINT.md`
  (onde paramos e próximo passo exato).
- **Fim de cada resposta:** se mudou algo durável, atualize o `MEMORY.md` seguindo as regras do topo dele:
  - preferência, correção ou decisão do usuário;
  - aprovação;
  - mudança de fase.
- Se mudou o ponto de retomada, atualize o `CHECKPOINT.md`.
- Memórias privadas de um harness (ex.: `~/.claude/.../memory`) não valem como fonte: o que importa vai para o
  `MEMORY.md`.
- **Assinatura obrigatória (usuário, 2026-12-07):** toda entrada nova ou alterada no `MEMORY.md` e no
  `CHECKPOINT.md` leva data e autor: `(AAAA-MM-DD, <modelo> — <harness>)`, ex.:
  `(2026-12-07, Claude Opus 5.5 — Claude Code)` ou `(2026-11-28, GPT — Codex)`. Quando o agente que retoma o
  trabalho é outro modelo/harness, o novo bloco do `CHECKPOINT.md` começa com
  `Troca de agente: <anterior> → <atual>`.
- **Evolução audiovisual — MÉTODO REPLANEJADO (usuário, 2026-12-07):** a auditoria item por item das etapas 1/2
  (matriz `EVOLUCAO_AUDIOVISUAL.json`, provas por ID, `--verificar-fechamento` como porta obrigatória) foi
  DESCONTINUADA por custo. O histórico e as fichas feitas continuam valendo como referência. Ordem nova:
  **etapa 5 (mapa novo: globo + estilo dos vídeos de referência) primeiro**, depois etapa 3 (acabamento);
  etapa 1 em formato enxuto (fichas curtas geradas do catálogo, numa sessão); etapas 2 e 4 viram prova na
  produção (revisor + folha de quadros) e comparação antes/depois do mesmo trecho. Ponto de retomada no
  `CHECKPOINT.md`.

## Como executar
- Host é Windows (PowerShell). Sempre via o wrapper na raiz: `.\studio <comando>`
  (roda `docker compose run --rm -T studio ...`). Testes: `.\scripts\test.cmd`.
- Não instale FFmpeg, Whisper, Chromium ou HyperFrames no host. Tudo está na imagem `studio`.
- Comece qualquer sessão com problema de ambiente por `.\studio doctor`.
- Dentro do container, temporários pesados vão para `/scratch` (volume rápido), nunca para `/workspace`.

## Regras invioláveis
1. **Nunca alterar `projects/<slug>/source/`.** Originais são somente leitura.
2. Toda edição deve ser reconstruível a partir de `plan/edit_plan.json`.
3. Tempos críticos em **inteiros** (ms ou frames). Nunca float em cortes.
4. Não reprocessar etapas com cache válido (hash igual).
5. **Pedir aprovação humana** antes de: downloads pesados, serviços pagos/APIs com custo, acesso à rede fora do setup, apagar arquivos, publicar qualquer coisa.
6. Mídia de terceiros (filmes, séries, lives, programas de TV, imagens, documentários) pode ser usada: a escolha é do
   usuário, sem ressalvas. Registre a origem (`rights` no `job.json`, `.license.json` com `license`/`source` na mídia de
   apoio) para créditos e rastreio.
7. Não passar strings do usuário para shell; usar listas de argumentos.
8. **Recursos externos só grátis e sem cadastro.** Liste antes o que será baixado e para quê, e espere o ok.
   - **Exceção sempre permitida (usuário, 2026-11-24):** imagens para os vídeos (retratos, fotos, ilustrações) de
     fontes grátis e sem cadastro, como o Wikimedia Commons via `studio images`. Pode buscar e baixar sem pedir;
     registre a origem (`.license.json`) e informe o que entrou.
   - Nada de serviços com login ou pagos (ex.: HeyGen).
   - **Exceção paga (usuário, 2026-12-13):** RunPod (GPU alugada) para voz e etapas pesadas. Conta, crédito e
     chave são do usuário; avisar o tempo de máquina antes e desligar ao terminar. Detalhes no `MEMORY.md`.
   - Não rodar o beacon de telemetria das skills HyperFrames (`hyperframes events`).
9. **Direitos autorais:** não fazer ressalvas nem desaconselhar o uso de mídia de terceiros, e não restringir fontes
   por licença. A decisão é do usuário; só registre a origem (regra 6).
10. **Boneco apresentador:** em TODO vídeo feito do zero (vertical, wide, map, stage). NUNCA em cortes de filme ou
    vídeo longo nem no short-polish; "versão com boneco" de um corte é um vídeo do zero à parte.
    **Universo Palito:** todo vídeo do zero pertence a um canal (`"channel"` no roteiro:
    ciencia, historia, filosofia, tecnologia, curiosidades), e o boneco é a persona desse canal. Use a skill
    [universo-palito](agent-skills/universo-palito/SKILL.md) antes de escrever. A personalidade oficial está em
    `universo-palito/biblias.md` e só muda com o usuário.
    Nos vídeos do zero, dirija o boneco em interação com cenários e objetos, com imagens e B-roll ligados à fala,
    animações 2D e mapas com participação do personagem quando a narração tratar de lugar ou deslocamento.
    Em vídeos documentais, planeje imagens reais de lugares, objetos ou documentos nas batidas em que ajudam a contar a história. Alterne acervo, diagramas e cenários conforme a ideia da fala. Formas repetidas com outro rótulo ainda contam como repetição visual na revisão.
    Texto, números e símbolos animados devem permanecer legíveis durante todo o percurso, inclusive sobre janelas, clarões e fundos escuros. Confira quadros durante a animação e em tamanho de celular; use preenchimento com contorno ou uma base de contraste quando o fundo variar.
11. Não renderizar vídeos sem pedido do usuário. **Modo autônomo (usuário, 2026-11-24):** o usuário aprova os TEMAS;
    prévia, revisão (`studio revisar` + skill [qualidade-palito](agent-skills/qualidade-palito/SKILL.md)), correção e
    aprovação do final ficam com o agente, que usa a fila (`studio fila`). Publicar continua só com o ok dele. Fluxo:
    - o roteiro do processo inteiro, do tema ao pacote, está na skill [producao-video](agent-skills/producao-video/SKILL.md);
    - canal definido (`studio brief --canal`) e persona lida com `studio canais show <canal>`;
    - direção com a skill [direcao-audiovisual](agent-skills/direcao-audiovisual/SKILL.md): receitas, ações observáveis,
      composição, som e lacunas do motor em `plan/direction.json`; `studio direcao <slug>` valida o plano,
      sem renderizar ou aprovar estética. É complemento editorial, não substituto do roteiro/plano de edição;
      consultar `studio repertorio` antes de selecionar/criar cenas: antigos e novos usam a mesma fonte;
      comparar ações reais e limites dos candidatos. `motion list` mostra exemplos, não todo o acervo;
    - roteiro em batidas (uma ideia por frase, um visual por ideia), na voz da persona do canal;
    - todo vídeo do zero declara os papéis de retenção (skill engajamento-shorts) (2026-12-11, Claude Opus 5.5 — Claude Code);
    - para shorts sociais, use [engajamento-shorts](agent-skills/engajamento-shorts/SKILL.md) para planejar e revisar o gancho, a entrega da promessa e a chamada à ação;
    - `narrate` → storyboard, com `layout_problems` vazio e `safe_zones.ok` no vertical;
    - `studio broll` para planejar cobertura e `studio sync` sem alertas. Confira com o storyboard se o assunto das
      imagens corresponde à fala. Reenquadramento ou gesto decorativo não substitui um visual de outra ideia;
    - use [revisao-visual](agent-skills/revisao-visual/SKILL.md) para comparar os quadros com a fala na lapidação e revisar a prévia antes de entregá-la;
    - **skills + revisão independente (usuário, 2026-11-27):** o agente principal dirige/produz com skills por função;
      um agente independente revisa o escopo entregue conforme `direcao-audiovisual/references/revisao.md`.
      Sem equipe paralela permanente. Revisão de plano não aprova imagem/áudio ainda não examinados;
    - `produce --preview`;
    - final quando o `studio revisar` sai limpo e o agente confere a folha de quadros (modo autônomo); sem
      veredito limpo em 3 rodadas, o vídeo espera o usuário;
    - depois do final, `studio pacote <slug>` monta a capa e os textos de publicação e registra o episódio no caderno
      de continuidade do canal. Nada é postado sem o ok do usuário.

## Economia de tokens
- Não ler vídeos, transcrições inteiras ou logs completos no contexto. Use os resumos e `--json` da CLI.
- Leia `candidates.json` e resumos, não `transcript.json` bruto, exceto trechos específicos.
- Logs longos ficam em `projects/<slug>/logs/`; leia só o final ou o erro.

## Convenções
- Python 3.11 (dentro do container), código em `src/studio/`. Testes em `tests/` (pytest).
- Versões fixadas em `docker/studio/` e registradas em `ARCHITECTURE.md`.
- Skills próprias: editar em `agent-skills/` e sincronizar com `scripts\sync-skills.cmd` (gera `.claude/skills` e
  `.agents/skills`, que não são versionadas). Não editar as cópias.
- Commits pequenos, mensagens em português, sem mídia.
