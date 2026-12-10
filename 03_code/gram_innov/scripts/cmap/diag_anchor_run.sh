#!/bin/bash
# 12-10 02:05 coordinator diagnostic (§7.29 anchor loss 5.24 at identical weights): scripts/cmap/diag_anchor.py, one process, one
# rollout, exits inside the first minibatch before any optimiser step. Env = stage-A (e1) fine-tune env (single bFL teacher, anchor
# pphpshare model_9999), from pphpshare model_9999. Not a training (no run dir kept). Usage: diag_anchor_run.sh <gpu>
set -u
GPU=$1
R=/data3/robotic_dog/lyy_ws/gram_innov; C=/data3/robotic_dog/lyy_ws/gram_compatibility; PY=$C/envs/lyy_gram_smoke_py311/bin/python
export CONDA_PKGS_DIRS=$C/cache/conda PIP_CACHE_DIR=$C/cache/pip XDG_CACHE_HOME=$C/cache/xdg CUDA_CACHE_PATH=$C/cache/cuda __GL_SHADER_DISK_CACHE_PATH=$C/cache/shaders
export TMPDIR=$R/tmp PYTHONNOUSERSITE=1 PYTHONPYCACHEPREFIX=$C/cache/pycache ISAACSIM_ACCEPT_EULA=Y OMNI_KIT_ACCEPT_EULA=YES WANDB_MODE=disabled
export OMP_NUM_THREADS=8 CUDA_VISIBLE_DEVICES=$GPU; unset PYTHONPATH PYTHONHOME
TAG=diag_anchor; mkdir -p $R/cache/kit/$TAG
KIT="--/app/userConfigPath=$R/cache/kit/$TAG/u.json --/app/userDataPath=$R/cache/kit/$TAG/d --/app/userCachePath=$C/cache/kit/cache --/log/file=$R/cache/kit/$TAG/kit.log"
RUNS=$R/runs/unitree_go2w_custom; LR=$(ls $RUNS | grep "_go2w_pphpshare_s1$" | tail -1)
export GRAM_FAULT_FAMILY=1 GRAM_FF_MODE=kdead GRAM_HEAD_PEN=1 GRAM_TEACH_UPW=0.10 GRAM_TEACH_SETS=8+12 GRAM_LEGSHARE=1 \
       GRAM_TEACH=$R/tmp/teach1 GRAM_TEACH_BETA=1.0 GRAM_TEACH_ANCHOR=$RUNS/$LR/model_9999.pt GRAM_TEACH_ANCHOR_BETA=1.0
export DIAG_OUT=$R/results/ca/$TAG
AR=$(sed "s/--max_iterations 10000/--max_iterations 1/" $R/tmp/pp_args.txt)
cd $R/code/gram_wfam
timeout --signal=INT --kill-after=60 20m $PY -u $R/scripts/cmap/diag_anchor.py $AR --load_run $LR --checkpoint model_9999.pt --logger tensorboard --device cuda:0 --headless \
  --kit_args "$KIT" > $R/logs_console/$TAG.log 2>&1 < /dev/null
echo "diag $TAG exit $? $(date -Is)" >> $R/logs_console/$TAG.log
rm -rf $R/results/ca/_diag_runner_anchor
