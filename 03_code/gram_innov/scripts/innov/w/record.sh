#!/bin/bash
# Record one mp4 per scenario line (headless, offscreen camera).
# Usage: record.sh <model> <scenario_file> [mode=gram] [out_dir] [only=name1,name2]
#   model: nofault | fault | wfam | <run folder name>      mode: gram | zero | full
# Example: bash record.sh fault $I/scripts/w/sc_play_starter.txt gram $I/play/videos/test dead_calf
set -u
MODEL=$1; SCF=$(readlink -f $2); MODE=${3:-gram}; source "$(dirname "$(readlink -f "$0")")/_play_env.sh"
OUT=${4:-$P/videos/$(date +%m%d)}; ONLY=${5:-}; mkdir -p $OUT
TAG=rec_${MODEL}_${MODE}_$$; LOG=$P/logs/$TAG.log
cd $I/code/gram_w
echo "[record.sh] GPU $GPU  log $LOG  videos -> $OUT"
timeout --signal=INT --kill-after=60 3h $PY -u -m source.w_play --policy $MODEL --latent_mode $MODE --record $SCF --out_dir $OUT \
   ${ONLY:+--only $ONLY} --num_envs ${NUM_ENVS:-1} --device ${DEVICE:-cpu} --kit_args "$(kitargs $TAG)" > $LOG 2>&1 < /dev/null
rc=$?
grep -E "^\[PLAY\] saved|Traceback|Error" $LOG | tail -40
echo "[record.sh] exit $rc"
