#!/bin/bash
# 12-14 §7.73 PLR part 2 smoke (coordinator item g): 20 it of R18PLRK (= R18PLRC env + GRAM_FF_PLR_STRAT=1), then 20 it of the
# unchanged PLR path (= R18PLRC env exactly) to compare its "[PLR] it 0" line with go2w_r18plrc_s1_qsmoke.log (off path unchanged).
# Waits for a GPU with < 2 of our processes; holds results/ca/P1HOLD (+ marker P1HOLD.plrk) only while waiting, removed at launch
# and by the EXIT trap. Smoke run dirs are deleted afterwards (logs kept in runs/_console). Usage: plrk_smoke.sh
set -u
I=/data3/robotic_dog/lyy_ws/gram_innov; cd $I; SC=$I/scripts/cmap; H=$I/results/ca/P1HOLD; PL=logs_console/PAUSED_FOR_USER.txt; RUNS=runs/unitree_go2w_custom
CF="GRAM_CLIP_FIX=1 GRAM_GRADNORM_LOG=1"
NB="GRAM_DEP_TRAIN=1 GRAM_PASSIVE_RAND=0.2,0.5 GRAM_PASSIVE_CORNER=0.30 GRAM_NORM_RESUME_COUNT=1"
FB="GRAM_FAULT_FAMILY=1 GRAM_FF_MODE=kdead GRAM_HEAD_PEN=1"
E_PLRC="$FB GRAM_FF_PLR=1 GRAM_PLR_LOGDIST=1 GRAM_LEGSHARE=1 GRAM_SAVE_EVERY=2500 $NB $CF"   # = g24lit3.sh E_PLRC
E_PLRK="$E_PLRC GRAM_FF_PLR_STRAT=1"
ours() { D1_OURS_ONLY=1 bash $SC/d1_worker.sh $1 count /dev/null; }
alive() { ps -u robotic_dog -o args= | grep -v grep | grep -q -- "--run_name $1 "; }
mine=0; trap '[ -f $H.plrk ] && rm -f $H $H.plrk' EXIT   # 12-14 22:3x: on any exit, remove the hold if our marker says it is ours
hold() { if [ ! -f $H ]; then touch $H $H.plrk; mine=1; echo "$(date -Is) plrk_smoke: P1HOLD set while waiting for a GPU slot for a 20-it smoke" >> $PL; fi; }
slot() { local g   # 12-14 22:30 fix: the hold is set by hold() in the parent shell (it was set inside the $(slot) subshell, so it was never removed)
  while true; do for g in 0 1; do [ $(ours $g) -lt 2 ] && { echo $g; return; }; done; sleep 15; done; }
run() { local T=$1 E=$2 G; hold; G=$(slot)
  ( export $E; bash scripts/run_wfam.sh $G $T 1 $(sed "s/--max_iterations 10000/--max_iterations 20/" tmp/pp_args.txt) > /dev/null )
  for i in $(seq 1 60); do alive $T && break; sleep 5; done
  [ $mine = 1 ] && { rm -f $H $H.plrk; mine=0; }
  echo "$(date -Is) plrk_smoke: started $T (20 it, GPU$G; env: $E); P1HOLD removed" >> $PL
  sleep 60; while alive $T; do sleep 15; done
  rm -rf $RUNS/*_$T; echo "$(date -Is) plrk_smoke: $T finished, run dir deleted (log runs/_console/$T.log)" >> $PL; }
run go2w_r18plrk_s1_qsmoke "$E_PLRK"
run go2w_plrcoff_s1_qsmoke "$E_PLRC"
L1=runs/_console/go2w_r18plrk_s1_qsmoke.log; L2=runs/_console/go2w_plrcoff_s1_qsmoke.log; L0=runs/_console/go2w_r18plrc_s1_qsmoke.log
{ echo "== PLRK smoke: Tracebacks $(grep -a -c Traceback $L1), iterations $(grep -a -c 'Learning iteration' $L1)"; grep -a "^\[PLR\]\|^\[PLR-STRAT\]\|^\[PLR-DIST\]\|^\[FF\] mode\|^\[LS\]\|^\[CLIPFIX\]" $L1 | cut -c1-700
  echo "== off path smoke (GRAM_FF_PLR_STRAT unset): Tracebacks $(grep -a -c Traceback $L2); [PLR-STRAT] lines $(grep -a -c '^\[PLR-STRAT\]' $L2)"
  echo "   [PLR] it 0 draws/shares/no-fault part identical to go2w_r18plrc_s1_qsmoke.log: $(diff <(grep -a '^\[PLR\] it 0:' $L2 | sed 's/; top-10.*//') <(grep -a '^\[PLR\] it 0:' $L0 | sed 's/; top-10.*//') > /dev/null && echo yes || echo NO)"
  grep -a '^\[PLR\] it 0:' $L2 | sed 's/; top-10.*//'; grep -a '^\[PLR\] it 0:' $L0 | sed 's/; top-10.*//'; } > results/p0/plrk_smoke.txt
echo "$(date -Is) plrk_smoke: done -> results/p0/plrk_smoke.txt" >> $PL
