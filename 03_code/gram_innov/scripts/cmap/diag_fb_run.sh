#!/bin/bash
# 12-10 §7.33 B: front-back / 180-degree symmetry check (scripts/cmap/diag_fb.py). Usage: diag_fb_run.sh <gpu>. No training.
# Result results/ca/diag_fb.json, log logs_console/diag_fb.log. Same env set-up as diag_run.sh d1 (healthy, pphpshare model_9999).
set -u
GPU=$1
R=/data3/robotic_dog/lyy_ws/gram_innov; C=/data3/robotic_dog/lyy_ws/gram_compatibility; PY=$C/envs/lyy_gram_smoke_py311/bin/python
export CONDA_PKGS_DIRS=$C/cache/conda PIP_CACHE_DIR=$C/cache/pip XDG_CACHE_HOME=$C/cache/xdg CUDA_CACHE_PATH=$C/cache/cuda __GL_SHADER_DISK_CACHE_PATH=$C/cache/shaders
export TMPDIR=$R/tmp PYTHONNOUSERSITE=1 PYTHONPYCACHEPREFIX=$C/cache/pycache ISAACSIM_ACCEPT_EULA=Y OMNI_KIT_ACCEPT_EULA=YES WANDB_MODE=disabled
export OMP_NUM_THREADS=8 CUDA_VISIBLE_DEVICES=$GPU; unset PYTHONPATH PYTHONHOME
TAG=diag_fb; mkdir -p $R/cache/kit/$TAG
KIT="--/app/userConfigPath=$R/cache/kit/$TAG/u.json --/app/userDataPath=$R/cache/kit/$TAG/d --/app/userCachePath=$C/cache/kit/cache --/log/file=$R/cache/kit/$TAG/kit.log"
RUNS=$R/runs/unitree_go2w_custom
export GRAM_FAULT_FAMILY=1 GRAM_FF_MODE=sets GRAM_FF_SETS="" GRAM_HEAD_PEN=1 GRAM_LEGSHARE=1
LR=$(ls $RUNS | grep "_go2w_pphpshare_s1$" | tail -1); CK=model_9999.pt; AR=$(cat $R/tmp/pp_args.txt)
export DIAG_OUT=$R/results/ca/diag_fb
cd $R/code/gram_wfam
timeout --signal=INT --kill-after=60 30m $PY -u $R/scripts/cmap/diag_fb.py $AR --load_run $LR --checkpoint $CK --logger tensorboard --device cuda:0 --headless \
  --kit_args "$KIT" > $R/logs_console/diag_fb.log 2>&1 < /dev/null
echo "diag fb exit $? $(date -Is)" >> $R/logs_console/diag_fb.log
rm -rf $R/results/ca/_diag_runner_fb
