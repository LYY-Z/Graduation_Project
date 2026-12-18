#!/bin/bash
# 12-14 §7.73 补记四 (referee ruling B, adopted by the coordinator): R18PANCL = R18PANC ("TOPPO 的两个组件", shared leg) again FROM SCRATCH,
#   seed 1, uninterrupted, --max_iterations 23500 (not a resume: GRAM_RESUME_LR failed its pre-fixed verification). Run name go2w_r18panc23_s1.
#   Env = R18PANC's env exactly, except GRAM_SAVE_EVERY 2500 -> 500 (save points; as R18LSC / R18LSCS2, so 14500 and 19000 exist).
#   No GRAM_RESUME_LR, GRAM_CLIP_FIX=1. Timeout 48 h. Health as R18PANC (rew, episode length(1000) >= 472).
#   Read points 5000 10000 14500 19000 23499 (key R18PANCL<n>), 14 eval lines each with R18PANC's eval settings (shared leg kept,
#   GRAM_PAN_OFFICIAL=1 prefix), queued automatically. Anomaly rules (stop and report): reward rule rewrule.py 0.20 300 100 (every 10 min);
#   drop rule g27_read.py exit 3 (every 15 min). Repeat rule (R18PANCL5000 vs R18PANC4999, any class |d| > 0.05): g27_read.py exit 4 ->
#   status line "REPEAT G27 R18PANCL" + report; training NOT stopped by this rule (it concerns the reading). While the flag is up, no
#   further read point is judged (drop rule paused) until the coordinator creates tmp/G27_REPEAT_SEEN (21:4x coordinator).
# Gate tmp/G27PANC_GO (set by the coordinator only). Priority: takes a training slot only while no base-continuation run (R18LSCX: gate
#   tmp/G26X_GO set, LSCV verified/accepted, not yet running/ended), no ready centering arm (g25dx.sh: tmp/G25DX_GO or tmp/G25DXM_GO,
#   its start condition met, an arm of that phase not yet started) and no other ready run flagged by a file tmp/G27_PRIO_* is waiting.
# Functions below lines "set -u".."dirof" are copied from g24lit3.sh lines 20-113 (status keys G24 -> G27, messages g24 -> g27panc).
# Usage: g27panc.sh dry | g27panc.sh run
set -u
MODE0=$1
I=/data3/robotic_dog/lyy_ws/gram_innov; cd $I; SC=$I/scripts/cmap; RD=$I/results/ca; JF=$SC/ca_jobs_d1c.txt
QS=results/p0/QUEUE_STATUS.txt; PL=logs_console/PAUSED_FOR_USER.txt; ST=logs_console/sp_status.log; H=$RD/P1HOLD
RUNS=runs/unitree_go2w_custom; PY=/data3/robotic_dog/lyy_ws/gram_compatibility/envs/lyy_gram_smoke_py311/bin/python
CF="GRAM_CLIP_FIX=1 GRAM_GRADNORM_LOG=1"
NB="GRAM_DEP_TRAIN=1 GRAM_PASSIVE_RAND=0.2,0.5 GRAM_PASSIVE_CORNER=0.30 GRAM_NORM_RESUME_COUNT=1"
FB="GRAM_FAULT_FAMILY=1 GRAM_FF_MODE=kdead GRAM_HEAD_PEN=1"
E_LSC="$FB GRAM_LEGSHARE=1 GRAM_SAVE_EVERY=500 $NB $CF"   # = g18e.sh E_LSC (reference for the dry diff only)
E_AUG="$FB GRAM_SYM_AUG=1 GRAM_SAVE_EVERY=2500 $NB $CF"
E_MML="$FB GRAM_MIRROR_LOSS=4.0 GRAM_SAVE_EVERY=2500 $NB $CF"
E_YU="$FB GRAM_MIRROR_LOSS=4.0 GRAM_MIRROR_LOSS_NODETACH=1 GRAM_YU_ASSIST=1 GRAM_SAVE_EVERY=2500 $NB $CF"
E_PANC="$FB GRAM_LEGSHARE=1 GRAM_PAN=1 GRAM_PAN_LN=0 GRAM_PAN_OFFICIAL=1 GRAM_SAVE_EVERY=2500 $NB $CF"
E_RJM="GRAM_FAULT_FAMILY=1 GRAM_FF_MODE=kdead GRAM_FF_RJM=1 GRAM_RJM_STAGE0=3 GRAM_FF_MASK_ACTION=1 GRAM_FF_ONSET0=1 GRAM_HEAD_PEN=1 GRAM_SAVE_EVERY=2500 $NB $CF"
E_PLRC="$FB GRAM_FF_PLR=1 GRAM_PLR_LOGDIST=1 GRAM_LEGSHARE=1 GRAM_SAVE_EVERY=2500 $NB $CF"
# smoke lines: common to all arms, then per arm "required|forbidden" (grep -E patterns, ';'-separated)
SMK_ALL='\[CLIPFIX\] GRAM_CLIP_FIX=1: every minibatch, each group clipped separately to max norm 1 ;\[GRADNORM\] update 0 .*clip_fix True;\[D1\] actor input;\[PASSIVE\] GRAM_PASSIVE_RAND;\[HEADPEN\] GRAM_HEAD_PEN=1;\[FF\] mode kdead'
SMK_AUG='\[SYM\] GRAM_SYM_AUG=1;\[SYM\] mirror twice = identity check|\[MLOSS\];\[SYM-MLOSS\];\[SYM-ISFIX\];\[SYM\] GRAM_SYM_AUG_GROUP;\[LS\] GRAM_LEGSHARE'
SMK_MML='\[MLOSS\] GRAM_MIRROR_LOSS=4.0: loss \+= coeff \* MSE\(mean\(M o, M c\), M mean\(o, c\).detach\(\)\)|\[SYM\] GRAM_SYM_AUG=1;GRAM_MIRROR_LOSS_NODETACH=1;\[YU\];\[LS\] GRAM_LEGSHARE'
SMK_YU='\[MLOSS\] GRAM_MIRROR_LOSS=4.0;\[MLOSS\] GRAM_MIRROR_LOSS_NODETACH=1;\[YU\] GRAM_YU_ASSIST=1|\[SYM\] GRAM_SYM_AUG=1;\[LS\] GRAM_LEGSHARE'
SMK_PANC='\[LS\] GRAM_LEGSHARE=1;\[PAN\] GRAM_PAN=1;\[PANO\] GRAM_PAN_OFFICIAL=1|\[SYM\];\[MLOSS\];\[PLR\]'
SMK_RJM='\[RJM\] GRAM_RJM_STAGE0=3;\[RJM\] GRAM_FF_RJM=1;\[FF-MASK\] GRAM_FF_MASK_ACTION=1|\[LS\] GRAM_LEGSHARE;\[SYM\];\[MLOSS\];\[PLR\]'
SMK_PLRC='\[PLR\] GRAM_FF_PLR=1;\[PLR\] it 0:;\[LS\] GRAM_LEGSHARE=1|\[RJM\];\[FF-MASK\];\[SYM\];\[MLOSS\];\[PAN\]'
st() { echo "$(date -Is) $1 ${2:-} ${3:-}" >> $QS; }
ours() { D1_OURS_ONLY=1 bash $SC/d1_worker.sh $1 count /dev/null; }
alive() { ps -u robotic_dog -o args= | grep -v grep | grep -q -- "--run_name $1 "; }
cap() { ls tmp/G15_CAP2_* > /dev/null 2>&1 && echo 2 || echo 3; }
nwant() { ls tmp/G26_WANT_* 2>/dev/null | wc -l; }   # slots reserved by g26x.sh
ntrain() { ps -u robotic_dog -o args= | grep -v grep | grep "source.train" | grep -v "timeout" | grep -c "run_name"; }
args() { sed "s/--max_iterations 10000/--max_iterations $1/" tmp/pp_args.txt | sed "s/--alg_name contextual_rl/--alg_name ${ALG:-contextual_rl}/; s/$/ ${XA:-}/"; }   # from scratch; ALG / XA for RJMm
evq() { ( flock 8; grep -v -F -f <(cut -d"|" -f1 $JF | sed 's/$/|/') $1 > $1.new; [ -s $1.new ] && cat $1.new >> $JF ) 8>$JF.vrlock; }
reg() { grep -q "^$1|" $SC/cm_models.txt || echo "$1|$2|${ALG:-contextual_rl}|full|$3" >> $SC/cm_models.txt; }
gpu_slot() { for g in 0 1; do [ $(ours $g) -lt 2 ] && { echo $g; return; }; done; }
handover() {   # as g18e.sh / g15.sh (14:47 hard rule): P1HOLD only while a training slot is allowed and we wait for a GPU slot, <= 5 min, then cool-down
  local W=$1 G="" held=0 t0=0 cool=0
  while true; do
    if [ $(ntrain) -lt $(( $(cap) - $(nwant) - $(nprio) )) ]; then
      G=$(gpu_slot); [ -n "$G" ] && break
      local now=$(date +%s)
      if [ $held = 1 ] && [ $((now - t0)) -ge 300 ]; then rm -f $H; held=0; cool=$now; echo "$(date -Is) g27: P1HOLD released after 5 min without a free GPU slot ($W)" >> $PL
      elif [ $held = 0 ] && [ $((now - cool)) -ge 300 ] && [ ! -f $H ]; then touch $H; held=1; t0=$now; echo "$(date -Is) g27: P1HOLD set (training slot allowed, waiting <= 5 min for a GPU slot for $W)" >> $PL; fi
    elif [ $held = 1 ]; then rm -f $H; held=0; echo "$(date -Is) g27: P1HOLD removed (trainings at cap; $W waits)" >> $PL; fi
    sleep 20; done
  echo "$G $held"; }
launch() {   # launch <tag> <its> <env> <timeout h>
  exec 7>tmp/s3_launch.lock; flock 7
  local T=$1 N=$2 E=$3 TH=$4; read G held <<< "$(handover $T)"
  [ -f $H ] || held=0; [ $held = 0 ] && { touch $H; held=1; }
  ( exec 9>$RD/.slot_gpu$G; flock 9
    ( exec 9>&- 7>&-; export $E; bash scripts/run_wfam.sh $G $T $TH $(args $N) >> $ST )
    for i in $(seq 1 60); do alive $T && break; sleep 5; done
    echo "$(date -Is) g27panc started $T $N it seed 1 GPU$G from scratch, timeout ${TH} h (alg ${ALG:-contextual_rl}; env: $E); ours on GPU$G now $(ours $G); our trainings $(ntrain)" >> $PL )
  rm -f $H; flock -u 7; exec 7>&-; return 0; }
hv() { awk -v c=$2 -v k="$3" '/Learning iteration/ {split($0, a, "iteration "); split(a[2], b, "/"); it = b[1] + 0}
  index($0, k) && it >= c - 5 && it <= c + 5 {split($0, x, ": "); s += x[2]; n++} END {if (n) printf "%.2f", s / n; else print "nan"}' runs/_console/$1.log; }
itnow() { grep -a "Learning iteration" runs/_console/$1.log | tail -1 | sed 's/.*iteration \([0-9]*\)\/.*/\1/'; }
waitit() { until [ "$(itnow $1)" -ge $2 ] 2>/dev/null || ! alive $1; do sleep 60; done; }
hstop() { local p=$(ps -u robotic_dog -o pid=,args= | grep -v grep | grep "source.train" | grep -- "--run_name $1 " | awk '{print $1}')
  [ -n "$p" ] && kill -INT $p; echo "$(date -Is) g27panc: SIGINT $1 pid $p (own, ps -u checked): health check failed: $3" >> $PL; st "FAILED G27 $2 health" "$3; stopped"; }
nanchk() { [ $(grep -a -c Traceback runs/_console/$1.log) -eq 0 ] && ! grep -a -i -q "nan\b" <(grep -a "Mean reward\|Mean episode length\|Mean action noise" runs/_console/$1.log); }
# health, kind "rew <EL>": reward(500) >= reward(100) + 10, reward(1000) >= reward(500) - 2, episode length(1000) >= EL (g18e health / g18c health_rjm)
# kind "len <it:floor ...>": no Traceback / NaN, episode length at each it >= floor (g18c / g18d health_yu)
health() { local T=$1 K=$2 KIND=$3; shift 3
  if [ $KIND = rew ]; then local EL=$1; waitit $T 506
    local r1=$(hv $T 100 "Mean reward") r5=$(hv $T 500 "Mean reward")
    awk -v a=$r1 -v b=$r5 'BEGIN {exit !(a == a + 0 && b == b + 0 && b >= a + 10)}' || { hstop $T $K "it 500: reward(100) $r1, reward(500) $r5 (need >= +10)"; return 1; }
    st "HEALTH G27 $K 500" "ok: reward(100) $r1 -> reward(500) $r5"; waitit $T 1006
    local r10=$(hv $T 1000 "Mean reward") e10=$(hv $T 1000 "Mean episode length")
    awk -v b=$r5 -v c=$r10 -v e=$e10 -v m=$EL 'BEGIN {exit !(c == c + 0 && e == e + 0 && c >= b - 2 && e >= m)}' || { hstop $T $K "it 1000: reward $r10 (500: $r5, need >= -2), episode length $e10 (need >= $EL)"; return 1; }
    st "HEALTH G27 $K 1000" "ok: reward(1000) $r10, episode length(1000) $e10 (>= $EL)"
  else for c in "$@"; do waitit $T $((${c%%:*} + 6))
      local e=$(hv $T ${c%%:*} "Mean episode length")
      nanchk $T || { hstop $T $K "it ${c%%:*}: Traceback or NaN"; return 1; }
      awk -v e=$e -v m=${c#*:} 'BEGIN {exit !(e == e + 0 && e >= m)}' || { hstop $T $K "it ${c%%:*}: episode length $e < ${c#*:}"; return 1; }
      st "HEALTH G27 $K ${c%%:*}" "ok: no Traceback / NaN; episode length $e (>= ${c#*:})"; done
    st "HEALTH G27 $K 1000" "ok (all floors)"; fi; }
waitend() { sleep 90; while alive $1; do sleep 60; done; sleep 20; }
# smkchk <log> <arm spec>: prints the missing required / present forbidden patterns; returns 0 if none
smkchk() { local L=$1 req=${2%%|*} forb=${2#*|} bad="" p
  IFS=';' read -ra R <<< "$SMK_ALL;$req"; for p in "${R[@]}"; do grep -a -q -E "$p" $L || bad="$bad missing:[$p]"; done
  IFS=';' read -ra F <<< "$forb"; for p in "${F[@]}"; do grep -a -q -E "$p" $L && bad="$bad forbidden:[$p]"; done
  [ $(grep -a -c Traceback $L) -eq 0 ] || bad="$bad traceback"; grep -a -q "Learning iteration" $L || bad="$bad no-iteration"
  echo "$bad"; [ -z "$bad" ]; }
smoke() { local T=${1}_qsmoke E=$2 K=$3 SPEC=$4
  grep -q "SMOKE_DONE G27 $K " $QS && return 0
  launch $T 20 "$E" 1; waitend $T; local L=runs/_console/$T.log
  local it=$(grep -a "Iteration time" $L | tail -10 | grep -o "[0-9.]*s" | tr -d s | awk '{s+=$1; n++} END {if (n) printf "%.2f", s / n}')
  local bad; bad=$(smkchk $L "$SPEC") || { st "FAILED G27 $K smoke" "$L:$bad"; return 1; }
  rm -rf $RUNS/*_$T; echo "$(date -Is) g27panc: deleted smoke run dir $T" >> $PL
  st "SMOKE_DONE G27 $K " "20 it ok, mean of last 10 iteration times ${it}s; $(grep -a -m1 '\[GRADNORM\]' $L | cut -c1-200)"; }
# eval lines: plain net -> LEGSHARE removed; MASK=1 -> GRAM_FF_MASK_ACTION=1 added (as training); EPRE -> extra prefix in field 5 (PANC critic)
evlines() { local K=$1 ck=$2; { $PY $SC/p1b_jobs.py dev $K $ck; $PY $SC/p1b_jobs.py tc $K $ck; } |
  if [ "${KEEPLS:-0}" = 1 ]; then cat; else sed "s/GRAM_LEGSHARE=1 //"; fi |
  awk -F'|' -v m="${MASK:-0}" -v e="${EPRE:-}" 'BEGIN {OFS="|"} {if (m == "1") $5 = "GRAM_FF_MASK_ACTION=1 " $5; if (e != "") $5 = e " " $5; print}'; }
dirof() { local d=""; until d=$(ls -d $RUNS/*_$1 2>/dev/null | tail -1); [ -n "$d" ] || ! alive $1; do sleep 30; done; echo $d; }   # 12-15 fix: was missing (g24lit3.sh line 114)
# ---------- g27panc ----------
T=go2w_r18panc23_s1; K=R18PANCL; PTS="5000 10000 14500 19000 23499"
E_PANCL="$FB GRAM_LEGSHARE=1 GRAM_PAN=1 GRAM_PAN_LN=0 GRAM_PAN_OFFICIAL=1 GRAM_SAVE_EVERY=500 $NB $CF"
export KEEPLS=1 EPRE=GRAM_PAN_OFFICIAL=1
nprio() { local n=0
  if [ -f tmp/G26X_GO ] && grep -q "VERIFIED G26 R18LSCV\|ACCEPTED G26 R18LSCV" $QS && ! grep -q "RUNNING G26 R18LSCX \|ADOPTED G26 R18LSCX\|FAILED G26 R18LSCX\|STOPPED G26 R18LSCX\|TRAINED G26 R18LSCX" $QS && [ ! -f tmp/G26_WANT_x ]; then n=$((n + 1)); fi
  n=$((n + $(g25ready) + $(ls tmp/G27_PRIO_* 2>/dev/null | wc -l))); echo $n; }
notall() { local x; for x in "$@"; do grep -q "RUNNING G25 $x \|ADOPTED G25 $x\|FAILED G25 $x" $QS || return 0; done; return 1; }
g25ready() {   # 21:4x coordinator: centering controller g25dx.sh counts as ready when its gate exists, its own start condition holds
  # (phase T: TRAINED G26 R18LSCX + QUEUED G26 R18LSCX23499; phase M: DXQUAL G25) and one of the phase's arms has not started yet
  if [ -f tmp/G25DX_GO ] && grep -q "TRAINED G26 R18LSCX" $QS && grep -q "QUEUED G26 R18LSCX23499 " $QS && notall DXT_bFL DXT_aFL DXT_g DXT_m DXT_f DXC; then echo 1
  elif [ -f tmp/G25DXM_GO ] && grep -q "DXQUAL G25" $QS && notall DXM DXM1 DXU; then echo 1; else echo 0; fi; }
pstop() { local p=$(ps -u robotic_dog -o pid=,args= | grep -v grep | grep "source.train" | grep -- "--run_name $T " | awk '{print $1}')
  [ -n "$p" ] && kill -INT $p; echo "$(date -Is) g27panc: SIGINT $T pid ${p:-none (not running)} (own, ps -u checked): $1: $2" >> $PL; st "$1" "$2; stopped"; }
if [ "$MODE0" = dry ]; then
  envof() { ( export $1; env | grep "^GRAM_" | sort ); }; oldenv() { sed -n 1,80p runs/_console/$1.log | grep -a "^GRAM_" | sort; }
  oldargs() { grep -a -m1 "^cmd:" runs/_console/$1.log | sed "s/^cmd: //; s/.* -m source.train --run_name [^ ]* --logger tensorboard --device cuda:0 --headless //; s/ --kit_args.*//" | tr " " "\n"; }
  echo "== env vs R18PANC log (< R18PANC, > new):"; diff <(oldenv go2w_r18panc_s1) <(envof "$E_PANCL")
  echo "== args vs R18PANC cmd (< R18PANC, > new):"; diff <(oldargs go2w_r18panc_s1) <(args 23500 | tr " " "\n" | grep .)
  echo "== run name: R18PANC go2w_r18panc_s1 -> $T; exists already: $(ls -d $RUNS/*_$T 2>/dev/null | wc -l) run dir(s), $(ls runs/_console/$T.log 2>/dev/null | wc -l) log(s)"
  echo "== eval lines per point: $(evlines ${K}5000 model_5000.pt | wc -l); sample: $(evlines ${K}5000 model_5000.pt | head -1 | cut -d'|' -f1,3,5 | cut -c1-220)"
  echo "   field 5 identical to the R18PANC4999 lines queued at 20:08 (tmp/g24_ev_R18PANC4999.txt)? $(diff <(evlines ${K}5000 x | cut -d'|' -f5) <(cut -d'|' -f5 tmp/g24_ev_R18PANC4999.txt) > /dev/null && echo yes || echo NO)"
  echo "== reward rule on the R18PANC log (backtest, expect no trigger): $($PY $SC/rewrule.py runs/_console/go2w_r18panc_s1.log 0.20 300 100 | sed 's/.*: iterations/iterations/')"
  echo "== g27_read selftest: $($PY $SC/g27_read.py --selftest | tail -1); live: $($PY $SC/g27_read.py | grep '^== \|R18PANC4999' | tr '\n' ' ')"
  echo "== slot rule now: our trainings $(ntrain), cap $(cap), reserved by g26 $(nwant), priority runs waiting $(nprio) -> may launch: $( [ $(ntrain) -lt $(( $(cap) - $(nwant) - $(nprio) )) ] && echo yes || echo no)"
  echo "== g25ready now: $(g25ready); test with a fake status file: $(QS0=$QS; QS=$(mktemp); printf 'TRAINED G26 R18LSCX\nQUEUED G26 R18LSCX23499 x\n' > $QS; touch tmp/G25DX_GO.t; a=$( [ -f tmp/G25DX_GO ] && echo skip || { mv tmp/G25DX_GO.t tmp/G25DX_GO; g25ready; for x in DXT_bFL DXT_aFL DXT_g DXT_m DXT_f DXC; do echo "RUNNING G25 $x " >> $QS; done; g25ready; rm -f tmp/G25DX_GO; } ); rm -f $QS tmp/G25DX_GO.t; QS=$QS0; echo $a) (expect 1 0)"
  echo "== gate tmp/G27PANC_GO: $(ls tmp/G27PANC_GO 2>/dev/null || echo 'not set')"
  echo "== checkpoints: 47 x $(ls -la $RUNS/2026-12-14_17-16-18_go2w_r18panc_s1/model_2500.pt | awk '{print $5}') bytes; /data3 free $(df -h /data3 | awk 'NR==2 {print $4}')"
  exit 0; fi
st "G27PANC_START" "R18PANCL waits for tmp/G27PANC_GO"
until [ -f tmp/G27PANC_GO ]; do sleep 60; done
until [ $(nprio) -eq 0 ]; do sleep 60; done
if alive $T; then st "ADOPTED G27 $K" "$T"; elif ! grep -q "RUNNING G27 $K " $QS; then launch $T 23500 "$E_PANCL" 48; st "RUNNING G27 $K " "$T 23500 it from scratch seed 1 (R18PANC switches, SAVE_EVERY 500)"; fi
d=$(dirof $T)
grep -q "HEALTH G27 $K 1000" $QS || health $T $K rew 472 || exit 1
( while alive $T; do r=$($PY $SC/rewrule.py runs/_console/$T.log 0.20 300 100)
    echo "$r" | grep -q "TRIGGER at" && { pstop "STOPPED G27 $K reward" "$r"; break; }; sleep 600; done ) &
( while true; do   # 21:4x coordinator: while the REPEAT flag is up, no further read point is judged until tmp/G27_REPEAT_SEEN exists
    if grep -q "REPEAT G27 $K" $QS && [ ! -f tmp/G27_REPEAT_SEEN ]; then ! alive $T && grep -q "STOPPED G27 $K\|FAILED G27 $K\|TRAINED G27 $K" $QS && break; sleep 900; continue; fi
    $PY $SC/g27_read.py --out results/p0/g27_read.json > results/p0/g27_read.txt 2>&1; rc=$?
    if [ $rc = 4 ] && ! grep -q "REPEAT G27 $K" $QS; then st "REPEAT G27 $K" "$(grep '^== repeat' results/p0/g27_read.txt | cut -c1-300) - stop and report before reading anything else"; fi
    if [ $rc = 3 ]; then grep -q "STOPPED G27 $K drop" $QS || pstop "STOPPED G27 $K drop" "$(grep '^== drop rule' results/p0/g27_read.txt | cut -c1-300)"; break; fi
    grep -q "R18PANCL23499 .* | tc [0-9]" results/p0/g27_read.txt && break
    grep -q "STOPPED G27 $K\|FAILED G27 $K" $QS && ! alive $T && break
    sleep 900; done ) &
for n in $PTS; do grep -q "QUEUED G27 $K$n " $QS && continue
  while [ ! -f $d/model_$n.pt ] && alive $T; do sleep 60; done; sleep 20
  [ -f $d/model_$n.pt ] || { grep -q "STOPPED G27 $K" $QS || st "FAILED G27 $K" "model_$n.pt not written; tb $(grep -a -c Traceback runs/_console/$T.log)"; break; }
  reg $K$n $T model_$n.pt; evlines $K$n model_$n.pt > tmp/g27_ev_$K$n.txt; evq tmp/g27_ev_$K$n.txt
  st "QUEUED G27 $K$n " "$T model_$n.pt: $(wc -l < tmp/g27_ev_$K$n.txt) eval lines"; done
waitend $T; grep -q "STOPPED G27 $K\|FAILED G27 $K" $QS || st "TRAINED G27 $K" "$T"; wait
