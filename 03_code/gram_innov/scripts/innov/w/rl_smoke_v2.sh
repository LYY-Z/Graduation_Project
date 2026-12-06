#!/bin/bash
# 12-07 smoke of the v2 options in rl_eval.py.new (64 envs, current flat checkpoint; numbers meaningless). Usage: rl_smoke_v2.sh <gpu>
source /data3/robotic_dog/lyy_ws/gram_innov/scripts/cmap/rl_env.sh
export CUDA_VISIBLE_DEVICES=$1
TASK=RobotLab-Isaac-Velocity-Flat-Unitree-Go2W-v0
CK=$(ls -t /data3/robotic_dog/lyy_ws/robot_lab_ws/robot_lab/logs/rsl_rl/unitree_go2w_flat/*_rl_flat_s1/model_*.pt | head -1)
OUT=$I/results/cmap/SMRL2; mkdir -p $OUT; KD=$I/cache/kit/rl_smoke_v2; mkdir -p $KD
cd $I/scripts/cmap
echo "checkpoint $CK"
while IFS='|' read -r tag envs args; do
  [ -z "$tag" ] && continue
  echo "=== $tag $(date +%T)"
  ( for e in $envs; do export "$e"; done; export W_OUT=$OUT/$tag
    timeout 900 $PY -u rl_eval_new.py --task $TASK --checkpoint $CK --headless --num_envs 64 --seed 1 $args \
      --kit_args "--/app/userConfigPath=$KD/u.json --/app/userDataPath=$KD/d --/app/userCachePath=$C/cache/kit/cache --/log/file=$KD/kit.log" \
      < /dev/null 2>&1 | grep -E "^\[CM\]|^\[W\]|Error|Traceback|error:" | grep -v "omni\.\|Warning" | cut -c1-400 )
  echo "=== $tag json=$([ -f $OUT/$tag.json ] && echo yes || echo NO)"
done <<'LIST'
stop|W_CMDSET=1,0,0 W_CMDSTOP=250 W_ONSET=250 W_EPLEN=25 W_TSERIES=1|
seq|W_CMDSEQ=0:0,0,0;250:1,0,0;500:1,0,1|
doff|W_BWRENCH=0,60,0,0,0,0 W_DOFF=250 W_DMASK=rand:1:all|
rs|W_RANDSCEN=1 W_DMASK=mix:0.6,0.25,0.15 W_ONSET=250|--base_mass_min -1 --base_mass_max 12 --friction_mult_min 0.05 --friction_mult_max 1.5
LIST
echo SMRL2_DONE
