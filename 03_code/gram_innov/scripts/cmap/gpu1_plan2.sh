#!/bin/bash
# 12-09 22:10 GPU1 plan v2 (coordinator decision after the augmentation failures; replaces gpu1_plan.sh, which was still waiting):
#  0. go2w_pphpaugfix_s1 (§7.22) as before (smoke, train, health lines 800 / 2500, pause after model_5000 + PAF50 evals), watched
#     closely: stopped for good (SIGINT, logged, no restart) on the divergence rule written in §7.22 before results:
#     Traceback or non-finite reward, or (after it 50) >= 50 % of the last 50 surrogate values > 0, or (after it 200) the mean value
#     loss of the last 50 its > 0.2 (plain pphp: surrogate > 0 in <= 1 % of its, value loss <= 0.05 after it 500).
#  1. go2w_mid64hpavg_s1 (§7.23) and go2w_mid64hpml_s1 (§7.24, GRAM_MIRROR_LOSS=4.0) side by side; mirror-loss check at it 1000.
#  2. go2w_pphpsharecur_s1 + go2w_pphpcur_s1 side by side (§7.26).
#  3. go2w_mid64hpml4_s1 (§7.28 v2: mirror loss over {M, S, MS}, GRAM_MIRROR_LOSS_GROUP=4) - only once tmp/ml4_ready exists.
#  4. full scale pphp + the better of ml / avg (decision file tmp/fs_pick: "ml", "avg" or "skip <reason>", written by me).
# No resume of pphpaugfix (not in the new order). Queue order is kept by qprio.py.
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
smoke() {   # smoke <tag> <env assignments> <required regex 1> <required regex 2 or ->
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
train() {   # train <tag> <env assignments> <iterations> [max ours already on GPU]
  local T=$1 E=$2 N=$3 W=${4:-0}
  until [ "$(ours_gpu $G)" -le $W ]; do sleep 60; done
  ( export $E GRAM_SAVE_EVERY=2500; AR=$(sed "s/--max_iterations 10000/--max_iterations $N/" tmp/pp_args.txt)
    bash scripts/run_wfam.sh $G $T 20 $AR >> $ST )
  echo "$(date -Is) started $T ($E, $N it, GPU$G)" >> $PL
  echo "S41_G1_TRAIN_START $T gpu$G $(date +%m-%d_%H:%M)" >> $ST; sleep 120; }
hl() { local L=runs/_console/$1.log
  echo "S41_G1_H$2 $1 $(grep -a -A40 "Learning iteration $(( $2 + 1 ))/" $L | grep -a -E 'Mean episode length|Surrogate loss|Value function loss|Mean action noise std' | tr -s ' ' | tr '\n' ';') | $(grep -a '\[SYM\] it ' $L | tail -3 | sed 's/.*mean //' | tr '\n' ' ') | tb=$(grep -a -c Traceback $L) $(date +%m-%d_%H:%M)" >> $ST; }
lastck() { ls $1 | grep "^model_[0-9]*.pt$" | sort -t_ -k2 -n | tail -1; }
stopit() {   # stopit <tag> <reason>
  for p in $(ps -u robotic_dog -o pid=,args= | grep -v grep | grep -- "source.train --run_name $1 " | grep -v timeout | awk '{print $1}'); do
    kill -INT $p && echo "$(date -Is) SIGINT $1 python pid $p ($2; cmdline+owner checked)" >> $PL; done
  for i in $(seq 30); do alive $1 || break; sleep 10; done; }
div() {   # div <log>: prints a reason if the §7.22 divergence rule fires, else nothing
  local L=$1 n=$(grep -a -c "Surrogate loss" $1)
  [ "$(grep -a -c Traceback $L)" != 0 ] && { echo "Traceback"; return; }
  grep -a "Mean reward:" $L | awk '{v=$NF} v=="nan" || v=="inf" || v=="-inf" {f=1} END {if (f) print "non-finite reward"}'
  [ $n -ge 50 ] && grep -a "Surrogate loss" $L | tail -50 | awk '{if ($NF > 0) p++} END {if (p >= 25) printf "surrogate > 0 in %d of the last 50 its\n", p}'
  [ $n -ge 200 ] && grep -a "Value function loss" $L | tail -50 | awk '{s += $NF} END {if (s / 50 > 0.2) printf "value loss mean %.3f over the last 50 its\n", s / 50}'; }
echo "S45_G1_PLAN2_START $(date +%m-%d_%H:%M)" >> $ST
until ! alive go2w_mid256hp_s1 && ! alive go2w_mid256hpshare_s1 && [ $(grep -c "S33_M2H_TRAINED" $ST) -ge 2 ]; do sleep 60; done
until [ "$(ours_gpu $G)" = 0 ]; do sleep 60; done
# ---- 0. pphpaugfix to 5000 (pause) with the divergence watch
EP="GRAM_FAULT_FAMILY=1 GRAM_FF_MODE=kdead GRAM_HEAD_PEN=1 GRAM_SYM_AUG=1 GRAM_SYM_AUG_ISFIX=1"
T=go2w_pphpaugfix_s1
if smoke go2w_pphpaugfix_smoke "$EP" "\[SYM-ISFIX\]" "\[SYM\] first minibatch before any step \(ISFIX 1\)"; then
  train $T "$EP" 10000; L=runs/_console/$T.log; d=$(ls -d $RUNS/*_$T | tail -1); h8=0; h25=0; why=""
  while alive $T && [ ! -f $d/model_5000.pt ]; do
    why=$(div $L | head -1); [ -n "$why" ] && break
    [ $h8 = 0 ] && grep -a -q "Learning iteration 801/" $L && { hl $T 800; h8=1; }
    [ $h25 = 0 ] && grep -a -q "Learning iteration 2501/" $L && { hl $T 2500; h25=1; }
    sleep 60; done
  [ -z "$why" ] && why=$(div $L | head -1)
  if [ -n "$why" ]; then
    alive $T && stopit $T "S7.22 divergence rule: $why; not restarted (coordinator 22:05)"
    echo "S41_G1_PAF_DIVERGED $T at $(grep -a 'Learning iteration' $L | tail -1 | grep -o '[0-9]*/' | tr -d /): $why | last surrogates $(grep -a 'Surrogate loss' $L | tail -5 | awk '{print $NF}' | tr '\n' ' ') value $(grep -a 'Value function loss' $L | tail -3 | awk '{print $NF}' | tr '\n' ' ') $(date +%m-%d_%H:%M)" >> $ST
  else
    alive $T && { sleep 30; stopit $T "PAUSE after model_5000.pt as ordered"; }
    echo "S41_G1_PAF_PAUSED $(lastck $d) tb=$(grep -a -c Traceback $L) $(date +%m-%d_%H:%M)" >> $ST
    [ -f $d/model_5000.pt ] && q PAF50 $T model_5000.pt - full
  fi
else echo "S41_G1_SMOKE_FAILED pphpaugfix: skipped $(date +%m-%d_%H:%M)" >> $ST; fi
# ---- 1. avg + ml side by side (64-set recipe)
until [ "$(ours_gpu $G)" = 0 ]; do sleep 60; done
CF=$(head -1 tmp/ml_coeff.txt | tr -d ' \n')
( G_OVR=1 bash $SC/mid64var_run.sh run go2w_mid64hpavg_s1 MAV "GRAM_MIRROR_AVG=1" "\[MAVG\] GRAM_MIRROR_AVG=1" "GRAM_MIRROR_AVG=1"
  echo "S45_G1 avg ended $(date +%m-%d_%H:%M)" >> $ST ) &
sleep 240
if G_OVR=1 bash $SC/mid64var_run.sh smoke go2w_mid64hpml_s1 MML "GRAM_MIRROR_LOSS=$CF" "\[MLOSS\] GRAM_MIRROR_LOSS="; then
  ( G_OVR=1 WAIT_MAX=1 bash $SC/mid64var_run.sh run go2w_mid64hpml_s1 MML "GRAM_MIRROR_LOSS=$CF" "\[MLOSS\] GRAM_MIRROR_LOSS="
    echo "S45_G1 ml ended $(date +%m-%d_%H:%M)" >> $ST ) &
  # mirror-loss check (coordinator 22:05): value at it 1000 vs the initial one; both the it-0 and the it-100 line are reported
  ( L=runs/_console/go2w_mid64hpml_s1.log; sleep 600
    until grep -a -q "\[MLOSS\] it 1000:" $L || ! alive go2w_mid64hpml_s1; do sleep 60; done
    v0=$(grep -a "\[MLOSS\] it 0:" $L | head -1 | awk '{print $NF}'); v1=$(grep -a "\[MLOSS\] it 100:" $L | head -1 | awk '{print $NF}')
    vk=$(grep -a "\[MLOSS\] it 1000:" $L | head -1 | awk '{print $NF}')
    echo "S45_MLOSS_CHECK go2w_mid64hpml_s1 mirror loss it0 $v0 it100 $v1 it1000 $vk | all: $(grep -a '\[MLOSS\] it ' $L | awk '{print $3 $NF}' | tr '\n' ' ') $(date +%m-%d_%H:%M)" >> $ST ) &
else echo "S41_G1_SMOKE_FAILED ml: skipped $(date +%m-%d_%H:%M)" >> $ST; fi
wait
# ---- 2. curriculum pair
ES="GRAM_FAULT_FAMILY=1 GRAM_FF_MODE=kdead GRAM_HEAD_PEN=1 GRAM_LEGSHARE=1 GRAM_FF_H2E=1 GRAM_FF_H2E_END=2500"
EC="GRAM_FAULT_FAMILY=1 GRAM_FF_MODE=kdead GRAM_HEAD_PEN=1 GRAM_FF_H2E=1 GRAM_FF_H2E_END=2500"
fin() {   # fin <tag> <key> <prefix or ->
  local L=runs/_console/$1.log d=$(ls -d $RUNS/*_$1 | tail -1)
  while alive $1; do sleep 120; done; sleep 30; local ck=$(lastck $d)
  echo "S41_G1_TRAINED $1 $ck tb=$(grep -a -c Traceback $L) | $(grep -a '\[H2E\]' $L | sed -n '1p;6p;$p' | tr '\n' ' ') $(date +%m-%d_%H:%M)" >> $ST
  [ "$ck" = model_4999.pt ] && q $2 $1 $ck $3 full; }
CUR_OK=0
if smoke go2w_pphpcur_smoke "$EC" "\[H2E\] it~0: lam 0.000 .*0.000 / 0.000 / 0.000 / 0.500 / 0.500" -; then
  grep -a -q "\[LS\]" runs/_console/go2w_pphpcur_smoke.log && echo "S41_G1_SMOKE_FAILED pphpcur has [LS] $(date +%m-%d_%H:%M)" >> $ST || CUR_OK=1
else echo "S41_G1_SMOKE_FAILED pphpcur: skipped $(date +%m-%d_%H:%M)" >> $ST; fi
train go2w_pphpsharecur_s1 "$ES" 5000
[ $CUR_OK = 1 ] && train go2w_pphpcur_s1 "$EC" 5000 1
fin go2w_pphpsharecur_s1 PHC50 GRAM_LEGSHARE=1 & [ $CUR_OK = 1 ] && fin go2w_pphpcur_s1 PPC50 - & wait
# ---- 3. ml4 (group mirror loss)
until [ -f tmp/ml4_ready ] || [ -f tmp/ml4_skip ]; do sleep 60; done
if [ -f tmp/ml4_ready ]; then
  until [ "$(ours_gpu $G)" = 0 ]; do sleep 60; done
  G_OVR=1 bash $SC/mid64var_run.sh smoke go2w_mid64hpml4_s1 MM4 "GRAM_MIRROR_LOSS=$CF GRAM_MIRROR_LOSS_GROUP=4" "\[MLOSS\] GRAM_MIRROR_LOSS_GROUP=4" && \
    G_OVR=1 bash $SC/mid64var_run.sh run go2w_mid64hpml4_s1 MM4 "GRAM_MIRROR_LOSS=$CF GRAM_MIRROR_LOSS_GROUP=4" "\[MLOSS\] GRAM_MIRROR_LOSS_GROUP=4"
else echo "S45_G1 ml4 skipped: $(head -1 tmp/ml4_skip) $(date +%m-%d_%H:%M)" >> $ST; fi
# ---- 4. full scale pphp + ml or avg
until [ -f tmp/fs_pick ]; do sleep 60; done
PK=$(head -1 tmp/fs_pick | awk '{print $1}')
if [ "$PK" = ml ] || [ "$PK" = avg ]; then
  if [ $PK = ml ]; then T=go2w_pphpml_s1; K=PML50; EF="GRAM_MIRROR_LOSS=$CF"; PF=-; RX="\[MLOSS\] GRAM_MIRROR_LOSS="
  else T=go2w_pphpavg_s1; K=PAV50; EF="GRAM_MIRROR_AVG=1"; PF=GRAM_MIRROR_AVG=1; RX="\[MAVG\] GRAM_MIRROR_AVG=1"; fi
  E="GRAM_FAULT_FAMILY=1 GRAM_FF_MODE=kdead GRAM_HEAD_PEN=1 $EF"
  until [ "$(ours_gpu $G)" -le 1 ]; do sleep 60; done
  if smoke ${T%_s1}_smoke "$E" "$RX" -; then
    train $T "$E" 5000; L=runs/_console/$T.log; d=$(ls -d $RUNS/*_$T | tail -1)
    while alive $T; do sleep 120; done; sleep 30; ck=$(lastck $d)
    echo "S41_G1_TRAINED $T $ck tb=$(grep -a -c Traceback $L) $(date +%m-%d_%H:%M)" >> $ST
    [ "$ck" = model_4999.pt ] && q $K $T $ck $PF full
  else echo "S41_G1_SMOKE_FAILED $T $(date +%m-%d_%H:%M)" >> $ST; fi
else echo "S45_G1 full-scale stage skipped: $(head -1 tmp/fs_pick) $(date +%m-%d_%H:%M)" >> $ST; fi
echo "S45_G1_PLAN2_DONE $(date +%m-%d_%H:%M)" >> $ST
