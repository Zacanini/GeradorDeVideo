#!/bin/bash
# Teste cego de vozes (fase 2). Um venv por motor (dependências conflitam entre si); falha de um não para os outros.
# Uso no Pod: bash docker/cloud/vozes/teste.sh <pasta_saida> [<ref.wav> "<texto da ref>"]
set -u
SAIDA="$1"; REF="${2:-}"; REF_TXT="${3:-}"
AQUI="$(cd "$(dirname "$0")" && pwd)"
mkdir -p "$SAIDA"
export HF_HOME=/scratch/hf PIP_DISABLE_PIP_VERSION_CHECK=1 HF_HUB_DISABLE_TELEMETRY=1
nvidia-smi --query-gpu=name,memory.total --format=csv,noheader | tee "$SAIDA/gpu.txt"
python3 -m venv /opt/v/uv && /opt/v/uv/bin/pip -q install uv
UV=/opt/v/uv/bin/uv

instalar() {  # instalar <venv> <pacotes...>
  local v="/opt/v/$1"; shift
  [ -x "$v/bin/python" ] || $UV venv -q -p python3.11 "$v"
  VIRTUAL_ENV="$v" $UV pip install -q "$@"
}

rodar() {  # rodar <venv> <motor> [ref]
  local t0=$(date +%s)
  echo "== $2 =="
  if "/opt/v/$1/bin/python" "$AQUI/gerar.py" "$2" "$SAIDA" "${@:3}" > "$SAIDA/$2.log" 2>&1; then
    echo "$2: ok em $(( $(date +%s) - t0 ))s"
  else
    echo "$2: FALHOU (ver $2.log)"; tail -5 "$SAIDA/$2.log"
  fi
}

T=$(date +%s)
instalar qwen qwen-tts soundfile numpy && echo "instalado qwen em $(( $(date +%s) - T ))s"
rodar qwen qwen-custom
rodar qwen qwen-design
[ -n "$REF" ] && rodar qwen qwen-clone "$REF" "$REF_TXT"

T=$(date +%s)
# o marcador d'água do Chatterbox (resemble-perth) usa pkg_resources, que saiu do setuptools 81
instalar chatterbox chatterbox-tts soundfile "setuptools<81" && echo "instalado chatterbox em $(( $(date +%s) - T ))s"
rodar chatterbox chatterbox ${REF:+"$REF"}

if [ -n "$REF" ]; then
  T=$(date +%s)
  # o torchaudio do F5 lê áudio pelo torchcodec, que precisa do FFmpeg em biblioteca compartilhada (a imagem tem o estático)
  apt-get update -qq && DEBIAN_FRONTEND=noninteractive apt-get install -y -qq libavcodec59 libavformat59 libavutil57 \
    libswresample4 libswscale6 libavdevice59 libavfilter8 >/dev/null 2>&1
  instalar f5 f5-tts soundfile && echo "instalado f5 em $(( $(date +%s) - T ))s"
  rodar f5 f5 "$REF" "$REF_TXT"
fi
echo "FIM $(date -u +%H:%M:%S)"
