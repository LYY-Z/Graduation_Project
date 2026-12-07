#!/bin/bash
# 12-07 dead-motor investigation chain. Usage: dd_chain.sh <K1|K2> <gpu>
# Same dead-motor masks in both envs (W_DMASK rand:k:pool, W_MASK_SEED 11, same n -> identical per-env masks), onset 5 s (t=250),
# 1024 robots, deployed mode only. Outputs results/cmap_diag/<label>.json/.npz, logs logs_console/dd/<label>.log,
# one line per item in logs_console/dd/STATUS (OK/FAILED), DD_<who>_DONE at the end.
set -u
WHO=$1; GPU=$2
I=/data3/robotic_dog/lyy_ws/gram_innov; C=/data3/robotic_dog/lyy_ws/gram_compatibility; PY=$C/envs/lyy_gram_smoke_py311/bin/python
RD=$I/results/cmap_diag; LD=$I/logs_console/dd; ST=$LD/STATUS; mkdir -p $RD $LD
export CONDA_PKGS_DIRS=$C/cache/conda PIP_CACHE_DIR=$C/cache/pip XDG_CACHE_HOME=$C/cache/xdg
export CUDA_CACHE_PATH=$C/cache/cuda __GL_SHADER_DISK_CACHE_PATH=$C/cache/shaders
export TMPDIR=$I/tmp PYTHONNOUSERSITE=1 PYTHONPYCACHEPREFIX=$C/cache/pycache
export ISAACSIM_ACCEPT_EULA=Y OMNI_KIT_ACCEPT_EULA=YES WANDB_MODE=disabled
export OMP_NUM_THREADS=8 MKL_NUM_THREADS=8 OPENBLAS_NUM_THREADS=8 CUDA_VISIBLE_DEVICES=$GPU
unset PYTHONPATH PYTHONHOME
STRICT="W_FALLBODIES=base|.*hip|.*thigh|Head_upper|Head_lower"
# label|env settings (space separated)
JOBS_DEF="k00_zeroact|W_ZEROACT=1
k01|W_DMASK=rand:1:all
k02|W_DMASK=rand:2:all
k04|W_DMASK=rand:4:all
k08|W_DMASK=rand:8:all
k16|W_DMASK=rand:16:all
hip1|W_DMASK=rand:1:hip
thigh1|W_DMASK=rand:1:thigh
calf1|W_DMASK=rand:1:calf
wheel1|W_DMASK=rand:1:wheels
k04_zeroact|W_DMASK=rand:4:all W_ZEROACT=1
k16_zeroact|W_DMASK=rand:16:all W_ZEROACT=1"
# DD_JOBS overrides the list; DD_TAG is appended to every label; DD_BASE=0 skips the base-only variants
JOBS=${DD_JOBS:-$JOBS_DEF}; TAGX=${DD_TAG:-}; DOBASE=${DD_BASE:-1}
KD=$I/cache/kit/dd_$WHO; mkdir -p $KD
KIT="--/app/userConfigPath=$KD/u.json --/app/userDataPath=$KD/d --/app/userCachePath=$C/cache/kit/cache --/log/file=$KD/kit.log"
CKK2=$(ls -d /data3/robotic_dog/lyy_ws/robot_lab_ws/robot_lab/logs/rsl_rl/*/*_rl_flat_s1 2>/dev/null | tail -1)/model_4999.pt
RUNK1=$(ls $I/runs/unitree_go2w_custom | grep "_go2w_gram_nofault_s1$" | tail -1)
run1(){ # $1 label  $2 envs (strict variant chosen by caller)
  local lab=$1 envs=$2 out=$RD/${WHO}_$1 LOG=$LD/${WHO}_$1.log t0=$(date +%s)
  [ -f $out.json ] && return
  ( for e in $envs; do export "$e"; done
    export W_OUT=$out W_ONSET=250 W_DIAG=1 W_MASK_SEED=11
    if [ $WHO = K2 ]; then
      source $I/scripts/cmap/rl_env.sh; export CUDA_VISIBLE_DEVICES=$GPU   # robot_lab + rsl-rl-lib on PYTHONPATH (as rl_worker.sh)
      cd $I/scripts/cmap
      timeout --signal=INT --kill-after=60 30m $PY -u rl_eval.py --task RobotLab-Isaac-Velocity-Flat-Unitree-Go2W-v0 --checkpoint "$CKK2" \
        --headless --num_envs 1024 --seed 1 --kit_args "$KIT" > $LOG 2>&1 < /dev/null
    else
      cd $I/code/gram_w; export W_MODES=gram
      timeout --signal=INT --kill-after=60 30m $PY -u -m source.w_eval --task Isaac-Velocity-Custom-Unitree-Go2W-v0 --alg_name gram \
        --id_context default --load_run "$RUNK1" --run_name dd_$WHO --logger tensorboard --device cuda:0 --headless --seed 1 \
        --num_envs 1024 --kit_args "$KIT" > $LOG 2>&1 < /dev/null
    fi )
  echo "$([ -f $out.json ] && echo OK || echo FAILED) ${WHO}_$lab $(( $(date +%s) - t0 ))s gpu$GPU $(date +%m-%d_%H:%M) | $(grep -h '\[W\] gram return' $LOG | cut -c1-70) $(grep -h 'Error' $LOG | tail -1 | cut -c1-150)" >> $ST
}
echo "DD_${WHO}_START $(date -Is) ckK2=$CKK2 runK1=$RUNK1" >> $ST
echo "$JOBS" | while IFS='|' read -r lab envs; do
  [ -f $I/results/cmap/STOP_DD ] && break
  if [ $WHO = K2 ]; then
    run1 ${lab}${TAGX}_strict "$envs $STRICT"      # like-for-like with our port's fall rule
    [ "$DOBASE" = 1 ] && case $lab in k01|k02|k04|k08|k16|k16_zeroact) run1 ${lab}${TAGX}_base "$envs W_FALLBODIES=base";; esac   # robot_lab eval's original rule (base only; explicit since the 10:15 default change)
  else
    run1 ${lab}${TAGX} "$envs"
  fi
done
echo "DD_${WHO}_DONE $(date -Is)" >> $ST
