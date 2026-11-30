#!/bin/bash
# Usage: [GRAM_HIDE_MOTOR_CONTEXT=1] fault_eval_suite.sh <gpu_id> <alg_name> <train_run_folder> <short_name>
# Round-2 evaluation (value of fault identification). For each scenario runs two modes via source.screen_eval:
#   full = teacher with context (motor dims zeroed if GRAM_HIDE_MOTOR_CONTEXT=1), gram = deployed student / GRAM.
set -u
GPU=$1; ALG=$2; RUN=$3; NAME=$4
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
mkdir -p $I/tmp $I/results/fault/$NAME $I/logs_console
STATUS=$I/logs_console/fault_$NAME.status
echo "start $(date -Is) run=$RUN alg=$ALG hide=${GRAM_HIDE_MOTOR_CONTEXT:-0}" > $STATUS
ALLM=""; for m in $(seq 0 11); do ALLM="$ALLM --motor_fault_indices $m"; done
declare -a SC=(
  "id|"
  "motorfault|$ALLM"
  "fault_hip|--motor_fault_indices 0 --motor_fault_indices 1 --motor_fault_indices 2 --motor_fault_indices 3"
  "fault_thigh|--motor_fault_indices 4 --motor_fault_indices 5 --motor_fault_indices 6 --motor_fault_indices 7"
  "fault_calf|--motor_fault_indices 8 --motor_fault_indices 9 --motor_fault_indices 10 --motor_fault_indices 11"
  "motorweak05|--motor_strength_mult_min 0.5 --motor_strength_mult_max 0.5"
  "mass9|--base_mass_min 9 --base_mass_max 9"
)
cd $I/code/gram
for item in "${SC[@]}"; do
  tag=${item%%|*}; args=${item#*|}
  KD=$I/cache/kit/fault_${NAME}_$tag; mkdir -p $KD
  KIT="--/app/userConfigPath=$KD/user.config.json --/app/userDataPath=$KD/data --/app/userCachePath=$C/cache/kit/cache --/log/file=$KD/kit.log"
  SCREEN_FAULT_GROUP=none SCREEN_MODES=full,gram SCREEN_OUT=$I/results/fault/$NAME/$tag.json \
  timeout --signal=INT --kill-after=60 2h $PY -u -m source.screen_eval --alg_name $ALG --id_context default \
     --load_run "$RUN" --run_name fault_$tag --logger tensorboard --device cuda:0 --headless --seed 1 \
     $args --kit_args "$KIT" > $I/logs_console/fault_${NAME}_$tag.log 2>&1
  echo "$tag exit=$? $(date -Is)" >> $STATUS
done
echo "done $(date -Is)" >> $STATUS
