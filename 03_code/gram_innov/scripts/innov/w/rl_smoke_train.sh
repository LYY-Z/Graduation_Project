#!/bin/bash
# 12-06 smoke: robot_lab Go2-W rough + flat, 3 iterations, 64 envs, GPU given as $1
source /data3/robotic_dog/lyy_ws/gram_innov/scripts/cmap/rl_env.sh
export CUDA_VISIBLE_DEVICES=$1
KD=$I/cache/kit/rl_smoke; mkdir -p $KD
cd $RL
for t in Rough Flat; do
  echo "=== $t $(date -Is)"
  timeout 1200 $PY -u scripts/reinforcement_learning/rsl_rl/train.py --task RobotLab-Isaac-Velocity-$t-Unitree-Go2W-v0 --headless \
    --num_envs 64 --seed 1 --max_iterations 3 --run_name smoke_$t \
    --kit_args "--/app/userConfigPath=$KD/u.json --/app/userDataPath=$KD/d --/app/userCachePath=$C/cache/kit/cache --/log/file=$KD/kit.log" < /dev/null
  echo "=== $t exit $? $(date -Is)"
done
echo SMOKE_DONE
