#!/bin/bash
# 12-09 §7.12 (coordinator 00:05): go2w_ppbal_s1 = exactly EXP-P go2w_pp_s1 (GRAM_FAULT_FAMILY=1 GRAM_FF_MODE=kdead, tmp/pp_args.txt:
# contextual_rl, true info, from scratch, 10000 it, seed 1, 4096 envs) + GRAM_FF_BAL=1 (kdead: 2516 masks, prior / clip(L, 50, 1000),
# EMA rate GRAM_FF_BAL_RATE=0.1) + GRAM_SAVE_EVERY=2500. GPU1 ALONE after go2w_mid8r_s1 has ended (S16_M8R_TRAINED) and GPU1 has
# none of our trainings. 20-it smoke first (as mid64bal_run.sh). Evaluations (GPU1 worker pshw1, appended; shares GPU1):
#   each checkpoint (PB25 / PB50 / PB75 / PB100): B2, S3, S3t0 = the B2_PP / S3_PP lines with id + model replaced (W_ONSET=0 for t0);
#   PB50 and PB100 also sets A / B of §7.7 (MIDA_ / MIDAt0_ / MIDB_ / MIDBt0_ / MIDN_); PB100 also B2t0 (the B2t0_PP line).
I=/data3/robotic_dog/lyy_ws/gram_innov; RUNS=$I/runs/unitree_go2w_custom; SC=$I/scripts/cmap; ST=$I/logs_console/sp_status.log; J=$SC/ca_jobs_ppshare.txt
T=go2w_ppbal_s1; SM=go2w_ppbal_smoke; P=$I/results/ca/mid64_pick.txt; G=1; PL=logs_console/PAUSED_FOR_USER.txt
cd $I
alive() { ps -u robotic_dog -o args= | grep -v grep | grep -q -- "--run_name $1 "; }
wk() { ps -u robotic_dog -o args= | grep -v grep | grep -q "ca_worker.sh 1 pshw1 " || \
         setsid nohup bash $SC/ca_worker.sh 1 pshw1 $J > /dev/null 2>&1 < /dev/null & }
ours_gpu() { nvidia-smi --query-compute-apps=pid --format=csv,noheader -i $1 | while read -r p; do
      tr '\0' ' ' < /proc/$p/cmdline 2>/dev/null | grep -E -q "lyy_ws.*(source.train|train_moe_ft)" && echo x; done | wc -l; }
A=$(grep "^A_LIST=" $P | cut -d= -f2); B=$(grep "^B_LIST=" $P | cut -d= -f2)
add() { grep -q "^${1%%|*}|" $J || echo "$1" >> $J; }
q() {   # q <key> <ckpt> [mid] [b2t0]
  grep -q "^$1|" $SC/cm_models.txt || echo "$1|$T|contextual_rl|full|$2" >> $SC/cm_models.txt
  for s in B2 S3 S3t0 ${4:+B2t0}; do
    src=${s/S3t0/S3}; l=$(grep -h "^${src}_PP|" $SC/*.txt | head -1)
    l=$(echo "$l" | awk -F'|' -v id="${s}_$1" -v m="$1" 'BEGIN{OFS="|"} {$1=id; $3=m; print}')
    [ $s = S3t0 ] && l=$(echo "$l" | sed "s/W_ONSET=250/W_ONSET=0/")
    add "$l"; done
  if [ -n "${3:-}" ]; then
    add "MIDA_$1|ca|$1|4096|W_DMASK=grp:$A W_ONSET=250 W_MASK_SEED=11||full"
    add "MIDAt0_$1|ca|$1|4096|W_DMASK=grp:$A W_ONSET=0 W_MASK_SEED=11||full"
    add "MIDB_$1|ca|$1|4096|W_DMASK=grp:$B W_ONSET=250 W_MASK_SEED=11||full"
    add "MIDBt0_$1|ca|$1|4096|W_DMASK=grp:$B W_ONSET=0 W_MASK_SEED=11||full"
    add "MIDN_$1|ca|$1|1024|W_DMASK=grp:; W_ONSET=250 W_MASK_SEED=11||full"; fi
  echo "S19_PBAL_QUEUED $1 $2 $(date +%m-%d_%H:%M)" >> $ST; wk; }
alive $T && exit 1
echo "S19_PBAL_WAITING for go2w_mid8r_s1 to end (GPU1) $(date +%m-%d_%H:%M)" >> $ST
until grep -q "S16_M8R_TRAINED" $ST && ! alive go2w_mid8r_s1 && [ "$(ours_gpu $G)" = 0 ]; do sleep 60; done
export GRAM_FAULT_FAMILY=1 GRAM_FF_MODE=kdead GRAM_FF_BAL=1 GRAM_FF_BAL_RATE=0.1
# 1. smoke
AR=$(sed "s/--max_iterations 10000/--max_iterations 20/" tmp/pp_args.txt)
bash scripts/run_wfam.sh $G $SM 1 $AR >> $ST
echo "$(date -Is) started $SM (§7.12 smoke, 20 it, GPU$G)" >> $PL
SL=runs/_console/$SM.log; t0=$(date +%s)
until grep -a -q "Learning iteration 19/20" $SL || ! alive $SM || [ $(( $(date +%s) - t0 )) -gt 900 ]; do sleep 10; done; sleep 20
if alive $SM; then
  for p in $(ps -u robotic_dog -o pid=,args= | grep -v grep | grep -- "source.train --run_name $SM " | grep -v timeout | awk '{print $1}'); do
    kill -INT $p && echo "$(date -Is) SIGINT $SM python pid $p (smoke done / validation phase; cmdline+owner checked by ps -u)" >> $PL; done
  sleep 40; fi
tb=$(grep -a -c Traceback $SL); last=$(grep -a "Learning iteration" $SL | tail -1 | grep -o "[0-9]*/" | tr -d /)
bad=$(grep -a "Mean reward:" $SL | awk '{v=$NF} v=="nan" || v=="inf" || v=="-inf" {n++} END {print n+0}')
fb1=$(grep -a "\[FFBAL\] kdead" $SL | head -1 | cut -c1-200); fb2=$(grep -a "\[FFBAL\] it~" $SL | head -1 | cut -c1-300)
echo "S19_PBAL_SMOKE last_it $last tb $tb nonfinite $bad | $fb1 | $fb2 $(date +%m-%d_%H:%M)" >> $ST
rm -rf $RUNS/*_$SM $I/cache/kit/$SM; echo "$(date -Is) deleted $SM run dir" >> $PL
if [ "$tb" != 0 ] || [ "$last" != 19 ] || [ "$bad" != 0 ] || [ -z "$fb1" ] || [ -z "$fb2" ]; then echo "S19_PBAL_SMOKE_FAILED $(date +%m-%d_%H:%M)" >> $ST; exit 1; fi
# 2. run
A_=$(cat tmp/pp_args.txt)
GRAM_SAVE_EVERY=2500 bash scripts/run_wfam.sh $G $T 20 $A_ >> $ST
echo "$(date -Is) started $T (§7.12, EXP-P + GRAM_FF_BAL=1, GPU$G alone)" >> $PL
echo "S19_PBAL_TRAIN_START gpu$G $(date +%m-%d_%H:%M)" >> $ST
unset GRAM_FF_MODE GRAM_FAULT_FAMILY GRAM_FF_BAL GRAM_FF_BAL_RATE
sleep 300; L=runs/_console/$T.log; d=$(ls -d $RUNS/*_$T | tail -1)
echo "S19_PBAL_CHECK $(grep -a '\[FFBAL\] kdead' $L | head -1 | cut -c1-160) | $(grep -a '\[FFBAL\] it~' $L | head -1 | cut -c1-300) tb=$(grep -a -c Traceback $L) $(date +%m-%d_%H:%M)" >> $ST
for c in 2500:PB25:: 5000:PB50:m: 7500:PB75::; do
  n=${c%%:*}; r=${c#*:}; k=${r%%:*}; r=${r#*:}; mm=${r%%:*}
  until [ -f $d/model_$n.pt ] || ! alive $T; do sleep 120; done
  [ -f $d/model_$n.pt ] && { sleep 60; q $k model_$n.pt $mm; }
done
while alive $T; do sleep 120; done; sleep 60
ck=$(basename $(ls $d/model_*.pt | sort -t_ -k2 -n | tail -1))
echo "S19_PBAL_TRAINED $ck tb=$(grep -a -c Traceback $L) $(date +%m-%d_%H:%M)" >> $ST
[ "$ck" != model_7500.pt ] && q PB100 $ck m b
