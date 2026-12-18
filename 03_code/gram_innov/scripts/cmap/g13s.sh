#!/bin/bash
# 12-13 plan item 13-S (coordinator "启动" after 3 review rounds; "复审后再改定" overrides): short vs long teachers, 3 arms, 1500 its from bbasex 14497.
#  teachers = the 5 S1 re-train combinations 2+6+8+13 0+1+4+14 0+5+8+14 8+12 3+4+6+11 + mirrors (mirrors by TeachLoss, as G1b).
#  go2w_p1st_short (P13SS): switches = go2w_p1g03_s2 exactly except teacher set, teacher checkpoints (tmp/teach_13short: go2w_s1c_<x>
#                           model_14700 = +203) and seed 1.
#  go2w_p1st_long  (P13SL): same, teachers tmp/teach_13long (+1499: P15S1-3 model_15996, P1SbFL, P1Sg model_15996), seed 1.
#  go2w_p1st_ctrl  (P13SC): switches = go2w_p1c_s1 exactly except the teacher-combination sampling set (seed 1; coordinator 12-13: all 3 arms seed 1).
#  Precondition: P1-12 mirror check of all 10 teachers passed (results/p0/g13_mir.json "final"); a FAIL -> BLOCKED, nothing launched.
#  Slots: global launch lock tmp/s3_launch.lock; at most 3 of our trainings at once (evals keep >= 1 slot); ours per GPU <= 2;
#  P1HOLD while waiting for a slot. Each arm: 20-it smoke first. Evals (dev 9 + the 5 teacher combinations with mirror pairs,
#  G13W_<combo>_<KEY>) go right after the last exam-1 baseline line. After all 3 arms are launched: release S3 2+3+6+11
#  (tmp/HOLD_go2w_s3_2p3p6p11) as soon as fewer than 3 of our trainings run.
# Usage: g13s.sh dry | g13s.sh run
set -u
MODE0=$1
I=/data3/robotic_dog/lyy_ws/gram_innov; cd $I; SC=$I/scripts/cmap; RD=$I/results/ca; PL=logs_console/PAUSED_FOR_USER.txt; ST=logs_console/sp_status.log
RUNS=runs/unitree_go2w_custom; QS=results/p0/QUEUE_STATUS.txt; JF=scripts/cmap/ca_jobs_d1c.txt; H=$RD/P1HOLD
PY=/data3/robotic_dog/lyy_ws/gram_compatibility/envs/lyy_gram_smoke_py311/bin/python
BX=2026-12-12_02-01-13_go2w_bbasex_s1
BASE="GRAM_FAULT_FAMILY=1 GRAM_HEAD_PEN=1 GRAM_LEGSHARE=1 GRAM_NORM_RESUME_COUNT=1 GRAM_DEP_TRAIN=1 GRAM_PASSIVE_RAND=0.2,0.5 GRAM_PASSIVE_CORNER=0.30"
SETS="2+6+8+13;0+1+4+14;0+5+8+14;8+12;3+4+6+11"; COMBOS="2+6+8+13,0+1+4+14,0+5+8+14,8+12,3+4+6+11"
UPW="GRAM_FF_MODE=kdead GRAM_TEACH_SETS=$SETS GRAM_TEACH_UPW=0.20"
MR() { echo "$BASE $UPW GRAM_TEACH=$I/tmp/$1 GRAM_TEACH_BETA=1.0 GRAM_TEACH_PERT=1 GRAM_TEACH_RHO=0.3 GRAM_SAVE_EVERY=100"; }
CT="$BASE $UPW GRAM_SAVE_EVERY=100"
PRIO="_(BGSL|BPAN|BPLR|BPHPC|BMAS|BPKS|BMML|BPAVX)(_|$)|^BLW_|^G13M2_"
st() { echo "$(date -Is) $1 ${2:-} ${3:-}" >> $QS; }
ours() { D1_OURS_ONLY=1 bash $SC/d1_worker.sh $1 count /dev/null; }
alive() { ps -u robotic_dog -o args= | grep -v grep | grep -q -- "--run_name $1 "; }
ntrain() { ps -u robotic_dog -o args= | grep -v grep | grep "source.train" | grep -v "timeout" | grep -c "run_name"; }
args() { sed "s/--max_iterations 10000/--max_iterations $1/; s/--seed 1 /--seed $2 /" tmp/pp_args.txt | sed "s/$/ --load_run $BX --checkpoint model_14497.pt/"; }
ARMS="go2w_p1st_short|P13SS|1|$(MR teach_13short)
go2w_p1st_long|P13SL|1|$(MR teach_13long)
go2w_p1st_ctrl|P13SC|1|$CT"
if [ "$MODE0" = dry ]; then
  echo "$ARMS" | while IFS="|" read T K SD E; do echo "== $T"; ( export $E; env | grep "^GRAM_" | sort ); echo "args: $(args 1500 $SD)"; done; exit 0; fi
launch() {   # launch <tag> <its> <seed> <env>
  exec 7>tmp/s3_launch.lock; flock 7
  local T=$1 N=$2 SD=$3 E=$4 G="" held=0
  while true; do
    if [ $(ntrain) -lt 3 ]; then
      for g in 0 1; do [ $(ours $g) -lt 2 ] && { G=$g; break; }; done; [ -n "$G" ] && break
      # a training slot is allowed but evals fill the GPUs: hold the eval workers (they finish their current job)
      [ -f $H ] || { touch $H; held=1; echo "$(date -Is) g13s: P1HOLD set (waiting for a GPU slot for $T)" >> $PL; }
    elif [ $held = 1 ]; then rm -f $H; held=0; echo "$(date -Is) g13s: P1HOLD removed (3 trainings running; $T waits)" >> $PL; fi
    sleep 20; done
  ( exec 9>$RD/.slot_gpu$G; flock 9
    ( exec 9>&- 7>&-; export $E; bash scripts/run_wfam.sh $G $T 8 $(args $N $SD) >> $ST )
    for i in $(seq 1 60); do alive $T && break; sleep 5; done
    echo "$(date -Is) g13s started $T $N it seed $SD GPU$G $BX/model_14497.pt (env: $E); ours on GPU$G now $(ours $G); our trainings $(ntrain)" >> $PL )
  [ $held = 1 ] && { rm -f $H; echo "$(date -Is) g13s: P1HOLD removed (launched $T)" >> $PL; }; flock -u 7; exec 7>&-; return 0; }
waitend() { sleep 90; while alive $1; do sleep 60; done; sleep 20; }
arm() {
  local T=$1 K=$2 SD=$3 E=$4
  st "SMOKE_RUNNING G13S $K"; launch ${T}_qsmoke 20 $SD "$E"; waitend ${T}_qsmoke
  local SL=runs/_console/${T}_qsmoke.log
  if [ $(grep -a -c Traceback $SL) -ne 0 ] || ! grep -a -q "Learning iteration" $SL; then st "FAILED G13S $K" "smoke ($SL)"; rm -rf $RUNS/*_${T}_qsmoke; return; fi
  rm -rf $RUNS/*_${T}_qsmoke; launch $T 1500 $SD "$E"; st "RUNNING G13S $K" "$T 1500 it seed $SD"; waitend $T
  local d=$(ls -d $RUNS/*_$T | tail -1); local ck=$(ls $d | grep "^model_[0-9]*.pt$" | sort -t_ -k2 -n | tail -1) tb=$(grep -a -c Traceback runs/_console/$T.log)
  if [ "$ck" != model_15996.pt ] || [ $tb -ne 0 ]; then st "FAILED G13S $K" "$T ended at $ck tb $tb"; return; fi
  grep -q "^$K|" $SC/cm_models.txt || echo "$K|$T|contextual_rl|full|model_15996.pt" >> $SC/cm_models.txt
  { $PY $SC/p1b_jobs.py dev $K model_15996.pt; $PY $SC/p1b_jobs.py p15 $K model_15996.pt $COMBOS | sed "s/^P15W_/G13W_/"; } > tmp/g13s_ev_$K.txt
  ( flock 8; $PY $SC/jobs_insert_after.py tmp/g13s_ev_$K.txt $JF "$PRIO" ) 8>$JF.vrlock
  st "DONE G13S $K" "$T model_15996.pt; $(wc -l < tmp/g13s_ev_$K.txt) eval lines queued after the exam-1 lines"; }
# precondition: mirror check
while true; do
  $PY $SC/g13_mir.py --out results/p0/g13_mir.json > /dev/null 2>&1
  v=$($PY -c "import json; f=json.load(open('results/p0/g13_mir.json'))['final']; print('FAIL' if any(s.startswith('FAIL') for s in f.values()) else ('PENDING' if any(s.startswith('pending') for s in f.values()) else 'PASS'))")
  [ $v = PASS ] && break
  [ $v = FAIL ] && { st "BLOCKED G13S" "P1-12 mirror check failed (results/p0/g13_mir.json); nothing launched"; exit 1; }
  sleep 60; done
st "QUEUED G13S" "mirror check passed (results/p0/g13_mir.json); 3 arms short / long / ctrl"
while IFS="|" read T K SD E; do
  arm $T $K $SD "$E" & sleep 30
  until alive ${T}_qsmoke || alive $T || grep -q "FAILED G13S $K" $QS; do sleep 20; done
done <<< "$ARMS"
# after all three 1500-it runs are up: release S3 2+3+6+11 once fewer than 3 of our trainings run
until { alive go2w_p1st_short || grep -q "FAILED G13S P13SS" $QS; } && { alive go2w_p1st_long || grep -q "FAILED G13S P13SL" $QS; } && { alive go2w_p1st_ctrl || grep -q "FAILED G13S P13SC" $QS; }; do sleep 30; done
until [ $(ntrain) -lt 3 ]; do sleep 60; done
rm -f tmp/HOLD_go2w_s3_2p3p6p11; echo "$(date -Is) g13s: released tmp/HOLD_go2w_s3_2p3p6p11 (our trainings $(ntrain) < 3)" >> $PL; st "RELEASED S3 S3C2p3p6p11" "by g13s.sh"
wait; st "G13S_END" "all arms returned"
