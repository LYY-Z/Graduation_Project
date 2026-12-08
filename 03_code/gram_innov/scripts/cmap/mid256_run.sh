#!/bin/bash
# 12-08 §7.9 (coordinator, overnight plan): go2w_mid256_s1 = exactly go2w_mid64_s1 (mid_run.sh recipe: tmp/mini_args.txt, plain MLP
# contextual_rl, true 16-dim health, GRAM_FAULT_FAMILY=1 GRAM_FF_MODE=sets, seed 1, 4096 envs, 5000 it, GRAM_SAVE_EVERY=2500)
# with the fault list = 256 fixed 3-dead combinations (results/ca/mid256_pick.txt T_LIST = A + 192 new), each x7, + 768 empties
# -> 2560 equally likely entries, P(no fault) = 0.30 exactly. GPU0 ALONE: starts automatically when go2w_mid64_s1 has ended and
# GPU0 has none of our trainings. Evaluations (GPU1 worker pshw1, job file ca_jobs_ppshare.txt, top): sets A, A2, B, fault at 5 s
# and from t=0, 4096 robots, + no fault 1024 robots; keys MQ2k5 (model_2500) and MQ5k (final). Readout ca_mid256.py.
# 12-08 22:30 coordinator CHANGE: not on GPU0. Runs on GPU1 ALONE after go2w_mid8_s1 has ended, 10000 iterations (mini_args.txt
# unchanged), save every 2500; evaluations at 2500 / 5000 / 7500 / final (keys MQ2k5 / MQ5k / MQ7k5 / MQ10k).
I=/data3/robotic_dog/lyy_ws/gram_innov; RUNS=$I/runs/unitree_go2w_custom; SC=$I/scripts/cmap; ST=$I/logs_console/sp_status.log; J=$SC/ca_jobs_ppshare.txt
T=go2w_mid256_s1; P=$I/results/ca/mid256_pick.txt; G=1
cd $I
alive() { ps -u robotic_dog -o args= | grep -v grep | grep -q -- "--run_name $1 "; }
wk() { ps -u robotic_dog -o args= | grep -v grep | grep -q "ca_worker.sh 1 pshw1 " || \
         setsid nohup bash $SC/ca_worker.sh 1 pshw1 $J > /dev/null 2>&1 < /dev/null & }
ours_gpu() { nvidia-smi --query-compute-apps=pid --format=csv,noheader -i $1 | while read -r p; do
      tr '\0' ' ' < /proc/$p/cmdline 2>/dev/null | grep -E -q "lyy_ws.*(source.train|train_moe_ft)" && echo x; done | wc -l; }
g() { grep "^$1=" $P | cut -d= -f2; }
TL=$(g T_LIST); A=$(g A_LIST); A2=$(g A2_LIST); B=$(g B_LIST)
top() {   # same as mid_run.sh: insert lines (stdin) at the top of the job file, skipping ids already present
  L=$(cat); for i in 1 2 3 4 5 6 7 8 9 10; do cp $J $J.mt
    echo "$L" | while IFS= read -r l; do grep -q "^${l%%|*}|" $J.mt || echo "$l"; done > $J.mtn; cat $J.mt >> $J.mtn
    if cmp -s $J $J.mt; then mv $J.mtn $J; rm -f $J.mt; return; fi; rm -f $J.mt $J.mtn; sleep 3; done; }
q() {
  grep -q "^$1|" $SC/cm_models.txt || echo "$1|$T|contextual_rl|full|$2" >> $SC/cm_models.txt
  { echo "MIDA_$1|ca|$1|4096|W_DMASK=grp:$A W_ONSET=250 W_MASK_SEED=11||full"
    echo "MIDA2_$1|ca|$1|4096|W_DMASK=grp:$A2 W_ONSET=250 W_MASK_SEED=11||full"
    echo "MIDB_$1|ca|$1|4096|W_DMASK=grp:$B W_ONSET=250 W_MASK_SEED=11||full"
    echo "MIDN_$1|ca|$1|1024|W_DMASK=grp:; W_ONSET=250 W_MASK_SEED=11||full"
    echo "MIDAt0_$1|ca|$1|4096|W_DMASK=grp:$A W_ONSET=0 W_MASK_SEED=11||full"
    echo "MIDA2t0_$1|ca|$1|4096|W_DMASK=grp:$A2 W_ONSET=0 W_MASK_SEED=11||full"
    echo "MIDBt0_$1|ca|$1|4096|W_DMASK=grp:$B W_ONSET=0 W_MASK_SEED=11||full"; } | top
  echo "S15_M256_QUEUED $1 $2 $(date +%m-%d_%H:%M)" >> $ST; wk; }
alive $T && exit 1
[ "$(echo "$TL" | tr ';' '\n' | wc -l)" = 256 ] || { echo "S15_M256_BAD_LIST $(date +%m-%d_%H:%M)" >> $ST; exit 1; }
echo "S15_M256_WAITING for go2w_mid8r_s1 to end (GPU1) $(date +%m-%d_%H:%M)" >> $ST
sleep 120   # go2w_mid8r_s1 already running when this is started
while alive go2w_mid8r_s1 || [ "$(ours_gpu $G)" -gt 0 ]; do sleep 60; done   # 22:50: mid8 superseded by mid8r
SETS=""; for c in ${TL//;/ }; do for r in 1 2 3 4 5 6 7; do SETS="$SETS;$c"; done; done
for r in $(seq 768); do SETS="$SETS;"; done; SETS=${SETS#;}
export GRAM_FAULT_FAMILY=1 GRAM_FF_MODE=sets GRAM_FF_SETS="$SETS"
AR=$(cat tmp/mini_args.txt)
GRAM_SAVE_EVERY=2500 bash scripts/run_wfam.sh $G $T 16 $AR >> $ST
echo "$(date -Is) started $T (§7.9, 256 fixed 3-dead combinations, mini recipe, 10000 it, GPU$G alone)" >> logs_console/PAUSED_FOR_USER.txt
echo "S15_M256_TRAIN_START gpu$G $(date +%m-%d_%H:%M)" >> $ST
unset GRAM_FF_MODE GRAM_FF_SETS GRAM_FAULT_FAMILY
sleep 300; L=runs/_console/$T.log
echo "S15_M256_SETS_CHECK $(grep -a -o '\[FF\] mode sets: [0-9]* equally' $L | head -1) tb=$(grep -a -c Traceback $L) $(date +%m-%d_%H:%M)" >> $ST
d=$(ls -d $RUNS/*_$T | tail -1)
for c in 2500:MQ2k5 5000:MQ5k 7500:MQ7k5; do
  n=${c%%:*}; k=${c#*:}
  until [ -f $d/model_$n.pt ] || ! alive $T; do sleep 120; done
  [ -f $d/model_$n.pt ] && { sleep 30; q $k model_$n.pt; }
done
while alive $T; do sleep 120; done; sleep 30
ck=$(basename $(ls $d/model_*.pt | sort -t_ -k2 -n | tail -1))
echo "S15_M256_TRAINED $ck tb=$(grep -a -c Traceback $L) $(date +%m-%d_%H:%M)" >> $ST
[ "$ck" != model_7500.pt ] && q MQ10k $ck
