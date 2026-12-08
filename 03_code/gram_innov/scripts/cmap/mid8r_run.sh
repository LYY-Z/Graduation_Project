#!/bin/bash
# 12-08 22:50 §7.10 REPLACEMENT (coordinator): go2w_mid8r_s1 = as below but the 8 combinations are drawn uniformly at random from A
# (numpy default_rng(20261210).choice(64, 8, replace=False), sorted by A index; results/ca/mid8r_pick.txt LIST=), keys M8ra..M8rd.
# Original text of mid8_run.sh follows (the "FIRST 8" wording applies to the superseded go2w_mid8_s1).
# 12-08 §7.10 (coordinator 22:15): go2w_mid8_s1 = exactly the go2w_mid64_s1 recipe (mid_run.sh: tmp/mini_args.txt, plain MLP
# contextual_rl, true 16-dim health, GRAM_FAULT_FAMILY=1 GRAM_FF_MODE=sets, seed 1, 4096 envs, 5000 it) with GRAM_SAVE_EVERY=625
# and the fault list = the FIRST 8 combinations of A_LIST (mid64_pick.txt order), each x7, + 24 empties = 80 entries
# (P(no fault) = 0.30 exactly). GPU1 alone (no other training of ours on GPU1).
# Evaluations (GPU1 worker pshw1, job file ca_jobs_ppshare.txt, top; may share GPU1 with this training): at 625 / 1250 / 2500 /
# 5000 (keys M8a / M8b / M8c / M8d): the 8 combinations, 4096 robots, fault at 5 s and from t=0; no fault 1024 robots; at 5000
# also set B (5 s and t=0). Readout ca_mid8.py.
I=/data3/robotic_dog/lyy_ws/gram_innov; RUNS=$I/runs/unitree_go2w_custom; SC=$I/scripts/cmap; ST=$I/logs_console/sp_status.log; J=$SC/ca_jobs_ppshare.txt
T=go2w_mid8r_s1; P=$I/results/ca/mid8r_pick.txt; G=1
cd $I
alive() { ps -u robotic_dog -o args= | grep -v grep | grep -q -- "--run_name $1 "; }
wk() { ps -u robotic_dog -o args= | grep -v grep | grep -q "ca_worker.sh 1 pshw1 " || \
         setsid nohup bash $SC/ca_worker.sh 1 pshw1 $J > /dev/null 2>&1 < /dev/null & }
ours_gpu() { nvidia-smi --query-compute-apps=pid --format=csv,noheader -i $1 | while read -r p; do
      tr '\0' ' ' < /proc/$p/cmdline 2>/dev/null | grep -E -q "lyy_ws.*(source.train|train_moe_ft)" && echo x; done | wc -l; }
A8=$(grep "^LIST=" $P | cut -d= -f2); B=$(grep "^B_LIST=" $I/results/ca/mid64_pick.txt | cut -d= -f2)
top() {   # same as mid_run.sh
  L=$(cat); for i in 1 2 3 4 5 6 7 8 9 10; do cp $J $J.mt
    echo "$L" | while IFS= read -r l; do grep -q "^${l%%|*}|" $J.mt || echo "$l"; done > $J.mtn; cat $J.mt >> $J.mtn
    if cmp -s $J $J.mt; then mv $J.mtn $J; rm -f $J.mt; return; fi; rm -f $J.mt $J.mtn; sleep 3; done; }
q() {   # q <key> <ckpt> [B]
  grep -q "^$1|" $SC/cm_models.txt || echo "$1|$T|contextual_rl|full|$2" >> $SC/cm_models.txt
  { echo "MID8_$1|ca|$1|4096|W_DMASK=grp:$A8 W_ONSET=250 W_MASK_SEED=11||full"
    echo "MID8t0_$1|ca|$1|4096|W_DMASK=grp:$A8 W_ONSET=0 W_MASK_SEED=11||full"
    echo "MIDN_$1|ca|$1|1024|W_DMASK=grp:; W_ONSET=250 W_MASK_SEED=11||full"
    if [ -n "${3:-}" ]; then
      echo "MIDB_$1|ca|$1|4096|W_DMASK=grp:$B W_ONSET=250 W_MASK_SEED=11||full"
      echo "MIDBt0_$1|ca|$1|4096|W_DMASK=grp:$B W_ONSET=0 W_MASK_SEED=11||full"; fi; } | top
  echo "S16_M8R_QUEUED $1 $2 $(date +%m-%d_%H:%M)" >> $ST; wk; }
alive $T && exit 1
[ "$(echo "$A8" | tr ';' '\n' | wc -l)" = 8 ] || exit 1
[ "$(ours_gpu $G)" -gt 0 ] && { echo "GPU$G has our trainings"; exit 1; }
SETS=""; for c in ${A8//;/ }; do for r in 1 2 3 4 5 6 7; do SETS="$SETS;$c"; done; done
for r in $(seq 24); do SETS="$SETS;"; done; SETS=${SETS#;}
export GRAM_FAULT_FAMILY=1 GRAM_FF_MODE=sets GRAM_FF_SETS="$SETS"
AR=$(sed "s/--max_iterations 10000/--max_iterations 5000/" tmp/mini_args.txt)
GRAM_SAVE_EVERY=625 bash scripts/run_wfam.sh $G $T 12 $AR >> $ST
echo "$(date -Is) started $T (§7.10, 8 random combinations of A (mid8r_pick.txt), mini recipe, GPU$G alone)" >> logs_console/PAUSED_FOR_USER.txt
echo "S16_M8R_TRAIN_START gpu$G $(date +%m-%d_%H:%M)" >> $ST
unset GRAM_FF_MODE GRAM_FF_SETS GRAM_FAULT_FAMILY
sleep 300; L=runs/_console/$T.log
echo "S16_M8R_SETS_CHECK $(grep -a -o '\[FF\] mode sets: [0-9]* equally' $L | head -1) tb=$(grep -a -c Traceback $L) $(date +%m-%d_%H:%M)" >> $ST
d=$(ls -d $RUNS/*_$T | tail -1)
for c in 625:M8ra 1250:M8rb 2500:M8rc; do
  n=${c%%:*}; k=${c#*:}
  until [ -f $d/model_$n.pt ] || ! alive $T; do sleep 60; done
  [ -f $d/model_$n.pt ] && { sleep 30; q $k model_$n.pt; }
done
while alive $T; do sleep 120; done; sleep 30
ck=$(basename $(ls $d/model_*.pt | sort -t_ -k2 -n | tail -1))
echo "S16_M8R_TRAINED $ck tb=$(grep -a -c Traceback $L) $(date +%m-%d_%H:%M)" >> $ST
[ "$ck" != model_2500.pt ] && q M8rd $ck B
