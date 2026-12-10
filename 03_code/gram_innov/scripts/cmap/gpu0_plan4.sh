#!/bin/bash
# 12-09 23:30 GPU0 plan v4 = v3 without the wait for spec_run.sh (its ca_worker wrapper keeps a "spec_run.sh run" process alive
# for hours, so v3 would never pass line 18). Coordinator 23:25: teacher stage now with one teacher (bFL); then ml4 / ml40 as in v3
# (augstd_run2.sh takes a free GPU0 slot first once the second teacher pair has started).
# 12-09 22:30 GPU0 plan v3 (coordinator 22:30): specialists (spec_run.sh, running) -> teacher stage (tmp/teach_go / tmp/teach_skip)
# -> go2w_mid64hpml4_s1 (§7.28 v2) in the first free slot after the specialists: if the teacher stage is skipped at once; if it
# runs, as soon as its second pair has started and one slot is free (next to the last teacher run) or after it.
# A pending ml40 (tmp/ml40_go, see gpu1_plan3.sh) takes a free GPU0 slot under the same condition, claimed via mkdir tmp/ml40_claim.
I=/data3/robotic_dog/lyy_ws/gram_innov; SC=$I/scripts/cmap; ST=$I/logs_console/sp_status.log; PL=logs_console/PAUSED_FOR_USER.txt
cd $I
alive_sh() { ps -u robotic_dog -o args= | grep -v grep | grep -q "$1"; }
alive() { ps -u robotic_dog -o args= | grep -v grep | grep -q -- "--run_name $1 "; }
ours_gpu() { nvidia-smi --query-compute-apps=pid --format=csv,noheader -i $1 | while read -r p; do
      tr '\0' ' ' < /proc/$p/cmdline 2>/dev/null | grep -E -q "lyy_ws.*(source.train|train_moe_ft)" && echo x; done | wc -l; }
ml40() {
  [ -f tmp/ml40_go ] && mkdir tmp/ml40_claim 2> /dev/null || return 1
  echo "$(date -Is) ml40 claimed by gpu0 plan" >> $PL
  ( G_OVR=0 WAIT_MAX=1 bash $SC/mid64var_run.sh run go2w_mid64hpml40_s1 MM40 "GRAM_MIRROR_LOSS=40" "\[MLOSS\] GRAM_MIRROR_LOSS=" ) &
  sleep 150; return 0; }
echo "S47_G0_PLAN4_START $(date +%m-%d_%H:%M)" >> $ST
until [ -f tmp/teach_go ] || [ -f tmp/teach_skip ]; do sleep 60; done
if [ -f tmp/teach_go ]; then
  ( bash $SC/teach_run.sh run; echo "S47_G0 teacher stage ended $(date +%m-%d_%H:%M)" >> $ST ) &
  until grep -q "S43_TCH_TRAIN_START go2w_upwP_s1" $ST || grep -q "S43_TCH_SMOKE_FAILED\|S43_TCH_ALL_DONE" $ST; do sleep 60; done
else echo "S47_G0 teacher stage skipped: $(head -1 tmp/teach_skip) $(date +%m-%d_%H:%M)" >> $ST; fi
CF=$(head -1 tmp/ml_coeff.txt | tr -d ' \n'); ML4=0
while [ $ML4 = 0 ]; do
  if [ "$(ours_gpu 0)" -le 1 ]; then
    ml40 0 && continue
    if [ -f tmp/ml4_ready ]; then
      G_OVR=0 bash $SC/mid64var_run.sh smoke go2w_mid64hpml4_s1 MM4 "GRAM_MIRROR_LOSS=$CF GRAM_MIRROR_LOSS_GROUP=4" "\[MLOSS\] GRAM_MIRROR_LOSS_GROUP=4" && \
        ( G_OVR=0 WAIT_MAX=1 bash $SC/mid64var_run.sh run go2w_mid64hpml4_s1 MM4 "GRAM_MIRROR_LOSS=$CF GRAM_MIRROR_LOSS_GROUP=4" "\[MLOSS\] GRAM_MIRROR_LOSS_GROUP=4" ) &
    else echo "S47_G0 ml4 not ready (no tmp/ml4_ready) $(date +%m-%d_%H:%M)" >> $ST; fi
    ML4=1; sleep 150; fi
  sleep 60; done
# afterwards: a pending ml40 may still take a free GPU0 slot
while [ ! -d tmp/ml40_claim ]; do
  [ "$(ours_gpu 0)" -le 1 ] && ml40 0 && break
  [ "$(ours_gpu 0)" = 0 ] && ! alive_sh "teach_run.sh" && ! alive go2w_mid64hpml4_s1 && { echo "S46_G0_IDLE GPU0 has none of our trainings $(date +%m-%d_%H:%M)" >> $ST; break; }
  sleep 60; done
wait
until [ "$(ours_gpu 0)" = 0 ]; do sleep 60; done
echo "S46_G0_IDLE GPU0 has none of our trainings $(date +%m-%d_%H:%M)" >> $ST
