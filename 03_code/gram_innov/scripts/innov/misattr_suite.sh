#!/bin/bash
# Usage: misattr_suite.sh <gpu> <alg> <run> <name> <modes>
# Is "environment change misread as fault" general? Non-actuator OOD scenarios, evaluated with screen_eval_v2 (code/gram).
set -u
GPU=$1; ALG=$2; RUN=$3; NAME=$4; MODES=$5
I=/data3/robotic_dog/lyy_ws/gram_innov; C=/data3/robotic_dog/lyy_ws/gram_compatibility; PY=$C/envs/lyy_gram_smoke_py311/bin/python
export CONDA_PKGS_DIRS=$C/cache/conda XDG_CACHE_HOME=$C/cache/xdg CUDA_CACHE_PATH=$C/cache/cuda __GL_SHADER_DISK_CACHE_PATH=$C/cache/shaders
export TMPDIR=$I/tmp PYTHONNOUSERSITE=1 PYTHONPYCACHEPREFIX=$C/cache/pycache ISAACSIM_ACCEPT_EULA=Y OMNI_KIT_ACCEPT_EULA=YES WANDB_MODE=disabled OMP_NUM_THREADS=8 CUDA_VISIBLE_DEVICES=$GPU
unset PYTHONPATH PYTHONHOME
mkdir -p $I/results/misattr/$NAME; ST=$I/logs_console/misattr_$NAME.status; echo "start $(date -Is) run=$RUN" > $ST
declare -a SC=(
  "mass6|--base_mass_min 6 --base_mass_max 6"
  "slope10|--terrain_slope_degrees 10"
  "rough10|--terrain_roughness_cm 10"
  "fric002|--friction_mult_min 0.02 --friction_mult_max 0.02"
  "backhip|--action_mult_indices 2 --action_mult_indices 3"
)
cd $I/code/gram
for item in "${SC[@]}"; do
  tag=${item%%|*}; args=${item#*|}; KD=$I/cache/kit/ma_${NAME}_$tag; mkdir -p $KD
  SCREEN_FAULT_GROUP=none SCREEN_MODES=$MODES SCREEN_OUT=$I/results/misattr/$NAME/$tag.json \
  timeout --signal=INT 7200 $PY -u -m source.screen_eval_v2 --alg_name $ALG --id_context default --load_run "$RUN" \
    --run_name ma_$tag --logger tensorboard --device cuda:0 --headless --seed 1 $args \
    --kit_args "--/app/userConfigPath=$KD/u.json --/app/userDataPath=$KD/d --/app/userCachePath=$C/cache/kit/cache --/log/file=$KD/kit.log" \
    > $I/logs_console/ma_${NAME}_$tag.log 2>&1
  echo "$tag exit=$? $(date -Is)" >> $ST
done
echo "done $(date -Is)" >> $ST
