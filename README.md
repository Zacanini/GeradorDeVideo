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

## Estado
Fase 0 (fundação) em andamento.
