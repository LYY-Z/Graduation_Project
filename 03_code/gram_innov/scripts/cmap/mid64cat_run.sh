#!/bin/bash
# 12-09 §7.15 (coordinator 05:35): go2w_mid64cat_s1 = exactly go2w_mid64_s1 (mid_run.sh: tmp/mini_args.txt, contextual_rl, true
# health, GRAM_FAULT_FAMILY=1 GRAM_FF_MODE=sets, same 640-entry list A x7 + 192 empties, seed 1, 4096 envs, 5000 it, save every
# 2500) + GRAM_CAT=1 (soft termination after CaT: delta=1 on hip|thigh|head contact enters only the GAE / return recursion; no reset;
# base contact still terminates; context_env_wrapper.py / gram_ppo.py / gram_rollout_storage.py, backups .bak_1209cat). No balancing,
# no GRAM_TERM_EVAL. Usage: mid64cat_run.sh smoke|run [gpu]  (smoke = 20-it smoke only; run = smoke + 5000-it run). Waits until
# the GPU has none of our trainings.
#  1. smoke go2w_mid64cat_smoke on GPU$G: 20 it; must show the "[CAT] GRAM_CAT=1" line with real termination bodies "base" and a "[CAT] it~10" line, finite rewards,
#     no Traceback; then stopped by verified PID if still alive (validation phase), run dir deleted. Failure -> stop, no launch.
#  2. go2w_mid64cat_s1. Evaluations (GPU1 worker pshw1, top of ca_jobs_ppshare.txt; same 5 lines as mid_run.sh): MC2k5, MC5k.
I=/data3/robotic_dog/lyy_ws/gram_innov; RUNS=$I/runs/unitree_go2w_custom; SC=$I/scripts/cmap; ST=$I/logs_console/sp_status.log; J=$SC/ca_jobs_ppshare.txt
T=go2w_mid64cat_s1; SM=go2w_mid64cat_smoke; P=$I/results/ca/mid64_pick.txt; G=${2:-0}; MODE=${1:-smoke}; PL=logs_console/PAUSED_FOR_USER.txt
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
Z8="4+7+12;1+8+12;5+8+9;1+4+12;4+5+9;3+5+9;4+12+14;5+6+9"
q() {
  grep -q "^$1|" $SC/cm_models.txt || echo "$1|$T|contextual_rl|full|$2" >> $SC/cm_models.txt
  { echo "MIDA_$1|ca|$1|4096|W_DMASK=grp:$A W_ONSET=250 W_MASK_SEED=11||full"
    echo "MIDAt0_$1|ca|$1|4096|W_DMASK=grp:$A W_ONSET=0 W_MASK_SEED=11||full"
    echo "MIDN_$1|ca|$1|1024|W_DMASK=grp:; W_ONSET=250 W_MASK_SEED=11||full"
    echo "MIDB_$1|ca|$1|4096|W_DMASK=grp:$B W_ONSET=250 W_MASK_SEED=11||full"
    echo "MIDBt0_$1|ca|$1|4096|W_DMASK=grp:$B W_ONSET=0 W_MASK_SEED=11||full"
    # §7.15: base-only-termination diagnostic on the 8 'zero' combinations (ca_eval W_TERMBASE=1; readout ca_tbz.py)
    echo "TBZ_$1|ca|$1|4096|W_TERMBASE=1 W_DMASK=grp:$Z8 W_ONSET=250 W_MASK_SEED=11||full"
    echo "TBZt0_$1|ca|$1|4096|W_TERMBASE=1 W_DMASK=grp:$Z8 W_ONSET=0 W_MASK_SEED=11||full"; } | top
  echo "S25_MCAT_QUEUED $1 $2 $(date +%m-%d_%H:%M)" >> $ST; wk; }
alive $T && exit 1
echo "S25_MCAT_WAITING ($MODE) for GPU$G free of our trainings $(date +%m-%d_%H:%M)" >> $ST
until [ "$(ours_gpu $G)" = 0 ]; do sleep 60; done
SETS=""; for c in ${A//;/ }; do for r in 1 2 3 4 5 6 7; do SETS="$SETS;$c"; done; done
for r in $(seq 192); do SETS="$SETS;"; done; SETS=${SETS#;}
export GRAM_FAULT_FAMILY=1 GRAM_FF_MODE=sets GRAM_FF_SETS="$SETS" GRAM_CAT=1
# 1. smoke
AR=$(sed "s/--max_iterations 10000/--max_iterations 20/" tmp/mini_args.txt)
bash scripts/run_wfam.sh $G $SM 1 $AR >> $ST
echo "$(date -Is) started $SM (§7.15 smoke, 20 it, GPU$G)" >> $PL
SL=runs/_console/$SM.log; t0=$(date +%s)
until grep -a -q "Learning iteration 19/20" $SL || ! alive $SM || [ $(( $(date +%s) - t0 )) -gt 900 ]; do sleep 10; done; sleep 20
if alive $SM; then
  for p in $(ps -u robotic_dog -o pid=,args= | grep -v grep | grep -- "source.train --run_name $SM " | grep -v timeout | awk '{print $1}'); do
    kill -INT $p && echo "$(date -Is) SIGINT $SM python pid $p (smoke done / validation phase; cmdline+owner checked by ps -u)" >> $PL; done
  sleep 40; fi
tb=$(grep -a -c Traceback $SL); last=$(grep -a "Learning iteration" $SL | tail -1 | grep -o "[0-9]*/" | tr -d /)
bad=$(grep -a "Mean reward:" $SL | awk '{v=$NF} v=="nan" || v=="inf" || v=="-inf" {n++} END {print n+0}')
fb1=$(grep -a -E -c "\[CAT\] GRAM_CAT=1: .*real termination bodies: (base|\[.base.\])$" $SL)
fb2=$(grep -a "\[CAT\] it~" $SL | head -1 | cut -c1-200); fb3=$(grep -a "Episode_Termination/base_contact" $SL | tail -1 | tr -s ' ')
echo "S25_MCAT_SMOKE last_it $last tb $tb nonfinite $bad term_line $fb1 | $fb2 | last$fb3 $(date +%m-%d_%H:%M)" >> $ST
rm -rf $RUNS/*_$SM $I/cache/kit/$SM; echo "$(date -Is) deleted $SM run dir" >> $PL
if [ "$tb" != 0 ] || [ "$last" != 19 ] || [ "$bad" != 0 ] || [ "$fb1" = 0 ] || [ -z "$fb2" ]; then echo "S25_MCAT_SMOKE_FAILED $(date +%m-%d_%H:%M)" >> $ST; exit 1; fi
[ "$MODE" = run ] || exit 0
# 2. run
AR=$(sed "s/--max_iterations 10000/--max_iterations 5000/" tmp/mini_args.txt)
GRAM_SAVE_EVERY=2500 bash scripts/run_wfam.sh $G $T 12 $AR >> $ST
echo "$(date -Is) started $T (§7.15, mid64 + GRAM_CAT=1, GPU$G alone)" >> $PL
echo "S25_MCAT_TRAIN_START gpu$G $(date +%m-%d_%H:%M)" >> $ST
unset GRAM_FF_MODE GRAM_FF_SETS GRAM_FAULT_FAMILY GRAM_CAT
sleep 300; L=runs/_console/$T.log
echo "S25_MCAT_CHECK $(grep -a -o '\[FF\] mode sets: [0-9]* equally' $L | head -1) | $(grep -a '\[CAT\]' $L | tail -1 | cut -c1-200) | $(grep -a 'Learning iteration' $L | tail -1 | tr -s ' ') | last$(grep -a 'Episode_Termination/base_contact' $L | tail -1 | tr -s ' ') tb=$(grep -a -c Traceback $L) $(date +%m-%d_%H:%M)" >> $ST
d=$(ls -d $RUNS/*_$T | tail -1)
until [ -f $d/model_2500.pt ] || ! alive $T; do sleep 120; done
[ -f $d/model_2500.pt ] && { sleep 30; q MC2k5 model_2500.pt; }
while alive $T; do sleep 120; done; sleep 30
ck=$(ls $d | grep "^model_[0-9]*.pt$" | sort -t_ -k2 -n | tail -1)
echo "S25_MCAT_TRAINED $ck tb=$(grep -a -c Traceback $L) $(date +%m-%d_%H:%M)" >> $ST
[ "$ck" != model_2500.pt ] && q MC5k $ck
