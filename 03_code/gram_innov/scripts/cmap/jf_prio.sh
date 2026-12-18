#!/bin/bash
# 12-13 15:4x coordinator (user acceptance tonight; scheduling only, running trainings untouched):
#  every 60 s: re-sort pending eval lines by jf_prio.py (new lines inserted by g15 / others land in their class);
#  2 trainings + 2 evals from the end of the first N26 arm until "N26 eval lines done AND batch-1 control lines done"
#  (flag tmp/G15_CAP2_PRIO, read by g15.sh cap()); then back to 3 + 1. One-shot.
#  Node markers in results/p0/QUEUE_STATUS.txt: NODE 13R / 13Bc1 / N26 / B1CTRL ready.
set -u
I=/data3/robotic_dog/lyy_ws/gram_innov; cd $I; SC=$I/scripts/cmap; JF=$SC/ca_jobs_d1c.txt; QS=results/p0/QUEUE_STATUS.txt; PL=logs_console/PAUSED_FOR_USER.txt
PY=/data3/robotic_dog/lyy_ws/gram_compatibility/envs/lyy_gram_smoke_py311/bin/python
st() { echo "$(date -Is) $1 ${2:-}" >> $QS; }
pend_of() { local n=0 id; for id in $(eval "$1" | cut -d"|" -f1); do [ -f results/ca/$id.json ] || n=$((n + 1)); done; echo $n; }
B1=$($PY -c "import json; print('|'.join(c.replace('+', 'p') for c in json.load(open('results/p0/g15_list.json'))['batch1']))")
( flock 8; $PY $SC/jf_prio.py --restore-pav ) 8>$JF.vrlock >> logs_console/jf_prio.out 2>&1
st "PRIO jf_prio.sh" "eval order 13-R > 13-B c1 > N26 > batch-1 ctrl > batch-1 spec > PAV rest (BLN_PAV100 restored) > 15-A rest > other"
cap_set=0; cap_done=0; n13r=0; nc1=0; nn26=0; nb1=0
while true; do
  ( flock 8; $PY $SC/jf_prio.py ) 8>$JF.vrlock >> logs_console/jf_prio.out 2>&1
  r13=$(pend_of "grep -E '\|P13R[01]\||^SUPW2_' $JF"); c1=$(pend_of "grep '|P13B1|' $JF")
  n26=$(pend_of "grep -E '^G15W_|\|N26[MC]\|' $JF"); b1=$(pend_of "grep -E '^G15AW_($B1)_P1C[1-4]\|' $JF")
  n26q=$(grep -c "DONE G15 N26M \|DONE G15 N26C \|FAILED G15 N26" $QS)
  [ $n13r = 0 ] && [ $r13 = 0 ] && { st "NODE 13R ready" "all 13-R eval lines done"; n13r=1; }
  [ $nc1 = 0 ] && [ $c1 = 0 ] && { st "NODE 13Bc1 ready" "all 13-B c1 eval lines done"; nc1=1; }
  [ $nn26 = 0 ] && [ $n26q -ge 2 ] && [ $n26 = 0 ] && { st "NODE N26 ready" "both N26 arms done and all N26 eval lines done"; nn26=1; }
  [ $nb1 = 0 ] && [ $b1 = 0 ] && { st "NODE B1CTRL ready" "batch-1 control lines done"; nb1=1; }
  if [ $cap_set = 0 ] && [ $n26q -ge 1 ]; then touch tmp/G15_CAP2_PRIO; cap_set=1
    echo "$(date -Is) jf_prio: set tmp/G15_CAP2_PRIO (first N26 arm done -> 2 trainings + 2 evals until N26 readout and batch-1 controls)" >> $PL; st "CAP2 set" "2 trainings + 2 evals"; fi
  if [ $cap_set = 1 ] && [ $cap_done = 0 ] && [ $nn26 = 1 ] && [ $nb1 = 1 ]; then rm -f tmp/G15_CAP2_PRIO; cap_done=1
    echo "$(date -Is) jf_prio: removed tmp/G15_CAP2_PRIO (N26 evals and batch-1 controls done -> 3 trainings + 1 eval)" >> $PL; st "CAP2 removed" "3 trainings + 1 eval"; fi
  sleep 60; done
