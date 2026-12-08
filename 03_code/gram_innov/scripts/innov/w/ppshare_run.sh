#!/bin/bash
# 12-08 PREPARED, NOT LAUNCHED (coordinator decides after S2's 5000 result). Full-scale shared-leg run:
#   go2w_ppshare_s1 = shared-leg actor (GRAM_LEGSHARE=1) + exactly EXP-P's training (go2w_pp_s1: kdead, true info, from
#   scratch, 10000 it, seed 1, 4096 envs, same CLI args tmp/pp_args.txt), GRAM_SAVE_EVERY=2500.
# Usage: bash scripts/cmap/ppshare_run.sh <gpu>     (checks that GPU has < 2 of our trainings)
# Evaluation at 2500 / 5000 / 7500 / final (model_9999): B2 (incl. tracking), S3 at 5 s (a-g + whole legs) and S3 from t=0,
#   job lines copied from EXP-P's B2_PP / S3_PP with id + model replaced, GRAM_LEGSHARE=1 prepended, W_ONSET=0 for t=0.
#   Evaluations on GPU1, one worker.
GPU=${1:?gpu}
I=/data3/robotic_dog/lyy_ws/gram_innov; RUNS=$I/runs/unitree_go2w_custom; SC=$I/scripts/cmap; ST=$I/logs_console/sp_status.log; J=$SC/ca_jobs_ppshare.txt
T=go2w_ppshare_s1
cd $I
alive() { ps -u robotic_dog -o args= | grep -v grep | grep -q -- "--run_name $1 "; }
n=$(nvidia-smi --query-compute-apps=pid --format=csv,noheader -i $GPU | while read -r p; do
      tr '\0' ' ' < /proc/$p/cmdline 2>/dev/null | grep -E -q "lyy_ws.*(source.train|train_moe_ft)" && echo x; done | wc -l)
[ "$n" -ge 2 ] && { echo "GPU$GPU already has $n of our trainings"; exit 1; }
alive $T && { echo "$T already running"; exit 1; }
wk() { ps -u robotic_dog -o args= | grep -v grep | grep -q "ca_worker.sh 1 pshw1 " || \
         setsid nohup bash $SC/ca_worker.sh 1 pshw1 $J > /dev/null 2>&1 < /dev/null & }
q() {   # q <key> <ckpt>
  grep -q "^$1|" $SC/cm_models.txt || echo "$1|$T|contextual_rl|full|$2" >> $SC/cm_models.txt
  for s in B2 S3 S3t0; do
    src=${s/S3t0/S3}; l=$(grep -h "^${src}_PP|" $SC/*.txt | head -1)
    l=$(echo "$l" | awk -F'|' -v id="${s}_$1" -v m="$1" 'BEGIN{OFS="|"} {$1=id; $3=m; $5="GRAM_LEGSHARE=1 " $5; print}')
    [ $s = S3t0 ] && l=$(echo "$l" | sed "s/W_ONSET=250/W_ONSET=0/")
    grep -q "^${s}_$1|" $J || echo "$l" >> $J; done
  echo "S9_SHARE_QUEUED $1 $2 $(date +%m-%d_%H:%M)" >> $ST; wk; }
touch $J
A=$(cat tmp/pp_args.txt)
GRAM_FAULT_FAMILY=1 GRAM_FF_MODE=kdead GRAM_LEGSHARE=1 GRAM_SAVE_EVERY=2500 bash scripts/run_wfam.sh $GPU $T 14 $A >> $ST
echo "$(date -Is) started $T (full-scale shared-leg, GPU$GPU)" >> logs_console/PAUSED_FOR_USER.txt
echo "S9_SHARE_TRAIN_START gpu$GPU $(date +%m-%d_%H:%M)" >> $ST
sleep 300; d=$(ls -d $RUNS/*_$T | tail -1)
for c in 2500 5000 7500; do
  until [ -f $d/model_$c.pt ] || ! alive $T; do sleep 300; done
  [ -f $d/model_$c.pt ] && { sleep 60; q SH$((c / 100)) model_$c.pt; }
done
while alive $T; do sleep 300; done; sleep 60
ck=$(basename $(ls $d/model_*.pt | sort -t_ -k2 -n | tail -1))
echo "S9_SHARE_TRAINED $ck tb=$(grep -a -c Traceback runs/_console/$T.log) $(date +%m-%d_%H:%M)" >> $ST
[ "$ck" != model_7500.pt ] && q SH100 $ck
until [ -f results/ca/B2_SH100.json ] && [ -f results/ca/S3_SH100.json ] && [ -f results/ca/S3t0_SH100.json ]; do
  [ "$(cat results/ca/.fail/S3t0_SH100 2>/dev/null || echo 0)" -ge 2 ] && break; sleep 120; done
echo "S9_SHARE_ALL_DONE $(date +%m-%d_%H:%M)" >> $ST
