#!/bin/bash
# 12-14 06:1x coordinator (plan item 25, reviewed): 检验一 third arm T1R = go2w_p1v03 switches item by item (A3-d + GRAM_TEACH_RHO=0.3,
# SAVE_EVERY 100 as p1v03) + GRAM_CLIP_FIX=1 GRAM_GRADNORM_LOG=1; from BBASEX model_14497, 1500 it, seed 1, launched via run_wfam.sh with
# timeout 48 (console log must show "timeout: 48h"). Starts after tmp/G23T1R_GO in the first free training slot (handover as g18e).
# Smoke must show [CLIPFIX], [GRADNORM] update 0 clip_fix True and [VRHO] GRAM_TEACH_RHO=0.3. Health as T1C / T1U (health_c vs go2w_p1v03).
# Evals as T1U: dev 9 + teacher combos 5, LEGSHARE kept (key T1R, model_15996). Functions copied from g18e.sh (md5 8c872a9c...).
# Modes: dry (env, env diff vs the go2w_p1v03 console env, args) | run
set -u
MODE0=$1
I=/data3/robotic_dog/lyy_ws/gram_innov; cd $I; SC=$I/scripts/cmap; RD=$I/results/ca; JF=$SC/ca_jobs_d1c.txt
QS=results/p0/QUEUE_STATUS.txt; PL=logs_console/PAUSED_FOR_USER.txt; ST=logs_console/sp_status.log; H=$RD/P1HOLD
RUNS=runs/unitree_go2w_custom; PY=/data3/robotic_dog/lyy_ws/gram_compatibility/envs/lyy_gram_smoke_py311/bin/python
BX=2026-12-12_02-01-13_go2w_bbasex_s1
CF="GRAM_CLIP_FIX=1 GRAM_GRADNORM_LOG=1"
NB="GRAM_DEP_TRAIN=1 GRAM_PASSIVE_RAND=0.2,0.5 GRAM_PASSIVE_CORNER=0.30 GRAM_NORM_RESUME_COUNT=1"
E_LSC="GRAM_FAULT_FAMILY=1 GRAM_FF_MODE=kdead GRAM_HEAD_PEN=1 GRAM_LEGSHARE=1 GRAM_SAVE_EVERY=500 $NB $CF"
E_PHC="GRAM_FAULT_FAMILY=1 GRAM_FF_MODE=kdead GRAM_HEAD_PEN=1 GRAM_SAVE_EVERY=2500 $NB $CF"
# = g19a.sh E (go2w_p1c_s1 switches + SAVE_EVERY 500) and g19b.sh E (go2w_p1a3d_s1 switches), + the two switches
E_T1C="GRAM_FAULT_FAMILY=1 GRAM_HEAD_PEN=1 GRAM_LEGSHARE=1 GRAM_NORM_RESUME_COUNT=1 GRAM_DEP_TRAIN=1 GRAM_PASSIVE_RAND=0.2,0.5 GRAM_PASSIVE_CORNER=0.30 GRAM_FF_MODE=kdead GRAM_TEACH_SETS=8+12;4+8;3+4+6+11;1+6+13;4+8+11 GRAM_TEACH_UPW=0.20 GRAM_SAVE_EVERY=500 $CF"
E_T1U="GRAM_FAULT_FAMILY=1 GRAM_HEAD_PEN=1 GRAM_LEGSHARE=1 GRAM_NORM_RESUME_COUNT=1 GRAM_DEP_TRAIN=1 GRAM_PASSIVE_RAND=0.2,0.5 GRAM_PASSIVE_CORNER=0.30 GRAM_FF_MODE=kdead GRAM_TEACH_SETS=8+12;4+8;3+4+6+11;1+6+13;4+8+11 GRAM_TEACH_UPW=0.20 GRAM_TEACH=$I/tmp/teach_p1 GRAM_TEACH_BETA=1.0 GRAM_SAVE_EVERY=500 GRAM_TEACH_PERT=1 $CF"
st() { echo "$(date -Is) $1 ${2:-} ${3:-}" >> $QS; }
ours() { D1_OURS_ONLY=1 bash $SC/d1_worker.sh $1 count /dev/null; }
alive() { ps -u robotic_dog -o args= | grep -v grep | grep -q -- "--run_name $1 "; }
cap() { ls tmp/G15_CAP2_* > /dev/null 2>&1 && echo 2 || echo 3; }
ntrain() { ps -u robotic_dog -o args= | grep -v grep | grep "source.train" | grep -v "timeout" | grep -c "run_name"; }
args() { if [ "${CONT:-0}" = 1 ]; then sed "s/--max_iterations 10000/--max_iterations $1/" tmp/pp_args.txt | sed "s/$/ --load_run $BX --checkpoint model_14497.pt/"; else sed "s/--max_iterations 10000/--max_iterations $1/" tmp/pp_args.txt; fi; }
evq() { ( flock 8; grep -v -F -f <(cut -d"|" -f1 $JF | sed 's/$/|/') $1 > $1.new; [ -s $1.new ] && cat $1.new >> $JF ) 8>$JF.vrlock; }
reg() { grep -q "^$1|" $SC/cm_models.txt || echo "$1|$2|contextual_rl|full|$3" >> $SC/cm_models.txt; }
gpu_slot() { for g in 0 1; do [ $(ours $g) -lt 2 ] && { echo $g; return; }; done; }
handover() {   # as g15.sh (14:47 hard rule): P1HOLD only while a training slot is allowed and we wait for a GPU slot, <= 5 min, then cool-down
  local W=$1 G="" held=0 t0=0 cool=0
  while true; do
    if [ $(ntrain) -lt $(cap) ]; then
      G=$(gpu_slot); [ -n "$G" ] && break
      local now=$(date +%s)
      if [ $held = 1 ] && [ $((now - t0)) -ge 300 ]; then rm -f $H; held=0; cool=$now; echo "$(date -Is) g18: P1HOLD released after 5 min without a free GPU slot ($W)" >> $PL
      elif [ $held = 0 ] && [ $((now - cool)) -ge 300 ] && [ ! -f $H ]; then touch $H; held=1; t0=$now; echo "$(date -Is) g18: P1HOLD set (training slot allowed, waiting <= 5 min for a GPU slot for $W)" >> $PL; fi
    elif [ $held = 1 ]; then rm -f $H; held=0; echo "$(date -Is) g18: P1HOLD removed (trainings at cap; $W waits)" >> $PL; fi
    sleep 20; done
  echo "$G $held"; }
launch() {   # launch <tag> <its> <env>   (CONT=1: continuation from BBASEX model_14497)
  exec 7>tmp/s3_launch.lock; flock 7
  local T=$1 N=$2 E=$3; read G held <<< "$(handover $T)"
  [ -f $H ] || held=0; [ $held = 0 ] && { touch $H; held=1; }
  ( exec 9>$RD/.slot_gpu$G; flock 9
    ( exec 9>&- 7>&-; export $E; bash scripts/run_wfam.sh $G $T 48 $(args $N) >> $ST )
    for i in $(seq 1 60); do alive $T && break; sleep 5; done
    echo "$(date -Is) g23t1r started $T $N it seed 1 GPU$G $([ "${CONT:-0}" = 1 ] && echo "from $BX/model_14497.pt" || echo "from scratch") (env: $E); ours on GPU$G now $(ours $G); our trainings $(ntrain)" >> $PL )
  rm -f $H; flock -u 7; exec 7>&-; return 0; }
# health check (coordinator 22:5x): mean over iterations [c-5, c+5] of "Mean reward" / "Mean episode length" in the console log.
#  at 500: reward(500) >= reward(100) + 10 (old pphpshare_s1 -26.3 -> +0.9, PLR100 -30.4 -> -1.7); at 1000: reward(1000) >= reward(500) - 2
#  and episode length(1000) >= half of the old run's (pphpshare_s1 899.8 -> 450; PLR100 403.3 -> 200); NaN / missing -> fail. Fail -> SIGINT our
#  own training (pid checked with ps -u), FAILED line, PAUSED log.
hv() { awk -v c=$2 -v k="$3" '/Learning iteration/ {split($0, a, "iteration "); split(a[2], b, "/"); it = b[1] + 0}
  index($0, k) && it >= c - 5 && it <= c + 5 {split($0, x, ": "); s += x[2]; n++} END {if (n) printf "%.2f", s / n; else print "nan"}' runs/_console/$1.log; }
itnow() { grep -a "Learning iteration" runs/_console/$1.log | tail -1 | sed 's/.*iteration \([0-9]*\)\/.*/\1/'; }
health() { local T=$1 K=$2 EL=$3
  until [ "$(itnow $T)" -ge 506 ] 2>/dev/null || ! alive $T; do sleep 60; done
  local r1=$(hv $T 100 "Mean reward") r5=$(hv $T 500 "Mean reward")
  if ! awk -v a=$r1 -v b=$r5 'BEGIN {exit !(a == a + 0 && b == b + 0 && b >= a + 10)}'; then hstop $T $K "it 500: reward(100) $r1, reward(500) $r5 (need >= +10)"; return 1; fi
  st "HEALTH G18 $K 500" "ok: reward(100) $r1 -> reward(500) $r5"
  until [ "$(itnow $T)" -ge 1006 ] 2>/dev/null || ! alive $T; do sleep 60; done
  local r10=$(hv $T 1000 "Mean reward") e10=$(hv $T 1000 "Mean episode length")
  if ! awk -v b=$r5 -v c=$r10 -v e=$e10 -v m=$EL 'BEGIN {exit !(c == c + 0 && e == e + 0 && c >= b - 2 && e >= m)}'; then hstop $T $K "it 1000: reward $r10 (500: $r5, need >= -2), episode length $e10 (need >= $EL)"; return 1; fi
  st "HEALTH G18 $K 1000" "ok: reward(1000) $r10, episode length(1000) $e10 (>= $EL)"; }
hstop() { local p=$(ps -u robotic_dog -o pid=,args= | grep -v grep | grep "source.train" | grep -- "--run_name $1 " | awk '{print $1}')
  [ -n "$p" ] && kill -INT $p; echo "$(date -Is) g23t1r: SIGINT $1 pid $p (own, ps -u checked): health check failed: $3" >> $PL; st "FAILED G23 $2 health" "$3; stopped"; }
waitend() { sleep 90; while alive $1; do sleep 60; done; sleep 20; }
# continuation health (检验一): no NaN in reward / episode-length lines; episode length at start+500 >= half of the original run's at the same it
health_c() { local T=$1 K=$2 REF=$3
  until [ "$(itnow $T)" -ge 15003 ] 2>/dev/null || ! alive $T; do sleep 60; done
  local e=$(hv $T 14997 "Mean episode length") r=$(hv $REF 14997 "Mean episode length") nn=$(grep -a "Mean reward\|Mean episode length" runs/_console/$T.log | grep -ci nan)
  if ! awk -v e=$e -v r=$r -v n=$nn 'BEGIN {exit !(e == e + 0 && r == r + 0 && n == 0 && e >= r / 2)}'; then hstop $T $K "it 14997: episode length $e vs $REF $r (need >= half), nan lines $nn"; return 1; fi
  st "HEALTH G23 $K 500" "ok: episode length(14997) $e (orig $REF $r), nan lines 0"; }
dirof() { local d=""; until d=$(ls -d $RUNS/*_$1 2>/dev/null | tail -1); [ -n "$d" ] || ! alive $1; do sleep 30; done; echo $d; }
qlines() {   # qlines <key> <tag> <ckpt> <dev|devtc> <keepls 0/1>
  reg $1 $2 $3
  { $PY $SC/p1b_jobs.py dev $1 $3; [ $4 = devtc ] && $PY $SC/p1b_jobs.py tc $1 $3; } | if [ $5 = 1 ]; then cat; else sed "s/GRAM_LEGSHARE=1 //"; fi > tmp/g23_ev_$1.txt
  evq tmp/g23_ev_$1.txt; st "QUEUED G23 $1 " "$2 $3: $(wc -l < tmp/g23_ev_$1.txt) eval lines ($4)"; }
waitck() { local d=$(dirof $1); while [ ! -f $d/$2 ] && alive $1; do sleep 60; done; sleep 20; [ -f $d/$2 ]; }
smoke() { local T=${1}_qsmoke E=$2 K=$3
  grep -q "SMOKE_DONE G23 $K " $QS && return 0
  launch $T 20 "$E"; waitend $T; local L=runs/_console/$T.log
  local it=$(grep -a "Iteration time" $L | tail -10 | grep -o "[0-9.]*s" | tr -d s | awk '{s+=$1; n++} END {if (n) printf "%.2f", s / n}')
  if [ $(grep -a -c Traceback $L) -ne 0 ] || ! grep -a -q "Learning iteration" $L; then st "FAILED G23 $K smoke" "$L"; return 1; fi
  if ! grep -a -q "\[CLIPFIX\] GRAM_CLIP_FIX=1: every minibatch, each group clipped separately to max norm 1 " $L || ! grep -a -q "\[GRADNORM\] update 0 .*clip_fix True" $L; then
    st "FAILED G23 $K smoke" "no [CLIPFIX] / [GRADNORM] line in $L"; return 1; fi
  rm -rf $RUNS/*_$T; st "SMOKE_DONE G23 $K " "20 it ok, mean of last 10 iteration times ${it}s; $(grep -a -m1 '\[CLIPFIX\]' $L | cut -c1-200); $(grep -a -m1 '\[GRADNORM\]' $L | cut -c1-260)"; }
start() { local T=$1 E=$2 K=$3 N=$4
  smoke $T "$E" $K || return 1
  if alive $T; then st "ADOPTED G23 $K" "$T"; elif ! grep -q "RUNNING G23 $K " $QS; then launch $T $N "$E"; st "RUNNING G23 $K " "$T $N it seed 1 $([ "${CONT:-0}" = 1 ] && echo "from $BX/model_14497.pt" || echo "from scratch")"; fi; }

E_T1R="GRAM_FAULT_FAMILY=1 GRAM_HEAD_PEN=1 GRAM_LEGSHARE=1 GRAM_NORM_RESUME_COUNT=1 GRAM_DEP_TRAIN=1 GRAM_PASSIVE_RAND=0.2,0.5 GRAM_PASSIVE_CORNER=0.30 GRAM_FF_MODE=kdead GRAM_TEACH_SETS=8+12;4+8;3+4+6+11;1+6+13;4+8+11 GRAM_TEACH_UPW=0.20 GRAM_TEACH=$I/tmp/teach_p1 GRAM_TEACH_BETA=1.0 GRAM_SAVE_EVERY=100 GRAM_TEACH_PERT=1 GRAM_TEACH_RHO=0.3 $CF"
envof() { ( export $1; env | grep "^GRAM_" | sort ); }
if [ "$MODE0" = dry ]; then echo "== T1R env"; envof "$E_T1R"
  echo "== diff: go2w_p1v03 console env (<) vs T1R (>)"; diff <(sed -n 1,60p runs/_console/go2w_p1v03.log | grep -a "^GRAM_" | sort) <(envof "$E_T1R")
  echo "== args (CONT=1, 1500)"; CONT=1 args 1500 | tr " " "\n" > tmp/g23_args_t1r.txt
  grep -a -m1 "^cmd:" runs/_console/go2w_p1v03.log | sed "s/^cmd: //; s/.* -m source.train --run_name [^ ]* --logger tensorboard --device cuda:0 --headless //; s/ --kit_args.*//" | tr " " "\n" > tmp/g23_args_p1v03.txt
  echo "== diff: go2w_p1v03 cmd args (<) vs T1R args (>)"; diff tmp/g23_args_p1v03.txt tmp/g23_args_t1r.txt && echo "(identical)"; rm -f tmp/g23_args_*.txt; exit 0; fi
until [ -f tmp/G23T1R_GO ]; do sleep 60; done
smokev() { grep -q "SMOKE_DONE G23 T1R " $QS && return 0; CONT=1 smoke go2w_t1r_s1 "$E_T1R" T1R || return 1
  grep -a -q "\[VRHO\] GRAM_TEACH_RHO=0.3" runs/_console/go2w_t1r_s1_qsmoke.log || { st "FAILED G23 T1R smoke" "no [VRHO] rho 0.3 line"; return 1; }; }
( T=go2w_t1r_s1; K=T1R
  smokev || exit 1
  CONT=1 start $T "$E_T1R" $K 1500 || exit 1
  grep -a -q "^timeout: 48h" runs/_console/$T.log && st "TIMEOUT G23 T1R" "48h (console log)" || st "WARN G23 T1R" "no 'timeout: 48h' line in runs/_console/$T.log"
  grep -q "HEALTH G23 $K 500" $QS || health_c $T $K go2w_p1v03 || exit 1
  grep -q "QUEUED G23 $K " $QS || { waitck $T model_15996.pt || { st "FAILED G23 $K" "model_15996.pt not written"; exit 1; }; qlines $K $T model_15996.pt devtc 1; }
  waitend $T; st "TRAINED G23 T1R" "" ) &
wait; st "G23T1R_END" ""
