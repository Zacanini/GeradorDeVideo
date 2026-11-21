# ARCHITECTURE.md

Referência viva. O blueprint original está em `PLANO_ESTUDIO_IA_LOCAL.md`; este documento registra
o que **foi decidido** e o que **foi medido**, e prevalece sobre o blueprint quando divergirem.

## Visão geral

```
Windows 11  ← repositório D:\GeradorDeVideo, VS Code, Claude Code / Codex (PowerShell)
└── Docker Desktop (backend WSL2, VM com 10 GB via .wslconfig)
    └── imagem video-studio/studio  (efêmera: `docker compose run --rm`)
        ├── Python 3.11 venv: CLI `studio`, faster-whisper
        ├── Node 22 + HyperFrames CLI
        ├── Chromium + chrome-headless-shell (render determinístico)
        └── FFmpeg/ffprobe estáticos (BtbN n8.0.1)
    volumes:
      D:\GeradorDeVideo → /workspace  (bind: projetos, originais, saídas finais)
      models            → /models     (named volume: modelos Whisper)
      scratch           → /scratch    (named volume: temporários pesados, disco Linux rápido)
```

Fluxo: agente → `.\studio <cmd>` → container → arquivos JSON/MP4 em `projects/<slug>/` → agente lê resumos.

## Decisões (ADR resumidas)

| # | Decisão | Motivo |
|---|---|---|
| 001 | Repositório no D: (Windows), temporários pesados no volume `/scratch` | Uso diário pelo VS Code/Explorer do Windows, sem terminal Linux. Bind de drive Windows é lento para muitos arquivos pequenos; leitura sequencial de vídeo é aceitável. Por isso frames, renders parciais e caches de trabalho ficam em `/scratch` e só os artefatos finais vão para `projects/`. Revisar se as medições mostrarem gargalo. |
| 002 | Containers efêmeros (`run --rm`), sem serviços residentes | 16 GB de RAM: nada deve ficar ocioso ocupando memória. |
| 003 | Uma imagem `studio` na Fase 0 | Simplicidade. Laya, se aprovada no benchmark, terá imagem própria (torch é pesado). |
| 004 | Orquestrador em **Python** (não TypeScript) | Quase toda a lógica (probe, transcrição, candidatos, QC, cache) é Python; Node fica só como runtime do HyperFrames. Elimina build TS e uma segunda linguagem de contratos. |
| 005 | faster-whisper como transcritor principal | Segmentos + palavras + confiança + VAD Silero, controle de modelo. Exporta para o formato de `transcript.json` do HyperFrames. A comparação com `hyperframes transcribe` será registrada abaixo. |
| 006 | Modelo Whisper padrão `large-v3` (CPU, int8) | Escolha do usuário pela qualidade em PT-BR. Configurável por `STUDIO_WHISPER_MODEL`; `large-v3-turbo` será medido como alternativa. |
| 007 | Sem aceleração de GPU | Radeon integrada não é suportada pelo CTranslate2 nem exposta ao Docker no WSL2. Encode com libx264 em CPU. |
| 008 | Laya adiada para Fase 4 | Requer torch + modelo 0.8B por padrão, PT-BR ~0.50 em benchmark próprio do projeto, não reduz tokens por si. Só entra após benchmark com golden set. |
| 009 | Versões fixadas e atualização deliberada | HyperFrames é pré-1.0 com releases quase diárias. |
| 010 | `AGENTS.md` como fonte única; `CLAUDE.md` importa | Evita divergência entre Codex e Claude Code. |
| 011 | Wrappers `.cmd` no host (`.\studio`, `scripts\test.cmd`) + `studio doctor` no container | Host só precisa de Docker. `.cmd` roda em PowerShell sem depender da ExecutionPolicy. |

## Versões fixadas

| Componente | Versão | Onde |
|---|---|---|
| Imagem base | `node:22.23.5-bookworm-slim` | `docker/studio/Dockerfile` |
| FFmpeg/ffprobe | BtbN `n8.0.1-66-g27b8d1a017` (sha256 verificado) | idem |
| Chromium | pacote Debian bookworm | idem |
| chrome-headless-shell | `158.0.8127.36` | idem |
| HyperFrames CLI | `0.9.74` | idem (`HYPERFRAMES_VERSION`) |
| Python | 3.11 (Debian bookworm) | idem |
| faster-whisper | `1.2.1` | `docker/studio/requirements.txt` (lock completo em `requirements.lock`) |

## Riscos conhecidos

- **Desempenho de CPU:** `large-v3` em CPU int8 pode ficar perto ou abaixo do tempo real neste Ryzen 5700U. Medir antes de prometer prazos.
- **RAM:** Chrome headless + FFmpeg + Whisper large-v3 simultâneos podem passar de 8 GB. Pipeline é serial.
- **HyperFrames pré-1.0:** APIs/flags podem mudar entre versões. Atualizar só com teste de fumaça.
- **Disco:** imagens Docker, modelos e `/scratch` ficam no VHDX do Docker no C: (≈60 GB livres); projetos ficam no D: (≈66 GB livres).
- **I/O do bind no D:**: leitura de mídia passa pela ponte Windows→Linux. Medir throughput de leitura com um vídeo real na Fase 1.
- **Alucinação do Whisper** em silêncio ("Obrigado.") e caudas repetidas: filtrar com VAD e silêncio final.
- **Sem TTS local confirmado no HyperFrames** (a voz documentada é HeyGen em nuvem, paga). Relevante só na Fase 3.

## Medições no notebook-alvo (Ryzen 7 5700U, 16 GB, VM Docker 10 GB)

| Medição | Resultado | Data |
|---|---|---|
| Build da imagem `studio` | _pendente_ | |
| `studio doctor` | _pendente_ | |
| Transcrição 2 min PT-BR (large-v3, int8) | _pendente_ | |
| Render 10 s 1080×1920 HyperFrames | _pendente_ | |
