# syntax=docker/dockerfile:1
# Imagem única da Fase 0: CLI studio (Python) + HyperFrames (Node) + FFmpeg + Chromium + faster-whisper.
# Base e versões de FFmpeg/Chrome alinhadas ao Dockerfile.test oficial do HyperFrames.
FROM node:22.23.5-bookworm-slim

# ── Sistema: Chromium, libs de render, fontes, Python ─────────────────────────
RUN apt-get update && apt-get install -y --no-install-recommends \
      ca-certificates curl xz-utils unzip tini \
      chromium libgbm1 libnss3 libatk-bridge2.0-0 libdrm2 libxcomposite1 libxdamage1 \
      libxrandr2 libcups2 libasound2 libpangocairo-1.0-0 libxshmfence1 libgtk-3-0 \
      fonts-liberation fonts-noto-color-emoji fonts-noto-core fonts-noto-extra \
      fonts-noto-ui-core fonts-dejavu-core fontconfig \
      python3 python3-venv \
    && rm -rf /var/lib/apt/lists/* \
    && fc-cache -f

# ── FFmpeg estático fixado (mesmo build do HyperFrames) ───────────────────────
ARG FFMPEG_RELEASE=https://github.com/BtbN/FFmpeg-Builds/releases/download/autobuild-2026-02-28-12-59
ARG FFMPEG_BUILD=ffmpeg-n8.0.1-66-g27b8d1a017
ARG FFMPEG_SHA256=26d2ecd0cefba99f9d1ea92252a3a4f743a58df4c1c3cf9f8bbaaa40b1fca5b0
RUN curl -fsSL -o /tmp/ffmpeg.tar.xz "$FFMPEG_RELEASE/$FFMPEG_BUILD-linux64-gpl-8.0.tar.xz" \
    && echo "$FFMPEG_SHA256  /tmp/ffmpeg.tar.xz" | sha256sum -c - \
    && tar -xJf /tmp/ffmpeg.tar.xz -C /usr/local/bin --strip-components=2 --wildcards '*/bin/ffmpeg' '*/bin/ffprobe' \
    && rm /tmp/ffmpeg.tar.xz \
    && ffmpeg -version | head -1

ENV PUPPETEER_SKIP_CHROMIUM_DOWNLOAD=true \
    PUPPETEER_EXECUTABLE_PATH=/usr/bin/chromium \
    CONTAINER=true

# ── HyperFrames CLI fixado ────────────────────────────────────────────────────
ARG HYPERFRAMES_VERSION=0.9.74
RUN npm install -g "hyperframes@${HYPERFRAMES_VERSION}" && npm cache clean --force

# GSAP fixado e local: composições renderizam sem acesso à CDN
ARG GSAP_VERSION=3.15.0
RUN mkdir -p /opt/vendor && cd /opt/vendor \
    && npm install --no-save --no-package-lock "gsap@${GSAP_VERSION}" >/dev/null \
    && cp node_modules/gsap/dist/gsap.min.js /opt/vendor/gsap.min.js \
    && rm -rf node_modules && npm cache clean --force \
    && test -s /opt/vendor/gsap.min.js

# ── Python: venv com dependências fixadas ─────────────────────────────────────
COPY docker/studio/requirements.lock /tmp/requirements.lock
RUN python3 -m venv /opt/venv \
    && /opt/venv/bin/pip install --no-cache-dir --upgrade pip \
    && /opt/venv/bin/pip install --no-cache-dir -r /tmp/requirements.lock

# ── Vozes neurais opcionais (narração), cada uma num venv isolado ─────────────
# Dependências incompatíveis entre si (transformers 4.46 x 4.57) e com o venv principal. Pesos ficam no volume
# /models (HF_HOME=/models/hf), baixados na 1ª execução em revisões fixadas no código (ADR-040).
COPY docker/studio/tts-chatterbox.txt docker/studio/tts-qwen.txt /tmp/
RUN python3 -m venv /opt/tts/chatterbox     && /opt/tts/chatterbox/bin/pip install --no-cache-dir --upgrade pip     && /opt/tts/chatterbox/bin/pip install --no-cache-dir --extra-index-url https://download.pytorch.org/whl/cpu          -r /tmp/tts-chatterbox.txt
RUN python3 -m venv /opt/tts/qwen     && /opt/tts/qwen/bin/pip install --no-cache-dir --upgrade pip     && /opt/tts/qwen/bin/pip install --no-cache-dir --extra-index-url https://download.pytorch.org/whl/cpu          -r /tmp/tts-qwen.txt
# Código de inferência do Chatterbox pt-br: o do Space oficial (MIT), fixado por commit
ARG CHATTERBOX_SPACE_SHA=9e515821e826e207cd617a0fdd0223899ed108ea
RUN /opt/tts/chatterbox/bin/python -c "from huggingface_hub import snapshot_download; snapshot_download('ResembleAI/Chatterbox-Multilingual-TTS-pt-br', repo_type='space', revision='${CHATTERBOX_SPACE_SHA}', allow_patterns=['chatterbox/src/**'], local_dir='/opt/tts/chatterbox-src')"     && test -f /opt/tts/chatterbox-src/chatterbox/src/chatterbox/tts.py

# Detector de rosto YuNet (OpenCV Zoo, 2023mar, ~230 KB) para o enquadramento guiado por rosto
ARG YUNET_URL=https://media.githubusercontent.com/media/opencv/opencv_zoo/main/models/face_detection_yunet/face_detection_yunet_2023mar.onnx
ARG YUNET_SHA256=8f2383e4dd3cfbb4553ea8718107fc0423210dc964f9f4280604804ed2552fa4
RUN mkdir -p /opt/models     && curl -fsSL -o /opt/models/face_detection_yunet_2023mar.onnx "$YUNET_URL"     && echo "$YUNET_SHA256  /opt/models/face_detection_yunet_2023mar.onnx" | sha256sum -c -

# ── Diretórios graváveis pelo usuário não-root (uid 1000 = "node") ─────────────
RUN mkdir -p /models /workspace /scratch/tmp && chown -R node:node /models /workspace /scratch

USER node
# chrome-headless-shell fixado: suporta BeginFrame (render determinístico)
ARG CHROME_HEADLESS_SHELL=158.0.8127.36
ARG PUPPETEER_BROWSERS_VERSION=3.2.7
RUN npx --yes "@puppeteer/browsers@${PUPPETEER_BROWSERS_VERSION}" install \
      "chrome-headless-shell@${CHROME_HEADLESS_SHELL}" --path /home/node/.cache/puppeteer \
    && rm -rf /home/node/.npm

ENV PATH=/opt/venv/bin:$PATH \
    PYTHONPATH=/workspace/src \
    PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    STUDIO_MODELS_DIR=/models \
    STUDIO_SCRATCH_DIR=/scratch \
    TMPDIR=/scratch/tmp \
    HF_HOME=/models/hf \
    HYPERFRAMES_VERSION=${HYPERFRAMES_VERSION} \
    CHROME_HEADLESS_SHELL=${CHROME_HEADLESS_SHELL}

WORKDIR /workspace
ENTRYPOINT ["tini", "--", "python", "-m", "studio"]
CMD ["--help"]
