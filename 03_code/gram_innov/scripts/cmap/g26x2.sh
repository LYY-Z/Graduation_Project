#!/bin/bash
# 12-14 §7.75 (user plan item 27: plan B = RESUME_LR switch + 50-it verification, then fixed-budget continuation; second seed).
# Phase V (gate tmp/G26V_GO): R18LSCV = R18LSC model_13000 resumed for 100 it (13000..13099; coordinator 14:2x: 100 instead of 50), switches identical to R18LSC + GRAM_RESUME_LR=1,
#   seed 1, timeout 1 h. Checks: [RESUMELR] line with iter 13000, [NORM-RESUME] line, 0 Traceback, model_13099.pt written;
#   resumelr_verify.py -> results/p0/resumelr_verify.txt; VERDICT PASS -> "VERIFIED G26 R18LSCV"; else "FAILED G26 R18LSCV" and stop
#   (the slot goes back to g24lit, i.e. R18PLRC).
# Phase X (gate tmp/G26X_GO, after PASS): R18LSCX = R18LSC model_14499 resumed for 9001 it (14499..23499; total budget 23500 written down),
#   same switches + RESUME_LR, seed 1, timeout 48 h. Checks: [RESUMELR] with iter 14499; health at 14999 (no NaN / Traceback, episode
#   length >= half of R18LSC's at 14499). Read points 16000 17500 19000 20500 22000 23499 (14 lines each, key R18LSCX<n>). No early stop
#   for "plateau"; stop and report only on the anomaly rules: (a) training reward: rewrule.py (100-it mean < 0.80 x the preceding 1000-it mean
#   for 300 consecutive it; first 100 it after the resume skipped) -> SIGINT + "STOPPED G26 R18LSCX reward"; (b) g26_read.py drop rule (any
#   dev class down > 0.03 vs either of the two previous read points) -> SIGINT if still running + "STOPPED G26 R18LSCX drop".
# Phase S (gate tmp/G26S2_GO, after "TRAINED G24 R18RJMm" or "FAILED G24 R18RJMm"): R18LSCS2 = R18LSC switches exactly, seed 2, from scratch,
#   23500 it in one run, timeout 48 h. Health as R18LSC at 500 / 1000. Read points 5000 10000 14500 19000 23499 (key R18LSCS2<n>).
# Slots: while a phase waits for a slot it keeps tmp/G26_WANT_<x|s> (one file per phase); g24lit.sh (revised) launches only while
# our trainings < cap - (number of tmp/G26_WANT_* files), i.e. each waiting phase reserves exactly one slot. The file is removed right
# after the launch; between V's end and X's launch it is set again (the slot freed by V stays reserved for X); removed on V's FAIL.
# g26x2.sh (12-14 17:3x, replaces g26x.sh; copy because g26x.sh is running): (1) [RESUMELR] checks match the printed value (format :.6g):
#   13000 -> "0.00057665" (g26x.sh expected "0.000576650" and wrote a wrong FAILED line at 17:09), 14499 -> "0.000384434" (as ut_resumelr
#   printed). (2) phase V after a FAILED line: never retrains; if tmp/G26V_ACCEPT exists (coordinator's decision after reading
#   results/p0/resumelr_verify.txt), writes "ACCEPTED G26 R18LSCV" and continues to X (still gated by G26X_GO); otherwise stops there.
#   (3) 17:4x coordinator: phase S also starts when tmp/G26S2_NOW exists (no wait for R18RJMm), i.e. seed 2 takes the slot now.
# Usage: g26x2.sh dry | g26x2.sh run
set -u
MODE0=$1
I=/data3/robotic_dog/lyy_ws/gram_innov; cd $I; SC=$I/scripts/cmap; RD=$I/results/ca; JF=$SC/ca_jobs_d1c.txt
QS=results/p0/QUEUE_STATUS.txt; PL=logs_console/PAUSED_FOR_USER.txt; ST=logs_console/sp_status.log; H=$RD/P1HOLD; WK=x   # want file tmp/G26_WANT_$WK (x = V / X, s = S)
RUNS=runs/unitree_go2w_custom; PY=/data3/robotic_dog/lyy_ws/gram_compatibility/envs/lyy_gram_smoke_py311/bin/python
LSCD=2026-12-14_00-37-46_go2w_r18lsc_s1
CF="GRAM_CLIP_FIX=1 GRAM_GRADNORM_LOG=1"
NB="GRAM_DEP_TRAIN=1 GRAM_PASSIVE_RAND=0.2,0.5 GRAM_PASSIVE_CORNER=0.30 GRAM_NORM_RESUME_COUNT=1"
FB="GRAM_FAULT_FAMILY=1 GRAM_FF_MODE=kdead GRAM_HEAD_PEN=1"
E_LSC="$FB GRAM_LEGSHARE=1 GRAM_SAVE_EVERY=500 $NB $CF"   # = R18LSC (g18e.sh E_LSC; dry diffs it against the R18LSC log)
E_X="$E_LSC GRAM_RESUME_LR=1"
XP="16000 17500 19000 20500 22000 23499"; SP="5000 10000 14500 19000 23499"
st() { echo "$(date -Is) $1 ${2:-} ${3:-}" >> $QS; }
ours() { D1_OURS_ONLY=1 bash $SC/d1_worker.sh $1 count /dev/null; }
alive() { ps -u robotic_dog -o args= | grep -v grep | grep -q -- "--run_name $1 "; }
cap() { ls tmp/G15_CAP2_* > /dev/null 2>&1 && echo 2 || echo 3; }
ntrain() { ps -u robotic_dog -o args= | grep -v grep | grep "source.train" | grep -v "timeout" | grep -c "run_name"; }
# args <its> <seed> [<load_run> <ckpt>]
args() { sed "s/--max_iterations 10000/--max_iterations $1/; s/--seed 1 /--seed $2 /" tmp/pp_args.txt | sed "s/$/${3:+ --load_run $3 --checkpoint $4}/"; }
evq() { ( flock 8; grep -v -F -f <(cut -d"|" -f1 $JF | sed 's/$/|/') $1 > $1.new; [ -s $1.new ] && cat $1.new >> $JF ) 8>$JF.vrlock; }
reg() { grep -q "^$1|" $SC/cm_models.txt || echo "$1|$2|contextual_rl|full|$3" >> $SC/cm_models.txt; }
gpu_slot() { for g in 0 1; do [ $(ours $g) -lt 2 ] && { echo $g; return; }; done; }
handover() {   # as g24lit.sh, plus tmp/G26_WANT_$WK (held from the call until the launch)
  local T=$1 G="" held=0 t0=0 cool=0; touch tmp/G26_WANT_$WK
  while true; do
    if [ $(ntrain) -lt $(cap) ]; then
      G=$(gpu_slot); [ -n "$G" ] && break
      local now=$(date +%s)
      if [ $held = 1 ] && [ $((now - t0)) -ge 300 ]; then rm -f $H; held=0; cool=$now; echo "$(date -Is) g26: P1HOLD released after 5 min without a free GPU slot ($T)" >> $PL
      elif [ $held = 0 ] && [ $((now - cool)) -ge 300 ] && [ ! -f $H ]; then touch $H; held=1; t0=$now; echo "$(date -Is) g26: P1HOLD set (training slot allowed, waiting <= 5 min for a GPU slot for $T)" >> $PL; fi
    elif [ $held = 1 ]; then rm -f $H; held=0; echo "$(date -Is) g26: P1HOLD removed (trainings at cap; $T waits)" >> $PL; fi
    sleep 20; done
  echo "$G $held"; }
launch() {   # launch <tag> <env> <timeout h> <args...>; no s3_launch.lock (g24lit holds it while waiting; it yields via G26_WANT)
  local T=$1 E=$2 TH=$3; shift 3; local A="$*"; read G held <<< "$(handover $T)"
  [ -f $H ] || held=0; [ $held = 0 ] && { touch $H; held=1; }
  ( exec 9>$RD/.slot_gpu$G; flock 9
    ( exec 9>&-; export $E; bash scripts/run_wfam.sh $G $T $TH $A >> $ST )
    for i in $(seq 1 60); do alive $T && break; sleep 5; done
    echo "$(date -Is) g26x started $T GPU$G timeout ${TH} h (env: $E; args tail: $(echo $A | grep -o -- '--seed [0-9]*\|--max_iterations [0-9]*\|--load_run [^ ]*\|--checkpoint [^ ]*' | tr '\n' ' ')); ours on GPU$G now $(ours $G); our trainings $(ntrain)" >> $PL )
  rm -f $H tmp/G26_WANT_$WK; return 0; }
hv() { awk -v c=$2 -v k="$3" '/Learning iteration/ {split($0, a, "iteration "); split(a[2], b, "/"); it = b[1] + 0}
  index($0, k) && it >= c - 5 && it <= c + 5 {split($0, x, ": "); s += x[2]; n++} END {if (n) printf "%.2f", s / n; else print "nan"}' runs/_console/$1.log; }
itnow() { grep -a "Learning iteration" runs/_console/$1.log | tail -1 | sed 's/.*iteration \([0-9]*\)\/.*/\1/'; }
waitit() { until [ "$(itnow $1)" -ge $2 ] 2>/dev/null || ! alive $1; do sleep 60; done; }
waitend() { sleep 90; while alive $1; do sleep 60; done; sleep 20; }
dirof() { local d=""; until d=$(ls -d $RUNS/*_$1 2>/dev/null | tail -1); [ -n "$d" ] || ! alive $1; do sleep 30; done; echo $d; }
hstop() { local p=$(ps -u robotic_dog -o pid=,args= | grep -v grep | grep "source.train" | grep -- "--run_name $1 " | awk '{print $1}')
  [ -n "$p" ] && kill -INT $p; echo "$(date -Is) g26x: SIGINT $1 pid ${p:-none (not running)} (own, ps -u checked): $3" >> $PL; st "$2" "$3; stopped"; }
nanok() { [ $(grep -a -c Traceback runs/_console/$1.log) -eq 0 ] && ! grep -a -i -q "nan\b" <(grep -a "Mean reward\|Mean episode length\|Mean action noise" runs/_console/$1.log); }
evpt() {   # evpt <key> <tag> <ckpt>: 14 lines (dev 9 + tc 5), shared leg kept (as R18LSC)
  local f=tmp/g26_ev_$1.txt; reg $1 $2 $3; { $PY $SC/p1b_jobs.py dev $1 $3; $PY $SC/p1b_jobs.py tc $1 $3; } > $f; evq $f
  st "QUEUED G26 $1 " "$2 $3: $(wc -l < $f) eval lines"; }
if [ "$MODE0" = dry ]; then
  envof() { ( export $1; env | grep "^GRAM_" | sort ); }; oldenv() { sed -n 1,80p runs/_console/$1.log | grep -a "^GRAM_" | sort; }
  oldargs() { grep -a -m1 "^cmd:" runs/_console/$1.log | sed "s/^cmd: //; s/.* -m source.train --run_name [^ ]* --logger tensorboard --device cuda:0 --headless //; s/ --kit_args.*//" | tr " " "\n"; }
  echo "== V / X env vs R18LSC log (< R18LSC, > new):"; diff <(oldenv go2w_r18lsc_s1) <(envof "$E_X")
  echo "== S env vs R18LSC log:"; diff <(oldenv go2w_r18lsc_s1) <(envof "$E_LSC") && echo "   identical"
  echo "== V args vs R18LSC cmd:"; diff <(oldargs go2w_r18lsc_s1) <(args 100 1 $LSCD model_13000.pt | tr " " "\n")
  echo "== X args vs R18LSC cmd:"; diff <(oldargs go2w_r18lsc_s1) <(args 9001 1 $LSCD model_14499.pt | tr " " "\n")
  echo "== S args vs R18LSC cmd:"; diff <(oldargs go2w_r18lsc_s1) <(args 23500 2 | tr " " "\n")
  echo "== checkpoints: $(ls -l $RUNS/$LSCD/model_13000.pt $RUNS/$LSCD/model_14499.pt | awk '{print $9, $5}' | tr '\n' ' ')"
  echo "== eval line sample R18LSCX16000: $($PY $SC/p1b_jobs.py dev R18LSCX16000 model_16000.pt | head -1 | cut -d'|' -f1,3,5 | cut -c1-200)"
  echo "   lines per point: $( { $PY $SC/p1b_jobs.py dev R18LSCX16000 model_16000.pt; $PY $SC/p1b_jobs.py tc R18LSCX16000 model_16000.pt; } | wc -l); field 5 = R18LSC14499's? $(diff <( { $PY $SC/p1b_jobs.py dev R18LSCX16000 x; $PY $SC/p1b_jobs.py tc R18LSCX16000 x; } | cut -d'|' -f5) <(grep -E '^(G1W|P1TW_[a-zA-Z]+)_?.*R18LSC14499' $JF | grep -v Q3W | cut -d'|' -f5 | head -14) > /dev/null && echo yes || echo NO/unknown)"
  echo "== [RESUMELR] check 13000 on the R18LSCV log: $(grep -a -c "\[RESUMELR\] GRAM_RESUME_LR=1: .*param_group lr 0\.00057665 .* iter 13000" runs/_console/go2w_r18lscv_s1.log) match(es)"
  echo "== [RESUMELR] check 14499 on results/p0/ut_resumelr.txt: $(grep -a -c "\[RESUMELR\] GRAM_RESUME_LR=1: .*param_group lr 0\.000384434 .* iter 14499" results/p0/ut_resumelr.txt) match(es)"
  echo "== reward rule backtest: $(cat results/p0/rewrule_backtest.txt 2>/dev/null | grep -c .) lines in results/p0/rewrule_backtest.txt"
  exit 0; fi
# ---------- phase V ----------
phaseV() {
  grep -q "VERIFIED G26 R18LSCV\|ACCEPTED G26 R18LSCV" $QS && return 0
  if grep -q "FAILED G26 R18LSCV" $QS; then
    [ -f tmp/G26V_ACCEPT ] || return 1
    st "ACCEPTED G26 R18LSCV" "coordinator decision (tmp/G26V_ACCEPT) after results/p0/resumelr_verify.txt"; touch tmp/G26_WANT_x; return 0; fi
  until [ -f tmp/G26V_GO ]; do sleep 60; done
  local T=go2w_r18lscv_s1
  if ! alive $T && ! grep -q "RUNNING G26 R18LSCV" $QS; then launch $T "$E_X" 1 $(args 100 1 $LSCD model_13000.pt); st "RUNNING G26 R18LSCV " "$T 100 it from $LSCD/model_13000.pt (RESUME_LR)"; fi
  waitend $T; touch tmp/G26_WANT_x; local L=runs/_console/$T.log d=$(ls -d $RUNS/*_$T 2>/dev/null | tail -1) bad=""
  grep -a -q "\[RESUMELR\] GRAM_RESUME_LR=1: .*param_group lr 0\.00057665 .* iter 13000" $L || bad="$bad no-[RESUMELR]-13000"
  grep -a -q "\[NORM-RESUME\]" $L || bad="$bad no-[NORM-RESUME]"; [ $(grep -a -c Traceback $L) -eq 0 ] || bad="$bad traceback"
  [ -n "$d" ] && [ -f $d/model_13099.pt ] || bad="$bad no-model_13099"
  [ -z "$bad" ] && $PY $SC/resumelr_verify.py $RUNS/$LSCD runs/_console/go2w_r18lsc_s1.log $d $L 13045 2>&1 | grep -v Warn > results/p0/resumelr_verify.txt
  local v=$(grep "^VERDICT" results/p0/resumelr_verify.txt 2>/dev/null)
  if [ -z "$bad" ] && [ "$v" = "VERDICT PASS" ]; then st "VERIFIED G26 R18LSCV" "PASS (results/p0/resumelr_verify.txt)"; return 0; fi
  rm -f tmp/G26_WANT_x; st "FAILED G26 R18LSCV" "checks:${bad:- ok}; ${v:-no verdict} (results/p0/resumelr_verify.txt); slot released"; return 1; }
# ---------- phase X ----------
monX() {   # anomaly monitors while R18LSCX runs: reward rule every 10 min
  local T=$1
  while alive $T; do
    local r=$($PY $SC/rewrule.py runs/_console/$T.log 0.20 300 100)
    if echo "$r" | grep -q "TRIGGER at"; then hstop $T "STOPPED G26 R18LSCX reward" "$r"; return; fi
    sleep 600; done; }
phaseX() {
  local T=go2w_r18lscx_s1
  until [ -f tmp/G26X_GO ]; do sleep 60; done
  if alive $T; then st "ADOPTED G26 R18LSCX" "$T"; elif ! grep -q "RUNNING G26 R18LSCX " $QS; then
    launch $T "$E_X" 48 $(args 9001 1 $LSCD model_14499.pt); st "RUNNING G26 R18LSCX " "$T 9001 it (14499..23499, total 23500) from $LSCD/model_14499.pt (RESUME_LR)"; fi
  local d=$(dirof $T) L=runs/_console/$T.log
  until grep -a -q "Learning iteration" $L 2>/dev/null || ! alive $T; do sleep 30; done; grep -a -q "\[RESUMELR\] GRAM_RESUME_LR=1: .*param_group lr 0\.000384434 .* iter 14499" $L || { hstop $T "FAILED G26 R18LSCX" "no [RESUMELR] line with lr 0.000384434 iter 14499"; return 1; }
  if ! grep -q "HEALTH G26 R18LSCX" $QS; then waitit $T 15005
    local e=$(hv $T 14999 "Mean episode length") r=$(hv go2w_r18lsc_s1 14494 "Mean episode length")
    nanok $T && awk -v e=$e -v r=$r 'BEGIN {exit !(e == e + 0 && r == r + 0 && e >= r / 2)}' || { hstop $T "FAILED G26 R18LSCX health" "it 14999: episode length $e vs R18LSC(14494) $r (need >= half) or Traceback / NaN"; return 1; }
    st "HEALTH G26 R18LSCX 500" "ok: episode length(14999) $e (R18LSC at 14494: $r), no Traceback / NaN"; fi
  monX $T &
  for n in $XP; do grep -q "QUEUED G26 R18LSCX$n " $QS && continue
    while [ ! -f $d/model_$n.pt ] && alive $T; do sleep 60; done; sleep 20
    [ -f $d/model_$n.pt ] || { grep -q "STOPPED G26 R18LSCX" $QS || st "FAILED G26 R18LSCX" "model_$n.pt not written; tb $(grep -a -c Traceback $L)"; return 1; }
    evpt R18LSCX$n $T model_$n.pt; done
  waitend $T; grep -q "STOPPED G26 R18LSCX" $QS || st "TRAINED G26 R18LSCX" "$T"; }
monDrop() {   # drop rule on every finished read point until all six are read
  while true; do
    $PY $SC/g26_read.py --out results/p0/g26_read.json > results/p0/g26_read.txt 2>&1; local rc=$?
    if [ $rc = 3 ] && ! grep -q "STOPPED G26 R18LSCX drop" $QS; then hstop go2w_r18lscx_s1 "STOPPED G26 R18LSCX drop" "$(grep '^== drop rule' results/p0/g26_read.txt | cut -c1-300)"; return; fi
    grep -q "gain over the last 3000 it (23499" results/p0/g26_read.txt && return
    grep -q "STOPPED G26 R18LSCX\|FAILED G26 R18LSCX" $QS && return
    sleep 900; done; }
# ---------- phase S ----------
phaseS() {
  local T=go2w_r18lsc_s2
  until [ -f tmp/G26S2_GO ] && { [ -f tmp/G26S2_NOW ] || grep -q "TRAINED G24 R18RJMm\|FAILED G24 R18RJMm" $QS; }; do sleep 120; done   # 17:4x coordinator: G26S2_NOW = start now
  if alive $T; then st "ADOPTED G26 R18LSCS2" "$T"; elif ! grep -q "RUNNING G26 R18LSCS2 " $QS; then
    launch $T "$E_LSC" 48 $(args 23500 2); st "RUNNING G26 R18LSCS2 " "$T 23500 it from scratch seed 2 (R18LSC switches)"; fi
  local d=$(dirof $T)
  if ! grep -q "HEALTH G26 R18LSCS2 1000" $QS; then waitit $T 506
    local r1=$(hv $T 100 "Mean reward") r5=$(hv $T 500 "Mean reward")
    awk -v a=$r1 -v b=$r5 'BEGIN {exit !(a == a + 0 && b == b + 0 && b >= a + 10)}' && nanok $T || { hstop $T "FAILED G26 R18LSCS2 health" "it 500: reward(100) $r1, reward(500) $r5 (need >= +10) or Traceback / NaN"; return 1; }
    st "HEALTH G26 R18LSCS2 500" "ok: reward(100) $r1 -> reward(500) $r5"; waitit $T 1006
    local e=$(hv $T 1000 "Mean episode length") e1=$(hv go2w_r18lsc_s1 1000 "Mean episode length")
    awk -v e=$e -v r=$e1 'BEGIN {exit !(e == e + 0 && r == r + 0 && e >= r / 2)}' && nanok $T || { hstop $T "FAILED G26 R18LSCS2 health" "it 1000: episode length $e vs seed 1 $e1 (need >= half)"; return 1; }
    st "HEALTH G26 R18LSCS2 1000" "ok: episode length(1000) $e (seed 1: $e1)"; fi
  for n in $SP; do grep -q "QUEUED G26 R18LSCS2$n " $QS && continue
    while [ ! -f $d/model_$n.pt ] && alive $T; do sleep 120; done; sleep 20
    [ -f $d/model_$n.pt ] || { st "FAILED G26 R18LSCS2" "model_$n.pt not written; tb $(grep -a -c Traceback runs/_console/$T.log)"; return 1; }
    evpt R18LSCS2$n $T model_$n.pt; done
  waitend $T; st "TRAINED G26 R18LSCS2" "$T"; }
st "G26X_START" "V (gate G26V_GO) -> X (gate G26X_GO); S (gate G26S2_GO, after R18RJMm)"
( phaseV && { phaseX & monDrop & wait; } ) &
( WK=s; phaseS ) &
wait; st "G26X_END" "V / X / S returned"
