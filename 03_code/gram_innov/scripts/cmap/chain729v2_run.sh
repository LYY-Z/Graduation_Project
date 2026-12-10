#!/bin/bash
# 12-10 01:15 §7.29 v2 (coordinator 01:00 decision after the §7.27 pair-1 readout). Replaces chain729_run.sh, whose waiter was stopped
# at 01:01 before it had launched anything. Step 1 (aFL specialist) and the gate are copied unchanged from chain729_run.sh.
# Step 2 as installed there (go2w_tchS2_s1 = two teachers at beta 1 only) is NOT run. Instead two literature-form remedies, both with
# the teachers chosen by the gate (PASS: bFL 8+12 + aFL 4+8; MISS: bFL 8+12 only), UPW 0.10, 1500 it from pphpshare model_9999,
# save every 500, evals at model_11000 / model_11498 (teach_run.sh qk: _D720b _D720a _D720bTB _D720aTB _B2 _S3):
#   (e) go2w_tchS2anc_s1, keys TCHe10 / TCHe15: + GRAM_TEACH_ANCHOR=<pphpshare model_9999> GRAM_TEACH_ANCHOR_BETA=1.0
#       (every sample not guided by a specialist teacher is pulled to the frozen start policy). Uses the chain's reserved slot.
#   (f) go2w_tchS2dec_s1, keys TCHf10 / TCHf15: + GRAM_TEACH_DECAY_ITS=500 (beta * max(0, 1 - k/500)), no anchor. Next free GPU0 slot
#       (while augstd_run2.sh still waits, only if GPU0 has none of ours, as before), ahead of ml4 (gpu0_plan6.sh waits for
#       tmp/c729_f_claimed or tmp/c729_f_done).
# Each: 20-it smoke first (teacher / anchor load lines, [TEACH] first minibatch, [TEACH-ANCHOR] first minibatch or [TEACH-DECAY],
# [UPW] sets, model_9999 loaded, it 10018, no traceback). Any failure -> that arm stops (status S50_C729_STOPPED), no retry.
# Never 3 of ours on GPU0: count = max(ps + CUDA_VISIBLE_DEVICES, nvidia-smi); (f) also counts the slot held for (e) while (e) is not running.
# Rule (both): chain729_gate.py rule, RULE_AMIN 0.80 (two teachers) or 0.626 (gate missed, bFL only).
# Usage: chain729v2_run.sh dry | run
I=/data3/robotic_dog/lyy_ws/gram_innov; RUNS=$I/runs/unitree_go2w_custom; SC=$I/scripts/cmap; ST=$I/logs_console/sp_status.log; J=$SC/ca_jobs_ppshare.txt
MODE=${1:-dry}; G=0; PL=logs_console/PAUSED_FOR_USER.txt; NIT=1500; LAST=model_11498.pt; PY=/data3/robotic_dog/lyy_ws/gram_compatibility/envs/lyy_gram_smoke_py311/bin/python
T1=go2w_specaFL_s1; K1=SPCaFL; TD=$I/tmp/teach2; HOLD=$I/tmp/chain729_hold; DONE=$I/tmp/chain729_done; CLM=$I/tmp/chain729_claimed
FCLM=$I/tmp/c729_f_claimed; FDONE=$I/tmp/c729_f_done; EDONE=$I/tmp/c729_e_done
TE=go2w_tchS2anc_s1; TF=go2w_tchS2dec_s1
PHS_FL=0.643; GABS=0.85; GMAR=0.10
cd $I
SRC=$(ls $RUNS | grep "_go2w_pphpshare_s1$" | tail -1); BFL=$(ls -d $RUNS/*_go2w_specbFL_s1 | tail -1)/model_11498.pt; ANC=$RUNS/$SRC/model_9999.pt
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
e_run() { alive go2w_tchS2anc_smoke || alive $TE; }
f_can() { local c=$(cnt); [ -f $HOLD ] && ! e_run && c=$((c+1)); if aug_wait; then [ "$c" = 0 ]; else [ "$c" -le 1 ]; fi; }
add() { grep -q "^${1%%|*}|" $J || echo "$1" >> $J; }
stopc() { echo "S50_C729_STOPPED $1 $(date +%m-%d_%H:%M)" >> $ST; echo "$(date -Is) chain729v2 stopped: $1 (no retry; GPU0 reservation released)" >> $PL
  rm -f $HOLD; echo "stopped: $1" > $DONE; touch $FDONE $EDONE; exit 1; }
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
arm() {   # arm <e|f> <tag> <env> <key10> <key15>  (runs in a subshell; a failure stops only this arm)
  local A=$1 T=$2 EV=$3 K10=$4 K15=$5 SM=${2%_s1}_smoke; local SL=runs/_console/$SM.log L=runs/_console/$2.log
  astop() { echo "S50_C729_STOPPED arm $A ($T): $1 $(date +%m-%d_%H:%M)" >> $ST; echo "$(date -Is) chain729v2 arm $A stopped: $1 (no retry)" >> $PL
    [ $A = e ] && { rm -f $HOLD; touch $EDONE; }; [ $A = f ] && touch $FDONE; exit 1; }
  if [ $A = e ]; then until [ "$(cnt)" -le 1 ]; do sleep 30; done; else until f_can; do sleep 30; done; fi
  launch $SM "$EV" 20; echo "$(date -Is) started $SM (§7.29 v2 arm $A smoke, 20 it, GPU$G: $EV)" >> $PL
  smoke_end $SM
  local tb=$(grep -a -c Traceback $SL) last=$(grep -a "Learning iteration" $SL | tail -1 | grep -o "[0-9]*/" | tr -d /)
  local nt=$(grep -a -c "\[TEACH\]   teacher" $SL) fm=$(grep -a "\[TEACH\] first minibatch" $SL | head -1)
  local up=$(grep -a "\[UPW\] GRAM_TEACH_UPW" $SL | head -1 | cut -c1-220) ld=$(grep -a "Loading model checkpoint" $SL | head -1 | grep -o "[^/]*/model_9999.pt")
  local xl x2
  if [ $A = e ]; then xl=$(grep -a "\[TEACH-ANCHOR\] GRAM_TEACH_ANCHOR=" $SL | head -1 | cut -c1-160); x2=$(grep -a "\[TEACH-ANCHOR\] first minibatch" $SL | head -1)
  else xl=$(grep -a "\[TEACH-DECAY\] GRAM_TEACH_DECAY_ITS=500" $SL | head -1 | cut -c1-160); x2=$(grep -a "\[TEACH-X\] it" $SL | head -1 | cut -c1-160); [ -z "$x2" ] && x2="(no it-100 line in 20 it)"; fi
  echo "S50_C729_SMOKE_$A $SM last_it $last tb $tb teacher_lines $nt (expect $NTX) | $fm | $xl | $x2 | $up | $ld $(date +%m-%d_%H:%M)" >> $ST
  rm -rf $RUNS/*_$SM $I/cache/kit/$SM; echo "$(date -Is) deleted $SM run dir" >> $PL
  local upok=1; for s in $USETS; do echo "$up" | grep -q "'$s'" || upok=0; done
  local ntx=$NTX; [ $A = e ] && ntx=$((NTX+1))   # the anchor is loaded by the same function and prints the same [TEACH] teacher line
  [ "$tb" = 0 ] && [ "$last" = 10018 ] && [ "$nt" = "$ntx" ] && [ -n "$fm" ] && [ -n "$xl" ] && [ "$upok" = 1 ] && [ -n "$ld" ] || astop "smoke failed (see S50_C729_SMOKE_$A)"
  [ $A = e ] && [ -z "$x2" ] && astop "smoke: no [TEACH-ANCHOR] first minibatch line"
  if [ $A = e ]; then until [ "$(cnt)" -le 1 ]; do sleep 30; done; else until f_can; do sleep 30; done; fi
  launch $T "$EV" $NIT; [ $A = f ] && touch $FCLM   # ml4 (gpu0_plan6.sh) only after the (f) run itself has its slot
  echo "$(date -Is) started $T (§7.29 v2 arm $A, $EV, from $SRC model_9999, $NIT it, GPU$G)" >> $PL
  echo "S50_C729_TRAIN_START $T gpu$G $(date +%m-%d_%H:%M)" >> $ST
  sleep 200; local d=$(ls -d $RUNS/*_$T | tail -1)
  grep -a -q Traceback $L && { sleep 30; alive $T || astop "$T traceback at start"; }
  until grep -a -q "\[UPW\] it~500:" $L || ! alive $T; do sleep 120; done
  local e1=$(grep -a "\[UPW\] it~100:" $L | head -1 | sed 's/.*not guided) [0-9]* \/ \([0-9.]*\).*/\1/') e5=$(grep -a "\[UPW\] it~500:" $L | head -1 | sed 's/.*not guided) [0-9]* \/ \([0-9.]*\).*/\1/')
  local fl=$(awk -v a="$e1" -v b="$e5" 'BEGIN{print (a > 0 && b < 0.8 * a) ? "DROP_OVER_20PCT" : "ok"}')
  echo "S50_C729_EPLEN500 $T non-guided faulted mean episode length it~100 $e1 -> it~500 $e5 : $fl | $(grep -a '\[TEACH-X\] it ' $L | tail -1 | cut -c1-160) $(date +%m-%d_%H:%M)" >> $ST
  until [ -f $d/model_11000.pt ] || ! alive $T; do sleep 120; done
  [ -f $d/model_11000.pt ] && { sleep 60; qk $K10 $T model_11000.pt; }
  while alive $T; do sleep 120; done; sleep 30
  [ $A = e ] && { rm -f $HOLD; echo "$(date -Is) chain729v2: $T ended, GPU0 reservation released" >> $PL; }
  local ck=$(ls $d | grep "^model_[0-9]*.pt$" | sort -t_ -k2 -n | tail -1)
  echo "S50_C729_TRAINED $T $ck tb=$(grep -a -c Traceback $L) | $(grep -a '\[TEACH\] it ' $L | tail -1 | cut -c1-160) | $(grep -a '\[TEACH-X\] it ' $L | tail -1 | cut -c1-160) $(date +%m-%d_%H:%M)" >> $ST
  [ "$ck" = $LAST ] && [ "$(grep -a -c Traceback $L)" = 0 ] || astop "$T did not finish cleanly (last ckpt $ck)"
  qk $K15 $T $LAST
  local ok=1; for k in $K10 $K15; do for s in D720b D720a D720bTB D720aTB B2 S3; do waitjob ${k}_$s 10 || ok=0; done; done
  echo "S50_C729_RULE arm $A $(RULE_AMIN=$AMIN $PY $SC/chain729_gate.py rule results/ca results/ca/groups_B2.json $K10 $K15 2>&1 | tail -1) (case-a threshold $AMIN; evals complete: $ok) $(date +%m-%d_%H:%M)" >> $ST
  [ $A = e ] && touch $EDONE; [ $A = f ] && touch $FDONE; exit 0; }
if [ "$MODE" = dry ]; then
  echo "== dry run $(date) (launches nothing, writes nothing)"
  echo "SRC=$SRC  BFL=$BFL (exists: $([ -f $BFL ] && echo yes || echo NO))  ANC=$ANC (exists: $([ -f $ANC ] && echo yes || echo NO))"
  echo "now: pair2_started=$(pair2 && echo yes || echo no) aug_waiting=$(aug_wait && echo yes || echo no) cnt0=$(cnt) can_go=$(can_go && echo yes || echo no) f_can=$(f_can && echo yes || echo no)"
  echo "step1 smoke/run env: $E1"
  echo "gate fn on bFL file (expect ~0.99): $($PY $SC/chain729_gate.py leg results/ca/SPC_D720b_SPCbFL.npz 8+12 0)"
  echo "rule fn TCHa10 TCHa15, RULE_AMIN 0.80: $($PY $SC/chain729_gate.py rule results/ca results/ca/groups_B2.json TCHa10 TCHa15)"
  echo "rule fn TCHa10 TCHa15, RULE_AMIN 0.626: $(RULE_AMIN=0.626 $PY $SC/chain729_gate.py rule results/ca results/ca/groups_B2.json TCHa10 TCHa15)"
  exit 0; fi
[ "$MODE" = run ] || exit 1
[ -f $DONE ] && { echo "chain729v2: $DONE exists, not starting"; exit 1; }
echo "S50_C729_WAITING (v2) step1 $T1: GPU0 slot (pair 2 started; augstd first), then gate, then arms (e) $TE / (f) $TF; ml4 after (f) $(date +%m-%d_%H:%M)" >> $ST
# ---------------- step 1 (unchanged from chain729_run.sh) ----------------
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
mkdir -p $TD
case "$gl" in
  *"-> PASS") AFL=$d/$LAST; NTX=2; USETS="8+12 9+13 4+8 5+9"; TS="8+12;4+8"; AMIN=0.80
     { echo "# 12-10 §7.29 v2: two teachers (bFL 8+12, aFL 4+8); mirrors 9+13 / 5+9 added by sampler and TeachLoss"
       echo "8+12|$BFL"; echo "4+8|$AFL"; } > $TD/teachers.txt;;
  *"-> MISS") NTX=1; USETS="8+12 9+13"; TS="8+12"; AMIN=0.626
     echo "S50_C729_GATE_MISSED aFL did not reach the gate; arms (e)/(f) run with the single bFL teacher (case-a threshold 0.626) $(date +%m-%d_%H:%M)" >> $ST
     { echo "# 12-10 §7.29 v2: gate missed -> single teacher bFL 8+12 (mirror 9+13)"; echo "8+12|$BFL"; } > $TD/teachers.txt;;
  *) stopc "gate script error: $gl";;
esac
EB="GRAM_FAULT_FAMILY=1 GRAM_FF_MODE=kdead GRAM_HEAD_PEN=1 GRAM_TEACH_UPW=0.10 GRAM_TEACH_SETS=$TS GRAM_SAVE_EVERY=500 GRAM_LEGSHARE=1 GRAM_TEACH=$TD GRAM_TEACH_BETA=1.0"
( arm e $TE "$EB GRAM_TEACH_ANCHOR=$ANC GRAM_TEACH_ANCHOR_BETA=1.0" TCHe10 TCHe15 ) &
sleep 60
( arm f $TF "$EB GRAM_TEACH_DECAY_ITS=500" TCHf10 TCHf15 ) &
wait
rm -f $HOLD; echo "finished (gate: $gl)" > $DONE
echo "S50_C729_ALL_DONE $(date +%m-%d_%H:%M)" >> $ST
