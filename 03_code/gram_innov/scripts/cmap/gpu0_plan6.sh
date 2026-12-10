#!/bin/bash
# 12-10 01:20 GPU0 plan v6 = gpu0_plan5.sh with the §7.29 v2 chain (chain729v2_run.sh): ml4 / ml40 also wait for arm (f)
#   (tmp/c729_f_claimed or tmp/c729_f_done; coordinator 01:00: (f) ahead of ml4). plan5 header follows.
# 12-10 00:50 GPU0 plan v5 = remainder of gpu0_plan4.sh (which was only waiting for go2w_upwP_s1 to start; its teach_run.sh child
# keeps running and is NOT started again here) + §7.29 chain (chain729_run.sh) ahead of ml4 / ml40:
#   ml4 (and a pending ml40) take a GPU0 slot only after the chain has claimed its slot (tmp/chain729_claimed) or ended
#   (tmp/chain729_done) or its waiter is gone, and only if eff <= 1, eff = max(ps + CUDA_VISIBLE_DEVICES count, nvidia-smi count)
#   + 1 if tmp/chain729_hold exists and none of the chain's trainings is running (= the slot the chain keeps across its gaps).
#   augstd_run2.sh is unchanged (first free GPU0 slot after pair 2 started; the chain lets it go first).
I=/data3/robotic_dog/lyy_ws/gram_innov; SC=$I/scripts/cmap; ST=$I/logs_console/sp_status.log; PL=logs_console/PAUSED_FOR_USER.txt
cd $I
alive_sh() { ps -u robotic_dog -o args= | grep -v grep | grep -q "$1"; }
alive() { ps -u robotic_dog -o args= | grep -v grep | grep -q -- "--run_name $1 "; }
ours_gpu() { nvidia-smi --query-compute-apps=pid --format=csv,noheader -i $1 | while read -r p; do
      tr '\0' ' ' < /proc/$p/cmdline 2>/dev/null | grep -E -q "lyy_ws.*(source.train|train_moe_ft)" && echo x; done | wc -l; }
ours_ps() { local n=0; for p in $(ps -u robotic_dog -o pid=,args= | grep -v grep | grep -E "python -u -m source.train --run_name" | grep -v "timeout" | awk '{print $1}'); do
    tr '\0' '\n' < /proc/$p/environ 2>/dev/null | grep -q "^CUDA_VISIBLE_DEVICES=$1$" && n=$((n+1)); done; echo $n; }
chain_run() { ps -u robotic_dog -o args= | grep -v grep | grep -q -E -- "--run_name go2w_(specaFL_smoke|specaFL_s1|tchS2anc_smoke|tchS2anc_s1) "; }
eff() { local a=$(ours_ps 0) b=$(ours_gpu 0); local c=$(( a > b ? a : b )); [ -f tmp/chain729_hold ] && ! chain_run && c=$((c+1)); echo $c; }
chain_ok() { [ -f tmp/c729_f_claimed ] || [ -f tmp/c729_f_done ] || [ -f tmp/chain729_done ] || ! alive_sh "chain729v2_run.sh run"; }
ml40() {
  [ -f tmp/ml40_go ] && mkdir tmp/ml40_claim 2> /dev/null || return 1
  echo "$(date -Is) ml40 claimed by gpu0 plan6" >> $PL
  ( G_OVR=0 WAIT_MAX=1 bash $SC/mid64var_run.sh run go2w_mid64hpml40_s1 MM40 "GRAM_MIRROR_LOSS=40" "\[MLOSS\] GRAM_MIRROR_LOSS=" ) &
  sleep 150; return 0; }
echo "S50_G0_PLAN6_START (replaces plan5; ml4 / ml40 after §7.29 v2 arm (f) has its slot) $(date +%m-%d_%H:%M)" >> $ST
until grep -q "S43_TCH_TRAIN_START go2w_upwP_s1" $ST || grep -q "S43_TCH_SMOKE_FAILED\|S43_TCH_ALL_DONE" $ST; do sleep 60; done
CF=$(head -1 tmp/ml_coeff.txt | tr -d ' \n'); ML4=0
while [ $ML4 = 0 ]; do
  if chain_ok && [ "$(eff)" -le 1 ]; then
    ml40 0 && continue
    if [ -f tmp/ml4_ready ]; then
      G_OVR=0 bash $SC/mid64var_run.sh smoke go2w_mid64hpml4_s1 MM4 "GRAM_MIRROR_LOSS=$CF GRAM_MIRROR_LOSS_GROUP=4" "\[MLOSS\] GRAM_MIRROR_LOSS_GROUP=4" && \
        ( G_OVR=0 WAIT_MAX=1 bash $SC/mid64var_run.sh run go2w_mid64hpml4_s1 MM4 "GRAM_MIRROR_LOSS=$CF GRAM_MIRROR_LOSS_GROUP=4" "\[MLOSS\] GRAM_MIRROR_LOSS_GROUP=4" ) &
    else echo "S50_G0 ml4 not ready (no tmp/ml4_ready) $(date +%m-%d_%H:%M)" >> $ST; fi
    ML4=1; sleep 150; fi
  sleep 60; done
while [ ! -d tmp/ml40_claim ]; do
  chain_ok && [ "$(eff)" -le 1 ] && ml40 0 && break
  [ "$(ours_gpu 0)" = 0 ] && ! alive_sh "teach_run.sh" && ! alive_sh "chain729v2_run.sh run" && ! alive go2w_mid64hpml4_s1 && { echo "S46_G0_IDLE GPU0 has none of our trainings $(date +%m-%d_%H:%M)" >> $ST; break; }
  sleep 60; done
wait
until [ "$(ours_gpu 0)" = 0 ]; do sleep 60; done
echo "S46_G0_IDLE GPU0 has none of our trainings $(date +%m-%d_%H:%M)" >> $ST
