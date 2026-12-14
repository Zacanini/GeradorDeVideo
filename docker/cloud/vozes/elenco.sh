#!/bin/bash
# Elenco de vozes (fase 2, rodada 2). Uso no Pod: bash docker/cloud/vozes/elenco.sh <pasta_saida>
set -u
SAIDA="$1"; AQUI="$(cd "$(dirname "$0")" && pwd)"
mkdir -p "$SAIDA"
export HF_HOME=/scratch/hf PIP_DISABLE_PIP_VERSION_CHECK=1 HF_HUB_DISABLE_TELEMETRY=1
nvidia-smi --query-gpu=name,memory.total --format=csv,noheader
[ -x /opt/v/uv/bin/uv ] || { python3 -m venv /opt/v/uv && /opt/v/uv/bin/pip -q install uv; }
[ -x /opt/v/qwen/bin/python ] || /opt/v/uv/bin/uv venv -q -p python3.11 /opt/v/qwen
VIRTUAL_ENV=/opt/v/qwen /opt/v/uv/bin/uv pip install -q qwen-tts soundfile numpy
/opt/v/qwen/bin/python "$AQUI/elenco.py" "$SAIDA"; RC=$?
echo "FIM $(date -u +%H:%M:%S) rc=$RC"
