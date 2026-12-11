#!/bin/bash
# 12-11 S7.50 switch-off regression helper: run ONE job of a ca_jobs file exactly like ca_worker.sh does, but with the UNPATCHED
# original ca_eval (code/gram_w/source/ca_eval_orig1211.py = copy of ca_eval.py.bak_1211det). Output results/ca/<out_id>.
# Usage: det_origrun.sh <gpu> <jobs_file> <job_id> <out_id>
set -u
GPU=$1; JOBS=$2; JID=$3; OID=$4
I=/data3/robotic_dog/lyy_ws/gram_innov; C=/data3/robotic_dog/lyy_ws/gram_compatibility; PY=$C/envs/lyy_gram_smoke_py311/bin/python
RD=$I/results/ca; LD=$I/logs_console/ca; RUNS=$I/runs/unitree_go2w_custom
IFS='|' read -r id kind model ne envs args modes < <(grep "^$JID|" $I/scripts/cmap/$JOBS | head -1)
[ "$id" = "$JID" ] || { echo "job $JID not found"; exit 1; }
l=$(grep "^$model|" $I/scripts/cmap/cm_models.txt); IFS='|' read -r _k suf ALG _m ck <<< "$l"
RUN=$(ls $RUNS | grep "_${suf}$" | tail -1)
KD=$I/cache/kit/ca_wdetorig; mkdir -p $KD; LOG=$LD/$OID.log; out=$RD/$OID
KIT="--/app/userConfigPath=$KD/u.json --/app/userDataPath=$KD/d --/app/userCachePath=$C/cache/kit/cache --/log/file=$KD/kit.log"
export CONDA_PKGS_DIRS=$C/cache/conda XDG_CACHE_HOME=$C/cache/xdg CUDA_CACHE_PATH=$C/cache/cuda __GL_SHADER_DISK_CACHE_PATH=$C/cache/shaders
export TMPDIR=$I/tmp PYTHONNOUSERSITE=1 PYTHONPYCACHEPREFIX=$C/cache/pycache ISAACSIM_ACCEPT_EULA=Y OMNI_KIT_ACCEPT_EULA=YES WANDB_MODE=disabled OMP_NUM_THREADS=8 CUDA_VISIBLE_DEVICES=$GPU
unset PYTHONPATH PYTHONHOME
cd $I/code/gram_w; for e in $envs; do export "$e"; done; export W_OUT=$out W_MODES=$modes
t0=$(date +%s)
timeout --signal=INT --kill-after=60 100m $PY -u -m source.ca_eval_orig1211 --task Isaac-Velocity-Custom-Unitree-Go2W-v0 --alg_name $ALG \
  --id_context default --load_run "$RUN" --run_name ca_wdetorig --logger tensorboard --device cuda:0 --headless --seed 1 \
  --num_envs $ne $args --kit_args "$KIT" > $LOG 2>&1 < /dev/null
echo "ORIGRUN $OID from $JID exit=$? $(( $(date +%s) - t0 ))s gpu$GPU $(date +%m-%d_%H:%M) json=$( [ -f $out.json ] && echo yes || echo no )" >> $I/logs_console/ca_status.log
