@echo off
rem Roda a suite pytest dentro da imagem studio. Uso: .\scripts\test.cmd [-k nome]
docker compose -f "%~dp0..\compose.yaml" run --rm -T --entrypoint python studio -m pytest -q %*
