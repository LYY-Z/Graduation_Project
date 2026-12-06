#!/bin/bash
# 12-06 smoke of rl_eval.py: every injection once, 64 envs, on a 3-iteration robot_lab checkpoint (numbers meaningless,
# only the "[CM]" evidence lines matter). Usage: rl_smoke_eval.sh <gpu> <checkpoint> <task> [only_tag]
source /data3/robotic_dog/lyy_ws/gram_innov/scripts/cmap/rl_env.sh
export CUDA_VISIBLE_DEVICES=$1; CK=$2; TASK=$3; ONLY=${4:-}
OUT=$I/results/cmap/SMRL; mkdir -p $OUT; KD=$I/cache/kit/rl_smoke_e; mkdir -p $KD
cd $I/scripts/cmap
while IFS='|' read -r tag envs args; do
  [ -z "$tag" ] && continue; [ -n "$ONLY" ] && ! [[ " $ONLY " == *" $tag "* ]] && continue
  echo "=== $tag | $envs | $args | $(date +%T)"
  ( for e in $envs; do export "$e"; done; export W_OUT=$OUT/$tag
    timeout 900 $PY -u rl_eval.py --task $TASK --checkpoint $CK --headless --num_envs 64 --seed 1 $args \
      --kit_args "--/app/userConfigPath=$KD/u.json --/app/userDataPath=$KD/d --/app/userCachePath=$C/cache/kit/cache --/log/file=$KD/kit.log" \
      < /dev/null 2>&1 | grep -E "^\[CM\]|^\[W\]|Error|Traceback|error:" | grep -v "omni\.\|Warning" | cut -c1-400 )
  echo "=== $tag exit ${PIPESTATUS[0]} json=$([ -f $OUT/$tag.json ] && echo yes || echo NO)"
done <<'LIST'
base||
dead1|W_DMASK=rand:1:all|
dead12|W_DMASK=rand:12:all|
weak03|W_DMASK=rand:2:legs W_MFAULT=weak:0.3|
lock2|W_DMASK=rand:2:legs W_MFAULT=hardlock|
weakone|W_FAULT=weak:0.2 W_SET=all|
dead_onset|W_DMASK=rand:2:all W_ONSET=300|
str05||--motor_strength_mult_min 0.5 --motor_strength_mult_max 0.5
pay12f|W_PAYLOAD_OFF=0.2,0,0|--base_mass_min 12 --base_mass_max 12
fric01||--friction_mult_min 0.1 --friction_mult_max 0.1
fricL|W_FRICSIDE=L:0.1|
push|W_PUSH=300:0,2,0|
force|W_BWRENCH=60,0,0,0,0,0|
torque|W_BWRENCH=0,0,0,0,0,10|
delay2|W_ADELAY=2|
anoise|W_ANOISE=0.5|
kp05||--motor_Kp 12.5
kd2||--motor_Kd 1.0
tlim05|W_TLIM=0.5|
obsn5|W_OBSNOISE=5|
gbias|W_GBIAS=20,0|
gyro|W_GYROBIAS=0,0,0.5|
enc03|W_ENCOFF=0.3 W_SET=legs|
cmd|W_CMDSET=1,0,0 W_CMDREV=500|
roll90|W_NOTERM=1 W_INIT=roll:90|
rough5||--terrain_roughness_cm 5
slope20||--terrain_slope_degrees 20
slopedn20||--terrain_slope_degrees -20
stairs|W_TERRAIN=stairs_up:0.1|
obst|W_TERRAIN=obst:0.1|
rlr05|W_TERRAIN=rl_rough:0.5|
LIST
echo SMOKE_EVAL_DONE
