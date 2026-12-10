#!/bin/bash
# 12-10 12:50 coordinator (§7.32): generalist-specialist gap map beyond single-front-leg faults. Specialists exactly like bFL / aFL
# (spec_run.sh launch(): GRAM_FAULT_FAMILY=1 GRAM_FF_MODE=sets GRAM_FF_SETS=<set> GRAM_FF_ONSET0=1 GRAM_HEAD_PEN=1 GRAM_LEGSHARE=1
# GRAM_SAVE_EVERY=500, pp_args, from pphpshare model_9999, 1500 it) + GRAM_NORM_RESUME_COUNT=1. One fixed set each:
#   f = S3 case f 4+8+11 (SPCf), g = S3 case g 3+4+6+11 (SPCg)   -> first, side by side
#   e = S3 case e 0+4+8+12 (SPCe), m = B2 3-dead median group for PHS100 1+6+13 (SPCm)   -> after f and g have started, next free slots
# Smoke 20 it each (it 10018, tb 0, [NORM-RESUME], [LS], [HEADPEN], "[FF] mode sets" line with the set, loads pphpshare model_9999).
# Eval: own set, fault at 5 s, normal rule, 4096 robots: SPC_<k>_5s_{SPC<k>,PHS100,TCHg15} (all GRAM_LEGSHARE=1); PHS100 / TCHg15 now.
I=/data3/robotic_dog/lyy_ws/gram_innov; RUNS=$I/runs/unitree_go2w_custom; SC=$I/scripts/cmap; ST=$I/logs_console/sp_status.log; J=$SC/ca_jobs_ppshare.txt
G=0; PL=logs_console/PAUSED_FOR_USER.txt; NIT=1500; LAST=model_11498.pt; LK=$I/tmp/g0_launch.lock
cd $I
SRC=$(ls $RUNS | grep "_go2w_pphpshare_s1$" | tail -1)
alive() { ps -u robotic_dog -o args= | grep -v grep | grep -q -- "--run_name $1 "; }
wk() { ps -u robotic_dog -o args= | grep -v grep | grep -q "ca_worker.sh 1 pshw1 " || \
         setsid nohup bash $SC/ca_worker.sh 1 pshw1 $J > /dev/null 2>&1 < /dev/null & }
ours_gpu() { nvidia-smi --query-compute-apps=pid --format=csv,noheader -i $1 | while read -r p; do
      tr '\0' ' ' < /proc/$p/cmdline 2>/dev/null | grep -E -q "lyy_ws.*(source.train|train_moe_ft)" && echo x; done | wc -l; }
ours_ps() { local n=0; for p in $(ps -u robotic_dog -o pid=,args= | grep -v grep | grep -E "python -u -m source.train --run_name" | grep -v "timeout" | awk '{print $1}'); do
    tr '\0' '\n' < /proc/$p/environ 2>/dev/null | grep -q "^CUDA_VISIBLE_DEVICES=$1$" && n=$((n+1)); done; echo $n; }
cnt() { local a=$(ours_ps $G) b=$(ours_gpu $G); echo $(( a > b ? a : b )); }
add() { grep -q "^${1%%|*}|" $J || echo "$1" >> $J; }
qe() {   # qe <k> <set> <model key>
  add "SPC_$1_5s_$3|ca|$3|4096|GRAM_LEGSHARE=1 W_DMASK=grp:$2 W_ONSET=250 W_MASK_SEED=11||full"; }
launch() {   # launch <tag> <set> <iterations>
  ( export GRAM_FAULT_FAMILY=1 GRAM_FF_MODE=sets GRAM_FF_SETS="$2" GRAM_FF_ONSET0=1 GRAM_HEAD_PEN=1 GRAM_LEGSHARE=1 GRAM_SAVE_EVERY=500 GRAM_NORM_RESUME_COUNT=1
    AR=$(sed "s/--max_iterations 10000/--max_iterations $3/" tmp/pp_args.txt)
    bash scripts/run_wfam.sh $G $1 8 $AR --load_run $SRC --checkpoint model_9999.pt >> $ST ); }
take() { local T=$1; shift
  while true; do
    if mkdir $LK 2> /dev/null; then
      if [ "$(cnt)" -le 1 ]; then "$@"; local t0=$(date +%s); until alive $T || [ $(( $(date +%s) - t0 )) -gt 120 ]; do sleep 5; done; sleep 10; rmdir $LK; break; fi
      rmdir $LK; fi
    sleep 30; done; }
arm() {   # arm <k> <set>
  local k=$1 s=$2 T=go2w_specS3$1_s1 SM=go2w_specS3$1_smoke K=SPC$1; local SL=runs/_console/$SM.log L=runs/_console/$T.log
  astop() { echo "S55_STOPPED $k ($T): $1 $(date +%m-%d_%H:%M)" >> $ST; echo "$(date -Is) gpu0_plan10 $k stopped: $1 (no retry)" >> $PL; exit 1; }
  take $SM launch $SM $s 20; echo "$(date -Is) started $SM (§7.32 smoke, 20 it, GPU$G, set $s, from $SRC model_9999)" >> $PL
  local t0=$(date +%s)
  until grep -a -q "Learning iteration 10018/" $SL || ! alive $SM || [ $(( $(date +%s) - t0 )) -gt 900 ]; do sleep 10; done; sleep 20
  if alive $SM; then
    for p in $(ps -u robotic_dog -o pid=,args= | grep -v grep | grep -- "source.train --run_name $SM " | grep -v timeout | awk '{print $1}'); do
      kill -INT $p && echo "$(date -Is) SIGINT $SM python pid $p (smoke done; cmdline+owner checked by ps -u)" >> $PL; done; sleep 40; fi
  local tb=$(grep -a -c Traceback $SL) last=$(grep -a "Learning iteration" $SL | tail -1 | grep -o "[0-9]*/" | tr -d /)
  local nr=$(grep -a -c "\[NORM-RESUME\] GRAM_NORM_RESUME_COUNT=1" $SL) ld=$(grep -a "Loading model checkpoint" $SL | head -1 | grep -o "[^/]*/model_9999.pt")
  local ff=$(grep -a "\[FF\] mode sets" $SL | head -1 | cut -c1-160) hp=$(grep -a -c "\[HEADPEN\]" $SL) ls1=$(grep -a -c "\[LS\] GRAM_LEGSHARE=1" $SL)
  echo "S55_SMOKE_$k $SM last_it $last tb $tb norm_resume $nr headpen $hp ls $ls1 | $ff | $ld $(date +%m-%d_%H:%M)" >> $ST
  rm -rf $RUNS/*_$SM $I/cache/kit/$SM; echo "$(date -Is) deleted $SM run dir" >> $PL
  [ "$tb" = 0 ] && [ "$last" = 10018 ] && [ "$nr" != 0 ] && [ "$hp" != 0 ] && [ "$ls1" != 0 ] && [ "$ld" = "$SRC/model_9999.pt" ] && \
    echo "$ff" | grep -q "'$s'" || astop "smoke failed"
  take $T launch $T $s $NIT
  echo "$(date -Is) started $T (§7.32 specialist $k, set $s, from $SRC model_9999, $NIT it, GPU$G)" >> $PL; echo "S55_TRAIN_START $T gpu$G $(date +%m-%d_%H:%M)" >> $ST
  sleep 150
  if [ "$(cnt)" -ge 3 ]; then
    for p in $(ps -u robotic_dog -o pid=,args= | grep -v grep | grep -- "source.train --run_name $T " | grep -v timeout | awk '{print $1}'); do
      kill -INT $p && echo "$(date -Is) SIGINT $T python pid $p: GPU0 had 3 of our trainings" >> $PL; done; astop "3 trainings on GPU0"; fi
  sleep 50; local d=$(ls -d $RUNS/*_$T | tail -1)
  grep -a -q Traceback $L && { sleep 30; alive $T || astop "$T traceback at start"; }
  while alive $T; do sleep 120; done; sleep 30
  local ck=$(ls $d | grep "^model_[0-9]*.pt$" | sort -t_ -k2 -n | tail -1)
  echo "S55_TRAINED $T $ck tb=$(grep -a -c Traceback $L) | $(grep -a 'Mean episode length' $L | tail -1 | tr -s ' ') $(date +%m-%d_%H:%M)" >> $ST
  [ "$ck" = $LAST ] && [ "$(grep -a -c Traceback $L)" = 0 ] || astop "$T did not finish cleanly (last ckpt $ck)"
  grep -q "^$K|" $SC/cm_models.txt || echo "$K|$T|contextual_rl|full|$LAST" >> $SC/cm_models.txt
  qe $k $s $K; echo "S55_QUEUED $K $T $LAST $(date +%m-%d_%H:%M)" >> $ST; wk; exit 0; }
[ "${1:-}" = run ] || { echo "SRC=$SRC cnt0=$(cnt) lock=$([ -d $LK ] && echo HELD || echo free)"; exit 0; }
echo "S55_G0_PLAN10_START §7.32 specialists f 4+8+11, g 3+4+6+11 | then e 0+4+8+12, m 1+6+13 $(date +%m-%d_%H:%M)" >> $ST
for x in "f 4+8+11" "g 3+4+6+11" "e 0+4+8+12" "m 1+6+13"; do set -- $x; qe $1 $2 PHS100; qe $1 $2 TCHg15; done; wk
( arm f 4+8+11 ) &
sleep 30
( arm g 3+4+6+11 ) &
until [ $(grep -c "S55_TRAIN_START go2w_specS3[fg]_s1\|S55_STOPPED [fg] " $ST) -ge 2 ]; do sleep 60; done
( arm e 0+4+8+12 ) &
sleep 60
( arm m 1+6+13 ) &
wait
echo "S55_G0_PLAN10_DONE $(date +%m-%d_%H:%M)" >> $ST
