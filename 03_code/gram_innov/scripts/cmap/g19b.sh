#!/bin/bash
# 12-13 plan item 19-B (coordinator 22:4x order: parallel in the slots of 15-A 2p3 / 4p9; header items 2-3 superseded, see below):
#  1. unbounded (rho = inf) seeds 2, 3: switches = go2w_p1a3d_s1 (A3-d) exactly (= G1b method arm minus GRAM_TEACH_RHO), seed 2 / 3,
#     1500 it from BBASEX 14497 -> go2w_p19b_s2 / _s3 (keys P19BS2 / P19BS3); 20-it smoke first; expected model_15000/15500/15996;
#     evals at model_15996 = dev 9 + teacher combos 5 (G1W_ / P1TW_ lines, as G1b). Starts only when tmp/G19B_GO exists (coordinator go).
#  2. then 12-A: release tmp/HOLD_go2w_p1fb_lo, _mid, _hi one at a time (g12.sh runs them in that order), each after the previous ended.
#  3. then touch tmp/G16_GO (16-A after 19-B and 12-A).
# Usage: g19b.sh dry | g19b.sh run
set -u
MODE0=$1
I=/data3/robotic_dog/lyy_ws/gram_innov; cd $I; SC=$I/scripts/cmap; RD=$I/results/ca; JF=$SC/ca_jobs_d1c.txt
QS=results/p0/QUEUE_STATUS.txt; PL=logs_console/PAUSED_FOR_USER.txt; ST=logs_console/sp_status.log; H=$RD/P1HOLD
RUNS=runs/unitree_go2w_custom; BX=2026-12-12_02-01-13_go2w_bbasex_s1
PY=/data3/robotic_dog/lyy_ws/gram_compatibility/envs/lyy_gram_smoke_py311/bin/python
E="GRAM_FAULT_FAMILY=1 GRAM_HEAD_PEN=1 GRAM_LEGSHARE=1 GRAM_NORM_RESUME_COUNT=1 GRAM_DEP_TRAIN=1 GRAM_PASSIVE_RAND=0.2,0.5 GRAM_PASSIVE_CORNER=0.30 GRAM_FF_MODE=kdead GRAM_TEACH_SETS=8+12;4+8;3+4+6+11;1+6+13;4+8+11 GRAM_TEACH_UPW=0.20 GRAM_TEACH=$I/tmp/teach_p1 GRAM_TEACH_BETA=1.0 GRAM_SAVE_EVERY=500 GRAM_TEACH_PERT=1"
st() { echo "$(date -Is) $1 ${2:-} ${3:-}" >> $QS; }
ours() { D1_OURS_ONLY=1 bash $SC/d1_worker.sh $1 count /dev/null; }
alive() { ps -u robotic_dog -o args= | grep -v grep | grep -q -- "--run_name $1 "; }
cap() { ls tmp/G15_CAP2_* > /dev/null 2>&1 && echo 2 || echo 3; }
ntrain() { ps -u robotic_dog -o args= | grep -v grep | grep "source.train" | grep -v "timeout" | grep -c "run_name"; }
args() { sed "s/--max_iterations 10000/--max_iterations $1/; s/--seed 1 /--seed $2 /" tmp/pp_args.txt | sed "s/$/ --load_run $BX --checkpoint model_14497.pt/"; }
evq() { ( flock 8; grep -v -F -f <(cut -d"|" -f1 $JF | sed 's/$/|/') $1 > $1.new; [ -s $1.new ] && cat $1.new >> $JF ) 8>$JF.vrlock; }
reg() { grep -q "^$1|" $SC/cm_models.txt || echo "$1|$2|contextual_rl|full|$3" >> $SC/cm_models.txt; }
gpu_slot() { for g in 0 1; do [ $(ours $g) -lt 2 ] && { echo $g; return; }; done; }
handover() {   # as g15.sh (14:47 hard rule): P1HOLD only while a training slot is allowed and we wait for a GPU slot, <= 5 min, then cool-down
  local W=$1 G="" held=0 t0=0 cool=0
  while true; do
    if [ $(ntrain) -lt $(cap) ]; then
      G=$(gpu_slot); [ -n "$G" ] && break
      local now=$(date +%s)
      if [ $held = 1 ] && [ $((now - t0)) -ge 300 ]; then rm -f $H; held=0; cool=$now; echo "$(date -Is) g19b: P1HOLD released after 5 min without a free GPU slot ($W)" >> $PL
      elif [ $held = 0 ] && [ $((now - cool)) -ge 300 ] && [ ! -f $H ]; then touch $H; held=1; t0=$now; echo "$(date -Is) g19b: P1HOLD set (training slot allowed, waiting <= 5 min for a GPU slot for $W)" >> $PL; fi
    elif [ $held = 1 ]; then rm -f $H; held=0; echo "$(date -Is) g19b: P1HOLD removed (trainings at cap; $W waits)" >> $PL; fi
    sleep 20; done
  echo "$G $held"; }
launch() {   # launch <tag> <its> <seed>
  exec 7>tmp/s3_launch.lock; flock 7
  local T=$1 N=$2 S=$3; read G held <<< "$(handover $T)"
  [ -f $H ] || held=0; [ $held = 0 ] && { touch $H; held=1; }
  ( exec 9>$RD/.slot_gpu$G; flock 9
    ( exec 9>&- 7>&-; export $E; bash scripts/run_wfam.sh $G $T 8 $(args $N $S) >> $ST )
    for i in $(seq 1 60); do alive $T && break; sleep 5; done
    echo "$(date -Is) g19b started $T $N it seed $S GPU$G $BX/model_14497.pt (env: $E); ours on GPU$G now $(ours $G); our trainings $(ntrain)" >> $PL )
  rm -f $H; flock -u 7; exec 7>&-; return 0; }
waitend() { sleep 90; while alive $1; do sleep 60; done; sleep 20; }
if [ "$MODE0" = dry ]; then ( export $E; env | grep "^GRAM_" | sort ); for s in 2 3; do echo "seed $s args: $(args 1500 $s)"; done
  echo "teachers:"; cat tmp/teach_p1/teachers.txt; exit 0; fi
# 12-13 22:4x coordinator: 19-B seeds 2 and 3 in parallel in the two slots freed by 15-A 2p3 / 4p9 (no wait for 19-A, no smoke: switches
# = A3-d, reviewed); after both: item 18 (separate script, after review). 12-A lo -> mid -> hi after the 19-A training ends.
until [ -f tmp/G19B_GO ]; do sleep 60; done
armb() { local s=$1 T=go2w_p19b_s$1 K=P19BS$1
  grep -q "DONE G19B $K \|FAILED G19B $K " $QS && return 0
  if alive $T; then st "ADOPTED G19B $K" "$T"; else launch $T 1500 $s; st "RUNNING G19B $K" "$T 1500 it seed $s from $BX/model_14497.pt"; fi
  waitend $T; local d=$(ls -d $RUNS/*_$T | tail -1) tb=$(grep -a -c Traceback runs/_console/$T.log) m=""
  for c in model_15000.pt model_15500.pt model_15996.pt; do [ -f $d/$c ] || m="$m $c"; done
  if [ -n "$m" ] || [ $tb -ne 0 ]; then st "FAILED G19B $K" "$T missing:$m tb $tb"; return 1; fi
  reg $K $T model_15996.pt; { $PY $SC/p1b_jobs.py dev $K model_15996.pt; $PY $SC/p1b_jobs.py tc $K model_15996.pt; } > tmp/g19b_ev_$K.txt; evq tmp/g19b_ev_$K.txt
  st "DONE G19B $K" "$T model_15996.pt; $(wc -l < tmp/g19b_ev_$K.txt) eval lines queued"; }
armb 2 & sleep 150; armb 3 & wait
st "TRAINED G19B" "both unbounded arms returned"
until grep -q "RUNNING G19A" $QS && ! alive go2w_p19a; do sleep 60; done
until [ -f tmp/G12A_GO ]; do sleep 60; done   # 12-13 23:4x coordinator (item 22): 12-A held until notified
for T in go2w_p1fb_lo go2w_p1fb_mid go2w_p1fb_hi; do
  [ -f tmp/HOLD_$T ] || continue
  exec 7>tmp/s3_launch.lock; flock 7; read G held <<< "$(handover $T)"; touch $H
  rm -f tmp/HOLD_$T; echo "$(date -Is) g19b: released tmp/HOLD_$T (P1HOLD until it is up, <= 5 min)" >> $PL; st "RELEASED $T" "by g19b.sh"
  flock -u 7; exec 7>&-
  for j in $(seq 1 30); do alive $T && break; sleep 10; done; rm -f $H
  until ! alive $T && ! alive ${T}_qsmoke; do sleep 120; done; sleep 60; done
st "G19B_END" "19-B done, 12-A released after 19-A"
