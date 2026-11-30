#!/bin/bash
# Usage: screen_suite.sh <gpu_id> <train_run_folder> <short_name>
# Runs the zero-training selective-fallback screen over single-group-OOD scenarios, one after another.
# Launch detached:  setsid nohup screen_suite.sh ... > /dev/null 2>&1 &
set -u
GPU=$1; RUN=$2; NAME=$3
I=/data3/robotic_dog/lyy_ws/gram_innov
C=/data3/robotic_dog/lyy_ws/gram_compatibility
PY=$C/envs/lyy_gram_smoke_py311/bin/python

export CONDA_PKGS_DIRS=$C/cache/conda PIP_CACHE_DIR=$C/cache/pip XDG_CACHE_HOME=$C/cache/xdg
export CUDA_CACHE_PATH=$C/cache/cuda __GL_SHADER_DISK_CACHE_PATH=$C/cache/shaders
export TMPDIR=$I/tmp PYTHONNOUSERSITE=1 PYTHONPYCACHEPREFIX=$C/cache/pycache
export ISAACSIM_ACCEPT_EULA=Y OMNI_KIT_ACCEPT_EULA=YES WANDB_MODE=disabled
export OMP_NUM_THREADS=8 MKL_NUM_THREADS=8 OPENBLAS_NUM_THREADS=8
export CUDA_VISIBLE_DEVICES=$GPU
unset PYTHONPATH PYTHONHOME
mkdir -p $I/tmp $I/results/screen/$NAME $I/logs_console

STATUS=$I/logs_console/screen_$NAME.status
echo "start $(date -Is) run=$RUN" > $STATUS
# name | fault group | extra eval args
declare -a SC=(
  "id|none|"
  "mass6|env|--base_mass_min 6 --base_mass_max 6"
  "mass9|env|--base_mass_min 9 --base_mass_max 9"
  "motorfault|act|--motor_fault_indices 0 --motor_fault_indices 1 --motor_fault_indices 2 --motor_fault_indices 3 --motor_fault_indices 4 --motor_fault_indices 5 --motor_fault_indices 6 --motor_fault_indices 7 --motor_fault_indices 8 --motor_fault_indices 9 --motor_fault_indices 10 --motor_fault_indices 11"
  "motorweak05|act|--motor_strength_mult_min 0.5 --motor_strength_mult_max 0.5"
)
cd $I/code/gram
for item in "${SC[@]}"; do
  IFS='|' read -r tag grp args <<< "$item"
  KD=$I/cache/kit/screen_${NAME}_$tag; mkdir -p $KD
  KIT="--/app/userConfigPath=$KD/user.config.json --/app/userDataPath=$KD/data --/app/userCachePath=$C/cache/kit/cache --/log/file=$KD/kit.log"
  SCREEN_FAULT_GROUP=$grp SCREEN_OUT=$I/results/screen/$NAME/$tag.json \
  timeout --signal=INT --kill-after=60 2h $PY -u -m source.screen_eval --alg_name gram --id_context default \
     --load_run "$RUN" --run_name screen_$tag --logger tensorboard --device cuda:0 --headless --seed 1 \
     $args --kit_args "$KIT" > $I/logs_console/screen_${NAME}_$tag.log 2>&1
  echo "$tag exit=$? $(date -Is)" >> $STATUS
done
echo "done $(date -Is)" >> $STATUS
