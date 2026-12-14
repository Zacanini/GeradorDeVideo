#!/bin/bash
# Vozes dos reels: Demucs separa a voz da música; depois o Qwen3-TTS clona (reels.py).
# Uso no Pod: bash docker/cloud/vozes/reels.sh projects/ref-vozes-reels
set -u
PROJ="$1"; AQUI="$(cd "$(dirname "$0")" && pwd)"
export HF_HOME=/scratch/hf TORCH_HOME=/scratch/torch PIP_DISABLE_PIP_VERSION_CHECK=1 HF_HUB_DISABLE_TELEMETRY=1
[ -x /opt/v/uv/bin/uv ] || { python3 -m venv /opt/v/uv && /opt/v/uv/bin/pip -q install uv; }
UV=/opt/v/uv/bin/uv
# torchaudio < 2.9 grava WAV sem o torchcodec (que pede o FFmpeg em biblioteca compartilhada)
[ -x /opt/v/demucs/bin/python ] || $UV venv -q -p python3.11 /opt/v/demucs
VIRTUAL_ENV=/opt/v/demucs $UV pip install -q demucs soundfile "torch==2.7.1" "torchaudio==2.7.1"
for f in "$PROJ"/audio/reel*.wav; do
  n=$(basename "$f" .wav)
  /opt/v/demucs/bin/python -m demucs --two-stems=vocals -n htdemucs -o /scratch/demucs "$f" >/dev/null 2>&1 \
    && mkdir -p "$PROJ/voz/$n" && cp "/scratch/demucs/htdemucs/$n/vocals.wav" "$PROJ/voz/$n/vocals.wav" \
    && echo "voz separada: $n" || echo "FALHOU demucs: $n"
done
[ -x /opt/v/qwen/bin/python ] || $UV venv -q -p python3.11 /opt/v/qwen
VIRTUAL_ENV=/opt/v/qwen $UV pip install -q qwen-tts soundfile numpy
/opt/v/qwen/bin/python "$AQUI/reels.py" "$PROJ"; RC=$?
echo "FIM $(date -u +%H:%M:%S) rc=$RC"
