#!/bin/bash
# B2 canary: re-run OLD eval lines (seed 1 / seed 2 checkpoints only) exactly as d1_worker.sh does, but from a chosen code tree and into a temp output dir; then compare json with results/ca bitwise.  # 运行前需自行设置：把占位符 /path/to/ws、gram_py311_env 换成自己的值
# usage: canary.sh <gpu> <tree> <outdir> <id>...
I=/path/to/ws/gram_innov; C=/path/to/ws/gram_compatibility; PY=$C/envs/gram_py311_env/bin/python
GPU=$1; TREE=$2; OUT=$3; shift 3; case $OUT in /*) ;; *) OUT=$I/$OUT;; esac; RUNS=$I/runs/unitree_go2w_custom; JOBS=$I/scripts/cmap/ca_jobs_d1c.txt; mkdir -p $OUT; SUM=$OUT/SUMMARY.txt
for want in "$@"; do
  case "$want" in *S3*|*S4*|*_s3*|*_s4*) echo "REFUSED $want (seed 3/4)" >> $SUM; continue;; esac
  line=$(grep "^$want|" $JOBS | head -1); IFS='|' read -r id kind model ne envs args modes <<< "$line"
  l=$(grep "^$model|" $I/scripts/cmap/cm_models.txt); IFS='|' read -r _k suf ALG _m ck <<< "$l"
  case "$suf" in *_s3|*_s4) echo "REFUSED $want ($suf)" >> $SUM; continue;; esac
  RUN=$(ls $RUNS | grep "_${suf}$" | tail -1)
  KD=$I/cache/kit/a1_canary; mkdir -p $KD
  KIT="--/app/userConfigPath=$KD/u.json --/app/userDataPath=$KD/d --/app/userCachePath=$C/cache/kit/cache --/log/file=$KD/kit.log"
  ( export CONDA_PKGS_DIRS=$C/cache/conda XDG_CACHE_HOME=$C/cache/xdg CUDA_CACHE_PATH=$C/cache/cuda __GL_SHADER_DISK_CACHE_PATH=$C/cache/shaders
    export TMPDIR=$I/tmp PYTHONNOUSERSITE=1 PYTHONPYCACHEPREFIX=$C/cache/pycache ISAACSIM_ACCEPT_EULA=Y OMNI_KIT_ACCEPT_EULA=YES WANDB_MODE=disabled OMP_NUM_THREADS=8 CUDA_VISIBLE_DEVICES=$GPU
    unset PYTHONPATH PYTHONHOME; cd $I/code/$TREE
    for e in $envs; do export "$e"; done; export W_OUT=$OUT/$id W_MODES=$modes
    timeout --signal=INT --kill-after=60 100m $PY -u -m source.ca_eval --task Isaac-Velocity-Custom-Unitree-Go2W-v0 --alg_name $ALG --id_context default \
      --load_run "$RUN" --run_name ca_w9 --logger tensorboard --device cuda:0 --headless --seed 1 --num_envs $ne $args --kit_args "$KIT" > $OUT/$id.log 2>&1 < /dev/null )
  ex=$?
  if [ -f $OUT/$id.json ]; then
    if cmp -s $OUT/$id.json $I/results/ca/$id.json; then r="JSON_IDENTICAL_BYTES"; else r="JSON_DIFFERS"; fi
  else r="NO_JSON"; fi
  echo "$id (model $model run $suf, tree $TREE) exit=$ex $r traceback=$(grep -a -c Traceback $OUT/$id.log)" >> $SUM
done
echo CANARY_DONE >> $SUM
