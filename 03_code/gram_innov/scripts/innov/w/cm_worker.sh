#!/bin/bash
# Capability-map job worker (12-05). Usage: cm_worker.sh <gpu> <worker_id> <jobs_file> [models_file]
# Job line:   prio|model|suite|tag|num_envs|ENV=V ENV2=V2 ...|extra CLI args   ('#' lines ignored)
# Model line: key|run-name suffix|alg|modes|required checkpoint file
# Walks the job list top-down and runs the first job that is (a) not finished (json exists), (b) not locked by another
# worker, (c) failed < 2 times and (d) whose model checkpoint exists. After each job it restarts from the top, so the
# list order is the priority order and jobs of a model still in training start as soon as the checkpoint appears.
# Resumable: finished jobs are skipped. Stop all workers with:  touch $I/results/cmap/STOP
# v2 (12-06): writes owner info into the lock dir and rewrites logs_console/QUEUE_STATUS.txt after every job.
set -u
GPU=$1; WID=$2; JOBS=$3
I=/data3/robotic_dog/lyy_ws/gram_innov; C=/data3/robotic_dog/lyy_ws/gram_compatibility; PY=$C/envs/lyy_gram_smoke_py311/bin/python
MODELS=${4:-$I/scripts/cmap/cm_models.txt}
RD=$I/results/cmap; LD=$I/logs_console/cmap; ST=$I/logs_console/cmap_status.log; RUNS=$I/runs/unitree_go2w_custom
mkdir -p $RD/.lock $RD/.fail $LD
export CONDA_PKGS_DIRS=$C/cache/conda XDG_CACHE_HOME=$C/cache/xdg CUDA_CACHE_PATH=$C/cache/cuda __GL_SHADER_DISK_CACHE_PATH=$C/cache/shaders
export TMPDIR=$I/tmp PYTHONNOUSERSITE=1 PYTHONPYCACHEPREFIX=$C/cache/pycache ISAACSIM_ACCEPT_EULA=Y OMNI_KIT_ACCEPT_EULA=YES WANDB_MODE=disabled OMP_NUM_THREADS=8 CUDA_VISIBLE_DEVICES=$GPU
unset PYTHONPATH PYTHONHOME
echo "worker $WID gpu $GPU start $(date -Is) jobs=$JOBS" >> $ST
model_info() {  # sets RUN ALG MODES; returns 1 if the model is not ready
  local l; l=$(grep "^$1|" $MODELS) || return 1
  IFS='|' read -r _k suf ALG MODES ck <<< "$l"
  RUN=$(ls $RUNS | grep "_${suf}$" | tail -1)
  [ -n "$RUN" ] && [ -f "$RUNS/$RUN/$ck" ] || return 1
  # a checkpoint younger than 2 minutes may still be being written
  [ $(( $(date +%s) - $(stat -c %Y "$RUNS/$RUN/$ck") )) -gt 120 ] || return 1
  return 0; }
while true; do
  [ -f $RD/STOP ] && { echo "worker $WID stop file seen $(date -Is)" >> $ST; exit 0; }
  ran=0; pending=0
  while IFS='|' read -r prio model suite tag ne envs args; do
    [ -z "$prio" ] && continue; case "$prio" in \#*) continue;; esac
    key="${model}__${suite}__${tag}"; out=$RD/$model/$suite/$tag
    [ -f "$out.json" ] && continue
    nf=$(cat $RD/.fail/$key 2>/dev/null || echo 0); [ "$nf" -ge 2 ] && continue
    model_info $model || { pending=1; continue; }
    mkdir $RD/.lock/$key 2>/dev/null || { pending=1; continue; }
    echo "w$WID gpu$GPU $(date +%s)" > $RD/.lock/$key/owner
    mkdir -p $RD/$model/$suite; KD=$I/cache/kit/cm_w$WID; mkdir -p $KD; LOG=$LD/$key.log; t0=$(date +%s)
    ( cd $I/code/gram_w
      for e in $envs; do export "$e"; done
      export W_OUT=$out W_MODES=$MODES
      timeout --signal=INT --kill-after=60 45m $PY -u -m source.w_eval --task Isaac-Velocity-Custom-Unitree-Go2W-v0 --alg_name $ALG \
        --id_context default --load_run "$RUN" --run_name cm_w$WID --logger tensorboard --device cuda:0 --headless --seed 1 \
        --num_envs $ne $args --kit_args "--/app/userConfigPath=$KD/u.json --/app/userDataPath=$KD/d --/app/userCachePath=$C/cache/kit/cache --/log/file=$KD/kit.log" \
        > $LOG 2>&1 < /dev/null )
    ex=$?; dt=$(( $(date +%s) - t0 ))
    if [ -f "$out.json" ]; then
      echo "OK $key exit=$ex ${dt}s gpu$GPU w$WID $(date +%m-%d_%H:%M) | $(grep -h '^\[W\] [a-z]* return' $LOG | sed 's/\[W\] //' | cut -c1-60 | tr '\n' ';')" >> $ST
    else
      echo $((nf + 1)) > $RD/.fail/$key
      echo "FAILED $key exit=$ex ${dt}s gpu$GPU w$WID $(date +%m-%d_%H:%M) tb=$(grep -c Traceback $LOG) | $(grep -h 'Error' $LOG | tail -1 | cut -c1-200)" >> $ST
    fi
    rm -rf $RD/.lock/$key; ran=1
    timeout 120 $PY $I/scripts/cmap/cm_qstatus.py > /dev/null 2>&1
    break
  done < $JOBS
  if [ $ran = 0 ]; then
    if [ $pending = 0 ]; then echo "worker $WID: nothing left $(date -Is)" >> $ST; exit 0; fi
    sleep 120
  fi
done
