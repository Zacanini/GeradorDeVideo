# video-studio

Estúdio local de produção de vídeo operado por agentes (Claude Code / Codex).
Sem interface web: os agentes usam a CLI `studio`, que roda em Docker.

## Requisitos do host
- Windows 11 com Docker Desktop (backend WSL2 — invisível no dia a dia)
- `%USERPROFILE%\.wslconfig` recomendado: `memory=10GB`, `swap=8GB`, `processors=12` (memória da VM do Docker)
- Nada mais: FFmpeg, Python, Whisper, Chromium e HyperFrames ficam dentro da imagem

## Primeiros passos (PowerShell, na pasta do repositório)
```powershell
docker compose build      # constrói a imagem studio (~2–3 GB, só na primeira vez)
.\studio doctor           # verifica FFmpeg, Chromium, HyperFrames, Whisper e recursos
.\scripts\test.cmd        # roda os testes
```

## Documentação
- `AGENTS.md` — regras para os agentes (fonte única)
- `ARCHITECTURE.md` — decisões, versões, riscos e medições
- `PLANO_ESTUDIO_IA_LOCAL.md` — blueprint original

## Fluxo long-to-shorts
```powershell
.\studio new meu-podcast --source inbox/video.mp4 --rights confirmed
.\studio ingest meu-podcast
.\studio transcribe meu-podcast        # ~1x a duração do vídeo
.\studio candidates meu-podcast        # o agente lê analysis/candidates.md e transcript.txt
# o agente escreve projects/meu-podcast/plan/edit_plan.json
.\studio captions meu-podcast          # legenda precisa só nos cortes
.\studio draft meu-podcast             # MP4 9:16 + SRT + QC em projects/meu-podcast/output/
```
Guia completo para os agentes: `agent-skills/studio-ops/SKILL.md`.

## Estado
Fase 0 concluída. Fase 1 (long-to-shorts) funcionando de ponta a ponta no primeiro vídeo de teste.
