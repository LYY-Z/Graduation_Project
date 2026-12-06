#!/bin/bash
# Interactive simulation. Stop with Ctrl+C (or type quit).
# Usage: play.sh <model> [web|gui] [robots=1] [mode=gram] [port=8765]
#   web: no window; open http://127.0.0.1:<port> on your PC through the SSH tunnel (video + command box)
#   gui: Isaac Sim window on the VNC desktop (start it from a terminal INSIDE the VNC desktop, or set DISPLAY)
set -u
MODEL=${1:-fault}; HOW=${2:-web}; NR=${3:-1}; MODE=${4:-gram}; PORT=${5:-8765}
# window mode: only GPU 0 can show (present) the Isaac Sim window on the VNC desktop (GPU 1 fails with "cannot present")
[ "$HOW" = gui ] && GPU=${GPU:-0}
source "$(dirname "$(readlink -f "$0")")/_play_env.sh"
TAG=play_${HOW}_$$; LOG=$P/logs/$TAG.log
cd $I/code/gram_w
if [ "$HOW" = gui ]; then
  if [ -z "${DISPLAY:-}" ]; then   # the VNC desktop = the X display that has the VNC extension (currently :2)
    for d in :2 :3 :1 :4; do DISPLAY=$d xdpyinfo 2>/dev/null | grep -q VNC-EXTENSION && { export DISPLAY=$d; break; }; done
    [ -z "${DISPLAY:-}" ] && { echo "no VNC desktop found: run ~/bin/start-remote-desktop first"; exit 1; }
  fi
  EXTRA="--gui"; echo "[play.sh] window on DISPLAY=$DISPLAY (VNC desktop)"
else
  EXTRA="--port $PORT"; echo "[play.sh] web page: http://127.0.0.1:$PORT  (needs the SSH tunnel -L $PORT:127.0.0.1:$PORT)"
fi
echo "[play.sh] GPU $GPU, full log in $LOG. Startup takes about 1-2 minutes; wait for 'READY'."
timeout --foreground --signal=INT --kill-after=30 4h $PY -u -m source.w_play --policy $MODEL --latent_mode $MODE --num_envs $NR $EXTRA \
   --device ${DEVICE:-cpu} --kit_args "$(kitargs $TAG)" ${STARTUP:+--startup "$STARTUP"} 2>&1 | tee $LOG | grep --line-buffered -E "^\[PLAY\]|^  robot|^(model|command|actual|tracking|GRAM|payload|faults)|Traceback|Error:"
