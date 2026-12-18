#!/bin/bash
# 12-13 plan item 15 (master_plan_v3 item 15 + "审稿后改定" + coordinator "启动 15" 13:3x). Controller; helper = g15.py.
#  Training order (one at a time through the global launch lock tmp/s3_launch.lock; cap = 2 trainings while any eval line is pending,
#  else 3; ours per GPU <= 2; P1HOLD only while waiting for a slot): [13-R R1 / R0 already running]
#   N26 method + control -> 15-A batch 1 (8) -> S3 2+3+6+11 (s3b.sh; released here) -> [batch-1 judge: < 4 qualify -> stop item 15]
#   -> 15-A rest (25) -> N90 20 % pair (3000 it) -> N90 40 % pair (1500 it) -> 12-A lo / mid / hi (g12.sh; released here)
#   -> S3 remaining 4 (s3b.sh) -> 12-C (g12.sh). External arms are released by removing tmp/HOLD_<tag> when a slot is free.
#  N26 / N90 arms: switches = go2w_p1g03_s2 (method) / go2w_p1c_s1 (control) except teacher set (+ teacher dir) and seed 1;
#  the 40 % version also differs in GRAM_TEACH_UPW (0.40). 15-A: switches = go2w_s1c_bFL except GRAM_FF_SETS and GRAM_SAVE_EVERY=100.
#  Evals (W cell, dep, mirror-pair lines 2 x 1000): controls P1C1-4 first (g15.py ctrl_lines), right after the exam-1 lines.
# Usage: g15.sh dry | g15.sh run
set -u
MODE0=$1
I=/data3/robotic_dog/lyy_ws/gram_innov; cd $I; SC=$I/scripts/cmap; RD=$I/results/ca; PL=logs_console/PAUSED_FOR_USER.txt; ST=logs_console/sp_status.log
RUNS=runs/unitree_go2w_custom; QS=results/p0/QUEUE_STATUS.txt; JF=scripts/cmap/ca_jobs_d1c.txt; H=$RD/P1HOLD
PY=/data3/robotic_dog/lyy_ws/gram_compatibility/envs/lyy_gram_smoke_py311/bin/python
BX=2026-12-12_02-01-13_go2w_bbasex_s1
BASE="GRAM_FAULT_FAMILY=1 GRAM_HEAD_PEN=1 GRAM_LEGSHARE=1 GRAM_NORM_RESUME_COUNT=1 GRAM_DEP_TRAIN=1 GRAM_PASSIVE_RAND=0.2,0.5 GRAM_PASSIVE_CORNER=0.30"
SPE="GRAM_DEP_TRAIN=1 GRAM_FAULT_FAMILY=1 GRAM_FF_MODE=sets GRAM_HEAD_PEN=1 GRAM_LEGSHARE=1 GRAM_NORM_RESUME_COUNT=1 GRAM_PASSIVE_CORNER=0.30 GRAM_PASSIVE_RAND=0.2,0.5"
MR() { echo "$BASE GRAM_FF_MODE=kdead GRAM_TEACH_SETS=$1 GRAM_TEACH_UPW=$3 GRAM_TEACH=$I/tmp/$2 GRAM_TEACH_BETA=1.0 GRAM_TEACH_PERT=1 GRAM_TEACH_RHO=0.3 GRAM_SAVE_EVERY=100"; }
CT() { echo "$BASE GRAM_FF_MODE=kdead GRAM_TEACH_SETS=$1 GRAM_TEACH_UPW=$2 GRAM_SAVE_EVERY=100"; }
EXAM="^(BLW_PAV100_|G1W_BPAVX_|P1TW_[a-zA-Z]+_BPAVX$)"
st() { echo "$(date -Is) $1 ${2:-} ${3:-}" >> $QS; }
ours() { D1_OURS_ONLY=1 bash $SC/d1_worker.sh $1 count /dev/null; }
alive() { ps -u robotic_dog -o args= | grep -v grep | grep -q -- "--run_name $1 "; }
npend() { local n=0; for id in $(cut -d"|" -f1 $JF); do [ -f $RD/$id.json ] || n=$((n + 1)); done; echo $n; }
cap() { [ -f tmp/G15_PAUSE ] && { echo 0; return; }; ls tmp/G15_CAP2_* > /dev/null 2>&1 && echo 2 || echo 3; }   # 22:4x coordinator: tmp/G15_PAUSE -> no new g15 launch (15-A rest / N90 held); 14:5x coordinator: 2 eval slots while the N90 20 % pair's +1500 evals run   # 12-13 14:3x coordinator (启动 15-A): overnight 3 training slots + 1 eval slot (ours per GPU <= 2 leaves one eval slot); BLN parked
ntrain() { ps -u robotic_dog -o args= | grep -v grep | grep "source.train" | grep -v "timeout" | grep -c "run_name"; }
args() { sed "s/--max_iterations 10000/--max_iterations $1/; s/--seed 1 /--seed 1 /" tmp/pp_args.txt | sed "s/$/ --load_run ${LR:-$BX} --checkpoint ${LC:-model_14497.pt}/"; }
evq() { ( flock 8; grep -v -F -f <(cut -d"|" -f1 $JF | sed 's/$/|/') $1 > $1.new; [ -s $1.new ] && $PY $SC/jobs_insert_after.py $1.new $JF "$2" ) 8>$JF.vrlock; }   # only lines not yet in the jobs file
done_all() { for id in $(cut -d"|" -f1 $1); do [ -f $RD/$id.json ] || return 1; done; return 0; }
P() { echo ${1//+/p}; }
# 12-13 14:5x coordinator hard rule: P1HOLD (blocks the eval workers) only in the "lock held, training slot allowed, about to start"
# window, at most 5 min at a time (then released + logged, 5 min cool-down); never while waiting for the lock or for a training slot.
gpu_slot() { for g in 0 1; do [ $(ours $g) -lt 2 ] && { echo $g; return; }; done; }
handover() {   # handover <what>: under the lock with a training slot allowed, wait for a free GPU slot; prints the GPU
  local W=$1 G="" held=0 t0=0 cool=0
  while true; do
    if [ $(ntrain) -lt $(cap) ]; then
      G=$(gpu_slot); [ -n "$G" ] && break
      local now=$(date +%s)
      if [ $held = 1 ] && [ $((now - t0)) -ge 300 ]; then rm -f $H; held=0; cool=$now; echo "$(date -Is) g15: P1HOLD released after 5 min without a free GPU slot ($W)" >> $PL
      elif [ $held = 0 ] && [ $((now - cool)) -ge 300 ] && [ ! -f $H ]; then touch $H; held=1; t0=$now; echo "$(date -Is) g15: P1HOLD set (training slot allowed, waiting <= 5 min for a GPU slot for $W)" >> $PL; fi
    elif [ $held = 1 ]; then rm -f $H; held=0; echo "$(date -Is) g15: P1HOLD removed (trainings at cap; $W waits)" >> $PL; fi
    sleep 20; done
  echo "$G $held"; }
launch() {   # launch <tag> <its> <env>
  exec 7>tmp/s3_launch.lock; flock 7
  local T=$1 N=$2 E=$3; read G held <<< "$(handover $T)"
  [ -f $H ] || held=0; [ $held = 0 ] && { touch $H; held=1; }   # keep the eval workers off this slot until the process is up (<= 5 min)
  ( exec 9>$RD/.slot_gpu$G; flock 9
    ( exec 9>&- 7>&-; export $E; bash scripts/run_wfam.sh $G $T 8 $(args $N) >> $ST )
    for i in $(seq 1 60); do alive $T && break; sleep 5; done
    alive $T || echo "$(date -Is) g15: $T not up 5 min after its start; P1HOLD released" >> $PL
    echo "$(date -Is) g15 started $T $N it seed 1 GPU$G ${LR:-$BX}/${LC:-model_14497.pt} (env: $E); ours on GPU$G now $(ours $G); our trainings $(ntrain)" >> $PL )
  rm -f $H; flock -u 7; exec 7>&-; return 0; }
release() {   # release <tag>: when a training slot AND a GPU slot are free, remove tmp/HOLD_<tag>; P1HOLD until the arm is up (<= 5 min)
  local T=$1
  exec 7>tmp/s3_launch.lock; flock 7
  read G held <<< "$(handover $T)"; touch $H
  rm -f tmp/HOLD_$T; echo "$(date -Is) g15: released tmp/HOLD_$T (our trainings $(ntrain) < cap $(cap); GPU$G free; P1HOLD until it is up, <= 5 min)" >> $PL; st "RELEASED $T" "by g15.sh"
  flock -u 7; exec 7>&-
  for i in $(seq 1 30); do alive $T && break; sleep 10; done; rm -f $H
  alive $T && return 0
  for i in $(seq 1 85); do alive $T && return 0; sleep 20; done
  st "WARN G15" "$T not running 30 min after its release"; }
waitend() { sleep 90; while alive $1; do sleep 60; done; sleep 20; }
smoke() {   # smoke <tag> <env>: 20-it run; records s/it; 0 = ok
  local T=$1 E=$2; launch ${T}_qsmoke 20 "$E"; waitend ${T}_qsmoke
  local SL=runs/_console/${T}_qsmoke.log
  local it=$(grep -a "Iteration time" $SL | tail -10 | grep -o "[0-9.]*s" | tr -d s | awk '{s+=$1; n++} END {if (n) printf "%.2f", s / n}')
  echo "$T smoke: mean of last 10 iteration times ${it}s; teachers loaded $(grep -a -c '^\[TEACH\]   teacher' $SL); $(grep -a '^\[UPW\] GRAM' $SL | cut -c1-60)" >> results/p0/g15_trial.txt
  if [ $(grep -a -c Traceback $SL) -ne 0 ] || ! grep -a -q "Learning iteration" $SL; then rm -rf $RUNS/*_${T}_qsmoke; return 1; fi
  rm -rf $RUNS/*_${T}_qsmoke; return 0; }
endck() { local d=$(ls -d $RUNS/*_$1 | tail -1); ls $d | grep "^model_[0-9]*.pt$" | sort -t_ -k2 -n | tail -1; }
reg() { grep -q "^$1|" $SC/cm_models.txt || echo "$1|$2|contextual_rl|full|$3" >> $SC/cm_models.txt; }
big_arm() {   # big_arm <tag> <key> <its> <env> <sets> -> smoke, run, evals (dev 9 + G15W teacher-combo lines) at model_15996 (+ end if 3000)
  local T=$1 K=$2 N=$3 E=$4 SETS=$5
  grep -q "DONE G15 $K \|FAILED G15 $K " $QS && return
  if alive $T; then st "ADOPTED G15 $K" "$T already running (g15.sh restart)"
  else
    st "SMOKE_RUNNING G15 $K"; if ! smoke $T "$E"; then st "FAILED G15 $K" "smoke (runs/_console/${T}_qsmoke.log)"; return; fi
    launch $T $N "$E"; st "RUNNING G15 $K" "$T $N it seed 1"; fi
  evl() { reg $2 $T $1; { $PY $SC/p1b_jobs.py dev $2 $1; $PY $SC/p1b_jobs.py p15 $2 $1 ${SETS//;/,} | sed "s/^P15W_/G15W_/"; } > tmp/g15_ev_$2.txt; }
  if [ $N = 3000 ]; then   # main reading = model_15996: queue its evals as soon as the checkpoint exists (run keeps going to 3000)
    local d=""; until d=$(ls -d $RUNS/*_$T 2>/dev/null | tail -1); [ -n "$d" ] || ! alive $T; do sleep 30; done   # 12-14: g19a race
    while alive $T && [ ! -f $d/model_15996.pt ]; do sleep 60; done; sleep 30
    if [ -f $d/model_15996.pt ]; then evl model_15996.pt $K; touch tmp/G15_CAP2_$K; evq tmp/g15_ev_$K.txt "^G15AW_|^S3W_.*_P1C[1-4]$|^G15W_"; st "CKPT G15 $K" "model_15996.pt (+1500) eval lines queued; cap 2 until they are done"
      ( until done_all tmp/g15_ev_$K.txt; do sleep 60; done; rm -f tmp/G15_CAP2_$K; st "EVALDONE G15 $K" "+1500 evals done" ) & fi; fi
  waitend $T
  local ck=$(endck $T) tb=$(grep -a -c Traceback runs/_console/$T.log) want=model_$((14497 + N - 1)).pt
  if [ "$ck" != $want ] || [ $tb -ne 0 ]; then st "FAILED G15 $K" "$T ended at $ck tb $tb"; return; fi
  if [ $N = 3000 ]; then evl $want ${K}X; K=${K}X; else evl $want $K; fi
  evq tmp/g15_ev_$K.txt "^G15AW_|^S3W_.*_P1C[1-4]$|^G15W_"; st "DONE G15 $K" "$T $ck; $(wc -l < tmp/g15_ev_$K.txt) eval lines queued"; }
teacher_lines() {   # teacher_lines <teachers.txt> <tag>: each teacher on its own G15W line (same task lines as the arms)
  grep "|" $1 | grep -v "^#" | while IFS="|" read c path; do
    local run=$(basename $(dirname $path)) pt=$(basename $path); local suf=${run#*_go2w_}; suf=go2w_${suf}
    local K=$(awk -F"|" -v s=$suf -v p=$pt '$2 == s && $5 == p {print $1}' $SC/cm_models.txt | head -1)
    [ -z "$K" ] && { K=T15$(P $c); reg $K $suf $pt; }
    $PY $SC/p1b_jobs.py p15 $K $pt $c | sed "s/^P15W_/G15W_/"; done > tmp/g15_tl_$2.txt
  evq tmp/g15_tl_$2.txt "^G15AW_|^S3W_.*_P1C[1-4]$"; }
a15() {   # a15 <combo>: 1000-it specialist from the new base (revision (a)); register +1000 (A15<p>) and +500 (A15H<p>), queue both lines
  local c=$1 p=$(P $1); local T=go2w_15a_$p K=A15$p
  grep -q "DONE G15A $K \|FAILED G15A $K " $QS && return
  if alive $T; then st "ADOPTED G15A $K" "$T"; else launch $T 1000 "$SPE GRAM_FF_SETS=$c GRAM_SAVE_EVERY=100"; st "RUNNING G15A $K" "$T 1000 it seed 1"; fi
  ( waitend $T; local ck=$(endck $T) tb=$(grep -a -c Traceback runs/_console/$T.log)
    if [ "$ck" != model_15496.pt ] || [ $tb -ne 0 ]; then st "FAILED G15A $K" "$T ended at $ck tb $tb"; exit 0; fi
    reg $K $T model_15496.pt; reg A15H$p $T model_15000.pt; $PY $SC/g15.py spec_lines $p > tmp/g15_sp_$p.txt
    evq tmp/g15_sp_$p.txt "^G15AW_${p}_P1C4$"; st "DONE G15A $K" "$T model_15496.pt (+1000) and model_15000.pt (+503); 2 eval lines queued" ) & }
a15x() {   # a15x <combo>: continue the 15-A specialist from its model_15496 for 500 it (-> model_15995 = +1500); same switches
  local c=$1 p=$(P $1); local T=go2w_15ax_$p K=A15X$p; local R0=$(basename $(ls -d $RUNS/*_go2w_15a_$p | tail -1))
  LR=$R0 LC=model_15496.pt launch $T 500 "$SPE GRAM_FF_SETS=$c GRAM_SAVE_EVERY=100"; st "RUNNING G15A $K" "$T 500 it from $R0/model_15496.pt"
  ( waitend $T; local ck=$(endck $T) tb=$(grep -a -c Traceback runs/_console/$T.log)
    if [ "$ck" != model_15995.pt ] || [ $tb -ne 0 ]; then st "FAILED G15AX $K" "$T ended at $ck tb $tb"; exit 0; fi
    reg $K $T model_15995.pt
    echo "$($PY $SC/g15.py spec_lines $p | head -1 | sed "s/_A15$p|ca|A15$p|/_A15X$p|ca|A15X$p|/; s/model_15496.pt/model_15995.pt/")" > tmp/g15_spx_$p.txt
    evq tmp/g15_spx_$p.txt "^G15AW_${p}_"; st "DONE G15AX $K" "$T model_15995.pt; eval line queued" ) & }
band() {   # band <json> <name>: combos whose +1000 band equals <name>
  $PY -c "import json; print(' '.join(c.replace('+', 'p') for c, r in json.load(open('$1')).items() if r.get('band_1000') == '$2'))"; }
judge_count() { $PY -c "
import json, sys; J = json.loads(open('$1').read())
print(sum(1 for r in J.values() if r.get('diff', -9) >= 0.05), sum(1 for r in J.values() if r.get('status') != 'pending'), len(J))"; }
if [ "$MODE0" = dry ]; then
  $PY $SC/g15.py list
  S26="8+12;4+8;3+4+6+11;1+6+13;4+8+11;2+6+8+13;0+1+4+14;0+5+8+14;6+9+14;0+1+4;6+14+15"
  for x in "go2w_n26_m|$(MR "$S26" teach_n26 0.20)" "go2w_n26_c|$(CT "$S26" 0.20)" "go2w_15a_2p8|$SPE GRAM_FF_SETS=2+8 GRAM_SAVE_EVERY=100"; do
    echo "== ${x%%|*}"; ( export ${x#*|}; env | grep "^GRAM_" | sort ); done
  echo "args 1500: $(args 1500)"; exit 0; fi
# ---- 0. holds, control evals
touch tmp/HOLD_go2w_p1fb_lo; echo "$(date -Is) g15: set tmp/HOLD_go2w_p1fb_lo (item 15 order: 12-A after N90)" >> $PL
$PY $SC/g15.py list > /dev/null
$PY $SC/g15.py ctrl_lines > tmp/g15_ctrl.txt
grep -v -F -f <(cut -d"|" -f1 $JF | sed 's/$/|/') tmp/g15_ctrl.txt > tmp/g15_ctrl_new.txt; [ -s tmp/g15_ctrl_new.txt ] && evq tmp/g15_ctrl_new.txt "$EXAM"
st "QUEUED G15" "15-A list results/p0/g15_list.txt; $(wc -l < tmp/g15_ctrl.txt) control eval lines (P1C1-4) right after the exam-1 lines"
B1=$($PY -c "import json; print(' '.join(json.load(open('results/p0/g15_list.json'))['batch1']))")
RE=$($PY -c "import json; print(' '.join(json.load(open('results/p0/g15_list.json'))['rest']))")
# 13-B from-base points of S3 2+3+6+11 (taken over from g13b2.sh, stopped 12-13 13:4x)
( until grep -q "DONE S3 S3C2p3p6p11\|FAILED S3 S3C2p3p6p11" $QS; do sleep 120; done
  if grep -q "DONE S3 S3C2p3p6p11" $QS; then
    for ck in 15000 15500; do $PY $SC/p1b_jobs.py p15 S3C2p3p6p11 model_$ck.pt 2+3+6+11 | sed "s/^P15W_[^_]*_/G13BF${ck}W_s3_/"; done > tmp/g13b_fb3.txt
    evq tmp/g13b_fb3.txt "^G13B"; st "QUEUED G13B" "from-base points S3C2p3p6p11 model_15000 / 15500 on 2+3+6+11 (by g15.sh)"; fi ) &
# ---- 1. N26 teachers: wait for the S3 control lines of the trained S3 specialists (2+3+6+11 only if trained + evaluated by then)
grep "^S3W_\(6p9p14\|0p1p4\|6p14p15\)_P1C" tmp/g15_ctrl.txt > tmp/g15_s3c.txt
until done_all tmp/g15_s3c.txt; do sleep 60; done
S26=$(grep "|" tmp/teach_n26/teachers.txt | grep -v "^#" | cut -d"|" -f1 | tr "\n" ";" | sed "s/;$//"); [ -n "$S26" ] || S26=$($PY $SC/g15.py teachers n26 tmp/teach_n26)   # 20:5x: never re-select N26 teachers on a restart (N26 trained with 11)
:  || { st "BLOCKED G15" "N26 teacher selection failed"; exit 1; }
st "QUEUED G15 N26" "teachers $S26 (results/p0/g15_n26_teachers.json, tmp/teach_n26/teachers.txt)"
teacher_lines tmp/teach_n26/teachers.txt n26
big_arm go2w_n26_m N26M 1500 "$(MR "$S26" teach_n26 0.20)" "$S26" & sleep 30
until alive go2w_n26_m || grep -q "DONE G15 N26M \|FAILED G15 N26M" $QS; do sleep 20; done
big_arm go2w_n26_c N26C 1500 "$(CT "$S26" 0.20)" "$S26" & sleep 30
until alive go2w_n26_c || grep -q "DONE G15 N26C \|FAILED G15 N26C" $QS; do sleep 20; done
# ---- 2. 15-A batch 1 (gate: coordinator "启动 15-A" given 12-13 14:3x), then S3 2+3+6+11
for c in $B1; do a15 $c; sleep 30; done
[ -f tmp/HOLD_go2w_s3_2p3p6p11 ] && release go2w_s3_2p3p6p11   # 20:5x restart: already released 18:26
# ---- 3. batch-1 judge
until [ $(grep -c "DONE G15A A15\|FAILED G15A A15" $QS) -ge 8 ]; do sleep 60; done
for c in $B1; do grep "^G15AW_$(P $c)_" $JF | grep -v "_A15H"; done > tmp/g15_b1ev.txt   # 20:5x coordinator: judge uses +1000 only, never waits for the +503 (A15H) lines
until done_all tmp/g15_b1ev.txt; do sleep 60; done
$PY $SC/g15.py judge a15 $(for c in $B1; do P $c; done) > results/p0/g15_batch1.json
read nq nd nn <<< "$(judge_count results/p0/g15_batch1.json)"
if [ $nq -lt 4 ]; then
  st "BLOCKED G15A" "batch 1: $nq of $nn at >= +0.05 at +1000 (results/p0/g15_batch1.json) < 4 -> item 15 stopped per rule (rest of 15-A, N90 not launched); 12-A / S3 rest / 12-C stay held"
  wait; exit 0; fi
st "JUDGED G15A batch1" "$nq of $nn at >= +0.05 at +1000 -> rest of 15-A continues; +0.10 bands in results/p0/g15_batch1.json"
# ---- 4. continuations of batch 1's [+0.05, +0.10) band, then 15-A rest, then the rest's band
X1=$(band results/p0/g15_batch1.json "continue to 1500"); for p in $X1; do a15x ${p//p/+}; sleep 30; done
for c in $RE; do a15 $c; sleep 30; done
until [ $(grep -c "DONE G15A A15\|FAILED G15A A15" $QS) -ge 23 ]; do sleep 60; done
for c in $RE; do grep "^G15AW_$(P $c)_" $JF | grep -v "_A15H"; done > tmp/g15_reev.txt; until done_all tmp/g15_reev.txt; do sleep 60; done
$PY $SC/g15.py judge a15 $(for c in $RE; do P $c; done) > results/p0/g15_rest.json
X2=$(band results/p0/g15_rest.json "continue to 1500"); for p in $X2; do a15x ${p//p/+}; sleep 30; done
NX=$(echo $X1 $X2 | wc -w); until [ $(grep -c "DONE G15AX\|FAILED G15AX" $QS) -ge $NX ]; do sleep 60; done
grep "^G15AW_" $JF | grep -v "_A15H" > tmp/g15_allev.txt; until done_all tmp/g15_allev.txt; do sleep 60; done
$PY $SC/g15.py judge a15 $(for c in $B1 $RE; do P $c; done) > results/p0/g15_all.json
$PY $SC/g15.py adv > results/p0/g15_adv.txt; st "JUDGED G15A all" "results/p0/g15_all.json; available advantage results/p0/g15_adv.json: $(cut -c1-160 results/p0/g15_adv.txt)"
# ---- 5. N90
# 12-13 coordinator (c): N90 method arms use GRAM_TEACH_FAST=1 (equivalent by ut_ts.py; N26 stays on the old path)
# 12-13 coordinator item 6 (b): GRAM_TEACH_SELFMIR=1 on all four N90 arms (self-mirror teachers direct path only; UPW draw lists a self-mirror set once -> control arms get it too so both arms draw the same sets)
S90=$($PY $SC/g15.py teachers n90 tmp/teach_n90) || { st "BLOCKED G15" "N90 teacher selection failed"; exit 1; }
st "QUEUED G15 N90" "$(echo $S90 | tr ';' '\n' | wc -l) teacher sets (tmp/teach_n90/teachers.txt)"
# new N90 teachers are the 15-A specialists: their own/mirror lines are the G15AW lines (same task lines as G15W), no extra teacher lines
for x in "go2w_n90_m20|N90M20|3000|$(MR "$S90" teach_n90 0.20) GRAM_TEACH_FAST=1 GRAM_TEACH_SELFMIR=1" "go2w_n90_c20|N90C20|3000|$(CT "$S90" 0.20) GRAM_TEACH_SELFMIR=1"; do
  IFS="|" read T K N E <<< "$x"; big_arm $T $K $N "$E" "$S90" & sleep 30
  until alive $T || grep -q "DONE G15 $K \|CKPT G15 $K \|FAILED G15 $K" $QS; do sleep 20; done; done
# 12-13 22:xx coordinator (D): third slot = 16-A (g16.sh), then 12-A (released by g16.sh); N90 40 % pair cancelled (gives way to item 18);
# +1500 continuations of qualified specialists dropped; S3 rest 4 and 12-C (bplc3k) stay held until the coordinator decides.
# item 17: the 20 % control arm is continued after its 3000 it only after the method total cost is confirmed (separate step).
wait; st "G15_END" "all item-15 arms returned"
