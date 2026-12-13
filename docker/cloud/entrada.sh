#!/bin/sh
# Entrada do Pod: chave pública da variável PUBLIC_KEY, ambiente do estúdio para as sessões SSH, sshd e espera.
set -eu
if [ -n "${PUBLIC_KEY:-}" ]; then
  printf '%s\n' "$PUBLIC_KEY" > /root/.ssh/authorized_keys
  chmod 600 /root/.ssh/authorized_keys
fi
# Sessões SSH não herdam o ENV do Docker: grava o que o estúdio usa
THREADS="$(nproc)"
{
  env | grep -E '^(PATH|PYTHONPATH|PYTHON[A-Z]*|STUDIO_[A-Z_]*|HF_[A-Z_]*|HYPERFRAMES_[A-Z_]*|CHROME_[A-Z_]*|PUPPETEER_[A-Z_]*|TMPDIR|DO_NOT_TRACK|CONTAINER|RUNPOD_POD_ID|NVIDIA_[A-Z_]*)=' \
    | sed "s/'/'\\\\''/g; s/=\(.*\)/='\1'/; s/^/export /"
  echo "export STUDIO_THREADS=$THREADS OMP_NUM_THREADS=$THREADS"
} > /etc/profile.d/studio.sh
ssh-keygen -A >/dev/null
/usr/sbin/sshd
exec sleep infinity
