#!/bin/bash
# 12-10 §7.29 (coordinator ~00:40): does a teacher for the neighbouring fault remove the damage one teacher (bFL) did to case a?
# Step 1: go2w_specaFL_s1 = spec_run.sh launch() recipe (pphpshare model_9999, 1500 it, shared actor, head penalty, single fixed
#   dead set 4+8 from t0, GRAM_FF_ONSET0=1). Evals = spec_on_run.sh d720(): SPC_D720a[TB]_SPCaFL[t0].
# Gate (evaluated here from SPC_D720a_SPCaFL.npz with ca_tch.py's pr() via chain729_gate.py): FL upright (5 s, normal rule)
#   >= 0.85 AND >= PHS100 0.643 + 0.10. Miss -> step 2 not run, status line S50_C729_GATE_MISSED.
# Step 2: go2w_tchS2_s1 = teach_run.sh go2w_tchS_s1 (pphpshare model_9999 + GRAM_TEACH beta 1.0, UPW 0.10, 1500 it, save every 500)
#   with TWO teachers (tmp/teach2/teachers.txt): 8+12 = bFL, 4+8 = aFL; GRAM_TEACH_SETS=8+12;4+8 -> sampler / TeachLoss also use the
#   mirrors 9+13 and 5+9 (checked from fault_family.py lm_=[1,0,3,2] and legshare _maps()["M"]). Evals TCHe10 / TCHe15 = teach_run qk().
# Slot rules (GPU0, never 3 of ours): waits until teacher pair 2 (go2w_upwP_s1) has started; while augstd_run2.sh is still waiting
#   for its slot, only launches if GPU0 has none of ours (augstd keeps priority); otherwise launches at <= 1. Count = max(ps +
#   CUDA_VISIBLE_DEVICES, nvidia-smi). From its first launch until step 2 training ends it keeps tmp/chain729_hold (one GPU0 slot
#   reserved, also across the smoke->run and eval/gate gaps); gpu0_plan5.sh counts that file. tmp/chain729_claimed = chain has
#   taken its slot. tmp/chain729_done = chain finished or stopped (content = reason). Any traceback / failed check -> stop, no retry.
# Usage: chain729_run.sh dry | run
I=/data3/robotic_dog/lyy_ws/gram_innov; RUNS=$I/runs/unitree_go2w_custom; SC=$I/scripts/cmap; ST=$I/logs_console/sp_status.log; J=$SC/ca_jobs_ppshare.txt
MODE=${1:-dry}; G=0; PL=logs_console/PAUSED_FOR_USER.txt; NIT=1500; LAST=model_11498.pt; PY=/data3/robotic_dog/lyy_ws/gram_compatibility/envs/lyy_gram_smoke_py311/bin/python
T1=go2w_specaFL_s1; K1=SPCaFL; T2=go2w_tchS2_s1; TD=$I/tmp/teach2; HOLD=$I/tmp/chain729_hold; DONE=$I/tmp/chain729_done; CLM=$I/tmp/chain729_claimed
PHS_FL=0.643; GABS=0.85; GMAR=0.10
cd $I
SRC=$(ls $RUNS | grep "_go2w_pphpshare_s1$" | tail -1); BFL=$(ls -d $RUNS/*_go2w_specbFL_s1 | tail -1)/model_11498.pt
alive() { ps -u robotic_dog -o args= | grep -v grep | grep -q -- "--run_name $1 "; }
wk() { ps -u robotic_dog -o args= | grep -v grep | grep -q "ca_worker.sh 1 pshw1 " || \
         setsid nohup bash $SC/ca_worker.sh 1 pshw1 $J > /dev/null 2>&1 < /dev/null & }
ours_gpu() { nvidia-smi --query-compute-apps=pid --format=csv,noheader -i $1 | while read -r p; do
      tr '\0' ' ' < /proc/$p/cmdline 2>/dev/null | grep -E -q "lyy_ws.*(source.train|train_moe_ft)" && echo x; done | wc -l; }
ours_ps() { local n=0; for p in $(ps -u robotic_dog -o pid=,args= | grep -v grep | grep -E "python -u -m source.train --run_name" | grep -v "timeout" | awk '{print $1}'); do
    tr '\0' '\n' < /proc/$p/environ 2>/dev/null | grep -q "^CUDA_VISIBLE_DEVICES=$1$" && n=$((n+1)); done; echo $n; }
cnt() { local a=$(ours_ps $G) b=$(ours_gpu $G); echo $(( a > b ? a : b )); }
pair2() { grep -q "S43_TCH_TRAIN_START go2w_upwP_s1\|S43_TCH_SMOKE_FAILED\|S43_TCH_ALL_DONE" $ST; }
aug_wait() { ps -u robotic_dog -o args= | grep -v grep | grep -q "bash scripts/cmap/augstd_run2.sh" && ! grep -q "S48_AUGSTD_TRAIN_START" $ST; }
can_go() { pair2 || return 1; local c=$(cnt); if aug_wait; then [ "$c" = 0 ]; else [ "$c" -le 1 ]; fi; }
add() { grep -q "^${1%%|*}|" $J || echo "$1" >> $J; }
stopc() { echo "S50_C729_STOPPED $1 $(date +%m-%d_%H:%M)" >> $ST; echo "$(date -Is) chain729 stopped: $1 (no retry; GPU0 reservation released)" >> $PL
  rm -f $HOLD; echo "stopped: $1" > $DONE; exit 1; }
X="W_MASK_SEED=11 W_CA_TS=1 W_CA_TSMODES=full"; Ac="4+8;5+9;6+10;7+11"
d720a() {   # = spec_on_run.sh d720 <key> a GRAM_LEGSHARE=1
  add "SPC_D720a_$1|ca|$1|4096|GRAM_LEGSHARE=1 W_DMASK=grp:$Ac W_ONSET=250 $X||full"
  add "SPC_D720aTB_$1|ca|$1|4096|GRAM_LEGSHARE=1 W_DMASK=grp:$Ac W_ONSET=250 $X W_TERMBASE=1||full"
  add "SPC_D720a_${1}t0|ca|$1|4096|GRAM_LEGSHARE=1 W_DMASK=grp:$Ac W_ONSET=0 $X||full"
  add "SPC_D720aTB_${1}t0|ca|$1|4096|GRAM_LEGSHARE=1 W_DMASK=grp:$Ac W_ONSET=0 $X W_TERMBASE=1||full"; }
qk() {   # = teach_run.sh qk <key> <tag> <ckpt> GRAM_LEGSHARE=1
  local K=$1 PF="GRAM_LEGSHARE=1 "
  grep -q "^$K|" $SC/cm_models.txt || echo "$K|$2|contextual_rl|full|$3" >> $SC/cm_models.txt
  add "${K}_D720b|ca|$K|4096|${PF}W_DMASK=grp:8+12;9+13;10+14;11+15 W_ONSET=250 W_MASK_SEED=11||full"
  add "${K}_D720a|ca|$K|4096|${PF}W_DMASK=grp:4+8;5+9;6+10;7+11 W_ONSET=250 W_MASK_SEED=11||full"
  add "${K}_D720bTB|ca|$K|4096|${PF}W_DMASK=grp:8+12;9+13;10+14;11+15 W_ONSET=250 W_MASK_SEED=11 W_TERMBASE=1||full"
  add "${K}_D720aTB|ca|$K|4096|${PF}W_DMASK=grp:4+8;5+9;6+10;7+11 W_ONSET=250 W_MASK_SEED=11 W_TERMBASE=1||full"
  for s in B2 S3; do l=$(grep -h "^${s}_PP|" $SC/*.txt | head -1)
    add "$(echo "$l" | awk -F'|' -v id="${K}_$s" -v m="$K" -v pf="$PF" 'BEGIN{OFS="|"} {$1=id; $3=m; $5=pf $5; print}')"; done
  echo "S50_C729_QUEUED $K $2 $3 $(date +%m-%d_%H:%M)" >> $ST; wk; }
E1="GRAM_FAULT_FAMILY=1 GRAM_FF_MODE=sets GRAM_FF_SETS=4+8 GRAM_FF_ONSET0=1 GRAM_HEAD_PEN=1 GRAM_LEGSHARE=1 GRAM_SAVE_EVERY=500"
E2="GRAM_FAULT_FAMILY=1 GRAM_FF_MODE=kdead GRAM_HEAD_PEN=1 GRAM_TEACH_UPW=0.10 GRAM_TEACH_SETS=8+12;4+8 GRAM_SAVE_EVERY=500 GRAM_LEGSHARE=1 GRAM_TEACH=$TD GRAM_TEACH_BETA=1.0"
launch() {   # launch <tag> <env> <iterations>  (from pphpshare model_9999, as spec_run.sh / teach_run.sh)
  ( export $2; AR=$(sed "s/--max_iterations 10000/--max_iterations $3/" tmp/pp_args.txt)
    bash scripts/run_wfam.sh $G $1 8 $AR --load_run $SRC --checkpoint model_9999.pt >> $ST ); }
wslot() { until can_go; do sleep 30; done; }
smoke_end() {   # smoke_end <tag>: wait for it 10018 / exit / 900 s, SIGINT own python if still alive (as spec_run.sh)
  local SM=$1 SL=runs/_console/$1.log t0=$(date +%s)
  until grep -a -q "Learning iteration 10018/" $SL || ! alive $SM || [ $(( $(date +%s) - t0 )) -gt 900 ]; do sleep 10; done; sleep 20
  if alive $SM; then
    for p in $(ps -u robotic_dog -o pid=,args= | grep -v grep | grep -- "source.train --run_name $SM " | grep -v timeout | awk '{print $1}'); do
      kill -INT $p && echo "$(date -Is) SIGINT $SM python pid $p (smoke done / validation phase; cmdline+owner checked by ps -u)" >> $PL; done
    sleep 40; fi; }
waitjob() {   # waitjob <job id> <max hours>: 0 when results/ca/<id>.json exists; 1 if the worker failed it twice or timeout
  local t0=$(date +%s)
  until [ -f results/ca/$1.json ]; do
    [ "$(cat results/ca/.fail/$1 2>/dev/null || echo 0)" -ge 2 ] && return 1
    [ $(( $(date +%s) - t0 )) -gt $(( $2 * 3600 )) ] && return 1
    wk; sleep 120; done; sleep 5; return 0; }
if [ "$MODE" = dry ]; then
  echo "== dry run $(date) (launches nothing, writes nothing)"
  echo "SRC=$SRC  BFL=$BFL (exists: $([ -f $BFL ] && echo yes || echo NO))"
  echo "now: pair2_started=$(pair2 && echo yes || echo no) aug_waiting=$(aug_wait && echo yes || echo no) ours_ps0=$(ours_ps 0) ours_gpu0=$(ours_gpu 0) can_go=$(can_go && echo yes || echo no)"
  echo "step1 smoke: run_wfam.sh $G go2w_specaFL_smoke 8 <pp_args, 20 it> --load_run $SRC --checkpoint model_9999.pt | env $E1"
  echo "step1 run:   run_wfam.sh $G $T1 8 <pp_args, $NIT it> ... | env $E1"
  echo "step1 evals:"; J=/dev/null; add() { echo "  $1"; }; d720a $K1
  echo "gate on existing bFL file (FL of case b, expect ~0.99): $($PY $SC/chain729_gate.py leg results/ca/SPC_D720b_SPCbFL.npz 8+12 0)"
  echo "PHS100 FL case a (expect 0.643): $($PY $SC/chain729_gate.py leg results/ca/D720a_PHS100.npz 4+8 0)"
  echo "gate function on a case-a file of bFL-guided TCHa10 (not a specialist; just exercises the 4+8 path): $($PY $SC/chain729_gate.py gate results/ca/TCHa10_D720a.npz $PHS_FL $GABS $GMAR)"
  echo "teachers.txt step 2 would be:"; echo "  8+12|$BFL"; echo "  4+8|$(ls -d $RUNS/*_$T1 2>/dev/null | tail -1)/model_11498.pt  (run dir created by step 1)"
  echo "step2 smoke/run: run_wfam.sh $G go2w_tchS2_smoke|$T2 8 ... | env $E2"
  echo "step2 evals (TCHe10 at model_11000, TCHe15 at model_11498):"; qk() { echo "  key $1: _D720b _D720a _D720bTB _D720aTB _B2 _S3 (prefix GRAM_LEGSHARE=1)"; }; qk TCHe10 $T2 model_11000.pt
  echo "rule function on TCHa10 + PHS100 (exercise only): $($PY $SC/chain729_gate.py rule results/ca results/ca/groups_B2.json TCHa10 PHS100)"
  exit 0; fi
[ "$MODE" = run ] || exit 1
[ -f $DONE ] && { echo "chain729: $DONE exists, not starting"; exit 1; }
echo "S50_C729_WAITING step1 $T1: GPU0 slot after teacher pair 2 started, augstd first, ml4 after $(date +%m-%d_%H:%M)" >> $ST
# ---------------- step 1 ----------------
wslot; touch $HOLD $CLM
SM=go2w_specaFL_smoke; SL=runs/_console/$SM.log
launch $SM "$E1" 20; echo "$(date -Is) started $SM (§7.29 smoke, 20 it from pphpshare model_9999, GPU$G, slot count before $(cnt))" >> $PL
smoke_end $SM
tb=$(grep -a -c Traceback $SL); last=$(grep -a "Learning iteration" $SL | tail -1 | grep -o "[0-9]*/" | tr -d /)
ld=$(grep -a "Loading model checkpoint" $SL | head -1 | grep -o "[^/]*/model_9999.pt"); ls1=$(grep -a -c "\[LS\] GRAM_LEGSHARE=1" $SL); hp=$(grep -a -c "\[HEADPEN\]" $SL)
ff=$(grep -a -o "\[FF\] mode sets: [0-9]* equally likely sets \[[^]]*\]" $SL | head -1); o0=$(grep -a -o "onset0=[0-9.]*" $SL | head -1)
echo "S50_C729_SMOKE1 tb $tb last $last | $ld | ls $ls1 headpen $hp | $ff $o0 $(date +%m-%d_%H:%M)" >> $ST
rm -rf $RUNS/*_$SM $I/cache/kit/$SM; echo "$(date -Is) deleted $SM run dir" >> $PL
[ "$tb" = 0 ] && [ "$last" = 10018 ] && [ -n "$ld" ] && [ "$ls1" != 0 ] && [ "$hp" != 0 ] && [ "$o0" = "onset0=1.0" ] && \
  [ "$ff" = "[FF] mode sets: 1 equally likely sets ['4+8']" ] || stopc "step1 smoke failed (see S50_C729_SMOKE1)"
until [ "$(cnt)" -le 1 ]; do sleep 30; done
launch $T1 "$E1" $NIT
echo "$(date -Is) started $T1 (§7.29 step 1, specialist dead [4+8] from t0, from pphpshare model_9999, $NIT it, GPU$G)" >> $PL
echo "S50_C729_TRAIN_START $T1 gpu$G $(date +%m-%d_%H:%M)" >> $ST
L=runs/_console/$T1.log; sleep 200
grep -a -q Traceback $L && { sleep 30; alive $T1 || stopc "$T1 traceback at start"; }
while alive $T1; do sleep 120; done; sleep 30
d=$(ls -d $RUNS/*_$T1 | tail -1); ck=$(ls $d | grep "^model_[0-9]*.pt$" | sort -t_ -k2 -n | tail -1)
echo "S50_C729_TRAINED $T1 $ck tb=$(grep -a -c Traceback $L) | $(grep -a 'Mean episode length' $L | tail -1 | tr -s ' ') $(date +%m-%d_%H:%M)" >> $ST
[ "$ck" = $LAST ] && [ "$(grep -a -c Traceback $L)" = 0 ] || stopc "$T1 did not finish cleanly (last ckpt $ck)"
grep -q "^$K1|" $SC/cm_models.txt || echo "$K1|$T1|contextual_rl|full|$LAST" >> $SC/cm_models.txt
d720a $K1; echo "S50_C729_QUEUED $K1 SPC_D720a jobs $(date +%m-%d_%H:%M)" >> $ST; wk
# ---------------- gate (slot stays reserved via $HOLD) ----------------
waitjob SPC_D720a_$K1 8 || stopc "eval SPC_D720a_$K1 failed twice or not done in 8 h"
gl=$($PY $SC/chain729_gate.py gate results/ca/SPC_D720a_$K1.npz $PHS_FL $GABS $GMAR 2>&1 | tail -1)
echo "S50_C729_GATE $K1 case a 5 s normal rule: $gl $(date +%m-%d_%H:%M)" >> $ST
case "$gl" in
  *"-> PASS") ;;
  *"-> MISS") echo "S50_C729_GATE_MISSED aFL did not reach the gate; step 2 ($T2) NOT run $(date +%m-%d_%H:%M)" >> $ST
              echo "$(date -Is) chain729: gate missed, step 2 not run; GPU0 reservation released" >> $PL; rm -f $HOLD; echo "gate missed" > $DONE; exit 0;;
  *) stopc "gate script error: $gl";;
esac
# ---------------- step 2 ----------------
AFL=$d/$LAST; mkdir -p $TD
{ echo "# 12-10 §7.29 chain729: two teachers (bFL 8+12, aFL 4+8); mirrors 9+13 / 5+9 added by sampler and TeachLoss"
  echo "8+12|$BFL"; echo "4+8|$AFL"; } > $TD/teachers.txt
SM=go2w_tchS2_smoke; SL=runs/_console/$SM.log
until [ "$(cnt)" -le 1 ]; do sleep 30; done
launch $SM "$E2" 20; echo "$(date -Is) started $SM (§7.29 step 2 smoke, 20 it, GPU$G: $E2)" >> $PL
smoke_end $SM
tb=$(grep -a -c Traceback $SL); last=$(grep -a "Learning iteration" $SL | tail -1 | grep -o "[0-9]*/" | tr -d /)
nt=$(grep -a -c "\[TEACH\]   teacher" $SL); t1=$(grep -a "\[TEACH\] GRAM_TEACH=" $SL | head -1 | cut -c1-200)
fm=$(grep -a "\[TEACH\] first minibatch" $SL | head -1); up=$(grep -a "\[UPW\] GRAM_TEACH_UPW" $SL | head -1 | cut -c1-220)
ld=$(grep -a "Loading model checkpoint" $SL | head -1 | grep -o "[^/]*/model_9999.pt")
echo "S50_C729_SMOKE2 $SM last_it $last tb $tb teachers $nt | $t1 | $fm | $up | $ld $(date +%m-%d_%H:%M)" >> $ST
rm -rf $RUNS/*_$SM $I/cache/kit/$SM; echo "$(date -Is) deleted $SM run dir" >> $PL
upok=1; for s in 8+12 9+13 4+8 5+9; do echo "$up" | grep -q "'$s'" || upok=0; done
[ "$tb" = 0 ] && [ "$last" = 10018 ] && [ "$nt" = 2 ] && [ -n "$t1" ] && [ -n "$fm" ] && [ "$upok" = 1 ] && [ -n "$ld" ] || \
  stopc "step2 smoke failed (see S50_C729_SMOKE2)"
until [ "$(cnt)" -le 1 ]; do sleep 30; done
launch $T2 "$E2" $NIT
echo "$(date -Is) started $T2 (§7.29 step 2, two teachers bFL 8+12 + aFL 4+8, $E2, from $SRC model_9999, $NIT it, GPU$G)" >> $PL
echo "S50_C729_TRAIN_START $T2 gpu$G $(date +%m-%d_%H:%M)" >> $ST
L=runs/_console/$T2.log; sleep 200; d=$(ls -d $RUNS/*_$T2 | tail -1)
grep -a -q Traceback $L && { sleep 30; alive $T2 || stopc "$T2 traceback at start"; }
until grep -a -q "\[UPW\] it~500:" $L || ! alive $T2; do sleep 120; done
e1=$(grep -a "\[UPW\] it~100:" $L | head -1 | sed 's/.*not guided) [0-9]* \/ \([0-9.]*\).*/\1/'); e5=$(grep -a "\[UPW\] it~500:" $L | head -1 | sed 's/.*not guided) [0-9]* \/ \([0-9.]*\).*/\1/')
fl=$(awk -v a="$e1" -v b="$e5" 'BEGIN{print (a > 0 && b < 0.8 * a) ? "DROP_OVER_20PCT" : "ok"}')
echo "S50_C729_EPLEN500 $T2 non-guided faulted mean episode length it~100 $e1 -> it~500 $e5 : $fl | $(grep -a '\[TEACH\] it ' $L | tail -1 | cut -c1-200) $(date +%m-%d_%H:%M)" >> $ST
until [ -f $d/model_11000.pt ] || ! alive $T2; do sleep 120; done
[ -f $d/model_11000.pt ] && { sleep 60; qk TCHe10 $T2 model_11000.pt; }
while alive $T2; do sleep 120; done; sleep 30; rm -f $HOLD
echo "$(date -Is) chain729: $T2 ended, GPU0 reservation released" >> $PL
ck=$(ls $d | grep "^model_[0-9]*.pt$" | sort -t_ -k2 -n | tail -1)
echo "S50_C729_TRAINED $T2 $ck tb=$(grep -a -c Traceback $L) | $(grep -a '\[TEACH\] it ' $L | tail -1 | cut -c1-220) $(date +%m-%d_%H:%M)" >> $ST
[ "$ck" = $LAST ] && [ "$(grep -a -c Traceback $L)" = 0 ] || stopc "$T2 did not finish cleanly (last ckpt $ck)"
qk TCHe15 $T2 $LAST
ok=1; for k in TCHe10 TCHe15; do for s in D720b D720a D720bTB D720aTB B2 S3; do waitjob ${k}_$s 10 || ok=0; done; done
$PY $SC/ca_tch.py results/ca results/ca/groups_B2.json PHS100 TCHa10 TCHa15 TCHe10 TCHe15 > results/ca/ca_tch_729.md 2>&1
echo "S50_C729_RULE $($PY $SC/chain729_gate.py rule results/ca results/ca/groups_B2.json TCHe10 TCHe15 2>&1 | tail -1) (evals complete: $ok; table results/ca/ca_tch_729.md) $(date +%m-%d_%H:%M)" >> $ST
echo "finished (evals complete: $ok)" > $DONE
echo "S50_C729_ALL_DONE $(date +%m-%d_%H:%M)" >> $ST
