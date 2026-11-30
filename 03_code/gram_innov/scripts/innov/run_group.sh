#!/bin/bash
# Usage: [VAR=value ...] run_innov.sh <gpu_id> <run_tag> <timeout_hours> [extra source.train args...]
# Innovation-workspace copy of run_gram.sh: trains from gram_innov/code/gram, writes to gram_innov/runs.
# Extra environment variables (e.g. GRAM_HIDE_MOTOR_CONTEXT=1) are passed through to the training process.
set -u
GPU=$1; TAG=$2; HOURS=$3; shift 3
R=/data3/robotic_dog/lyy_ws/gram_innov
C=/data3/robotic_dog/lyy_ws/gram_compatibility
PY=$C/envs/lyy_gram_smoke_py311/bin/python

export CONDA_PKGS_DIRS=$C/cache/conda PIP_CACHE_DIR=$C/cache/pip XDG_CACHE_HOME=$C/cache/xdg
export CUDA_CACHE_PATH=$C/cache/cuda __GL_SHADER_DISK_CACHE_PATH=$C/cache/shaders
export TMPDIR=$R/tmp PYTHONNOUSERSITE=1 PYTHONPYCACHEPREFIX=$C/cache/pycache
export ISAACSIM_ACCEPT_EULA=Y OMNI_KIT_ACCEPT_EULA=YES WANDB_MODE=disabled
export OMP_NUM_THREADS=8 MKL_NUM_THREADS=8 OPENBLAS_NUM_THREADS=8
export CUDA_VISIBLE_DEVICES=$GPU
unset PYTHONPATH PYTHONHOME
mkdir -p $R/tmp $R/runs/_console $R/cache/kit/$TAG

KIT="--/app/userConfigPath=$R/cache/kit/$TAG/user.config.json --/app/userDataPath=$R/cache/kit/$TAG/data --/app/userCachePath=$C/cache/kit/cache --/log/file=$R/cache/kit/$TAG/kit.log"
cd $R/code/gram_group
CMD=("$PY" -u -m source.train --run_name "$TAG" --logger tensorboard --device cuda:0 --headless "$@" --kit_args "$KIT")
{
  echo "start: $(date -Is)  host: $(hostname)  gpu: $GPU  git: $(git rev-parse --short HEAD)  hide_motor: ${GRAM_HIDE_MOTOR_CONTEXT:-0}"
  echo "cmd: ${CMD[*]}"
} > $R/runs/_console/$TAG.log
setsid nohup timeout --signal=INT --kill-after=120 "${HOURS}h" "${CMD[@]}" >> $R/runs/_console/$TAG.log 2>&1 < /dev/null &
echo "launched pid=$! tag=$TAG log=$R/runs/_console/$TAG.log"
