#!/bin/bash
# Capability map training slot (12-06). Usage: cm_train.sh <gpu> <slot_id> [wait_run_suffix]
# Takes trainings from scripts/cmap/cm_train.txt (tag|timeout_h|final ckpt|source.train args) top-down, one at a time,
# in the foreground (so the slot is busy exactly as long as the training). A training counts as done when
# runs/unitree_go2w_custom/*_<tag>/<final ckpt> exists. Lock: results/cmap/.tlock/<tag> (holds the trainer pid; a lock
# whose pid is dead is taken over, so the chain can be restarted). Before taking the first training the slot waits
# until the training whose run name ends in <wait_run_suffix> is no longer running (used for GPU0: wait for M0).
# One line per event in logs_console/cmap_status.log: TRAIN_START / TRAIN_OK / TRAIN_FAILED. Stop: touch results/cmap/STOP_TRAIN
set -u
GPU=$1; SID=$2; WAITSUF=${3:-}
I=/data3/robotic_dog/lyy_ws/gram_innov; C=/data3/robotic_dog/lyy_ws/gram_compatibility; PY=$C/envs/lyy_gram_smoke_py311/bin/python
RD=$I/results/cmap; ST=$I/logs_console/cmap_status.log; RUNS=$I/runs/unitree_go2w_custom; TL=$I/scripts/cmap/cm_train.txt
mkdir -p $RD/.tlock $I/tmp $I/runs/_console
echo "trainer $SID gpu $GPU start $(date -Is) wait=$WAITSUF" >> $ST
if [ -n "$WAITSUF" ]; then
  while ps -u $(id -u) -o args= | grep -v grep | grep -q -- "--run_name $WAITSUF "; do
    [ -f $RD/STOP_TRAIN ] && exit 0; sleep 120; done
  echo "trainer $SID: $WAITSUF no longer running, slot free $(date -Is)" >> $ST
fi
export CONDA_PKGS_DIRS=$C/cache/conda PIP_CACHE_DIR=$C/cache/pip XDG_CACHE_HOME=$C/cache/xdg
export CUDA_CACHE_PATH=$C/cache/cuda __GL_SHADER_DISK_CACHE_PATH=$C/cache/shaders
export TMPDIR=$I/tmp PYTHONNOUSERSITE=1 PYTHONPYCACHEPREFIX=$C/cache/pycache
export ISAACSIM_ACCEPT_EULA=Y OMNI_KIT_ACCEPT_EULA=YES WANDB_MODE=disabled
export OMP_NUM_THREADS=8 MKL_NUM_THREADS=8 OPENBLAS_NUM_THREADS=8 CUDA_VISIBLE_DEVICES=$GPU
unset PYTHONPATH PYTHONHOME
done_ck() { ls $RUNS/*_$1/$2 > /dev/null 2>&1; }
while true; do
  [ -f $RD/STOP_TRAIN ] && { echo "trainer $SID stop file seen $(date -Is)" >> $ST; exit 0; }
  took=0
  while IFS='|' read -r tag hours ck args; do
    [ -z "$tag" ] && continue; case "$tag" in \#*) continue;; esac
    done_ck $tag $ck && continue
    L=$RD/.tlock/$tag
    if ! mkdir $L 2>/dev/null; then
      op=$(cat $L/pid 2>/dev/null || echo 0)
      if [ "$op" != 0 ] && kill -0 $op 2>/dev/null; then continue; fi
      [ -f $L/failed ] && [ "$(cat $L/failed)" -ge 2 ] && continue   # failed twice: give up
    fi
    echo $$ > $L/pid; nf=$(cat $L/failed 2>/dev/null || echo 0)
    KD=$I/cache/kit/$tag; mkdir -p $KD
    KIT="--/app/userConfigPath=$KD/user.config.json --/app/userDataPath=$KD/data --/app/userCachePath=$C/cache/kit/cache --/log/file=$KD/kit.log"
    LOG=$I/runs/_console/$tag.log
    { echo "start: $(date -Is)  host: $(hostname)  gpu: $GPU  slot: $SID  git: $(cd $I/code/gram_go2w && git rev-parse --short HEAD)"
      echo "cmd: $PY -u -m source.train --run_name $tag --logger tensorboard --device cuda:0 --headless $args"; } >> $LOG
    echo "TRAIN_START $tag gpu$GPU $SID $(date +%m-%d_%H:%M) timeout=${hours}h" >> $ST
    t0=$(date +%s)
    ( cd $I/code/gram_go2w
      timeout --signal=INT --kill-after=120 ${hours}h $PY -u -m source.train --run_name $tag --logger tensorboard --device cuda:0 \
        --headless $args --kit_args "$KIT" >> $LOG 2>&1 < /dev/null )
    ex=$?; dt=$(( ($(date +%s) - t0) / 60 ))
    sleep 150   # let the last checkpoint age past the workers' 2-minute check
    if done_ck $tag $ck; then
      echo "TRAIN_OK $tag gpu$GPU $SID $(date +%m-%d_%H:%M) exit=$ex ${dt}min" >> $ST; rm -f $L/failed
    else
      echo $((nf + 1)) > $L/failed
      echo "TRAIN_FAILED $tag gpu$GPU $SID $(date +%m-%d_%H:%M) exit=$ex ${dt}min | $(grep -h 'Error' $LOG | tail -1 | cut -c1-200)" >> $ST
    fi
    rm -f $L/pid
    timeout 120 $PY $I/scripts/cmap/cm_qstatus.py > /dev/null 2>&1
    took=1; break
  done < $TL
  if [ $took = 0 ]; then echo "trainer $SID: no training left $(date -Is)" >> $ST; exit 0; fi
done
