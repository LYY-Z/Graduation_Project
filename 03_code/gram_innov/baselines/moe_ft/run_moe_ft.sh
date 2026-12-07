#!/bin/bash
# Usage: run_moe_ft.sh <gpu_id> <run_tag> <timeout_hours> [extra GRAM-parser args, e.g. --num_envs 256 --max_iterations 60]
# MoE-FT baseline port (12-08). Same env / fault distribution as EXP-P go2w_pp_s1 (GRAM_FAULT_FAMILY=1, GRAM_FF_MODE=kdead,
# same --motor_fault_indices list), trained with the authors' moe-rsl-rl + rsl-rl 5.5.1 from the private folder moe_ws/pylib.
# The shared conda env and the GRAM code are not modified (PYTHONPATH only, as robot_lab_ws).
set -u
GPU=$1; TAG=$2; HOURS=$3; shift 3
W=/data3/robotic_dog/lyy_ws/moe_ws
R=/data3/robotic_dog/lyy_ws/gram_innov
C=/data3/robotic_dog/lyy_ws/gram_compatibility
PY=$C/envs/lyy_gram_smoke_py311/bin/python
export CONDA_PKGS_DIRS=$C/cache/conda PIP_CACHE_DIR=$C/cache/pip XDG_CACHE_HOME=$C/cache/xdg
export CUDA_CACHE_PATH=$C/cache/cuda __GL_SHADER_DISK_CACHE_PATH=$C/cache/shaders
export TMPDIR=$W/tmp PYTHONNOUSERSITE=1 PYTHONPYCACHEPREFIX=$W/cache/pycache
export ISAACSIM_ACCEPT_EULA=Y OMNI_KIT_ACCEPT_EULA=YES WANDB_MODE=disabled
export OMP_NUM_THREADS=8 MKL_NUM_THREADS=8 OPENBLAS_NUM_THREADS=8
export CUDA_VISIBLE_DEVICES=$GPU
unset PYTHONHOME
export PYTHONPATH=$W/pylib:$W/src/moe-rsl-rl:$W/moe_ft:$R/code/gram_wfam
export GRAM_FAULT_FAMILY=1 GRAM_FF_MODE=kdead
export MOEFT_LOGROOT=${MOEFT_LOGROOT:-$W/logs/moe_ft_go2w}
mkdir -p $W/tmp $W/console $W/cache/kit/$TAG
KIT="--/app/userConfigPath=$W/cache/kit/$TAG/user.config.json --/app/userDataPath=$W/cache/kit/$TAG/data --/app/userCachePath=$C/cache/kit/cache --/log/file=$W/cache/kit/$TAG/kit.log"
MFI=""; for i in $(seq 1 16); do MFI="$MFI --motor_fault_indices -1"; done
for i in $(seq 0 15); do MFI="$MFI --motor_fault_indices $i"; done
cd $W
CMD=("$PY" -u $W/moe_ft/train_moe_ft.py --run_name "$TAG" --logger tensorboard --device cuda:0 --headless
     --task Isaac-Velocity-Custom-Unitree-Go2W-v0 --alg_name contextual_rl --id_context default --seed 1 $MFI "$@" --kit_args "$KIT")
{
  echo "start: $(date -Is)  host: $(hostname)  gpu: $GPU  gram_wfam git: $(git -C $R/code/gram_wfam rev-parse --short HEAD)  moe-rsl-rl: $(cat $W/src/moe-rsl-rl/SNAPSHOT_COMMIT.txt)"
  env | grep -E '^(GRAM_|MOEFT_|PYTHONPATH)' | sort
  echo "cmd: ${CMD[*]}"
} > $W/console/$TAG.log
setsid nohup timeout --signal=INT --kill-after=120 "${HOURS}h" "${CMD[@]}" >> $W/console/$TAG.log 2>&1 < /dev/null &
echo "launched pid=$! tag=$TAG log=$W/console/$TAG.log"
