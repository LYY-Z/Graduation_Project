#!/bin/bash
# 12-12 §7.56 GSL official form (C3d settings) on the new footing: demos from the 5 new specialists (P1-1 teachers, model_15996) and
# the generalist bbasex model_14497, all collected under deployable input (GRAM_DEP_TRAIN=1, passive 0.2/0.5, corner 0.30) with the
# GSLCollector (success filter unchanged: not first episode, time-out, upright at the end). Specialists: env exactly as their training
# (FF_MODE=sets, their set, default onset distribution), 1e5 kept steps each, + left-right mirror in gsl_build (N-specialist form,
# subset check). Generalist: kdead, the 10 teacher combos excluded, 1e6 kept steps (= specialists incl. mirror, as in C3).
# Then bbasex + 1500 with the bbasex switches + C3d GSL switches + UPW 0.10 on the 5 sets (as old C3d and as Parkour here).
# 20-it smoke first (tb 0, [GSL] C3d switch line, first demo minibatch line), on failure FAILED, no retry. Status in QUEUE_STATUS.
set -u
I=/data3/robotic_dog/lyy_ws/gram_innov; cd $I; SC=$I/scripts/cmap; RD=$I/results/ca; PL=logs_console/PAUSED_FOR_USER.txt; ST=logs_console/sp_status.log
RUNS=runs/unitree_go2w_custom; QS=results/p0/QUEUE_STATUS.txt; QD=tmp/qrun; DG=$I/tmp/gsl5; mkdir -p $QD $DG
PY=/data3/robotic_dog/lyy_ws/gram_compatibility/envs/lyy_gram_smoke_py311/bin/python; JF=scripts/cmap/ca_jobs_d1c.txt
BB="GRAM_DEP_TRAIN=1 GRAM_FAULT_FAMILY=1 GRAM_FF_MODE=kdead GRAM_HEAD_PEN=1 GRAM_NORM_RESUME_COUNT=1 GRAM_PASSIVE_CORNER=0.30 GRAM_PASSIVE_RAND=0.2,0.5 GRAM_SAVE_EVERY=500"
SP="GRAM_FAULT_FAMILY=1 GRAM_FF_MODE=sets GRAM_HEAD_PEN=1 GRAM_LEGSHARE=1 GRAM_NORM_RESUME_COUNT=1 GRAM_DEP_TRAIN=1 GRAM_PASSIVE_RAND=0.2,0.5 GRAM_PASSIVE_CORNER=0.30"
BX=2026-12-12_02-01-13_go2w_bbasex_s1
EXC="8+12;9+13;4+8;5+9;3+4+6+11;2+5+7+10;1+6+13;0+7+12;4+8+11;5+9+10"
st() { echo "$(date -Is) $1 ${2:-} ${3:-}" >> $QS; }
ours() { D1_OURS_ONLY=1 bash $SC/d1_worker.sh $1 count /dev/null; }
alive() { ps -u robotic_dog -o args= | grep -v grep | grep -q -- "--run_name $1 "; }
launch() {   # launch <tag> <its> <env> <args sed> <load_run> <ckpt>
  local T=$1 N=$2 E=$3 X=$4 LR=$5 CK=$6 G=""
  while true; do for g in 0 1; do [ $(ours $g) -lt 2 ] && { G=$g; break; }; done; [ -n "$G" ] && break; sleep 30; done
  ( exec 9>$RD/.slot_gpu$G; flock 9
    ( exec 9>&-; export $E; AR=$(sed "s/--max_iterations 10000/--max_iterations $N/; $X" tmp/pp_args.txt)
      bash scripts/run_wfam.sh $G $T 8 $AR --load_run $LR --checkpoint $CK >> $ST )
    for i in $(seq 1 60); do alive $T && break; sleep 5; done
    echo "$(date -Is) gsl5 started $T $N it GPU$G $LR/$CK (env: $E)" >> $PL ); }
waitend() { sleep 90; while alive $1; do sleep 60; done; sleep 20; }
fail() { st "FAILED GSL" "$1"; rm -f $QD/GSL; exit 1; }
[ -n "${GSL_SKIPWAIT:-}" ] || { while [ $(ls $QD | wc -l) -ge 3 ]; do sleep 60; done; }; touch $QD/GSL   # 12-12 §7.60: q_main3 orders the slot
st "RUNNING GSL" "demo collection (5 specialists + generalist, deployable input)"
SPECARGS=""
for kv in bFL:8+12 aFL:4+8 g:3+4+6+11 m:1+6+13 f:4+8+11; do
  k=${kv%%:*}; s=${kv#*:}; OUT=$DG/demo_$k.pt; T=go2w_gsl5c_$k; SPECARGS="$SPECARGS $s=$OUT"
  [ -s $OUT ] && continue
  R=$(basename $(ls -d $RUNS/*_go2w_p1s${k}_s1 | tail -1))
  launch $T 400 "$SP GRAM_FF_SETS=$s GRAM_GSL_COLLECT=$OUT GRAM_GSL_COLLECT_STEPS=100000" "s/--num_envs 4096/--num_envs 1024/" $R model_15996.pt; waitend $T
  L=runs/_console/$T.log; echo "S99_GSL5_COLLECT $k tb $(grep -a -c Traceback $L) | $(grep -a '\[GSL-COLLECT\] it ' $L | tail -1 | cut -c1-200) $(date +%m-%d_%H:%M)" >> $ST
  rm -rf $RUNS/*_$T $I/cache/kit/$T; echo "$(date -Is) gsl5 $T ended, run dir deleted" >> $PL
  [ -s $OUT ] && [ "$(grep -a -c Traceback $L)" = 0 ] || fail "collection $k (log $L)"
done
OUT=$DG/demo_gen.pt; T=go2w_gsl5c_gen
if [ ! -s $OUT ]; then
  launch $T 400 "$BB GRAM_LEGSHARE=1 GRAM_GSL_COLLECT=$OUT GRAM_GSL_COLLECT_STEPS=1000000 GRAM_GSL_EXCLUDE=$EXC" "s/--num_envs 4096/--num_envs 1024/" $BX model_14497.pt; waitend $T
  L=runs/_console/$T.log; echo "S99_GSL5_COLLECT gen tb $(grep -a -c Traceback $L) | $(grep -a '\[GSL-COLLECT\] it ' $L | tail -1 | cut -c1-200) $(date +%m-%d_%H:%M)" >> $ST
  rm -rf $RUNS/*_$T $I/cache/kit/$T; echo "$(date -Is) gsl5 $T ended, run dir deleted" >> $PL
  [ -s $OUT ] && [ "$(grep -a -c Traceback $L)" = 0 ] || fail "collection gen (log $L)"
fi
( cd code/gram_wfam && $PY -u $SC/gsl_build.py $DG/gsl5.pt $SPECARGS gen=$OUT ) > runs/_console/gsl5_build.log 2>&1 || fail "build (runs/_console/gsl5_build.log)"
st "GSL_BUILD" "$(grep '\[GSL-BUILD\]' runs/_console/gsl5_build.log | tail -1 | cut -c1-300)"
GE="$BB GRAM_LEGSHARE=1 GRAM_TEACH_UPW=0.10 GRAM_TEACH_SETS=8+12;4+8;3+4+6+11;1+6+13;4+8+11 GRAM_GSL=$DG/gsl5.pt GRAM_GSL_COEF=0.5 GRAM_GSL_BS=64 GRAM_GSL_FREQ=4 GRAM_GSL_RAWADV=1 GRAM_GSL_MINSTD=0.5 GRAM_GSL_MAXSTD=1.5"
T=go2w_bgsl_s1; SM=${T}_qsmoke
st "SMOKE_RUNNING GSL"; launch $SM 20 "$GE" "" $BX model_14497.pt; waitend $SM; SL=runs/_console/$SM.log
if [ $(grep -a -c Traceback $SL) -ne 0 ] || ! grep -a -q "Learning iteration" $SL || ! grep -a -q "\[GSL\] C3d switches: raw-advantage max_adv True; sigma bounds min 0.5 max 1.5" $SL \
   || ! grep -a -q "\[GSL\] first demo minibatch" $SL; then rm -rf $RUNS/*_$SM; fail "smoke (log $SL)"; fi
grep -a "\[GSL\] first demo minibatch\|\[GSL\] first update\|\[UPW\] GRAM_TEACH_UPW" $SL | head -3 | cut -c1-300 > logs_console/gsl5_smoke.txt
rm -rf $RUNS/*_$SM; st "RUNNING GSL" "$T 1500 it"; launch $T 1500 "$GE" "" $BX model_14497.pt; waitend $T
d=$(ls -d $RUNS/*_$T 2>/dev/null | tail -1); ck=$( [ -n "$d" ] && ls $d | grep "^model_[0-9]*.pt$" | sort -t_ -k2 -n | tail -1); tb=$(grep -a -c Traceback runs/_console/$T.log)
rm -f $QD/GSL
[ "$ck" = model_15996.pt ] && [ $tb -eq 0 ] || { st "FAILED GSL" "$T ended at '$ck' tb=$tb"; exit 1; }
st "DONE GSL" "$T $ck"; grep -q "^BGSL|" $SC/cm_models.txt || echo "BGSL|$T|contextual_rl|full|$ck" >> $SC/cm_models.txt
{ $PY $SC/p1b_jobs.py dev BGSL $ck; $PY $SC/p1b_jobs.py tc BGSL $ck; } > tmp/q_ev_BGSL.txt && cat tmp/q_ev_BGSL.txt >> $JF && st "EVAL_QUEUED BGSL" "$(wc -l < tmp/q_ev_BGSL.txt) lines $ck"
