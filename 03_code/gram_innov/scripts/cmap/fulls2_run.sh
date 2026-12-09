#!/bin/bash
# 12-09 §7.17b (coordinator 17:00): full-scale seed-2 repeat. Usage: fulls2_run.sh hs|pp <gpu>
#   hs: go2w_pphpshare_s2 = go2w_pphpshare_s1 exactly (EXP-P recipe tmp/pp_args.txt, GRAM_FAULT_FAMILY=1 GRAM_FF_MODE=kdead,
#       contextual_rl, 4096 envs, 10000 it, save every 2500, GRAM_HEAD_PEN=1 GRAM_LEGSHARE=1 with front/rear bit) with --seed 2.
#   pp: go2w_pp_s2 = go2w_pp_s1 (EXP-P) exactly (same args, GRAM_FAULT_FAMILY=1 GRAM_FF_MODE=kdead; no head penalty, no share) with --seed 2.
# Each on its own GPU alone (waits until the GPU has none of our trainings). Smoke 20 it: --seed 2 on the cmd line, finite rewards,
# no Traceback; hs: [HEADPEN] + "[LS] ... + 1 bit" lines; pp: no [HEADPEN] and no [LS] line. Stopped by verified PID, run dir deleted.
# Evaluations at 5000 and final only (GPU1 worker pshw1, appended): B2, B2t0, S3, S3t0 (the B2_PP / B2t0_PP / S3_PP lines with id +
# model replaced, W_ONSET=0 for S3t0; hs: GRAM_LEGSHARE=1 prepended) + sets A / B (MIDA_/MIDAt0_/MIDB_/MIDBt0_/MIDN_).
#   keys hs: PHS50s2 / PHS100s2;  pp: PP50s2 / PP100s2.
V=$1; G=$2
I=/data3/robotic_dog/lyy_ws/gram_innov; RUNS=$I/runs/unitree_go2w_custom; SC=$I/scripts/cmap; ST=$I/logs_console/sp_status.log; J=$SC/ca_jobs_ppshare.txt
P=$I/results/ca/mid64_pick.txt; PL=logs_console/PAUSED_FOR_USER.txt
case $V in hs) T=go2w_pphpshare_s2; K=PHS; PF="GRAM_LEGSHARE=1 "; EX="GRAM_HEAD_PEN=1 GRAM_LEGSHARE=1";;
           pp) T=go2w_pp_s2; K=PP; PF=""; EX="";; *) echo usage; exit 1;; esac
SM=${T}_smoke
cd $I
alive() { ps -u robotic_dog -o args= | grep -v grep | grep -q -- "--run_name $1 "; }
wk() { ps -u robotic_dog -o args= | grep -v grep | grep -q "ca_worker.sh 1 pshw1 " || \
         setsid nohup bash $SC/ca_worker.sh 1 pshw1 $J > /dev/null 2>&1 < /dev/null & }
ours_gpu() { nvidia-smi --query-compute-apps=pid --format=csv,noheader -i $1 | while read -r p; do
      tr '\0' ' ' < /proc/$p/cmdline 2>/dev/null | grep -E -q "lyy_ws.*(source.train|train_moe_ft)" && echo x; done | wc -l; }
A=$(grep "^A_LIST=" $P | cut -d= -f2); B=$(grep "^B_LIST=" $P | cut -d= -f2)
add() { grep -q "^${1%%|*}|" $J || echo "$1" >> $J; }
q() {   # q <key> <ckpt>
  grep -q "^$1|" $SC/cm_models.txt || echo "$1|$T|contextual_rl|full|$2" >> $SC/cm_models.txt
  for s in B2 B2t0 S3 S3t0; do
    src=${s/S3t0/S3}; l=$(grep -h "^${src}_PP|" $SC/*.txt | head -1)
    l=$(echo "$l" | awk -F'|' -v id="${s}_$1" -v m="$1" -v pf="$PF" 'BEGIN{OFS="|"} {$1=id; $3=m; $5=pf $5; print}')
    [ $s = S3t0 ] && l=$(echo "$l" | sed "s/W_ONSET=250/W_ONSET=0/")
    add "$l"; done
  add "MIDA_$1|ca|$1|4096|${PF}W_DMASK=grp:$A W_ONSET=250 W_MASK_SEED=11||full"
  add "MIDAt0_$1|ca|$1|4096|${PF}W_DMASK=grp:$A W_ONSET=0 W_MASK_SEED=11||full"
  add "MIDB_$1|ca|$1|4096|${PF}W_DMASK=grp:$B W_ONSET=250 W_MASK_SEED=11||full"
  add "MIDBt0_$1|ca|$1|4096|${PF}W_DMASK=grp:$B W_ONSET=0 W_MASK_SEED=11||full"
  add "MIDN_$1|ca|$1|1024|${PF}W_DMASK=grp:; W_ONSET=250 W_MASK_SEED=11||full"
  echo "S31_FS2_QUEUED $V $1 $2 $(date +%m-%d_%H:%M)" >> $ST; wk; }
alive $T && exit 1
grep -q -- "--seed 1 " tmp/pp_args.txt || { echo "S31_FS2_NO_SEED1 $V $(date +%m-%d_%H:%M)" >> $ST; exit 1; }
echo "S31_FS2_WAITING $V for GPU$G free of our trainings $(date +%m-%d_%H:%M)" >> $ST
until [ "$(ours_gpu $G)" = 0 ]; do sleep 60; done
export GRAM_FAULT_FAMILY=1 GRAM_FF_MODE=kdead; [ -n "$EX" ] && export $EX
# 1. smoke
AR=$(sed "s/--max_iterations 10000/--max_iterations 20/; s/--seed 1 /--seed 2 /" tmp/pp_args.txt)
bash scripts/run_wfam.sh $G $SM 1 $AR >> $ST
echo "$(date -Is) started $SM (§7.17b smoke, 20 it, GPU$G)" >> $PL
SL=runs/_console/$SM.log; t0=$(date +%s)
until grep -a -q "Learning iteration 19/20" $SL || ! alive $SM || [ $(( $(date +%s) - t0 )) -gt 900 ]; do sleep 10; done; sleep 20
if alive $SM; then
  for p in $(ps -u robotic_dog -o pid=,args= | grep -v grep | grep -- "source.train --run_name $SM " | grep -v timeout | awk '{print $1}'); do
    kill -INT $p && echo "$(date -Is) SIGINT $SM python pid $p (smoke done / validation phase; cmdline+owner checked by ps -u)" >> $PL; done
  sleep 40; fi
tb=$(grep -a -c Traceback $SL); last=$(grep -a "Learning iteration" $SL | tail -1 | grep -o "[0-9]*/" | tr -d /)
bad=$(grep -a "Mean reward:" $SL | awk '{v=$NF} v=="nan" || v=="inf" || v=="-inf" {n++} END {print n+0}')
hp=$(grep -a "\[HEADPEN\] GRAM_HEAD_PEN=1: undesired_contacts bodies -> " $SL | grep "Head_upper|Head_lower weight -1.0 threshold 1.0" | grep -E -c "termination bodies (base|\[.base.\])$")
hpany=$(grep -a -c "\[HEADPEN\]" $SL); ls1=$(grep -a -c "\[LS\] GRAM_LEGSHARE=1: shared-leg actor, 4 frames x .* + 1 bit) -> 4 actions" $SL); lsany=$(grep -a -c "\[LS\]" $SL)
sd=$(grep -a "^cmd:" $SL | grep -c -- "--seed 2 ")
echo "S31_FS2_SMOKE $V last_it $last tb $tb nonfinite $bad headpen $hp/$hpany ls $ls1/$lsany seed2 $sd $(date +%m-%d_%H:%M)" >> $ST
rm -rf $RUNS/*_$SM $I/cache/kit/$SM; echo "$(date -Is) deleted $SM run dir" >> $PL
ok=1; [ "$tb" = 0 ] && [ "$last" = 19 ] && [ "$bad" = 0 ] && [ "$sd" = 1 ] || ok=0
if [ $V = hs ]; then [ "$hp" != 0 ] && [ "$ls1" != 0 ] || ok=0; else [ "$hpany" = 0 ] && [ "$lsany" = 0 ] || ok=0; fi
[ $ok = 1 ] || { echo "S31_FS2_SMOKE_FAILED $V $(date +%m-%d_%H:%M)" >> $ST; exit 1; }
# 2. run
AR=$(sed "s/--seed 1 /--seed 2 /" tmp/pp_args.txt)
GRAM_SAVE_EVERY=2500 bash scripts/run_wfam.sh $G $T 20 $AR >> $ST
echo "$(date -Is) started $T (§7.17b, seed 2, GPU$G alone)" >> $PL
echo "S31_FS2_TRAIN_START $V gpu$G $(date +%m-%d_%H:%M)" >> $ST
unset GRAM_FF_MODE GRAM_FAULT_FAMILY GRAM_HEAD_PEN GRAM_LEGSHARE
sleep 300; L=runs/_console/$T.log; d=$(ls -d $RUNS/*_$T | tail -1)
echo "S31_FS2_CHECK $V $(grep -a '^cmd:' $L | grep -o -- '--seed [0-9]*') | headpen $(grep -a -c '\[HEADPEN\]' $L) ls $(grep -a -c '\[LS\]' $L) | $(grep -a 'Learning iteration' $L | tail -1 | tr -s ' ') | $(grep -a 'Iteration time' $L | tail -1 | tr -s ' ') tb=$(grep -a -c Traceback $L) $(date +%m-%d_%H:%M)" >> $ST
until [ -f $d/model_5000.pt ] || ! alive $T; do sleep 120; done
[ -f $d/model_5000.pt ] && { sleep 60; q ${K}50s2 model_5000.pt; }
while alive $T; do sleep 120; done; sleep 60
ck=$(ls $d | grep "^model_[0-9]*.pt$" | sort -t_ -k2 -n | tail -1)
echo "S31_FS2_TRAINED $V $ck tb=$(grep -a -c Traceback $L) $(date +%m-%d_%H:%M)" >> $ST
[ "$ck" = model_9999.pt ] && q ${K}100s2 $ck
