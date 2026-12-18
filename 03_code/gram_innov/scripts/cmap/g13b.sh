#!/bin/bash
# 12-13 plan item 13-B (审稿后改定 B1/B2 + 复审): continue from a neighbouring model, 500 its, checkpoint every 50; switches = go2w_s1c_s2
# exactly (SPE + GRAM_FF_SETS=<target> + GRAM_SAVE_EVERY=50, seed 1, 500 its) except the start model and the target combination.
#  c2 go2w_c13b_2 (P13B2): P1SaFL 4+8 model_15996           -> 4+8+11      (no S3 dependency; first)
#  c4 go2w_c13b_4 (P13B4): G1b student go2w_p1g03_s2 15996  -> 2+3+6+11    (first)
#  c1 go2w_c13b_1 (P13B1): S3 0+1+4 go2w_s3_0p1p4 15996     -> 0+1+4+14
#  c3 go2w_c13b_3 (P13B3): P1Sg 3+4+6+11 model_15996        -> 2+3+6+11
# Starts at model_15996 -> checkpoints model_16000 (+4), 16050 ... 16450, 16495 (+499).
# Evals (mirror-pair line on the target combination, W cell, dep; P15W format): zero-round of the start model G13B0W_c<i>_<startKEY>
# (queued at start), each checkpoint G13B<ck>W_c<i>_P13B<i>, and the missing from-base points (P1Sf model_15000 / 15500 on 4+8+11;
# S3C2p3p6p11 model_15000 / 15500 on 2+3+6+11, queued when that run is done) - inserted after the 13-R / exam-1 lines.
# Gate: S3 2+3+6+11 launched (RUNNING S3 S3C2p3p6p11 or FAILED); our trainings < cap (2 while eval lines are pending, else 3); ours/GPU < 2;
# global launch lock. After all four chains are up: release the 12-A arms one by one, then the other 4 S3 arms, each when our trainings
# < cap (12-B waits for the coordinator; 12-C stays held).
# Usage: g13b.sh dry | g13b.sh zero | g13b.sh run
set -u
MODE0=$1
I=/data3/robotic_dog/lyy_ws/gram_innov; cd $I; SC=$I/scripts/cmap; RD=$I/results/ca; PL=logs_console/PAUSED_FOR_USER.txt; ST=logs_console/sp_status.log
RUNS=runs/unitree_go2w_custom; QS=results/p0/QUEUE_STATUS.txt; JF=scripts/cmap/ca_jobs_d1c.txt; H=$RD/P1HOLD
PY=/data3/robotic_dog/lyy_ws/gram_compatibility/envs/lyy_gram_smoke_py311/bin/python
SPE="GRAM_DEP_TRAIN=1 GRAM_FAULT_FAMILY=1 GRAM_FF_MODE=sets GRAM_HEAD_PEN=1 GRAM_LEGSHARE=1 GRAM_NORM_RESUME_COUNT=1 GRAM_PASSIVE_CORNER=0.30 GRAM_PASSIVE_RAND=0.2,0.5"
PRIO="_(BGSL|BPAN|BPLR|BPHPC|BMAS|BPKS|BMML|BPAVX)(_|$)|^BLW_|^G13M2_|^SUPW_|^SUPW2_|^G13W_|_P13R[012](_|$)|^G1W_P13S|^P1TW_.*_P13|^SUPW_.*_P13R"
st() { echo "$(date -Is) $1 ${2:-} ${3:-}" >> $QS; }
ours() { D1_OURS_ONLY=1 bash $SC/d1_worker.sh $1 count /dev/null; }
alive() { ps -u robotic_dog -o args= | grep -v grep | grep -q -- "--run_name $1 "; }
ntrain() { ps -u robotic_dog -o args= | grep -v grep | grep "source.train" | grep -v "timeout" | grep -c "run_name"; }
npend() { local n=0; for id in $(cut -d"|" -f1 $JF); do [ -f $RD/$id.json ] || n=$((n + 1)); done; echo $n; }
cap() { [ $(npend) -gt 0 ] && echo 2 || echo 3; }
rdir() { basename $(ls -d $RUNS/*_$1 | grep -v qsmoke | tail -1); }
args() { sed "s/--max_iterations 10000/--max_iterations 500/" tmp/pp_args.txt | sed "s/$/ --load_run $1 --checkpoint model_15996.pt/"; }
# chain | tag | key | start run tag | start key | target
CH="c2|go2w_c13b_2|P13B2|go2w_p1saFL_s1|P1SaFL|4+8+11
c4|go2w_c13b_4|P13B4|go2w_p1g03_s2|P1G03S2|2+3+6+11
c1|go2w_c13b_1|P13B1|go2w_s3_0p1p4|S3C0p1p4|0+1+4+14
c3|go2w_c13b_3|P13B3|go2w_p1sg_s1|P1Sg|2+3+6+11"
evq() { ( flock 8; $PY $SC/jobs_insert_after.py $1 $JF "$PRIO" ) 8>$JF.vrlock; }
if [ "$MODE0" = dry ]; then
  echo "$CH" | while IFS="|" read c T K SR SK TG; do echo "== $T"; ( export $SPE GRAM_FF_SETS=$TG GRAM_SAVE_EVERY=50; env | grep "^GRAM_" | sort ); echo "args: $(args $(rdir $SR))"; done; exit 0; fi
if [ "$MODE0" = zero ]; then   # zero-round lines of the start models that exist + missing from-base points on 4+8+11
  : > tmp/g13b_zero.txt
  echo "$CH" | while IFS="|" read c T K SR SK TG; do
    grep -q "^$SK|" $SC/cm_models.txt || { echo "skip $c ($SK not registered yet)"; continue; }
    $PY $SC/p1b_jobs.py p15 $SK model_15996.pt $TG | sed "s/^P15W_[^_]*_/G13B0W_${c}_/" >> tmp/g13b_zero.txt; done
  for ck in 15000 15500; do $PY $SC/p1b_jobs.py p15 P1Sf model_$ck.pt 4+8+11 | sed "s/^P15W_[^_]*_/G13BF${ck}W_f_/"; done >> tmp/g13b_zero.txt
  for id in $(cut -d"|" -f1 tmp/g13b_zero.txt); do grep -q "^$id|" $JF && sed -i "/^$id|/d" tmp/g13b_zero.txt; done
  cat tmp/g13b_zero.txt | cut -c1-120; evq tmp/g13b_zero.txt; exit 0; fi
launch() {   # launch <tag> <load_run> <env>
  until grep -q "RUNNING S3 S3C2p3p6p11\|FAILED S3 S3C2p3p6p11" $QS; do sleep 30; done
  exec 7>tmp/s3_launch.lock; flock 7
  local T=$1 LR=$2 E=$3 G="" held=0
  while true; do
    if [ $(ntrain) -lt $(cap) ]; then
      for g in 0 1; do [ $(ours $g) -lt 2 ] && { G=$g; break; }; done; [ -n "$G" ] && break
      [ -f $H ] || { touch $H; held=1; echo "$(date -Is) g13b: P1HOLD set (waiting for a GPU slot for $T)" >> $PL; }
    elif [ $held = 1 ]; then rm -f $H; held=0; echo "$(date -Is) g13b: P1HOLD removed ($T waits for a training slot)" >> $PL; fi
    sleep 20; done
  ( exec 9>$RD/.slot_gpu$G; flock 9
    ( exec 9>&- 7>&-; export $E; bash scripts/run_wfam.sh $G $T 8 $(args $LR) >> $ST )
    for i in $(seq 1 60); do alive $T && break; sleep 5; done
    echo "$(date -Is) g13b started $T 500 it GPU$G from $LR/model_15996.pt (env: $E); ours on GPU$G now $(ours $G); our trainings $(ntrain)" >> $PL )
  [ $held = 1 ] && { rm -f $H; echo "$(date -Is) g13b: P1HOLD removed (launched $T)" >> $PL; }; flock -u 7; exec 7>&-; return 0; }
waitend() { sleep 90; while alive $1; do sleep 60; done; sleep 20; }
arm() {
  local c=$1 T=$2 K=$3 SR=$4 SK=$5 TG=$6 E="$SPE GRAM_FF_SETS=$6 GRAM_SAVE_EVERY=50"
  if [ $c = c1 ]; then   # S3 0+1+4 must be done; then its zero-round line
    until grep -q "^$SK|" $SC/cm_models.txt; do sleep 60; done
    grep -q "^G13B0W_c1_" $JF || { $PY $SC/p1b_jobs.py p15 $SK model_15996.pt $TG | sed "s/^P15W_[^_]*_/G13B0W_c1_/" > tmp/g13b_z1.txt; evq tmp/g13b_z1.txt; }
  fi
  st "SMOKE_RUNNING G13B $K" "from $SR"; launch ${T}_qsmoke $(rdir $SR) "$E"; waitend ${T}_qsmoke
  local SL=runs/_console/${T}_qsmoke.log
  if [ $(grep -a -c Traceback $SL) -ne 0 ] || ! grep -a -q "Learning iteration" $SL; then st "FAILED G13B $K" "smoke ($SL)"; rm -rf $RUNS/*_${T}_qsmoke; return; fi
  rm -rf $RUNS/*_${T}_qsmoke; launch $T $(rdir $SR) "$E"; st "RUNNING G13B $K" "$T 500 it from $SR -> $TG"; waitend $T
  local d=$(ls -d $RUNS/*_$T | tail -1); local ck=$(ls $d | grep "^model_[0-9]*.pt$" | sort -t_ -k2 -n | tail -1) tb=$(grep -a -c Traceback runs/_console/$T.log)
  if [ "$ck" != model_16495.pt ] || [ $tb -ne 0 ]; then st "FAILED G13B $K" "$T ended at $ck tb $tb"; return; fi
  grep -q "^$K|" $SC/cm_models.txt || echo "$K|$T|contextual_rl|full|model_16495.pt" >> $SC/cm_models.txt
  for x in 16000 16050 16100 16150 16200 16250 16300 16350 16400 16450 16495; do
    $PY $SC/p1b_jobs.py p15 $K model_$x.pt $TG | sed "s/^P15W_[^_]*_/G13B${x}W_${c}_/"; done > tmp/g13b_ev_$K.txt
  evq tmp/g13b_ev_$K.txt
  st "DONE G13B $K" "$T model_16495.pt; $(wc -l < tmp/g13b_ev_$K.txt) eval lines queued"; }
st "QUEUED G13B" "4 chains (c2, c4 first; then c1, c3) after S3 2+3+6+11 is launched"
while IFS="|" read c T K SR SK TG; do
  arm $c $T $K $SR $SK $TG & sleep 30
  until alive ${T}_qsmoke || alive $T || grep -q "FAILED G13B $K" $QS; do sleep 20; done
done <<< "$CH"
# from-base points on 2+3+6+11 once S3 2+3+6+11 is done
( until grep -q "DONE S3 S3C2p3p6p11\|FAILED S3 S3C2p3p6p11" $QS; do sleep 120; done
  if grep -q "DONE S3 S3C2p3p6p11" $QS; then
    for ck in 15000 15500; do $PY $SC/p1b_jobs.py p15 S3C2p3p6p11 model_$ck.pt 2+3+6+11 | sed "s/^P15W_[^_]*_/G13BF${ck}W_s3_/"; done > tmp/g13b_fb3.txt
    evq tmp/g13b_fb3.txt; st "QUEUED G13B" "from-base points S3C2p3p6p11 model_15000 / 15500 on 2+3+6+11"; fi ) &
# sequencer: 12-A arms, then the other 4 S3 arms, each released when our trainings < cap
for h in go2w_p1fb_lo go2w_p1fb_mid go2w_p1fb_hi go2w_s3_0p9p12 go2w_s3_0p2p6p14 go2w_s3_0p5p6p10 go2w_s3_0p5p13p14; do
  until [ $(ntrain) -lt $(cap) ]; do sleep 60; done
  rm -f tmp/HOLD_$h; echo "$(date -Is) g13b: released tmp/HOLD_$h (our trainings $(ntrain) < cap)" >> $PL; st "RELEASED $h" "by g13b.sh"
  for i in $(seq 1 360); do { alive ${h}_qsmoke || alive $h; } && break; sleep 30; done   # strict order: wait (max 3 h) until it is up
done
wait; st "G13B_END" "all chains returned; releases done"
