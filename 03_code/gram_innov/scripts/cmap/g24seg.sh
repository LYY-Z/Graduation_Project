#!/bin/bash
# 12-14 §7.75 reviewer ruling 4: second read point for the 5000-it literature arms (end-segment gain 2500 -> 4999). For R18AUG, R18MML,
# R18YU, R18PANC: wait for model_2500.pt in the arm's run dir, then queue the same 14 eval lines as g24lit.sh does for model_4999
# (same evlines rules: plain net -> LEGSHARE removed; PANC keeps LEGSHARE and gets the GRAM_PAN_OFFICIAL=1 prefix). Evals only, no training.
# Gate: tmp/G24SEG_GO (coordinator). Usage: g24seg.sh dry | g24seg.sh run
set -u
MODE0=$1
I=/data3/robotic_dog/lyy_ws/gram_innov; cd $I; SC=$I/scripts/cmap; JF=$SC/ca_jobs_d1c.txt; QS=results/p0/QUEUE_STATUS.txt
RUNS=runs/unitree_go2w_custom; PY=/data3/robotic_dog/lyy_ws/gram_compatibility/envs/lyy_gram_smoke_py311/bin/python
st() { echo "$(date -Is) $1 ${2:-} ${3:-}" >> $QS; }
evq() { ( flock 8; grep -v -F -f <(cut -d"|" -f1 $JF | sed 's/$/|/') $1 > $1.new; [ -s $1.new ] && cat $1.new >> $JF ) 8>$JF.vrlock; }
reg() { grep -q "^$1|" $SC/cm_models.txt || echo "$1|$2|contextual_rl|full|$3" >> $SC/cm_models.txt; }
evlines() { local K=$1 ck=$2 KEEPLS=$3 EPRE=$4; { $PY $SC/p1b_jobs.py dev $K $ck; $PY $SC/p1b_jobs.py tc $K $ck; } |
  if [ "$KEEPLS" = 1 ]; then cat; else sed "s/GRAM_LEGSHARE=1 //"; fi |
  awk -F'|' -v e="$EPRE" 'BEGIN {OFS="|"} {if (e != "-") $5 = e " " $5; print}'; }
ARMS="R18AUG:go2w_r18aug_s1:0:- R18MML:go2w_r18mml_s1:0:- R18YU:go2w_r18yu_s1:0:- R18PANC:go2w_r18panc_s1:1:GRAM_PAN_OFFICIAL=1"
if [ "$MODE0" = dry ]; then
  for a in $ARMS; do IFS=: read K T L E <<< "$a"; d=$(ls -d $RUNS/*_$T 2>/dev/null | tail -1)
    echo "== $K ($T): run dir ${d:-none}; model_2500 $( [ -n "$d" ] && [ -f $d/model_2500.pt ] && echo present || echo absent)"
    evlines ${K}2500 model_2500.pt $L $E | awk -F'|' '{print "   " $1 " | " substr($5, 1, 150)}' | sed -n '1p;10p;14p'
    echo "   lines: $(evlines ${K}2500 model_2500.pt $L $E | wc -l); vs the 4999 lines (field 5 identical?): $(diff <(evlines ${K}2500 x $L $E | cut -d'|' -f5) <(evlines ${K}4999 x $L $E | cut -d'|' -f5) > /dev/null && echo yes || echo NO)"; done
  exit 0; fi
until [ -f tmp/G24SEG_GO ]; do sleep 60; done
st "G24SEG_START" "2500 read point for AUG, MML, YU, PANC"
for a in $ARMS; do IFS=: read K T L E <<< "$a"
  ( grep -q "QUEUED G24SEG ${K}2500 " $QS && exit 0
    until d=$(ls -d $RUNS/*_$T 2>/dev/null | tail -1); [ -n "$d" ] && [ -f $d/model_2500.pt ]; do sleep 120; done; sleep 30
    reg ${K}2500 $T model_2500.pt; f=tmp/g24_ev_${K}2500.txt; evlines ${K}2500 model_2500.pt $L $E > $f; evq $f
    st "QUEUED G24SEG ${K}2500 " "$T model_2500.pt: $(wc -l < $f) eval lines" ) &
done
wait; st "G24SEG_END" "four 2500 read points queued"
