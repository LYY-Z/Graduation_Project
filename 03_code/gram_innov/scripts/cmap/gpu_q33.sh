#!/bin/bash
# 12-11 §7.47 E3 slot C after C1c (go2w_pkSc_s1): PAVr = PAV recipe (gpu1_pav.sh: tmp/pp_args.txt, contextual_rl, seed 1, from scratch,
# GRAM_FAULT_FAMILY=1 GRAM_FF_MODE=kdead GRAM_HEAD_PEN=1 GRAM_MIRROR_AVG=1) + ReLimb's two stated items: GRAM_SIGMA_TIE=1 (paired joints
# share sigma) and GRAM_CRITIC_PRIV=1 (privileged critic). 10000 it, save every 2500. Smoke 20 it first.
# Evals (prefix GRAM_MIRROR_AVG=1 GRAM_SIGMA_TIE=1 GRAM_CRITIC_PRIV=1): PAVr25 = B2, S3, S3t0 (as PAV25); PAVr100 = D720b, D720a,
# D720bTB, D720aTB, B2, S3 (args copied from the PAV100 jobs). Status S84_*. Usage: gpu_q33.sh run <gpu>
I=/data3/robotic_dog/lyy_ws/gram_innov; RUNS=$I/runs/unitree_go2w_custom; SC=$I/scripts/cmap; ST=$I/logs_console/sp_status.log; J=$SC/ca_jobs_ppshare.txt
PL=logs_console/PAUSED_FOR_USER.txt; T=go2w_pphpavr_s1; SM=go2w_pphpavr_smoke
cd $I
alive() { ps -u robotic_dog -o args= | grep -v grep | grep -q -- "--run_name $1 "; }
wk() { ps -u robotic_dog -o args= | grep -v grep | grep -q "ca_worker.sh 1 pshw1 " || \
         setsid nohup bash $SC/ca_worker.sh 1 pshw1 $J > /dev/null 2>&1 < /dev/null & }
ours_ps() { local n=0; for p in $(ps -u robotic_dog -o pid=,args= | grep -v grep | grep -E "python -u (-m source.train|\S*train_moe_ft.py) --run_name" | grep -v "timeout" | grep -v "max_iterations 0" | awk '{print $1}'); do
    tr '\0' '\n' < /proc/$p/environ 2>/dev/null | grep -q "^CUDA_VISIBLE_DEVICES=$1$" && n=$((n+1)); done; echo $n; }
add() { grep -q "^${1%%|*}|" $J || echo "$1" >> $J; }
sigint() { for p in $(ps -u robotic_dog -o pid=,args= | grep -v grep | grep -- "source.train --run_name $1 " | grep -v timeout | awk '{print $1}'); do
    kill -INT $p && echo "$(date -Is) SIGINT $1 python pid $p ($2; cmdline+owner checked by ps -u)" >> $PL; done; }
PF="GRAM_MIRROR_AVG=1 GRAM_SIGMA_TIE=1 GRAM_CRITIC_PRIV=1"
qe() {   # qe <key> <ckpt> <spec...>: copy the PAV100 (or PAV25) job line of each spec, swap key/model, prefix the two new switches
  local K=$1 CK=$2; shift 2
  grep -q "^$K|" $SC/cm_models.txt || echo "$K|$T|contextual_rl|full|$CK" >> $SC/cm_models.txt
  for s in "$@"; do
    src=PAV100; [ $s = S3t0 ] && src=PAV25
    l=$(grep -h "^${s}_${src}|" $J | head -1); [ -n "$l" ] || { echo "S84_NOJOB ${s}_${src}" >> $ST; continue; }
    l=$(echo "$l" | awk -F'|' -v id="${s}_$K" -v m="$K" 'BEGIN{OFS="|"} {$1=id; $3=m; sub(/GRAM_MIRROR_AVG=1 ?/, "", $5); $5="GRAM_MIRROR_AVG=1 GRAM_SIGMA_TIE=1 GRAM_CRITIC_PRIV=1 " $5; print}')
    add "$l"; done
  echo "S84_QUEUED $K $CK $* $(date +%m-%d_%H:%M)" >> $ST; wk; }
G=${2:-}
[ "${1:-}" = run ] && [ -n "$G" ] || { echo "dry: cnt0=$(ours_ps 0) cnt1=$(ours_ps 1) C1c alive $(alive go2w_pkSc_s1 && echo y || echo n)"; exit 0; }
while alive go2w_pkSc_s1; do sleep 120; done; sleep 60
E="GRAM_FAULT_FAMILY=1 GRAM_FF_MODE=kdead GRAM_HEAD_PEN=1 $PF"
[ "$(ours_ps $G)" -le 1 ] || { echo "S84_NOT_STARTED GPU$G has 2 of ours $(date +%m-%d_%H:%M)" >> $ST; exit 1; }
( export $E; AR=$(sed "s/--max_iterations 10000/--max_iterations 20/" tmp/pp_args.txt); bash scripts/run_wfam.sh $G $SM 1 $AR >> $ST )
echo "$(date -Is) started $SM (§7.47 E3 smoke, 20 it, GPU$G: $E)" >> $PL; SL=runs/_console/$SM.log; t0=$(date +%s)
until grep -a -q "Learning iteration 19/20" $SL || ! alive $SM || [ $(( $(date +%s) - t0 )) -gt 900 ]; do sleep 10; done; sleep 20
alive $SM && { sigint $SM "smoke done"; sleep 40; }
tb=$(grep -a -c Traceback $SL); last=$(grep -a "Learning iteration" $SL | tail -1 | grep -o "[0-9]*/" | tr -d /)
bad=$(grep -a "Mean reward:" $SL | awk '{v=$NF} v=="nan" || v=="inf" || v=="-inf" {n++} END {print n+0}')
hp=$(grep -a -c "\[HEADPEN\]" $SL); ma=$(grep -a -c "\[MAVG\] GRAM_MIRROR_AVG=1" $SL); st=$(grep -a "\[STIE\]" $SL | head -1 | cut -c1-200)
cp=$(grep -a -c "\[CPRIV\]" $SL); ls1=$(grep -a -c "\[LS\]" $SL); cin=$(grep -a -A1 "Context Critic MLP" $SL | grep -o "in_features=[0-9]*" | head -1)
ain=$(grep -a -A1 "Context Actor MLP" $SL | grep -o "in_features=[0-9]*" | head -1)
echo "S84_SMOKE $SM last_it $last tb $tb nonfinite $bad headpen $hp mavg $ma cpriv $cp legshare_lines $ls1 actor $ain critic $cin | $st $(date +%m-%d_%H:%M)" >> $ST
rm -rf $RUNS/*_$SM $I/cache/kit/$SM; echo "$(date -Is) deleted $SM run dir" >> $PL
[ "$tb" = 0 ] && [ "$last" = 19 ] && [ "$bad" = 0 ] && [ "$hp" != 0 ] && [ "$ma" != 0 ] && [ "$cp" != 0 ] && [ -n "$st" ] && [ "$ls1" = 0 ] \
  && [ "$ain" = in_features=61 ] && [ "$cin" = in_features=64 ] || { echo "S84_SMOKE_FAILED $(date +%m-%d_%H:%M)" >> $ST; exit 1; }
[ "$(ours_ps $G)" -le 1 ] || { echo "S84_NOT_STARTED GPU$G has 2 of ours after smoke $(date +%m-%d_%H:%M)" >> $ST; exit 1; }
( export $E GRAM_SAVE_EVERY=2500; AR=$(cat tmp/pp_args.txt); bash scripts/run_wfam.sh $G $T 24 $AR >> $ST )
echo "$(date -Is) started $T (§7.47 E3 PAVr, $E, 10000 it from scratch, save every 2500, GPU$G)" >> $PL
echo "S84_TRAIN_START $T gpu$G $(date +%m-%d_%H:%M)" >> $ST
sleep 240; L=runs/_console/$T.log; d=$(ls -d $RUNS/*_$T | tail -1)
grep -a -q Traceback $L && { sleep 30; alive $T || { echo "S84_STOPPED traceback at start $(date +%m-%d_%H:%M)" >> $ST; exit 1; }; }
echo "S84_CHECK $T $(grep -a 'Learning iteration' $L | tail -1 | tr -s ' ') stie $(grep -a -c '\[STIE\]' $L) cpriv $(grep -a -c '\[CPRIV\]' $L) $(date +%m-%d_%H:%M)" >> $ST
until [ -f $d/model_2500.pt ] || ! alive $T; do sleep 120; done
[ -f $d/model_2500.pt ] && { sleep 90; qe PAVr25 model_2500.pt B2 S3 S3t0; }
until [ -f $d/model_9999.pt ] || ! alive $T; do sleep 120; done
while alive $T; do sleep 120; done
echo "S84_TRAINED $T $(ls $d | grep '^model_[0-9]*.pt$' | sort -t_ -k2 -n | tail -1) tb=$(grep -a -c Traceback $L) $(date +%m-%d_%H:%M)" >> $ST
[ -f $d/model_9999.pt ] && qe PAVr100 model_9999.pt D720b D720a D720bTB D720aTB B2 S3
echo "S84_END $(date +%m-%d_%H:%M)" >> $ST
