# syntax=docker/dockerfile:1
# Imagem da nuvem (RunPod): a mesma imagem do estúdio + servidor SSH. O código e os projetos não vão na imagem:
# `studio nuvem enviar` os copia para /workspace. Construída pelo GitHub Actions (.github/workflows/imagem-nuvem.yml).
# Ferramentas de GPU (voz, ampliação, profundidade) entram em camadas próprias quando forem escolhidas.
ARG BASE=video-studio/studio:0.1.0
FROM ${BASE}

USER root
RUN apt-get update && apt-get install -y --no-install-recommends openssh-server rsync procps \
    && rm -rf /var/lib/apt/lists/* \
    && mkdir -p /run/sshd /root/.ssh /models /scratch/tmp /workspace \
    && chmod 700 /root/.ssh \
    && mkdir -p /root/.cache && ln -s /home/node/.cache/puppeteer /root/.cache/puppeteer \
    && sed -i 's/^#\?PasswordAuthentication .*/PasswordAuthentication no/' /etc/ssh/sshd_config \
    && sed -i 's/^#\?PermitRootLogin .*/PermitRootLogin prohibit-password/' /etc/ssh/sshd_config

COPY docker/cloud/entrada.sh /usr/local/bin/entrada.sh
COPY docker/cloud/vigia.sh /usr/local/bin/vigia.sh
RUN chmod 755 /usr/local/bin/entrada.sh /usr/local/bin/vigia.sh

# Na nuvem o Chrome e o FFmpeg podem usar a placa (no PC não há GPU dedicada)
ENV STUDIO_NUVEM=1
ENTRYPOINT ["tini", "--", "/usr/local/bin/entrada.sh"]
