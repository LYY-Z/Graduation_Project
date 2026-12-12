#!/bin/bash
# 12-12 §7.60 baseline + S1/S2 queue (replaces q_main2.sh; coordinator 22:3x). Starts only after all G1b arms are launched (after_g1b2.sh).
# Pipelines take a pipeline slot (tmp/qrun, at most 3) strictly in this order: PLAINC, S2, S1 (chain of 5 short runs in one pipeline),
# GSL (gsl5.sh), then PLR, PAN, PARKOUR, PHPC, MAS, MML. Order is enforced by tickets in tmp/qwait (only the smallest ticket may enter).
# Every training: 20-it smoke first; smoke / run failure -> FAILED, skipped, go on. Each launch also waits for < 2 of ours on its GPU.
# Eval lines of PLAINC / S2 / S1 go just before the first spec-reach line (G1W_P1S*) of the jobs file (after G1b and VAL lines);
# other baselines append at the end. S3 is not here (only when the coordinator says).
set -u
I=/data3/robotic_dog/lyy_ws/gram_innov; cd $I; SC=$I/scripts/cmap; RD=$I/results/ca; PL=logs_console/PAUSED_FOR_USER.txt; ST=logs_console/sp_status.log
RUNS=runs/unitree_go2w_custom; QS=results/p0/QUEUE_STATUS.txt; QD=tmp/qrun; QW=tmp/qwait; mkdir -p $QD $QW
PY=/data3/robotic_dog/lyy_ws/gram_compatibility/envs/lyy_gram_smoke_py311/bin/python; JF=scripts/cmap/ca_jobs_d1c.txt
BB="GRAM_DEP_TRAIN=1 GRAM_FAULT_FAMILY=1 GRAM_FF_MODE=kdead GRAM_HEAD_PEN=1 GRAM_NORM_RESUME_COUNT=1 GRAM_PASSIVE_CORNER=0.30 GRAM_PASSIVE_RAND=0.2,0.5 GRAM_SAVE_EVERY=500"
BX=2026-12-12_02-01-13_go2w_bbasex_s1; BXP=$I/$RUNS/$BX/model_14497.pt; LS="GRAM_LEGSHARE=1"
SPE="GRAM_DEP_TRAIN=1 GRAM_FAULT_FAMILY=1 GRAM_FF_MODE=sets GRAM_HEAD_PEN=1 GRAM_LEGSHARE=1 GRAM_NORM_RESUME_COUNT=1 GRAM_PASSIVE_CORNER=0.30 GRAM_PASSIVE_RAND=0.2,0.5"
st() { echo "$(date -Is) $1 ${2:-} ${3:-}" >> $QS; }
ours() { D1_OURS_ONLY=1 bash $SC/d1_worker.sh $1 count /dev/null; }
alive() { ps -u robotic_dog -o args= | grep -v grep | grep -q -- "--run_name $1 "; }
launch() {   # launch <tag> <its> <env> <alg> <xargs> <load_run or -> <ckpt>
  local T=$1 N=$2 E=$3 A=$4 X=$5 LR=$6 CK=$7 G="" LD=""
  [ "$LR" != "-" ] && LD="--load_run $LR --checkpoint $CK"
  while true; do for g in 0 1; do [ $(ours $g) -lt 2 ] && { G=$g; break; }; done; [ -n "$G" ] && break; sleep 30; done
  ( exec 9>$RD/.slot_gpu$G; flock 9
    ( exec 9>&-; export $E; AR=$(sed "s/--max_iterations 10000/--max_iterations $N/; s/--alg_name contextual_rl/--alg_name $A/" tmp/pp_args.txt)
      bash scripts/run_wfam.sh $G $T 8 $AR $X $LD >> $ST )
    for i in $(seq 1 60); do alive $T && break; sleep 5; done
    echo "$(date -Is) q_main3 started $T $N it GPU$G ${LR}/${CK} (env: $E; alg $A $X); ours on GPU$G now $(ours $G)" >> $PL ); }
waitend() { sleep 90; while alive $1; do sleep 60; done; sleep 20; }
slot() {   # slot <ticket NN_NAME>: wait for the turn, then take a pipeline slot
  local TK=$1; touch $QW/$TK
  while [ "$(ls $QW | sort | head -1)" != "$TK" ] || [ $(ls $QD | wc -l) -ge 3 ]; do sleep 30; done
  touch $QD/${TK#*_}; rm -f $QW/$TK; }
ins_mid() {   # insert lines of file $1 before the first spec-reach line (G1W_P1S*), else at the top
  ( flock 8; $PY - "$1" "$JF" <<'PYEOF'
import sys
new = open(sys.argv[1]).read().splitlines(); L = open(sys.argv[2]).read().splitlines()
i = next((j for j, l in enumerate(L) if l.startswith("G1W_P1S")), 0)
open(sys.argv[2], "w").write("\n".join(L[:i] + new + L[i:]) + "\n")
PYEOF
  ) 8>$JF.vrlock; }
evals() {   # evals <KEY> <ckpt> <arch env replacing GRAM_LEGSHARE=1> <extra args> <mid|end> <dev|devtc>
  local K=$1 CK=$2 AE=$3 XA=$4 W=$5 KD=$6
  { $PY $SC/p1b_jobs.py dev $K $CK; [ $KD = devtc ] && $PY $SC/p1b_jobs.py tc $K $CK; } | $PY -c "
import sys
for l in sys.stdin:
    p = l.rstrip('\n').split('|'); p[4] = p[4].replace('GRAM_LEGSHARE=1', '''$AE''').strip(); p[5] = ('''$XA''' + ' ' + p[5]).strip(); print('|'.join(p))" > tmp/q_ev_$K.txt
  if [ -s tmp/q_ev_$K.txt ]; then
    if [ $W = mid ]; then ins_mid tmp/q_ev_$K.txt; else ( flock 8; cat tmp/q_ev_$K.txt >> $JF ) 8>$JF.vrlock; fi
    st "EVAL_QUEUED $K" "$(wc -l < tmp/q_ev_$K.txt) lines ($KD, $W) $CK"; echo "$(date -Is) q_main3 queued $(wc -l < tmp/q_ev_$K.txt) eval lines for $K $CK ($W)" >> $PL
  else st "EVAL_FAILED $K" "no lines generated"; fi; }
train() {   # train <NAME> <KEY> <tag> <its> <env> <alg> <xargs> <load_run|-> <ckpt> <expected-final|any>; sets CKF; return 1 on failure
  local NM=$1 K=$2 T=$3 N=$4 E=$5 A=$6 X=$7 LR=$8 CK=$9 EXP=${10}; CKF=""
  st "SMOKE_RUNNING $NM"; launch ${T}_qsmoke 20 "$E" $A "$X" $LR $CK; waitend ${T}_qsmoke
  local SL=runs/_console/${T}_qsmoke.log
  if [ $(grep -a -c Traceback $SL) -ne 0 ] || ! grep -a -q "Learning iteration" $SL; then st "FAILED $NM" "smoke (log $SL)"; rm -rf $RUNS/*_${T}_qsmoke; return 1; fi
  rm -rf $RUNS/*_${T}_qsmoke; st "RUNNING $NM" "$T $N it"; launch $T $N "$E" $A "$X" $LR $CK; waitend $T
  local d=$(ls -d $RUNS/*_$T 2>/dev/null | tail -1); local ck=$( [ -n "$d" ] && ls $d | grep "^model_[0-9]*.pt$" | sort -t_ -k2 -n | tail -1)
  local tb=$(grep -a -c Traceback runs/_console/$T.log)
  if [ -z "$ck" ] || [ $tb -ne 0 ] || { [ "$EXP" != any ] && [ "$ck" != "$EXP" ]; }; then st "FAILED $NM" "$T ended at '$ck' (expected $EXP) tb=$tb"; return 1; fi
  st "DONE $NM" "$T $ck"; grep -q "^$K|" $SC/cm_models.txt || echo "$K|$T|$A|full|$ck" >> $SC/cm_models.txt; CKF=$ck; return 0; }
job() {   # job <ticket> <KEY> <tag> <its> <env> <alg> <xargs> <load_run|-> <ckpt> <arch-env-for-eval> <expected-final|any> <mid|end> <dev|devtc>
  local TK=$1 NM=${1#*_}; slot $TK
  train $NM $2 $3 $4 "$5" $6 "$7" $8 $9 ${11} && evals $2 $CKF "${10}" "$7" ${12} ${13}
  rm -f $QD/$NM; }
s1chain() {   # 5 specialists, 500 its, checkpoint every 50, settings = the original specialist runs (seed 1, bbasex 14497)
  slot 03_S1
  for kv in s1:2+6+8+13 s2:0+1+4+14 s3:0+5+8+14 bFL:8+12 g:3+4+6+11; do
    local k=${kv%%:*} s=${kv#*:}
    if train S1C$k S1C$k go2w_s1c_$k 500 "$SPE GRAM_FF_SETS=$s GRAM_SAVE_EVERY=50" contextual_rl "" $BX model_14497.pt model_14996.pt; then
      $PY $SC/s1_jobs.py new $k > tmp/q_ev_S1C$k.txt && ins_mid tmp/q_ev_S1C$k.txt && st "EVAL_QUEUED S1C$k" "6 lines (own + mirror, +53..+499) mid"
    fi
  done
  rm -f $QD/S1; }
gsljob() { slot 04_GSL; GSL_SKIPWAIT=1 bash $SC/gsl5.sh > logs_console/gsl5c.out 2>&1; rm -f $QD/GSL; }
st QUEUE3_START "order PLAINC S2 S1 GSL PLR PAN PARKOUR PHPC MAS MML (pipeline cap 3, ordered tickets)"
PK="GRAM_DISTILL_CONV=0.03 GRAM_DISTILL_ITS=1500 GRAM_DISTILL_MIN=1000 GRAM_DISTILL_RL_CLIP=0.1 GRAM_DISTILL_RL_ITS=1000 GRAM_DISTILL_RL_LR=3.3333e-4 GRAM_DISTILL_STD_FROM=$BXP GRAM_DISTILL_WARM_ITS=100 GRAM_TEACH_ANCHOR=$BXP GRAM_TEACH_BETA=1.0 GRAM_TEACH=$I/tmp/teach_p1 GRAM_TEACH_SETS=8+12;4+8;3+4+6+11;1+6+13;4+8+11 GRAM_TEACH_UPW=0.10"
D=$(basename $(ls -d $RUNS/*_go2w_bphpx_s1 | tail -1))
job 01_PLAINC BPLC go2w_bplainc_s1 1500 "$BB $LS" contextual_rl "" $BX model_14497.pt "GRAM_LEGSHARE=1" model_15996.pt mid devtc &
sleep 20; job 02_S2 BS2RW go2w_s2rw 1500 "$BB $LS GRAM_FF_KP=0.1125,0.09375,0.09375,0.35,0.35" contextual_rl "" $BX model_14497.pt "GRAM_LEGSHARE=1" model_15996.pt mid dev &
sleep 20; s1chain &
sleep 20; gsljob &
sleep 20; job 05_PLR BPLR go2w_bplr_s1 1500 "$BB $LS GRAM_FF_PLR=1" contextual_rl "" $BX model_14497.pt "GRAM_LEGSHARE=1" model_15996.pt end devtc &
sleep 20; job 06_PAN BPAN go2w_bpan_s1 1500 "$BB $LS GRAM_PAN=1 GRAM_PAN_LN=1" contextual_rl "" $BX model_14497.pt "GRAM_LEGSHARE=1" model_15996.pt end devtc &
sleep 20; job 07_PARKOUR BPKS go2w_bpks_s1 2600 "$BB $LS $PK" contextual_rl "" - - "GRAM_LEGSHARE=1" any end devtc &
sleep 20; job 08_PHPC BPHPC go2w_bphpc_s1 1500 "$BB" contextual_rl "" $D model_14497.pt "" model_15996.pt end devtc &
sleep 20; job 09_MAS BMAS go2w_bmas_s1 1500 "$BB GRAM_MIRROR_LOSS=4.0 GRAM_SYM_AUG=1 GRAM_SYM_AUG_MLOSS=1" contextual_rl "" $D model_14497.pt "" model_15996.pt end devtc &
sleep 20; job 10_MML BMML go2w_bmml_s1 1500 "$BB GRAM_MIRROR_LOSS=4.0" contextual_rl "" $D model_14497.pt "" model_15996.pt end devtc &
wait; st QUEUE3_END "all pipelines returned"
