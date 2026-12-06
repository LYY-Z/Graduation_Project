#!/bin/bash
# robot_lab training slot (12-06). Usage: rl_train.sh <gpu> <slot_id>
# Takes trainings from scripts/cmap/rl_train.txt (tag|timeout_h|task|max_iterations|seed) top-down, one at a time, foreground,
# with robot_lab's own train script and default recipe (only --num_envs 4096 explicit = their default, --seed, --run_name).
# Done = robot_lab/logs/rsl_rl/*/*_<tag>/model_<max_iterations-1>.pt. Lock results/cmap/.tlock/<tag> (pid; dead pid -> taken over).
# One line per event in logs_console/cmap_status.log: TRAIN_START / TRAIN_OK / TRAIN_FAILED. Stop: touch results/cmap/STOP_TRAIN
set -u
GPU=$1; SID=$2
source /data3/robotic_dog/lyy_ws/gram_innov/scripts/cmap/rl_env.sh
export CUDA_VISIBLE_DEVICES=$GPU
RD=$I/results/cmap; ST=$I/logs_console/cmap_status.log; TL=$I/scripts/cmap/rl_train.txt
mkdir -p $RD/.tlock
echo "rl-trainer $SID gpu $GPU start $(date -Is)" >> $ST
done_ck() { ls $RL/logs/rsl_rl/*/*_$1/model_$(( $2 - 1 )).pt > /dev/null 2>&1 || ls $RL/logs/rsl_rl/*/*_$1/model_$2.pt > /dev/null 2>&1; }
while true; do
  [ -f $RD/STOP_TRAIN ] && { echo "rl-trainer $SID stop file seen $(date -Is)" >> $ST; exit 0; }
  took=0
  while IFS='|' read -r tag hours task iters seed; do
    [ -z "$tag" ] && continue; case "$tag" in \#*) continue;; esac
    done_ck $tag $iters && continue
    L=$RD/.tlock/$tag
    if ! mkdir $L 2>/dev/null; then
      op=$(cat $L/pid 2>/dev/null || echo 0)
      if [ "$op" != 0 ] && kill -0 $op 2>/dev/null; then continue; fi
      [ -f $L/failed ] && [ "$(cat $L/failed)" -ge 2 ] && continue
    fi
    echo $$ > $L/pid; nf=$(cat $L/failed 2>/dev/null || echo 0)
    KD=$I/cache/kit/$tag; mkdir -p $KD
    LOG=$W/console/$tag.log
    echo "start: $(date -Is) gpu $GPU slot $SID robot_lab $(cat $RL/VERSION 2>/dev/null) task $task iters $iters seed $seed" >> $LOG
    echo "TRAIN_START $tag gpu$GPU $SID $(date +%m-%d_%H:%M) timeout=${hours}h" >> $ST
    t0=$(date +%s)
    ( cd $RL
      timeout --signal=INT --kill-after=120 ${hours}h $PY -u scripts/reinforcement_learning/rsl_rl/train.py --task $task --headless \
        --num_envs 4096 --seed $seed --max_iterations $iters --run_name $tag \
        --kit_args "--/app/userConfigPath=$KD/u.json --/app/userDataPath=$KD/d --/app/userCachePath=$C/cache/kit/cache --/log/file=$KD/kit.log" \
        >> $LOG 2>&1 < /dev/null )
    ex=$?; dt=$(( ($(date +%s) - t0) / 60 ))
    sleep 150
    if done_ck $tag $iters; then
      echo "TRAIN_OK $tag gpu$GPU $SID $(date +%m-%d_%H:%M) exit=$ex ${dt}min" >> $ST; rm -f $L/failed
    else
      echo $((nf + 1)) > $L/failed
      echo "TRAIN_FAILED $tag gpu$GPU $SID $(date +%m-%d_%H:%M) exit=$ex ${dt}min | $(grep -h 'Error' $LOG | tail -1 | cut -c1-200)" >> $ST
    fi
    rm -f $L/pid
    timeout 120 $PY $I/scripts/cmap/cm_qstatus.py > /dev/null 2>&1
    took=1; break
  done < $TL
  if [ $took = 0 ]; then echo "rl-trainer $SID: no training left $(date -Is)" >> $ST; exit 0; fi
done
