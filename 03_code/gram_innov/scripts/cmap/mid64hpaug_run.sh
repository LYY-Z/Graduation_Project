#!/bin/bash
# 12-09 §7.21 (coordinator 19:45 / 20:05): go2w_mid64hpaug_s1 = go2w_mid64hp_s1 exactly (mid64hpshare_run.sh without GRAM_LEGSHARE:
# tmp/mini_args.txt, contextual_rl, true health, GRAM_FAULT_FAMILY=1 GRAM_FF_MODE=sets, 640-entry list A x7 + 192 empties, seed 1,
# 4096 envs, 5000 it, save every 2500, GRAM_HEAD_PEN=1) + GRAM_SYM_AUG=1 (left-right mirror augmentation as rsl_rl, SymLR maps
# from legshare.py). Variant "fix": go2w_mid64hpaugfix_s1 = the same + GRAM_SYM_AUG_ISFIX=1.
# Usage: mid64hpaug_run.sh smoke|run [fix].  smoke = 20 it on GPU0 (alongside at most one other training of ours), run = waits
# until GPU0 has none of our trainings, then trains alone. Collapse check line at it 800 (S35_MAUG_C800) for the coordinator's rule.
# Evaluations (GPU1 worker pshw1, high priority = top of the queue): MAG2k5 / MAG5k (fix: MAF2k5 / MAF5k) = A, At0, N, B, Bt0.
I=/data3/robotic_dog/lyy_ws/gram_innov; RUNS=$I/runs/unitree_go2w_custom; SC=$I/scripts/cmap; ST=$I/logs_console/sp_status.log; J=$SC/ca_jobs_ppshare.txt
MODE=${1:-smoke}; FIX=${2:-}; G=0; P=$I/results/ca/mid64_pick.txt; PL=logs_console/PAUSED_FOR_USER.txt
if [ "$FIX" = fix ]; then T=go2w_mid64hpaugfix_s1; SM=go2w_mid64hpaugfix_smoke; K=MAF; else T=go2w_mid64hpaug_s1; SM=go2w_mid64hpaug_smoke; K=MAG; fi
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
  echo "S35_MAUG_QUEUED $1 $2 $(date +%m-%d_%H:%M)" >> $ST; wk; }
alive $T && exit 1
SETS=""; for c in ${A//;/ }; do for r in 1 2 3 4 5 6 7; do SETS="$SETS;$c"; done; done
for r in $(seq 192); do SETS="$SETS;"; done; SETS=${SETS#;}
EXF=""; [ "$FIX" = fix ] && EXF="GRAM_SYM_AUG_ISFIX=1"
if [ "$MODE" = smoke ]; then
  until [ "$(ours_gpu $G)" -le 1 ]; do sleep 60; done
  ( export GRAM_FAULT_FAMILY=1 GRAM_FF_MODE=sets GRAM_FF_SETS="$SETS" GRAM_HEAD_PEN=1 GRAM_SYM_AUG=1 ${EXF:+$EXF}
    AR=$(sed "s/--max_iterations 10000/--max_iterations 20/" tmp/mini_args.txt)
    bash scripts/run_wfam.sh $G $SM 1 $AR >> $ST )
  echo "$(date -Is) started $SM (§7.21 smoke, 20 it, GPU$G)" >> $PL
  SL=runs/_console/$SM.log; t0=$(date +%s)
  until grep -a -q "Learning iteration 19/20" $SL || ! alive $SM || [ $(( $(date +%s) - t0 )) -gt 900 ]; do sleep 10; done; sleep 20
  if alive $SM; then
    for p in $(ps -u robotic_dog -o pid=,args= | grep -v grep | grep -- "source.train --run_name $SM " | grep -v timeout | awk '{print $1}'); do
      kill -INT $p && echo "$(date -Is) SIGINT $SM python pid $p (smoke done / validation phase; cmdline+owner checked by ps -u)" >> $PL; done
    sleep 40; fi
  tb=$(grep -a -c Traceback $SL); last=$(grep -a "Learning iteration" $SL | tail -1 | grep -o "[0-9]*/" | tr -d /)
  bad=$(grep -a "Mean reward:" $SL | awk '{v=$NF} v=="nan" || v=="inf" || v=="-inf" {n++} END {print n+0}')
  hp=$(grep -a -c "\[HEADPEN\]" $SL); ff=$(grep -a -o '\[FF\] mode sets: [0-9]* equally' $SL | head -1); ls_=$(grep -a -c "\[LS\]" $SL)
  s1=$(grep -a -c "\[SYM\] GRAM_SYM_AUG=1" $SL); s2=$(grep -a "\[SYM\] mirror twice" $SL | head -1 | cut -c1-140)
  s3=$(grep -a "\[SYM\] first minibatch" $SL | head -1); s4=$(grep -a -c "\[SYM-ISFIX\]" $SL)
  echo "S35_MAUG_SMOKE $SM last_it $last tb $tb nonfinite $bad headpen $hp ls $ls_ | $ff | sym $s1 isfix $s4 | $s2 | $s3 $(date +%m-%d_%H:%M)" >> $ST
  rm -rf $RUNS/*_$SM $I/cache/kit/$SM; echo "$(date -Is) deleted $SM run dir" >> $PL
  if [ "$tb" != 0 ] || [ "$last" != 19 ] || [ "$bad" != 0 ] || [ "$hp" = 0 ] || [ "$s1" = 0 ] || [ -z "$s3" ] || [ "$ls_" != 0 ]; then
    echo "S35_MAUG_SMOKE_FAILED $SM $(date +%m-%d_%H:%M)" >> $ST; exit 1; fi
  exit 0; fi
[ "$MODE" = run ] || exit 1
echo "S35_MAUG_WAITING $T for GPU$G free of our trainings $(date +%m-%d_%H:%M)" >> $ST
until [ "$(ours_gpu $G)" = 0 ]; do sleep 60; done
( export GRAM_FAULT_FAMILY=1 GRAM_FF_MODE=sets GRAM_FF_SETS="$SETS" GRAM_HEAD_PEN=1 GRAM_SYM_AUG=1 GRAM_SAVE_EVERY=2500 ${EXF:+$EXF}
  AR=$(sed "s/--max_iterations 10000/--max_iterations 5000/" tmp/mini_args.txt)
  bash scripts/run_wfam.sh $G $T 12 $AR >> $ST )
echo "$(date -Is) started $T (§7.21, mid64hp + GRAM_SYM_AUG=1 ${EXF}, GPU$G alone)" >> $PL
echo "S35_MAUG_TRAIN_START $T gpu$G $(date +%m-%d_%H:%M)" >> $ST
sleep 300; L=runs/_console/$T.log
echo "S35_MAUG_CHECK $T $(grep -a -o '\[FF\] mode sets: [0-9]* equally' $L | head -1) | $(grep -a -c '\[HEADPEN\]' $L) headpen | $(grep -a -c '\[LS\]' $L) ls | $(grep -a '\[SYM\] first minibatch' $L | head -1) | $(grep -a -c '\[SYM-ISFIX\]' $L) isfix | $(grep -a 'Learning iteration' $L | tail -1 | tr -s ' ') tb=$(grep -a -c Traceback $L) $(date +%m-%d_%H:%M)" >> $ST
until grep -a -q "Learning iteration 801/" $L || ! alive $T; do sleep 60; done
echo "S35_MAUG_C800 $T $(date +%m-%d_%H:%M)" >> $ST
d=$(ls -d $RUNS/*_$T | tail -1)
until [ -f $d/model_2500.pt ] || ! alive $T; do sleep 120; done
[ -f $d/model_2500.pt ] && { sleep 30; q ${K}2k5 model_2500.pt; }
while alive $T; do sleep 120; done; sleep 30
ck=$(ls $d | grep "^model_[0-9]*.pt$" | sort -t_ -k2 -n | tail -1)
echo "S35_MAUG_TRAINED $T $ck tb=$(grep -a -c Traceback $L) $(date +%m-%d_%H:%M)" >> $ST
[ "$ck" != model_2500.pt ] && q ${K}5k $ck
