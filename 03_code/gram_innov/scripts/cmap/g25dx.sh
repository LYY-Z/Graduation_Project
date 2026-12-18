#!/bin/bash
# 12-14 定心实验 (master_plan_v3 item 21 (b); §7.71 + reviewer items 5-8; option 甲 = the old 5 combinations).
# Revision 12-14 (user plan item 27 / coordinator item 7; backup .bak_20261214lscx): base B = R18LSCX model_23499 (R18LSC continued to
# 23500 it, §7.75); every arm (teachers, DXC, DXM, DXM1, DXU) runs with GRAM_RESUME_LR=1; extra arm DXU (no upper bound = go2w_p1a3d_s1 /
# T1U switches + CF + RESUME_LR, same qualified teachers tmp/teach_dx). All iteration numbers below are B + offsets: 1500 it -> model_24998,
# points 24000 / 24500 / 24998. Phase T starts only after "TRAINED G26 R18LSCX" (continuation finished) and its 14 eval lines are queued.
# Phase T (after tmp/G25DX_GO and after TRAINED G26 R18LSCX):
#   5 teachers DXT_<k> = go2w_p1s<k>_s1 switches item by item (FF_MODE sets, FF_SETS = own combination, legshare, new conditions) + CLIP_FIX
#   + GRADNORM_LOG + RESUME_LR, from B, 1500 it (model_24998), seed 1; then the control arm DXC (= go2w_p1c_s1 switches + CF, SAVE_EVERY 100).
#   Each teacher's qualification lines Q3W_<k>_DXT_<k> and the base's Q3W_<k>_R18LSCX23499 (p1b_jobs.py qual: seeds 13 / 3).
# Phase Q: when all 10 Q3W lines are done: g25_read.py -> results/p0/g25_read.txt / .json; qualified teachers -> tmp/teach_dx/teachers.txt;
#   status DXQUAL with the criterion. Fewer than 3 qualified -> FAILED DXQUAL, no method arm.
# Phase M (after tmp/G25DXM_GO: coordinator, after the recomputed criterion is in the main record): DXM (= go2w_p1v03 switches + CF,
#   teachers tmp/teach_dx, rho 0.3) then DXM1 (same, rho 0.1) then DXU (no upper bound). Evals: DXM / DXC / DXM1 / DXU at model_24000 /
#   24500 / 24998 (dev 9 + tc 5 lines).
# Revision 12-14 14:4x (reviewer re-review item 3): DXC is the equal-compute control too: one run of 9000 it (23499..32498) with
#   GRAM_SAVE_AT=24998,26498,27998,29498,30998 (+ SAVE_EVERY 100; final 32498). model_24998 = same-budget control (reading unchanged);
#   24998 / 26498 / 27998 / 29498 / 30998 / 32498 = 1500 / 3000 / 4500 / 6000 / 7500 / 9000 it, 14 lines each (g25_read.py equal-compute
#   section). DXC's smoke sets GRAM_SAVE_AT=<B+10> and requires model_<B+10>.pt in the smoke run dir. Method arms wait only for the
#   teachers' qualification (+ G25DXM_GO), never for DXC.
# Usage: g25dx.sh dry | g25dx.sh run
set -u
MODE0=$1
I=/data3/robotic_dog/lyy_ws/gram_innov; cd $I; SC=$I/scripts/cmap; RD=$I/results/ca; JF=$SC/ca_jobs_d1c.txt
QS=results/p0/QUEUE_STATUS.txt; PL=logs_console/PAUSED_FOR_USER.txt; ST=logs_console/sp_status.log; H=$RD/P1HOLD
RUNS=runs/unitree_go2w_custom; PY=/data3/robotic_dog/lyy_ws/gram_compatibility/envs/lyy_gram_smoke_py311/bin/python
BL=$(basename "$(ls -d $RUNS/*_go2w_r18lscx_s1 2>/dev/null | tail -1)"); BCK=model_23499.pt; BK=R18LSCX23499; B0=23499
CF="GRAM_CLIP_FIX=1 GRAM_GRADNORM_LOG=1 GRAM_RESUME_LR=1"
NBL="GRAM_FAULT_FAMILY=1 GRAM_HEAD_PEN=1 GRAM_LEGSHARE=1 GRAM_NORM_RESUME_COUNT=1 GRAM_DEP_TRAIN=1 GRAM_PASSIVE_RAND=0.2,0.5 GRAM_PASSIVE_CORNER=0.30"
SETS="8+12;4+8;3+4+6+11;1+6+13;4+8+11"
TL="bFL:8+12 aFL:4+8 g:3+4+6+11 m:1+6+13 f:4+8+11"
E_T() { echo "$NBL GRAM_FF_MODE=sets GRAM_FF_SETS=$1 GRAM_SAVE_EVERY=500 $CF"; }
E_C="$NBL GRAM_FF_MODE=kdead GRAM_TEACH_SETS=$SETS GRAM_TEACH_UPW=0.20 GRAM_SAVE_EVERY=100 $CF"
XC="24998,26498,27998,29498,30998"   # DXC extra checkpoints (1500 / 3000 / 4500 / 6000 / 7500 it; 9000 = final 32498)
E_M() { echo "$NBL GRAM_FF_MODE=kdead GRAM_TEACH_SETS=$SETS GRAM_TEACH_UPW=0.20 GRAM_TEACH=$I/tmp/teach_dx GRAM_TEACH_BETA=1.0 GRAM_SAVE_EVERY=100 GRAM_TEACH_PERT=1 GRAM_TEACH_RHO=$1 $CF"; }
E_U="$NBL GRAM_FF_MODE=kdead GRAM_TEACH_SETS=$SETS GRAM_TEACH_UPW=0.20 GRAM_TEACH=$I/tmp/teach_dx GRAM_TEACH_BETA=1.0 GRAM_SAVE_EVERY=100 GRAM_TEACH_PERT=1 $CF"
st() { echo "$(date -Is) $1 ${2:-} ${3:-}" >> $QS; }
ours() { D1_OURS_ONLY=1 bash $SC/d1_worker.sh $1 count /dev/null; }
alive() { ps -u robotic_dog -o args= | grep -v grep | grep -q -- "--run_name $1 "; }
cap() { ls tmp/G15_CAP2_* > /dev/null 2>&1 && echo 2 || echo 3; }
ntrain() { ps -u robotic_dog -o args= | grep -v grep | grep "source.train" | grep -v "timeout" | grep -c "run_name"; }
args() { sed "s/--max_iterations 10000/--max_iterations $1/" tmp/pp_args.txt | sed "s/$/ --load_run $BL --checkpoint $BCK/"; }
evq() { ( flock 8; grep -v -F -f <(cut -d"|" -f1 $JF | sed 's/$/|/') $1 > $1.new; [ -s $1.new ] && cat $1.new >> $JF ) 8>$JF.vrlock; }
reg() { grep -q "^$1|" $SC/cm_models.txt || echo "$1|$2|contextual_rl|full|$3" >> $SC/cm_models.txt; }
gpu_slot() { for g in 0 1; do [ $(ours $g) -lt 2 ] && { echo $g; return; }; done; }
handover() {   # as g18e.sh
  local W=$1 G="" held=0 t0=0 cool=0
  while true; do
    if [ $(ntrain) -lt $(cap) ]; then
      G=$(gpu_slot); [ -n "$G" ] && break
      local now=$(date +%s)
      if [ $held = 1 ] && [ $((now - t0)) -ge 300 ]; then rm -f $H; held=0; cool=$now; echo "$(date -Is) g25: P1HOLD released after 5 min without a free GPU slot ($W)" >> $PL
      elif [ $held = 0 ] && [ $((now - cool)) -ge 300 ] && [ ! -f $H ]; then touch $H; held=1; t0=$now; echo "$(date -Is) g25: P1HOLD set (training slot allowed, waiting <= 5 min for a GPU slot for $W)" >> $PL; fi
    elif [ $held = 1 ]; then rm -f $H; held=0; echo "$(date -Is) g25: P1HOLD removed (trainings at cap; $W waits)" >> $PL; fi
    sleep 20; done
  echo "$G $held"; }
launch() {   # launch <tag> <its> <env> <timeout h>
  exec 7>tmp/s3_launch.lock; flock 7
  local T=$1 N=$2 E=$3 TH=$4; read G held <<< "$(handover $T)"
  [ -f $H ] || held=0; [ $held = 0 ] && { touch $H; held=1; }
  ( exec 9>$RD/.slot_gpu$G; flock 9
    ( exec 9>&- 7>&-; export $E; bash scripts/run_wfam.sh $G $T $TH $(args $N) >> $ST )
    for i in $(seq 1 60); do alive $T && break; sleep 5; done
    echo "$(date -Is) g25dx started $T $N it seed 1 GPU$G from $BL/$BCK, timeout ${TH} h (env: $E); ours on GPU$G now $(ours $G); our trainings $(ntrain)" >> $PL )
  rm -f $H; flock -u 7; exec 7>&-; return 0; }
hv() { awk -v c=$2 -v k="$3" '/Learning iteration/ {split($0, a, "iteration "); split(a[2], b, "/"); it = b[1] + 0}
  index($0, k) && it >= c - 5 && it <= c + 5 {split($0, x, ": "); s += x[2]; n++} END {if (n) printf "%.2f", s / n; else print "nan"}' runs/_console/$1.log; }
itnow() { grep -a "Learning iteration" runs/_console/$1.log | tail -1 | sed 's/.*iteration \([0-9]*\)\/.*/\1/'; }
hstop() { local p=$(ps -u robotic_dog -o pid=,args= | grep -v grep | grep "source.train" | grep -- "--run_name $1 " | awk '{print $1}')
  [ -n "$p" ] && kill -INT $p; echo "$(date -Is) g25dx: SIGINT $1 pid $p (own, ps -u checked): health check failed: $3" >> $PL; st "FAILED G25 $2 health" "$3; stopped"; }
# health (continuation, as g18e health_c): no NaN; episode length at B+500 (23999) >= half of the reference run's at its start+500 (14997)
health_c() { local T=$1 K=$2 REF=$3
  until [ "$(itnow $T)" -ge $((B0 + 506)) ] 2>/dev/null || ! alive $T; do sleep 60; done
  local e=$(hv $T $((B0 + 500)) "Mean episode length") r=$(hv $REF 14997 "Mean episode length") nn=$(grep -a "Mean reward\|Mean episode length" runs/_console/$T.log | grep -ci nan)
  awk -v e=$e -v r=$r -v n=$nn 'BEGIN {exit !(e == e + 0 && r == r + 0 && n == 0 && e >= r / 2)}' || { hstop $T $K "it $((B0 + 500)): episode length $e vs $REF(14997) $r (need >= half), nan lines $nn"; return 1; }
  st "HEALTH G25 $K 500" "ok: episode length($((B0 + 500))) $e ($REF at 14997: $r), nan lines 0"; }
waitend() { sleep 90; while alive $1; do sleep 60; done; sleep 20; }
dirof() { local d=""; until d=$(ls -d $RUNS/*_$1 2>/dev/null | tail -1); [ -n "$d" ] || ! alive $1; do sleep 30; done; echo $d; }
waitck() { local d=$(dirof $1); while [ ! -f $d/$2 ] && alive $1; do sleep 60; done; sleep 20; [ -f $d/$2 ]; }
SMK_ALL='\[CLIPFIX\] GRAM_CLIP_FIX=1: every minibatch, each group clipped separately to max norm 1 ;\[GRADNORM\] update 0 .*clip_fix True;\[D1\] actor input;\[PASSIVE\] GRAM_PASSIVE_RAND;\[HEADPEN\] GRAM_HEAD_PEN=1;\[LS\] GRAM_LEGSHARE=1;\[NORM-RESUME\];\[RESUMELR\] GRAM_RESUME_LR=1: .* iter 23499'
SMK_T='\[FF\] mode sets: 1 equally|\[TEACH\];\[VRHO\];\[UPW\]'
SMK_C='\[FF\] mode kdead;\[UPW\];\[SAVEAT\] GRAM_SAVE_AT|\[TEACH\];\[VRHO\]'
SMK_M='\[FF\] mode kdead;\[UPW\];\[TEACH\];\[TEACH-PERT\];\[VRHO\] GRAM_TEACH_RHO=@R@|\[SYM\];\[MLOSS\]'
SMK_U='\[FF\] mode kdead;\[UPW\];\[TEACH\];\[TEACH-PERT\]|\[VRHO\];\[SYM\];\[MLOSS\]'
smkchk() { local L=$1 req=${2%%|*} forb=${2#*|} bad="" p
  IFS=';' read -ra R <<< "$SMK_ALL;$req"; for p in "${R[@]}"; do grep -a -q -E "$p" $L || bad="$bad missing:[$p]"; done
  IFS=';' read -ra F <<< "$forb"; for p in "${F[@]}"; do grep -a -q -E "$p" $L && bad="$bad forbidden:[$p]"; done
  [ $(grep -a -c Traceback $L) -eq 0 ] || bad="$bad traceback"; grep -a -q "Learning iteration" $L || bad="$bad no-iteration"
  echo "$bad"; [ -z "$bad" ]; }
smoke() { local T=${1}_qsmoke E=$2 K=$3 SPEC=$4
  grep -q "SMOKE_DONE G25 $K " $QS && return 0
  launch $T 20 "${SE:-$E}" 1; waitend $T; local L=runs/_console/$T.log
  local bad; bad=$(smkchk $L "$SPEC")
  if [ -n "${SMKF:-}" ] && ! ls $RUNS/*_$T/$SMKF > /dev/null 2>&1; then bad="$bad missing-file:$SMKF"; fi
  [ -z "$bad" ] || { st "FAILED G25 $K smoke" "$L:$bad"; return 1; }
  rm -rf $RUNS/*_$T; echo "$(date -Is) g25dx: deleted smoke run dir $T" >> $PL
  st "SMOKE_DONE G25 $K " "20 it ok; $(grep -a -m1 '\[GRADNORM\]' $L | cut -c1-160)"; }
qev() {   # qev <key> <tag> <ckpt> <kind dev|devtc|qual:<name>:<combo>>
  reg $1 $2 $3; local f=tmp/g25_ev_$1_${4%%:*}.txt
  case $4 in qual:*) $PY $SC/p1b_jobs.py qual $1 $3 ${4#qual:} > $f;;
    *) { $PY $SC/p1b_jobs.py dev $1 $3; $PY $SC/p1b_jobs.py tc $1 $3; } > $f;; esac
  evq $f; st "QUEUED G25 $1 ${4%%:*}" "$2 $3: $(wc -l < $f) eval lines"; }
arm() {   # arm <prev status pattern or -> <tag> <key> <env> <smoke spec> <health ref> <ckpts...>
  local PREV=$1 T=$2 K=$3 E=$4 SPEC=$5 REF=$6; shift 6
  [ "$PREV" = - ] || until grep -q "$PREV" $QS; do sleep 60; done
  smoke $T "$E" $K "$SPEC" || return 1
  if alive $T; then st "ADOPTED G25 $K" "$T"; elif ! grep -q "RUNNING G25 $K " $QS; then launch $T ${NIT:-1500} "$E" 48; st "RUNNING G25 $K " "$T ${NIT:-1500} it from $BL/$BCK seed 1 (RESUME_LR)"; fi
  grep -q "HEALTH G25 $K 500" $QS || health_c $T $K $REF || return 1
  for ck in "$@"; do local n=${ck%%:*} kd=${ck#*:}; local KK=$K; [ $kd = qual ] || KK=$K$n
    grep -q "QUEUED G25 $KK " $QS && continue
    waitck $T model_$n.pt || { st "FAILED G25 $K" "model_$n.pt not written"; return 1; }
    if [ $kd = qual ]; then qev $K $T model_$n.pt "qual:${K#DXT_}:$QC"; else qev $KK $T model_$n.pt devtc; fi; done
  waitend $T; st "TRAINED G25 $K" "$T"; }
if [ "$MODE0" = dry ]; then
  envof() { ( export $1; env | grep "^GRAM_" | sort ); }
  oldenv() { sed -n 1,80p runs/_console/$1.log | grep -a "^GRAM_" | sort; }
  oldargs() { grep -a -m1 "^cmd:" runs/_console/$1.log | sed "s/^cmd: //; s/.* -m source.train --run_name [^ ]* --logger tensorboard --device cuda:0 --headless //; s/ --kit_args.*//" | tr " " "\n"; }
  for tq in $TL; do k=${tq%%:*}; c=${tq#*:}; o=go2w_p1s$(echo $k | sed 's/bFL/bFL/')_s1
    echo "== teacher $k ($c): env diff old $o (<) vs new (>)"; diff <(oldenv $o) <(envof "$(E_T $c)"); done
  echo "== DXC: env diff go2w_p1c_s1 (<) vs new (>)"; diff <(oldenv go2w_p1c_s1) <(envof "$E_C")
  for r in 0.3 0.1; do echo "== DXM rho $r: env diff go2w_p1v03 (<) vs new (>)"; diff <(oldenv go2w_p1v03) <(envof "$(E_M $r)"); done
  echo "== args: go2w_p1v03 cmd (<) vs new (>)"; diff <(oldargs go2w_p1v03) <(args 1500 | tr " " "\n")
  echo "== qual lines (teacher bFL, base):"; $PY $SC/p1b_jobs.py qual DXT_bFL model_24998.pt bFL:8+12 | cut -c1-240; $PY $SC/p1b_jobs.py qual $BK $BCK bFL:8+12 | cut -c1-240
  echo "== smoke checker on the T1R smoke log with the DXM rho 0.3 spec: $(L=runs/_console/go2w_t1r_s1_qsmoke.log; [ -f $L ] || L=runs/_console/go2w_t1r_s1.log; smkchk $L "${SMK_M//@R@/0.3}")"
  echo "== DXC (9000 it, equal-compute): env diff go2w_p1c_s1 (<) vs new (>)"; diff <(oldenv go2w_p1c_s1) <(envof "$E_C GRAM_SAVE_AT=$XC")
  echo "== DXC smoke env extra: GRAM_SAVE_AT=$((B0 + 10)) -> required file model_$((B0 + 10)).pt; DXC args: $(args 9000 | grep -o -- '--max_iterations [0-9]*')"
  echo "== DXU: env diff go2w_p1a3d_s1 (<) vs new (>)"; diff <(oldenv go2w_p1a3d_s1) <(envof "$E_U")
  echo "== DXU smoke spec on the T1U smoke log: $(L=runs/_console/go2w_t1u_s1_qsmoke.log; smkchk $L "$SMK_U")"
  echo "== base: BL '${BL}' checkpoint: $( [ -n "$BL" ] && ls -l $RUNS/$BL/$BCK 2>/dev/null | awk '{print $5, $6, $7, $8}' || echo 'not yet (R18LSCX not trained)')"; exit 0; fi
until [ -f tmp/G25DX_GO ]; do sleep 60; done
until grep -q "TRAINED G26 R18LSCX" $QS && grep -q "QUEUED G26 R18LSCX23499 " $QS; do sleep 120; done   # base finished, its read queued
BL=$(basename "$(ls -d $RUNS/*_go2w_r18lscx_s1 | tail -1)"); [ -f $RUNS/$BL/$BCK ] || { st "FAILED G25 base" "$RUNS/$BL/$BCK missing"; exit 1; }
st "G25DX_START" "teachers then DXC"
# base qualification lines once
grep -q "QUEUED G25 $BK qual" $QS || { reg $BK go2w_r18lscx_s1 $BCK; f=tmp/g25_ev_${BK}_qual.txt
  $PY $SC/p1b_jobs.py qual $BK $BCK $(echo $TL | tr " " ",") > $f; evq $f; st "QUEUED G25 $BK qual" "$(wc -l < $f) eval lines (seeds 13 / 3)"; }
prev=-
for tq in $TL; do k=${tq%%:*}; c=${tq#*:}
  ( QC=$c arm "$prev" go2w_dxt$(echo $k | tr A-Z a-z)_s1 DXT_$k "$(E_T $c)" "$SMK_T" go2w_p1s${k}_s1 24998:qual ) &
  prev="RUNNING G25 DXT_$k \|FAILED G25 DXT_$k"; done
( NIT=9000 SE="$E_C GRAM_SAVE_AT=$((B0 + 10))" SMKF=model_$((B0 + 10)).pt arm "$prev" go2w_dxc_s1 DXC "$E_C GRAM_SAVE_AT=$XC" "$SMK_C" go2w_p1c_s1 \
    24000:d 24500:d 24998:d 26498:d 27998:d 29498:d 30998:d 32498:d ) &
# phase Q
( ids="$(for tq in $TL; do echo Q3W_${tq%%:*}_DXT_${tq%%:*} Q3W_${tq%%:*}_$BK; done)"
  until n=0; for i in $ids; do [ -f results/ca/$i.json ] || n=$((n+1)); done; [ $n = 0 ]; do grep -q "FAILED G25 DXT_" $QS && [ -z "$(ps -u robotic_dog -o args= | grep -v grep | grep 'run_name go2w_dxt')" ] && break; sleep 120; done
  $PY $SC/g25_read.py --freeze --out results/p0/g25_read.json > results/p0/g25_read.txt 2>&1
  nq=$($PY -c "import json; d=json.load(open('results/p0/g25_read.json')); print(d.get('n_qualified', -1))"); thr=$($PY -c "import json; d=json.load(open('results/p0/g25_read.json')); print(d.get('criterion'))")
  mkdir -p tmp/teach_dx; { echo "# 12-14 定心 option 甲: qualified teachers (g25_read.py), from $BL/$BCK, model_24998"
    $PY -c "
import json, glob
d = json.load(open('results/p0/g25_read.json'))['teachers']; C = dict(bFL='8+12', aFL='4+8', g='3+4+6+11', m='1+6+13', f='4+8+11')
for k, v in d.items():
    if v and v['ok']: print(C[k] + '|' + sorted(glob.glob('$I/$RUNS/*_go2w_dxt' + k.lower() + '_s1/model_24998.pt'))[-1])"; } > tmp/teach_dx/teachers.txt
  if [ "$nq" -ge 3 ] 2>/dev/null; then st "DXQUAL G25" "qualified $nq of 5; criterion $thr; tmp/teach_dx/teachers.txt $(grep -c '|' tmp/teach_dx/teachers.txt) lines; results/p0/g25_read.txt"
  else st "FAILED G25 DXQUAL" "qualified $nq of 5 (< 3): no method arm"; exit 1; fi
  until [ -f tmp/G25DXM_GO ]; do sleep 60; done
  arm - go2w_dxm_s1 DXM "$(E_M 0.3)" "${SMK_M//@R@/0.3}" go2w_p1v03 24000:d 24500:d 24998:d &
  arm "RUNNING G25 DXM \|FAILED G25 DXM" go2w_dxm1_s1 DXM1 "$(E_M 0.1)" "${SMK_M//@R@/0.1}" go2w_p1v03 24000:d 24500:d 24998:d &
  arm "RUNNING G25 DXM1 \|FAILED G25 DXM1" go2w_dxu_s1 DXU "$E_U" "$SMK_U" go2w_p1a3d_s1 24000:d 24500:d 24998:d &
  wait ) &
wait; st "G25DX_END" "teachers, DXC, DXM, DXM1, DXU returned"
