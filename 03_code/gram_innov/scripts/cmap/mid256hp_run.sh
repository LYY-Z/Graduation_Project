#!/bin/bash
# 12-09 S7.19 (coordinator 18:15): N = 256 trained combinations, plain vs shared, both side by side on GPU1 (2 of ours, nothing else):
#   go2w_mid256hp_s1      = go2w_mid64hp_s1 recipe exactly (tmp/mini_args.txt, contextual_rl, true health, GRAM_FAULT_FAMILY=1
#                           GRAM_FF_MODE=sets, seed 1, 4096 envs, 5000 it, save every 2500, GRAM_HEAD_PEN=1) with the fault list =
#                           results/ca/mid256_pick.txt T_LIST (256 = A + 192 new, from mid256_pick.py), each x7, + 768 empties
#                           (2560 entries, P(no fault) = 0.30 as in mid64hp: 64x7 + 192).
#   go2w_mid256hpshare_s1 = the same + GRAM_LEGSHARE=1 (front/rear bit kept).
# Smoke 20 it each (sequential): [HEADPEN], "[FF] mode sets: 2560 equally", --seed 1, [LS] (+1 bit) only for share. Evaluations at
# 5000 only: M2H5k / M2HS5k = MIDA_, MIDAt0_, MIDN_, MIDB_, MIDBt0_ (share: GRAM_LEGSHARE=1 prepended), appended to the GPU1 pshw1 job
# file only after pphpsharefr's PSF100 has been queued (or pphpsharefr is no longer alive), so that the PSF jobs keep priority.
I=/data3/robotic_dog/lyy_ws/gram_innov; RUNS=$I/runs/unitree_go2w_custom; SC=$I/scripts/cmap; ST=$I/logs_console/sp_status.log; J=$SC/ca_jobs_ppshare.txt
P=$I/results/ca/mid64_pick.txt; P2=$I/results/ca/mid256_pick.txt; G=1; PL=logs_console/PAUSED_FOR_USER.txt
cd $I
alive() { ps -u robotic_dog -o args= | grep -v grep | grep -q -- "--run_name $1 "; }
wk() { ps -u robotic_dog -o args= | grep -v grep | grep -q "ca_worker.sh 1 pshw1 " || \
         setsid nohup bash $SC/ca_worker.sh 1 pshw1 $J > /dev/null 2>&1 < /dev/null & }
ours_gpu() { nvidia-smi --query-compute-apps=pid --format=csv,noheader -i $1 | while read -r p; do
      tr '\0' ' ' < /proc/$p/cmdline 2>/dev/null | grep -E -q "lyy_ws.*(source.train|train_moe_ft)" && echo x; done | wc -l; }
A=$(grep "^A_LIST=" $P | cut -d= -f2); B=$(grep "^B_LIST=" $P | cut -d= -f2)
add() { grep -q "^${1%%|*}|" $J || echo "$1" >> $J; }
q() {   # q <key> <run> <ckpt> <prefix>
  grep -q "^$1|" $SC/cm_models.txt || echo "$1|$2|contextual_rl|full|$3" >> $SC/cm_models.txt
  add "MIDA_$1|ca|$1|4096|${4}W_DMASK=grp:$A W_ONSET=250 W_MASK_SEED=11||full"
  add "MIDAt0_$1|ca|$1|4096|${4}W_DMASK=grp:$A W_ONSET=0 W_MASK_SEED=11||full"
  add "MIDN_$1|ca|$1|1024|${4}W_DMASK=grp:; W_ONSET=250 W_MASK_SEED=11||full"
  add "MIDB_$1|ca|$1|4096|${4}W_DMASK=grp:$B W_ONSET=250 W_MASK_SEED=11||full"
  add "MIDBt0_$1|ca|$1|4096|${4}W_DMASK=grp:$B W_ONSET=0 W_MASK_SEED=11||full"
  echo "S33_M2H_QUEUED $1 $3 $(date +%m-%d_%H:%M)" >> $ST; wk; }
T1=go2w_mid256hp_s1; T2=go2w_mid256hpshare_s1
alive $T1 && exit 1; alive $T2 && exit 1
echo "S33_M2H_WAITING for GPU$G free of our trainings $(date +%m-%d_%H:%M)" >> $ST
until [ "$(ours_gpu $G)" = 0 ]; do sleep 60; done
TL=$(grep "^T_LIST=" $P2 | cut -d= -f2)
[ "$(echo "$TL" | tr ';' '
' | wc -l)" = 256 ] || { echo "S33_M2H_BAD_LIST $(date +%m-%d_%H:%M)" >> $ST; exit 1; }
SETS=""; for c in ${TL//;/ }; do for r in 1 2 3 4 5 6 7; do SETS="$SETS;$c"; done; done
for r in $(seq 768); do SETS="$SETS;"; done; SETS=${SETS#;}
grep -q -- "--seed 1 " tmp/mini_args.txt || { echo "S33_M2H_NO_SEED1_IN_ARGS $(date +%m-%d_%H:%M)" >> $ST; exit 1; }
smoke() {   # smoke <tag> <legshare 0|1>
  local SM=$1; local LS=$2
  ( export GRAM_FAULT_FAMILY=1 GRAM_FF_MODE=sets GRAM_FF_SETS="$SETS" GRAM_HEAD_PEN=1; [ $LS = 1 ] && export GRAM_LEGSHARE=1
    AR=$(sed "s/--max_iterations 10000/--max_iterations 20/; s/--seed 1 /--seed 1 /" tmp/mini_args.txt)
    bash scripts/run_wfam.sh $G $SM 1 $AR >> $ST )
  echo "$(date -Is) started $SM (§7.19 smoke, 20 it, GPU$G)" >> $PL
  local SL=runs/_console/$SM.log; local t0=$(date +%s)
  until grep -a -q "Learning iteration 19/20" $SL || ! alive $SM || [ $(( $(date +%s) - t0 )) -gt 900 ]; do sleep 10; done; sleep 20
  if alive $SM; then
    for p in $(ps -u robotic_dog -o pid=,args= | grep -v grep | grep -- "source.train --run_name $SM " | grep -v timeout | awk '{print $1}'); do
      kill -INT $p && echo "$(date -Is) SIGINT $SM python pid $p (smoke done / validation phase; cmdline+owner checked by ps -u)" >> $PL; done
    sleep 40; fi
  local tb=$(grep -a -c Traceback $SL); local last=$(grep -a "Learning iteration" $SL | tail -1 | grep -o "[0-9]*/" | tr -d /)
  local bad=$(grep -a "Mean reward:" $SL | awk '{v=$NF} v=="nan" || v=="inf" || v=="-inf" {n++} END {print n+0}')
  local fb1=$(grep -a "\[HEADPEN\] GRAM_HEAD_PEN=1: undesired_contacts bodies -> " $SL | grep "Head_upper|Head_lower weight -1.0 threshold 1.0" | grep -E -c "termination bodies (base|\[.base.\])$")
  local ls1=$(grep -a -c "\[LS\] GRAM_LEGSHARE=1: shared-leg actor, 4 frames x .* + 1 bit) -> 4 actions" $SL)
  local sd=$(grep -a "^cmd:" $SL | grep -c -- "--seed 1 ")
  local ff=$(grep -a -c "\[FF\] mode sets: 2560 equally" $SL)
  echo "S33_M2H_SMOKE $SM last_it $last tb $tb nonfinite $bad headpen $fb1 ls $ls1 seed1 $sd ff2560 $ff $(date +%m-%d_%H:%M)" >> $ST
  rm -rf $RUNS/*_$SM $I/cache/kit/$SM; echo "$(date -Is) deleted $SM run dir" >> $PL
  if [ $LS = 1 ]; then [ "$ls1" != 0 ] || return 1; else [ "$ls1" = 0 ] || return 1; fi
  [ "$tb" = 0 ] && [ "$last" = 19 ] && [ "$bad" = 0 ] && [ "$fb1" != 0 ] && [ "$sd" = 1 ] && [ "$ff" != 0 ]
}
smoke go2w_mid256hp_smoke 0 || { echo "S33_M2H_SMOKE_FAILED hp $(date +%m-%d_%H:%M)" >> $ST; exit 1; }
smoke go2w_mid256hpshare_smoke 1 || { echo "S33_M2H_SMOKE_FAILED hpshare $(date +%m-%d_%H:%M)" >> $ST; exit 1; }
AR=$(sed "s/--max_iterations 10000/--max_iterations 5000/; s/--seed 1 /--seed 1 /" tmp/mini_args.txt)
( export GRAM_FAULT_FAMILY=1 GRAM_FF_MODE=sets GRAM_FF_SETS="$SETS" GRAM_HEAD_PEN=1 GRAM_SAVE_EVERY=2500
  bash scripts/run_wfam.sh $G $T1 12 $AR >> $ST
  export GRAM_LEGSHARE=1; bash scripts/run_wfam.sh $G $T2 12 $AR >> $ST )
echo "$(date -Is) started $T1 and $T2 (§7.19, N=256, seed 1, GPU$G, side by side)" >> $PL
echo "S33_M2H_TRAIN_START gpu$G $(date +%m-%d_%H:%M)" >> $ST
sleep 300
for T in $T1 $T2; do L=runs/_console/$T.log
  echo "S33_M2H_CHECK $T $(grep -a '^cmd:' $L | grep -o -- '--seed [0-9]*') | $(grep -a -o '\[FF\] mode sets: [0-9]* equally' $L | head -1) | $(grep -a -c '\[HEADPEN\]' $L) headpen | $(grep -a -c '\[LS\]' $L) ls | $(grep -a 'Learning iteration' $L | tail -1 | tr -s ' ') | $(grep -a 'Iteration time' $L | tail -1 | tr -s ' ') tb=$(grep -a -c Traceback $L) $(date +%m-%d_%H:%M)" >> $ST; done
while alive $T1 || alive $T2; do sleep 120; done; sleep 30
until grep -q "S32_PSFR_QUEUED PSF100" $ST || ! alive go2w_pphpsharefr_s1; do sleep 120; done
for x in "$T1 M2H5k " "$T2 M2HS5k GRAM_LEGSHARE=1 "; do set -- $x; T=$1; K=$2; PF=${3:+$3 }
  d=$(ls -d $RUNS/*_$T | tail -1); ck=$(ls $d | grep "^model_[0-9]*.pt$" | sort -t_ -k2 -n | tail -1)
  echo "S33_M2H_TRAINED $T $ck tb=$(grep -a -c Traceback runs/_console/$T.log) $(date +%m-%d_%H:%M)" >> $ST
  [ "$ck" = model_4999.pt ] && q $K $T $ck "$PF"; done
