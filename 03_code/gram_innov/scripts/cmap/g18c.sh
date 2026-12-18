#!/bin/bash
# 12-13 plan item 18 (coordinator 23:4x, reviewed): R18YU (Yu full = MMLc5k switches + new base, kdead, 5000 it, after R18MML in its slot) and
# R18RJM (RJMm = rjmm_s1 switches + new base, RJM draw kept, domain_rand, 10000 it, after 12-A in that slot). Seed 1, plain net, SAVE_EVERY 2500.
# RJM: after its 20-it smoke, waits for tmp/G18RJM_GO (manual check of the [D1] line / whether the domain_rand actor reads the context; if it
# does -> not the original setting, stop and report). Its eval lines carry GRAM_FF_MASK_ACTION=1 (as training). Read model_5000 / 9999.
# YU: health = first 1000 it no Traceback / no NaN; episode length vs old MMLc5k at the same iteration (500: 221.8, 1000: 256.0): below half -> stop.
# RJM health: reward(500) >= reward(100) + 10, reward(1000) >= reward(500) - 2, episode length(1000) >= 463 (old rjmm_s1 -23.8 / 1.9 / 2.0, 925.6).
# Usage: g18c.sh dry | g18c.sh run
set -u
MODE0=$1
I=/data3/robotic_dog/lyy_ws/gram_innov; cd $I; SC=$I/scripts/cmap; RD=$I/results/ca; JF=$SC/ca_jobs_d1c.txt
QS=results/p0/QUEUE_STATUS.txt; PL=logs_console/PAUSED_FOR_USER.txt; ST=logs_console/sp_status.log; H=$RD/P1HOLD
RUNS=runs/unitree_go2w_custom; PY=/data3/robotic_dog/lyy_ws/gram_compatibility/envs/lyy_gram_smoke_py311/bin/python
NB="GRAM_DEP_TRAIN=1 GRAM_PASSIVE_RAND=0.2,0.5 GRAM_PASSIVE_CORNER=0.30 GRAM_NORM_RESUME_COUNT=1"
E_RJM="GRAM_FAULT_FAMILY=1 GRAM_FF_MODE=kdead GRAM_FF_RJM=1 GRAM_RJM_STAGE0=3 GRAM_FF_MASK_ACTION=1 GRAM_FF_ONSET0=1 GRAM_HEAD_PEN=1 GRAM_SAVE_EVERY=2500 $NB"
E_YU="GRAM_FAULT_FAMILY=1 GRAM_FF_MODE=kdead GRAM_HEAD_PEN=1 GRAM_MIRROR_LOSS=4.0 GRAM_MIRROR_LOSS_NODETACH=1 GRAM_YU_ASSIST=1 GRAM_SAVE_EVERY=2500 $NB"
st() { echo "$(date -Is) $1 ${2:-} ${3:-}" >> $QS; }
ours() { D1_OURS_ONLY=1 bash $SC/d1_worker.sh $1 count /dev/null; }
alive() { ps -u robotic_dog -o args= | grep -v grep | grep -q -- "--run_name $1 "; }
cap() { ls tmp/G15_CAP2_* > /dev/null 2>&1 && echo 2 || echo 3; }
ntrain() { ps -u robotic_dog -o args= | grep -v grep | grep "source.train" | grep -v "timeout" | grep -c "run_name"; }
args() { sed "s/--max_iterations 10000/--max_iterations $1/" tmp/pp_args.txt | sed "s/--alg_name contextual_rl/--alg_name ${ALG:-contextual_rl}/; s/$/ ${XA:-}/"; }   # from scratch; ALG / XA for RJMm
evq() { ( flock 8; grep -v -F -f <(cut -d"|" -f1 $JF | sed 's/$/|/') $1 > $1.new; [ -s $1.new ] && cat $1.new >> $JF ) 8>$JF.vrlock; }
reg() { grep -q "^$1|" $SC/cm_models.txt || echo "$1|$2|${ALG:-contextual_rl}|full|$3" >> $SC/cm_models.txt; }
gpu_slot() { for g in 0 1; do [ $(ours $g) -lt 2 ] && { echo $g; return; }; done; }
handover() {   # as g15.sh (14:47 hard rule): P1HOLD only while a training slot is allowed and we wait for a GPU slot, <= 5 min, then cool-down
  local W=$1 G="" held=0 t0=0 cool=0
  while true; do
    if [ $(ntrain) -lt $(cap) ]; then
      G=$(gpu_slot); [ -n "$G" ] && break
      local now=$(date +%s)
      if [ $held = 1 ] && [ $((now - t0)) -ge 300 ]; then rm -f $H; held=0; cool=$now; echo "$(date -Is) g18c: P1HOLD released after 5 min without a free GPU slot ($W)" >> $PL
      elif [ $held = 0 ] && [ $((now - cool)) -ge 300 ] && [ ! -f $H ]; then touch $H; held=1; t0=$now; echo "$(date -Is) g18c: P1HOLD set (training slot allowed, waiting <= 5 min for a GPU slot for $W)" >> $PL; fi
    elif [ $held = 1 ]; then rm -f $H; held=0; echo "$(date -Is) g18c: P1HOLD removed (trainings at cap; $W waits)" >> $PL; fi
    sleep 20; done
  echo "$G $held"; }
launch() {   # launch <tag> <its> <env>
  exec 7>tmp/s3_launch.lock; flock 7
  local T=$1 N=$2 E=$3; read G held <<< "$(handover $T)"
  [ -f $H ] || held=0; [ $held = 0 ] && { touch $H; held=1; }
  ( exec 9>$RD/.slot_gpu$G; flock 9
    ( exec 9>&- 7>&-; export $E; bash scripts/run_wfam.sh $G $T 8 $(args $N) >> $ST )
    for i in $(seq 1 60); do alive $T && break; sleep 5; done
    echo "$(date -Is) g18c started $T $N it seed 1 GPU$G from scratch (env: $E); ours on GPU$G now $(ours $G); our trainings $(ntrain)" >> $PL )
  rm -f $H; flock -u 7; exec 7>&-; return 0; }
hv() { awk -v c=$2 -v k="$3" '/Learning iteration/ {split($0, a, "iteration "); split(a[2], b, "/"); it = b[1] + 0}
  index($0, k) && it >= c - 5 && it <= c + 5 {split($0, x, ": "); s += x[2]; n++} END {if (n) printf "%.2f", s / n; else print "nan"}' runs/_console/$1.log; }
itnow() { grep -a "Learning iteration" runs/_console/$1.log | tail -1 | sed 's/.*iteration \([0-9]*\)\/.*/\1/'; }
hstop() { local p=$(ps -u robotic_dog -o pid=,args= | grep -v grep | grep "source.train" | grep -- "--run_name $1 " | awk '{print $1}')
  [ -n "$p" ] && kill -INT $p; echo "$(date -Is) g18c: SIGINT $1 pid $p (own, ps -u checked): health check failed: $3" >> $PL; st "FAILED G18 $2 health" "$3; stopped"; }
waitit() { until [ "$(itnow $1)" -ge $2 ] 2>/dev/null || ! alive $1; do sleep 60; done; }
nanchk() { [ $(grep -a -c Traceback runs/_console/$1.log) -eq 0 ] && ! grep -a -i -q "nan\b" <(grep -a "Mean reward\|Mean episode length\|Mean action noise" runs/_console/$1.log); }
health_rjm() { local T=$1 K=$2; waitit $T 506
  local r1=$(hv $T 100 "Mean reward") r5=$(hv $T 500 "Mean reward")
  awk -v a=$r1 -v b=$r5 'BEGIN {exit !(a == a + 0 && b == b + 0 && b >= a + 10)}' || { hstop $T $K "it 500: reward(100) $r1, reward(500) $r5 (need >= +10)"; return 1; }
  st "HEALTH G18 $K 500" "ok: reward(100) $r1 -> reward(500) $r5"; waitit $T 1006
  local r10=$(hv $T 1000 "Mean reward") e10=$(hv $T 1000 "Mean episode length")
  awk -v b=$r5 -v c=$r10 -v e=$e10 'BEGIN {exit !(c == c + 0 && e == e + 0 && c >= b - 2 && e >= 463)}' || { hstop $T $K "it 1000: reward $r10 (500: $r5), episode length $e10 (need >= 463)"; return 1; }
  st "HEALTH G18 $K 1000" "ok: reward(1000) $r10, episode length(1000) $e10"; }
health_yu() { local T=$1 K=$2
  for c in 500:110.9 1000:128.0; do waitit $T $((${c%%:*} + 6))
    local e=$(hv $T ${c%%:*} "Mean episode length")
    nanchk $T || { hstop $T $K "it ${c%%:*}: Traceback or NaN"; return 1; }
    awk -v e=$e -v m=${c#*:} 'BEGIN {exit !(e == e + 0 && e >= m)}' || { hstop $T $K "it ${c%%:*}: episode length $e < half of old MMLc5k ($(echo ${c#*:}))"; return 1; }
    st "HEALTH G18 $K ${c%%:*}" "ok: no Traceback / NaN; episode length $e (>= ${c#*:})"; done; }
waitend() { sleep 90; while alive $1; do sleep 60; done; sleep 20; }
smoke() { local T=${1}_qsmoke E=$2 K=$3
  grep -q "SMOKE_DONE G18 $K " $QS && return 0
  launch $T 20 "$E"; waitend $T; local L=runs/_console/$T.log
  local it=$(grep -a "Iteration time" $L | tail -10 | grep -o "[0-9.]*s" | tr -d s | awk '{s+=$1; n++} END {if (n) printf "%.2f", s / n}')
  if [ $(grep -a -c Traceback $L) -ne 0 ] || ! grep -a -q "Learning iteration" $L; then st "FAILED G18 $K smoke" "$L"; return 1; fi
  st "SMOKE_DONE G18 $K " "20 it ok, ${it}s; $(grep -a -m3 '\[D1\]\|\[YU\]\|\[RJM\] GRAM_RJM_STAGE0' $L | tr '\n' ' ' | cut -c1-400)"; }
evlines() { local K=$1 ck=$2; { $PY $SC/p1b_jobs.py dev $K $ck; $PY $SC/p1b_jobs.py tc $K $ck; } | if [ "${MASK:-0}" = 1 ]; then sed "s/GRAM_LEGSHARE=1 //" | awk -F'|' 'BEGIN {OFS="|"} {$5 = "GRAM_FF_MASK_ACTION=1 " $5; print}'; else sed "s/GRAM_LEGSHARE=1 //"; fi; }   # plain net: no LEGSHARE in the eval env
run() { local T=$1 E=$2 K=$3 N=$4 H=$5; shift 5
  if alive $T; then st "ADOPTED G18 $K" "$T"; elif ! grep -q "RUNNING G18 $K " $QS; then launch $T $N "$E"; st "RUNNING G18 $K " "$T $N it from scratch seed 1"; fi
  local d=""; until d=$(ls -d $RUNS/*_$T 2>/dev/null | tail -1); [ -n "$d" ] || ! alive $T; do sleep 30; done   # 12-14: run dir appears after the process (g19a race)
  grep -q "HEALTH G18 $K 1000" $QS || $H $T $K || return 1
  for ck in "$@"; do
    grep -q "QUEUED G18 $K$ck " $QS && continue
    while [ ! -f $d/model_$ck.pt ] && alive $T; do sleep 60; done; sleep 20
    [ -f $d/model_$ck.pt ] || { st "FAILED G18 $K" "model_$ck.pt not written; tb $(grep -a -c Traceback runs/_console/$T.log)"; return 1; }
    reg $K$ck $T model_$ck.pt; evlines $K$ck model_$ck.pt > tmp/g18_ev_$K$ck.txt; evq tmp/g18_ev_$K$ck.txt
    st "QUEUED G18 $K$ck " "$T model_$ck.pt: $(wc -l < tmp/g18_ev_$K$ck.txt) eval lines"; done; }
if [ "$MODE0" = dry ]; then for E in "$E_RJM" "$E_YU"; do echo "== env"; ( export $E; env | grep "^GRAM_" | sort | tr "\n" " " ); echo; done
  echo "rjm args: $(ALG=domain_rand XA=--no_robust_use_latent_critic args 10000 | cut -c1-120) ... $(ALG=domain_rand XA=--no_robust_use_latent_critic args 10000 | tail -c 120)"
  echo "rjm eval line: $(MASK=1 evlines R18RJM5000 model_5000.pt | head -1 | cut -c1-160)"; exit 0; fi
( until grep -q "QUEUED G18 R18MML4999 " $QS && ! alive go2w_r18mml_s1; do sleep 120; done
  smoke go2w_r18yu_s1 "$E_YU" R18YU && run go2w_r18yu_s1 "$E_YU" R18YU 5000 health_yu 4999 ) &
( export ALG=domain_rand XA=--no_robust_use_latent_critic MASK=1
  until grep -q "G19B_END" $QS; do sleep 120; done
  smoke go2w_r18rjm_s1 "$E_RJM" R18RJM || exit 1
  until [ -f tmp/G18RJM_GO ]; do sleep 60; done
  run go2w_r18rjm_s1 "$E_RJM" R18RJM 10000 health_rjm 5000 9999 ) &
wait; st "G18C_END" "R18YU, R18RJM returned"
