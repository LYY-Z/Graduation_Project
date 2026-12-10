#!/bin/bash
# 12-09 23:05 (coordinator): go2w_mid64hpaugstd_s1 = A's recipe (mid64hp + GRAM_SYM_AUG=1, plain rsl_rl augmentation, ISFIX off),
# 5000 it, no collapse stop ("standard augmentation, trained to the end regardless of the health check"). Lowest priority: starts only
# when GPU0's plan (gpu0_plan3 / teach_run / spec_run) or GPU1's plan (gpu1_plan3) has ended and that GPU has <= 1 of our trainings;
# ml40 keeps priority. Eval MAG5k (MIDA/At0/N/B/Bt0) appended at the bottom of the queue.
I=/data3/robotic_dog/lyy_ws/gram_innov; RUNS=$I/runs/unitree_go2w_custom; SC=$I/scripts/cmap; ST=$I/logs_console/sp_status.log; J=$SC/ca_jobs_ppshare.txt
T=go2w_mid64hpaugstd_s1; K=MAG; G=; P=$I/results/ca/mid64_pick.txt; PL=logs_console/PAUSED_FOR_USER.txt
cd $I
alive() { ps -u robotic_dog -o args= | grep -v grep | grep -q -- "--run_name $1 "; }
palive() { ps -u robotic_dog -o args= | grep -v grep | grep -q "$1"; }
wk() { ps -u robotic_dog -o args= | grep -v grep | grep -q "ca_worker.sh 1 pshw1 " || \
         setsid nohup bash $SC/ca_worker.sh 1 pshw1 $J > /dev/null 2>&1 < /dev/null & }
ours_gpu() { nvidia-smi --query-compute-apps=pid --format=csv,noheader -i $1 | while read -r p; do
      tr '\0' ' ' < /proc/$p/cmdline 2>/dev/null | grep -E -q "lyy_ws.*(source.train|train_moe_ft)" && echo x; done | wc -l; }
A=$(grep "^A_LIST=" $P | cut -d= -f2); B=$(grep "^B_LIST=" $P | cut -d= -f2)
top() {   # same as mid_run.sh
  L=$(cat); for i in 1 2 3 4 5 6 7 8 9 10; do cp $J $J.mt
    echo "$L" | while IFS= read -r l; do grep -q "^${l%%|*}|" $J.mt || echo "$l"; done > $J.mtn; cat $J.mt >> $J.mtn
    if cmp -s $J $J.mt; then mv $J.mtn $J; rm -f $J.mt; return; fi; rm -f $J.mt $J.mtn; sleep 3; done; }
q() {
  grep -q "^$1|" $SC/cm_models.txt || echo "$1|$T|contextual_rl|full|$2" >> $SC/cm_models.txt
  { echo "MIDA_$1|ca|$1|4096|W_DMASK=grp:$A W_ONSET=250 W_MASK_SEED=11||full"
    echo "MIDAt0_$1|ca|$1|4096|W_DMASK=grp:$A W_ONSET=0 W_MASK_SEED=11||full"
    echo "MIDN_$1|ca|$1|1024|W_DMASK=grp:; W_ONSET=250 W_MASK_SEED=11||full"
    echo "MIDB_$1|ca|$1|4096|W_DMASK=grp:$B W_ONSET=250 W_MASK_SEED=11||full"
    echo "MIDBt0_$1|ca|$1|4096|W_DMASK=grp:$B W_ONSET=0 W_MASK_SEED=11||full"; } >> $J   # bottom of the queue (qprio class "rest")
  echo "S48_AUGSTD_QUEUED $1 $2 $(date +%m-%d_%H:%M)" >> $ST; wk; }
alive $T && exit 1
SETS=""; for c in ${A//;/ }; do for r in 1 2 3 4 5 6 7; do SETS="$SETS;$c"; done; done
for r in $(seq 192); do SETS="$SETS;"; done; SETS=${SETS#;}
echo "S48_AUGSTD_WAITING $T: lowest priority, takes a slot only when that GPU's plan is finished $(date +%m-%d_%H:%M)" >> $ST
while [ -z "$G" ]; do
  if [ -f tmp/ml40_go ] && [ ! -d tmp/ml40_claim ]; then sleep 120; continue; fi   # ml40 has priority for any free slot
  if ! palive "gpu0_plan3.sh" && ! palive "teach_run.sh" && ! palive "spec_run.sh" && [ "$(ours_gpu 0)" -le 1 ]; then G=0
  elif ! palive "gpu1_plan3.sh" && [ "$(ours_gpu 1)" -le 1 ]; then G=1
  else sleep 120; fi
done
( export GRAM_FAULT_FAMILY=1 GRAM_FF_MODE=sets GRAM_FF_SETS="$SETS" GRAM_HEAD_PEN=1 GRAM_SYM_AUG=1 GRAM_SAVE_EVERY=2500
  AR=$(sed "s/--max_iterations 10000/--max_iterations 5000/" tmp/mini_args.txt)
  bash scripts/run_wfam.sh $G $T 12 $AR >> $ST )
echo "$(date -Is) started $T (§7.21 standard augmentation = A's recipe, trained to the end regardless of the health check, GPU$G)" >> $PL
echo "S48_AUGSTD_TRAIN_START $T gpu$G $(date +%m-%d_%H:%M)" >> $ST
sleep 300; L=runs/_console/$T.log
echo "S48_AUGSTD_CHECK $T $(grep -a -o '\[FF\] mode sets: [0-9]* equally' $L | head -1) | $(grep -a -c '\[HEADPEN\]' $L) headpen | $(grep -a '\[SYM\] first minibatch' $L | head -1) | $(grep -a 'Learning iteration' $L | tail -1 | tr -s ' ') tb=$(grep -a -c Traceback $L) $(date +%m-%d_%H:%M)" >> $ST
while alive $T; do sleep 120; done; sleep 30
d=$(ls -d $RUNS/*_$T | tail -1); ck=$(ls $d | grep "^model_[0-9]*.pt$" | sort -t_ -k2 -n | tail -1)
echo "S48_AUGSTD_TRAINED $T $ck tb=$(grep -a -c Traceback $L) $(date +%m-%d_%H:%M)" >> $ST
[ -n "$ck" ] && q ${K}5k $ck
