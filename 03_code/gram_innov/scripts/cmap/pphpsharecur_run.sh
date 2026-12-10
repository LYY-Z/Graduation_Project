#!/bin/bash
# 12-09 §7.26 (coordinator ~20:50): go2w_pphpsharecur_s1 = go2w_pphpshare_s1 exactly (EXP-P recipe tmp/pp_args.txt, GRAM_FAULT_FAMILY=1
# GRAM_FF_MODE=kdead, contextual_rl, seed 1, 4096 envs, 10000 it, save every 2500, GRAM_HEAD_PEN=1, GRAM_LEGSHARE=1 with the bit)
# + GRAM_FF_H2E=1 (hard-to-easy fault curriculum in fault_family.py, backup .bak_1209mlh2e).
# Usage: pphpsharecur_run.sh smoke <gpu>  |  run   (run: GPU1 alone, after go2w_pphpaugfix_s1 has ended: S36_PAF_TRAINED)
# Smoke 20 it: [HEADPEN], [LS] ... + 1 bit, '[H2E] it~0: lam 0.000 ... 0.000 / 0.000 / 0.000 / 0.500 / 0.500'.
# Evaluations (worker pshw1): PHC25 / PHC50 / PHC75 / PHC100 = the pphp job lines with GRAM_LEGSHARE=1 (B2, S3, S3t0; PHC50 /
# PHC100 also B2t0 and MIDA_ / MIDAt0_ / MIDB_ / MIDBt0_ / MIDN_), inserted before the first D720 line.
I=/data3/robotic_dog/lyy_ws/gram_innov; RUNS=$I/runs/unitree_go2w_custom; SC=$I/scripts/cmap; ST=$I/logs_console/sp_status.log; J=$SC/ca_jobs_ppshare.txt
T=go2w_pphpsharecur_s1; SM=go2w_pphpsharecur_smoke; P=$I/results/ca/mid64_pick.txt; MODE=${1:-smoke}; G=${2:-1}; PL=logs_console/PAUSED_FOR_USER.txt
cd $I
alive() { ps -u robotic_dog -o args= | grep -v grep | grep -q -- "--run_name $1 "; }
wk() { ps -u robotic_dog -o args= | grep -v grep | grep -q "ca_worker.sh 1 pshw1 " || \
         setsid nohup bash $SC/ca_worker.sh 1 pshw1 $J > /dev/null 2>&1 < /dev/null & }
ours_gpu() { nvidia-smi --query-compute-apps=pid --format=csv,noheader -i $1 | while read -r p; do
      tr '\0' ' ' < /proc/$p/cmdline 2>/dev/null | grep -E -q "lyy_ws.*(source.train|train_moe_ft)" && echo x; done | wc -l; }
A=$(grep "^A_LIST=" $P | cut -d= -f2); B=$(grep "^B_LIST=" $P | cut -d= -f2)
ins() {
  L=$(cat); for i in 1 2 3 4 5 6 7 8 9 10; do cp $J $J.ct
    echo "$L" | while IFS= read -r l; do grep -q "^${l%%|*}|" $J.ct || echo "$l"; done > $J.cnl
    awk -v nf=$J.cnl 'BEGIN{while((getline l < nf) > 0) a[++n] = l} !d && /^D720/ {for (i = 1; i <= n; i++) print a[i]; d = 1} {print}
         END {if (!d) for (i = 1; i <= n; i++) print a[i]}' $J.ct > $J.ctn
    if cmp -s $J $J.ct; then mv $J.ctn $J; rm -f $J.ct $J.cnl; return; fi; rm -f $J.ct $J.ctn $J.cnl; sleep 3; done; }
q() {
  grep -q "^$1|" $SC/cm_models.txt || echo "$1|$T|contextual_rl|full|$2" >> $SC/cm_models.txt
  { for s in B2 S3 S3t0 ${3:+B2t0}; do
      src=${s/S3t0/S3}; l=$(grep -h "^${src}_PP|" $SC/*.txt | head -1)
      l=$(echo "$l" | awk -F'|' -v id="${s}_$1" -v m="$1" 'BEGIN{OFS="|"} {$1=id; $3=m; $5="GRAM_LEGSHARE=1 " $5; print}')
      [ $s = S3t0 ] && l=$(echo "$l" | sed "s/W_ONSET=250/W_ONSET=0/")
      echo "$l"; done
    if [ -n "${3:-}" ]; then
      echo "MIDA_$1|ca|$1|4096|GRAM_LEGSHARE=1 W_DMASK=grp:$A W_ONSET=250 W_MASK_SEED=11||full"
      echo "MIDAt0_$1|ca|$1|4096|GRAM_LEGSHARE=1 W_DMASK=grp:$A W_ONSET=0 W_MASK_SEED=11||full"
      echo "MIDB_$1|ca|$1|4096|GRAM_LEGSHARE=1 W_DMASK=grp:$B W_ONSET=250 W_MASK_SEED=11||full"
      echo "MIDBt0_$1|ca|$1|4096|GRAM_LEGSHARE=1 W_DMASK=grp:$B W_ONSET=0 W_MASK_SEED=11||full"
      echo "MIDN_$1|ca|$1|1024|GRAM_LEGSHARE=1 W_DMASK=grp:; W_ONSET=250 W_MASK_SEED=11||full"; fi; } | ins
  echo "S38_PHC_QUEUED $1 $2 $(date +%m-%d_%H:%M)" >> $ST; wk; }
alive $T && exit 1
if [ "$MODE" = smoke ]; then
  until [ "$(ours_gpu $G)" -le 1 ]; do sleep 60; done
  ( export GRAM_FAULT_FAMILY=1 GRAM_FF_MODE=kdead GRAM_HEAD_PEN=1 GRAM_LEGSHARE=1 GRAM_FF_H2E=1
    AR=$(sed "s/--max_iterations 10000/--max_iterations 20/" tmp/pp_args.txt)
    bash scripts/run_wfam.sh $G $SM 1 $AR >> $ST )
  echo "$(date -Is) started $SM (§7.26 smoke, 20 it, GPU$G)" >> $PL
  SL=runs/_console/$SM.log; t0=$(date +%s)
  until grep -a -q "Learning iteration 19/20" $SL || ! alive $SM || [ $(( $(date +%s) - t0 )) -gt 900 ]; do sleep 10; done; sleep 20
  if alive $SM; then
    for p in $(ps -u robotic_dog -o pid=,args= | grep -v grep | grep -- "source.train --run_name $SM " | grep -v timeout | awk '{print $1}'); do
      kill -INT $p && echo "$(date -Is) SIGINT $SM python pid $p (smoke done / validation phase; cmdline+owner checked by ps -u)" >> $PL; done
    sleep 40; fi
  tb=$(grep -a -c Traceback $SL); last=$(grep -a "Learning iteration" $SL | tail -1 | grep -o "[0-9]*/" | tr -d /)
  bad=$(grep -a "Mean reward:" $SL | awk '{v=$NF} v=="nan" || v=="inf" || v=="-inf" {n++} END {print n+0}')
  hp=$(grep -a -c "\[HEADPEN\]" $SL); ls1=$(grep -a -c "\[LS\] GRAM_LEGSHARE=1: shared-leg actor, 4 frames x .* + 1 bit) -> 4 actions" $SL)
  h1=$(grep -a "\[H2E\]" $SL | head -2 | tr '\n' ' '); h0=$(grep -a -c "\[H2E\] it~0: lam 0.000 .*0.000 / 0.000 / 0.000 / 0.500 / 0.500" $SL)
  echo "S38_PHC_SMOKE last_it $last tb $tb nonfinite $bad headpen $hp ls $ls1 h2e0 $h0 | $h1 $(date +%m-%d_%H:%M)" >> $ST
  rm -rf $RUNS/*_$SM $I/cache/kit/$SM; echo "$(date -Is) deleted $SM run dir" >> $PL
  if [ "$tb" != 0 ] || [ "$last" != 19 ] || [ "$bad" != 0 ] || [ "$hp" = 0 ] || [ "$ls1" = 0 ] || [ "$h0" = 0 ]; then echo "S38_PHC_SMOKE_FAILED $(date +%m-%d_%H:%M)" >> $ST; exit 1; fi
  exit 0; fi
[ "$MODE" = run ] || exit 1
G=1
until grep -q "S36_PAF_TRAINED" $ST && ! alive go2w_pphpaugfix_s1 && ! ps -u robotic_dog -o args= | grep -v grep | grep -q pphpaugfix_run.sh; do sleep 120; done
echo "S38_PHC_WAITING for GPU$G free of our trainings $(date +%m-%d_%H:%M)" >> $ST
until [ "$(ours_gpu $G)" = 0 ]; do sleep 60; done
A_=$(cat tmp/pp_args.txt)
( export GRAM_FAULT_FAMILY=1 GRAM_FF_MODE=kdead GRAM_HEAD_PEN=1 GRAM_LEGSHARE=1 GRAM_FF_H2E=1 GRAM_SAVE_EVERY=2500
  bash scripts/run_wfam.sh $G $T 20 $A_ >> $ST )
echo "$(date -Is) started $T (§7.26, pphpshare + GRAM_FF_H2E=1, GPU$G alone)" >> $PL
echo "S38_PHC_TRAIN_START gpu$G $(date +%m-%d_%H:%M)" >> $ST
sleep 300; L=runs/_console/$T.log; d=$(ls -d $RUNS/*_$T | tail -1)
echo "S38_PHC_CHECK $(grep -a -c '\[HEADPEN\]' $L) headpen | $(grep -a '\[LS\]' $L | head -1 | cut -c1-100) | $(grep -a '\[H2E\]' $L | tail -1) | $(grep -a 'Learning iteration' $L | tail -1 | tr -s ' ') tb=$(grep -a -c Traceback $L) $(date +%m-%d_%H:%M)" >> $ST
for c in 2500:PHC25:: 5000:PHC50:m: 7500:PHC75::; do
  n=${c%%:*}; r=${c#*:}; k=${r%%:*}; r=${r#*:}; mm=${r%%:*}
  until [ -f $d/model_$n.pt ] || ! alive $T; do sleep 120; done
  [ -f $d/model_$n.pt ] && { sleep 60; q $k model_$n.pt $mm; echo "S38_PHC_H2E_AT_$n $(grep -a '\[H2E\]' $L | tail -1)" >> $ST; }
done
while alive $T; do sleep 120; done; sleep 60
ck=$(ls $d | grep "^model_[0-9]*.pt$" | sort -t_ -k2 -n | tail -1)
echo "S38_PHC_TRAINED $ck tb=$(grep -a -c Traceback $L) $(date +%m-%d_%H:%M)" >> $ST
[ "$ck" = model_9999.pt ] && q PHC100 $ck m
