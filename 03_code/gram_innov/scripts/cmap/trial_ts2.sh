#!/bin/bash
# 14:5x rerun: only the 34-teacher timing pair, without the 3 self-mirror classes (2+3, 6+7, 8+9: TeachLoss asserts 'set equal to its mirror not supported') -> 31 teachers
# 12-13 coordinator (c): 20-it A/B trials for GRAM_TEACH_FAST on the eval slot (P1HOLD while a trial runs; trainings untouched).
#  ts_old / ts_fast: the N26 method-arm switches exactly (tmp/teach_n26, 11 teachers, 22 combos), seed 1, from bbasex 14497; only
#  GRAM_TEACH_FAST differs. ts34_old / ts34_fast: timing only, 34 teacher sets (N26's 11 + the 23 15-A classes; the 23 new sets use
#  placeholder checkpoints = P1SaFL model_15996, numbers meaningless, cost representative of N90's maximum of 34 teachers).
set -u
I=/data3/robotic_dog/lyy_ws/gram_innov; cd $I; SC=$I/scripts/cmap; RD=$I/results/ca; PL=logs_console/PAUSED_FOR_USER.txt; ST=logs_console/sp_status.log
RUNS=runs/unitree_go2w_custom; H=$RD/P1HOLD; BX=2026-12-12_02-01-13_go2w_bbasex_s1
BASE="GRAM_FAULT_FAMILY=1 GRAM_HEAD_PEN=1 GRAM_LEGSHARE=1 GRAM_NORM_RESUME_COUNT=1 GRAM_DEP_TRAIN=1 GRAM_PASSIVE_RAND=0.2,0.5 GRAM_PASSIVE_CORNER=0.30"
ours() { D1_OURS_ONLY=1 bash $SC/d1_worker.sh $1 count /dev/null; }
alive() { ps -u robotic_dog -o args= | grep -v grep | grep -q -- "--run_name $1 "; }
args() { sed "s/--max_iterations 10000/--max_iterations 20/" tmp/pp_args.txt | sed "s/$/ --load_run $BX --checkpoint model_14497.pt/"; }
S26=$(grep "|" tmp/teach_n26/teachers.txt | grep -v "^#" | cut -d"|" -f1 | tr "\n" ";" | sed "s/;$//")
mkdir -p tmp/teach_ts34; { grep -v "^#" tmp/teach_n26/teachers.txt; for c in $(python3 -c "
import json
MIR = {0: 1, 1: 0, 2: 3, 3: 2}; mir = lambda c: '+'.join(str(x) for x in sorted(4 * (a // 4) + MIR[a % 4] for a in map(int, c.split('+'))))
print(' '.join(c for c in json.load(open('results/p0/g15_list.json'))['pool'] if mir(c) != c))"); do echo "$c|$(grep "^4+8|" tmp/teach_p1/teachers.txt | cut -d"|" -f2)"; done; } > tmp/teach_ts34/teachers.txt
S34=$(cut -d"|" -f1 tmp/teach_ts34/teachers.txt | tr "\n" ";" | sed "s/;$//")
MR() { echo "$BASE GRAM_FF_MODE=kdead GRAM_TEACH_SETS=$1 GRAM_TEACH_UPW=0.20 GRAM_TEACH=$I/tmp/$2 GRAM_TEACH_BETA=1.0 GRAM_TEACH_PERT=1 GRAM_TEACH_RHO=0.3 GRAM_SAVE_EVERY=100"; }
for x in "go2w_ts34_old|$(MR "$S34" teach_ts34)" "go2w_ts34_fast|$(MR "$S34" teach_ts34) GRAM_TEACH_FAST=1"; do
  T=${x%%|*}; E=${x#*|}; G=""
  # 14:4x: no global launch lock (g15 holds it while waiting for a training slot -> trial_ts waited 33 min with P1HOLD set and
  # evals stalled); P1HOLD only from the moment a GPU slot is free until the trial process is up
  touch $H; echo "$(date -Is) trial_ts: P1HOLD set for $T" >> $PL
  until [ -n "$G" ]; do for g in 0 1; do [ $(ours $g) -lt 2 ] && { G=$g; break; }; done; [ -z "$G" ] && sleep 20; done
  ( exec 9>&- 7>&-; export $E; bash scripts/run_wfam.sh $G $T 8 $(args) >> $ST )
  for i in $(seq 1 60); do alive $T && break; sleep 5; done
  rm -f $H; echo "$(date -Is) trial_ts started $T 20 it GPU$G (env: $E); P1HOLD removed" >> $PL
  sleep 60; while alive $T; do sleep 20; done
  echo "$T: iteration times $(grep -a 'Iteration time' runs/_console/$T.log | grep -o '[0-9.]*s' | tr '\n' ' ')" >> results/p0/trial_ts.txt
  rm -rf $RUNS/*_$T; done
rm -f $H; echo "$(date -Is) trial_ts: P1HOLD removed (trials done)" >> $PL; echo "TRIALS_DONE" >> results/p0/trial_ts.txt
