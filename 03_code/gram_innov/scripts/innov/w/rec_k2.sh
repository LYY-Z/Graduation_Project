#!/bin/bash
# 12-07 K2 (robot_lab) video chain: waits for each checkpoint, then records one 1-robot clip per scenario with rl_eval.py W_VIDEO.
# Same injections as the evaluation (W_* env vars), so the clip is what the numbers measure. Resumable; status -> 1207raw/STATUS_K2
source /data3/robotic_dog/lyy_ws/gram_innov/scripts/cmap/rl_env.sh
R=$I/play/videos/1207raw; ST=$R/STATUS_K2; mkdir -p $R
LOGS=/data3/robotic_dog/lyy_ws/robot_lab_ws/robot_lab/logs/rsl_rl
echo "start $(date -Is)" >> $ST
for spec in "K2f|unitree_go2w_flat|rl_flat_s1|model_4999.pt|RobotLab-Isaac-Velocity-Flat-Unitree-Go2W-v0" \
            "K2r|unitree_go2w_rough|rl_rough_s1|model_19999.pt|RobotLab-Isaac-Velocity-Rough-Unitree-Go2W-v0"; do
  IFS='|' read -r lab dir tag ckn task <<< "$spec"
  while true; do
    CK=$(ls $LOGS/$dir/*_${tag}/$ckn 2>/dev/null | tail -1)
    [ -n "$CK" ] && [ $(( $(date +%s) - $(stat -c %Y $CK) )) -gt 120 ] && break
    [ -f $R/STOP_K2 ] && exit 0
    sleep 300
  done
  echo "checkpoint $lab $CK $(date -Is)" >> $ST
  out=$R/${lab}_gram; mkdir -p $out
  while IFS='|' read -r name envs args; do
    [ -z "$name" ] && continue; case "$name" in \#*) continue;; esac
    [ "$lab" = K2f ] && [[ "$name" == terrain_* ]] && continue
    f=$out/${lab}_${name}_gram.mp4; [ -s $f ] && continue
    GPU=$(nvidia-smi --query-gpu=index,memory.used --format=csv,noheader,nounits | sort -t, -k2 -n | head -1 | cut -d, -f1)
    KD=$I/cache/kit/rec_k2; mkdir -p $KD; LOG=$I/play/logs/rec1207_${lab}_${name}.log; t0=$(date +%s)
    ( export CUDA_VISIBLE_DEVICES=$GPU; for e in $envs; do export "$e"; done
      export W_OUT=$R/_k2json/${lab}_${name} W_VIDEO=$f; cd $I/scripts/cmap
      nice -n 10 timeout --signal=INT --kill-after=60 20m $PY -u rl_eval.py --task $task --checkpoint $CK --headless --num_envs 1 --seed 1 $args \
        --kit_args "--/app/userConfigPath=$KD/u.json --/app/userDataPath=$KD/d --/app/userCachePath=$C/cache/kit/cache --/log/file=$KD/kit.log" \
        > $LOG 2>&1 < /dev/null )
    echo "$([ -s $f ] && echo OK || echo FAILED) $lab $name $(( $(date +%s) - t0 ))s gpu$GPU $(date +%m-%d_%H:%M) | $(grep -h '^\[W\] gram' $LOG | cut -c1-60) $(grep -h 'Error' $LOG | tail -1 | cut -c1-120)" >> $ST
  done < $I/scripts/cmap/sc_k2.txt
done
echo "REC_K2_DONE $(date -Is)" >> $ST
