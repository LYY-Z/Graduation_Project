#!/bin/bash
# Usage: generality_suite.sh <gpu> <alg> <run> <name> <modes> <codedir> [gate_pt] [scenario_set]
# 7.16: is source misattribution general? Evaluates one model on confounder scenarios.
#   scenario_set = conf (default): non-fault / mixed confounders
#   scenario_set = sweep: graded-trust oracle sweep scenarios (loads + faults)
set -u
GPU=$1; ALG=$2; RUN=$3; NAME=$4; MODES=$5; CODE=$6; GATE=${7:-}; SET=${8:-conf}
I=/data3/robotic_dog/lyy_ws/gram_innov; C=/data3/robotic_dog/lyy_ws/gram_compatibility; PY=$C/envs/lyy_gram_smoke_py311/bin/python
export CONDA_PKGS_DIRS=$C/cache/conda PIP_CACHE_DIR=$C/cache/pip XDG_CACHE_HOME=$C/cache/xdg
export CUDA_CACHE_PATH=$C/cache/cuda __GL_SHADER_DISK_CACHE_PATH=$C/cache/shaders
export TMPDIR=$I/tmp PYTHONNOUSERSITE=1 PYTHONPYCACHEPREFIX=$C/cache/pycache
export ISAACSIM_ACCEPT_EULA=Y OMNI_KIT_ACCEPT_EULA=YES WANDB_MODE=disabled OMP_NUM_THREADS=8 MKL_NUM_THREADS=8
export CUDA_VISIBLE_DEVICES=$GPU
unset PYTHONPATH PYTHONHOME
R=$I/results/general/$NAME; mkdir -p $R $I/logs_console
ST=$I/logs_console/general_$NAME.status; echo "start $(date -Is) run=$RUN modes=$MODES set=$SET" > $ST
ALLM=""; for m in $(seq 0 11); do ALLM="$ALLM --motor_fault_indices $m"; done
TWO="--motor_fault_indices 0 5 --motor_fault_indices 1 4 --motor_fault_indices 2 7 --motor_fault_indices 3 6 --motor_fault_indices 8 9 --motor_fault_indices 10 11"
if [ "$SET" = heldout ]; then
  # frozen 12-02 before any v3 result: never used for method development
  declare -a SC=(
    "mass8|0|--base_mass_min 8 --base_mass_max 8"
    "mass10.5|0|--base_mass_min 10.5 --base_mass_max 10.5"
    "mass9slope|0|--base_mass_min 9 --base_mass_max 9 --terrain_slope_degrees 10"
    "mass7.5fault|0|--base_mass_min 7.5 --base_mass_max 7.5 $ALLM"
    "mass9fric|0|--base_mass_min 9 --base_mass_max 9 --friction_mult_min 0.5 --friction_mult_max 0.5"
    "allweak05|0|--motor_strength_mult_min 0.5 --motor_strength_mult_max 0.5"
    "slope10|0|--terrain_slope_degrees 10"
  )
elif [ "$SET" = sweep ]; then
  declare -a SC=(
    "id|0|"
    "fault0|0|$ALLM"
    "mass6|0|--base_mass_min 6 --base_mass_max 6"
    "mass7.5|0|--base_mass_min 7.5 --base_mass_max 7.5"
    "mass9|0|--base_mass_min 9 --base_mass_max 9"
    "mass12|0|--base_mass_min 12 --base_mass_max 12"
  )
else
  # tag | severity | extra args
  declare -a SC=(
    "allweak062|0|--motor_strength_mult_min 0.62 --motor_strength_mult_max 0.62"
    "allweak05|0|--motor_strength_mult_min 0.5 --motor_strength_mult_max 0.5"
    "bias03|0|--joint_bias_min 0.3 --joint_bias_max 0.3"
    "twofault|0|$TWO"
    "mass6fault|0|--base_mass_min 6 --base_mass_max 6 $ALLM"
    "fric002|0|--friction_mult_min 0.02 --friction_mult_max 0.02"
    "slope10|0|--terrain_slope_degrees 10"
  )
fi
cd $I/code/$CODE
for item in "${SC[@]}"; do
  IFS='|' read -r tag sev args <<< "$item"
  KD=$I/cache/kit/gen_${NAME}_$tag; mkdir -p $KD
  KIT="--/app/userConfigPath=$KD/user.config.json --/app/userDataPath=$KD/data --/app/userCachePath=$C/cache/kit/cache --/log/file=$KD/kit.log"
  SCREEN_FAULT_GROUP=none SCREEN_MODES=$MODES SCREEN_FAULT_SEVERITY=$sev SCREEN_MIDRUN_STEP=-1 \
  SCREEN_PLAUS_GATE=$GATE SCREEN_OUT=$R/$tag.json \
  timeout --signal=INT --kill-after=60 3h $PY -u -m source.screen_eval_v2 --alg_name $ALG --id_context default \
     --load_run "$RUN" --run_name gen_$tag --logger tensorboard --device cuda:0 --headless --seed 1 \
     $args --kit_args "$KIT" > $I/logs_console/general_${NAME}_$tag.log 2>&1
  echo "$tag exit=$? tb=$(grep -c Traceback $I/logs_console/general_${NAME}_$tag.log) $(date -Is)" >> $ST
done
echo "done $(date -Is)" >> $ST
