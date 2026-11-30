#!/bin/bash
# Usage: run_eval.sh <gpu_id> <eval_tag> <train_run_folder> [extra source.eval args...]
# Example: run_eval.sh 0 gram_s1_mass9 2026-11-26_22-44-30_gram_default_s1 --alg_name gram --id_context default --base_mass_min 9 --base_mass_max 9
# Runs in the foreground (evaluation takes minutes); output goes to the screen and to runs/_console/eval_<tag>.log
set -u
GPU=$1; TAG=$2; RUN=$3; shift 3
R=/data3/robotic_dog/lyy_ws/gram_repro
C=/data3/robotic_dog/lyy_ws/gram_compatibility
PY=$C/envs/lyy_gram_smoke_py311/bin/python

export CONDA_PKGS_DIRS=$C/cache/conda PIP_CACHE_DIR=$C/cache/pip XDG_CACHE_HOME=$C/cache/xdg
export CUDA_CACHE_PATH=$C/cache/cuda __GL_SHADER_DISK_CACHE_PATH=$C/cache/shaders
export TMPDIR=$R/tmp PYTHONNOUSERSITE=1 PYTHONPYCACHEPREFIX=$C/cache/pycache
export ISAACSIM_ACCEPT_EULA=Y OMNI_KIT_ACCEPT_EULA=YES WANDB_MODE=disabled
export OMP_NUM_THREADS=8 MKL_NUM_THREADS=8 OPENBLAS_NUM_THREADS=8
export CUDA_VISIBLE_DEVICES=$GPU
unset PYTHONPATH PYTHONHOME
mkdir -p $R/tmp $R/runs/_console $R/cache/kit/eval_$TAG

KIT="--/app/userConfigPath=$R/cache/kit/eval_$TAG/user.config.json --/app/userDataPath=$R/cache/kit/eval_$TAG/data --/app/userCachePath=$C/cache/kit/cache --/log/file=$R/cache/kit/eval_$TAG/kit.log"
cd $R/code/gram
timeout --signal=INT --kill-after=60 2h "$PY" -u -m source.eval --load_run "$RUN" --run_name "$TAG" --logger tensorboard \
  --device cuda:0 --headless --print_stats "$@" --kit_args "$KIT" 2>&1 | tee $R/runs/_console/eval_$TAG.log
