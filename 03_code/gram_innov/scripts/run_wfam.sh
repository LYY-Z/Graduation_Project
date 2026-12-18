#!/bin/bash
# Usage: [GRAM_FAULT_FAMILY=1 GRAM_FF_*=...] run_wfam.sh <gpu_id> <run_tag> <timeout_hours> [extra source.train args...]
# Copy of run_innov_go2w.sh that trains from the wfam worktree (code/gram_wfam: extended fault family, default off).
set -u
GPU=$1; TAG=$2; HOURS=$3; shift 3
# 12-14 coordinator: 8 h timeouts cut 14500-it from-scratch runs short. If tmp/RUN_WFAM_MIN_HOURS exists (one integer), every launch
# whose tag does not contain "smoke" gets timeout max(<timeout_hours>, that value). Smoke runs keep their own (short) safety cap.
MINF=/data3/robotic_dog/lyy_ws/gram_innov/tmp/RUN_WFAM_MIN_HOURS; HOURS0=$HOURS
if [ -f $MINF ] && [[ "$TAG" != *smoke* ]]; then MINH=$(tr -dc 0-9 < $MINF); [ -n "$MINH" ] && [ "${HOURS%%.*}" -lt "$MINH" ] && HOURS=$MINH; fi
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
  echo "timeout: ${HOURS}h (requested ${HOURS0}h)"
  echo "start: $(date -Is)  host: $(hostname)  gpu: $GPU  git: $(git rev-parse --short HEAD)  fault_family: ${GRAM_FAULT_FAMILY:-0}"
  env | grep '^GRAM_' | sort
  echo "cmd: ${CMD[*]}"
} > $R/runs/_console/$TAG.log
setsid nohup timeout --signal=INT --kill-after=120 "${HOURS}h" "${CMD[@]}" >> $R/runs/_console/$TAG.log 2>&1 < /dev/null &
echo "launched pid=$! tag=$TAG log=$R/runs/_console/$TAG.log"
