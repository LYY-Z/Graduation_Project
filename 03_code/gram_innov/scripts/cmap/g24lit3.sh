#!/bin/bash
# 12-14 coordinator (user decisions: common trainer hyperparameters, method definitions per official code; Mittal row = augmentation only;
# main base R18LSC model_14499) + reviewer items 1-4. Literature chain, all from scratch, seed 1, GRAM_CLIP_FIX=1 GRAM_GRADNORM_LOG=1,
# new conditions (NB), run_wfam timeout 48 h. One controller for all six arms (replaces the dormant R18MAS / R18MML branches of g18b and
# the never-started g18c / g18d; their GO flags G18LIT_GO / G18X_GO / G18RJM_GO are not used any more).
#   5000 it (read model_4999):  R18AUG (augmentation only, mirror loss off), R18MML (mirror loss only, coeff 4, rsl_rl detach),
#                               R18YU (Yu et al. full: mirror loss 4 no detach + assist curriculum), R18PANC (TOPPO's two components, shared leg)
#   10000 it (read 5000, 9999): R18RJMm (Kim et al. +Masking, domain_rand), R18PLRC (PLR, shared leg)
# Order: launches in the order above, each arm only after the previous one is RUNNING (or FAILED); slots via handover (cap / GPU).
# Gate: tmp/G24LIT_GO (coordinator, after review). R18RJMm additionally waits for tmp/G24RJM_GO after its smoke (manual check of [D1] / [RJM]).
# Smoke (20 it) per arm: required lines present, forbidden lines absent (see SMK_*), 0 Traceback.
# Revision 12-14 (user plan item 27, coordinator item 6; backup .bak_20261214g26; controller restart only, running arms are adopted):
#   (1) slot reservation: launches only while our trainings < cap - (number of tmp/G26_WANT_* files) (g26x.sh: verification /
#       continuation / seed 2 each reserve one slot while waiting); (2) R18PLRC additionally waits for "TRAINED G24 R18PANC" or
#       "FAILED G24 R18PANC" or "FAILED G26 R18LSCV" (PLRC takes PANC's slot; or the slot the failed verification gives back).
# g24lit3.sh (12-14 17:4x coordinator; copy of g24lit2.sh which is running): R18PLRC no longer waits for R18RJMm RUNNING (PREV = R18PANC,
#   GATE2 unchanged and already met by the FAILED G26 R18LSCV line) -> PLRC takes the slot now; R18RJMm's main launch additionally waits
#   for "TRAINED G24 R18PANC" or "FAILED G24 R18PANC" (after G24RJM_GO) -> RJMm takes PANC's slot. Status lines / keys unchanged.
# Usage: g24lit3.sh dry | g24lit3.sh run   (revised copy of g24lit.sh; status lines / keys unchanged)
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
    if [ $(ntrain) -lt $(( $(cap) - $(nwant) )) ]; then
      G=$(gpu_slot); [ -n "$G" ] && break
      local now=$(date +%s)
      if [ $held = 1 ] && [ $((now - t0)) -ge 300 ]; then rm -f $H; held=0; cool=$now; echo "$(date -Is) g24: P1HOLD released after 5 min without a free GPU slot ($W)" >> $PL
      elif [ $held = 0 ] && [ $((now - cool)) -ge 300 ] && [ ! -f $H ]; then touch $H; held=1; t0=$now; echo "$(date -Is) g24: P1HOLD set (training slot allowed, waiting <= 5 min for a GPU slot for $W)" >> $PL; fi
    elif [ $held = 1 ]; then rm -f $H; held=0; echo "$(date -Is) g24: P1HOLD removed (trainings at cap; $W waits)" >> $PL; fi
    sleep 20; done
  echo "$G $held"; }
launch() {   # launch <tag> <its> <env> <timeout h>
  exec 7>tmp/s3_launch.lock; flock 7
  local T=$1 N=$2 E=$3 TH=$4; read G held <<< "$(handover $T)"
  [ -f $H ] || held=0; [ $held = 0 ] && { touch $H; held=1; }
  ( exec 9>$RD/.slot_gpu$G; flock 9
    ( exec 9>&- 7>&-; export $E; bash scripts/run_wfam.sh $G $T $TH $(args $N) >> $ST )
    for i in $(seq 1 60); do alive $T && break; sleep 5; done
    echo "$(date -Is) g24lit started $T $N it seed 1 GPU$G from scratch, timeout ${TH} h (alg ${ALG:-contextual_rl}; env: $E); ours on GPU$G now $(ours $G); our trainings $(ntrain)" >> $PL )
  rm -f $H; flock -u 7; exec 7>&-; return 0; }
hv() { awk -v c=$2 -v k="$3" '/Learning iteration/ {split($0, a, "iteration "); split(a[2], b, "/"); it = b[1] + 0}
  index($0, k) && it >= c - 5 && it <= c + 5 {split($0, x, ": "); s += x[2]; n++} END {if (n) printf "%.2f", s / n; else print "nan"}' runs/_console/$1.log; }
itnow() { grep -a "Learning iteration" runs/_console/$1.log | tail -1 | sed 's/.*iteration \([0-9]*\)\/.*/\1/'; }
waitit() { until [ "$(itnow $1)" -ge $2 ] 2>/dev/null || ! alive $1; do sleep 60; done; }
hstop() { local p=$(ps -u robotic_dog -o pid=,args= | grep -v grep | grep "source.train" | grep -- "--run_name $1 " | awk '{print $1}')
  [ -n "$p" ] && kill -INT $p; echo "$(date -Is) g24lit: SIGINT $1 pid $p (own, ps -u checked): health check failed: $3" >> $PL; st "FAILED G24 $2 health" "$3; stopped"; }
nanchk() { [ $(grep -a -c Traceback runs/_console/$1.log) -eq 0 ] && ! grep -a -i -q "nan\b" <(grep -a "Mean reward\|Mean episode length\|Mean action noise" runs/_console/$1.log); }
# health, kind "rew <EL>": reward(500) >= reward(100) + 10, reward(1000) >= reward(500) - 2, episode length(1000) >= EL (g18e health / g18c health_rjm)
# kind "len <it:floor ...>": no Traceback / NaN, episode length at each it >= floor (g18c / g18d health_yu)
health() { local T=$1 K=$2 KIND=$3; shift 3
  if [ $KIND = rew ]; then local EL=$1; waitit $T 506
    local r1=$(hv $T 100 "Mean reward") r5=$(hv $T 500 "Mean reward")
    awk -v a=$r1 -v b=$r5 'BEGIN {exit !(a == a + 0 && b == b + 0 && b >= a + 10)}' || { hstop $T $K "it 500: reward(100) $r1, reward(500) $r5 (need >= +10)"; return 1; }
    st "HEALTH G24 $K 500" "ok: reward(100) $r1 -> reward(500) $r5"; waitit $T 1006
    local r10=$(hv $T 1000 "Mean reward") e10=$(hv $T 1000 "Mean episode length")
    awk -v b=$r5 -v c=$r10 -v e=$e10 -v m=$EL 'BEGIN {exit !(c == c + 0 && e == e + 0 && c >= b - 2 && e >= m)}' || { hstop $T $K "it 1000: reward $r10 (500: $r5, need >= -2), episode length $e10 (need >= $EL)"; return 1; }
    st "HEALTH G24 $K 1000" "ok: reward(1000) $r10, episode length(1000) $e10 (>= $EL)"
  else for c in "$@"; do waitit $T $((${c%%:*} + 6))
      local e=$(hv $T ${c%%:*} "Mean episode length")
      nanchk $T || { hstop $T $K "it ${c%%:*}: Traceback or NaN"; return 1; }
      awk -v e=$e -v m=${c#*:} 'BEGIN {exit !(e == e + 0 && e >= m)}' || { hstop $T $K "it ${c%%:*}: episode length $e < ${c#*:}"; return 1; }
      st "HEALTH G24 $K ${c%%:*}" "ok: no Traceback / NaN; episode length $e (>= ${c#*:})"; done
    st "HEALTH G24 $K 1000" "ok (all floors)"; fi; }
waitend() { sleep 90; while alive $1; do sleep 60; done; sleep 20; }
# smkchk <log> <arm spec>: prints the missing required / present forbidden patterns; returns 0 if none
smkchk() { local L=$1 req=${2%%|*} forb=${2#*|} bad="" p
  IFS=';' read -ra R <<< "$SMK_ALL;$req"; for p in "${R[@]}"; do grep -a -q -E "$p" $L || bad="$bad missing:[$p]"; done
  IFS=';' read -ra F <<< "$forb"; for p in "${F[@]}"; do grep -a -q -E "$p" $L && bad="$bad forbidden:[$p]"; done
  [ $(grep -a -c Traceback $L) -eq 0 ] || bad="$bad traceback"; grep -a -q "Learning iteration" $L || bad="$bad no-iteration"
  echo "$bad"; [ -z "$bad" ]; }
smoke() { local T=${1}_qsmoke E=$2 K=$3 SPEC=$4
  grep -q "SMOKE_DONE G24 $K " $QS && return 0
  launch $T 20 "$E" 1; waitend $T; local L=runs/_console/$T.log
  local it=$(grep -a "Iteration time" $L | tail -10 | grep -o "[0-9.]*s" | tr -d s | awk '{s+=$1; n++} END {if (n) printf "%.2f", s / n}')
  local bad; bad=$(smkchk $L "$SPEC") || { st "FAILED G24 $K smoke" "$L:$bad"; return 1; }
  rm -rf $RUNS/*_$T; echo "$(date -Is) g24lit: deleted smoke run dir $T" >> $PL
  st "SMOKE_DONE G24 $K " "20 it ok, mean of last 10 iteration times ${it}s; $(grep -a -m1 '\[GRADNORM\]' $L | cut -c1-200)"; }
# eval lines: plain net -> LEGSHARE removed; MASK=1 -> GRAM_FF_MASK_ACTION=1 added (as training); EPRE -> extra prefix in field 5 (PANC critic)
evlines() { local K=$1 ck=$2; { $PY $SC/p1b_jobs.py dev $K $ck; $PY $SC/p1b_jobs.py tc $K $ck; } |
  if [ "${KEEPLS:-0}" = 1 ]; then cat; else sed "s/GRAM_LEGSHARE=1 //"; fi |
  awk -F'|' -v m="${MASK:-0}" -v e="${EPRE:-}" 'BEGIN {OFS="|"} {if (m == "1") $5 = "GRAM_FF_MASK_ACTION=1 " $5; if (e != "") $5 = e " " $5; print}'; }
dirof() { local d=""; until d=$(ls -d $RUNS/*_$1 2>/dev/null | tail -1); [ -n "$d" ] || ! alive $1; do sleep 30; done; echo $d; }
arm() {   # arm <prev key or -> <tag> <key> <its> <env> <smoke spec> <health args...> -- <ckpts...>
  local PREV=$1 T=$2 K=$3 N=$4 E=$5 SPEC=$6; shift 6; local HA=() ; while [ "$1" != -- ]; do HA+=("$1"); shift; done; shift
  [ "$PREV" = - ] || until grep -q "RUNNING G24 $PREV \|FAILED G24 $PREV" $QS; do sleep 60; done
  [ -z "${GATE2:-}" ] || until grep -q "$GATE2" $QS; do sleep 60; done
  smoke $T "$E" $K "$SPEC" || return 1
  [ $K = R18RJMm ] && { until [ -f tmp/G24RJM_GO ]; do sleep 60; done; }
  [ -n "${GATE3:-}" ] && { alive $T || until grep -q "$GATE3" $QS; do sleep 60; done; }   # g24lit3: RJMm after PANC
  if alive $T; then st "ADOPTED G24 $K" "$T"; elif ! grep -q "RUNNING G24 $K " $QS; then launch $T $N "$E" 48; st "RUNNING G24 $K " "$T $N it from scratch seed 1"; fi
  local d=$(dirof $T)
  grep -q "HEALTH G24 $K 1000" $QS || health $T $K "${HA[@]}" || return 1
  for ck in "$@"; do
    grep -q "QUEUED G24 $K$ck " $QS && continue
    while [ ! -f $d/model_$ck.pt ] && alive $T; do sleep 60; done; sleep 20
    [ -f $d/model_$ck.pt ] || { st "FAILED G24 $K" "model_$ck.pt not written; tb $(grep -a -c Traceback runs/_console/$T.log)"; return 1; }
    reg $K$ck $T model_$ck.pt; evlines $K$ck model_$ck.pt > tmp/g24_ev_$K$ck.txt; evq tmp/g24_ev_$K$ck.txt
    st "QUEUED G24 $K$ck " "$T model_$ck.pt: $(wc -l < tmp/g24_ev_$K$ck.txt) eval lines"; done
  waitend $T; st "TRAINED G24 $K" "$T"; }
if [ "$MODE0" = dry ]; then
  envs() { ( export $1; env | grep "^GRAM_" | sort ); }
  for a in AUG MML YU PANC RJM PLRC; do eval E=\$E_$a; echo "== $a env: $(envs "$E" | tr '\n' ' ')"
    echo "   vs R18LSC: extra [$(comm -13 <(envs "$E_LSC") <(envs "$E") | tr '\n' ' ')] missing [$(comm -23 <(envs "$E_LSC") <(envs "$E") | tr '\n' ' ')]"; done
  ref=$(args 14500); for a in 5000 10000; do echo "== args $a it vs R18LSC args (word diff): $(diff <(echo $ref | tr ' ' '\n') <(args $a | tr ' ' '\n') | grep '^[<>]' | tr '\n' ' ')"; done
  echo "== RJMm args vs R18LSC args: $(diff <(echo $ref | tr ' ' '\n') <(ALG=domain_rand XA=--no_robust_use_latent_critic args 10000 | tr ' ' '\n') | grep '^[<>]' | tr '\n' ' ')"
  echo "== args words: $(args 5000 | wc -w)"
  echo "== slot rule now: our trainings $(ntrain), cap $(cap), reserved by g26 $(nwant) -> g24 may launch: $( [ $(ntrain) -lt $(( $(cap) - $(nwant) )) ] && echo yes || echo no)"
  echo "== PLRC extra gate: $(sed -n 's/.*GATE2="\([^"]*\)".*/\1/p' $0)"
  for a in "R18AUG4999 0 0 -" "R18RJMm9999 0 1 -" "R18PANC4999 1 0 GRAM_PAN_OFFICIAL=1" "R18PLRC9999 1 0 -"; do read k ls m e <<< "$a"; [ $e = - ] && e=""
    echo "== eval $k: $(KEEPLS=$ls MASK=$m EPRE=$e evlines $k model_x.pt | wc -l) lines; first: $(KEEPLS=$ls MASK=$m EPRE=$e evlines $k model_x.pt | head -1 | cut -d'|' -f1,3,5 | cut -c1-200)"; done
  echo "== smoke checker on the R18LSC smoke log (expect only arm-specific lines missing):"
  L=runs/_console/go2w_r18lsc_s1_qsmoke.log; [ -f $L ] || L=runs/_console/go2w_r18lsc_s1.log
  for a in AUG PLRC; do eval s=\$SMK_$a; echo "   $a on $(basename $L): $(smkchk $L "$s")"; done
  exit 0; fi
until [ -f tmp/G24LIT_GO ]; do sleep 60; done
st "G24LIT_START" "order AUG, MML, YU, PANC, RJMm, PLRC"
( arm -      go2w_r18aug_s1  R18AUG  5000  "$E_AUG"  "$SMK_AUG"  len 500:204.5 1000:239.2 -- 4999 ) &
( arm R18AUG go2w_r18mml_s1  R18MML  5000  "$E_MML"  "$SMK_MML"  rew 331 -- 4999 ) &
( arm R18MML go2w_r18yu_s1   R18YU   5000  "$E_YU"   "$SMK_YU"   len 500:110.9 1000:128.0 -- 4999 ) &
( KEEPLS=1 EPRE=GRAM_PAN_OFFICIAL=1 arm R18YU go2w_r18panc_s1 R18PANC 5000 "$E_PANC" "$SMK_PANC" rew 472 -- 4999 ) &
( export ALG=domain_rand XA=--no_robust_use_latent_critic MASK=1
  GATE3="TRAINED G24 R18PANC\|FAILED G24 R18PANC" arm R18PANC go2w_r18rjmm_s1 R18RJMm 10000 "$E_RJM" "$SMK_RJM" rew 463 -- 5000 9999 ) &
( KEEPLS=1 GATE2="TRAINED G24 R18PANC\|FAILED G24 R18PANC\|FAILED G26 R18LSCV" arm R18PANC go2w_r18plrc_s1 R18PLRC 10000 "$E_PLRC" "$SMK_PLRC" rew 200 -- 5000 9999 ) &
wait; st "G24LIT_END" "all six arms returned"
