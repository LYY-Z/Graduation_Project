#!/bin/bash
# Usage: collect_suite.sh <gpu> <alg> <run> <outdir> <scenario_file> [num_envs]
# scenario lines: tag|label|WRENCH spec|extra args   (@TRAINF = training fault mix: 50% healthy, 50% one dead motor)
set -u
GPU=$1; ALG=$2; RUN=$3; OUT=$4; SCF=$5; NE=${6:-2048}
I=/data3/robotic_dog/lyy_ws/gram_innov; C=/data3/robotic_dog/lyy_ws/gram_compatibility; PY=$C/envs/lyy_gram_smoke_py311/bin/python
export CONDA_PKGS_DIRS=$C/cache/conda XDG_CACHE_HOME=$C/cache/xdg CUDA_CACHE_PATH=$C/cache/cuda __GL_SHADER_DISK_CACHE_PATH=$C/cache/shaders
export TMPDIR=$I/tmp PYTHONNOUSERSITE=1 PYTHONPYCACHEPREFIX=$C/cache/pycache ISAACSIM_ACCEPT_EULA=Y OMNI_KIT_ACCEPT_EULA=YES WANDB_MODE=disabled OMP_NUM_THREADS=8 CUDA_VISIBLE_DEVICES=$GPU
unset PYTHONPATH PYTHONHOME
TRAINF=""; for m in $(seq 1 12); do TRAINF="$TRAINF --motor_fault_indices -1"; done; for m in $(seq 0 11); do TRAINF="$TRAINF --motor_fault_indices $m"; done
mkdir -p $OUT; ST=$I/logs_console/collect_$(basename $OUT).status; echo "start $(date -Is) run=$RUN" > $ST
cd $I/code/gram_group
grep -v '^#' $SCF | while IFS='|' read -r tag lab wr args; do
  [ -z "$tag" ] && continue
  args=${args//@TRAINF/$TRAINF}; ALLM=""; for m in $(seq 0 11); do ALLM="$ALLM --motor_fault_indices $m"; done; args=${args//@ALLM/$ALLM}
  KD=$I/cache/kit/col_$(basename $OUT)_$tag; mkdir -p $KD
  WRENCH="$wr" ENC_OUT=$OUT/$tag.npz ENC_LABEL=$lab timeout --signal=INT 2h $PY -u -m source.collect_enc --alg_name $ALG --id_context default \
    --load_run "$RUN" --run_name col_$tag --logger tensorboard --device cuda:0 --headless --seed 2 --num_envs $NE $args \
    --kit_args "--/app/userConfigPath=$KD/u.json --/app/userDataPath=$KD/d --/app/userCachePath=$C/cache/kit/cache --/log/file=$KD/kit.log" \
    > $I/logs_console/col_$(basename $OUT)_$tag.log 2>&1 < /dev/null
  echo "$tag exit=$? tb=$(grep -c Traceback $I/logs_console/col_$(basename $OUT)_$tag.log) $(grep -h '\[ENC\]' $I/logs_console/col_$(basename $OUT)_$tag.log) $(date +%H:%M)" >> $ST
done
echo "done $(date -Is)" >> $ST
