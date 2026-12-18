#!/bin/bash
# 12-13 plan item 19-A (coordinator "启动 19-A", 23:xx): continue go2w_p1c_s1 (model_15996) by 7501 it to model_23496 (= 9000 it since
# BBASEX 14497) with exactly its switches + GRAM_SAVE_EVERY=500; run name go2w_p19a. Eval checkpoints (checked to exist before registering):
# model_17500 / 19000 / 20500 / 22000 (n = 3003 / 4503 / 6003 / 7503, labels 3000 / 4500 / 6000 / 7500) and model_23496 (9000); each: dev 9 +
# the G1b teacher-combo lines (P1TW, 5 lines = 10 combos), keys P19A<label>, top eval priority (jf_prio class -1).
# Slot: tmp/G15_CAP2_19A keeps g15 / g16 at 2 trainings until 19-A is up (then removed: 19-A + 15-A on 2 slots = 3).
# P1HOLD only in the start window (<= 5 min). 20-it smoke first.
set -u
I=/data3/robotic_dog/lyy_ws/gram_innov; cd $I; SC=$I/scripts/cmap; RD=$I/results/ca; JF=$SC/ca_jobs_d1c.txt
QS=results/p0/QUEUE_STATUS.txt; PL=logs_console/PAUSED_FOR_USER.txt; ST=logs_console/sp_status.log; H=$RD/P1HOLD; RUNS=runs/unitree_go2w_custom
E="GRAM_FAULT_FAMILY=1 GRAM_HEAD_PEN=1 GRAM_LEGSHARE=1 GRAM_NORM_RESUME_COUNT=1 GRAM_DEP_TRAIN=1 GRAM_PASSIVE_RAND=0.2,0.5 GRAM_PASSIVE_CORNER=0.30 GRAM_FF_MODE=kdead GRAM_TEACH_SETS=8+12;4+8;3+4+6+11;1+6+13;4+8+11 GRAM_TEACH_UPW=0.20 GRAM_SAVE_EVERY=500"
LR=2026-12-12_06-12-14_go2w_p1c_s1; LC=model_15996.pt
st() { echo "$(date -Is) $1 ${2:-} ${3:-}" >> $QS; }
ours() { D1_OURS_ONLY=1 bash $SC/d1_worker.sh $1 count /dev/null; }
alive() { ps -u robotic_dog -o args= | grep -v grep | grep -q -- "--run_name $1 "; }
args() { sed "s/--max_iterations 10000/--max_iterations $1/" tmp/pp_args.txt | sed "s/$/ --load_run $LR --checkpoint $LC/"; }
reg() { grep -q "^$1|" $SC/cm_models.txt || echo "$1|$2|contextual_rl|full|$3" >> $SC/cm_models.txt; }
start() {   # start <tag> <its>: wait for a free GPU slot (ours < 2), P1HOLD only from then until the process is up
  local T=$1 N=$2 G=""
  until [ -n "$G" ]; do for g in 0 1; do [ $(ours $g) -lt 2 ] && { G=$g; break; }; done; [ -z "$G" ] && sleep 15; done
  touch $H; echo "$(date -Is) g19a: P1HOLD set for $T (GPU$G slot free)" >> $PL
  ( exec 9>&- 7>&-; export $E; bash scripts/run_wfam.sh $G $T 8 $(args $N) >> $ST )
  for i in $(seq 1 60); do alive $T && break; sleep 5; done
  rm -f $H; echo "$(date -Is) g19a started $T $N it GPU$G $LR/$LC (env: $E); P1HOLD removed; ours on GPU$G $(ours $G)" >> $PL; }
touch tmp/G15_CAP2_19A; echo "$(date -Is) g19a: set tmp/G15_CAP2_19A (g15 / g16 at 2 trainings until 19-A is up)" >> $PL
if ! grep -q "SMOKE_DONE G19A" $QS; then
  start go2w_p19a_qsmoke 20; sleep 90; while alive go2w_p19a_qsmoke; do sleep 20; done
  L=runs/_console/go2w_p19a_qsmoke.log; it=$(grep -a "Iteration time" $L | tail -10 | grep -o "[0-9.]*s" | tr -d s | awk '{s+=$1; n++} END {if (n) printf "%.2f", s / n}')
  if [ $(grep -a -c Traceback $L) -ne 0 ] || ! grep -a -q "Learning iteration" $L; then rm -f tmp/G15_CAP2_19A; st "FAILED G19A smoke" "$L"; exit 1; fi
  rm -rf $RUNS/*_go2w_p19a_qsmoke; st "SMOKE_DONE G19A" "20 it ok, mean of last 10 iteration times ${it}s"; fi
alive go2w_p19a || { start go2w_p19a 7501; st "RUNNING G19A" "go2w_p19a 7501 it from $LR/$LC (to model_23496 = 9000 it since BBASEX)"; }
rm -f tmp/G15_CAP2_19A; echo "$(date -Is) g19a: removed tmp/G15_CAP2_19A (19-A up)" >> $PL
d=$(ls -d $RUNS/*_go2w_p19a | tail -1)
for x in 3000:model_17500.pt 4500:model_19000.pt 6000:model_20500.pt 7500:model_22000.pt 9000:model_23496.pt; do
  n=${x%%:*}; ck=${x#*:}; K=P19A$n
  grep -q "QUEUED G19A $K " $QS && continue
  while [ ! -f $d/$ck ] && alive go2w_p19a; do sleep 60; done; sleep 20
  [ -f $d/$ck ] || { st "FAILED G19A $K" "$ck not written (run ended); $(grep -a -c Traceback runs/_console/go2w_p19a.log) tracebacks"; exit 1; }
  reg $K go2w_p19a $ck
  { python3 $SC/p1b_jobs.py dev $K $ck; python3 $SC/p1b_jobs.py tc $K $ck; } > tmp/g19a_ev_$n.txt
  ( flock 8; grep -v -F -f <(cut -d"|" -f1 $JF | sed 's/$/|/') tmp/g19a_ev_$n.txt >> $JF ) 8>$JF.vrlock
  st "QUEUED G19A $K " "$ck: $(wc -l < tmp/g19a_ev_$n.txt) eval lines (dev 9 + G1b teacher combos 5)"
  ( until [ $(for id in $(cut -d"|" -f1 tmp/g19a_ev_$n.txt); do [ -f $RD/$id.json ] || echo x; done | wc -l) = 0 ]; do sleep 60; done; st "EVALDONE G19A $K" "$ck" ) &
done
wait; st "G19A_END" "all 19-A checkpoints queued and evaluated"
