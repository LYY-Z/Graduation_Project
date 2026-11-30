#!/bin/bash
# Go2-W first evaluation: no fault / one wheel dead (12-15) / one leg motor dead (0-11). Uses source.eval in the go2w worktree.
set -u
GPU=$1; RUN=$2
I=/data3/robotic_dog/lyy_ws/gram_innov; C=/data3/robotic_dog/lyy_ws/gram_compatibility; PY=$C/envs/lyy_gram_smoke_py311/bin/python
export CONDA_PKGS_DIRS=$C/cache/conda XDG_CACHE_HOME=$C/cache/xdg CUDA_CACHE_PATH=$C/cache/cuda __GL_SHADER_DISK_CACHE_PATH=$C/cache/shaders
export TMPDIR=$I/tmp PYTHONNOUSERSITE=1 PYTHONPYCACHEPREFIX=$C/cache/pycache ISAACSIM_ACCEPT_EULA=Y OMNI_KIT_ACCEPT_EULA=YES WANDB_MODE=disabled OMP_NUM_THREADS=8 CUDA_VISIBLE_DEVICES=$GPU
unset PYTHONPATH PYTHONHOME
ST=$I/logs_console/go2w_eval3.status; echo "start $(date -Is) run=$RUN" > $ST
W=""; for m in 12 13 14 15; do W="$W --motor_fault_indices $m"; done
L=""; for m in $(seq 0 11); do L="$L --motor_fault_indices $m"; done
cd $I/code/gram_go2w
for item in "id|" "wheelfault|$W" "legfault|$L"; do
  tag=${item%%|*}; args=${item#*|}; KD=$I/cache/kit/go2w_eval_$tag; mkdir -p $KD
  timeout --signal=INT 3600 $PY -u -m source.eval --task Isaac-Velocity-Custom-Unitree-Go2W-v0 --alg_name gram --id_context default \
    --load_run "$RUN" --run_name go2w_eval_$tag --logger tensorboard --device cuda:0 --headless --seed 1 --print_stats $args \
    --kit_args "--/app/userConfigPath=$KD/u.json --/app/userDataPath=$KD/d --/app/userCachePath=$C/cache/kit/cache --/log/file=$KD/kit.log" \
    > $I/logs_console/go2w_eval_$tag.log 2>&1
  echo "$tag exit=$? $(grep -m1 "Total rewards" $I/logs_console/go2w_eval_$tag.log) | $(grep -m1 "Total steps" $I/logs_console/go2w_eval_$tag.log) | tb=$(grep -c Traceback $I/logs_console/go2w_eval_$tag.log)" >> $ST
done
echo "done $(date -Is)" >> $ST
