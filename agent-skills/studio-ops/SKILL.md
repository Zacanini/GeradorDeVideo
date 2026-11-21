---
name: studio-ops
description: Opera a CLI `studio` do video-studio (Docker) para criar projetos, ingerir vídeos, transcrever em PT-BR, renderizar com HyperFrames e consultar status/cache. Use sempre que precisar processar mídia neste repositório, checar o ambiente (doctor) ou retomar um projeto existente.
---

# studio-ops — como operar o estúdio

Toda execução mecânica passa pela CLI `studio`, que roda num container efêmero.
Na raiz do repositório (Windows/PowerShell): `.\studio <comando>`. Saída: JSON compacto.

## Comandos

| Comando | O que faz | Custo |
|---|---|---|
| `.\studio doctor` | Verifica FFmpeg, Chromium, HyperFrames, Whisper, RAM, disco | segundos |
| `.\studio new <slug> --source inbox/<arquivo> --rights confirmed\|test-only` | Cria `projects/<slug>/`, copia o original para `source/` (somente leitura) | cópia do arquivo |
| `.\studio ingest <slug>` | probe, hash, áudio 16 kHz, loudness EBU R128, proxy ≤540p | ~5 min por 30 min de vídeo (só na 1ª vez) |
| `.\studio transcribe <slug>` | Vídeo inteiro com large-v3-turbo (análise) → `analysis/transcript.*` | ~1× tempo real (30 min ≈ 32 min) |
| `.\studio transcribe <slug> --start 5:00 --end 7:00 [--model large-v3]` | Trecho → `analysis/bench/`. Use large-v3 para legenda final de um corte | large-v3 ≈ 5× tempo real |
| `.\studio bench-compare <slug> --reference large-v3_` | Compara transcrições de trechos (concordância, tempo, RAM) | instantâneo |
| `.\studio models list` / `models pull <nome>` | Modelos locais / download (rede: **pedir aprovação**) | GBs |
| `.\studio status <slug>` | Etapas concluídas, tempos, RAM | instantâneo |
| `.\studio render-smoke` | Render de teste 10 s 1080×1920 + validação | ~1–3 min |
| `.\studio schemas` | Exporta JSON Schemas para `contracts/` | instantâneo |

Todas as etapas têm cache por hash (entradas + parâmetros + versões). Repetir um comando sem mudanças
é instantâneo; use `--force` só quando quiser refazer de propósito.

## Fluxo long-to-shorts (até onde existe hoje)

1. Coloque o vídeo em `inbox/` (pasta ignorada pelo git).
2. `.\studio new <slug> --source inbox/<arquivo> --rights <...>` — pergunte ao usuário sobre direitos se não souber.
3. `.\studio ingest <slug>`
4. `.\studio transcribe <slug>` (para 30 min, rode em background e acompanhe `projects/<slug>/logs/transcribe.log`).
5. Leia **`analysis/transcript.txt`** (compacto, `[mm:ss] texto`), não o `transcript.json`.

## Regras de economia de tokens

- Nunca leia `transcript.json`, `.wav`, `.mp4` ou logs inteiros. Use `transcript.txt`, `status` e o final dos logs.
- Para conferir um render, olhe os PNGs de snapshot, não o vídeo.
- Long-running (transcrição, ingest de vídeo longo): rode em background, não fique consultando em loop.

## Regras invioláveis

- `projects/<slug>/source/` é somente leitura. Nunca edite, mova ou recodifique o original no lugar.
- Projeto com `rights: test-only` **nunca** pode ter saídas publicadas.
- Downloads, serviços pagos (ex.: `hyperframes transcribe --engine heygen`, `cloud`, `publish`) e exclusões exigem aprovação do usuário.
