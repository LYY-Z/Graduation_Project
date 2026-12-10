#!/bin/bash
# 12-09 revised overnight plan, GPU1 (coordinator 20:55), each run alone on GPU1, in this order:
#  1. go2w_pphpaugfix_s1 (§7.22: pphp + GRAM_SYM_AUG=1 + GRAM_SYM_AUG_ISFIX=1, 10000 it, save every 2500): smoke, train, health lines
#     at it 801 / 2501, PAUSED after model_5000.pt (SIGINT to the verified python PID, logged); full evals PAF50 at 5000.
#  2. go2w_pphpsharecur_s1 (§7.26: pphpshare + GRAM_FF_H2E=1 GRAM_FF_H2E_END=2500), 5000 it; full evals PHC50.
#  3. go2w_pphpcur_s1 (§7.26b: pphp + GRAM_FF_H2E=1 GRAM_FF_H2E_END=2500, plain actor), smoke, 5000 it; full evals PPC50.
#  4. go2w_pphpaugfix_s1r: resume of 1 from model_5000.pt to 10000 (--load_run, 5000 it); evals PAF75 (B2/S3/S3t0) and PAF100 (full).
# "full" = B2, B2t0, S3, S3t0, MIDA_, MIDAt0_, MIDB_, MIDBt0_, MIDN_. Queue order is kept by qprio.py.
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
train() {   # train <tag> <env assignments> <iterations> [extra args]
  local T=$1 E=$2 N=$3; shift 3
  until [ "$(ours_gpu $G)" = 0 ]; do sleep 60; done
  ( export $E GRAM_SAVE_EVERY=2500; AR=$(sed "s/--max_iterations 10000/--max_iterations $N/" tmp/pp_args.txt)
    bash scripts/run_wfam.sh $G $T 20 $AR "$@" >> $ST )
  echo "$(date -Is) started $T ($E, $N it $*, GPU$G alone)" >> $PL
  echo "S41_G1_TRAIN_START $T gpu$G $(date +%m-%d_%H:%M)" >> $ST; sleep 120; }
hl() { local L=runs/_console/$1.log
  echo "S41_G1_H$2 $1 $(grep -a -A40 "Learning iteration $(( $2 + 1 ))/" $L | grep -a -E 'Mean episode length|Surrogate loss|Mean action noise std' | tr -s ' ' | tr '\n' ';') | $(grep -a '\[SYM\] it ' $L | tail -3 | sed 's/.*mean //' | tr '\n' ' ') | $(grep -a '\[SYM\] first minibatch' $L | head -1 | cut -c1-200) tb=$(grep -a -c Traceback $L) $(date +%m-%d_%H:%M)" >> $ST; }
lastck() { ls $1 | grep "^model_[0-9]*.pt$" | sort -t_ -k2 -n | tail -1; }
echo "S41_G1_PLAN_START $(date +%m-%d_%H:%M)" >> $ST
until ! alive go2w_mid256hp_s1 && ! alive go2w_mid256hpshare_s1 && [ $(grep -c "S33_M2H_TRAINED" $ST) -ge 2 ]; do sleep 60; done
until [ "$(ours_gpu $G)" = 0 ]; do sleep 60; done
# ---- 1. pphpaugfix to 5000, pause
EP="GRAM_FAULT_FAMILY=1 GRAM_FF_MODE=kdead GRAM_HEAD_PEN=1 GRAM_SYM_AUG=1 GRAM_SYM_AUG_ISFIX=1"
T=go2w_pphpaugfix_s1
if smoke go2w_pphpaugfix_smoke "$EP" "\[SYM-ISFIX\]" "\[SYM\] first minibatch before any step \(ISFIX 1\)"; then
  train $T "$EP" 10000; L=runs/_console/$T.log; d=$(ls -d $RUNS/*_$T | tail -1)
  until grep -a -q "Learning iteration 801/" $L || ! alive $T; do sleep 60; done; hl $T 800
  until grep -a -q "Learning iteration 2501/" $L || ! alive $T; do sleep 60; done; hl $T 2500
  until [ -f $d/model_5000.pt ] || ! alive $T; do sleep 60; done
  if alive $T; then sleep 30
    for p in $(ps -u robotic_dog -o pid=,args= | grep -v grep | grep -- "source.train --run_name $T " | grep -v timeout | awk '{print $1}'); do
      kill -INT $p && echo "$(date -Is) SIGINT $T python pid $p (PAUSE after model_5000.pt as ordered; resumed at the end of the GPU1 queue; cmdline+owner checked)" >> $PL; done
    for i in $(seq 30); do alive $T || break; sleep 10; done; fi
  echo "S41_G1_PAF_PAUSED $(lastck $d) alive=$(alive $T && echo 1 || echo 0) tb=$(grep -a -c Traceback $L) $(date +%m-%d_%H:%M)" >> $ST
  [ -f $d/model_5000.pt ] && q PAF50 $T model_5000.pt - full
else echo "S41_G1_SMOKE_FAILED pphpaugfix: skipped $(date +%m-%d_%H:%M)" >> $ST; fi
# ---- 2 + 3. pphpsharecur (smoke passed 20:45 with the same code; END only changes the interpolation length) and pphpcur (plain).
#      One after another, alone; side by side instead if tmp/g1_cur_pair exists when stage 2 starts (coordinator's choice).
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
if [ -f tmp/g1_cur_pair ] && [ $CUR_OK = 1 ]; then
  train go2w_pphpsharecur_s1 "$ES" 5000
  ( export $EC GRAM_SAVE_EVERY=2500; AR=$(sed "s/--max_iterations 10000/--max_iterations 5000/" tmp/pp_args.txt)
    bash scripts/run_wfam.sh $G go2w_pphpcur_s1 20 $AR >> $ST )
  echo "$(date -Is) started go2w_pphpcur_s1 ($EC, 5000 it, GPU$G, side by side with go2w_pphpsharecur_s1)" >> $PL
  echo "S41_G1_TRAIN_START go2w_pphpcur_s1 gpu$G (pair) $(date +%m-%d_%H:%M)" >> $ST; sleep 120
  fin go2w_pphpsharecur_s1 PHC50 GRAM_LEGSHARE=1; fin go2w_pphpcur_s1 PPC50 -
else
  train go2w_pphpsharecur_s1 "$ES" 5000; fin go2w_pphpsharecur_s1 PHC50 GRAM_LEGSHARE=1
  [ $CUR_OK = 1 ] && { train go2w_pphpcur_s1 "$EC" 5000; fin go2w_pphpcur_s1 PPC50 -; }
fi
# ---- 4. go2w_mid64hpaug4_s1 (§7.28): mid64hp + 4-element group augmentation; starts only when tmp/aug4_ready exists (unit tests
#      passed, written by me); ISFIX on if tmp/aug_isfix exists (A collapsed), off otherwise (A survived)
until [ -f tmp/aug4_ready ] || [ -f tmp/aug4_skip ]; do sleep 60; done
if [ -f tmp/aug4_ready ]; then
  E4="GRAM_SYM_AUG=1 GRAM_SYM_AUG_GROUP=4"; [ -f tmp/aug_isfix ] && E4="$E4 GRAM_SYM_AUG_ISFIX=1"
  G_OVR=1 bash $SC/mid64var_run.sh smoke go2w_mid64hpaug4_s1 MA4 "$E4" "\[SYM\] GRAM_SYM_AUG_GROUP=4" && \
    G_OVR=1 bash $SC/mid64var_run.sh run go2w_mid64hpaug4_s1 MA4 "$E4" "\[SYM\] GRAM_SYM_AUG_GROUP=4"
else echo "S41_G1 aug4 skipped: $(head -1 tmp/aug4_skip) $(date +%m-%d_%H:%M)" >> $ST; fi
# ---- 5. resume pphpaugfix 5000 -> 10000
SRCD=$(ls -d $RUNS/*_go2w_pphpaugfix_s1 2>/dev/null | tail -1)
if [ -n "$SRCD" ] && [ -f $SRCD/model_5000.pt ] && [ ! -f tmp/NO_PAF_RESUME ]; then
  T=go2w_pphpaugfix_s1r
  train $T "$EP" 5000 --load_run $(basename $SRCD) --checkpoint model_5000.pt
  L=runs/_console/$T.log; d=$(ls -d $RUNS/*_$T | tail -1)
  echo "S41_G1_RESUME_CHECK $(grep -a 'Loading model checkpoint' $L | head -1 | cut -c1-200) | $(grep -a 'Learning iteration' $L | head -1 | tr -s ' ') $(date +%m-%d_%H:%M)" >> $ST
  until [ -f $d/model_7500.pt ] || ! alive $T; do sleep 120; done
  [ -f $d/model_7500.pt ] && { sleep 60; q PAF75 $T model_7500.pt -; }
  while alive $T; do sleep 120; done; sleep 30; ck=$(lastck $d)
  echo "S41_G1_TRAINED $T $ck tb=$(grep -a -c Traceback $L) $(date +%m-%d_%H:%M)" >> $ST
  [ "$ck" = model_9999.pt ] && q PAF100 $T $ck - full
else echo "S41_G1_PAF_RESUME_SKIPPED (no model_5000 or tmp/NO_PAF_RESUME) $(date +%m-%d_%H:%M)" >> $ST; fi
echo "S41_G1_PLAN_DONE $(date +%m-%d_%H:%M)" >> $ST
