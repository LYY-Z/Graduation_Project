#!/bin/bash
# Usage: [GRAM_FAULT_FAMILY=1 GRAM_FF_*=...] run_wfam.sh <gpu_id> <run_tag> <timeout_hours> [extra source.train args...]
# Copy of run_innov_go2w.sh that trains from the wfam worktree (code/gram_wfam: extended fault family, default off).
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
cd $R/code/gram_wfam
CMD=("$PY" -u -m source.train --run_name "$TAG" --logger tensorboard --device cuda:0 --headless "$@" --kit_args "$KIT")
{
  echo "start: $(date -Is)  host: $(hostname)  gpu: $GPU  git: $(git rev-parse --short HEAD)  fault_family: ${GRAM_FAULT_FAMILY:-0}"
  env | grep '^GRAM_' | sort
  echo "cmd: ${CMD[*]}"
} > $R/runs/_console/$TAG.log
setsid nohup timeout --signal=INT --kill-after=120 "${HOURS}h" "${CMD[@]}" >> $R/runs/_console/$TAG.log 2>&1 < /dev/null &
echo "launched pid=$! tag=$TAG log=$R/runs/_console/$TAG.log"
