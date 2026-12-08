#!/bin/bash
# 12-08 §7.7 (coordinator 22:30): RESUME go2w_mid64_s1 from its final checkpoint to 10000 iterations in total, on GPU0 ALONE,
# exactly the way EXP-P was resumed to 20000 for P0 (go2w_pp20_s1: same CLI args + --load_run <run dir> --checkpoint <last>,
# --max_iterations = further iterations, same fault env). Same fault list as mid_run.sh (A x7 + 192 empties), GRAM_SAVE_EVERY=2500.
# Name go2w_mid64b_s1. Starts when go2w_mid64_s1 has ended (mid_run.sh has queued MID5k) and GPU0 has none of our trainings.
# Evaluations (GPU1 worker pshw1, ca_jobs_ppshare.txt top; same 5 lines as mid_run.sh): model_7500 -> MID7k5, final -> MID10k.
I=/data3/robotic_dog/lyy_ws/gram_innov; RUNS=$I/runs/unitree_go2w_custom; SC=$I/scripts/cmap; ST=$I/logs_console/sp_status.log; J=$SC/ca_jobs_ppshare.txt
T=go2w_mid64b_s1; T0=go2w_mid64_s1; P=$I/results/ca/mid64_pick.txt; G=0
cd $I
alive() { ps -u robotic_dog -o args= | grep -v grep | grep -q -- "--run_name $1 "; }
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
    echo "MIDBt0_$1|ca|$1|4096|W_DMASK=grp:$B W_ONSET=0 W_MASK_SEED=11||full"; } | top
  echo "S17_M64B_QUEUED $1 $2 $(date +%m-%d_%H:%M)" >> $ST; wk; }
alive $T && exit 1
echo "S17_M64B_WAITING for go2w_mid64_s1 to end (GPU0) $(date +%m-%d_%H:%M)" >> $ST
until grep -q "S13_MID_TRAINED" $ST && ! alive $T0 && [ "$(ours_gpu $G)" = 0 ]; do sleep 60; done
D0=$(ls -d $RUNS/*_$T0 | tail -1); R0=$(basename $D0)
CK=$(basename $(ls $D0/model_*.pt | sort -t_ -k2 -n | tail -1)); n0=$(echo $CK | tr -dc 0-9)
NIT=$((10000 - n0 - 1))    # as P0: from model_9999 with --max_iterations 10000 -> last iteration 19998
SETS=""; for c in ${A//;/ }; do for r in 1 2 3 4 5 6 7; do SETS="$SETS;$c"; done; done
for r in $(seq 192); do SETS="$SETS;"; done; SETS=${SETS#;}
export GRAM_FAULT_FAMILY=1 GRAM_FF_MODE=sets GRAM_FF_SETS="$SETS"
AR=$(sed "s/--max_iterations 10000/--max_iterations $NIT/" tmp/mini_args.txt)
GRAM_SAVE_EVERY=2500 bash scripts/run_wfam.sh $G $T 12 $AR --load_run $R0 --checkpoint $CK >> $ST
echo "$(date -Is) started $T (§7.7 resume of $T0 from $CK to 10000, GPU$G alone)" >> logs_console/PAUSED_FOR_USER.txt
echo "S17_M64B_TRAIN_START gpu$G from $R0/$CK max_it=$NIT $(date +%m-%d_%H:%M)" >> $ST
unset GRAM_FF_MODE GRAM_FF_SETS GRAM_FAULT_FAMILY
sleep 300; L=runs/_console/$T.log
echo "S17_M64B_CHECK $(grep -a -o '\[FF\] mode sets: [0-9]* equally' $L | head -1) | $(grep -a -o 'Loading model checkpoint from: .*' $L | head -1 | cut -c1-160) | $(grep -a 'Learning iteration' $L | head -1 | tr -s ' ') tb=$(grep -a -c Traceback $L) $(date +%m-%d_%H:%M)" >> $ST
d=$(ls -d $RUNS/*_$T | tail -1)
until [ -f $d/model_7500.pt ] || ! alive $T; do sleep 120; done
[ -f $d/model_7500.pt ] && { sleep 30; q MID7k5 model_7500.pt; }
while alive $T; do sleep 120; done; sleep 30
ck=$(basename $(ls $d/model_*.pt | sort -t_ -k2 -n | tail -1))
echo "S17_M64B_TRAINED $ck tb=$(grep -a -c Traceback $L) $(date +%m-%d_%H:%M)" >> $ST
[ "$ck" != model_7500.pt ] && q MID10k $ck
