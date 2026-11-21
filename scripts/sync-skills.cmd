@echo off
rem Copia as Skills proprias (agent-skills\) para Claude Code (.claude\skills) e Codex (.agents\skills).
rem Nao apaga nada no destino: Skills instaladas pelo HyperFrames ficam intactas.
setlocal
set ROOT=%~dp0..
for %%D in (".claude\skills" ".agents\skills") do (
  robocopy "%ROOT%\agent-skills" "%ROOT%\%%~D" /E /NFL /NDL /NJH /NJS /NP >nul
  if errorlevel 8 (echo ERRO ao copiar para %%~D & exit /b 1)
  echo OK: agent-skills -^> %%~D
)
endlocal
