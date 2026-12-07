#!/bin/bash
# 12-07 cause-analysis job worker. Usage: ca_worker.sh <gpu> <worker_id> <jobs_file>
# Job line: id|kind|model|num_envs|ENV=V ENV2=V2 ...|extra CLI args|modes      kind = ca (ca_eval.py, GRAM-code models from
# cm_models.txt) or rl (ca_rl_eval.py, robot_lab models from rl_models.txt; modes ignored).  '#' lines ignored.
# Output results/ca/<id>.json/.npz; log logs_console/ca/<id>.log; one line per job in logs_console/ca_status.log.
# Top-down, first job not done / not locked / failed < 2; resumable (done jobs skipped). Stop: touch results/ca/STOP.
# Waits while the GPU's memory is > 88 % (shared machine). Timeout 100 min per job.
set -u
GPU=$1; WID=$2; JOBS=$3
I=/data3/robotic_dog/lyy_ws/gram_innov; C=/data3/robotic_dog/lyy_ws/gram_compatibility; PY=$C/envs/lyy_gram_smoke_py311/bin/python
RD=$I/results/ca; LD=$I/logs_console/ca; ST=$I/logs_console/ca_status.log; RUNS=$I/runs/unitree_go2w_custom
mkdir -p $RD/.lock $RD/.fail $LD
echo "ca-worker $WID gpu $GPU start $(date -Is) jobs=$JOBS" >> $ST
gpu_busy() { local u t; read u t < <(nvidia-smi --query-gpu=memory.used,memory.total --format=csv,noheader,nounits -i $GPU | tr -d ',');
  [ $(( 100 * u / t )) -gt 88 ]; }
while true; do
  [ -f $RD/STOP ] && { echo "ca-worker $WID stop file seen $(date -Is)" >> $ST; exit 0; }
  ran=0
  while IFS='|' read -r id kind model ne envs args modes; do
    [ -z "$id" ] && continue; case "$id" in \#*) continue;; esac
    out=$RD/$id; [ -f "$out.json" ] && continue
    nf=$(cat $RD/.fail/$id 2>/dev/null || echo 0); [ "$nf" -ge 2 ] && continue
    mkdir $RD/.lock/$id 2>/dev/null || continue
    while gpu_busy; do sleep 60; done
    echo "w$WID gpu$GPU $(date +%s)" > $RD/.lock/$id/owner
    KD=$I/cache/kit/ca_w$WID; mkdir -p $KD; LOG=$LD/$id.log; t0=$(date +%s)
    KIT="--/app/userConfigPath=$KD/u.json --/app/userDataPath=$KD/d --/app/userCachePath=$C/cache/kit/cache --/log/file=$KD/kit.log"
    if [ "$kind" = rl ]; then
      ( source $I/scripts/cmap/rl_env.sh; export CUDA_VISIBLE_DEVICES=$GPU
        l=$(grep "^$model|" $I/scripts/cmap/rl_models.txt); IFS='|' read -r _k tag TASK ckn <<< "$l"
        CK=$(ls -d $RL/logs/rsl_rl/*/*_${tag} | tail -1)/$ckn
        cd $I/scripts/cmap; for e in $envs; do export "$e"; done; export W_OUT=$out
        timeout --signal=INT --kill-after=60 100m $PY -u ca_rl_eval.py --task $TASK --checkpoint "$CK" --headless --num_envs $ne --seed 1 $args \
          --kit_args "$KIT" > $LOG 2>&1 < /dev/null )
    else
      ( l=$(grep "^$model|" $I/scripts/cmap/cm_models.txt); IFS='|' read -r _k suf ALG _m ck <<< "$l"
        RUN=$(ls $RUNS | grep "_${suf}$" | tail -1)
        export CONDA_PKGS_DIRS=$C/cache/conda XDG_CACHE_HOME=$C/cache/xdg CUDA_CACHE_PATH=$C/cache/cuda __GL_SHADER_DISK_CACHE_PATH=$C/cache/shaders
        export TMPDIR=$I/tmp PYTHONNOUSERSITE=1 PYTHONPYCACHEPREFIX=$C/cache/pycache ISAACSIM_ACCEPT_EULA=Y OMNI_KIT_ACCEPT_EULA=YES WANDB_MODE=disabled OMP_NUM_THREADS=8 CUDA_VISIBLE_DEVICES=$GPU
        unset PYTHONPATH PYTHONHOME
        cd $I/code/gram_w; for e in $envs; do export "$e"; done; export W_OUT=$out W_MODES=$modes
        timeout --signal=INT --kill-after=60 100m $PY -u -m source.ca_eval --task Isaac-Velocity-Custom-Unitree-Go2W-v0 --alg_name $ALG \
          --id_context default --load_run "$RUN" --run_name ca_w$WID --logger tensorboard --device cuda:0 --headless --seed 1 \
          --num_envs $ne $args --kit_args "$KIT" > $LOG 2>&1 < /dev/null )
    fi
    ex=$?; dt=$(( $(date +%s) - t0 ))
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
