#!/bin/bash
# 12-13 plan item 18 (coordinator 23:0x, narrowed): from scratch, new-base switches, all kdead, seed 1, plain net (mirror methods cannot use
# the legshare net: gram_on_policy_runner.py:192), GRAM_SAVE_EVERY=2500:
#   R18PH  = pphp_s1 switches + new base, 10000 it (files model_0/2500/5000/7500/9999; reads model_5000, model_9999)
#   R18MAS = MAS5k switches (MIRROR_LOSS 4.0, SYM_AUG, SYM_AUG_MLOSS) + new base, 64-combo sets -> kdead, 5000 it (files 0/2500/4999; read 4999)
#   R18MML = MML5k switches (MIRROR_LOSS 4.0) + new base, kdead, 5000 it, after R18MAS in its slot
# Starts after tmp/G18_GO (coordinator, after review) and TRAINED G19B. 20-it smoke + health checks at it 500 / 1000 per arm.
set -u
MODE0=$1
I=/data3/robotic_dog/lyy_ws/gram_innov; cd $I; SC=$I/scripts/cmap; RD=$I/results/ca; JF=$SC/ca_jobs_d1c.txt
QS=results/p0/QUEUE_STATUS.txt; PL=logs_console/PAUSED_FOR_USER.txt; ST=logs_console/sp_status.log; H=$RD/P1HOLD
RUNS=runs/unitree_go2w_custom; PY=/data3/robotic_dog/lyy_ws/gram_compatibility/envs/lyy_gram_smoke_py311/bin/python
NB="GRAM_DEP_TRAIN=1 GRAM_PASSIVE_RAND=0.2,0.5 GRAM_PASSIVE_CORNER=0.30 GRAM_NORM_RESUME_COUNT=1"
E_PH="GRAM_FAULT_FAMILY=1 GRAM_FF_MODE=kdead GRAM_HEAD_PEN=1 GRAM_SAVE_EVERY=2500 $NB"
E_MAS="GRAM_FAULT_FAMILY=1 GRAM_FF_MODE=kdead GRAM_HEAD_PEN=1 GRAM_MIRROR_LOSS=4.0 GRAM_SYM_AUG=1 GRAM_SYM_AUG_MLOSS=1 GRAM_SYM_RATIO_PROBE=50 GRAM_SAVE_EVERY=2500 $NB"
E_LS="GRAM_FAULT_FAMILY=1 GRAM_FF_MODE=kdead GRAM_HEAD_PEN=1 GRAM_LEGSHARE=1 GRAM_SAVE_EVERY=500 $NB"
E_MML="GRAM_FAULT_FAMILY=1 GRAM_FF_MODE=kdead GRAM_HEAD_PEN=1 GRAM_MIRROR_LOSS=4.0 GRAM_SAVE_EVERY=2500 $NB"
st() { echo "$(date -Is) $1 ${2:-} ${3:-}" >> $QS; }
ours() { D1_OURS_ONLY=1 bash $SC/d1_worker.sh $1 count /dev/null; }
alive() { ps -u robotic_dog -o args= | grep -v grep | grep -q -- "--run_name $1 "; }
cap() { ls tmp/G15_CAP2_* > /dev/null 2>&1 && echo 2 || echo 3; }
ntrain() { ps -u robotic_dog -o args= | grep -v grep | grep "source.train" | grep -v "timeout" | grep -c "run_name"; }
args() { sed "s/--max_iterations 10000/--max_iterations $1/" tmp/pp_args.txt; }   # from scratch: no --load_run
evq() { ( flock 8; grep -v -F -f <(cut -d"|" -f1 $JF | sed 's/$/|/') $1 > $1.new; [ -s $1.new ] && cat $1.new >> $JF ) 8>$JF.vrlock; }
# qev <key> <ckpt>: write the 14 eval lines (dev 9 + teacher combos 5) to tmp/g18_ev_<key>.txt and append the not-yet-present ones to $JF.
#  plain net: no LEGSHARE in the eval env; R18LS (legshare, KEEPLS=1) keeps it.
qev() { { $PY $SC/p1b_jobs.py dev $1 $2; $PY $SC/p1b_jobs.py tc $1 $2; } | if [ "${KEEPLS:-0}" = 1 ]; then cat; else sed "s/GRAM_LEGSHARE=1 //"; fi > tmp/g18_ev_$1.txt
  evq tmp/g18_ev_$1.txt; }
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
launch() {   # launch <tag> <its> <env>
  exec 7>tmp/s3_launch.lock; flock 7
  local T=$1 N=$2 E=$3; read G held <<< "$(handover $T)"
  [ -f $H ] || held=0; [ $held = 0 ] && { touch $H; held=1; }
  ( exec 9>$RD/.slot_gpu$G; flock 9
    ( exec 9>&- 7>&-; export $E; bash scripts/run_wfam.sh $G $T 8 $(args $N) >> $ST )
    for i in $(seq 1 60); do alive $T && break; sleep 5; done
    echo "$(date -Is) g18 started $T $N it seed 1 GPU$G from scratch (env: $E); ours on GPU$G now $(ours $G); our trainings $(ntrain)" >> $PL )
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
  [ -n "$p" ] && kill -INT $p; echo "$(date -Is) g18: SIGINT $1 pid $p (own, ps -u checked): health check failed: $3" >> $PL; st "FAILED G18 $2 health" "$3; stopped"; }
waitend() { sleep 90; while alive $1; do sleep 60; done; sleep 20; }
# dryq: check qev on a copy of the jobs file (real file untouched): key DRYQ_R18LS5000, KEEPLS=1, expects 14 new lines with LEGSHARE.
if [ "$MODE0" = dryq ]; then JF=tmp/g18b_dryq_jobs.txt; cp $SC/ca_jobs_d1c.txt $JF; n0=$(grep -c . $JF)
  KEEPLS=1 qev DRYQ_R18LS5000 model_5000.pt; n1=$(grep -c . $JF); nl=$(grep "^[^|]*DRYQ_R18LS5000" $JF | grep -c "GRAM_LEGSHARE=1")
  KEEPLS=1 qev DRYQ_R18LS5000 model_5000.pt; n2=$(grep -c . $JF)
  qev DRYQ_R18PH5000 model_5000.pt; np=$(grep "^[^|]*DRYQ_R18PH5000" $JF | grep -c "GRAM_LEGSHARE=1"); n3=$(grep -c . $JF)
  echo "dryq: before $n0, after qev $n1 (+$((n1 - n0)), LEGSHARE in $nl), repeat $n2 (+$((n2 - n1))), plain key +$((n3 - n2)) (LEGSHARE in $np)"
  [ $((n1 - n0)) = 14 ] && [ $nl = 14 ] && [ $n2 = $n1 ] && [ $((n3 - n2)) = 14 ] && [ $np = 0 ] && echo "DRYQ PASS" || echo "DRYQ FAIL"
  rm -f $JF $JF.vrlock tmp/g18_ev_DRYQ_*; exit 0; fi
if [ "$MODE0" = dry ]; then for E in "$E_PH" "$E_MAS" "$E_LS" "$E_MML"; do echo "== env"; ( export $E; env | grep "^GRAM_" | sort | tr "\n" " " ); echo; done; echo "args: $(args 10000 | cut -c1-200)"; exit 0; fi
until [ -f tmp/G18_GO ]; do sleep 60; done
until grep -q "TRAINED G19B" $QS; do sleep 60; done
smoke() { local T=${1}_qsmoke E=$2 K=$3
  grep -q "SMOKE_DONE G18 $K " $QS && return 0
  launch $T 20 "$E"; waitend $T; local L=runs/_console/$T.log
  local it=$(grep -a "Iteration time" $L | tail -10 | grep -o "[0-9.]*s" | tr -d s | awk '{s+=$1; n++} END {if (n) printf "%.2f", s / n}')
  if [ $(grep -a -c Traceback $L) -ne 0 ] || ! grep -a -q "Learning iteration" $L; then st "FAILED G18 $K smoke" "$L"; return 1; fi
  rm -rf $RUNS/*_$T; st "SMOKE_DONE G18 $K " "20 it ok, mean of last 10 iteration times ${it}s; $(grep -a -m2 '\[PLR\]\|\[DEP' $L | tr '\n' ' ' | cut -c1-300)"; }
run() { local T=$1 E=$2 K=$3 N=$5   # $4 = episode-length floor at it 1000, $5 = its, $6.. = read checkpoints
  smoke $T "$E" $K || return 1
  if alive $T; then st "ADOPTED G18 $K" "$T"; elif ! grep -q "RUNNING G18 $K " $QS; then launch $T $N "$E"; st "RUNNING G18 $K " "$T $N it from scratch seed 1"; fi
  local d=""; until d=$(ls -d $RUNS/*_$T 2>/dev/null | tail -1); [ -n "$d" ] || ! alive $T; do sleep 30; done   # 12-14: run dir appears after the process (g19a race)
  grep -q "HEALTH G18 $K 1000" $QS || health $T $K $4 || return 1
  shift 5; for ck in "$@"; do
    grep -q "QUEUED G18 $K$ck " $QS && continue
    while [ ! -f $d/model_$ck.pt ] && alive $T; do sleep 60; done; sleep 20
    [ -f $d/model_$ck.pt ] || { st "FAILED G18 $K" "model_$ck.pt not written; tb $(grep -a -c Traceback runs/_console/$T.log)"; return 1; }
    reg $K$ck $T model_$ck.pt; qev $K$ck model_$ck.pt   # 12-14 05:0x: the evq call used to sit in the trailing comment (never queued)
    st "QUEUED G18 $K$ck " "$T model_$ck.pt: $(wc -l < tmp/g18_ev_$K$ck.txt) eval lines"; done; }
# 12-13 23:5x coordinator (item 23): R18MAS / R18MML held until tmp/G18LIT_GO (literature from-scratch arms except R18PH on hold).
# 12-13 23:4x coordinator (plan item 22): R18PH and R18LS start together in the two 19-B slots; R18LS = 14500 it (clean base, same total as
# BBASEX), SAVE_EVERY 500, reads model_5000 / 10000 / 13000 / 14499 (final), LEGSHARE kept in its eval lines. R18MAS moves to the 19-A slot.
# 12-13 23:5x coordinator: R18PH (no CLIP_FIX) held until tmp/G18PH_GO; R18LS (no CLIP_FIX) starts alone after TRAINED G19B.
( until [ -f tmp/G18PH_GO ]; do sleep 120; done; run go2w_r18ph_s1 "$E_PH" R18PH 445 10000 5000 9999 ) &
( KEEPLS=1 run go2w_r18ls_s1 "$E_LS" R18LS 450 14500 5000 10000 13000 14499 ) &
( until [ -f tmp/G18LIT_GO ] && grep -q "RUNNING G19A" $QS && ! alive go2w_p19a; do sleep 120; done; run go2w_r18mas_s1 "$E_MAS" R18MAS 366 5000 4999 ) &
# 12-13 23:1x coordinator: R18LS (legshare from scratch; checklist in §7.70) takes the slot after R18MAS; R18MML the slot of R18PH when it ends (the 19-A slot stays with 12-A)
sleep 600; ( until [ -f tmp/G18LIT_GO ] && grep -q "RUNNING G18 R18PH \|FAILED G18 R18PH" $QS && ! alive go2w_r18ph_s1; do sleep 120; done; run go2w_r18mml_s1 "$E_MML" R18MML 331 5000 4999 ) &
wait; st "G18_END" "R18PH, R18MAS, R18LS, R18MML returned"
