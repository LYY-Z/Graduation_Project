#!/bin/bash
# 12-09 §7.23 / §7.24: one variant of go2w_mid64hp_s1 (tmp/mini_args.txt, contextual_rl, true health, GRAM_FAULT_FAMILY=1
# GRAM_FF_MODE=sets, 640-entry list A x7 + 192 empties, seed 1, 4096 envs, 5000 it, save every 2500, GRAM_HEAD_PEN=1) + extra
# default-off switches. GPU0.
# Usage: mid64var_run.sh smoke|run <run tag> <eval key> "<extra env, e.g. GRAM_MIRROR_AVG=1>" "<required log regex>" ["<eval prefix>"]
#   smoke: 20 it (waits until GPU0 has <= 1 of our trainings); checks last it 19, no Traceback, finite rewards, [HEADPEN],
#          '[FF] mode sets: 640 equally', no [LS], and the required regex.
#   run:   waits until GPU0 has none of our trainings, trains alone; evaluations at 5000 only (<key> = A, At0, N, B, Bt0 with
#          the eval prefix), inserted before the first D720 line of the queue.
I=/data3/robotic_dog/lyy_ws/gram_innov; RUNS=$I/runs/unitree_go2w_custom; SC=$I/scripts/cmap; ST=$I/logs_console/sp_status.log; J=$SC/ca_jobs_ppshare.txt
MODE=$1; T=$2; K=$3; EXT=$4; REQ=$5; PF=${6:-}; PF=${PF:+$PF }; SM=${T%_s1}_smoke; G=${G_OVR:-0}; P=$I/results/ca/mid64_pick.txt; PL=logs_console/PAUSED_FOR_USER.txt
cd $I
alive() { ps -u robotic_dog -o args= | grep -v grep | grep -q -- "--run_name $1 "; }
wk() { ps -u robotic_dog -o args= | grep -v grep | grep -q "ca_worker.sh 1 pshw1 " || \
         setsid nohup bash $SC/ca_worker.sh 1 pshw1 $J > /dev/null 2>&1 < /dev/null & }
ours_gpu() { nvidia-smi --query-compute-apps=pid --format=csv,noheader -i $1 | while read -r p; do
      tr '\0' ' ' < /proc/$p/cmdline 2>/dev/null | grep -E -q "lyy_ws.*(source.train|train_moe_ft)" && echo x; done | wc -l; }
A=$(grep "^A_LIST=" $P | cut -d= -f2); B=$(grep "^B_LIST=" $P | cut -d= -f2)
ins() {   # insert stdin lines (not yet in J) before the first D720 line, else at the end
  L=$(cat); for i in 1 2 3 4 5 6 7 8 9 10; do cp $J $J.vt
    echo "$L" | while IFS= read -r l; do grep -q "^${l%%|*}|" $J.vt || echo "$l"; done > $J.vnl
    awk -v nf=$J.vnl 'BEGIN{while((getline l < nf) > 0) a[++n] = l} !d && /^D720/ {for (i = 1; i <= n; i++) print a[i]; d = 1} {print}
         END {if (!d) for (i = 1; i <= n; i++) print a[i]}' $J.vt > $J.vtn
    if cmp -s $J $J.vt; then mv $J.vtn $J; rm -f $J.vt $J.vnl; return; fi; rm -f $J.vt $J.vtn $J.vnl; sleep 3; done; }
q() {
  grep -q "^$1|" $SC/cm_models.txt || echo "$1|$T|contextual_rl|full|$2" >> $SC/cm_models.txt
  { echo "MIDA_$1|ca|$1|4096|${PF}W_DMASK=grp:$A W_ONSET=250 W_MASK_SEED=11||full"
    echo "MIDAt0_$1|ca|$1|4096|${PF}W_DMASK=grp:$A W_ONSET=0 W_MASK_SEED=11||full"
    echo "MIDN_$1|ca|$1|1024|${PF}W_DMASK=grp:; W_ONSET=250 W_MASK_SEED=11||full"
    echo "MIDB_$1|ca|$1|4096|${PF}W_DMASK=grp:$B W_ONSET=250 W_MASK_SEED=11||full"
    echo "MIDBt0_$1|ca|$1|4096|${PF}W_DMASK=grp:$B W_ONSET=0 W_MASK_SEED=11||full"; } | ins
  echo "S37_VAR_QUEUED $1 $2 $(date +%m-%d_%H:%M)" >> $ST; wk; }
alive $T && exit 1
SETS=""; for c in ${A//;/ }; do for r in 1 2 3 4 5 6 7; do SETS="$SETS;$c"; done; done
for r in $(seq 192); do SETS="$SETS;"; done; SETS=${SETS#;}
if [ "$MODE" = smoke ]; then
  until [ "$(ours_gpu $G)" -le 1 ]; do sleep 60; done
  ( export GRAM_FAULT_FAMILY=1 GRAM_FF_MODE=sets GRAM_FF_SETS="$SETS" GRAM_HEAD_PEN=1 $EXT
    AR=$(sed "s/--max_iterations 10000/--max_iterations 20/" tmp/mini_args.txt)
    bash scripts/run_wfam.sh $G $SM 1 $AR >> $ST )
  echo "$(date -Is) started $SM (smoke, 20 it, GPU$G, $EXT)" >> $PL
  SL=runs/_console/$SM.log; t0=$(date +%s)
  until grep -a -q "Learning iteration 19/20" $SL || ! alive $SM || [ $(( $(date +%s) - t0 )) -gt 900 ]; do sleep 10; done; sleep 20
  if alive $SM; then
    for p in $(ps -u robotic_dog -o pid=,args= | grep -v grep | grep -- "source.train --run_name $SM " | grep -v timeout | awk '{print $1}'); do
      kill -INT $p && echo "$(date -Is) SIGINT $SM python pid $p (smoke done / validation phase; cmdline+owner checked by ps -u)" >> $PL; done
    sleep 40; fi
  tb=$(grep -a -c Traceback $SL); last=$(grep -a "Learning iteration" $SL | tail -1 | grep -o "[0-9]*/" | tr -d /)
  bad=$(grep -a "Mean reward:" $SL | awk '{v=$NF} v=="nan" || v=="inf" || v=="-inf" {n++} END {print n+0}')
  hp=$(grep -a -c "\[HEADPEN\]" $SL); ff=$(grep -a -c '\[FF\] mode sets: 640 equally' $SL); ls_=$(grep -a -c "\[LS\]" $SL)
  rq=$(grep -a -E "$REQ" $SL | head -2 | cut -c1-220 | tr '\n' ' ')
  echo "S37_VAR_SMOKE $SM last_it $last tb $tb nonfinite $bad headpen $hp ff640 $ff ls $ls_ | $rq $(date +%m-%d_%H:%M)" >> $ST
  rm -rf $RUNS/*_$SM $I/cache/kit/$SM; echo "$(date -Is) deleted $SM run dir" >> $PL
  if [ "$tb" != 0 ] || [ "$last" != 19 ] || [ "$bad" != 0 ] || [ "$hp" = 0 ] || [ "$ff" = 0 ] || [ "$ls_" != 0 ] || [ -z "$rq" ]; then
    echo "S37_VAR_SMOKE_FAILED $SM $(date +%m-%d_%H:%M)" >> $ST; exit 1; fi
  exit 0; fi
[ "$MODE" = run ] || exit 1
echo "S37_VAR_WAITING $T for GPU$G free of our trainings $(date +%m-%d_%H:%M)" >> $ST
until [ "$(ours_gpu $G)" -le ${WAIT_MAX:-0} ]; do sleep 60; done
( export GRAM_FAULT_FAMILY=1 GRAM_FF_MODE=sets GRAM_FF_SETS="$SETS" GRAM_HEAD_PEN=1 GRAM_SAVE_EVERY=2500 $EXT
  AR=$(sed "s/--max_iterations 10000/--max_iterations 5000/" tmp/mini_args.txt)
  bash scripts/run_wfam.sh $G $T 12 $AR >> $ST )
echo "$(date -Is) started $T (mid64hp + $EXT, GPU$G, waited for <= ${WAIT_MAX:-0} other trainings of ours)" >> $PL
echo "S37_VAR_TRAIN_START $T gpu$G $(date +%m-%d_%H:%M)" >> $ST
sleep 300; L=runs/_console/$T.log
echo "S37_VAR_CHECK $T $(grep -a -o '\[FF\] mode sets: [0-9]* equally' $L | head -1) | $(grep -a -c '\[HEADPEN\]' $L) headpen | $(grep -a -c '\[LS\]' $L) ls | $(grep -a -E "$REQ" $L | head -1 | cut -c1-160) | $(grep -a 'Learning iteration' $L | tail -1 | tr -s ' ') tb=$(grep -a -c Traceback $L) $(date +%m-%d_%H:%M)" >> $ST
until grep -a -q "Learning iteration 801/" $L || ! alive $T; do sleep 60; done
echo "S37_VAR_H800 $T $(grep -a -A40 'Learning iteration 801/' $L | grep -a -E 'Mean episode length|Surrogate loss|Mean action noise std' | tr -s ' ' | tr '\n' ';') $(date +%m-%d_%H:%M)" >> $ST
d=$(ls -d $RUNS/*_$T | tail -1)
while alive $T; do sleep 120; done; sleep 30
ck=$(ls $d | grep "^model_[0-9]*.pt$" | sort -t_ -k2 -n | tail -1)
echo "S37_VAR_TRAINED $T $ck tb=$(grep -a -c Traceback $L) $(date +%m-%d_%H:%M)" >> $ST
[ "$ck" = model_4999.pt ] && q ${K}5k $ck
