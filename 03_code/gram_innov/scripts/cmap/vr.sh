#!/bin/bash
# 12-12 §7.58 V-rho (master plan v3, branch B supplement item 9; referee cleared). A3-d's exact switches (gpu_q49_a3d.sh) + GRAM_TEACH_RHO.
# 1) two 20-it smokes from bbasex model_14497 at once: rho = inf (compared with A3-d's log) and rho = 1 (capped arm runs clean, logs present).
# 2) gate (coordinator numbers): rho=inf [TEACH] it 14500 imitation distance within 10.12 +- 10 % ([9.108, 11.132]) and lr at it 14500
#    at the 1e-5 level (< 1e-4); both smokes tb 0, reach it 14516, [VRHO] lines present; rho=1 smoke has s < 1 at least once.
#    Gate failed -> nothing launched, status written, exit.
# 3) runs go2w_p1v03 / go2w_p1v1 / go2w_p1v3 (rho 0.3 / 1 / 3), seed 1, 1500 its, checkpoints every 100 its; placeholders in tmp/qrun keep
#    the group-4/5 baseline pipelines waiting (they start only when < 3 pipelines); slot priority over the eval workers via the slot flock.
# 4) evals as A3-d: dev W dep 9 lines + 5 teacher-combination lines at model_15000 / 15500 / 15996, inserted at the TOP of ca_jobs_d1c.txt
#    as soon as each checkpoint exists (ids G1D15000W_ / G1D15500W_ / G1W_ and P1TD15000_ / P1TD15500_ / P1TW_, keys P1V03 / P1V1 / P1V3).
set -u
I=/data3/robotic_dog/lyy_ws/gram_innov; cd $I
source <(sed -n '/^MODE=/,/^pick()/p' scripts/cmap/gpu_q45_p1b.sh | grep -v "^MODE=\|^pick()")
pick() { while true; do for g in 0 1; do [ $(ours $g) -lt 2 ] && { echo $g; return; }; done; sleep 30; done; }
A3D="$UPW GRAM_TEACH=$I/tmp/teach_p1 GRAM_TEACH_BETA=1.0 GRAM_SAVE_EVERY=500 GRAM_TEACH_PERT=1"
QS=results/p0/QUEUE_STATUS.txt; QD=tmp/qrun; JF=scripts/cmap/ca_jobs_d1c.txt; PY=/data3/robotic_dog/lyy_ws/gram_compatibility/envs/lyy_gram_smoke_py311/bin/python
st() { echo "$(date -Is) $1 $2 ${3:-}" >> $QS; }
touch $QD/VR03 $QD/VR1 $QD/VR3
st "QUEUED V-RHO" "smokes rho=inf and rho=1 first; placeholders VR03/VR1/VR3 in tmp/qrun hold the baseline pipelines"
smoke() {   # smoke <tag> <rho>
  local SM=$1 G; G=$(pick); launch $SM "$A3D GRAM_TEACH_RHO=$2" 20 1 $G; local L=runs/_console/$SM.log
  sleep 90; while alive $SM; do sleep 30; done; sleep 10; cp $L logs_console/${SM}_full.log; rm -rf $RUNS/*_$SM $I/cache/kit/$SM
  echo "$(date -Is) V-rho smoke $SM ended, console log kept as logs_console/${SM}_full.log, run dir deleted" >> $PL; }
smoke go2w_vrinf_smoke inf & sleep 60; smoke go2w_vr1_smoke 1 & wait
LI=logs_console/go2w_vrinf_smoke_full.log; L1=logs_console/go2w_vr1_smoke_full.log
im=$(grep -a "\[TEACH\] it 14500:" $LI | head -1 | sed 's/.*mean \([0-9.]*\) x beta.*/\1/')
lr=$(grep -a "\[VRHO\] it 14500:" $LI | head -1 | sed 's/.*| lr \([0-9.e+-]*\) |.*/\1/')
smin=$(grep -a "\[VRHO\] it " $L1 | sed 's/.*s mean [0-9.]* min \([0-9.]*\) .*/\1/' | sort -g | head -1)
ok=$($PY -c "
im, lr, smin = '$im', '$lr', '$smin'
try: print(int(9.108 <= float(im) <= 11.132 and float(lr) < 1e-4 and float(smin) < 1.0))
except Exception: print(0)")
for L in $LI $L1; do [ $(grep -a -c Traceback $L) -eq 0 ] && grep -a -q "Learning iteration 14516/" $L && grep -a -q "\[VRHO\] it 14516" $L || ok=0; done
{ echo "== V-rho gate $(date -Is): rho=inf imitation distance at it 14500 $im (A3-d 10.12, band 9.108-11.132), lr at it 14500 $lr (< 1e-4 required);"
  echo "   rho=1 smallest s $smin; tb inf $(grep -a -c Traceback $LI) / rho1 $(grep -a -c Traceback $L1); gate $ok"
  for L in $LI $L1; do echo "-- $L"; grep -a "\[VRHO\] GRAM\|\[VRHO\] it 1449[7-9]\|\[VRHO\] it 1450[0-3]\|\[VRHO\] it 14516\|\[TEACH\] it 14500\|\[TEACH-PERT\] it 14500\|\[TEACH\] first" $L | cut -c1-700
    echo "   iteration time its 14502-14516 mean $(grep -a 'Iteration time' $L | sed -n '6,20p' | awk '{s+=$3; n++} END{if(n) printf "%.3f", s/n}') s"; done; } > logs_console/vrho_gate.txt
if [ "$ok" != 1 ]; then st "FAILED V-RHO" "gate not met (logs_console/vrho_gate.txt); nothing launched"; rm -f $QD/VR03 $QD/VR1 $QD/VR3
  echo "$(date -Is) V-rho gate NOT met, runs not launched (logs_console/vrho_gate.txt)" >> $PL; exit 1; fi
st "GATE_OK V-RHO" "launching go2w_p1v03 / p1v1 / p1v3"
evq() {   # evq <KEY> <ckpt> <id prefix dev> <id prefix tc>: insert at the top of the jobs file
  { $PY scripts/cmap/p1b_jobs.py dev $1 $2 | sed "s/^G1W_/$3_/"; $PY scripts/cmap/p1b_jobs.py tc $1 $2 | sed "s/^P1TW_/$4_/"; } > tmp/vr_ev_$1_$2.txt
  ( flock 8; cat tmp/vr_ev_$1_$2.txt $JF > $JF.tmp_vr && cat $JF.tmp_vr > $JF && rm -f $JF.tmp_vr ) 8>$JF.vrlock
  st "EVAL_QUEUED $1" "$(wc -l < tmp/vr_ev_$1_$2.txt) lines $2 (top of the jobs file)"; echo "$(date -Is) V-rho eval lines $1 $2 inserted at the top of $JF" >> $PL; }
arm() {   # arm <tag> <rho> <KEY> <placeholder>
  local T=$1 G; G=$(pick); launch $T "$A3D GRAM_TEACH_RHO=$2 GRAM_SAVE_EVERY=100" $NIT 1 $G; st "RUNNING V-RHO $3" "$T rho $2 GPU$G"
  local q=0
  while true; do
    local d=$(ls -d $RUNS/*_$T 2>/dev/null | tail -1)
    if [ -n "$d" ]; then
      [ $q -lt 1 ] && [ -f $d/model_15000.pt ] && { sleep 60; evq $3 model_15000.pt G1D15000W P1TD15000; q=1; }
      [ $q -lt 2 ] && [ -f $d/model_15500.pt ] && { sleep 60; evq $3 model_15500.pt G1D15500W P1TD15500; q=2; }
    fi
    alive $T || break; sleep 120; done; sleep 30
  local d=$(ls -d $RUNS/*_$T | tail -1); local ck=$(ls $d | grep "^model_[0-9]*.pt$" | sort -t_ -k2 -n | tail -1) tb=$(grep -a -c Traceback runs/_console/$T.log)
  rm -f $QD/$4
  if [ "$ck" != model_15996.pt ] || [ $tb -ne 0 ]; then st "FAILED V-RHO $3" "$T ended at $ck tb $tb"; return; fi
  grep -q "^$3|" scripts/cmap/cm_models.txt || echo "$3|$T|contextual_rl|full|model_15996.pt" >> scripts/cmap/cm_models.txt
  st "DONE V-RHO $3" "$T model_15996.pt"; evq $3 model_15996.pt G1W P1TW; }
for kv in P1V03:0.3:go2w_p1v03:VR03 P1V1:1:go2w_p1v1:VR1 P1V3:3:go2w_p1v3:VR3; do
  IFS=: read K R T Q <<< "$kv"; grep -q "^$K|" scripts/cmap/cm_models.txt || echo "$K|$T|contextual_rl|full|model_15996.pt" >> scripts/cmap/cm_models.txt
  arm $T $R $K $Q & sleep 90; done
wait; st "V-RHO_END" "all three arms returned"
