# Marcas

Um arquivo `<nome>.json` por canal. O `edit_plan.json` escolhe com `"brand": "<nome>"`.

| chave | uso |
|---|---|
| `accent` | cor de destaque (palavra falada, barra de progresso, palavra marcada no título) |
| `accent_ink` | cor do texto sobre o destaque (estilo karaoke) |
| `ink` | cor do texto da legenda |
| `panel` | fundo do painel do título |
| `font` | família CSS (só fontes instaladas na imagem; padrão Noto Sans) |
| `look` | tratamento de cor aplicado depois da correção automática: `neutral`, `warm`, `cool`, `vivid` |
| `lut` | arquivo `.cube` dentro de `brands/` (ex.: `luts/canal.cube`), aplicado por último |

Outras chaves (`name`, `note`) são ignoradas pelo render.
