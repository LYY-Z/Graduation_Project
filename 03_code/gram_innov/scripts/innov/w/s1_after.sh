#!/bin/bash
# 12-08 S1: evaluate go2w_ppsym_s1 at 5000 and 10000 it on B2 + S3 (whole leg, a-g), true info (mode full), using
# 12-08 12:10: evaluations on GPU1 only (coordinator: S2 has GPU0 to itself).
# EXP-P's own job lines B2_PP / S3_PP with only id and model replaced (same groups, onset, seeds, num_envs).
I=/data3/robotic_dog/lyy_ws/gram_innov; RUNS=$I/runs/unitree_go2w_custom; SC=$I/scripts/cmap; ST=$I/logs_console/sp_status.log; J=$SC/ca_jobs_s1.txt
cd $I
alive() { ps -u robotic_dog -o args= | grep -v grep | grep -q -- "--run_name $1 "; }
wk() { for g in 1; do ps -u robotic_dog -o args= | grep -v grep | grep -q "ca_worker.sh $g s1w$g " || \
         setsid nohup bash $SC/ca_worker.sh $g s1w$g $J > /dev/null 2>&1 < /dev/null & done; }
q() {   # q <key> <ckpt>
  grep -q "^$1|" $SC/cm_models.txt || echo "$1|go2w_ppsym_s1|contextual_rl|full|$2" >> $SC/cm_models.txt
  for s in B2 S3; do l=$(grep -h "^${s}_PP|" $SC/*.txt | head -1)
    echo "$l" | awk -F'|' -v id="${s}_$1" -v m="$1" 'BEGIN{OFS="|"} {$1=id; $3=m; print}' >> $J; done
  echo "S7_S1_QUEUED $1 $2 $(date +%m-%d_%H:%M)" >> $ST; wk; }
touch $J
d=""; until [ -n "$d" ]; do d=$(ls -d $RUNS/*_go2w_ppsym_s1 2>/dev/null | tail -1); sleep 60; done
until [ -f $d/model_5000.pt ] || ! alive go2w_ppsym_s1; do sleep 300; done
[ -f $d/model_5000.pt ] && { sleep 60; q PS5k model_5000.pt; }
while alive go2w_ppsym_s1; do sleep 300; done; sleep 60
ck=$(basename $(ls $d/model_*.pt | sort -t_ -k2 -n | tail -1))
echo "S7_S1_TRAINED $ck tb=$(grep -a -c Traceback runs/_console/go2w_ppsym_s1.log) $(date +%m-%d_%H:%M)" >> $ST
[ "$ck" != model_5000.pt ] && q PS10k $ck
until [ -f results/ca/B2_PS10k.json ] && [ -f results/ca/S3_PS10k.json ] && [ -f results/ca/B2_PS5k.json ] && [ -f results/ca/S3_PS5k.json ]; do
  [ "$(cat results/ca/.fail/B2_PS10k 2>/dev/null || echo 0)" -ge 2 ] && break; sleep 120; done
echo "S7_S1_ALL_DONE $(date +%m-%d_%H:%M)" >> $ST
