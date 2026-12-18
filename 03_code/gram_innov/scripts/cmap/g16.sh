#!/bin/bash
# 12-13 plan item 16-A (relay teachers k2 -> k3; master_plan_v3 item 16 + 第一轮审稿后的修订; coordinator 22:0x "可启动").
#  1. after "JUDGED G15A all": draw the 8 children (g16.py list -> results/p0/g16_list.*; QUEUED G16 line; written before any training)
#  2. wait until the N90 20 % pair is up (RUNNING/ADOPTED G15 N90M20 and N90C20) -> third training slot (cap 3, ours/GPU <= 2)
#  3. 20-it smoke of the first relay arm; then per child: relay 300 it (from the parent teacher checkpoint), base 300 it (from BBASEX
#     14497); then base continued 700 it for the first 2 children. SPE + GRAM_FF_SETS=<child side> + GRAM_SAVE_EVERY=50, seed 1.
#     After each arm: check the expected checkpoint files exist, register, queue its eval lines (+ zero / control lines once per child).
#  4. (12-13 23:xx) 12-A moved before 16-A (g19b.sh); 16-A waits for tmp/G16_GO.
set -u
I=/data3/robotic_dog/lyy_ws/gram_innov; cd $I; SC=$I/scripts/cmap; RD=$I/results/ca; JF=$SC/ca_jobs_d1c.txt
QS=results/p0/QUEUE_STATUS.txt; PL=logs_console/PAUSED_FOR_USER.txt; ST=logs_console/sp_status.log; H=$RD/P1HOLD
RUNS=runs/unitree_go2w_custom; BX=2026-12-12_02-01-13_go2w_bbasex_s1
PY=/data3/robotic_dog/lyy_ws/gram_compatibility/envs/lyy_gram_smoke_py311/bin/python
SPE="GRAM_DEP_TRAIN=1 GRAM_FAULT_FAMILY=1 GRAM_FF_MODE=sets GRAM_HEAD_PEN=1 GRAM_LEGSHARE=1 GRAM_NORM_RESUME_COUNT=1 GRAM_PASSIVE_CORNER=0.30 GRAM_PASSIVE_RAND=0.2,0.5"
st() { echo "$(date -Is) $1 ${2:-} ${3:-}" >> $QS; }
ours() { D1_OURS_ONLY=1 bash $SC/d1_worker.sh $1 count /dev/null; }
alive() { ps -u robotic_dog -o args= | grep -v grep | grep -q -- "--run_name $1 "; }
cap() { ls tmp/G15_CAP2_* > /dev/null 2>&1 && echo 2 || echo 3; }
ntrain() { ps -u robotic_dog -o args= | grep -v grep | grep "source.train" | grep -v "timeout" | grep -c "run_name"; }
args() { sed "s/--max_iterations 10000/--max_iterations $1/" tmp/pp_args.txt | sed "s/$/ --load_run $2 --checkpoint $3/"; }
evq() { ( flock 8; grep -v -F -f <(cut -d"|" -f1 $JF | sed 's/$/|/') $1 > $1.new; [ -s $1.new ] && cat $1.new >> $JF ) 8>$JF.vrlock; }   # jf_prio.sh sorts them
reg() { grep -q "^$1|" $SC/cm_models.txt || echo "$1|$2|contextual_rl|full|$3" >> $SC/cm_models.txt; }
gpu_slot() { for g in 0 1; do [ $(ours $g) -lt 2 ] && { echo $g; return; }; done; }
handover() {   # as g15.sh (14:47 hard rule): P1HOLD only while a training slot is allowed and we wait for a GPU slot, <= 5 min, then cool-down
  local W=$1 G="" held=0 t0=0 cool=0
  while true; do
    if [ $(ntrain) -lt $(cap) ]; then
      G=$(gpu_slot); [ -n "$G" ] && break
      local now=$(date +%s)
      if [ $held = 1 ] && [ $((now - t0)) -ge 300 ]; then rm -f $H; held=0; cool=$now; echo "$(date -Is) g16: P1HOLD released after 5 min without a free GPU slot ($W)" >> $PL
      elif [ $held = 0 ] && [ $((now - cool)) -ge 300 ] && [ ! -f $H ]; then touch $H; held=1; t0=$now; echo "$(date -Is) g16: P1HOLD set (training slot allowed, waiting <= 5 min for a GPU slot for $W)" >> $PL; fi
    elif [ $held = 1 ]; then rm -f $H; held=0; echo "$(date -Is) g16: P1HOLD removed (trainings at cap; $W waits)" >> $PL; fi
    sleep 20; done
  echo "$G $held"; }
launch() {   # launch <tag> <its> <load_run> <ckpt> <env>
  exec 7>tmp/s3_launch.lock; flock 7
  local T=$1 N=$2 LR=$3 LC=$4 E=$5; read G held <<< "$(handover $T)"
  [ -f $H ] || held=0; [ $held = 0 ] && { touch $H; held=1; }
  ( exec 9>$RD/.slot_gpu$G; flock 9
    ( exec 9>&- 7>&-; export $E; bash scripts/run_wfam.sh $G $T 8 $(args $N $LR $LC) >> $ST )
    for i in $(seq 1 60); do alive $T && break; sleep 5; done
    echo "$(date -Is) g16 started $T $N it seed 1 GPU$G $LR/$LC (env: $E); ours on GPU$G now $(ours $G); our trainings $(ntrain)" >> $PL )
  rm -f $H; flock -u 7; exec 7>&-; return 0; }
waitend() { sleep 90; while alive $1; do sleep 60; done; sleep 20; }
rdir() { basename $(ls -d $RUNS/*_$1 | tail -1); }
have() { local d=$(ls -d $RUNS/*_$1 | tail -1); shift; for c in "$@"; do [ -f $d/$c ] || { echo "missing $c"; return 1; }; done; return 0; }
arm() {   # arm <tag> <its> <load_run> <ckpt> <env> <key> <expected ckpt files...>
  local T=$1 N=$2 LR=$3 LC=$4 E=$5 K=$6; shift 6
  grep -q "DONE G16 $K \|FAILED G16 $K " $QS && return 0
  if alive $T; then st "ADOPTED G16 $K" "$T"; else launch $T $N $LR $LC "$E"; st "RUNNING G16 $K" "$T $N it from $LR/$LC"; fi
  waitend $T
  local tb=$(grep -a -c Traceback runs/_console/$T.log) m; m=$(have $T "$@") || { st "FAILED G16 $K" "$T: $m (tb $tb)"; return 1; }
  [ $tb -ne 0 ] && { st "FAILED G16 $K" "$T: Traceback"; return 1; }
  st "DONE G16 $K" "$T; checkpoints $* present"; return 0; }
# ---- 1. draw
until grep -q "JUDGED G15A all" $QS; do sleep 60; done
[ -f results/p0/g16_list.json ] || $PY $SC/g16.py list > /dev/null || { st "BLOCKED G16" "draw failed"; exit 1; }
st "QUEUED G16 list" "$(tr '\n' ' ' < results/p0/g16_list.txt | cut -c1-900)"
# ---- 2. gate: N90 20 % pair up
until [ -f tmp/G16_GO ]; do sleep 60; done   # 12-13 23:xx coordinator: 16-A after 19-B and 12-A (g19b.sh touches tmp/G16_GO)
until { grep -q "RUNNING G15 N90M20\|ADOPTED G15 N90M20\|FAILED G15 N90M20" $QS; } && { grep -q "RUNNING G15 N90C20\|ADOPTED G15 N90C20\|FAILED G15 N90C20" $QS; }; do sleep 60; done
mapfile -t CH < <($PY -c "
import json
for x in json.load(open('results/p0/g16_list.json'))['children']: print(x['side'], x['parent_tag'], x['parent_ck'])")
# ---- 3. smoke (first relay arm, 20 it), then the arms
read c0 pt0 pk0 <<< "${CH[0]}"
if ! grep -q "SMOKE_DONE G16" $QS; then
  T=go2w_16r_${c0//+/p}_qsmoke; launch $T 20 $(rdir $pt0) $pk0 "$SPE GRAM_FF_SETS=$c0 GRAM_SAVE_EVERY=50"; waitend $T
  it=$(grep -a "Iteration time" runs/_console/$T.log | tail -10 | grep -o "[0-9.]*s" | tr -d s | awk '{s+=$1; n++} END {if (n) printf "%.2f", s / n}')
  if [ $(grep -a -c Traceback runs/_console/$T.log) -ne 0 ] || ! grep -a -q "Learning iteration" runs/_console/$T.log; then st "FAILED G16 smoke" "runs/_console/$T.log"; exit 1; fi
  rm -rf $RUNS/*_$T; st "SMOKE_DONE G16" "$T: 20 it ok, mean of last 10 iteration times ${it}s"; fi
i=0
for x in "${CH[@]}"; do
  read c pt pk <<< "$x"; p=${c//+/p}; n0=${pk#model_}; n0=${n0%.pt}
  $PY $SC/g16.py lines $p zero > tmp/g16_ev_${p}_0.txt; $PY $SC/g16.py lines $p ctrl >> tmp/g16_ev_${p}_0.txt; evq tmp/g16_ev_${p}_0.txt
  E="$SPE GRAM_FF_SETS=$c GRAM_SAVE_EVERY=50"
  if arm go2w_16r_$p 300 $(rdir $pt) $pk "$E" R16$p model_$((n0 + 104)).pt model_$((n0 + 204)).pt model_$((n0 + 299)).pt; then
    T=go2w_16r_$p; for s in A:104 B:204 C:299; do reg R16$p${s%%:*} $T model_$((n0 + ${s#*:})).pt; done
    $PY $SC/g16.py lines $p relay > tmp/g16_ev_${p}_r.txt; evq tmp/g16_ev_${p}_r.txt; fi
  if arm go2w_16b_$p 300 $BX model_14497.pt "$E" B16$p model_14600.pt model_14700.pt model_14796.pt; then
    T=go2w_16b_$p; reg B16${p}A $T model_14600.pt; reg B16${p}B $T model_14700.pt; reg B16${p}C $T model_14796.pt
    $PY $SC/g16.py lines $p base > tmp/g16_ev_${p}_b.txt; evq tmp/g16_ev_${p}_b.txt; fi
  i=$((i + 1)); done
for x in "${CH[@]:0:2}"; do
  read c pt pk <<< "$x"; p=${c//+/p}
  if arm go2w_16bx_$p 700 $(rdir go2w_16b_$p) model_14796.pt "$SPE GRAM_FF_SETS=$c GRAM_SAVE_EVERY=50" B16${p}X model_15495.pt; then
    reg B16${p}X go2w_16bx_$p model_15495.pt; $PY $SC/g16.py lines $p basex > tmp/g16_ev_${p}_x.txt; evq tmp/g16_ev_${p}_x.txt; fi; done
st "TRAINED G16" "all 16-A arms returned"
# ---- 4. (removed 12-13 23:xx: 12-A is released by g19b.sh before 16-A)
st "G16_END" "16-A done"
