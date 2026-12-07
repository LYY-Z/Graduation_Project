#!/bin/bash
# 12-07 step 5.5 (overnight, unattended): evaluate every checkpoint of go2w_pp30_s1 (512-256-128, 30000 it) and go2w_ppw15_s1
# (1024-512-256, 15000 it) on B2 + S3 (whole legs, specialist configurations) with the TRUE context only (mode full).
# Jobs go to scripts/cmap/ca_jobs_ovn.txt, one worker on GPU1 (started when needed). When all 9 checkpoints are evaluated:
# table results/ca/ca_pq.md, status OVN_ALL_DONE in logs_console/sp_status.log. Then this script exits (nothing else runs).
I=/data3/robotic_dog/lyy_ws/gram_innov; RUNS=$I/runs/unitree_go2w_custom; SC=$I/scripts/cmap; J=$SC/ca_jobs_ovn.txt; ST=$I/logs_console/sp_status.log
PY=/data3/robotic_dog/lyy_ws/gram_compatibility/envs/lyy_gram_smoke_py311/bin/python
cd $I; touch $J
b2=$(grep -h "^B2_M4s1|" $SC/*.txt | head -1 | cut -d'|' -f5)
s3=$(grep -h "^S3_M4s1|" $SC/*.txt | head -1 | cut -d'|' -f5)
WIDE="--actor_hidden_dims 1024 512 256 --critic_hidden_dims 1024 512 256"
LIST="PQ5k:go2w_pp30_s1:model_5000.pt: PQ10k:go2w_pp30_s1:model_10000.pt: PQ15k:go2w_pp30_s1:model_15000.pt: PQ20k:go2w_pp30_s1:model_20000.pt: PQ25k:go2w_pp30_s1:model_25000.pt: PQ30k:go2w_pp30_s1:model_29999.pt: PW5k:go2w_ppw15_s1:model_5000.pt:W PW10k:go2w_ppw15_s1:model_10000.pt:W PW15k:go2w_ppw15_s1:model_14999.pt:W"
echo "OVN_EVAL_START $(date +%m-%d_%H:%M)" >> $ST
while true; do
  left=0
  for e in $LIST; do
    IFS=':' read -r key run ck w <<< "$e"
    if ! grep -q "^B2_$key|" $J; then
      d=$(ls -d $RUNS/*_$run 2>/dev/null | tail -1)
      if [ -n "$d" ] && [ -f $d/$ck ] && [ $(( $(date +%s) - $(stat -c %Y $d/$ck) )) -gt 120 ]; then
        grep -q "^$key|" $SC/cm_models.txt || echo "$key|$run|contextual_rl|full|$ck" >> $SC/cm_models.txt
        a=""; [ "$w" = W ] && a="$WIDE"
        echo "B2_$key|ca|$key|4096|$b2|$a|full" >> $J; echo "S3_$key|ca|$key|4096|$s3|$a|full" >> $J
        echo "OVN_QUEUED $key $(date +%m-%d_%H:%M)" >> $ST
      fi
    fi
    for x in B2 S3; do
      [ -f $I/results/ca/${x}_$key.json ] || [ "$(cat $I/results/ca/.fail/${x}_$key 2>/dev/null || echo 0)" -ge 2 ] || left=$((left + 1))
    done
  done
  if grep -q . $J && ! ps -u robotic_dog -o args= | grep -v grep | grep -q "ca_worker.sh 1 ov1 "; then
    setsid nohup bash $SC/ca_worker.sh 1 ov1 $J > /dev/null 2>&1 < /dev/null &
  fi
  [ $left = 0 ] && break
  sleep 300
done
$PY $SC/ca_pq.py $I/results/ca $I/results/ca/groups_B2.json > $I/results/ca/ca_pq.md 2>&1
echo "OVN_ALL_DONE $(date +%m-%d_%H:%M)" >> $ST
