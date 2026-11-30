#!/bin/bash
# Usage: [GRAM_HIDE_MOTOR_CONTEXT=1] fault_eval_v2.sh <gpu_id> <alg_name> <train_run_folder> <short_name> <modes>
#   modes: comma list for source.screen_eval_v2, e.g. full,motor_hidden,motor_shuffled,gram
# Round-2 (strengthened) fault evaluation. Scenarios:
#   id          no fault
#   fault0      static: one random motor (of 12) at strength 0 from the start
#   weak03      static: one random motor at strength 0.3 from the start
#   midrun0     mid-run: at t = 10 s one random motor drops to 0
#   midrun03    mid-run: at t = 10 s one random motor drops to 0.3
#   mass9       9 kg payload (non-actuator OOD, sanity check)
set -u
GPU=$1; ALG=$2; RUN=$3; NAME=$4; MODES=$5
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
mkdir -p $I/tmp $I/results/fault_v2/$NAME $I/logs_console
STATUS=$I/logs_console/faultv2_$NAME.status
echo "start $(date -Is) run=$RUN alg=$ALG modes=$MODES hide=${GRAM_HIDE_MOTOR_CONTEXT:-0}" > $STATUS
ALLM=""; for m in $(seq 0 11); do ALLM="$ALLM --motor_fault_indices $m"; done
# tag | severity | midrun step | extra args
declare -a SC=(
  "id|0|-1|"
  "fault0|0|-1|$ALLM"
  "weak03|0.3|-1|$ALLM"
  "midrun0|0|500|"
  "midrun03|0.3|500|"
  "mass9|0|-1|--base_mass_min 9 --base_mass_max 9"
)
cd $I/code/gram_group
for item in "${SC[@]}"; do
  IFS='|' read -r tag sev mid args <<< "$item"
  KD=$I/cache/kit/fv2_${NAME}_$tag; mkdir -p $KD
  KIT="--/app/userConfigPath=$KD/user.config.json --/app/userDataPath=$KD/data --/app/userCachePath=$C/cache/kit/cache --/log/file=$KD/kit.log"
  SCREEN_FAULT_GROUP=none SCREEN_MODES=$MODES SCREEN_FAULT_SEVERITY=$sev SCREEN_MIDRUN_STEP=$mid \
  SCREEN_OUT=$I/results/fault_v2/$NAME/$tag.json \
  timeout --signal=INT --kill-after=60 2h $PY -u -m source.screen_eval_v2 --alg_name $ALG --id_context default \
     --load_run "$RUN" --run_name fv2_$tag --logger tensorboard --device cuda:0 --headless --seed 1 \
     $args --kit_args "$KIT" > $I/logs_console/faultv2_${NAME}_$tag.log 2>&1
  echo "$tag exit=$? $(date -Is)" >> $STATUS
done
echo "done $(date -Is)" >> $STATUS
