#!/bin/bash
# Usage: weval.sh <gpu> <task: go2w|go2> <run> <name> <scenario_file> [num_envs] [modes]
# scenario lines: tag|W_FAULT|W_SET|W_ONSET|WRENCH|extra cli args
set -u
GPU=$1; TK=$2; RUN=$3; NAME=$4; SCF=$5; NE=${6:-2048}; MODES=${7:-gram,zero,full}
I=/data3/robotic_dog/lyy_ws/gram_innov; C=/data3/robotic_dog/lyy_ws/gram_compatibility; PY=$C/envs/lyy_gram_smoke_py311/bin/python
export CONDA_PKGS_DIRS=$C/cache/conda XDG_CACHE_HOME=$C/cache/xdg CUDA_CACHE_PATH=$C/cache/cuda __GL_SHADER_DISK_CACHE_PATH=$C/cache/shaders
export TMPDIR=$I/tmp PYTHONNOUSERSITE=1 PYTHONPYCACHEPREFIX=$C/cache/pycache ISAACSIM_ACCEPT_EULA=Y OMNI_KIT_ACCEPT_EULA=YES WANDB_MODE=disabled OMP_NUM_THREADS=8 CUDA_VISIBLE_DEVICES=$GPU
unset PYTHONPATH PYTHONHOME
[ "$TK" = go2w ] && TASK=Isaac-Velocity-Custom-Unitree-Go2W-v0 || TASK=Isaac-Velocity-Custom-Unitree-Go2-v0
R=$I/results/w/$NAME; mkdir -p $R; ST=$I/logs_console/w_$NAME.status; echo "start $(date -Is) run=$RUN" >> $ST
cd $I/code/gram_w
grep -v '^#' $SCF | while IFS='|' read -r tag ft fs on wr args ex; do
  [ -z "$tag" ] && continue
  KD=$I/cache/kit/w_${NAME}_$tag; mkdir -p $KD
  W_EXTRA="${ex:-}" W_FAULT="${ft:-none}" W_SET="${fs:-all}" W_ONSET="${on:-0}" WRENCH="$wr" W_MODES=$MODES W_OUT=$R/$tag \
  timeout --signal=INT --kill-after=60 2h $PY -u -m source.w_eval --task $TASK --alg_name ${ALG:-gram} --id_context ${IDC:-default} \
     --load_run "$RUN" --run_name w_$tag --logger tensorboard --device cuda:0 --headless --seed 1 --num_envs $NE \
     $args --kit_args "--/app/userConfigPath=$KD/u.json --/app/userDataPath=$KD/d --/app/userCachePath=$C/cache/kit/cache --/log/file=$KD/kit.log" \
     > $I/logs_console/w_${NAME}_$tag.log 2>&1 < /dev/null
  echo "$tag exit=$? tb=$(grep -c Traceback $I/logs_console/w_${NAME}_$tag.log) | $(grep -h '^\[W\] [a-z]* return' $I/logs_console/w_${NAME}_$tag.log | sed 's/\[W\] //' | tr '\n' ';') $(date +%H:%M)" >> $ST
done
echo "done $(date -Is)" >> $ST
