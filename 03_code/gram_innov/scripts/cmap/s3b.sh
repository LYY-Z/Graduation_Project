#!/bin/bash
# 12-13 08:1x s3b.sh = s3.sh with ONE global launch lock (tmp/s3_launch.lock: the cap check, the launch and the record of the GPU happen
# under it, so parallel arms cannot both take the same free slot) and adoption of the arms already started by s3.sh (running runs are
# waited for; passed smokes go straight to the run). s3.sh was stopped at 08:1x after a launch race.
# 12-13 §7.60 S3 (coordinator go after reading S1/S2): 8 single-combination specialists on the classes drawn before S1
# (results/p0/s3_draw.json), 1500 its from bbasex model_14497, seed 1, switches = the S1 retrained specialists (go2w_s1c_*) except the
# combination and GRAM_SAVE_EVERY 500 (coordinator: checkpoint every 500). 20-it smoke first, failure -> FAILED, skipped.
# GPU rule: while any of the priority baseline eval lines (BGSL BPAN BPLR BPHPC BMAS BPKS BMML BPAVX BLW_) is pending, at most 1 S3
# training per GPU; afterwards up to 2 (our total per GPU always <= 2). To get a slot past the back-to-back eval workers the launcher
# sets results/ca/P1HOLD only while it waits for a free slot and removes it right after the launch (logged).
# Evals: own combination + mirror, 1000 robots, MIRPAIR, W dep, model_15996 -> S3W_<combo>_<KEY>; base lines S3W_<combo>_BBASEX queued now.
# Usage: s3.sh dry | s3.sh run
set -u
MODE0=$1
I=/data3/robotic_dog/lyy_ws/gram_innov; cd $I; SC=$I/scripts/cmap; RD=$I/results/ca; PL=logs_console/PAUSED_FOR_USER.txt; ST=logs_console/sp_status.log
RUNS=runs/unitree_go2w_custom; QS=results/p0/QUEUE_STATUS.txt; JF=scripts/cmap/ca_jobs_d1c.txt; H=$RD/P1HOLD
PY=/data3/robotic_dog/lyy_ws/gram_compatibility/envs/lyy_gram_smoke_py311/bin/python
BX=2026-12-12_02-01-13_go2w_bbasex_s1
SPE="GRAM_DEP_TRAIN=1 GRAM_FAULT_FAMILY=1 GRAM_FF_MODE=sets GRAM_HEAD_PEN=1 GRAM_LEGSHARE=1 GRAM_NORM_RESUME_COUNT=1 GRAM_PASSIVE_CORNER=0.30 GRAM_PASSIVE_RAND=0.2,0.5"
COMBOS="6+9+14 0+1+4 0+9+12 6+14+15 2+3+6+11 0+2+6+14 0+5+6+10 0+5+13+14"
GF=tmp/s3_gpu; touch $GF
st() { echo "$(date -Is) $1 ${2:-} ${3:-}" >> $QS; }
ours() { D1_OURS_ONLY=1 bash $SC/d1_worker.sh $1 count /dev/null; }
alive() { ps -u robotic_dog -o args= | grep -v grep | grep -q -- "--run_name $1 "; }
s3on() { local n=0; while read t g; do [ "$g" = "$1" ] && alive $t && n=$((n + 1)); done < $GF; echo $n; }
prio_pending() { local n=0; for id in $(cut -d"|" -f1 $JF | grep -E "_(BGSL|BPAN|BPLR|BPHPC|BMAS|BPKS|BMML|BPAVX)(_|$)|^BLW_"); do [ -f $RD/$id.json ] || n=$((n + 1)); done; echo $n; }
envof() { echo "$SPE GRAM_FF_SETS=$1 GRAM_SAVE_EVERY=500"; }
args() { sed "s/--max_iterations 10000/--max_iterations $2/; s/--seed 1 /--seed 1 /" tmp/pp_args.txt | sed "s/$/ --load_run $BX --checkpoint model_14497.pt/"; }
if [ "$MODE0" = dry ]; then
  for c in $COMBOS; do echo "== go2w_s3_${c//+/p}"; ( export $(envof $c); env | grep "^GRAM_" | sort ); echo "args: $(args $c 1500)"; done; exit 0; fi
launch() {   # launch <tag> <its> <combo>: under the global launch lock, wait for a GPU with s3 < allowed and ours < 2, then start
  # 12-13 coordinator queue order (exam-1 evals > 13-S > 12-A > S3 remaining 5 > 13-B > 12-B > 12-C): no new S3 launch while
  # tmp/HOLD_S3REST exists (released by hand once 13-S and 12-A are launched); checked before taking the lock
  while [ -f tmp/HOLD_S3REST ] || [ -f tmp/HOLD_${1%_qsmoke} ]; do sleep 30; done   # also a per-arm hold tmp/HOLD_<tag> (12-13 09:0x)
  exec 7>tmp/s3_launch.lock; flock 7
  local T=$1 N=$2 c=$3 G="" held=0
  while true; do
    local cap=2; [ $(prio_pending) -gt 0 ] && cap=1
    for g in 0 1; do [ $(s3on $g) -lt $cap ] && [ $(ours $g) -lt 2 ] && { G=$g; break; }; done; [ -n "$G" ] && break
    local want=0; for g in 0 1; do [ $(s3on $g) -lt $cap ] && want=1; done
    if [ $want = 1 ] && [ ! -f $H ]; then touch $H; held=1; echo "$(date -Is) s3: P1HOLD set (waiting for a GPU slot for $T)" >> $PL; fi
    sleep 20; done
  ( exec 9>$RD/.slot_gpu$G; flock 9
    ( exec 9>&- 7>&-; export $(envof $c); bash scripts/run_wfam.sh $G $T 8 $(args $c $N) >> $ST )
    for i in $(seq 1 60); do alive $T && break; sleep 5; done
    echo "$T $G" >> $GF
    echo "$(date -Is) s3 started $T $N it GPU$G $BX/model_14497.pt (env: $(envof $c)); ours on GPU$G now $(ours $G)" >> $PL )
  [ $held = 1 ] && { rm -f $H; echo "$(date -Is) s3: P1HOLD removed (launched $T)" >> $PL; }; flock -u 7; exec 7>&-; return 0; }
waitend() { sleep 90; while alive $1; do sleep 60; done; sleep 20; }
arm() {   # arm <combo> <state: full | go (smoke passed) | adopt (run already running)>
  local c=$1 T=go2w_s3_${1//+/p} K=S3C${1//+/p} S=$2
  if [ $S = full ]; then
    st "SMOKE_RUNNING S3 $K"; launch ${T}_qsmoke 20 $c; waitend ${T}_qsmoke
    local SL=runs/_console/${T}_qsmoke.log
    if [ $(grep -a -c Traceback $SL) -ne 0 ] || ! grep -a -q "Learning iteration" $SL; then st "FAILED S3 $K" "smoke ($SL)"; rm -rf $RUNS/*_${T}_qsmoke; return; fi
    rm -rf $RUNS/*_${T}_qsmoke
  fi
  if [ $S != adopt ]; then launch $T 1500 $c; st "RUNNING S3 $K" "$T 1500 it"; fi
  waitend $T
  local d=$(ls -d $RUNS/*_$T | tail -1); local ck=$(ls $d | grep "^model_[0-9]*.pt$" | sort -t_ -k2 -n | tail -1) tb=$(grep -a -c Traceback runs/_console/$T.log)
  if [ "$ck" != model_15996.pt ] || [ $tb -ne 0 ]; then st "FAILED S3 $K" "$T ended at $ck tb $tb"; return; fi
  grep -q "^$K|" $SC/cm_models.txt || echo "$K|$T|contextual_rl|full|model_15996.pt" >> $SC/cm_models.txt
  $PY $SC/p1b_jobs.py p15 $K model_15996.pt $c | sed "s/^P15W_/S3W_/" > tmp/s3_ev_$K.txt
  ( flock 8; $PY $SC/jobs_insert.py tmp/s3_ev_$K.txt $JF ) 8>$JF.vrlock
  st "DONE S3 $K" "$T model_15996.pt; eval line queued"; }
st "S3B_START" "s3b.sh (global launch lock; HOLD_S3REST gate since 12-13 08:5x); adopted 6+9+14 0+1+4 6+14+15 (running), 0+9+12 2+3+6+11 (smoke passed)"
for cs in 6+9+14:adopt 0+1+4:adopt 6+14+15:adopt 0+9+12:go 2+3+6+11:go 0+2+6+14:full 0+5+6+10:full 0+5+13+14:full; do
  arm ${cs%%:*} ${cs#*:} & sleep 5
done
wait; st "S3_END" "all arms returned"
