#!/bin/bash
# 12-12 A3-d (master_plan_v3 分支 B 执行补充 item 8; logged deviation, exploratory, does not reopen G1; coordinator GO after smoke):
# imitation strength 1.0 for all 1500 its (no GRAM_TEACH_DECAY_ITS), everything else identical to P1-1 method s1 (go2w_p1m_s1);
# + GRAM_TEACH_PERT=1 (per-teacher imitation distance log, default-off switch). Saves every 500 (model_15000 / 15500 / 15996).
# Usage: gpu_q49_a3d.sh smoke | run      (P1HOLD set while waiting for a slot so trainings go ahead of the D1 evals)
set -u
MODE=$1
I=/data3/robotic_dog/lyy_ws/gram_innov; cd $I; RD=$I/results/ca
source <(sed -n '/^MODE=/,/^pick()/p' scripts/cmap/gpu_q45_p1b.sh | grep -v "^MODE=\|^pick()")
pick() { while true; do for g in 0 1; do [ $(ours $g) -lt 2 ] && { echo $g; return; }; done; sleep 30; done; }
A3D="$UPW GRAM_TEACH=$I/tmp/teach_p1 GRAM_TEACH_BETA=1.0 GRAM_SAVE_EVERY=500 GRAM_TEACH_PERT=1"
touch $RD/P1HOLD; echo "$(date -Is) A3-d $MODE: P1HOLD set (training goes ahead of D1 evals)" >> $PL
if [ "$MODE" = smoke ]; then
  SM=go2w_p1a3d_smoke; G=$(pick); launch $SM "$A3D" 110 1 $G; L=runs/_console/$SM.log; t0=$(date +%s)
  until grep -a -q "\[TEACH-PERT\] it 14600" $L || ! alive $SM || [ $(( $(date +%s) - t0 )) -gt 2400 ]; do sleep 15; done; sleep 20
  if alive $SM; then for p in $(ps -u robotic_dog -o pid=,args= | grep -v grep | grep -- "source.train --run_name $SM " | grep -v timeout | awk '{print $1}'); do
      kill -INT $p && echo "$(date -Is) SIGINT $SM python pid $p (A3-d smoke done; ours, checked with ps -u)" >> $PL; done; sleep 40; fi
  { echo "== A3-d smoke $(date -Is)"; echo "tb $(grep -a -c Traceback $L)"; grep -a "Loading model checkpoint" $L | head -1
    grep -a "\[TEACH\]   teacher\|\[TEACH\] GRAM_TEACH=\|\[TEACH-DECAY\]\|\[TEACH\] it\|\[TEACH-PERT\]\|\[UPW\] GRAM\|\[D1\]" $L | cut -c1-900; } > logs_console/a3d_smoke.txt
  cp $L logs_console/a3d_smoke_full.log; rm -rf $RUNS/*_$SM $I/cache/kit/$SM
  rm -f $RD/P1HOLD; echo "$(date -Is) A3-d smoke run dir deleted (console log kept as logs_console/a3d_smoke_full.log); P1HOLD removed" >> $PL; exit 0; fi
[ "$MODE" = run ] || exit 1
T=go2w_p1a3d_s1; G=$(pick); launch $T "$A3D" $NIT 1 $G
rm -f $RD/P1HOLD; echo "$(date -Is) A3-d started, P1HOLD removed" >> $PL
L=runs/_console/$T.log; sleep 240; grep -a -q Traceback $L && echo "S98_TB_AT_START $T $(date +%m-%d_%H:%M)" >> $ST
health() { echo "S98_H$2 $1 $(grep -a 'Learning iteration' runs/_console/$1.log | tail -1 | tr -s ' ' | cut -c1-40) | ep_len last5 $(grep -a 'Mean episode length' runs/_console/$1.log | tail -5 | awk '{print $NF}' | tr '\n' ' ') | tb $(grep -a -c Traceback runs/_console/$1.log) $(date +%m-%d_%H:%M)" >> $ST; }
until grep -a -q "Learning iteration $((B0 + 499))/" $L || ! alive $T; do sleep 120; done; health $T 500
until grep -a -q "Learning iteration $((B0 + 1399))/" $L || ! alive $T; do sleep 120; done; health $T 1400
while alive $T; do sleep 120; done; sleep 30
d=$(ls -d $RUNS/*_$T | tail -1); ck=$(ls $d | grep "^model_[0-9]*.pt$" | sort -t_ -k2 -n | tail -1); health $T END
echo "S98_TRAINED $T $ck (expected $LAST) dir $(basename $d) tb=$(grep -a -c Traceback $L) $(date +%m-%d_%H:%M)" >> $ST
[ "$ck" = $LAST ] && { grep -q "^P1A3D|" $SC/cm_models.txt || echo "P1A3D|$T|contextual_rl|full|$LAST" >> $SC/cm_models.txt; }
