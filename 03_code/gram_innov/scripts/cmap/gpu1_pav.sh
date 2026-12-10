#!/bin/bash
# 12-10 11:20 coordinator (§7.30): full-scale plain actor with mirror averaging = pphp recipe (tmp/pp_args.txt, seed 1, 10000 it, from
# scratch) + GRAM_FAULT_FAMILY=1 GRAM_FF_MODE=kdead GRAM_HEAD_PEN=1 GRAM_MIRROR_AVG=1, save every 2500, alone on GPU1.
# gpu1_plan3.sh's full-scale stage only supports 5000 it, so it is retired (its main loop was only waiting for tmp/fs_pick) and this
# script runs the stage. Smoke (20 it) as plan3 smoke(): no traceback, it 19, finite rewards, [HEADPEN], [MAVG] GRAM_MIRROR_AVG=1.
# Evals (plan3 q(), prefix GRAM_MIRROR_AVG=1): PAV25 / PAV75 = B2, S3, S3t0; PAV50 / PAV100 = + B2t0 + MIDA/MIDAt0/MIDB/MIDBt0/MIDN.
I=/data3/robotic_dog/lyy_ws/gram_innov; RUNS=$I/runs/unitree_go2w_custom; SC=$I/scripts/cmap; ST=$I/logs_console/sp_status.log; J=$SC/ca_jobs_ppshare.txt
P=$I/results/ca/mid64_pick.txt; G=1; PL=logs_console/PAUSED_FOR_USER.txt; T=go2w_pphpavg_s1; SM=go2w_pphpavg_smoke
cd $I
alive() { ps -u robotic_dog -o args= | grep -v grep | grep -q -- "--run_name $1 "; }
wk() { ps -u robotic_dog -o args= | grep -v grep | grep -q "ca_worker.sh 1 pshw1 " || \
         setsid nohup bash $SC/ca_worker.sh 1 pshw1 $J > /dev/null 2>&1 < /dev/null & }
ours_ps() { local n=0; for p in $(ps -u robotic_dog -o pid=,args= | grep -v grep | grep -E "python -u -m source.train --run_name" | grep -v "timeout" | awk '{print $1}'); do
    tr '\0' '\n' < /proc/$p/environ 2>/dev/null | grep -q "^CUDA_VISIBLE_DEVICES=$1$" && n=$((n+1)); done; echo $n; }
A=$(grep "^A_LIST=" $P | cut -d= -f2); B=$(grep "^B_LIST=" $P | cut -d= -f2)
add() { grep -q "^${1%%|*}|" $J || echo "$1" >> $J; }
q() {   # = gpu1_plan3.sh q()
  local K=$1 T=$2 CK=$3 PF=$4; [ "$PF" = - ] && PF=""; PF=${PF:+$PF }
  grep -q "^$K|" $SC/cm_models.txt || echo "$K|$T|contextual_rl|full|$CK" >> $SC/cm_models.txt
  for s in B2 S3 S3t0 ${5:+B2t0}; do
    src=${s/S3t0/S3}; l=$(grep -h "^${src}_PP|" $SC/*.txt | head -1)
    l=$(echo "$l" | awk -F'|' -v id="${s}_$K" -v m="$K" -v pf="$PF" 'BEGIN{OFS="|"} {$1=id; $3=m; $5=pf $5; print}')
    [ $s = S3t0 ] && l=$(echo "$l" | sed "s/W_ONSET=250/W_ONSET=0/")
    add "$l"; done
  if [ -n "${5:-}" ]; then
    add "MIDA_$K|ca|$K|4096|${PF}W_DMASK=grp:$A W_ONSET=250 W_MASK_SEED=11||full"
    add "MIDAt0_$K|ca|$K|4096|${PF}W_DMASK=grp:$A W_ONSET=0 W_MASK_SEED=11||full"
    add "MIDB_$K|ca|$K|4096|${PF}W_DMASK=grp:$B W_ONSET=250 W_MASK_SEED=11||full"
    add "MIDBt0_$K|ca|$K|4096|${PF}W_DMASK=grp:$B W_ONSET=0 W_MASK_SEED=11||full"
    add "MIDN_$K|ca|$K|1024|${PF}W_DMASK=grp:; W_ONSET=250 W_MASK_SEED=11||full"; fi
  echo "S53_PAV_QUEUED $K $T $CK $(date +%m-%d_%H:%M)" >> $ST; wk; }
E="GRAM_FAULT_FAMILY=1 GRAM_FF_MODE=kdead GRAM_HEAD_PEN=1 GRAM_MIRROR_AVG=1"
[ "$(ours_ps 1)" = 0 ] || { echo "S53_PAV_NOT_STARTED GPU1 has our trainings $(date +%m-%d_%H:%M)" >> $ST; exit 1; }
# smoke
( export $E; AR=$(sed "s/--max_iterations 10000/--max_iterations 20/" tmp/pp_args.txt); bash scripts/run_wfam.sh $G $SM 1 $AR >> $ST )
echo "$(date -Is) started $SM (§7.30 smoke, 20 it, GPU$G: $E)" >> $PL; SL=runs/_console/$SM.log; t0=$(date +%s)
until grep -a -q "Learning iteration 19/20" $SL || ! alive $SM || [ $(( $(date +%s) - t0 )) -gt 900 ]; do sleep 10; done; sleep 20
if alive $SM; then
  for p in $(ps -u robotic_dog -o pid=,args= | grep -v grep | grep -- "source.train --run_name $SM " | grep -v timeout | awk '{print $1}'); do
    kill -INT $p && echo "$(date -Is) SIGINT $SM python pid $p (smoke done; cmdline+owner checked by ps -u)" >> $PL; done; sleep 40; fi
tb=$(grep -a -c Traceback $SL); last=$(grep -a "Learning iteration" $SL | tail -1 | grep -o "[0-9]*/" | tr -d /)
bad=$(grep -a "Mean reward:" $SL | awk '{v=$NF} v=="nan" || v=="inf" || v=="-inf" {n++} END {print n+0}')
hp=$(grep -a -c "\[HEADPEN\]" $SL); r1=$(grep -a "\[MAVG\] GRAM_MIRROR_AVG=1" $SL | head -1 | cut -c1-200); ls1=$(grep -a -c "\[LS\]" $SL)
echo "S53_PAV_SMOKE $SM last_it $last tb $tb nonfinite $bad headpen $hp legshare_lines $ls1 | $r1 $(date +%m-%d_%H:%M)" >> $ST
rm -rf $RUNS/*_$SM $I/cache/kit/$SM; echo "$(date -Is) deleted $SM run dir" >> $PL
[ "$tb" = 0 ] && [ "$last" = 19 ] && [ "$bad" = 0 ] && [ "$hp" != 0 ] && [ -n "$r1" ] && [ "$ls1" = 0 ] || { echo "S53_PAV_SMOKE_FAILED $(date +%m-%d_%H:%M)" >> $ST; exit 1; }
# run
( export $E GRAM_SAVE_EVERY=2500; AR=$(cat tmp/pp_args.txt); bash scripts/run_wfam.sh $G $T 24 $AR >> $ST )
echo "$(date -Is) started $T (§7.30, $E, 10000 it from scratch, save every 2500, GPU$G alone)" >> $PL
echo "S53_PAV_TRAIN_START $T gpu$G $(date +%m-%d_%H:%M)" >> $ST
sleep 200; L=runs/_console/$T.log; d=$(ls -d $RUNS/*_$T | tail -1)
grep -a -q Traceback $L && { sleep 30; alive $T || { echo "S53_PAV_STOPPED traceback at start $(date +%m-%d_%H:%M)" >> $ST; exit 1; }; }
for x in "model_2500.pt PAV25 -" "model_5000.pt PAV50 full" "model_7500.pt PAV75 -" "model_9999.pt PAV100 full"; do
  set -- $x
  until [ -f $d/$1 ] || ! alive $T; do sleep 120; done
  [ -f $d/$1 ] || break
  sleep 90; q $2 $T $1 GRAM_MIRROR_AVG=1 $([ $3 = full ] && echo full); done
while alive $T; do sleep 120; done
echo "S53_PAV_TRAINED $T $(ls $d | grep '^model_[0-9]*.pt$' | sort -t_ -k2 -n | tail -1) tb=$(grep -a -c Traceback $L) $(date +%m-%d_%H:%M)" >> $ST
