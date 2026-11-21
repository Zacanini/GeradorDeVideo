# library

Somente mídia própria ou licenciada (música, sfx, fontes, LUTs, b-roll). Não versionada.

Cada arquivo usado pelo render precisa de uma licença ao lado: `<arquivo>.license.json`, por exemplo
`music/trilha.mp3.license.json`:

```json
{ "license": "CC-BY 4.0 — Autor X", "source": "https://...", "created": "2026-11-21" }
```

Sem esse arquivo o `studio draft` recusa a mídia (regra 6 do AGENTS.md).

- `music/`: trilhas para `"music"` no `edit_plan.json` (volume com `"music_db"`, abaixa sozinha sob a fala).
- `broll/`: vídeos ou imagens para `"broll"` de um clip (`layout` `full` ou `pip`).
