#!/bin/bash
# 12-12 P1 first batch under branch B. gpu_q44b = gpu_q44_p1.sh + health check at it 1400 (coordinator 03:45; copy, because the
# smoke was still running the old file). GO from the coordinator 03:45 after the bFL smoke passes.
# 5 specialists from the NEW base, one fixed dead set each, 1500 its, fault-onset distribution = the generalist's
# (GRAM_FF_ONSET0 not set -> default 0.5 at step 0, else uniform step 1..750; old specialists had GRAM_FF_ONSET0=1),
# same deployable-input / passive-resistance switches as the base (+ flag delay iff the base is B-delay).
#   bFL 8+12 | aFL 4+8 | g 3+4+6+11 | m 1+6+13 | f 4+8+11   (P0-8 list, cause_analysis §7.51.7)
# Usage: gpu_q44_p1.sh smoke <base_tag> <base_ckpt>      20-it smoke of bFL in the first free slot, checks, run dir deleted
#        gpu_q44_p1.sh run   <base_tag> <base_ckpt>      the 5 runs: 4 at once (2 per GPU) as slots free, the 5th in the first free slot
#   base_tag = go2w_bbasex_s1 (B-base, extended) or go2w_bdelayx_s1 (B-delay, extended -> adds GRAM_FLAG_DELAY_MAX=10)
# Slots: at most 2 of OUR GPU processes per GPU (same count as d1_worker.sh). Priority over the D1 eval workers: the launcher takes
# the same per-GPU flock (results/ca/.slot_gpu<g>) the d1 workers take before claiming a job, waits inside it for a free slot,
# starts the training and releases the flock only once the training python is in ps -> a finishing eval worker then waits.
# Status lines S97_* in logs_console/sp_status.log; every start logged in PAUSED_FOR_USER. Never stops anything.
set -u
MODE=$1; BT=$2; BCK=$3
I=/data3/robotic_dog/lyy_ws/gram_innov; cd $I; SC=$I/scripts/cmap
ST=logs_console/sp_status.log; PL=logs_console/PAUSED_FOR_USER.txt; RUNS=runs/unitree_go2w_custom; RD=$I/results/ca; NIT=1500
SRC=$(ls $RUNS | grep "_${BT}$" | tail -1); [ -n "$SRC" ] && [ -f $RUNS/$SRC/$BCK ] || { echo "no $BT/$BCK"; exit 1; }
COM="GRAM_FAULT_FAMILY=1 GRAM_FF_MODE=sets GRAM_HEAD_PEN=1 GRAM_LEGSHARE=1 GRAM_SAVE_EVERY=500 GRAM_NORM_RESUME_COUNT=1 GRAM_DEP_TRAIN=1 GRAM_PASSIVE_RAND=0.2,0.5 GRAM_PASSIVE_CORNER=0.30"
case "$BT" in *bdelay*) COM="$COM GRAM_FLAG_DELAY_MAX=10";; *bbase*) ;; *) echo "unknown base $BT"; exit 1;; esac
CASES="bFL:8+12 aFL:4+8 g:3+4+6+11 m:1+6+13 f:4+8+11"
B0=$(echo $BCK | grep -o "[0-9]*"); LAST=model_$((B0 + NIT - 1)).pt
alive() { ps -u robotic_dog -o args= | grep -v grep | grep -q -- "--run_name $1 "; }
ours() { D1_OURS_ONLY=1 bash $SC/d1_worker.sh $1 count /dev/null; }
launch() {   # launch <tag> <set> <its> <gpu>: take the GPU's slot flock, wait for a free slot, start, release once the python is up
  local T=$1 S=$2 N=$3 G=$4
  ( exec 9>$RD/.slot_gpu$G; flock 9
    while [ $(ours $G) -ge 2 ]; do sleep 30; done
    ( exec 9>&-; export $COM GRAM_FF_SETS="$S"; AR=$(sed "s/--max_iterations 10000/--max_iterations $N/" tmp/pp_args.txt)
      bash scripts/run_wfam.sh $G $T 8 $AR --load_run $SRC --checkpoint $BCK >> $ST )
    for i in $(seq 1 60); do alive $T && break; sleep 5; done
    echo "$(date -Is) P1 (branch B) started $T dead [$S] $N it GPU$G from $SRC/$BCK ($COM); our GPU processes on GPU$G now $(ours $G)" >> $PL
    echo "S97_START $T [$S] gpu$G $(date +%m-%d_%H:%M)" >> $ST ); }
pick() { while true; do for g in 0 1; do [ $(ours $g) -lt 2 ] && { echo $g; return; }; done; sleep 60; done; }
health() { local T=$1 L=runs/_console/$1.log K=$2
  echo "S97_H$K $T $(grep -a 'Learning iteration' $L | tail -1 | tr -s ' ' | cut -c1-40) | ep_len last5 $(grep -a 'Mean episode length' $L | tail -5 | awk '{print $NF}' | tr '\n' ' ')" \
       "| reward last5 $(grep -a 'Mean reward' $L | tail -5 | awk '{print $NF}' | tr '\n' ' ') | tb $(grep -a -c Traceback $L) nonfinite $(grep -a -c -i -w 'nan\|inf' $L)" \
       "| s/it last20 $(grep -a 'Iteration time' $L | tail -20 | awk '{s+=$3; n++} END{if(n) printf "%.2f", s/n}') $(date +%m-%d_%H:%M)" >> $ST; }
if [ "$MODE" = smoke ]; then
  SM=go2w_p1s_smoke; G=$(pick); launch $SM 8+12 20 $G; L=runs/_console/$SM.log; t0=$(date +%s)
  until grep -a -q "Learning iteration $((B0 + 18))/" $L || ! alive $SM || [ $(( $(date +%s) - t0 )) -gt 1200 ]; do sleep 10; done; sleep 20
  if alive $SM; then for p in $(ps -u robotic_dog -o pid=,args= | grep -v grep | grep -- "source.train --run_name $SM " | grep -v timeout | awk '{print $1}'); do
      kill -INT $p && echo "$(date -Is) SIGINT $SM python pid $p (P1 smoke done; ours, checked with ps -u)" >> $PL; done; sleep 40; fi
  tb=$(grep -a -c Traceback $L); ld=$(grep -a "Loading model checkpoint" $L | head -1 | grep -o "[^/]*/$BCK")
  ff=$(grep -a "\[FF\] mode sets" $L | head -1 | cut -c1-120); fe=$(grep -a -o "onset0=[0-9.]*" $L | head -1)
  d1=$(grep -a "\[D1\]" $L | head -1 | cut -c1-200); ps_=$(grep -a "\[PASSIVE\]" $L | head -1 | cut -c1-240)
  ls1=$(grep -a -c "\[LS\] GRAM_LEGSHARE=1" $L); hp=$(grep -a -c "\[HEADPEN\]" $L); nr=$(grep -a -c "\[NORM-RESUME\] GRAM_NORM_RESUME_COUNT=1" $L)
  el=$(grep -a "Mean episode length" $L | head -3 | tr -s ' ' | tr '\n' ';'); rw=$(grep -a "Mean reward" $L | tail -3 | tr -s ' ' | tr '\n' ';')
  echo "S97_SMOKE tb $tb | load $ld | $ff | $fe | $d1 | $ps_ | ls $ls1 headpen $hp normres $nr | $el | $rw $(date +%m-%d_%H:%M)" >> $ST
  rm -rf $RUNS/*_$SM $I/cache/kit/$SM; echo "$(date -Is) deleted $SM run dir (P1 smoke)" >> $PL
  [ "$tb" = 0 ] && [ -n "$ld" ] && [ "$fe" = "onset0=0.5" ] && [ "$ls1" != 0 ] && [ "$hp" != 0 ] && [ "$nr" != 0 ] && [ -n "$d1" ] && [ -n "$ps_" ] \
    && { echo "S97_SMOKE_OK $(date +%m-%d_%H:%M)" >> $ST; exit 0; }
  echo "S97_SMOKE_FAILED $(date +%m-%d_%H:%M)" >> $ST; exit 1; fi
[ "$MODE" = run ] || exit 1
echo "S97_GO base $SRC/$BCK final $LAST $(date +%m-%d_%H:%M)" >> $ST
touch $RD/P1HOLD; echo "$(date -Is) P1HOLD set (D1 eval workers do not claim new jobs until all 5 specialists have started)" >> $PL
NS=0
for c in $CASES; do k=${c%%:*}; s=${c#*:}; T=go2w_p1s${k}_s1
  G=$(pick); launch $T $s $NIT $G
  ( L=runs/_console/$T.log; sleep 240; grep -a -q Traceback $L && echo "S97_TB_AT_START $T $(date +%m-%d_%H:%M)" >> $ST
    until grep -a -q "Learning iteration $((B0 + 499))/" $L || ! alive $T; do sleep 120; done; health $T 500
    until grep -a -q "Learning iteration $((B0 + 1399))/" $L || ! alive $T; do sleep 120; done; health $T 1400
    while alive $T; do sleep 120; done; sleep 30
    d=$(ls -d $RUNS/*_$T | tail -1); ck=$(ls $d | grep "^model_[0-9]*.pt$" | sort -t_ -k2 -n | tail -1); health $T END
    echo "S97_TRAINED $T $ck (expected $LAST) dir $(basename $d) tb=$(grep -a -c Traceback $L) $(date +%m-%d_%H:%M)" >> $ST
    [ "$ck" = $LAST ] && { grep -q "^P1S$k|" $SC/cm_models.txt || echo "P1S$k|$T|contextual_rl|full|$LAST" >> $SC/cm_models.txt; } ) &
  sleep 60; NS=$((NS + 1))
  [ $NS = 5 ] && { rm -f $RD/P1HOLD; echo "$(date -Is) P1HOLD removed (all 5 specialists started)" >> $PL; }
done
wait
echo "S97_ALL_TRAINED $(date +%m-%d_%H:%M)" >> $ST
