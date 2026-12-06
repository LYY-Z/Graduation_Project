#!/bin/bash
# robot_lab capability-map eval worker (12-06). Usage: rl_worker.sh <gpu> <worker_id> [jobs_file]
# Same job format, locks, fail markers, status lines and result paths as cm_worker.sh, but runs rl_eval.py (robot_lab env)
# for the models of scripts/cmap/rl_models.txt (key|run tag|task|checkpoint). Stop: touch results/cmap/STOP
set -u
GPU=$1; WID=$2
source /data3/robotic_dog/lyy_ws/gram_innov/scripts/cmap/rl_env.sh
export CUDA_VISIBLE_DEVICES=$GPU
JOBS=${3:-$I/scripts/cmap/rl_jobs.txt}; MODELS=$I/scripts/cmap/rl_models.txt
RD=$I/results/cmap; LD=$I/logs_console/cmap; ST=$I/logs_console/cmap_status.log
mkdir -p $RD/.lock $RD/.fail $LD
echo "rl-worker $WID gpu $GPU start $(date -Is) jobs=$JOBS" >> $ST
model_info() {   # sets CK TASK; 1 if not ready
  local l; l=$(grep "^$1|" $MODELS) || return 1
  IFS='|' read -r _k tag TASK ckn <<< "$l"
  CK=$(ls -d $RL/logs/rsl_rl/*/*_${tag} 2>/dev/null | tail -1)/$ckn
  [ -f "$CK" ] || return 1
  [ $(( $(date +%s) - $(stat -c %Y "$CK") )) -gt 120 ] || return 1
  return 0; }
while true; do
  [ -f $RD/STOP ] && { echo "rl-worker $WID stop file seen $(date -Is)" >> $ST; exit 0; }
  ran=0; pending=0
  while IFS='|' read -r prio model suite tag ne envs args; do
    [ -z "$prio" ] && continue; case "$prio" in \#*) continue;; esac
    key="${model}__${suite}__${tag}"; out=$RD/$model/$suite/$tag
    [ -f "$out.json" ] && continue
    nf=$(cat $RD/.fail/$key 2>/dev/null || echo 0); [ "$nf" -ge 2 ] && continue
    model_info $model || { pending=1; continue; }
    mkdir $RD/.lock/$key 2>/dev/null || { pending=1; continue; }
    echo "rl$WID gpu$GPU $(date +%s)" > $RD/.lock/$key/owner
    mkdir -p $RD/$model/$suite; KD=$I/cache/kit/rl_w$WID; mkdir -p $KD; LOG=$LD/$key.log; t0=$(date +%s)
    ( cd $I/scripts/cmap
      for e in $envs; do export "$e"; done
      export W_OUT=$out
      timeout --signal=INT --kill-after=60 45m $PY -u rl_eval.py --task $TASK --checkpoint "$CK" --headless --num_envs $ne --seed 1 $args \
        --kit_args "--/app/userConfigPath=$KD/u.json --/app/userDataPath=$KD/d --/app/userCachePath=$C/cache/kit/cache --/log/file=$KD/kit.log" \
        > $LOG 2>&1 < /dev/null )
    ex=$?; dt=$(( $(date +%s) - t0 ))
    if [ -f "$out.json" ]; then
      echo "OK $key exit=$ex ${dt}s gpu$GPU rl$WID $(date +%m-%d_%H:%M) | $(grep -h '^\[W\] [a-z]* return' $LOG | sed 's/\[W\] //' | cut -c1-60 | tr '\n' ';')" >> $ST
    else
      echo $((nf + 1)) > $RD/.fail/$key
      echo "FAILED $key exit=$ex ${dt}s gpu$GPU rl$WID $(date +%m-%d_%H:%M) tb=$(grep -c Traceback $LOG) | $(grep -h 'Error' $LOG | tail -1 | cut -c1-200)" >> $ST
    fi
    rm -rf $RD/.lock/$key; ran=1
    timeout 120 $PY $I/scripts/cmap/cm_qstatus.py > /dev/null 2>&1
    break
  done < $JOBS
  if [ $ran = 0 ]; then
    if [ $pending = 0 ]; then echo "rl-worker $WID: nothing left $(date -Is)" >> $ST; exit 0; fi
    sleep 120
  fi
done
