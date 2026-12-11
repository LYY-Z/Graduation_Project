#!/bin/bash
# 12-11 §7.47 E4 slot D after the X1 chain (gpu_q32.sh): PANo = PAN recipe (gpu_q16.sh: tmp/pp_args.txt, contextual_rl, seed 1,
# from scratch, GRAM_FAULT_FAMILY=1 GRAM_FF_MODE=kdead GRAM_HEAD_PEN=1 GRAM_LEGSHARE=1 GRAM_PAN=1) with the two TOPPO components as in
# the official code: GRAM_PAN_LN=0 (no hook LayerNorm) + GRAM_PAN_OFFICIAL=1 (per-minibatch per-task normalisation; critic
# Linear(bias=False) -> LayerNorm(affine) -> ELU). 5000 it, save every 2500. Smoke 20 it first.
# Evals (prefix GRAM_LEGSHARE=1 GRAM_PAN_OFFICIAL=1): PANo25 = B2; PANo50 = B2, S3, S3t0, B2t0 (args copied from the PAN50 jobs).
# Rule: pan_rule.py PHS50 PANo50 (= the §7.38 rule). Status S86_*. Usage: gpu_q34.sh run <gpu>
I=/data3/robotic_dog/lyy_ws/gram_innov; RUNS=$I/runs/unitree_go2w_custom; SC=$I/scripts/cmap; ST=$I/logs_console/sp_status.log; J=$SC/ca_jobs_ppshare.txt
PL=logs_console/PAUSED_FOR_USER.txt; T=go2w_pano_s1; SM=go2w_pano_smoke; PY=/data3/robotic_dog/lyy_ws/gram_compatibility/envs/lyy_gram_smoke_py311/bin/python
cd $I
alive() { ps -u robotic_dog -o args= | grep -v grep | grep -q -- "--run_name $1 "; }
wk() { ps -u robotic_dog -o args= | grep -v grep | grep -q "ca_worker.sh 1 pshw1 " || \
         setsid nohup bash $SC/ca_worker.sh 1 pshw1 $J > /dev/null 2>&1 < /dev/null & }
ours_ps() { local n=0; for p in $(ps -u robotic_dog -o pid=,args= | grep -v grep | grep -E "python -u (-m source.train|\S*train_moe_ft.py) --run_name" | grep -v "timeout" | grep -v "max_iterations 0" | awk '{print $1}'); do
    tr '\0' '\n' < /proc/$p/environ 2>/dev/null | grep -q "^CUDA_VISIBLE_DEVICES=$1$" && n=$((n+1)); done; echo $n; }
add() { grep -q "^${1%%|*}|" $J || echo "$1" >> $J; }
sigint() { for p in $(ps -u robotic_dog -o pid=,args= | grep -v grep | grep -- "source.train --run_name $1 " | grep -v timeout | awk '{print $1}'); do
    kill -INT $p && echo "$(date -Is) SIGINT $1 python pid $p ($2; cmdline+owner checked by ps -u)" >> $PL; done; }
qe() {   # qe <key> <ckpt> <spec...>
  local K=$1 CK=$2; shift 2
  grep -q "^$K|" $SC/cm_models.txt || echo "$K|$T|contextual_rl|full|$CK" >> $SC/cm_models.txt
  for s in "$@"; do
    l=$(grep -h "^${s}_PAN50|" $J | head -1); [ -n "$l" ] || { echo "S86_NOJOB ${s}_PAN50" >> $ST; continue; }
    l=$(echo "$l" | awk -F'|' -v id="${s}_$K" -v m="$K" 'BEGIN{OFS="|"} {$1=id; $3=m; sub(/GRAM_LEGSHARE=1 ?/, "", $5); $5="GRAM_LEGSHARE=1 GRAM_PAN_OFFICIAL=1 " $5; print}')
    add "$l"; done
  echo "S86_QUEUED $K $CK $* $(date +%m-%d_%H:%M)" >> $ST; wk; }
G=${2:-}
[ "${1:-}" = run ] && [ -n "$G" ] || { echo "dry: cnt0=$(ours_ps 0) cnt1=$(ours_ps 1) q32 alive $(ps -u robotic_dog -o args= | grep -v grep | grep -c 'gpu_q32.sh run')"; exit 0; }
while ps -u robotic_dog -o args= | grep -v grep | grep -q "gpu_q32.sh run"; do sleep 120; done; sleep 60
E="GRAM_FAULT_FAMILY=1 GRAM_FF_MODE=kdead GRAM_HEAD_PEN=1 GRAM_LEGSHARE=1 GRAM_PAN=1 GRAM_PAN_LN=0 GRAM_PAN_OFFICIAL=1"
[ "$(ours_ps $G)" -le 1 ] || { echo "S86_NOT_STARTED GPU$G has 2 of ours $(date +%m-%d_%H:%M)" >> $ST; exit 1; }
( export $E; AR=$(sed "s/--max_iterations 10000/--max_iterations 20/" tmp/pp_args.txt); bash scripts/run_wfam.sh $G $SM 1 $AR >> $ST )
echo "$(date -Is) started $SM (§7.47 E4 smoke, 20 it, GPU$G: $E)" >> $PL; SL=runs/_console/$SM.log; t0=$(date +%s)
until grep -a -q "Learning iteration 19/20" $SL || ! alive $SM || [ $(( $(date +%s) - t0 )) -gt 900 ]; do sleep 10; done; sleep 20
alive $SM && { sigint $SM "smoke done"; sleep 40; }
tb=$(grep -a -c Traceback $SL); last=$(grep -a "Learning iteration" $SL | tail -1 | grep -o "[0-9]*/" | tr -d /)
bad=$(grep -a "Mean reward:" $SL | awk '{v=$NF} v=="nan" || v=="inf" || v=="-inf" {n++} END {print n+0}')
hp=$(grep -a -c "\[HEADPEN\]" $SL); ls1=$(grep -a -c "\[LS\] GRAM_LEGSHARE=1" $SL); pa=$(grep -a "\[PAN\] GRAM_PAN=1" $SL | head -1 | grep -o "critic LayerNorm [A-Za-z]* on [0-9]*")
po=$(grep -a -c "\[PANO\]" $SL); nln=$(grep -a -A12 "\[PANO\]" $SL | grep -c "LayerNorm((")
nb=$(grep -a -A12 "\[PANO\]" $SL | grep -c "bias=False"); p1=$(grep -a "\[PAN\] it 0:" $SL | head -1 | cut -c1-200)
echo "S86_SMOKE $SM last_it $last tb $tb nonfinite $bad headpen $hp ls $ls1 | $pa | pano $po layernorms $nln biasfalse $nb | $p1 $(date +%m-%d_%H:%M)" >> $ST
rm -rf $RUNS/*_$SM $I/cache/kit/$SM; echo "$(date -Is) deleted $SM run dir" >> $PL
[ "$tb" = 0 ] && [ "$last" = 19 ] && [ "$bad" = 0 ] && [ "$hp" != 0 ] && [ "$ls1" != 0 ] && [ "$pa" = "critic LayerNorm False on 0" ] && [ "$po" != 0 ] \
  && [ "$nln" = 3 ] && [ "$nb" = 3 ] && [ -n "$p1" ] || { echo "S86_SMOKE_FAILED $(date +%m-%d_%H:%M)" >> $ST; exit 1; }
[ "$(ours_ps $G)" -le 1 ] || { echo "S86_NOT_STARTED GPU$G has 2 of ours after smoke $(date +%m-%d_%H:%M)" >> $ST; exit 1; }
( export $E GRAM_SAVE_EVERY=2500; AR=$(sed "s/--max_iterations 10000/--max_iterations 5000/" tmp/pp_args.txt); bash scripts/run_wfam.sh $G $T 24 $AR >> $ST )
echo "$(date -Is) started $T (§7.47 E4 PANo, $E, 5000 it from scratch, GPU$G)" >> $PL; echo "S86_TRAIN_START $T gpu$G $(date +%m-%d_%H:%M)" >> $ST
sleep 240; L=runs/_console/$T.log; d=$(ls -d $RUNS/*_$T | tail -1)
grep -a -q Traceback $L && { sleep 30; alive $T || { echo "S86_STOPPED traceback at start $(date +%m-%d_%H:%M)" >> $ST; exit 1; }; }
echo "S86_CHECK $T $(grep -a 'Learning iteration' $L | tail -1 | tr -s ' ') pano $(grep -a -c '\[PANO\]' $L) $(date +%m-%d_%H:%M)" >> $ST
until [ -f $d/model_2500.pt ] || ! alive $T; do sleep 120; done
[ -f $d/model_2500.pt ] && { sleep 90; qe PANo25 model_2500.pt B2; }
while alive $T; do sleep 120; done
ck=$(ls $d | grep '^model_[0-9]*.pt$' | sort -t_ -k2 -n | tail -1)
echo "S86_TRAINED $T $ck tb=$(grep -a -c Traceback $L) | $(grep -a '\[PAN\] it' $L | tail -1 | cut -c1-300) $(date +%m-%d_%H:%M)" >> $ST
[ "$ck" = model_4999.pt ] && { qe PANo50 model_4999.pt B2 S3 S3t0 B2t0
  until [ -f results/ca/B2_PANo50.json ] && [ -f results/ca/S3_PANo50.json ]; do sleep 120; done; sleep 30
  echo "S86_RULE $($PY $SC/pan_rule.py PHS50 PANo50 2>&1 | tail -1) $(date +%m-%d_%H:%M)" >> $ST; }
echo "S86_END $(date +%m-%d_%H:%M)" >> $ST
