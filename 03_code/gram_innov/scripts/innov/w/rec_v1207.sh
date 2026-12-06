#!/bin/bash
# 12-07 video recorder chain (capability map). One recorder at a time, CPU policy, nice 10; resumable (existing mp4 skipped).
# Usage: rec_v1207.sh [jobs_file]   job line: label|policy|alg|mode|name1,name2,...   ('#' ignored)
# Raw clips -> $P/videos/1207raw/<label>_<mode>/<short>_<name>_<mode>.mp4 ; status -> $P/videos/1207raw/STATUS
source /data3/robotic_dog/lyy_ws/gram_innov/scripts/w/_play_env.sh
JOBS=${1:-$I/scripts/cmap/rec_v1207_jobs.txt}; SC=${SCEN:-$I/scripts/cmap/sc_v1207.txt}
R=$P/videos/1207raw; mkdir -p $R; ST=$R/STATUS
echo "start $(date -Is) jobs=$JOBS" >> $ST
cd $I/code/gram_w
while IFS='|' read -r label pol alg mode names; do
  [ -z "$label" ] && continue; case "$label" in \#*) continue;; esac
  out=$R/${label}_${mode}; mkdir -p $out
  todo=""
  for nm in ${names//,/ }; do ls $out/*_${nm}_${mode}.mp4 >/dev/null 2>&1 || todo="$todo,$nm"; done
  todo=${todo#,}
  [ -z "$todo" ] && { echo "SKIP $label $mode (all present)" >> $ST; continue; }
  LOG=$P/logs/rec1207_${label}_${mode}.log; t0=$(date +%s)
  nice -n 10 timeout --signal=INT --kill-after=60 2h $PY -u -m source.w_play --policy $pol --alg_name $alg --latent_mode $mode \
    --record $SC --only $todo --out_dir $out --num_envs 1 --device cpu --kit_args "$(kitargs rec1207)" > $LOG 2>&1 < /dev/null
  rc=$?
  echo "$( [ $rc = 0 ] && echo OK || echo FAILED ) $label $mode exit=$rc $(( $(date +%s) - t0 ))s saved=$(grep -c '^\[PLAY\] saved' $LOG) asked=$(echo $todo | tr ',' '\n' | grep -c .) $(date +%m-%d_%H:%M) | $(grep -E 'Error|scenario command failed' $LOG | tail -1 | cut -c1-160)" >> $ST
done < $JOBS
echo "REC_DONE $(date -Is)" >> $ST
