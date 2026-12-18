#!/bin/bash
# 12-13 plan item 14 (13-R; coordinator "启动 13-R": launch as soon as the preconditions hold). 3 arms, 1500 its from bbasex 14497, seed 1:
#  R1 go2w_p1ar_r1 (P13R1): G1b method switches (go2w_p1g03_s2) + teach on the 10 original combos AND the list L (GRAM_TEACH_LIST), rho 0.3;
#  R2 go2w_p1ar_r2 (P13R2): same sampling, imitation only on the original 10 combos;
#  R0 go2w_p1ar_r0 (P13R0): same sampling, UPW only (no teacher).
#  Sampling (all three): teacher area 20 % of faulted episodes = GRAM_TEACH_UPW 0.10 over the original 10 combos + GRAM_TEACH_UPW2 0.10
#  over L and its mirrors (GRAM_TEACH_UPW_LIST). Allowed differences vs go2w_p1g03_s2: list, sampling shares, seed.
#  Preconditions (checked here): results/p0/p1_reach_sup.json complete, L >= 12, no mirror clash; tmp/G13R_GO exists (set by hand after
#  L / L* are written into the main record and the dry diff is checked). Unit tests: ut_ar.py (all pass 12-13).
#  Slots: global launch lock; our trainings <= 2 while any eval line is pending, else <= 3 (coordinator 12-13 steady state "2 + 2");
#  R1, R0 first, R2 when one of them has ended. Each arm: 20-it smoke first (R1's smoke
#  = the 20-it trial run: needs the [TEACH-LIST] and the [UPW] UPW2 lines and no traceback). After all three are up and fewer than 3 of our
#  trainings run: remove tmp/HOLD_S3REST (S3 2+3+6+11 next). Evals per arm: SUPW lines (all 54 supersets, own side, same robots as step 1),
#  the 5 teacher-combination mirror-pair lines (P1TW_<k>_<KEY>), dev 9; inserted after the 13-S / exam-1 lines.
# Usage: g13r.sh dry | g13r.sh run
set -u
MODE0=$1
I=/data3/robotic_dog/lyy_ws/gram_innov; cd $I; SC=$I/scripts/cmap; RD=$I/results/ca; PL=logs_console/PAUSED_FOR_USER.txt; ST=logs_console/sp_status.log
RUNS=runs/unitree_go2w_custom; QS=results/p0/QUEUE_STATUS.txt; JF=scripts/cmap/ca_jobs_d1c.txt; H=$RD/P1HOLD
PY=/data3/robotic_dog/lyy_ws/gram_compatibility/envs/lyy_gram_smoke_py311/bin/python
BX=2026-12-12_02-01-13_go2w_bbasex_s1
BASE="GRAM_FAULT_FAMILY=1 GRAM_HEAD_PEN=1 GRAM_LEGSHARE=1 GRAM_NORM_RESUME_COUNT=1 GRAM_DEP_TRAIN=1 GRAM_PASSIVE_RAND=0.2,0.5 GRAM_PASSIVE_CORNER=0.30"
SJ=results/p0/p1_reach_sup.json
TL=$($PY -c "import json; print(json.load(open('$SJ'))['ALL']['teach_list'])" 2>/dev/null); UL=$($PY -c "import json; print(json.load(open('$SJ'))['ALL']['upw_list'])" 2>/dev/null)
SETS="8+12;4+8;3+4+6+11;1+6+13;4+8+11"
UPW="GRAM_FF_MODE=kdead GRAM_TEACH_SETS=$SETS GRAM_TEACH_UPW=0.10 GRAM_TEACH_UPW2=0.10 GRAM_TEACH_UPW_LIST=$UL"
MR="$BASE $UPW GRAM_TEACH=$I/tmp/teach_p1 GRAM_TEACH_BETA=1.0 GRAM_TEACH_PERT=1 GRAM_TEACH_RHO=0.3 GRAM_SAVE_EVERY=100"
CT="$BASE $UPW GRAM_SAVE_EVERY=100"
PRIO="_(BGSL|BPAN|BPLR|BPHPC|BMAS|BPKS|BMML|BPAVX)(_|$)|^BLW_|^G13M2_|^SUPW_|^G13W_"
st() { echo "$(date -Is) $1 ${2:-} ${3:-}" >> $QS; }
ours() { D1_OURS_ONLY=1 bash $SC/d1_worker.sh $1 count /dev/null; }
alive() { ps -u robotic_dog -o args= | grep -v grep | grep -q -- "--run_name $1 "; }
npend() { local n=0; for id in $(cut -d"|" -f1 $JF); do [ -f $RD/$id.json ] || n=$((n + 1)); done; echo $n; }
cap() { [ $(npend) -gt 0 ] && echo 2 || echo 3; }   # 12-13 coordinator: steady state 2 trainings + 2 eval slots; 3 trainings only when no eval line is pending
ntrain() { ps -u robotic_dog -o args= | grep -v grep | grep "source.train" | grep -v "timeout" | grep -c "run_name"; }
args() { sed "s/--max_iterations 10000/--max_iterations $1/; s/--seed 1 /--seed $2 /" tmp/pp_args.txt | sed "s/$/ --load_run $BX --checkpoint model_14497.pt/"; }
ARMS="go2w_p1ar_r1|P13R1|1|$MR GRAM_TEACH_LIST=$TL
go2w_p1ar_r0|P13R0|1|$CT"   # 12-13 13:1x coordinator: R2 cancelled (L* = 6 < 8 -> (ii) unreadable by the pre-written rule; R2 only serves (ii))
if [ "$MODE0" = dry ]; then
  echo "$ARMS" | while IFS="|" read T K SD E; do echo "== $T"; ( export $E; env | grep "^GRAM_" | sort ); echo "args: $(args 1500 $SD)"; done; exit 0; fi
launch() {   # launch <tag> <its> <seed> <env>
  exec 7>tmp/s3_launch.lock; flock 7
  local T=$1 N=$2 SD=$3 E=$4 G="" held=0
  while true; do
    if [ $(ntrain) -lt $(cap) ]; then
      for g in 0 1; do [ $(ours $g) -lt 2 ] && { G=$g; break; }; done; [ -n "$G" ] && break
      # a training slot is allowed but evals fill the GPUs: hold the eval workers (they finish their current job)
      [ -f $H ] || { touch $H; held=1; echo "$(date -Is) g13r: P1HOLD set (waiting for a GPU slot for $T)" >> $PL; }
    elif [ $held = 1 ]; then rm -f $H; held=0; echo "$(date -Is) g13r: P1HOLD removed (3 trainings running; $T waits)" >> $PL; fi
    sleep 20; done
  ( exec 9>$RD/.slot_gpu$G; flock 9
    ( exec 9>&- 7>&-; export $E; bash scripts/run_wfam.sh $G $T 8 $(args $N $SD) >> $ST )
    for i in $(seq 1 60); do alive $T && break; sleep 5; done
    echo "$(date -Is) g13r started $T $N it seed $SD GPU$G $BX/model_14497.pt (env: $E); ours on GPU$G now $(ours $G); our trainings $(ntrain)" >> $PL )
  [ $held = 1 ] && { rm -f $H; echo "$(date -Is) g13r: P1HOLD removed (launched $T)" >> $PL; }; flock -u 7; exec 7>&-; return 0; }
waitend() { sleep 90; while alive $1; do sleep 60; done; sleep 20; }
arm() {
  local T=$1 K=$2 SD=$3 E=$4
  st "SMOKE_RUNNING G13R $K"; launch ${T}_qsmoke 20 $SD "$E"; waitend ${T}_qsmoke
  local SL=runs/_console/${T}_qsmoke.log
  if [ $(grep -a -c Traceback $SL) -ne 0 ] || ! grep -a -q "Learning iteration" $SL || ! grep -a -q "GRAM_TEACH_UPW2=0.1" $SL || \
     { [ $K = P13R1 ] && ! grep -a -q "\[TEACH-LIST\]" $SL; }; then st "FAILED G13R $K" "smoke ($SL)"; rm -rf $RUNS/*_${T}_qsmoke; return; fi
  [ $K = P13R1 ] && { grep -a "\[TEACH-LIST\]\|\[UPW\]\|\[TEACH\]" $SL | head -8 > results/p0/g13r_trial.txt; st "TRIAL_OK G13R P13R1" "20-it trial run passed (results/p0/g13r_trial.txt)"; }
  rm -rf $RUNS/*_${T}_qsmoke; launch $T 1500 $SD "$E"; st "RUNNING G13R $K" "$T 1500 it seed $SD"; waitend $T
  local d=$(ls -d $RUNS/*_$T | tail -1); local ck=$(ls $d | grep "^model_[0-9]*.pt$" | sort -t_ -k2 -n | tail -1) tb=$(grep -a -c Traceback runs/_console/$T.log)
  if [ "$ck" != model_15996.pt ] || [ $tb -ne 0 ]; then st "FAILED G13R $K" "$T ended at $ck tb $tb"; return; fi
  grep -q "^$K|" $SC/cm_models.txt || echo "$K|$T|contextual_rl|full|model_15996.pt" >> $SC/cm_models.txt
  { $PY $SC/p1_reach_sup.py jobs | grep "^SUPW_[a-zA-Z]*_P1SbFL|\|^SUPW_aFL_P1SaFL|\|^SUPW_m_P1Sm|\|^SUPW_f_P1Sf|" | sed "s/^\(SUPW_[a-zA-Z]*\)_P1S[a-zA-Z]*|ca|P1S[a-zA-Z]*|/\1_$K|ca|$K|/";
    $PY $SC/p1b_jobs.py tc $K model_15996.pt; $PY $SC/p1b_jobs.py dev $K model_15996.pt
    # closure denominators (plan item 14 已知局限): the 4 teachers re-evaluated on their supersets with eval seed 2, queued once with R1
    [ $K = P13R1 ] && $PY $SC/p1_reach_sup.py jobs | grep "^SUPW_bFL_P1SbFL|\|^SUPW_aFL_P1SaFL|\|^SUPW_m_P1Sm|\|^SUPW_f_P1Sf|" | sed "s/^SUPW_/SUPW2_/; s/--checkpoint model_15996.pt|/--checkpoint model_15996.pt --seed 2|/"; } > tmp/g13r_ev_$K.txt
  ( flock 8; $PY $SC/jobs_insert_after.py tmp/g13r_ev_$K.txt $JF "$PRIO" ) 8>$JF.vrlock
  st "DONE G13R $K" "$T model_15996.pt; $(wc -l < tmp/g13r_ev_$K.txt) eval lines queued after the exam-1 lines"; }
# preconditions
[ -n "$TL" ] && [ -n "$UL" ] || { st "BLOCKED G13R" "no list in $SJ"; exit 1; }
v=$($PY -c "import json; a=json.load(open('$SJ')); A=a['ALL']; print('MISSING' if a['missing'] else ('SMALL' if not A['L_ge_12'] else ('CLASH' if A['clash'] else 'OK')))")
[ $v = OK ] || { st "BLOCKED G13R" "precondition $v ($SJ)"; exit 1; }
until [ -f tmp/G13R_GO ]; do sleep 30; done
st "QUEUED G13R" "L / L* in the main record; arms R1 / R0 (R2 cancelled by the coordinator)"
while IFS="|" read T K SD E; do
  arm $T $K $SD "$E" & sleep 30
  until alive ${T}_qsmoke || alive $T || grep -q "FAILED G13R $K" $QS; do sleep 20; done
  [ $K = P13R1 ] && { until grep -q "TRIAL_OK G13R P13R1\|FAILED G13R P13R1" $QS; do sleep 20; done; grep -q "FAILED G13R P13R1" $QS && { st "BLOCKED G13R" "R1 trial run failed; R0 / R2 not launched"; wait; exit 1; }; }
done <<< "$ARMS"
until { alive go2w_p1ar_r1 || grep -q "FAILED G13R P13R1" $QS; } && { alive go2w_p1ar_r0 || grep -q "FAILED G13R P13R0" $QS; }; do sleep 30; done
until [ $(ntrain) -lt $(cap) ]; do sleep 60; done
rm -f tmp/HOLD_S3REST; echo "$(date -Is) g13r: removed tmp/HOLD_S3REST (our trainings $(ntrain) < cap $(cap); S3 2+3+6+11 next)" >> $PL; st "RELEASED S3REST" "by g13r.sh"
wait; st "G13R_END" "all arms returned"
