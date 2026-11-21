# Blueprint — Estúdio de vídeos com IA, operado por Claude Code ou Codex

**Estado:** documento de arquitetura, não implementação. **Objetivo:** monetizar produção e edição de vídeos, começando por fluxo local sem dashboard próprio. **Data do planejamento:** 2026-11-21.

## 1. Visão e restrições

Três fluxos:
1. `long-to-shorts`: um vídeo longo -> análise, candidatos com início/fim, seleção, edição de múltiplos shorts profissionais.
2. `short-polish`: um vídeo curto -> edição profissional preservando mensagem e intenção.
3. `brief-to-video`: prompt + referências autorizadas -> pesquisa, roteiro, storyboard, assets, voz, motion design, MP4.

A entrada humana é conversacional via Claude Code/Codex. Não implementar painel web, SaaS, autenticação, banco de dados externo ou fila distribuída no MVP. Renderização, arquivos, cache e logs locais. O agente decide editorialmente, mas ferramentas locais determinísticas executam tarefas mecânicas. Um único agente edita um projeto por vez; evitar alterações simultâneas nos mesmos arquivos.

**Princípios:** editável, não destrutivo, reprodutível, retomável, orçamento explícito, proveniência de mídia e revisão humana antes de publicar. O agente nunca deve publicar, gastar créditos/API, baixar mídia protegida ou usar voz/imagem de terceiros sem autorização.

## 2. Stack inicial proposta

| Camada | Ferramenta | Papel | Momento |
|---|---|---|---|
| Agente | Claude Code ou Codex | Brief, escolha de candidatos, decisões criativas e revisão | MVP |
| Motor audiovisual | FFmpeg + ffprobe | Cortes precisos, remux, áudio, proxies, medições | MVP |
| Composição | HeyGen HyperFrames (CLI, Skills) | Animações, títulos, legendas e vídeo final editável em HTML | MVP |
| Transcrição | Faster-Whisper (CPU INT8), avaliar transcrição nativa HyperFrames | PT-BR com timestamps, detecção básica de blocos | MVP |
| Cena | PySceneDetect | Transições, cortes e pontos visuais de mudança | MVP ou v1.1 |
| Processamento Python | PyAV (opcional) | Frames e timecodes, integração com mídia | Conforme teste |
| Decisões locais | Laya (opcional) | Classificação e score de trechos depois de benchmark | v1.1+ |
| Voz | Kokoro TTS via HyperFrames, avaliar voz PT-BR | Narração local quando necessário | v2 |
| Geração de imagem/vídeo | Provider externo opcional, ou acervo próprio/licenciado | Suprir imagens e takes inviáveis localmente | v2 |
| Research | Ferramentas de busca do agente, com citação e licença | Apuração e fact-check | v2 |

**Importante:** HyperFrames já possui transcrição, áudio, TTS, tratamento de imagem e Skills. Antes de duplicar, testar a API/CLI nativa. `faster-whisper` é alternativa ou complemento, não instalar dois pipelines iguais sem justificativa. Para português, **não** usar Whisper `small.en`; configurar modelo multilíngue e `language=pt`. A CLI HyperFrames documenta `--model small --language pt`.

**Laya:** decisão estruturada, não modelo de edição criativa. Seu `Agent()` padrão na linha 0.5 usa leitor 0.8B, que pode ser pesado neste notebook. Avaliar checkpoint multilíngue menor e CPU/ONNX. Não chamar Laya em cada frame; testar contra heurísticas simples e contra o julgamento do agente. Seu uso não reduz tokens automaticamente.

## 3. Estrutura de repositório

```text
video-studio/
├── README.md                         # Guia de setup, quickstarts e limites
├── AGENTS.md                         # Instruções para Codex; fonte de regras
├── CLAUDE.md                         # Instruções para Claude Code e link ao AGENTS.md
├── ARCHITECTURE.md                   # Decisões, limites e fluxo dos dados
├── package.json                      # CLI Node e versões fixadas de dependências
├── pyproject.toml                    # Dependências Python fixadas em lockfile
├── .env.example                      # Configuração sem segredos
├── .gitignore                        # Excluir mídia pesada, modelos e credenciais
│
├── agent-skills/                     # Fonte versionada das Skills CUSTOMIZADAS
│   ├── ingest-video/SKILL.md
│   ├── find-highlights/SKILL.md
│   ├── edit-short/SKILL.md
│   ├── edit-long/SKILL.md
│   ├── make-from-brief/SKILL.md
│   └── video-qc/SKILL.md
├── .agents/skills/                    # Skills instaladas para Codex (gerado/sincronizado)
├── .claude/skills/                    # Skills instaladas para Claude (gerado/sincronizado)
│
├── config/
│   ├── presets/                       # podcast-shorts, talking-head, explainer etc.
│   ├── brands/                        # fontes, paletas, áreas seguras, logos autorizados
│   ├── providers.example.json         # ordem e limites de provedores
│   ├── editorial-rules.md             # originalidade, qualidade, política de cortes
│   └── render-profiles.json           # 1080x1920 e 1920x1080, fps, codec, áudio
│
├── src/
│   ├── cli/                           # Node/TypeScript: studio doctor/new/run/resume/qc
│   ├── orchestrator/                  # estados das etapas, checkpoints, retries, manifest
│   ├── contracts/                     # JSON Schema de entrada/saída entre ferramentas
│   ├── adapters/                      # abstração HyperFrames, FFmpeg, transcription, Laya
│   ├── render/                        # conversão edit_plan -> composição HTML e MP4
│   └── python/video_tools/
│       ├── probe.py                    # ffprobe, metadados, duração, resolução
│       ├── proxy.py                    # áudio e vídeo em baixa resolução
│       ├── transcribe.py               # texto + segmentos + palavras + timestamps
│       ├── silence.py                  # silêncios / VAD se necessário
│       ├── scenes.py                   # detecção de cenas
│       ├── candidates.py               # janela de candidatos + sinais heurísticos
│       ├── frames.py                   # contato de frames/keyframes candidatos
│       ├── audio.py                    # loudness, normalização, denoise leve
│       ├── rank_laya.py                # integração opt-in e abstinência
│       └── qc.py                       # checagens automáticas
│
├── templates/
│   ├── hyperframes/                  # composição-base e templates de legenda
│   ├── motion/                       # títulos, zoom, cards, lower-thirds
│   └── storyboards/                  # formatos de roteiro / storyboard
│
├── library/                           # somente mídia própria, licenciada ou com licença
│   ├── music/  ├── sfx/  ├── fonts/  ├── luts/  └── broll/
├── projects/                          # cada projeto é isolado e NÃO versionado em Git
│   └── <slug>/
│       ├── brief.md
│       ├── source/                     # original intacto e referências autorizadas
│       ├── analysis/                   # transcrição, cenas, metadados, candidatos
│       ├── plan/                       # decisões humanas/LLM, EDL, roteiro, storyboard
│       ├── assets/                     # arquivos reutilizados/gerados + proveniência
│       ├── composition/                # HTML/JS/HyperFrames e timeline editável
│       ├── previews/                   # prévias leves
│       ├── output/                     # MP4 final, SRT, thumbnail
│       └── logs/                       # cada etapa, custos, QA, falhas e retries
│
├── tests/
│   ├── fixtures/                       # material próprio para teste de 30–90 s
│   ├── contracts/                      # validações JSON Schema e duração/timecode
│   ├── integration/                    # execução real de FFmpeg/HyperFrames
│   └── editorial/                      # golden set anotado por humano
└── scripts/
    ├── setup.ps1                       # Windows, com detecção de versões
    ├── doctor.ps1                      # Node, Python, FFmpeg, RAM/disk e modelos
    └── sync-skills.ps1                 # copies de agent-skills para os dois harnesses
```

**Nota:** `.agents/skills`, `.claude/skills` e HyperFrames Skills devem ser instalados conforme o manual de cada ferramenta. `agent-skills` guarda as suas Skills próprias, sem sobrescrever as publicadas pelo HyperFrames. Evitar symlinks obrigatórios no Windows: sincronizar cópias por script pode ser mais robusto.

## 4. Contratos de dados (independentes do agente)

Cada etapa trabalha com arquivos versionados e reproduzíveis; o agente não precisa ler mídia completa novamente. Definir JSON Schemas para:

- `job.json`: `id`, `mode`, `language`, `input_paths`, `references`, `output_profile`, `style_preset`, `budget`, `rights_confirmed`, `status`.
- `media.json`: duração, tracks, sample rate, codec, resolução, fps, hash SHA-256 do source.
- `transcript.json`: transcrição por frases e palavras com `start_ms`, `end_ms`, texto, confiança se disponível, `speaker` opcional.
- `scenes.json`: cortes/fades com timecodes, frames exemplares.
- `candidates.json`: ID, início/fim, texto, contexto antes/depois, motivo, score **explicável** e status aprovado/rejeitado. `laya` nunca decide sozinho a publicação.
- `edit_plan.json`: lista de clipes com source e in/out (ms), formato, canvas, transformações, overlays, captions, fades, voz, música, volume, direitos.
- `qc.json`: resultado dos testes de técnica e revisão editorial.
- `manifest.json`: checksum dos insumos, versões, comandos, perfil, tempo de processo, custos externos e arquivos gerados.

**Invariantes:** nunca alterar `source/`. A edição é reconstruível a partir do `edit_plan`. Guardar timecodes em inteiros (ms ou frames), não em floats para operações críticas. Definir conversão tempo→frame com fps racional. Qualquer comando externo deve validar caminho e argumentos; evitar injetar strings arbitrárias do usuário em shell.

## 5. Pipeline A — long-to-shorts (PRIORIDADE MVP)

1. `intake`: validar mídia e direitos -> `ffprobe` -> gerar vídeo proxy e áudio PCM.
2. `understand`: transcrição PT-BR, pausas, cenas, amostras de frames; salvar cache pelo checksum.
3. `propose`: produzir janelas de 20–90 s considerando frase completa, pergunta/resposta, gancho, clímax, clareza sem contexto e variedade temática. Pré-lista pode combinar heurísticas com Laya **se calibrado**.
4. `select`: Claude/Codex recebe apenas resumo + top 8–20 candidatos + evidências; escolhe 3 melhores e registra justificativas/risco de descontextualização.
5. `plan`: ordenar os blocos, remover pausas sem destruir sentido, indicar 9:16, enquadramento, legendas, títulos, B-roll; aprovar roteiro do corte.
6. `draft`: cortes FFmpeg, legendas e animação HyperFrames, música autorizada, tratamento visual e sonoro.
7. `preview`: render rápido 540/720p, snapshots em 0%, 25%, 50%, 75%, 100%; revisão humana de erros de legenda e sentido.
8. `final`: 1080×1920 quando possível, QC, MP4 final, SRT, texto de descrição e relatório de cortes.

### Critérios editoriais sugeridos

- **Gancho inicial:** começar com mensagem contextualizada, não clickbait enganoso.
- **Clareza autônoma:** o corte faz sentido sem assistir ao vídeo longo.
- **Fidelidade:** não alterar o significado por rearranjos, nem inventar falas.
- **Ritmo:** retirar silêncio excessivo sem cortar respiração ou palavras.
- **Legibilidade:** legendas corretas e dentro de área segura, sem cobrir o rosto.
- **Variedade:** não exportar três cortes quase iguais.
- **Melhores momentos ≠ viral garantido**; medir retenção e taxa de aprovação do editor depois.

## 6. Pipeline B — short-polish

1. Descoberta do conteúdo com transcrição, visual, enquadramento, áudio e estilo de referência.
2. Identificação do problema: pausas, enquadramento, iluminação, ruído, falta de gancho, legibilidade.
3. `edit_plan.json` com operações determinísticas e justificadas.
4. Draft e comparação lado a lado com original.
5. Render + QC. Evitar efeitos gratuitos: edições profissionais podem ser discretas.

## 7. Pipeline C — brief-to-video (FASE 3)

1. Pesquisa e apuração com fontes rastreáveis, data e licença de cada asset externo.
2. Roteiro, storyboard por cenas e proposta visual.
3. Aprovação editorial; geração/busca de imagens/vídeos com teto de créditos.
4. Narração Kokoro em português mediante avaliação da naturalidade; alternativa remota autorizada quando necessário.
5. HyperFrames para motion, gráficos e legendas, mixagem de áudio e exportação.
6. QC, créditos/licenciamento, checagem de fatos e exportação.

## 8. Orquestração e economia de tokens

Agente é **diretor/revisor**; ferramentas locais executam tarefas de custo previsível. O agente não deve rodar shell para cada frame, nem processar falas inteiras repetidamente.

- `studio ingest` -> cria `analysis/*`, sem chamada LLM obrigatória.
- `studio candidates` -> calcula/features, entrega candidatos e resumo (sem vídeo inteiro no contexto).
- `studio draft --plan ...` -> execução determinística, sem LLM.
- `studio qc` -> relatório estruturado com anomalias e snapshots.
- `studio resume` -> retoma de checkpoints, ignora etapas cacheadas com hash igual.
- limitar tokens por etapa (resumo de transcrição em chunks + top candidatos). Logs extensos ficam em arquivo; agente recebe somente excertos úteis.
- gerar frame contact sheets de **candidatos**, não milhares de frames do vídeo completo.
- comparar Laya vs. regras heurísticas e agente em conjunto rotulado por humano, medindo precisão, recall, tempo CPU, memória e tokens realmente economizados. Só integrar ao fluxo principal se vantagem for medida.
- expor `--dry-run`, `--budget`, `--local-only` e `--require-approval` em toda operação de custo ou efeito externo.

## 9. Qualidade automática e segurança

**Técnica:** MP4 reproduzível, codec suportado, duração esperada, vídeo sem frames pretos indevidos, áudio sem clipping, medição de loudness, legendas dentro de safe-zone, ausência de fonte/mídia ausente, sincronização de voz/legenda, perfil 9:16 ou 16:9 e fonte original intacta.

**Editorial:** não publicar automaticamente; revisão de fatos, direitos autorais, música licenciada, voz consentida e fidelidade da fala. Referências servem para estilo, não para copiar comerciais ou clipes de terceiros. Separar áudio, thumbnails, assets e logs de licenciamento.

**Segurança técnica:** dependências fixadas e verificadas, comandos sem `shell=True` com strings não confiáveis, desabilitar scripts remotos automáticos fora de setup, confirmar antes de acesso à rede, download, geração paga, remoção de arquivos e publicação.

## 10. Desempenho e hardware inicial

Notebook previsto: Ryzen 7 5700U, Radeon integrada e 16 GB RAM. Executar primeiro transcrição `small` multilíngue em CPU INT8, proxies e render curto. Medir RAM/tempo com vídeos de 2, 10 e 45 min. Não depender de geração local de vídeo por difusão ou renderizações intensas 4K para atingir MVP. Prévia 540/720p, render final 1080p; processamento serial e cache em disco. O `laya.Agent()` padrão pode disputar RAM com transcrição e navegador de renderização: carregar sob demanda e descarregar, ou desabilitar.

## 11. Roadmap com gates de aceite

**Fase 0 — Fundação**: Node/Python/FFmpeg/HyperFrames funcionando; Skills para ambos os agentes; pasta de projeto; `doctor`; 10 s de vídeo simples gerado em MP4; `AGENTS.md`/`CLAUDE.md` alinhados.

**Fase 1 — MVP monetizável**: vídeo de 10–45 min -> transcrição PT-BR -> seleção explicável de 3 cortes -> 3 drafts verticais -> correções pelo agente -> 3 MP4 + SRT + manifest. Repetir o mesmo projeto sem reprocessar transcrição. Testar 3 vídeos próprios/licenciados.

**Fase 2 — Acabamento**: templates reutilizáveis, legendas com 2–3 estilos, áudio equilibrado, crop guiado por rosto quando viável, tratamento leve de cor, B-roll licenciado, side-by-side e QC.

**Fase 3 — Produção do zero**: pesquisa, roteiro, storyboard, narração PT-BR, motion design HyperFrames e fontes de mídia opcionais com controle de licença/créditos.

**Fase 4 — Otimização**: benchmark de Laya na seleção; biblioteca de exemplos anotados, A/B de templates, métricas de produtividade/qualidade. Só adicionar UI se o gargalo for realmente a interação no terminal.

## 12. Critérios para primeiro teste real

- Input: um vídeo próprio de 15–30 minutos com fala em PT-BR.
- Output: 3 versões verticais de 25–60 segundos, com legendas revisáveis, títulos, normalização de áudio e bordas seguras.
- O agente oferece opções de trechos antes da renderização final.
- `candidates.json` explica por que cada trecho foi escolhido.
- Nenhum pixel ou áudio do source é alterado.
- Após mudar só legenda/título, transcrição e análise são reutilizadas do cache.
- `studio doctor`, `studio resume` e `studio qc` funcionam em Windows PowerShell.
- A saída contém `final.mp4`, `captions.srt`, `edit_plan.json`, `qc.json`, `manifest.json`.

## 13. Instrução inicial para agente implementador

> Você é o engenheiro responsável por implementar um estúdio local de edição e criação de vídeos operado por Claude Code e Codex. Leia integralmente `PLANO_ESTUDIO_IA_LOCAL.md`. Não faça frontend/dashboard. Faça primeiro um inventário do ambiente Windows (Node, Python, FFmpeg, HyperFrames, espaço livre, RAM), valide os comandos e versões atuais nos READMEs oficiais, e escreva `ARCHITECTURE.md` com riscos e contratos. Implemente apenas a Fase 0 e o primeiro teste ponta a ponta da Fase 1; não tente implementar todos os modos de uma vez. Use FFmpeg/ffprobe, HyperFrames e uma transcrição PT-BR com resultados em JSON. Instale as Skills compatíveis nos dois harnesses, preserve os originais, escreva testes para timecodes/planos e reporte métricas de tempo e memória. Laya é opcional e deve passar por benchmark antes de entrar na seleção. Peça aprovação antes de downloads pesados, serviços pagos, pesquisa externa ou ações destrutivas. Ao final, entregue comandos para `doctor`, ingestão, seleção, preview, renderização e QC, documente falhas e mantenha retomada por cache/hash.

## 14. Fontes principais para validação no setup

- HyperFrames: https://github.com/heygen-com/hyperframes
- HyperFrames com Codex: https://github.com/heygen-com/hyperframes/blob/main/docs/guides/with-codex.mdx
- Laya: https://github.com/NandhaKishorM/laya
- HyperFrames captions: https://github.com/heygen-com/hyperframes/blob/main/skills/hyperframes/references/captions.md
- Faster-Whisper: https://github.com/SYSTRAN/faster-whisper
- PySceneDetect: https://github.com/Breakthrough/PySceneDetect
- FFmpeg: https://ffmpeg.org/documentation.html

**Observação:** toda afirmação de desempenho, consumo de memória, compatibilidade e qualidade deve ser medida no notebook-alvo, não inferida de benchmark de outro computador.
