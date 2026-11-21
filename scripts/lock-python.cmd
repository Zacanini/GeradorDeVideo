@echo off
rem Resolve docker\studio\requirements.txt -> requirements.lock no mesmo Python da imagem (3.11 bookworm).
rem Versoes ja travadas no lock sao mantidas (-c). Para atualizar tudo de proposito, apague o lock antes.
docker run --rm -v "%~dp0..\docker\studio:/req" python:3.11-slim-bookworm bash -c "touch /req/requirements.lock && pip install -q --no-cache-dir --root-user-action=ignore -r /req/requirements.txt -c /req/requirements.lock && { echo '# Gerado por scripts/lock-python.cmd. Nao editar a mao.'; pip freeze --exclude pip --exclude setuptools --exclude wheel; } > /req/requirements.lock && echo OK: requirements.lock"
