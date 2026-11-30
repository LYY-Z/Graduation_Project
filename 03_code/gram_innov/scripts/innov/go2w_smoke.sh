#!/bin/bash
# Usage: go2w_smoke.sh <gpu_id>
# Go2-W port smoke test (run only when the GPU has a free slot: <=2 of our jobs and >12 GB free).
#   1) train gram on Isaac-Velocity-Custom-Unitree-Go2W-v0: 64 envs, 5 RL iterations + 1 finetune, with leg+wheel faults
#   2) evaluate the result once with wheel faults only (indices 12-15)
# Writes logs to gram_innov/logs_console/go2w_smoke_*.log and a summary to go2w_smoke.status. ~10 min max each.
set -u
GPU=$1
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
mkdir -p $I/tmp $I/logs_console $I/assets/go2w_usd
ST=$I/logs_console/go2w_smoke.status
TASK=Isaac-Velocity-Custom-Unitree-Go2W-v0
FAULTS="--motor_fault_indices -1 --motor_fault_indices 3 --motor_fault_indices 12 --motor_fault_indices 15"
cd $I/code/gram_go2w
echo "start $(date -Is) git=$(git rev-parse --short HEAD)" > $ST

KD=$I/cache/kit/go2w_smoke_train; mkdir -p $KD
timeout --signal=INT --kill-after=60 600 $PY -u -m source.train --task $TASK --alg_name gram --id_context default \
  --num_envs 64 --max_iterations 5 --finetune_iterations 1 --num_learning_epochs 1 --num_learning_epochs_finetune 1 \
  --num_mini_batches 2 --seed 1 --run_name go2w_smoke --logger tensorboard --device cuda:0 --headless $FAULTS \
  --kit_args "--/app/userConfigPath=$KD/u.json --/app/userDataPath=$KD/d --/app/userCachePath=$C/cache/kit/cache --/log/file=$KD/kit.log" \
  > $I/logs_console/go2w_smoke_train.log 2>&1
echo "train exit=$? traceback=$(grep -c Traceback $I/logs_console/go2w_smoke_train.log)" >> $ST
grep -m3 -E "Context Encoder MLP|in_features=" $I/logs_console/go2w_smoke_train.log >> $ST
grep -E "Value function loss|Surrogate loss|History loss" $I/logs_console/go2w_smoke_train.log | tail -3 >> $ST

RUN=$(ls -t $I/runs/unitree_go2w_custom 2>/dev/null | grep go2w_smoke | head -1)
echo "run=$RUN" >> $ST
if [ -n "$RUN" ]; then
  KD=$I/cache/kit/go2w_smoke_eval; mkdir -p $KD
  timeout --signal=INT --kill-after=60 600 $PY -u -m source.eval --task $TASK --alg_name gram --id_context default \
    --load_run $RUN --num_envs 64 --seed 1 --run_name go2w_smoke_eval --logger tensorboard --device cuda:0 --headless --print_stats \
    --motor_fault_indices 12 --motor_fault_indices 13 --motor_fault_indices 14 --motor_fault_indices 15 \
    --kit_args "--/app/userConfigPath=$KD/u.json --/app/userDataPath=$KD/d --/app/userCachePath=$C/cache/kit/cache --/log/file=$KD/kit.log" \
    > $I/logs_console/go2w_smoke_eval.log 2>&1
  echo "eval exit=$? traceback=$(grep -c Traceback $I/logs_console/go2w_smoke_eval.log)" >> $ST
  grep -E "Total rewards|Total steps" $I/logs_console/go2w_smoke_eval.log >> $ST
fi
echo "done $(date -Is)" >> $ST
