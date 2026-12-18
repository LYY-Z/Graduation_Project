#!/bin/bash
# 12-13 §7.61 plan item 12 (coordinator go): 12-C then 12-A (12-B waits for S3).
# 12-C: go2w_bplainc_s1 continued from its model_15996 for 3000 its, checkpoint every 500, switches = PLAIN-CONT's (BB + LEGSHARE,
#       SAVE_EVERY 500, seed 1) -> go2w_bplc3k; dev W dep at model_16500/17000/17500/18000/18500/18995 (+504..+2999; iteration counter continues from 15996) (ids P12C<ck>W_BPLC3K_<blk>).
# 12-A: fixed small beta, no cap: switches = go2w_p1v03 without GRAM_TEACH_RHO and with GRAM_TEACH_BETA = beta x s~/3, s~, 3 s~
#       (s~ = 0.1093, median of the per-iteration [VRHO] s mean of p1v03, results/p0/p1v03_s_stats.json); seed 1, 1500 its from bbasex
#       14497 -> go2w_p1fb_lo / mid / hi (keys P1FBL / P1FBM / P1FBH); evals = G1b side-arm set (dev 9 + teacher combinations 5).
# Slot rule (coordinator): priority baseline evals > S3 > 12-C > 12-A > BLN; ours per GPU <= 2. A launch waits until no priority
# baseline eval line is pending, all 8 S3 arms are launched (RUNNING / FAILED), and our count on a GPU < 2; while waiting under those
# conditions it sets results/ca/P1HOLD (eval workers finish their current job) and removes it after the launch (logged).
# Each training: 20-it smoke first; failure -> FAILED, skipped. Eval lines go before the BLN_ block (jobs_insert.py).
# Usage: g12.sh dry | g12.sh run
set -u
MODE0=$1
I=/data3/robotic_dog/lyy_ws/gram_innov; cd $I; SC=$I/scripts/cmap; RD=$I/results/ca; PL=logs_console/PAUSED_FOR_USER.txt; ST=logs_console/sp_status.log
RUNS=runs/unitree_go2w_custom; QS=results/p0/QUEUE_STATUS.txt; JF=scripts/cmap/ca_jobs_d1c.txt; H=$RD/P1HOLD
PY=/data3/robotic_dog/lyy_ws/gram_compatibility/envs/lyy_gram_smoke_py311/bin/python
BX=2026-12-12_02-01-13_go2w_bbasex_s1
BB="GRAM_DEP_TRAIN=1 GRAM_FAULT_FAMILY=1 GRAM_FF_MODE=kdead GRAM_HEAD_PEN=1 GRAM_NORM_RESUME_COUNT=1 GRAM_PASSIVE_CORNER=0.30 GRAM_PASSIVE_RAND=0.2,0.5 GRAM_SAVE_EVERY=500"
UPW="GRAM_FF_MODE=kdead GRAM_TEACH_SETS=8+12;4+8;3+4+6+11;1+6+13;4+8+11 GRAM_TEACH_UPW=0.20"
BASE="GRAM_FAULT_FAMILY=1 GRAM_HEAD_PEN=1 GRAM_LEGSHARE=1 GRAM_NORM_RESUME_COUNT=1 GRAM_DEP_TRAIN=1 GRAM_PASSIVE_RAND=0.2,0.5 GRAM_PASSIVE_CORNER=0.30"
FB() { echo "$BASE $UPW GRAM_TEACH=$I/tmp/teach_p1 GRAM_TEACH_BETA=$1 GRAM_SAVE_EVERY=100 GRAM_TEACH_PERT=1"; }
PLC=$(basename $(ls -d $RUNS/*_go2w_bplainc_s1 | tail -1))
st() { echo "$(date -Is) $1 ${2:-} ${3:-}" >> $QS; }
ours() { D1_OURS_ONLY=1 bash $SC/d1_worker.sh $1 count /dev/null; }
alive() { ps -u robotic_dog -o args= | grep -v grep | grep -q -- "--run_name $1 "; }
prio_pending() { local n=0; for id in $(cut -d"|" -f1 $JF | grep -E "_(BGSL|BPAN|BPLR|BPHPC|BMAS|BPKS|BMML|BPAVX)(_|$)|^BLW_"); do [ -f $RD/$id.json ] || n=$((n + 1)); done; echo $n; }
s3_all_launched() { [ $(grep -c "RUNNING S3 \|FAILED S3 " $QS) -ge 8 ]; }
args() { sed "s/--max_iterations 10000/--max_iterations $1/" tmp/pp_args.txt | sed "s/$/ --load_run $2 --checkpoint $3/"; }
ARMS="go2w_p1fb_lo|P1FBL|1500|$(FB 0.03643)|$BX|model_14497.pt|model_15996.pt
go2w_p1fb_mid|P1FBM|1500|$(FB 0.1093)|$BX|model_14497.pt|model_15996.pt
go2w_p1fb_hi|P1FBH|1500|$(FB 0.3279)|$BX|model_14497.pt|model_15996.pt
go2w_bplc3k|BPLC3K|3000|$BB GRAM_LEGSHARE=1|$PLC|model_15996.pt|model_18995.pt"
if [ "$MODE0" = dry ]; then
  echo "$ARMS" | while IFS="|" read T K N E LR CK EXP; do echo "== $T"; ( export $E; env | grep "^GRAM_" | sort ); echo "args: $(args $N $LR $CK)"; done; exit 0; fi
launch() {   # launch <tag> <its> <env> <load_run> <ckpt>
  # 12-13 08:5x coordinator order: 12-A no longer waits for S3 (S3 remaining 5 now come after 12-A); 12-C waits while tmp/HOLD_<tag> exists
  until [ $(prio_pending) -eq 0 ] && [ ! -f tmp/HOLD_${1%_qsmoke} ]; do sleep 30; done   # preconditions before taking the lock
  exec 7>tmp/s3_launch.lock; flock 7   # 12-13 08:1x: one global launch lock shared with s3b.sh (no two launches decide on the same slot)
  local T=$1 N=$2 E=$3 LR=$4 CK=$5 G="" held=0
  while true; do
    if [ $(prio_pending) -eq 0 ]; then
      for g in 0 1; do [ $(ours $g) -lt 2 ] && { G=$g; break; }; done; [ -n "$G" ] && break
      [ -f $H ] || { touch $H; held=1; echo "$(date -Is) g12: P1HOLD set (waiting for a GPU slot for $T)" >> $PL; }
    fi
    sleep 20; done
  ( exec 9>$RD/.slot_gpu$G; flock 9
    ( exec 9>&- 7>&-; export $E; bash scripts/run_wfam.sh $G $T 8 $(args $N $LR $CK) >> $ST )
    for i in $(seq 1 60); do alive $T && break; sleep 5; done
    echo "$(date -Is) g12 started $T $N it GPU$G $LR/$CK (env: $E); ours on GPU$G now $(ours $G)" >> $PL )
  [ $held = 1 ] && { rm -f $H; echo "$(date -Is) g12: P1HOLD removed (launched $T)" >> $PL; }; flock -u 7; exec 7>&-; return 0; }
waitend() { sleep 90; while alive $1; do sleep 60; done; sleep 20; }
arm() {
  local T=$1 K=$2 N=$3 E=$4 LR=$5 CK=$6 EXP=$7
  st "SMOKE_RUNNING G12 $K"; launch ${T}_qsmoke 20 "$E" $LR $CK; waitend ${T}_qsmoke
  local SL=runs/_console/${T}_qsmoke.log
  if [ $(grep -a -c Traceback $SL) -ne 0 ] || ! grep -a -q "Learning iteration" $SL; then st "FAILED G12 $K" "smoke ($SL)"; rm -rf $RUNS/*_${T}_qsmoke; return; fi
  rm -rf $RUNS/*_${T}_qsmoke; launch $T $N "$E" $LR $CK; st "RUNNING G12 $K" "$T $N it"; waitend $T
  local d=$(ls -d $RUNS/*_$T | tail -1); local ck=$(ls $d | grep "^model_[0-9]*.pt$" | sort -t_ -k2 -n | tail -1) tb=$(grep -a -c Traceback runs/_console/$T.log)
  if [ "$ck" != "$EXP" ] || [ $tb -ne 0 ]; then st "FAILED G12 $K" "$T ended at $ck tb $tb"; return; fi
  grep -q "^$K|" $SC/cm_models.txt || echo "$K|$T|contextual_rl|full|$EXP" >> $SC/cm_models.txt
  if [ $K = BPLC3K ]; then
    for c in 16500 17000 17500 18000 18500 18995; do $PY $SC/p1b_jobs.py dev $K model_$c.pt | sed "s/^G1W_/P12C${c}W_/"; done > tmp/g12_ev_$K.txt
  else
    { $PY $SC/p1b_jobs.py dev $K model_15996.pt; $PY $SC/p1b_jobs.py tc $K model_15996.pt; } > tmp/g12_ev_$K.txt
  fi
  ( flock 8; $PY $SC/jobs_insert.py tmp/g12_ev_$K.txt $JF ) 8>$JF.vrlock
  st "DONE G12 $K" "$T $EXP; $(wc -l < tmp/g12_ev_$K.txt) eval lines queued"; }
st "QUEUED G12" "12-A go2w_p1fb_lo/mid/hi (after exam-1 evals), then 12-C go2w_bplc3k (held by tmp/HOLD_go2w_bplc3k)"
while IFS="|" read T K N E LR CK EXP; do
  arm $T $K $N "$E" $LR $CK $EXP & sleep 30
  until alive ${T}_qsmoke || alive $T || grep -q "FAILED G12 $K" $QS; do sleep 20; done
done <<< "$ARMS"
wait; st "G12_END" "all arms returned"
