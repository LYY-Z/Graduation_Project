#!/bin/bash
# 12-21 g35 queue controller (server side, survives the local window closing). Modes:
#   qctl.sh ctl          controller: reads tmp/g35/queue.txt every 30 s (append new lines any time), keeps at most 3 training tasks active,
#                        starts the next queued task when one ends; one monitor process per task (qctl.sh mon <run>) does launch, health
#                        checks (it 500 / 1000 / 2500 as g35), read-point evals (5000 10000 14500 19000 last) and the done/failed marker.
#   qctl.sh dry          same controller on dummy tasks in tmp/g35dry (no GPU, no training, no eval): tests the queue logic only.
#   qctl.sh mon <run>    (started by the controller)
# queue.txt line:  run_name|net|seed|iterations|eval_key|extra_env   (net: phc | msym | lsc; extra_env normally empty; lines starting # ignored)
# Training function blocks are copied from g32msym23.sh (g35 family) so launch / health / eval lines are the same code as seed 1 / 2.
# New training = same env as the seed-1/2 run of the net (only GRAM_SAVE_EVERY=500 as in the existing 23500-iteration runs), same args file
# tmp/pp_args.txt with only --seed and --max_iterations replaced. Stop safely: touch tmp/g35/STOP (controller exits, trainings keep running).
set -u
MODE=${1:-ctl}
I=/path/to/ws/gram_innov; cd $I; SC=$I/scripts/cmap; RD=$I/results/ca; JF=$SC/ca_jobs_d1c.txt
QS=results/p0/QUEUE_STATUS.txt; PL=logs_console/PAUSED_FOR_USER.txt; ST=logs_console/sp_status.log; H=$RD/P1HOLD
RUNS=runs/unitree_go2w_custom; PY=/path/to/ws/gram_compatibility/envs/gram_py311_env/bin/python
CF="GRAM_CLIP_FIX=1 GRAM_GRADNORM_LOG=1"
NB="GRAM_DEP_TRAIN=1 GRAM_PASSIVE_RAND=0.2,0.5 GRAM_PASSIVE_CORNER=0.30 GRAM_NORM_RESUME_COUNT=1"
FB="GRAM_FAULT_FAMILY=1 GRAM_FF_MODE=kdead GRAM_HEAD_PEN=1"
st() { echo "$(date -Is) $1 ${2:-} ${3:-}" >> $QS; }
ours() { D1_OURS_ONLY=1 bash $SC/d1_worker.sh $1 count /dev/null; }
alive() { ps -u SERVER_USER -o args= | grep -v grep | grep -q -- "--run_name $1 "; }
cap() { ls tmp/G15_CAP2_* > /dev/null 2>&1 && echo 2 || echo 3; }
nwant() { ls tmp/G26_WANT_* 2>/dev/null | wc -l; }   # slots reserved by g26x.sh
ntrain() { ps -u SERVER_USER -o args= | grep -v grep | grep "source.train" | grep -v "timeout" | grep -c "run_name"; }
evq() { ( flock 8; grep -v -F -f <(cut -d"|" -f1 $JF | sed 's/$/|/') $1 > $1.new; [ -s $1.new ] && cat $1.new >> $JF ) 8>$JF.vrlock; }
reg() { grep -q "^$1|" $SC/cm_models.txt || echo "$1|$2|${ALG:-contextual_rl}|full|$3" >> $SC/cm_models.txt; }
gpu_slot() { for g in 0 1; do [ $(ours $g) -lt 2 ] && { echo $g; return; }; done; }
handover() {   # as g18e.sh / g15.sh (14:47 hard rule): P1HOLD only while a training slot is allowed and we wait for a GPU slot, <= 5 min, then cool-down
  local W=$1 G="" held=0 t0=0 cool=0
  while true; do
    if [ $(ntrain) -lt $(( $(cap) - $(nwant) - $(nprio) )) ]; then
      G=$(gpu_slot); [ -n "$G" ] && break
      local now=$(date +%s)
      if [ $held = 1 ] && [ $((now - t0)) -ge 300 ]; then rm -f $H; held=0; cool=$now; echo "$(date -Is) g30: P1HOLD released after 5 min without a free GPU slot ($W)" >> $PL
      elif [ $held = 0 ] && [ $((now - cool)) -ge 300 ] && [ ! -f $H ]; then touch $H; held=1; t0=$now; echo "$(date -Is) g30: P1HOLD set (training slot allowed, waiting <= 5 min for a GPU slot for $W)" >> $PL; fi
    elif [ $held = 1 ]; then rm -f $H; held=0; echo "$(date -Is) g30: P1HOLD removed (trainings at cap; $W waits)" >> $PL; fi
    sleep 20; done
  echo "$G $held"; }
launch() {   # launch <tag> <its> <env> <timeout h>
  exec 7>tmp/s3_launch.lock; flock 7
  local T=$1 N=$2 E=$3 TH=$4; read G held <<< "$(handover $T)"
  [ -f $H ] || held=0; [ $held = 0 ] && { touch $H; held=1; }
  ( exec 9>$RD/.slot_gpu$G; flock 9
    ( exec 9>&- 7>&- 6>&-; export $E; bash scripts/${RUNSH:-run_wfam.sh} $G $T $TH $(args $N) >> $ST )
    for i in $(seq 1 60); do alive $T && break; sleep 5; done
    echo "$(date -Is) g35 started $T $N it seed ${SEED} GPU$G from scratch, timeout ${TH} h (alg ${ALG:-contextual_rl}; env: $E); ours on GPU$G now $(ours $G); our trainings $(ntrain)" >> $PL )
  rm -f $H; flock -u 7; exec 7>&-; return 0; }
hv() { awk -v c=$2 -v k="$3" '/Learning iteration/ {split($0, a, "iteration "); split(a[2], b, "/"); it = b[1] + 0}
  index($0, k) && it >= c - 5 && it <= c + 5 {split($0, x, ": "); s += x[2]; n++} END {if (n) printf "%.2f", s / n; else print "nan"}' runs/_console/$1.log; }
itnow() { grep -a "Learning iteration" runs/_console/$1.log | tail -1 | sed 's/.*iteration \([0-9]*\)\/.*/\1/'; }
waitit() { until [ "$(itnow $1)" -ge $2 ] 2>/dev/null || ! alive $1; do sleep 60; done; }
hstop() { local p=$(ps -u SERVER_USER -o pid=,args= | grep -v grep | grep "source.train" | grep -- "--run_name $1 " | awk '{print $1}')
  [ -n "$p" ] && kill -INT $p; echo "$(date -Is) g35: SIGINT $1 pid $p (own, ps -u checked): health check failed: $3" >> $PL; st "FAILED G35 $2 health" "$3; stopped"; }
nanchk() { [ $(grep -a -c Traceback runs/_console/$1.log) -eq 0 ] && ! grep -a -i -q "nan\b" <(grep -a "Mean reward\|Mean episode length\|Mean action noise" runs/_console/$1.log); }
# health, kind "rew <EL>": reward(500) >= reward(100) + 10, reward(1000) >= reward(500) - 2, episode length(1000) >= EL (g18e health / g18c health_rjm)
waitend() { sleep 90; while alive $1; do sleep 60; done; sleep 20; }
evlines() { local K=$1 ck=$2; { $PY $SC/p1b_jobs.py dev $K $ck; $PY $SC/p1b_jobs.py tc $K $ck; } |
  if [ "${KEEPLS:-0}" = 1 ]; then cat; else sed "s/GRAM_LEGSHARE=1 //"; fi |
  awk -F'|' -v m="${MASK:-0}" -v e="${EPRE:-}" 'BEGIN {OFS="|"} {if (m == "1") $5 = "GRAM_FF_MASK_ACTION=1 " $5; if (e != "") $5 = e " " $5; print}'; }
dirof() { local d=""; until d=$(ls -d $RUNS/*_$1 2>/dev/null | tail -1); [ -n "$d" ] || ! alive $1; do sleep 30; done; echo $d; }   # 12-15 fix: was missing (g24lit3.sh line 114)
notall() { local x; for x in "$@"; do grep -q "RUNNING G25 $x \|ADOPTED G25 $x\|FAILED G25 $x" $QS || return 0; done; return 1; }
g25ready() { if [ -f tmp/G25DX_GO ] && grep -q "TRAINED G26 R18LSCX" $QS && grep -q "QUEUED G26 R18LSCX23499 " $QS && notall DXT_bFL DXT_aFL DXT_g DXT_m DXT_f DXC; then echo 1
  elif [ -f tmp/G25DXM_GO ] && grep -q "DXQUAL G25" $QS && notall DXM DXM1 DXU; then echo 1; else echo 0; fi; }
nprio() { local n=0   # as g28plrk nprio(), without this controller's own priority file
  if [ -f tmp/G26X_GO ] && grep -q "VERIFIED G26 R18LSCV\|ACCEPTED G26 R18LSCV" $QS && ! grep -q "RUNNING G26 R18LSCX \|ADOPTED G26 R18LSCX\|FAILED G26 R18LSCX\|STOPPED G26 R18LSCX\|TRAINED G26 R18LSCX" $QS && [ ! -f tmp/G26_WANT_x ]; then n=$((n + 1)); fi
  n=$((n + $(g25ready) + $(ls tmp/G27_PRIO_* 2>/dev/null | grep -v -c -F "$PF"))); echo $n; }
pstop() { local p=$(ps -u SERVER_USER -o pid=,args= | grep -v grep | grep "source.train" | grep -- "--run_name $T " | awk '{print $1}')
  [ -n "$p" ] && kill -INT $p; echo "$(date -Is) g35: SIGINT $T pid ${p:-none (not running)} (own, ps -u checked): $1: $2" >> $PL; st "$1" "$2; stopped"; }
# "[MAVG] no raw context" means the plain mean was used: allowed only after the last training iteration (post-training validation, history latent)
rawok() { local L=$1 a b; a=$(grep -a -n "\[MAVG\] no raw context" $L | head -1 | cut -d: -f1); b=$(grep -a -n "Learning iteration" $L | tail -1 | cut -d: -f1)
  [ -z "$a" ] || [ "$a" -gt "${b:-0}" ]; }
waitck() { while [ ! -f $1/$2 ] && alive $T; do sleep 60; done; sleep 20; [ -f $1/$2 ]; }
queue() { local n=$1 what=$2; grep -q "QUEUED G35 $K$n " $QS && return 0
  reg $K$n $T model_$n.pt
  if [ $what = dev ]; then evlines $K$n model_$n.pt | grep "^G1W_" > tmp/g29_ev_$K$n.txt; else evlines $K$n model_$n.pt > tmp/g29_ev_$K$n.txt; fi
  evq tmp/g29_ev_$K$n.txt; st "QUEUED G35 $K$n " "$T model_$n.pt: $(wc -l < tmp/g29_ev_$K$n.txt) eval lines ($what)"; }
if [ "$MODE" = dry ]; then export G35_DRY=1; fi
# ---------------- g35 queue part ----------------
GD=$I/tmp/g35; QCTL=$GD/qctl.sh
if [ "$MODE" = dry ] || [ "${G35_DRY:-0}" = 1 ]; then DRYRUN=1; GD=$I/tmp/g35dry; else DRYRUN=0; fi
QF=${G35_QF:-$GD/queue.txt}; SD=$GD/state; WT=$GD/watch.txt; EVF=$GD/events.txt; RNF=$GD/RESTART_NOTES.txt; MAXT=3
if [ $DRYRUN = 1 ]; then QS=$GD/QS_dry.txt; PL=$GD/PAUSED_dry.txt; RUNS=$GD/fakeruns; CONS=$GD/fakecons; mkdir -p $RUNS $CONS; else CONS=runs/_console; fi
mkdir -p $GD $SD; touch $EVF $QS $PL
PF=tmp/G27_PRIO_none_g35   # never exists: count every priority file
ev() { echo "$(date -Is) $*" >> $EVF; }
args() { sed "s/--max_iterations 10000/--max_iterations $1/; s/--seed 1 /--seed ${SEED} /" tmp/pp_args.txt; }
E_PHC="$FB GRAM_SAVE_EVERY=500 $NB $CF"
rowof() { grep -v "^#" $QF | grep "^$1|" | head -1; }
parse() { IFS='|' read RUN NET SEED ITERS KEY XENV READS PRIO <<< "$1"; XENV=${XENV:-}; READS=${READS:-}; PRIO=${PRIO:-50}; }
sorted_rows() { grep -v "^#" $QF | awk -F'|' '$1 != "" {p = ($8 == "" ? 50 : $8); print p "\t" NR "\t" $0}' | sort -n -k1,1 -k2,2n | cut -f3-; }
setnet() {   # sets E EPRE KEEPLS REF for the net of the current row
  case $NET in
    phc)  E="$E_PHC"; EPRE=""; KEEPLS=0; REF=go2w_r18phc23_s1;;
    msym) E="$E_PHC GRAM_MIRROR_AVG=1 GRAM_SIGMA_TIE=1"; EPRE="GRAM_MIRROR_AVG=1 W_P0_MAVG_DEP=1"; KEEPLS=0; REF=go2w_r18msym23_s1;;
    a1)   E="$E_PHC GRAM_MIRROR_AVG=1 GRAM_ACT_RAW30=1 GRAM_SIGMA_TYPE=1"; EPRE="GRAM_MIRROR_AVG=1 W_P0_MAVG_DEP=1 GRAM_ACT_RAW30=1 GRAM_SIGMA_TYPE=1"; KEEPLS=0; REF=go2w_r18msym23_s1;;   # 12-21 A1 fair control: trained from code/gram_wfam_c (run_wfam_c.sh)
    lsc)  E="$FB GRAM_LEGSHARE=1 GRAM_SAVE_EVERY=500 $NB $CF"; EPRE=""; KEEPLS=1; REF=go2w_r18lsc_s2;;
    dummy|dummyx) E=""; EPRE=""; KEEPLS=0; REF="";;
    *) return 1;;
  esac
  case "$XENV" in *GRAM_FF_HOLDOUT*) return 1;; esac
  [ -n "$XENV" ] && E="$E $XENV"
  for sw in GRAM_LS_FIXED=1 GRAM_LS_NOBIT=1; do case " $XENV " in *" $sw "*) EPRE="$sw${EPRE:+ $EPRE}";; esac; done   # eval needs the same architecture switch
  export EPRE KEEPLS; return 0; }
monalive() { local p; p=$(cat $SD/$1.mon 2>/dev/null); [ -n "$p" ] && [ -d /proc/$p ] && tr "\0" " " < /proc/$p/cmdline | grep -q "qctl.sh mon $1 "; }
fail() { pstop "FAILED G35 $K $1" "$2"; touch $SD/$RUN.failed; ev "FAILED $RUN: $1 $2"; exit 1; }
mon() {
  local row; row=$(rowof $1); [ -n "$row" ] || { ev "MON $1: no queue row"; exit 1; }
  parse "$row"; setnet || { ev "FAILED $RUN: bad net / forbidden env in queue row"; touch $SD/$RUN.failed; exit 1; }
  T=$RUN; K=$KEY; N=$ITERS; echo $$ > $SD/$RUN.mon
  RUNSH=run_wfam.sh; [ $NET = a1 ] && RUNSH=run_wfam_c.sh   # 12-21 A1: copy tree
  if [ $DRYRUN = 1 ]; then
    ev "DRY START $RUN net $NET life ${N}s"
    if [ $NET = dummyx ]; then setsid nohup bash -c "sleep 3; exit 1; :" _ --run_name $T end 6>&- > /dev/null 2>&1 < /dev/null &
    else setsid nohup bash -c "sleep $N; :" _ --run_name $T end 6>&- > /dev/null 2>&1 < /dev/null &
    fi
    sleep 2; while alive $T; do sleep 2; done
    if [ $NET = dummyx ]; then touch $SD/$RUN.failed; ev "FAILED $RUN: dummy crash (exit code 1), controller continues with the next task"; else touch $SD/$RUN.done; ev "DONE $RUN (dummy)"; fi
    exit 0; fi
  ev "START $RUN net $NET seed $SEED iters $N key $K env: $E"
  launch $T $N "$E" 48; st "RUNNING G35 $K " "$T $N it from scratch seed $SEED (net $NET, $REF settings; env $E)"
  ev "RUNNING $RUN launched (pid $(ps -u SERVER_USER -o pid=,args= | grep -v grep | grep source.train | grep -- "--run_name $T " | awk '{print $1}'))"
  d=$(dirof $T)
  if ! grep -q "HEALTH G35 $K 2500" $QS; then
    waitit $T 206; ev "OBS $RUN it 200: reward $(hv $T 200 "Mean reward"), episode length $(hv $T 200 "Mean episode length"), tracebacks $(grep -a -c Traceback runs/_console/$T.log)"
    waitit $T 506; r1=$(hv $T 100 "Mean reward"); r5=$(hv $T 500 "Mean reward")
    awk -v a=$r1 -v b=$r5 'BEGIN {exit !(a == a + 0 && b == b + 0 && b >= a + 10)}' && nanchk $T || fail health "it 500: reward(100) $r1, reward(500) $r5 (need >= +10) or Traceback / NaN"
    st "HEALTH G35 $K 500" "ok: reward(100) $r1 -> reward(500) $r5"; ev "HEALTH $RUN 500 ok: reward(100) $r1 reward(500) $r5; episode length(500) $(hv $T 500 "Mean episode length")"; waitit $T 1006
    r10=$(hv $T 1000 "Mean reward"); e10=$(hv $T 1000 "Mean episode length"); b10=$(hv $REF 1000 "Mean episode length")
    awk -v b=$r5 -v c=$r10 'BEGIN {exit !(c == c + 0 && c >= b - 2)}' && nanchk $T || fail health "it 1000: reward $r10 (500: $r5, need >= -2) or Traceback / NaN"
    [ $NET = msym ] && { rawok runs/_console/$T.log || fail health "[MAVG] no raw context during training"; }
    st "HEALTH G35 $K 1000" "ok: reward(1000) $r10; episode length(1000) $e10 ($REF $b10)"; ev "HEALTH $RUN 1000 ok: reward $r10 episode length $e10 (ref $REF: $b10; ref reward(1000) $(hv $REF 1000 "Mean reward"))"; waitit $T 2506
    e25=$(hv $T 2500 "Mean episode length"); b25=$(hv $REF 2500 "Mean episode length")
    if awk -v e=$e10 -v b=$b10 -v f=$e25 -v c=$b25 'BEGIN {exit !(e < b / 2 && f < c / 2)}'; then fail length "episode length below half of $REF at both 1000 ($e10 < $b10 / 2) and 2500 ($e25 < $b25 / 2)"; fi
    nanchk $T || fail health "it 2500: Traceback / NaN"
    st "HEALTH G35 $K 2500" "ok: episode length 1000 $e10 ($REF $b10), 2500 $e25 ($REF $b25)"; ev "HEALTH $RUN 2500 ok: episode length $e25 (ref $b25)"; fi
  for n in ${READS:-5000 10000 14500 19000 $((N - 1))}; do grep -q "QUEUED G35 $K$n " $QS && continue
    waitck $d model_$n.pt || { st "FAILED G35 $K" "model_$n.pt not written; tb $(grep -a -c Traceback runs/_console/$T.log)"; touch $SD/$RUN.failed; ev "FAILED $RUN: model_$n.pt not written (run ended?)"; exit 1; }
    queue $n all; ev "READPOINT $RUN model_$n.pt: 14 eval lines queued (key $K$n)"; done
  waitend $T
  if [ -f $d/model_$((N - 1)).pt ] && [ $(grep -a -c Traceback runs/_console/$T.log) -eq 0 ]; then st "TRAINED G35 $K" "$T"; touch $SD/$RUN.done; ev "DONE $RUN trained to model_$((N - 1)).pt"
  else touch $SD/$RUN.failed; ev "FAILED $RUN: ended without model_$((N - 1)).pt or with Traceback"; fi; }
snapshot() {   # watch.txt
  { echo "== $(date -Is)  controller pid $(cat $GD/ctl.pid 2>/dev/null)  (dry=$DRYRUN)"
    while IFS= read -r row; do case "$row" in ""|\#*) continue;; esac; parse "$row"
      s=queued; [ -f $SD/$RUN.started ] && s=active; [ -f $SD/$RUN.done ] && s=DONE; [ -f $SD/$RUN.failed ] && s=FAILED; [ -f $SD/$RUN.skipped ] && s=SKIPPED
      L=$CONS/$RUN.log; it=$(grep -a "Learning iteration" $L 2>/dev/null | tail -1 | sed 's/.*iteration \([0-9]*\)\/.*/\1/')
      echo "$RUN net $NET seed $SEED iters $ITERS state $s alive=$(alive $RUN && echo 1 || echo 0) monitor=$(monalive $RUN && echo 1 || echo 0) it=${it:-none} reward=$(grep -a 'Mean reward:' $L 2>/dev/null | tail -1 | sed 's/.*: //') eplen=$(grep -a 'Mean episode length:' $L 2>/dev/null | tail -1 | sed 's/.*: //') tb=$(grep -a -c Traceback $L 2>/dev/null) evalfiles=$(ls $RD/G1W_${KEY}*_main0.json 2>/dev/null | wc -l)read-points-with-main0"
    done < $QF
    [ $DRYRUN = 0 ] && echo "GPU processes of ours: GPU0 $(ours 0), GPU1 $(ours 1); nvidia-smi: $(nvidia-smi --query-gpu=index,memory.used,utilization.gpu --format=csv,noheader | tr '\n' ';')"; } > $WT.new; mv $WT.new $WT; }
notes() {   # RESTART_NOTES.txt
  { echo "RESTART NOTES g35 (seed-3 and long-training queue). Auto-written every 5 min by qctl.sh ctl; last written $(date -Is)."
    echo; echo "== Our g35 processes (ps -u SERVER_USER; stop a training with kill -INT <pid> only after checking the cmdline is ours):"
    ps -u SERVER_USER -o pid=,pgid=,etime=,args= | grep -v grep | grep -E "qctl.sh|source.train" | grep -E "qctl.sh|run_name go2w_r18(phc|msym|lsc)" | cut -c1-170
    echo; echo "== Queue state (tmp/g35/state/<run>.{started,done,failed,skipped}; monitor pid in <run>.mon)"; cat $WT 2>/dev/null | tail -n +2
    echo; echo "== How to read: status lines results/p0/QUEUE_STATUS.txt (grep G35); events tmp/g35/events.txt; eval json results/ca/G1W_<KEY><iter>_*.json; reader: scripts/cmap/g29_read.py dev <KEY><iter> (none/k1..k4 success)."
    echo "== Add a task: append a line  run|net|seed|iters|key|  to tmp/g35/queue.txt (net phc/msym/lsc). The controller re-reads it every 30 s."
    echo "== Safe stop: touch tmp/g35/STOP  (controller exits; running trainings and monitors continue). To stop one training: kill -INT its pid (listed above), then touch tmp/g35/state/<run>.failed."
    echo "== Restart controller (e.g. after a reboot): cd gram_innov; rm -f tmp/g35/STOP; setsid nohup bash tmp/g35/qctl.sh ctl > logs_console/g35ctl.out 2>&1 < /dev/null &   (flock prevents a second copy)."
    echo "   A task whose training died (power cut) is marked FAILED, never auto-relaunched: there is no verified resume path. Move the old run dir / console log aside (rename, never delete), delete tmp/g35/state/<run>.*, and the controller starts it again from scratch."
    echo "   Monitors of tasks still running: a restarted controller marks a started task LOST only if both its monitor and its training are gone."
  } > $RNF.new; mv $RNF.new $RNF; }
ctl() {
  exec 6>$GD/ctl.flock; flock -n 6 || { echo "controller already running (pid $(cat $GD/ctl.pid 2>/dev/null))"; exit 0; }
  echo $$ > $GD/ctl.pid; ev "CONTROLLER start pid $$ dry=$DRYRUN max $MAXT"; lastn=0; peak=0
  while true; do
    [ -f $GD/STOP ] && { ev "STOP file found: controller exits, trainings and monitors keep running"; rm -f $GD/ctl.pid; exit 0; }
    active=0
    while IFS= read -r row; do case "$row" in ""|\#*) continue;; esac; parse "$row"
      [ -f $SD/$RUN.done ] || [ -f $SD/$RUN.failed ] || [ -f $SD/$RUN.skipped ] && continue
      if [ -f $SD/$RUN.started ]; then
        if monalive $RUN || alive $RUN; then active=$((active + 1)); else touch $SD/$RUN.failed; ev "LOST $RUN: monitor and training both gone without a done marker (no auto relaunch)"; fi; fi
    done < $QF
    while IFS= read -r row; do case "$row" in ""|\#*) continue;; esac; parse "$row"; [ $active -ge $MAXT ] && break
      [ -f $SD/$RUN.started ] || [ -f $SD/$RUN.done ] || [ -f $SD/$RUN.failed ] || [ -f $SD/$RUN.skipped ] && continue
      if [ -n "$(ls -d $RUNS/*_$RUN 2>/dev/null)" ] || [ -e $CONS/$RUN.log ] || alive $RUN || [ -n "$(ls -d $RUNS/$RUN 2>/dev/null)" ]; then
        touch $SD/$RUN.skipped; ev "SKIP $RUN: run directory / console log / process already exists (never overwritten)"; continue; fi
      date -Is > $SD/$RUN.started; setsid nohup bash $QCTL mon $RUN >> $GD/mon_$RUN.out 2>&1 6>&- < /dev/null &
      sleep 3; active=$((active + 1)); ev "QUEUE start task $RUN (prio $PRIO, active $active of $MAXT)"
    done < <(sorted_rows)
    [ $active -gt $peak ] && { peak=$active; ev "PEAK active tasks $peak"; }
    snapshot; now=$(date +%s); [ $((now - lastn)) -ge 300 ] && { notes; lastn=$now; }
    sleep 30; done; }
check() {   # env / args / eval-line diff of every queue row against the reference run of its net (only seed, run name, iterations may differ)
  envof() { ( export $1; env | grep "^GRAM_" | sort ); }; oldenv() { sed -n 1,80p runs/_console/$1.log | grep -a "^GRAM_" | sort; }
  oldargs() { grep -a -m1 "^cmd:" runs/_console/$1.log | sed "s/^cmd: //; s/.* -m source.train --run_name [^ ]* --logger tensorboard --device cuda:0 --headless //; s/ --kit_args.*//" | tr " " "\n"; }
  while IFS= read -r row; do case "$row" in ""|\#*) continue;; esac; parse "$row"; setnet || { echo "BAD ROW $row"; continue; }
    echo "### $RUN net $NET seed $SEED iters $ITERS key $KEY (ref $REF)"; echo "env diff (< ref, > new):"; diff <(oldenv $REF) <(envof "$E") && echo "  identical"
    echo "args diff (< ref, > new):"; diff <(oldargs $REF) <(args $ITERS | tr " " "\n" | grep .) && echo "  identical"
    echo "launch: (export $E) scripts/run_wfam.sh <gpu> $RUN 48 $(args $ITERS | cut -c1-140)... ; reads: ${READS:-default}; prio $PRIO; eval prefix EPRE=[$EPRE]"
    echo "exists already: run dirs $(ls -d $RUNS/*_$RUN 2>/dev/null | wc -l), console log $(ls $CONS/$RUN.log 2>/dev/null | wc -l)"
    case $NET in phc) RK=R18PHCL10000;; msym|a1) RK=R18MSYML10000;; lsc) RK=R18LSCS210000;; esac
    echo "eval lines vs $RK: $(diff <(evlines ${KEY}10000 model_10000.pt | sed "s/${KEY}10000/KEY/g; s/GRAM_LS_FIXED=1 //; s/GRAM_LS_NOBIT=1 //") <(grep "^G1W_${RK}_\|^P1TW_[a-zA-Z]*_${RK}|" $JF | sed "s/$RK/KEY/g") > /dev/null && echo identical || echo DIFFER) ($(evlines ${KEY}10000 model_10000.pt | wc -l) lines)"
  done < $QF; }
case $MODE in
  check) check;;
  ctl|dry) ctl;;
  mon) [ "${G35_DRY:-0}" = 1 ] && DRYRUN=1; mon $2;;
  *) echo "usage: qctl.sh ctl|dry|mon <run>"; exit 1;;
esac
