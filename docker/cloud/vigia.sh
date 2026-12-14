#!/bin/sh
# Vigia do Pod: se a máquina ficar ociosa (nenhum trabalho do estúdio, nenhuma sessão SSH) por VIGIA_MIN minutos,
# ela mesma se apaga pela API da RunPod. Protege contra o PC ou o agente sumirem no meio da madrugada.
# Usa a chave do próprio Pod (RUNPOD_API_KEY, escopo do Pod) e o RUNPOD_POD_ID que a RunPod injeta.
VIGIA_MIN="${VIGIA_MIN:-15}"
CARENCIA_MIN="${CARENCIA_MIN:-10}"   # tempo para a primeira conexão depois de ligar
LOG=/var/log/vigia.log
ocioso=0
inicio=$(date +%s)
while true; do
  sleep 60
  if pgrep -f "python -m studio|docker/cloud/|rsync|sshd: root@" >/dev/null 2>&1; then
    ocioso=0
    continue
  fi
  [ $(( $(date +%s) - inicio )) -lt $(( CARENCIA_MIN * 60 )) ] && continue
  ocioso=$((ocioso + 1))
  echo "$(date -u +%H:%M:%S) ocioso ${ocioso}/${VIGIA_MIN} min" >> "$LOG"
  if [ "$ocioso" -ge "$VIGIA_MIN" ] && [ -n "${RUNPOD_POD_ID:-}" ] && [ -n "${RUNPOD_API_KEY:-}" ]; then
    for acao in terminate stop; do
      codigo=$(curl -s -o /dev/null -w "%{http_code}" -X POST \
        -H "Authorization: Bearer $RUNPOD_API_KEY" -H "Content-Type: application/json" \
        -d "{\"action\":\"$acao\"}" "https://api.runpod.io/v2/pods/$RUNPOD_POD_ID/action")
      echo "$(date -u +%H:%M:%S) auto-$acao: HTTP $codigo" >> "$LOG"
      case "$codigo" in 2*) exit 0;; esac
    done
  fi
done
