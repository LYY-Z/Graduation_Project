#!/bin/bash
# 12-12 unattended queue (coordinator, quota): §7.56 baselines on the new footing. Status: results/p0/QUEUE_STATUS.txt. Starts in PAUSED.
# Items 1-2 (gradient measurement + clip check, 99 BLW eval lines) are already handled by gm_run.sh / gm_clip.sh / D1 workers (P1HOLD
# waiter); this script only records them. Trainings: 20-it smoke first; on smoke / run failure mark failed, no retry, go on.
# At most 3 training pipelines at once (leaves >= 1 of our 4 GPU slots for evals); every launch also waits for < 2 of ours on its GPU.
set -u
I=/data3/robotic_dog/lyy_ws/gram_innov; cd $I; SC=$I/scripts/cmap; RD=$I/results/ca; PL=logs_console/PAUSED_FOR_USER.txt; ST=logs_console/sp_status.log
RUNS=runs/unitree_go2w_custom; QS=results/p0/QUEUE_STATUS.txt; QD=tmp/qrun; mkdir -p $QD
PY=/data3/robotic_dog/lyy_ws/gram_compatibility/envs/lyy_gram_smoke_py311/bin/python; JF=scripts/cmap/ca_jobs_d1c.txt
BB="GRAM_DEP_TRAIN=1 GRAM_FAULT_FAMILY=1 GRAM_FF_MODE=kdead GRAM_HEAD_PEN=1 GRAM_NORM_RESUME_COUNT=1 GRAM_PASSIVE_CORNER=0.30 GRAM_PASSIVE_RAND=0.2,0.5 GRAM_SAVE_EVERY=500"
BX=2026-12-12_02-01-13_go2w_bbasex_s1; BXP=$I/$RUNS/$BX/model_14497.pt
st() { echo "$(date -Is) $1 $2 ${3:-}" >> $QS; }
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
    echo "$(date -Is) q_main started $T $N it GPU$G ${LR}/${CK} (env: $E; alg $A $X); ours on GPU$G now $(ours $G)" >> $PL ); }
waitend() { sleep 90; while alive $1; do sleep 60; done; sleep 20; }
evals() {   # evals <KEY> <ckpt> <arch env replacing GRAM_LEGSHARE=1> <extra args>
  local K=$1 CK=$2 AE=$3 XA=$4
  { $PY $SC/p1b_jobs.py dev $K $CK; $PY $SC/p1b_jobs.py tc $K $CK; } | $PY -c "
import sys
for l in sys.stdin:
    p = l.rstrip('\n').split('|'); p[4] = p[4].replace('GRAM_LEGSHARE=1', '''$AE''').strip(); p[5] = ('''$XA''' + ' ' + p[5]).strip(); print('|'.join(p))" > tmp/q_ev_$K.txt
  if [ -s tmp/q_ev_$K.txt ]; then cat tmp/q_ev_$K.txt >> $JF; st "EVAL_QUEUED $K" "$(wc -l < tmp/q_ev_$K.txt) lines (dev 9 + teacher-combination 5) $CK"
    echo "$(date -Is) q_main appended $(wc -l < tmp/q_ev_$K.txt) eval lines for $K $CK to $JF" >> $PL; else st "EVAL_FAILED $K" "no lines generated"; fi; }
job() {   # job <NAME> <KEY> <tag> <its> <env> <alg> <xargs> <load_run|-> <ckpt> <arch-env-for-eval> <expected-final|any>
  local NM=$1 K=$2 T=$3 N=$4 E=$5 A=$6 X=$7 LR=$8 CK=$9 AE=${10} EXP=${11}
  while [ $(ls $QD | wc -l) -ge 3 ]; do sleep 60; done; touch $QD/$NM
  st "SMOKE_RUNNING $NM"; launch ${T}_qsmoke 20 "$E" $A "$X" $LR $CK; waitend ${T}_qsmoke
  local SL=runs/_console/${T}_qsmoke.log
  if [ $(grep -a -c Traceback $SL) -ne 0 ] || ! grep -a -q "Learning iteration" $SL; then st "FAILED $NM" "smoke (log $SL)"; rm -f $QD/$NM; rm -rf $RUNS/*_${T}_qsmoke; return; fi
  rm -rf $RUNS/*_${T}_qsmoke; st "RUNNING $NM" "$T $N it"; launch $T $N "$E" $A "$X" $LR $CK; waitend $T
  local d=$(ls -d $RUNS/*_$T 2>/dev/null | tail -1); local ck=$( [ -n "$d" ] && ls $d | grep "^model_[0-9]*.pt$" | sort -t_ -k2 -n | tail -1)
  local tb=$(grep -a -c Traceback runs/_console/$T.log)
  rm -f $QD/$NM
  if [ -z "$ck" ] || [ $tb -ne 0 ] || { [ "$EXP" != any ] && [ "$ck" != "$EXP" ]; }; then st "FAILED $NM" "$T ended at '$ck' (expected $EXP) tb=$tb"; return; fi
  st "DONE $NM" "$T $ck"; grep -q "^$K|" $SC/cm_models.txt || echo "$K|$T|$A|full|$ck" >> $SC/cm_models.txt
  evals $K $ck "$AE" "$X"; }
st QUEUE_START "items 1-2 handled by gm_run.sh/gm_clip.sh and the D1 workers (99 BLW lines); trainings below"
# ---- 3: PHP / RJA / PAV + 4500 (bl_train.sh; smokes already started 15:16)
bl() {
  local B=$1 K=$2 AE=$3 XA=$4
  while [ ! -f logs_console/bl_smoke_$B.txt ]; do sleep 60; done
  if ! grep -q "^tb 0" logs_console/bl_smoke_$B.txt || ! grep -q "Learning iteration" logs_console/bl_smoke_$B.txt; then st "FAILED $B+4500" "smoke (logs_console/bl_smoke_$B.txt)"; return; fi
  while [ $(ls $QD | wc -l) -ge 3 ]; do sleep 60; done; touch $QD/BL$B
  st "RUNNING $B+4500" "bl_train.sh $B run (3000 + 1500)"; echo "$(date -Is) q_main starts bl_train.sh $B run" >> $PL
  bash $SC/bl_train.sh $B run > logs_console/bl_train_${B}_run.out 2>&1; rm -f $QD/BL$B
  if grep -q "^$K|" $SC/cm_models.txt; then st "DONE $B+4500" "$K model_14497.pt"; evals $K model_14497.pt "$AE" "$XA"; else st "FAILED $B+4500" "see logs_console/bl_train_${B}_run.out and sp_status.log"; fi; }
bl PHP BPHPX "" "" &
sleep 30; bl RJA BRJAX "GRAM_FF_MASK_ACTION=1" "--no_robust_use_latent_critic" &
sleep 30; bl PAV BPAVX "GRAM_MIRROR_AVG=1" "" &
sleep 300
# ---- 4: continuation baselines from bbasex (legshare)
LS="GRAM_LEGSHARE=1"
job PLAINC BPLC go2w_bplainc_s1 1500 "$BB $LS" contextual_rl "" $BX model_14497.pt "GRAM_LEGSHARE=1" model_15996.pt &
sleep 60; job PLR BPLR go2w_bplr_s1 1500 "$BB $LS GRAM_FF_PLR=1" contextual_rl "" $BX model_14497.pt "GRAM_LEGSHARE=1" model_15996.pt &
sleep 60; job PAN BPAN go2w_bpan_s1 1500 "$BB $LS GRAM_PAN=1 GRAM_PAN_LN=1" contextual_rl "" $BX model_14497.pt "GRAM_LEGSHARE=1" model_15996.pt &
sleep 60
PK="GRAM_DISTILL_CONV=0.03 GRAM_DISTILL_ITS=1500 GRAM_DISTILL_MIN=1000 GRAM_DISTILL_RL_CLIP=0.1 GRAM_DISTILL_RL_ITS=1000 GRAM_DISTILL_RL_LR=3.3333e-4 GRAM_DISTILL_STD_FROM=$BXP GRAM_DISTILL_WARM_ITS=100 GRAM_TEACH_ANCHOR=$BXP GRAM_TEACH_BETA=1.0 GRAM_TEACH=$I/tmp/teach_p1 GRAM_TEACH_SETS=8+12;4+8;3+4+6+11;1+6+13;4+8+11 GRAM_TEACH_UPW=0.10"
job PARKOUR BPKS go2w_bpks_s1 2600 "$BB $LS $PK" contextual_rl "" - - "GRAM_LEGSHARE=1" any &
# ---- 4b: from the new plain-net checkpoint (after PHP+4500)
( while ! grep -q "^BPHPX|" $SC/cm_models.txt; do grep -q "FAILED PHP+4500" $QS && { st "FAILED PHP-CONT/MAS/MML" "PHP+4500 failed"; exit 0; }; sleep 120; done
  D=$(basename $(ls -d $RUNS/*_go2w_bphpx_s1 | tail -1))
  job PHPC BPHPC go2w_bphpc_s1 1500 "$BB" contextual_rl "" $D model_14497.pt "" model_15996.pt &
  sleep 60; job MAS BMAS go2w_bmas_s1 1500 "$BB GRAM_MIRROR_LOSS=4.0 GRAM_SYM_AUG=1 GRAM_SYM_AUG_MLOSS=1" contextual_rl "" $D model_14497.pt "" model_15996.pt &
  sleep 60; job MML BMML go2w_bmml_s1 1500 "$BB GRAM_MIRROR_LOSS=4.0" contextual_rl "" $D model_14497.pt "" model_15996.pt &
  wait ) &
wait; st QUEUE_END "all pipelines returned"
