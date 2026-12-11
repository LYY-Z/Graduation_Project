#!/bin/bash
# 12-12 v2 (03:50): as d1_worker.sh, but waits OUTSIDE the flock and also while results/ca/P1HOLD exists (P1 specialist
# launches have priority). v1 header:
# 12-12 D1 (S7.53) copy of ca_worker.sh (unchanged job handling) + slot guard (coordinator 02:10):
# before claiming each job, under a per-GPU flock, wait while >= D1_MAXOURS (default 2) of OUR GPU processes run on this GPU.
# "Ours" = lyy_gram_smoke_py311 python running source.train / source.ca_eval / ca_rl_eval whose CUDA_VISIBLE_DEVICES == this GPU
# (read from /proc/<pid>/environ; visible from process start, unlike nvidia-smi). Idle worker loops (bash, no GPU) are not counted.
# So if another worker (e.g. pshw1) picks up a job, this worker finishes its current job and then waits. Waits are logged to PAUSED.
# The flock is released 45 s after a job starts (its python is then in ps), so two workers on one GPU cannot both pass the check.
# Usage: d1_worker.sh <gpu> <worker_id> <jobs_file>
set -u
GPU=$1; WID=$2; JOBS=$3; MAXO=${D1_MAXOURS:-2}
I=/data3/robotic_dog/lyy_ws/gram_innov; C=/data3/robotic_dog/lyy_ws/gram_compatibility; PY=$C/envs/lyy_gram_smoke_py311/bin/python
RD=$I/results/ca; LD=$I/logs_console/ca; ST=$I/logs_console/ca_status.log; RUNS=$I/runs/unitree_go2w_custom; PL=$I/logs_console/PAUSED_FOR_USER.txt
mkdir -p $RD/.lock $RD/.fail $LD
echo "ca-worker $WID gpu $GPU start $(date -Is) jobs=$JOBS (d1_worker.sh, slot guard $MAXO)" >> $ST
gpu_busy() { local u t; read u t < <(nvidia-smi --query-gpu=memory.used,memory.total --format=csv,noheader,nounits -i $GPU | tr -d ',');
  [ $(( 100 * u / t )) -gt 88 ]; }
ours() { local n=0 p; for p in $(ps -u robotic_dog -o pid=,args= | awk '$2 ~ /lyy_gram_smoke_py311\/bin\/python$/ && /source\.train|source\.ca_eval|ca_rl_eval/ {print $1}'); do
    tr '\0' '\n' < /proc/$p/environ 2>/dev/null | grep -qx "CUDA_VISIBLE_DEVICES=$GPU" && n=$((n+1)); done; echo $n; }
[ "${D1_OURS_ONLY:-0}" = 1 ] && { ours; exit 0; }   # test hook: print the count and exit
while true; do
  [ -f $RD/STOP ] && { echo "ca-worker $WID stop file seen $(date -Is)" >> $ST; exit 0; }
  ran=0
  while IFS='|' read -r id kind model ne envs args modes; do
    [ -z "$id" ] && continue; case "$id" in \#*) continue;; esac
    out=$RD/$id; [ -f "$out.json" ] && continue
    nf=$(cat $RD/.fail/$id 2>/dev/null || echo 0); [ "$nf" -ge 2 ] && continue
    [ -d $RD/.lock/$id ] && continue
    w=0; while true; do   # v2: the flock is held only while checking + starting, never while waiting; P1HOLD = trainings first
      exec 9>$RD/.slot_gpu$GPU; flock 9
      [ ! -f $RD/P1HOLD ] && [ $(ours) -lt $MAXO ] && break
      flock -u 9; exec 9>&-
      [ $w = 0 ] && echo "$(date -Is) D1 (S7.53) worker $WID waits before its next job: $(ours) of our GPU processes on GPU $GPU (limit $MAXO)$([ -f $RD/P1HOLD ] && echo ', P1HOLD set')" >> $PL
      w=1; sleep $((50 + RANDOM % 20)); done
    [ $w = 1 ] && echo "$(date -Is) D1 (S7.53) worker $WID resumes on GPU $GPU ($(ours) of ours running)" >> $PL
    mkdir $RD/.lock/$id 2>/dev/null || { flock -u 9; exec 9>&-; continue; }
    ( sleep 45; flock -u 9 ) &
    while gpu_busy; do sleep 60; done
    echo "w$WID gpu$GPU $(date +%s)" > $RD/.lock/$id/owner
    KD=$I/cache/kit/ca_w$WID; mkdir -p $KD; LOG=$LD/$id.log; t0=$(date +%s)
    KIT="--/app/userConfigPath=$KD/u.json --/app/userDataPath=$KD/d --/app/userCachePath=$C/cache/kit/cache --/log/file=$KD/kit.log"
    if [ "$kind" = rl ]; then
      ( exec 9>&-; source $I/scripts/cmap/rl_env.sh; export CUDA_VISIBLE_DEVICES=$GPU
        l=$(grep "^$model|" $I/scripts/cmap/rl_models.txt); IFS='|' read -r _k tag TASK ckn <<< "$l"
        CK=$(ls -d $RL/logs/rsl_rl/*/*_${tag} | tail -1)/$ckn
        cd $I/scripts/cmap; for e in $envs; do export "$e"; done; export W_OUT=$out
        timeout --signal=INT --kill-after=60 100m $PY -u ca_rl_eval.py --task $TASK --checkpoint "$CK" --headless --num_envs $ne --seed 1 $args \
          --kit_args "$KIT" > $LOG 2>&1 < /dev/null )
    else
      ( exec 9>&-; l=$(grep "^$model|" $I/scripts/cmap/cm_models.txt); IFS='|' read -r _k suf ALG _m ck <<< "$l"
        RUN=$(ls $RUNS | grep "_${suf}$" | tail -1)
        export CONDA_PKGS_DIRS=$C/cache/conda XDG_CACHE_HOME=$C/cache/xdg CUDA_CACHE_PATH=$C/cache/cuda __GL_SHADER_DISK_CACHE_PATH=$C/cache/shaders
        export TMPDIR=$I/tmp PYTHONNOUSERSITE=1 PYTHONPYCACHEPREFIX=$C/cache/pycache ISAACSIM_ACCEPT_EULA=Y OMNI_KIT_ACCEPT_EULA=YES WANDB_MODE=disabled OMP_NUM_THREADS=8 CUDA_VISIBLE_DEVICES=$GPU
        unset PYTHONPATH PYTHONHOME
        cd $I/code/gram_w; for e in $envs; do export "$e"; done; export W_OUT=$out W_MODES=$modes
        timeout --signal=INT --kill-after=60 100m $PY -u -m source.ca_eval --task Isaac-Velocity-Custom-Unitree-Go2W-v0 --alg_name $ALG \
          --id_context default --load_run "$RUN" --run_name ca_w$WID --logger tensorboard --device cuda:0 --headless --seed 1 \
          --num_envs $ne $args --kit_args "$KIT" > $LOG 2>&1 < /dev/null )
    fi
    ex=$?; dt=$(( $(date +%s) - t0 )); exec 9>&-
    if [ -f "$out.json" ]; then
      echo "OK $id exit=$ex ${dt}s gpu$GPU w$WID $(date +%m-%d_%H:%M) | $(grep -h '^\[W\] [^ ]* return' $LOG | sed 's/\[W\] //' | cut -c1-48 | tr '\n' ';')" >> $ST
    else
      echo $((nf + 1)) > $RD/.fail/$id
      echo "FAILED $id exit=$ex ${dt}s gpu$GPU w$WID $(date +%m-%d_%H:%M) tb=$(grep -c Traceback $LOG) | $(grep -h 'Error' $LOG | tail -1 | cut -c1-200)" >> $ST
    fi
    rm -rf $RD/.lock/$id; ran=1; break
  done < $JOBS
  if [ $ran = 0 ]; then
    if ls $RD/.lock/ 2>/dev/null | grep -q .; then sleep 60; continue; fi
    echo "ca-worker $WID: nothing left $(date -Is)" >> $ST; exit 0
  fi
done
