#!/bin/bash
# env: CODE (code dir), IDC (id_context), CTXW=1 (wrench applied by the wrapper and given as privileged context)
# Usage: evalx2.sh <gpu> <alg> <run> <name> <modes> <scenario_file> [num_envs] [encoder_pt]
# scenario_file lines: tag|WRENCH spec (may be empty)|extra args      (lines starting with # ignored)
set -u
GPU=$1; ALG=$2; RUN=$3; NAME=$4; MODES=$5; SCF=$6; NE=${7:-4096}; ENC=${8:-}; CODE=${CODE:-gram_group}; IDC=${IDC:-default}; CTXW=${CTXW:-0}
I=/data3/robotic_dog/lyy_ws/gram_innov; C=/data3/robotic_dog/lyy_ws/gram_compatibility; PY=$C/envs/lyy_gram_smoke_py311/bin/python
export CONDA_PKGS_DIRS=$C/cache/conda XDG_CACHE_HOME=$C/cache/xdg CUDA_CACHE_PATH=$C/cache/cuda __GL_SHADER_DISK_CACHE_PATH=$C/cache/shaders
export TMPDIR=$I/tmp PYTHONNOUSERSITE=1 PYTHONPYCACHEPREFIX=$C/cache/pycache ISAACSIM_ACCEPT_EULA=Y OMNI_KIT_ACCEPT_EULA=YES WANDB_MODE=disabled OMP_NUM_THREADS=8 CUDA_VISIBLE_DEVICES=$GPU
unset PYTHONPATH PYTHONHOME
R=$I/results/x/$NAME; mkdir -p $R; ST=$I/logs_console/x_$NAME.status; echo "start $(date -Is) run=$RUN modes=$MODES enc=$ENC" > $ST
ALLM=""; for m in $(seq 0 11); do ALLM="$ALLM --motor_fault_indices $m"; done
cd $I/code/$CODE
grep -v '^#' $SCF | while IFS='|' read -r tag wr args; do
  [ -z "$tag" ] && continue
  args=${args//@ALLM/$ALLM}
  KD=$I/cache/kit/x_${NAME}_$tag; mkdir -p $KD
  if [ "$CTXW" = 1 ]; then export TRAIN_WRENCH_CTX=1 TRAIN_WRENCH="$wr"; WR=""; else WR="$wr"; fi
  WRENCH="$WR" SCREEN_ENC="$ENC" SCREEN_FAULT_GROUP=none SCREEN_MODES=$MODES SCREEN_FAULT_SEVERITY=0 SCREEN_MIDRUN_STEP=-1 SCREEN_OUT=$R/$tag.json \
  timeout --signal=INT --kill-after=60 2h $PY -u -m source.screen_eval_v2 --alg_name $ALG --id_context $IDC \
     --load_run "$RUN" --run_name x_$tag --logger tensorboard --device cuda:0 --headless --seed 1 --num_envs $NE \
     $args --kit_args "--/app/userConfigPath=$KD/u.json --/app/userDataPath=$KD/d --/app/userCachePath=$C/cache/kit/cache --/log/file=$KD/kit.log" \
     > $I/logs_console/x_${NAME}_$tag.log 2>&1 < /dev/null
  echo "$tag exit=$? tb=$(grep -c Traceback $I/logs_console/x_${NAME}_$tag.log) $(grep -h '\[SCREEN\] [a-z_]* *return' $I/logs_console/x_${NAME}_$tag.log | awk '{print $2"="$3}' | tr '\n' ' ') $(date +%H:%M)" >> $ST
done
echo "done $(date -Is)" >> $ST
