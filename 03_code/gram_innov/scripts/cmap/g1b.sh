#!/bin/bash
# 12-12 §7.59 G1b confirmatory gate (master plan v3, branch B supplement item 10; referee cleared). From bbasex model_14497, 1500 its.
# Method M-rho = go2w_p1v03 switches exactly (A3-d switches + GRAM_TEACH_RHO=0.3, SAVE_EVERY 100), seeds 2 3 4 -> go2w_p1g03_s2/s3/s4.
# Control = go2w_p1c_s2 switches exactly (UPW only, SAVE_EVERY 100), seeds 3 4 -> go2w_p1c_s3/s4. Then side arm rho = 0.1 seed 1 (go2w_p1v01).
# Usage: g1b.sh dry   (prints the env + args each launch would use, for the diff in §7.59)
#        g1b.sh run   (launches in this order as slots free; slot priority over the eval workers via the slot flock; evals at it 1500)
set -u
MODE0=$1
I=/data3/robotic_dog/lyy_ws/gram_innov; cd $I
source <(sed -n '/^MODE=/,/^pick()/p' scripts/cmap/gpu_q45_p1b.sh | grep -v "^MODE=\|^pick()")
pick() { while true; do for g in 0 1; do [ $(ours $g) -lt 2 ] && { echo $g; return; }; done; sleep 20; done; }
A3D="$UPW GRAM_TEACH=$I/tmp/teach_p1 GRAM_TEACH_BETA=1.0 GRAM_SAVE_EVERY=500 GRAM_TEACH_PERT=1"
MR="$A3D GRAM_TEACH_RHO=0.3 GRAM_SAVE_EVERY=100"; CT="$UPW GRAM_SAVE_EVERY=100"
QS=results/p0/QUEUE_STATUS.txt; JF=scripts/cmap/ca_jobs_d1c.txt; PY=/data3/robotic_dog/lyy_ws/gram_compatibility/envs/lyy_gram_smoke_py311/bin/python
st() { echo "$(date -Is) $1 ${2:-} ${3:-}" >> $QS; }
ARMS="go2w_p1g03_s2:2:M:P1G03S2 go2w_p1g03_s3:3:M:P1G03S3 go2w_p1g03_s4:4:M:P1G03S4 go2w_p1c_s3:3:C:P1C3 go2w_p1c_s4:4:C:P1C4 go2w_p1v01:1:V:P1V01"
envof() { case $1 in M) echo "$MR";; C) echo "$CT";; V) echo "$A3D GRAM_TEACH_RHO=0.1 GRAM_SAVE_EVERY=100";; esac; }
if [ "$MODE0" = dry ]; then
  for a in $ARMS; do IFS=: read T SD K KEY <<< "$a"; E=$(envof $K)
    echo "== $T"; ( export $BASE $E; env | grep "^GRAM_" | sort ); echo "args: $(sed "s/--max_iterations 10000/--max_iterations $NIT/; s/--seed 1 /--seed $SD /" tmp/pp_args.txt) --load_run $SRC --checkpoint $BCK"; done; exit 0; fi
evq() {   # evq <KEY> <ckpt>: dev 9 + teacher-combination 5 lines, top of the jobs file
  { $PY scripts/cmap/p1b_jobs.py dev $1 $2; $PY scripts/cmap/p1b_jobs.py tc $1 $2; } > tmp/g1b_ev_$1.txt
  ( flock 8; cat tmp/g1b_ev_$1.txt $JF > $JF.tmp_g && cat $JF.tmp_g > $JF && rm -f $JF.tmp_g ) 8>$JF.vrlock
  st "EVAL_QUEUED $1" "$(wc -l < tmp/g1b_ev_$1.txt) lines $2 (top of the jobs file)"; echo "$(date -Is) G1b eval lines $1 $2 inserted at the top of $JF" >> $PL; }
arm() {   # arm <tag> <seed> <kind> <KEY>
  local T=$1 SD=$2 KEY=$4 G; G=$(pick); launch $T "$(envof $3)" $NIT $SD $G; st "RUNNING G1B $KEY" "$T seed $SD GPU$G"
  sleep 120; while alive $T; do sleep 120; done; sleep 30
  local d=$(ls -d $RUNS/*_$T | tail -1); local ck=$(ls $d | grep "^model_[0-9]*.pt$" | sort -t_ -k2 -n | tail -1) tb=$(grep -a -c Traceback runs/_console/$T.log)
  if [ "$ck" != model_15996.pt ] || [ $tb -ne 0 ]; then st "FAILED G1B $KEY" "$T ended at $ck tb $tb"; return; fi
  grep -q "^$KEY|" scripts/cmap/cm_models.txt || echo "$KEY|$T|contextual_rl|full|model_15996.pt" >> scripts/cmap/cm_models.txt
  st "DONE G1B $KEY" "$T model_15996.pt"; evq $KEY model_15996.pt; }
st "QUEUED G1B" "5 gate runs (method rho 0.3 s2-s4, control s3-s4) then side arm rho 0.1; slot priority over evals"
for a in $ARMS; do IFS=: read T SD K KEY <<< "$a"
  # launch strictly in order: wait until the previous arm's python is up before picking a slot for the next
  arm $T $SD $K $KEY & sleep 30; until alive $T || grep -q "FAILED G1B $KEY" $QS; do sleep 20; done; done
wait; st "G1B_END" "all arms returned"
