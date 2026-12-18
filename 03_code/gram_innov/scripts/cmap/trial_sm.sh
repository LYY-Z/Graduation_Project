#!/bin/bash
# 12-13 coordinator (item 6 (b)): 20-it trial of GRAM_TEACH_SELFMIR=1 (+ GRAM_TEACH_FAST=1, as N90) before N90 uses it.
#  Teachers: N26's 11 + two self-mirror sets 8+9, 6+7 (placeholder checkpoint = the 4+8 teacher's; numbers meaningless). seed 1, from bbasex 14497.
#  Pass: 20 iterations, no Traceback / nan; [TEACH-SELFMIR] lists 8+9 and 6+7; [UPW] lists each of them once; per-teacher mirror counts 0.
#  P1HOLD rule (14:47): set only after a GPU slot is free, removed once the process is up (<= 5 min).
set -u
I=/data3/robotic_dog/lyy_ws/gram_innov; cd $I; SC=$I/scripts/cmap; PL=logs_console/PAUSED_FOR_USER.txt; ST=logs_console/sp_status.log
RUNS=runs/unitree_go2w_custom; H=results/ca/P1HOLD; BX=2026-12-12_02-01-13_go2w_bbasex_s1; OUT=results/p0/trial_sm.txt
BASE="GRAM_FAULT_FAMILY=1 GRAM_HEAD_PEN=1 GRAM_LEGSHARE=1 GRAM_NORM_RESUME_COUNT=1 GRAM_DEP_TRAIN=1 GRAM_PASSIVE_RAND=0.2,0.5 GRAM_PASSIVE_CORNER=0.30"
ours() { D1_OURS_ONLY=1 bash $SC/d1_worker.sh $1 count /dev/null; }
alive() { ps -u robotic_dog -o args= | grep -v grep | grep -q -- "--run_name $1 "; }
args() { sed "s/--max_iterations 10000/--max_iterations 20/" tmp/pp_args.txt | sed "s/$/ --load_run $BX --checkpoint model_14497.pt/"; }
until [ $(grep -c TRIALS_DONE results/p0/trial_ts.txt) -ge 2 ]; do sleep 20; done
mkdir -p tmp/teach_sm; CK=$(grep "^4+8|" tmp/teach_n26/teachers.txt | cut -d"|" -f2)
{ grep -v "^#" tmp/teach_n26/teachers.txt; echo "8+9|$CK"; echo "6+7|$CK"; } > tmp/teach_sm/teachers.txt
SS=$(cut -d"|" -f1 tmp/teach_sm/teachers.txt | tr "\n" ";" | sed "s/;$//")
E="$BASE GRAM_FF_MODE=kdead GRAM_TEACH_SETS=$SS GRAM_TEACH_UPW=0.20 GRAM_TEACH=$I/tmp/teach_sm GRAM_TEACH_BETA=1.0 GRAM_TEACH_PERT=1 GRAM_TEACH_RHO=0.3 GRAM_SAVE_EVERY=100 GRAM_TEACH_FAST=1 GRAM_TEACH_SELFMIR=1"
T=go2w_tsm; G=""
until [ -n "$G" ]; do for g in 0 1; do [ $(ours $g) -lt 2 ] && { G=$g; break; }; done; [ -z "$G" ] && sleep 20; done
touch $H; echo "$(date -Is) trial_sm: P1HOLD set for $T (GPU$G slot free)" >> $PL
( exec 9>&- 7>&-; export $E; bash scripts/run_wfam.sh $G $T 8 $(args) >> $ST )
for i in $(seq 1 60); do alive $T && break; sleep 5; done
rm -f $H; echo "$(date -Is) trial_sm started $T 20 it GPU$G (env: $E); P1HOLD removed" >> $PL
sleep 60; while alive $T; do sleep 20; done
L=runs/_console/$T.log
{ echo "$T: iteration times $(grep -a 'Iteration time' $L | grep -o '[0-9.]*s' | tr '\n' ' ')"
  echo "iterations logged: $(grep -a -c 'Iteration time' $L); Traceback: $(grep -a -c Traceback $L); nan lines: $(grep -a -ci ' nan' $L)"
  grep -a "TEACH-SELFMIR\|TEACH-FAST\|\[UPW\] GRAM_TEACH_UPW" $L | head -3
  grep -a -A16 "TEACH-PERT\]" $L | tail -17; } >> $OUT
rm -rf $RUNS/*_$T; echo "TRIAL_SM_DONE" >> $OUT
