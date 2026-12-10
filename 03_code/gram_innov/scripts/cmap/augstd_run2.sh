#!/bin/bash
# 12-09 23:10 (coordinator, user instruction "literature methods as published first"): go2w_mid64hpaugstd_s1 = A's recipe
# (mid64hp + GRAM_SYM_AUG=1 = rsl_rl 3.1.2 / Mittal et al. 2024 augmentation, ISFIX off, mirror-loss coefficient 0), 5000 it, no
# health-check stop ("standard augmentation, trained to the end regardless of the health check"). Our actor init (output layer
# xavier gain 1e-4) is already smaller than rsl_rl's default, so no extra init switch (see §7.21). Priority: first free training slot
# on either GPU, ahead of ml4 and of gpu1_plan3's queue; on GPU0 only after the teacher stage has started (or was skipped);
# a pending ml40 keeps priority. Polls every 10 s (the plans poll every 60 s); counts our trainings per GPU from ps +
# CUDA_VISIBLE_DEVICES (includes runs still starting up); after its own launch re-checks and, if the GPU then has 3 of our
# trainings, stops its own run (SIGINT, logged) and waits again. Eval MAG5k (MIDA/At0/N/B/Bt0) appended to the queue.
I=/data3/robotic_dog/lyy_ws/gram_innov; RUNS=$I/runs/unitree_go2w_custom; SC=$I/scripts/cmap; ST=$I/logs_console/sp_status.log; J=$SC/ca_jobs_ppshare.txt
T=go2w_mid64hpaugstd_s1; K=MAG; G=; P=$I/results/ca/mid64_pick.txt; PL=logs_console/PAUSED_FOR_USER.txt
cd $I
alive() { ps -u robotic_dog -o args= | grep -v grep | grep -q -- "--run_name $1 "; }
wk() { ps -u robotic_dog -o args= | grep -v grep | grep -q "ca_worker.sh 1 pshw1 " || \
         setsid nohup bash $SC/ca_worker.sh 1 pshw1 $J > /dev/null 2>&1 < /dev/null & }
ours_gpu() { nvidia-smi --query-compute-apps=pid --format=csv,noheader -i $1 | while read -r p; do
      tr '\0' ' ' < /proc/$p/cmdline 2>/dev/null | grep -E -q "lyy_ws.*(source.train|train_moe_ft)" && echo x; done | wc -l; }
ours_ps() {   # our trainings on GPU $1 from ps + CUDA_VISIBLE_DEVICES (also counts runs still starting up)
  local n=0; for p in $(ps -u robotic_dog -o pid=,args= | grep -v grep | grep -E "python -u -m source.train --run_name" | grep -v "timeout" | awk '{print $1}'); do
    tr '\0' '\n' < /proc/$p/environ 2>/dev/null | grep -q "^CUDA_VISIBLE_DEVICES=$1$" && n=$((n+1)); done; echo $n; }
g0ok() { [ -f tmp/teach_skip ] || grep -q "S43_TCH_TRAIN_START go2w_upwP_s1\|S43_TCH_SMOKE_FAILED\|S43_TCH_ALL_DONE" $ST; }
A=$(grep "^A_LIST=" $P | cut -d= -f2); B=$(grep "^B_LIST=" $P | cut -d= -f2)
q() {
  grep -q "^$1|" $SC/cm_models.txt || echo "$1|$T|contextual_rl|full|$2" >> $SC/cm_models.txt
  { echo "MIDA_$1|ca|$1|4096|W_DMASK=grp:$A W_ONSET=250 W_MASK_SEED=11||full"
    echo "MIDAt0_$1|ca|$1|4096|W_DMASK=grp:$A W_ONSET=0 W_MASK_SEED=11||full"
    echo "MIDN_$1|ca|$1|1024|W_DMASK=grp:; W_ONSET=250 W_MASK_SEED=11||full"
    echo "MIDB_$1|ca|$1|4096|W_DMASK=grp:$B W_ONSET=250 W_MASK_SEED=11||full"
    echo "MIDBt0_$1|ca|$1|4096|W_DMASK=grp:$B W_ONSET=0 W_MASK_SEED=11||full"; } >> $J   # qprio sorts MAG/MAF up
  echo "S48_AUGSTD_QUEUED $1 $2 $(date +%m-%d_%H:%M)" >> $ST; wk; }
alive $T && exit 1
SETS=""; for c in ${A//;/ }; do for r in 1 2 3 4 5 6 7; do SETS="$SETS;$c"; done; done
for r in $(seq 192); do SETS="$SETS;"; done; SETS=${SETS#;}
echo "S48_AUGSTD_WAITING $T: first free slot on either GPU (GPU0 after the teacher stage started), ahead of ml4 $(date +%m-%d_%H:%M)" >> $ST
while true; do
  G=
  while [ -z "$G" ]; do
    if [ -f tmp/ml40_go ] && [ ! -d tmp/ml40_claim ]; then sleep 30; continue; fi   # ml40 has priority for any free slot
    if [ "$(ours_ps 1)" -le 1 ] && [ "$(ours_gpu 1)" -le 1 ]; then G=1
    elif g0ok && [ "$(ours_ps 0)" -le 1 ] && [ "$(ours_gpu 0)" -le 1 ]; then G=0
    else sleep 10; fi
  done
  ( export GRAM_FAULT_FAMILY=1 GRAM_FF_MODE=sets GRAM_FF_SETS="$SETS" GRAM_HEAD_PEN=1 GRAM_SYM_AUG=1 GRAM_SAVE_EVERY=2500
    AR=$(sed "s/--max_iterations 10000/--max_iterations 5000/" tmp/mini_args.txt)
    bash scripts/run_wfam.sh $G $T 12 $AR >> $ST )
  sleep 150
  if [ "$(ours_ps $G)" -ge 3 ]; then
    for p in $(ps -u robotic_dog -o pid=,args= | grep -v grep | grep -- "source.train --run_name $T " | grep -v timeout | awk '{print $1}'); do
      kill -INT $p && echo "$(date -Is) SIGINT $T python pid $p: GPU$G had 3 of our trainings after the launch (race with a plan); retry" >> $PL; done
    sleep 60; rm -rf $RUNS/*_$T; echo "S48_AUGSTD_RACE_RETRY gpu$G $(date +%m-%d_%H:%M)" >> $ST; continue; fi
  break
done
echo "$(date -Is) started $T (§7.21 standard augmentation = A's recipe, trained to the end regardless of the health check, GPU$G)" >> $PL
echo "S48_AUGSTD_TRAIN_START $T gpu$G $(date +%m-%d_%H:%M)" >> $ST
sleep 150; L=runs/_console/$T.log
echo "S48_AUGSTD_CHECK $T $(grep -a -o '\[FF\] mode sets: [0-9]* equally' $L | head -1) | $(grep -a -c '\[HEADPEN\]' $L) headpen | $(grep -a '\[SYM\] first minibatch' $L | head -1) | $(grep -a -c '\[SYM-ISFIX\]' $L) isfix | $(grep -a 'Learning iteration' $L | tail -1 | tr -s ' ') tb=$(grep -a -c Traceback $L) $(date +%m-%d_%H:%M)" >> $ST
while alive $T; do sleep 120; done; sleep 30
d=$(ls -d $RUNS/*_$T | tail -1); ck=$(ls $d | grep "^model_[0-9]*.pt$" | sort -t_ -k2 -n | tail -1)
echo "S48_AUGSTD_TRAINED $T $ck tb=$(grep -a -c Traceback $L) $(date +%m-%d_%H:%M)" >> $ST
[ -n "$ck" ] && q ${K}5k $ck
