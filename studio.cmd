@echo off
rem Executa a CLI studio num container efemero. Uso: .\studio doctor
docker compose -f "%~dp0compose.yaml" run --rm -T studio %*
