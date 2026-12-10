#!/bin/bash
# 12-09 22:30 GPU1 plan v3 (coordinator 22:30). State when started: pphpaugfix stopped by the divergence rule (22:15),
# go2w_mid64hpavg_s1 running on GPU1 (started 22:15 by gpu1_plan2.sh, its mid64var_run.sh subshell keeps queuing MAV5k).
#  1. go2w_mid64hpml_s1 (GRAM_MIRROR_LOSS=4.0) now, next to avg: smoke, run. Mirror-loss rule (coordinator 22:30): reference R =
#     the same metric on plain mid64hp model_2500 (results/ca/diag_d3_2500.json, scripts/cmap/diag_sym.py d3); "working" if the
#     logged [MLOSS] value at it 1000 AND at it 2500 is <= R / 3; otherwise tmp/ml40_go is written (at the first failing check).
#  2. slot queue on GPU1 (each item starts when GPU1 has <= 1 of our trainings; a pending ml40 takes the slot first):
#     go2w_pphpsharecur_s1, go2w_pphpcur_s1 (smoke first), then the full-scale pphp + ml / avg (needs tmp/fs_pick).
# ml40 = go2w_mid64hpml40_s1 (GRAM_MIRROR_LOSS=40, same code as ml), claimed once via mkdir tmp/ml40_claim by whichever GPU plan
# finds a free slot first (never a third run on one GPU).
I=/data3/robotic_dog/lyy_ws/gram_innov; RUNS=$I/runs/unitree_go2w_custom; SC=$I/scripts/cmap; ST=$I/logs_console/sp_status.log; J=$SC/ca_jobs_ppshare.txt
P=$I/results/ca/mid64_pick.txt; G=1; PL=logs_console/PAUSED_FOR_USER.txt
cd $I
alive() { ps -u robotic_dog -o args= | grep -v grep | grep -q -- "--run_name $1 "; }
wk() { ps -u robotic_dog -o args= | grep -v grep | grep -q "ca_worker.sh 1 pshw1 " || \
         setsid nohup bash $SC/ca_worker.sh 1 pshw1 $J > /dev/null 2>&1 < /dev/null & }
ours_gpu() { nvidia-smi --query-compute-apps=pid --format=csv,noheader -i $1 | while read -r p; do
      tr '\0' ' ' < /proc/$p/cmdline 2>/dev/null | grep -E -q "lyy_ws.*(source.train|train_moe_ft)" && echo x; done | wc -l; }
A=$(grep "^A_LIST=" $P | cut -d= -f2); B=$(grep "^B_LIST=" $P | cut -d= -f2)
add() { grep -q "^${1%%|*}|" $J || echo "$1" >> $J; }
q() {   # q <key> <run tag> <ckpt> <prefix or -> [full]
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
  echo "S41_G1_QUEUED $K $T $CK $(date +%m-%d_%H:%M)" >> $ST; wk; }
smoke() {   # smoke <tag> <env assignments> <required regex 1> <required regex 2 or ->   (pp_args recipe)
  local SM=$1; SL=runs/_console/$1.log
  ( export $2; AR=$(sed "s/--max_iterations 10000/--max_iterations 20/" tmp/pp_args.txt); bash scripts/run_wfam.sh $G $SM 1 $AR >> $ST )
  echo "$(date -Is) started $SM (smoke, 20 it, GPU$G: $2)" >> $PL; local t0=$(date +%s)
  until grep -a -q "Learning iteration 19/20" $SL || ! alive $SM || [ $(( $(date +%s) - t0 )) -gt 900 ]; do sleep 10; done; sleep 20
  if alive $SM; then
    for p in $(ps -u robotic_dog -o pid=,args= | grep -v grep | grep -- "source.train --run_name $SM " | grep -v timeout | awk '{print $1}'); do
      kill -INT $p && echo "$(date -Is) SIGINT $SM python pid $p (smoke done / validation phase; cmdline+owner checked by ps -u)" >> $PL; done
    sleep 40; fi
  local tb=$(grep -a -c Traceback $SL) last=$(grep -a "Learning iteration" $SL | tail -1 | grep -o "[0-9]*/" | tr -d /)
  local bad=$(grep -a "Mean reward:" $SL | awk '{v=$NF} v=="nan" || v=="inf" || v=="-inf" {n++} END {print n+0}')
  local hp=$(grep -a -c "\[HEADPEN\]" $SL) r1=$(grep -a -E "$3" $SL | head -1 | cut -c1-200) r2=""
  [ "$4" != - ] && r2=$(grep -a -E "$4" $SL | head -1 | cut -c1-200)
  echo "S41_G1_SMOKE $SM last_it $last tb $tb nonfinite $bad headpen $hp | $r1 | $r2 $(date +%m-%d_%H:%M)" >> $ST
  rm -rf $RUNS/*_$SM $I/cache/kit/$SM; echo "$(date -Is) deleted $SM run dir" >> $PL
  [ "$tb" = 0 ] && [ "$last" = 19 ] && [ "$bad" = 0 ] && [ "$hp" != 0 ] && [ -n "$r1" ] && { [ "$4" = - ] || [ -n "$r2" ]; }; }
launch() {   # launch <tag> <env assignments> <iterations>  (pp_args recipe; caller has checked the slot)
  ( export $2 GRAM_SAVE_EVERY=2500; AR=$(sed "s/--max_iterations 10000/--max_iterations $3/" tmp/pp_args.txt)
    bash scripts/run_wfam.sh $G $1 20 $AR >> $ST )
  echo "$(date -Is) started $1 ($2, $3 it, GPU$G, <= 1 other training of ours)" >> $PL
  echo "S41_G1_TRAIN_START $1 gpu$G $(date +%m-%d_%H:%M)" >> $ST; sleep 150; }
lastck() { ls $1 | grep "^model_[0-9]*.pt$" | sort -t_ -k2 -n | tail -1; }
ml40() {   # start the coefficient-40 run on GPU $1 if it is pending and not yet claimed; returns 0 if started
  [ -f tmp/ml40_go ] && mkdir tmp/ml40_claim 2> /dev/null || return 1
  echo "$(date -Is) ml40 claimed by gpu$1 plan" >> $PL
  ( G_OVR=$1 WAIT_MAX=1 bash $SC/mid64var_run.sh run go2w_mid64hpml40_s1 MM40 "GRAM_MIRROR_LOSS=40" "\[MLOSS\] GRAM_MIRROR_LOSS=" ) &
  sleep 150; return 0; }
slot() { while true; do [ "$(ours_gpu $G)" -le 1 ] && { ml40 $G || return 0; }; sleep 60; done; }
echo "S47_G1_PLAN3_START $(date +%m-%d_%H:%M)" >> $ST
CF=$(head -1 tmp/ml_coeff.txt | tr -d ' \n')
# ---- 1. ml next to avg
if G_OVR=1 bash $SC/mid64var_run.sh smoke go2w_mid64hpml_s1 MML "GRAM_MIRROR_LOSS=$CF" "\[MLOSS\] GRAM_MIRROR_LOSS="; then
  ( G_OVR=1 WAIT_MAX=1 bash $SC/mid64var_run.sh run go2w_mid64hpml_s1 MML "GRAM_MIRROR_LOSS=$CF" "\[MLOSS\] GRAM_MIRROR_LOSS="
    echo "S47_G1 ml ended $(date +%m-%d_%H:%M)" >> $ST ) &
  ( L=runs/_console/go2w_mid64hpml_s1.log; sleep 600
    for K in 1000 2500; do
      until grep -a -q "\[MLOSS\] it $K:" $L || ! alive go2w_mid64hpml_s1; do sleep 60; done
      until [ -f results/ca/diag_d3_2500.json ]; do sleep 60; done
      R=$(python3 -c "import json;print(json.load(open('results/ca/diag_d3_2500.json'))['mirror_metric_mean'])")
      R5=$(python3 -c "import json;print(json.load(open('results/ca/diag_d3_5000.json'))['mirror_metric_mean'])" 2> /dev/null || echo NA)
      v=$(grep -a "\[MLOSS\] it $K:" $L | head -1 | awk '{print $NF}')
      ok=$(python3 -c "print('working' if '$v' and float('$v') <= float('$R') / 3 else 'NOT_working')" 2> /dev/null || echo NOT_working)
      echo "S47_MLOSS_RULE it $K: ml mirror loss $v | plain mid64hp reference model_2500 $R (threshold R/3 $(python3 -c "print(round(float('$R')/3, 5))")), model_5000 $R5 -> $ok $(date +%m-%d_%H:%M)" >> $ST
      if [ "$ok" != working ]; then touch tmp/ml40_go; echo "$(date -Is) wrote tmp/ml40_go (S7.24 rule failed at it $K)" >> $PL; echo "S47_ML40_TRIGGERED at it $K $(date +%m-%d_%H:%M)" >> $ST; break; fi
    done ) &
else echo "S41_G1_SMOKE_FAILED ml: skipped $(date +%m-%d_%H:%M)" >> $ST; fi
sleep 300
# ---- 2. slot queue
ES="GRAM_FAULT_FAMILY=1 GRAM_FF_MODE=kdead GRAM_HEAD_PEN=1 GRAM_LEGSHARE=1 GRAM_FF_H2E=1 GRAM_FF_H2E_END=2500"
EC="GRAM_FAULT_FAMILY=1 GRAM_FF_MODE=kdead GRAM_HEAD_PEN=1 GRAM_FF_H2E=1 GRAM_FF_H2E_END=2500"
fin() {   # fin <tag> <key> <prefix or ->
  local L=runs/_console/$1.log d=$(ls -d $RUNS/*_$1 | tail -1)
  while alive $1; do sleep 120; done; sleep 30; local ck=$(lastck $d)
  echo "S41_G1_TRAINED $1 $ck tb=$(grep -a -c Traceback $L) | $(grep -a '\[H2E\]' $L | sed -n '1p;6p;$p' | tr '\n' ' ') $(date +%m-%d_%H:%M)" >> $ST
  [ "$ck" = model_4999.pt ] && q $2 $1 $ck $3 full; }
slot; launch go2w_pphpsharecur_s1 "$ES" 5000; fin go2w_pphpsharecur_s1 PHC50 GRAM_LEGSHARE=1 &
slot
if smoke go2w_pphpcur_smoke "$EC" "\[H2E\] it~0: lam 0.000 .*0.000 / 0.000 / 0.000 / 0.500 / 0.500" - && \
   ! grep -a -q "\[LS\]" runs/_console/go2w_pphpcur_smoke.log; then
  slot; launch go2w_pphpcur_s1 "$EC" 5000; fin go2w_pphpcur_s1 PPC50 - &
else echo "S41_G1_SMOKE_FAILED pphpcur: skipped $(date +%m-%d_%H:%M)" >> $ST; fi
# ---- 3. full scale pphp + ml or avg
until [ -f tmp/fs_pick ]; do sleep 60; done
PK=$(head -1 tmp/fs_pick | awk '{print $1}')
if [ "$PK" = ml ] || [ "$PK" = avg ]; then
  if [ $PK = ml ]; then T=go2w_pphpml_s1; K=PML50; EF="GRAM_MIRROR_LOSS=$(head -1 tmp/fs_pick | awk '{print $2}')"; PF=-; RX="\[MLOSS\] GRAM_MIRROR_LOSS="
  else T=go2w_pphpavg_s1; K=PAV50; EF="GRAM_MIRROR_AVG=1"; PF=GRAM_MIRROR_AVG=1; RX="\[MAVG\] GRAM_MIRROR_AVG=1"; fi
  E="GRAM_FAULT_FAMILY=1 GRAM_FF_MODE=kdead GRAM_HEAD_PEN=1 $EF"
  slot
  if smoke ${T%_s1}_smoke "$E" "$RX" -; then
    slot; launch $T "$E" 5000; L=runs/_console/$T.log; d=$(ls -d $RUNS/*_$T | tail -1)
    while alive $T; do sleep 120; done; sleep 30; ck=$(lastck $d)
    echo "S41_G1_TRAINED $T $ck tb=$(grep -a -c Traceback $L) $(date +%m-%d_%H:%M)" >> $ST
    [ "$ck" = model_4999.pt ] && q $K $T $ck $PF full
  else echo "S41_G1_SMOKE_FAILED $T $(date +%m-%d_%H:%M)" >> $ST; fi
else echo "S47_G1 full-scale stage skipped: $(head -1 tmp/fs_pick) $(date +%m-%d_%H:%M)" >> $ST; fi
wait
echo "S47_G1_PLAN3_DONE $(date +%m-%d_%H:%M)" >> $ST
