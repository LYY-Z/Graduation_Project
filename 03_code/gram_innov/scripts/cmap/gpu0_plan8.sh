#!/bin/bash
# 12-10 02:15 GPU0 plan v8 = gpu0_plan7.sh + coordinator 02:10: every resumed run with GRAM_NORM_RESUME_COUNT=1 (normaliser count
#   fix, §7.29 diagnostic); stage A rerun as go2w_tchS1ancN_s1 / go2w_tchS1decN_s1 (pre-fix e1 / f1 stopped); stage B = aFL + (aN)
#   go2w_tchSN_s1 (= pair-1 (a) recipe + fix, keys TCHh10 / TCHh15); augstd after both B runs have launched, in the first freed slot.
#   Smokes must show [NORM-RESUME]; e1N's first-minibatch anchor loss must be < 0.01. plan7 header follows.
# 12-10 01:20 GPU0 plan v7 (coordinator ~01:15 re-order). Sole launcher of our GPU0 trainings from now on. Replaces chain729v2_run.sh,
# gpu0_plan6.sh and augstd_run2.sh (all three only waiting, stopped 01:16; nothing launched). The gpu0_plan4.sh subshell (pid 1489013)
# only runs teach_run.sh (pair 2) and then writes one status line; teach_run.sh launches nothing after pair 2.
# Stage A (after pair 2's trainings have ended): single teacher bFL (8+12, mirror 9+13), UPW 0.10, 1500 it from pphpshare model_9999:
#   (e1) go2w_tchS1anc_s1 + GRAM_TEACH_ANCHOR=<pphpshare model_9999> GRAM_TEACH_ANCHOR_BETA=1.0 -> TCHe10 / TCHe15
#   (f1) go2w_tchS1dec_s1 + GRAM_TEACH_DECAY_ITS=500                                         -> TCHf10 / TCHf15
#   side by side, each after its own 20-it smoke. Rule (RULE_AMIN 0.626): chain729_gate.py rule over both checkpoints.
# Stage B (after both stage-A trainings ended): aFL specialist (§7.29 step 1 + gate, copied from chain729_run.sh) in one slot,
#   go2w_mid64hpaugstd_s1 (augstd_run2.sh recipe, 5000 it, GPU0 only) in the other; MAG5k evals queued at the end as before.
# Stage C (aFL gate PASS and stage-A rules known): ONE two-teacher run (bFL 8+12 + aFL 4+8) with the remedy that passed
#   (both -> higher case-b front-leg mean over the two checkpoints; neither -> not run, status line), keys TCHg10 / TCHg15, rule a >= 0.80.
# Then ml4 last (mid64var_run.sh smoke + run, as plan5), only after every other launch of this plan is done.
# Race safety: every launch goes through take(): mkdir lock tmp/g0_launch.lock, count = max(ps + CUDA_VISIBLE_DEVICES, nvidia-smi)
#   <= 1, launch, wait until the new python is visible in ps, unlock. After each launch a 150 s re-check: if GPU0 has >= 3 of ours,
#   SIGINT the run just launched (logged) and stop that branch (no automatic retry).
# Usage: gpu0_plan8.sh dry | run
I=/data3/robotic_dog/lyy_ws/gram_innov; RUNS=$I/runs/unitree_go2w_custom; SC=$I/scripts/cmap; ST=$I/logs_console/sp_status.log; J=$SC/ca_jobs_ppshare.txt
MODE=${1:-dry}; G=0; PL=logs_console/PAUSED_FOR_USER.txt; NIT=1500; LAST=model_11498.pt; PY=/data3/robotic_dog/lyy_ws/gram_compatibility/envs/lyy_gram_smoke_py311/bin/python
LK=$I/tmp/g0_launch.lock; PHS_FL=0.643; GABS=0.85; GMAR=0.10
cd $I
SRC=$(ls $RUNS | grep "_go2w_pphpshare_s1$" | tail -1); BFL=$(ls -d $RUNS/*_go2w_specbFL_s1 | tail -1)/model_11498.pt; ANC=$RUNS/$SRC/model_9999.pt
alive() { ps -u robotic_dog -o args= | grep -v grep | grep -q -- "--run_name $1 "; }
alive_sh() { ps -u robotic_dog -o args= | grep -v grep | grep -q "$1"; }
wk() { ps -u robotic_dog -o args= | grep -v grep | grep -q "ca_worker.sh 1 pshw1 " || \
         setsid nohup bash $SC/ca_worker.sh 1 pshw1 $J > /dev/null 2>&1 < /dev/null & }
ours_gpu() { nvidia-smi --query-compute-apps=pid --format=csv,noheader -i $1 | while read -r p; do
      tr '\0' ' ' < /proc/$p/cmdline 2>/dev/null | grep -E -q "lyy_ws.*(source.train|train_moe_ft)" && echo x; done | wc -l; }
ours_ps() { local n=0; for p in $(ps -u robotic_dog -o pid=,args= | grep -v grep | grep -E "python -u -m source.train --run_name" | grep -v "timeout" | awk '{print $1}'); do
    tr '\0' '\n' < /proc/$p/environ 2>/dev/null | grep -q "^CUDA_VISIBLE_DEVICES=$1$" && n=$((n+1)); done; echo $n; }
cnt() { local a=$(ours_ps $G) b=$(ours_gpu $G); echo $(( a > b ? a : b )); }
add() { grep -q "^${1%%|*}|" $J || echo "$1" >> $J; }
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
  echo "S51_QUEUED $K $2 $3 $(date +%m-%d_%H:%M)" >> $ST; wk; }
launch_ft() {   # launch_ft <tag> <env> <iterations>  (fine-tune from pphpshare model_9999)
  ( export $2; AR=$(sed "s/--max_iterations 10000/--max_iterations $3/" tmp/pp_args.txt)
    bash scripts/run_wfam.sh $G $1 8 $AR --load_run $SRC --checkpoint model_9999.pt >> $ST ); }
take() {   # take <tag> <launch command...>: serialised launch into a GPU0 slot (count <= 1), returns after the python is visible
  local T=$1; shift
  while true; do
    if mkdir $LK 2> /dev/null; then
      if [ "$(cnt)" -le 1 ]; then
        "$@"; local t0=$(date +%s); until alive $T || [ $(( $(date +%s) - t0 )) -gt 120 ]; do sleep 5; done; sleep 10; rmdir $LK; break; fi
      rmdir $LK; fi
    sleep 30; done; }
guard() {   # guard <tag> <branch name>: 150 s after the launch, >= 3 of ours on GPU0 -> SIGINT this run, stop the branch
  sleep 150
  if [ "$(cnt)" -ge 3 ]; then
    for p in $(ps -u robotic_dog -o pid=,args= | grep -v grep | grep -- "source.train --run_name $1 " | grep -v timeout | awk '{print $1}'); do
      kill -INT $p && echo "$(date -Is) SIGINT $1 python pid $p: GPU0 had 3 of our trainings after the launch; branch $2 stopped" >> $PL; done
    echo "S51_STOPPED $2: 3 trainings on GPU0 after launching $1 (SIGINT, no retry) $(date +%m-%d_%H:%M)" >> $ST; return 1; fi; return 0; }
smoke_end() {   # wait for it 10018 / exit / 900 s, SIGINT own python if still alive (as spec_run.sh)
  local SM=$1 SL=runs/_console/$1.log t0=$(date +%s)
  until grep -a -q "Learning iteration 10018/" $SL || ! alive $SM || [ $(( $(date +%s) - t0 )) -gt 900 ]; do sleep 10; done; sleep 20
  if alive $SM; then
    for p in $(ps -u robotic_dog -o pid=,args= | grep -v grep | grep -- "source.train --run_name $SM " | grep -v timeout | awk '{print $1}'); do
      kill -INT $p && echo "$(date -Is) SIGINT $SM python pid $p (smoke done / validation phase; cmdline+owner checked by ps -u)" >> $PL; done
    sleep 40; fi; }
waitjob() {
  local t0=$(date +%s)
  until [ -f results/ca/$1.json ]; do
    [ "$(cat results/ca/.fail/$1 2>/dev/null || echo 0)" -ge 2 ] && return 1
    [ $(( $(date +%s) - t0 )) -gt $(( $2 * 3600 )) ] && return 1
    wk; sleep 120; done; sleep 5; return 0; }
arm() {   # arm <name> <tag> <env> <key10> <key15> <n teacher lines> <UPW sets> <RULE_AMIN>; result: tmp/g7_<name>.rule
  local A=$1 T=$2 EV=$3 K10=$4 K15=$5 NTX=$6 USETS=$7 AMIN=$8 SM=${2%_s1}_smoke; local SL=runs/_console/$SM.log L=runs/_console/$2.log R=tmp/g7_$1.rule
  astop() { echo "S51_STOPPED arm $A ($T): $1 $(date +%m-%d_%H:%M)" >> $ST; echo "$(date -Is) gpu0_plan7 arm $A stopped: $1 (no retry)" >> $PL
    echo "STOPPED $1" > $R; exit 1; }
  take $SM launch_ft $SM "$EV" 20; echo "$(date -Is) started $SM (arm $A smoke, 20 it, GPU$G: $EV)" >> $PL
  smoke_end $SM
  local tb=$(grep -a -c Traceback $SL) last=$(grep -a "Learning iteration" $SL | tail -1 | grep -o "[0-9]*/" | tr -d /)
  local nt=$(grep -a -c "\[TEACH\]   teacher" $SL) fm=$(grep -a "\[TEACH\] first minibatch" $SL | head -1)
  local up=$(grep -a "\[UPW\] GRAM_TEACH_UPW" $SL | head -1 | cut -c1-220) ld=$(grep -a "Loading model checkpoint" $SL | head -1 | grep -o "[^/]*/model_9999.pt")
  local xl x2 ntx=$NTX
  local nr=$(grep -a "\[NORM-RESUME\] GRAM_NORM_RESUME_COUNT=1" $SL | head -1 | cut -c1-140)
  if echo "$EV" | grep -q GRAM_TEACH_ANCHOR=; then ntx=$((NTX+1))   # the anchor is loaded by the same function (same [TEACH] teacher line)
    xl=$(grep -a "\[TEACH-ANCHOR\] GRAM_TEACH_ANCHOR=" $SL | head -1 | cut -c1-160); x2=$(grep -a "\[TEACH-ANCHOR\] first minibatch" $SL | head -1)
  elif echo "$EV" | grep -q GRAM_TEACH_DECAY_ITS=; then xl=$(grep -a "\[TEACH-DECAY\] GRAM_TEACH_DECAY_ITS=500" $SL | head -1 | cut -c1-160); x2=$(grep -a "\[TEACH-X\] it" $SL | head -1 | cut -c1-160); [ -z "$x2" ] && x2="-"
  else xl=$(grep -a "\[TEACH\] GRAM_TEACH=" $SL | head -1 | cut -c1-160); x2="-"; fi
  echo "S51_SMOKE_$A $SM last_it $last tb $tb teacher_lines $nt (expect $ntx) | $nr | $fm | $xl | $x2 | $up | $ld $(date +%m-%d_%H:%M)" >> $ST
  rm -rf $RUNS/*_$SM $I/cache/kit/$SM; echo "$(date -Is) deleted $SM run dir" >> $PL
  local upok=1; for s in $USETS; do echo "$up" | grep -q "'$s'" || upok=0; done
  [ "$tb" = 0 ] && [ "$last" = 10018 ] && [ "$nt" = "$ntx" ] && [ -n "$fm" ] && [ -n "$xl" ] && [ -n "$x2" ] && [ "$upok" = 1 ] && [ -n "$ld" ] && [ -n "$nr" ] || astop "smoke failed (see S51_SMOKE_$A)"
  if echo "$EV" | grep -q GRAM_TEACH_ANCHOR=; then
    local av=$(echo "$x2" | sed 's/.*samples) \([0-9.e+-]*\) x anchor.*/\1/'); awk -v v="$av" 'BEGIN{exit !(v + 0 < 0.01)}' || astop "anchor loss at first minibatch $av not < 0.01"; fi
  take $T launch_ft $T "$EV" $NIT
  echo "$(date -Is) started $T (arm $A, $EV, from $SRC model_9999, $NIT it, GPU$G)" >> $PL
  echo "S51_TRAIN_START $T gpu$G $(date +%m-%d_%H:%M)" >> $ST
  guard $T "arm $A" || { echo "STOPPED 3-run guard" > $R; exit 1; }
  sleep 50; local d=$(ls -d $RUNS/*_$T | tail -1)
  grep -a -q Traceback $L && { sleep 30; alive $T || astop "$T traceback at start"; }
  until grep -a -q "\[UPW\] it~500:" $L || ! alive $T; do sleep 120; done
  local e1=$(grep -a "\[UPW\] it~100:" $L | head -1 | sed 's/.*not guided) [0-9]* \/ \([0-9.]*\).*/\1/') e5=$(grep -a "\[UPW\] it~500:" $L | head -1 | sed 's/.*not guided) [0-9]* \/ \([0-9.]*\).*/\1/')
  local fl=$(awk -v a="$e1" -v b="$e5" 'BEGIN{print (a > 0 && b < 0.8 * a) ? "DROP_OVER_20PCT" : "ok"}')
  echo "S51_EPLEN500 $T non-guided faulted mean episode length it~100 $e1 -> it~500 $e5 : $fl | $(grep -a '\[TEACH-X\] it ' $L | tail -1 | cut -c1-160) $(date +%m-%d_%H:%M)" >> $ST
  until [ -f $d/model_11000.pt ] || ! alive $T; do sleep 120; done
  [ -f $d/model_11000.pt ] && { sleep 60; qk $K10 $T model_11000.pt; }
  while alive $T; do sleep 120; done; sleep 30
  local ck=$(ls $d | grep "^model_[0-9]*.pt$" | sort -t_ -k2 -n | tail -1)
  echo "S51_TRAINED $T $ck tb=$(grep -a -c Traceback $L) | $(grep -a '\[TEACH\] it ' $L | tail -1 | cut -c1-160) | $(grep -a '\[TEACH-X\] it ' $L | tail -1 | cut -c1-160) $(date +%m-%d_%H:%M)" >> $ST
  [ "$ck" = $LAST ] && [ "$(grep -a -c Traceback $L)" = 0 ] || astop "$T did not finish cleanly (last ckpt $ck)"
  qk $K15 $T $LAST; touch tmp/g7_$A.trained
  local ok=1; for k in $K10 $K15; do for s in D720b D720a D720bTB D720aTB B2 S3; do waitjob ${k}_$s 10 || ok=0; done; done
  local rl=$(RULE_AMIN=$AMIN $PY $SC/chain729_gate.py rule results/ca results/ca/groups_B2.json $K10 $K15 2>&1 | tail -1)
  local fb=$($PY - $K10 $K15 <<'EOF' 2>&1 | tail -1
import sys, ast, json, os, numpy as np
src = open("scripts/cmap/chain729_gate.py").read().split('if __name__')[0]; ns = {"__file__": os.path.abspath("scripts/cmap/chain729_gate.py")}; exec(src, ns)
v = [ns["front"](ns["ld"]("results/ca", k, "D720b")) for k in sys.argv[1:]]; print(f"{np.mean(v):.4f}")
EOF
)
  echo "S51_RULE arm $A $rl (case-a threshold $AMIN; evals complete: $ok; case-b front mean over both checkpoints $fb) $(date +%m-%d_%H:%M)" >> $ST
  echo "$rl | FB $fb | complete $ok" > $R; exit 0; }
pair2_done() { grep -q "S43_TCH_ALL_DONE\|S43_TCH_SMOKE_FAILED" $ST || { grep -q "S43_TCH_TRAINED go2w_tchP_s1" $ST && grep -q "S43_TCH_TRAINED go2w_upwP_s1" $ST; } || \
               { ! alive go2w_tchP_s1 && ! alive go2w_upwP_s1 && grep -q "S43_TCH_TRAIN_START go2w_upwP_s1" $ST; }; }
if [ "$MODE" = dry ]; then
  echo "== dry $(date): SRC=$SRC BFL ok=$([ -f $BFL ] && echo y) ANC ok=$([ -f $ANC ] && echo y) cnt0=$(cnt) pair2_done=$(pair2_done && echo y || echo n) lock=$([ -d $LK ] && echo HELD || echo free)"
  echo "rule fn TCHa10 TCHa15 (0.626): $(RULE_AMIN=0.626 $PY $SC/chain729_gate.py rule results/ca results/ca/groups_B2.json TCHa10 TCHa15)"
  fb=$($PY - TCHa10 TCHa15 <<'EOF' 2>&1 | tail -1
import sys, ast, json, os, numpy as np
src = open("scripts/cmap/chain729_gate.py").read().split('if __name__')[0]; ns = {"__file__": os.path.abspath("scripts/cmap/chain729_gate.py")}; exec(src, ns)
v = [ns["front"](ns["ld"]("results/ca", k, "D720b")) for k in sys.argv[1:]]; print(f"{np.mean(v):.4f}")
EOF
); echo "case-b front mean TCHa10/TCHa15 (expect (0.985+0.978)/2 = 0.981): $fb"
  exit 0; fi
[ "$MODE" = run ] || exit 1
rm -f tmp/g7_*.rule tmp/g7_*.trained tmp/g7_*.started; rmdir $LK 2> /dev/null
echo "S51_G0_PLAN8_START (normaliser fix on every resumed run) A: tchS1ancN + tchS1decN now | B: aFL + aN (tchSN), augstd in the first slot they free | C: one two-teacher run | ml4 last $(date +%m-%d_%H:%M)" >> $ST
# ---------------- stage A ----------------
until pair2_done; do sleep 30; done
TA=$I/tmp/teach1; mkdir -p $TA; { echo "# 12-10 stage A: single teacher bFL (FL knee+wheel), mirror 9+13 by sampler / TeachLoss"; echo "8+12|$BFL"; } > $TA/teachers.txt
EA="GRAM_FAULT_FAMILY=1 GRAM_FF_MODE=kdead GRAM_HEAD_PEN=1 GRAM_TEACH_UPW=0.10 GRAM_TEACH_SETS=8+12 GRAM_SAVE_EVERY=500 GRAM_LEGSHARE=1 GRAM_TEACH=$TA GRAM_TEACH_BETA=1.0 GRAM_NORM_RESUME_COUNT=1"
( arm e1 go2w_tchS1ancN_s1 "$EA GRAM_TEACH_ANCHOR=$ANC GRAM_TEACH_ANCHOR_BETA=1.0" TCHe10 TCHe15 1 "8+12 9+13" 0.626 ) &
sleep 20
( arm f1 go2w_tchS1decN_s1 "$EA GRAM_TEACH_DECAY_ITS=500" TCHf10 TCHf15 1 "8+12 9+13" 0.626 ) &
# ---------------- stage B: after both stage-A trainings ended (or their arm stopped) ----------------
until { [ -f tmp/g7_e1.trained ] || [ -f tmp/g7_e1.rule ]; } && { [ -f tmp/g7_f1.trained ] || [ -f tmp/g7_f1.rule ]; } && \
      ! alive go2w_tchS1ancN_s1 && ! alive go2w_tchS1decN_s1; do sleep 60; done
echo "S51_STAGE_B start $(date +%m-%d_%H:%M)" >> $ST
( # aFL specialist = chain729_run.sh step 1 + gate (unchanged)
  T1=go2w_specaFL_s1; K1=SPCaFL; SM=go2w_specaFL_smoke; SL=runs/_console/go2w_specaFL_smoke.log
  E1="GRAM_FAULT_FAMILY=1 GRAM_FF_MODE=sets GRAM_FF_SETS=4+8 GRAM_FF_ONSET0=1 GRAM_HEAD_PEN=1 GRAM_LEGSHARE=1 GRAM_SAVE_EVERY=500 GRAM_NORM_RESUME_COUNT=1"
  bstop() { echo "S51_STOPPED aFL: $1 $(date +%m-%d_%H:%M)" >> $ST; echo "STOPPED $1" > tmp/g7_gate.rule; touch tmp/g7_aFL.started; exit 1; }
  take $SM launch_ft $SM "$E1" 20; echo "$(date -Is) started $SM (§7.29 step 1 smoke, 20 it, GPU$G)" >> $PL
  smoke_end $SM
  tb=$(grep -a -c Traceback $SL); last=$(grep -a "Learning iteration" $SL | tail -1 | grep -o "[0-9]*/" | tr -d /)
  ld=$(grep -a "Loading model checkpoint" $SL | head -1 | grep -o "[^/]*/model_9999.pt"); ls1=$(grep -a -c "\[LS\] GRAM_LEGSHARE=1" $SL); hp=$(grep -a -c "\[HEADPEN\]" $SL)
  ff=$(grep -a -o "\[FF\] mode sets: [0-9]* equally likely sets \[[^]]*\]" $SL | head -1); o0=$(grep -a -o "onset0=[0-9.]*" $SL | head -1)
  echo "S51_SMOKE_aFL tb $tb last $last | $ld | ls $ls1 headpen $hp | $ff $o0 $(date +%m-%d_%H:%M)" >> $ST
  rm -rf $RUNS/*_$SM $I/cache/kit/$SM; echo "$(date -Is) deleted $SM run dir" >> $PL
  [ "$tb" = 0 ] && [ "$last" = 10018 ] && [ -n "$ld" ] && [ "$ls1" != 0 ] && [ "$hp" != 0 ] && [ "$o0" = "onset0=1.0" ] && [ "$(grep -a -c '\[NORM-RESUME\] GRAM_NORM_RESUME_COUNT=1' $SL)" != 0 ] && \
    [ "$ff" = "[FF] mode sets: 1 equally likely sets ['4+8']" ] || bstop "smoke failed (see S51_SMOKE_aFL)"
  take $T1 launch_ft $T1 "$E1" $NIT
  echo "$(date -Is) started $T1 (§7.29 step 1, specialist dead [4+8] from t0, $NIT it, GPU$G)" >> $PL; echo "S51_TRAIN_START $T1 gpu$G $(date +%m-%d_%H:%M)" >> $ST; touch tmp/g7_aFL.started
  guard $T1 aFL || { echo "STOPPED 3-run guard" > tmp/g7_gate.rule; exit 1; }
  L=runs/_console/$T1.log; sleep 50; grep -a -q Traceback $L && { sleep 30; alive $T1 || bstop "$T1 traceback at start"; }
  while alive $T1; do sleep 120; done; sleep 30
  d=$(ls -d $RUNS/*_$T1 | tail -1); ck=$(ls $d | grep "^model_[0-9]*.pt$" | sort -t_ -k2 -n | tail -1)
  echo "S51_TRAINED $T1 $ck tb=$(grep -a -c Traceback $L) | $(grep -a 'Mean episode length' $L | tail -1 | tr -s ' ') $(date +%m-%d_%H:%M)" >> $ST
  [ "$ck" = $LAST ] && [ "$(grep -a -c Traceback $L)" = 0 ] || bstop "$T1 did not finish cleanly (last ckpt $ck)"
  touch tmp/g7_aFL.trained
  grep -q "^$K1|" $SC/cm_models.txt || echo "$K1|$T1|contextual_rl|full|$LAST" >> $SC/cm_models.txt
  d720a $K1; echo "S51_QUEUED $K1 SPC_D720a jobs $(date +%m-%d_%H:%M)" >> $ST; wk
  waitjob SPC_D720a_$K1 8 || bstop "eval SPC_D720a_$K1 failed twice or not done in 8 h"
  gl=$($PY $SC/chain729_gate.py gate results/ca/SPC_D720a_$K1.npz $PHS_FL $GABS $GMAR 2>&1 | tail -1)
  echo "S51_GATE $K1 case a 5 s normal rule: $gl $(date +%m-%d_%H:%M)" >> $ST
  echo "$gl | AFL $d/$LAST" > tmp/g7_gate.rule ) &
sleep 20
( arm aN go2w_tchSN_s1 "$EA" TCHh10 TCHh15 1 "8+12 9+13" 0.626 ) &   # pair-1 (a) recipe + fix (EA has the fix)
sleep 20
( # augstd = augstd_run2.sh recipe, GPU0 only; starts after aFL and aN have both launched (or stopped), in the first slot they free
  until [ -f tmp/g7_aFL.started ] && { alive go2w_tchSN_s1 || [ -f tmp/g7_aN.rule ]; }; do sleep 30; done
  T=go2w_mid64hpaugstd_s1; P=$I/results/ca/mid64_pick.txt
  A=$(grep "^A_LIST=" $P | cut -d= -f2); B=$(grep "^B_LIST=" $P | cut -d= -f2)
  SETS=""; for c in ${A//;/ }; do for r in 1 2 3 4 5 6 7; do SETS="$SETS;$c"; done; done
  for r in $(seq 192); do SETS="$SETS;"; done; SETS=${SETS#;}
  la() { ( export GRAM_FAULT_FAMILY=1 GRAM_FF_MODE=sets GRAM_FF_SETS="$SETS" GRAM_HEAD_PEN=1 GRAM_SYM_AUG=1 GRAM_SAVE_EVERY=2500
           AR=$(sed "s/--max_iterations 10000/--max_iterations 5000/" tmp/mini_args.txt); bash scripts/run_wfam.sh $G $T 12 $AR >> $ST ); }
  take $T la
  echo "$(date -Is) started $T (§7.21 standard augmentation = A's recipe, to the end regardless of the health check, GPU$G, gpu0_plan7)" >> $PL
  echo "S48_AUGSTD_TRAIN_START $T gpu$G $(date +%m-%d_%H:%M)" >> $ST; touch tmp/g7_aug.started
  guard $T augstd || exit 1
  L=runs/_console/$T.log
  echo "S48_AUGSTD_CHECK $T $(grep -a -o '\[FF\] mode sets: [0-9]* equally' $L | head -1) | $(grep -a -c '\[HEADPEN\]' $L) headpen | $(grep -a '\[SYM\] first minibatch' $L | head -1) | $(grep -a -c '\[SYM-ISFIX\]' $L) isfix | $(grep -a 'Learning iteration' $L | tail -1 | tr -s ' ') tb=$(grep -a -c Traceback $L) $(date +%m-%d_%H:%M)" >> $ST
  while alive $T; do sleep 120; done; sleep 30
  d=$(ls -d $RUNS/*_$T | tail -1); ck=$(ls $d | grep "^model_[0-9]*.pt$" | sort -t_ -k2 -n | tail -1)
  echo "S48_AUGSTD_TRAINED $T $ck tb=$(grep -a -c Traceback $L) $(date +%m-%d_%H:%M)" >> $ST
  if [ -n "$ck" ]; then K=MAG5k
    grep -q "^$K|" $SC/cm_models.txt || echo "$K|$T|contextual_rl|full|$ck" >> $SC/cm_models.txt
    for l in "MIDA_$K|ca|$K|4096|W_DMASK=grp:$A W_ONSET=250 W_MASK_SEED=11||full" "MIDAt0_$K|ca|$K|4096|W_DMASK=grp:$A W_ONSET=0 W_MASK_SEED=11||full" \
             "MIDN_$K|ca|$K|1024|W_DMASK=grp:; W_ONSET=250 W_MASK_SEED=11||full" "MIDB_$K|ca|$K|4096|W_DMASK=grp:$B W_ONSET=250 W_MASK_SEED=11||full" \
             "MIDBt0_$K|ca|$K|4096|W_DMASK=grp:$B W_ONSET=0 W_MASK_SEED=11||full"; do add "$l"; done
    echo "S48_AUGSTD_QUEUED $K $ck $(date +%m-%d_%H:%M)" >> $ST; wk; fi ) &
# ---------------- stage C: one two-teacher run with the remedy that passed ----------------
until [ -f tmp/g7_gate.rule ] && [ -f tmp/g7_e1.rule ] && [ -f tmp/g7_f1.rule ]; do sleep 60; done
GL=$(cat tmp/g7_gate.rule); RE=$(cat tmp/g7_e1.rule); RF=$(cat tmp/g7_f1.rule)
pe=0; pf=0; echo "$RE" | grep -q -- "-> REMOVES_DAMAGE" && pe=1; echo "$RF" | grep -q -- "-> REMOVES_DAMAGE" && pf=1
fbe=$(echo "$RE" | grep -o "FB [0-9.]*" | cut -d' ' -f2); fbf=$(echo "$RF" | grep -o "FB [0-9.]*" | cut -d' ' -f2)
PICK=
if ! echo "$GL" | grep -q -- "-> PASS"; then echo "S51_STAGE_C_NOT_RUN aFL gate not passed ($GL) $(date +%m-%d_%H:%M)" >> $ST
elif [ $pe = 0 ] && [ $pf = 0 ]; then echo "S51_STAGE_C_NOT_RUN neither stage-A remedy passed its rule -> ask the coordinator $(date +%m-%d_%H:%M)" >> $ST
else if [ $pe = 1 ] && [ $pf = 1 ]; then PICK=$(awk -v a="$fbe" -v b="$fbf" 'BEGIN{print (a >= b) ? "e" : "f"}'); elif [ $pe = 1 ]; then PICK=e; else PICK=f; fi; fi
if [ -n "$PICK" ]; then
  AFL=$(echo "$GL" | grep -o "AFL [^ ]*" | cut -d' ' -f2); TD=$I/tmp/teach2; mkdir -p $TD
  { echo "# 12-10 stage C: two teachers (bFL 8+12, aFL 4+8); mirrors 9+13 / 5+9 by sampler and TeachLoss"; echo "8+12|$BFL"; echo "4+8|$AFL"; } > $TD/teachers.txt
  EC="GRAM_FAULT_FAMILY=1 GRAM_FF_MODE=kdead GRAM_HEAD_PEN=1 GRAM_TEACH_UPW=0.10 GRAM_TEACH_SETS=8+12;4+8 GRAM_SAVE_EVERY=500 GRAM_LEGSHARE=1 GRAM_TEACH=$TD GRAM_TEACH_BETA=1.0 GRAM_NORM_RESUME_COUNT=1"
  [ $PICK = e ] && { EX="GRAM_TEACH_ANCHOR=$ANC GRAM_TEACH_ANCHOR_BETA=1.0"; TG=go2w_tchS2anc_s1; } || { EX="GRAM_TEACH_DECAY_ITS=500"; TG=go2w_tchS2dec_s1; }
  echo "S51_STAGE_C pick $PICK (e1 pass $pe FB $fbe, f1 pass $pf FB $fbf) -> $TG $(date +%m-%d_%H:%M)" >> $ST
  ( arm g $TG "$EC $EX" TCHg10 TCHg15 2 "8+12 9+13 4+8 5+9" 0.80 ) &
  until [ -f tmp/g7_g.rule ] || alive $TG; do sleep 60; done; fi
# ---------------- ml4 last ----------------
until [ -f tmp/g7_aug.started ]; do sleep 60; done   # ml4 last: after stage C has launched / was decided against, and augstd has started
CF=$(head -1 tmp/ml_coeff.txt | tr -d ' \n')
if [ -f tmp/ml4_ready ]; then
  until [ "$(cnt)" -le 1 ] && mkdir $LK 2> /dev/null; do sleep 60; done
  G_OVR=0 bash $SC/mid64var_run.sh smoke go2w_mid64hpml4_s1 MM4 "GRAM_MIRROR_LOSS=$CF GRAM_MIRROR_LOSS_GROUP=4" "\[MLOSS\] GRAM_MIRROR_LOSS_GROUP=4"; rc=$?; rmdir $LK
  [ $rc = 0 ] && { take go2w_mid64hpml4_s1 bash -c "G_OVR=0 WAIT_MAX=1 setsid nohup bash $SC/mid64var_run.sh run go2w_mid64hpml4_s1 MM4 'GRAM_MIRROR_LOSS=$CF GRAM_MIRROR_LOSS_GROUP=4' '\[MLOSS\] GRAM_MIRROR_LOSS_GROUP=4' > /dev/null 2>&1 < /dev/null &"; echo "S51_ML4_START $(date +%m-%d_%H:%M)" >> $ST; }
else echo "S51 ml4 not ready (no tmp/ml4_ready) $(date +%m-%d_%H:%M)" >> $ST; fi
wait
echo "S51_G0_PLAN8_DONE $(date +%m-%d_%H:%M)" >> $ST
