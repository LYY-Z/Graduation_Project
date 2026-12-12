#!/bin/bash
# 12-12 (coordinator 06:40): ONE eval worker for the G1 evals, d1_worker2.sh job handling unchanged, except:
#  - not tied to a GPU: before each job it takes the first GPU (0, 1) whose per-GPU slot flock it gets and that has < 2 of ours;
#  - ignores results/ca/P1HOLD (P1HOLD keeps the other D1 workers off while G1 runs);
#  - while results/ca/G1_LAST does not exist it does not exit when the file is empty (waits for P1-11 s3's lines).
#  - creates results/ca/G1EVAL at start (gpu_q46 then keeps 1 of the 4 slots for it), removes it and P1HOLD at the end.
# Usage: g1_worker.sh <worker_id> <jobs_file>
set -u
WID=$1; JOBS=$2; MAXO=2
I=/data3/robotic_dog/lyy_ws/gram_innov; C=/data3/robotic_dog/lyy_ws/gram_compatibility; PY=$C/envs/lyy_gram_smoke_py311/bin/python
RD=$I/results/ca; LD=$I/logs_console/ca; ST=$I/logs_console/ca_status.log; RUNS=$I/runs/unitree_go2w_custom; PL=$I/logs_console/PAUSED_FOR_USER.txt
mkdir -p $RD/.lock $RD/.fail $LD; touch $RD/G1EVAL
echo "ca-worker $WID start $(date -Is) jobs=$JOBS (g1_worker.sh, any GPU, slot guard $MAXO, ignores P1HOLD)" >> $ST
ours() { local n=0 p; for p in $(ps -u robotic_dog -o pid=,args= | awk '$2 ~ /lyy_gram_smoke_py311\/bin\/python$/ && /source\.train|source\.ca_eval|ca_rl_eval/ {print $1}'); do
    tr '\0' '\n' < /proc/$p/environ 2>/dev/null | grep -qx "CUDA_VISIBLE_DEVICES=$1" && n=$((n+1)); done; echo $n; }
while true; do
  [ -f $RD/STOP ] && { echo "ca-worker $WID stop file seen $(date -Is)" >> $ST; break; }
  ran=0
  while IFS='|' read -r id kind model ne envs args modes; do
    [ -z "$id" ] && continue; case "$id" in \#*) continue;; esac
    out=$RD/$id; [ -f "$out.json" ] && continue
    nf=$(cat $RD/.fail/$id 2>/dev/null || echo 0); [ "$nf" -ge 2 ] && continue
    [ -d $RD/.lock/$id ] && continue
    w=0; GPU=""; while true; do
      for g in 0 1; do exec 9>$RD/.slot_gpu$g; flock 9
        [ $(ours $g) -lt $MAXO ] && { GPU=$g; break; }
        flock -u 9; exec 9>&-; done
      [ -n "$GPU" ] && break
      [ $w = 0 ] && echo "$(date -Is) G1 worker $WID waits for a slot before $id" >> $PL
      w=1; sleep $((50 + RANDOM % 20)); done
    [ $w = 1 ] && echo "$(date -Is) G1 worker $WID resumes on GPU $GPU" >> $PL
    mkdir $RD/.lock/$id 2>/dev/null || { flock -u 9; exec 9>&-; continue; }
    ( sleep 45; flock -u 9 ) &
    echo "w$WID gpu$GPU $(date +%s)" > $RD/.lock/$id/owner
    KD=$I/cache/kit/ca_w$WID; mkdir -p $KD; LOG=$LD/$id.log; t0=$(date +%s)
    KIT="--/app/userConfigPath=$KD/u.json --/app/userDataPath=$KD/d --/app/userCachePath=$C/cache/kit/cache --/log/file=$KD/kit.log"
    ( exec 9>&-; l=$(grep "^$model|" $I/scripts/cmap/cm_models.txt); IFS='|' read -r _k suf ALG _m ck <<< "$l"
      RUN=$(ls $RUNS | grep "_${suf}$" | tail -1)
      export CONDA_PKGS_DIRS=$C/cache/conda XDG_CACHE_HOME=$C/cache/xdg CUDA_CACHE_PATH=$C/cache/cuda __GL_SHADER_DISK_CACHE_PATH=$C/cache/shaders
      export TMPDIR=$I/tmp PYTHONNOUSERSITE=1 PYTHONPYCACHEPREFIX=$C/cache/pycache ISAACSIM_ACCEPT_EULA=Y OMNI_KIT_ACCEPT_EULA=YES WANDB_MODE=disabled OMP_NUM_THREADS=8 CUDA_VISIBLE_DEVICES=$GPU
      unset PYTHONPATH PYTHONHOME
      cd $I/code/gram_w; for e in $envs; do export "$e"; done; export W_OUT=$out W_MODES=$modes
      timeout --signal=INT --kill-after=60 100m $PY -u -m source.ca_eval --task Isaac-Velocity-Custom-Unitree-Go2W-v0 --alg_name $ALG \
        --id_context default --load_run "$RUN" --run_name ca_w$WID --logger tensorboard --device cuda:0 --headless --seed 1 \
        --num_envs $ne $args --kit_args "$KIT" > $LOG 2>&1 < /dev/null )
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
    [ -f $RD/G1_LAST ] || { sleep 60; continue; }
    if ls $RD/.lock/ 2>/dev/null | grep -q "^G1W_\|^P1TW_"; then sleep 60; continue; fi
    echo "ca-worker $WID: nothing left $(date -Is)" >> $ST; break
  fi
done
rm -f $RD/G1EVAL $RD/P1HOLD; echo "$(date -Is) G1 worker $WID ended; G1EVAL and P1HOLD removed (other eval workers may claim jobs again)" >> $PL
