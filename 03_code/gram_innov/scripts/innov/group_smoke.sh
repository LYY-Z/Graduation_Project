#!/bin/bash
# Smoke test for gram_group: 64 envs, 3 RL iters + 1 finetune + validation, then reload and evaluate mass9 (64 envs).
set -u
GPU=$1
I=/data3/robotic_dog/lyy_ws/gram_innov; C=/data3/robotic_dog/lyy_ws/gram_compatibility; PY=$C/envs/lyy_gram_smoke_py311/bin/python
export CONDA_PKGS_DIRS=$C/cache/conda XDG_CACHE_HOME=$C/cache/xdg CUDA_CACHE_PATH=$C/cache/cuda __GL_SHADER_DISK_CACHE_PATH=$C/cache/shaders
export TMPDIR=$I/tmp PYTHONNOUSERSITE=1 PYTHONPYCACHEPREFIX=$C/cache/pycache ISAACSIM_ACCEPT_EULA=Y OMNI_KIT_ACCEPT_EULA=YES WANDB_MODE=disabled OMP_NUM_THREADS=8 CUDA_VISIBLE_DEVICES=$GPU
unset PYTHONPATH PYTHONHOME
ST=$I/logs_console/group_smoke.status; echo "start $(date -Is)" > $ST
F=""; for i in $(seq 12); do F="$F --motor_fault_indices -1"; done; for m in $(seq 0 11); do F="$F --motor_fault_indices $m"; done
cd $I/code/gram_group
KD=$I/cache/kit/group_smoke; mkdir -p $KD
KIT="--/app/userConfigPath=$KD/u.json --/app/userDataPath=$KD/d --/app/userCachePath=$C/cache/kit/cache --/log/file=$KD/kit.log"
timeout --signal=INT 900 $PY -u -m source.train --alg_name gram_group --id_context default --num_envs 64 --seed 1 \
  --max_iterations 3 --finetune_iterations 1 --num_learning_epochs 1 --num_mini_batches 2 --run_name group_smoke \
  --logger tensorboard --device cuda:0 --headless $F --kit_args "$KIT" > $I/logs_console/group_smoke_train.log 2>&1
echo "train exit=$? tb=$(grep -c Traceback $I/logs_console/group_smoke_train.log)" >> $ST
RUN=$(ls -t $I/runs/unitree_go2_custom | grep "_group_smoke$" | head -1); echo "run=$RUN" >> $ST
SCREEN_FAULT_GROUP=none SCREEN_MODES=full,zero,gram SCREEN_OUT=$I/results/fault_v2/_group_smoke/mass9.json \
timeout --signal=INT 900 $PY -u -m source.screen_eval_v2 --alg_name gram_group --id_context default --load_run "$RUN" \
  --run_name group_smoke_eval --logger tensorboard --device cuda:0 --headless --seed 1 --num_envs 64 \
  --base_mass_min 9 --base_mass_max 9 --kit_args "$KIT" > $I/logs_console/group_smoke_eval.log 2>&1
echo "eval exit=$? tb=$(grep -c Traceback $I/logs_console/group_smoke_eval.log)" >> $ST
echo "done $(date -Is)" >> $ST
