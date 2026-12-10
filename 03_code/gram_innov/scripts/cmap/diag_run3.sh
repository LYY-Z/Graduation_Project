#!/bin/bash
# 12-09 22:40 diag_run3.sh = diag_run2.sh + mode d4 (D2 extension: fresh init, 3 updates, per-minibatch ratio / value loss per half).
# 12-09 22:05 diagnostics D1 / D2 (scripts/cmap/diag_sym.py). Usage: diag_run.sh d1|d2 <gpu>. Results results/ca/diag_<mode>.json,
# log logs_console/diag_<mode>.log. Eval-like (no training run dir kept; runner tmp dir under results/ca deleted afterwards).
set -u
MODE=$1; GPU=$2
R=/data3/robotic_dog/lyy_ws/gram_innov; C=/data3/robotic_dog/lyy_ws/gram_compatibility; PY=$C/envs/lyy_gram_smoke_py311/bin/python
export CONDA_PKGS_DIRS=$C/cache/conda PIP_CACHE_DIR=$C/cache/pip XDG_CACHE_HOME=$C/cache/xdg CUDA_CACHE_PATH=$C/cache/cuda __GL_SHADER_DISK_CACHE_PATH=$C/cache/shaders
export TMPDIR=$R/tmp PYTHONNOUSERSITE=1 PYTHONPYCACHEPREFIX=$C/cache/pycache ISAACSIM_ACCEPT_EULA=Y OMNI_KIT_ACCEPT_EULA=YES WANDB_MODE=disabled
export OMP_NUM_THREADS=8 CUDA_VISIBLE_DEVICES=$GPU; unset PYTHONPATH PYTHONHOME
TAG=diag_$MODE${NUPD:+_$NUPD}; mkdir -p $R/cache/kit/$TAG
KIT="--/app/userConfigPath=$R/cache/kit/$TAG/u.json --/app/userDataPath=$R/cache/kit/$TAG/d --/app/userCachePath=$C/cache/kit/cache --/log/file=$R/cache/kit/$TAG/kit.log"
RUNS=$R/runs/unitree_go2w_custom
if [ $MODE = d1 ]; then
  export GRAM_FAULT_FAMILY=1 GRAM_FF_MODE=sets GRAM_FF_SETS="" GRAM_HEAD_PEN=1 GRAM_LEGSHARE=1
  LR=$(ls $RUNS | grep "_go2w_pphpshare_s1$" | tail -1); CK=model_9999.pt; AR=$(cat $R/tmp/pp_args.txt)
elif [ $MODE = d3 ]; then   # diag_run.sh d3 <gpu> <ckpt>: plain mid64hp reference for the mirror-loss rule
  A=$(grep "^A_LIST=" $R/results/ca/mid64_pick.txt | cut -d= -f2)
  SETS=""; for c in ${A//;/ }; do for r in 1 2 3 4 5 6 7; do SETS="$SETS;$c"; done; done; for r in $(seq 192); do SETS="$SETS;"; done
  export GRAM_FAULT_FAMILY=1 GRAM_FF_MODE=sets GRAM_FF_SETS="${SETS#;}" GRAM_HEAD_PEN=1
  LR=$(ls $RUNS | grep "_go2w_mid64hp_s1$" | tail -1); CK=$3; AR=$(cat $R/tmp/mini_args.txt)
  N=${CK#model_}; N=${N%.pt}; TAG=diag_d3_$N; mkdir -p $R/cache/kit/$TAG
  KIT="--/app/userConfigPath=$R/cache/kit/$TAG/u.json --/app/userDataPath=$R/cache/kit/$TAG/d --/app/userCachePath=$C/cache/kit/cache --/log/file=$R/cache/kit/$TAG/kit.log"
else   # d2, d4
  A=$(grep "^A_LIST=" $R/results/ca/mid64_pick.txt | cut -d= -f2)
  SETS=""; for c in ${A//;/ }; do for r in 1 2 3 4 5 6 7; do SETS="$SETS;$c"; done; done; for r in $(seq 192); do SETS="$SETS;"; done
  export GRAM_FAULT_FAMILY=1 GRAM_FF_MODE=sets GRAM_FF_SETS="${SETS#;}" GRAM_HEAD_PEN=1 GRAM_SYM_AUG=1 GRAM_SYM_AUG_ISFIX=1
  LR=$(ls $RUNS | grep "_go2w_mid64hp_s1$" | tail -1); CK=model_2500.pt; AR=$(cat $R/tmp/mini_args.txt)
  [ $MODE = d4 ] && export DIAG_FRESH=1 DIAG_NUPD=${NUPD:-3}
  [ $MODE = d4a ] && export DIAG_FRESH=1 DIAG_NUPD=${NUPD:-3} GRAM_SYM_AUG_ISFIX=0   # A's code path (ISFIX off) for contrast
fi
export DIAG_MODE=$MODE DIAG_OUT=$R/results/ca/$TAG
cd $R/code/gram_wfam
timeout --signal=INT --kill-after=60 40m $PY -u $R/scripts/cmap/diag_sym.py $AR --load_run $LR --checkpoint $CK --logger tensorboard --device cuda:0 --headless \
  --kit_args "$KIT" > $R/logs_console/$TAG.log 2>&1 < /dev/null
echo "diag $TAG exit $? $(date -Is)" >> $R/logs_console/$TAG.log
rm -rf $R/results/ca/_diag_runner_$MODE
