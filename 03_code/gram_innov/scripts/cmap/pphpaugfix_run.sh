#!/bin/bash
# 12-09 §7.22 (coordinator ~20:20): go2w_pphpaugfix_s1 = go2w_pphp_s1 exactly (EXP-P recipe tmp/pp_args.txt, GRAM_FAULT_FAMILY=1
# GRAM_FF_MODE=kdead, contextual_rl, seed 1, 4096 envs, 10000 it, save every 2500, GRAM_HEAD_PEN=1, plain actor) + GRAM_SYM_AUG=1 +
# GRAM_SYM_AUG_ISFIX=1. GPU1 ALONE: waits until the N=256 pair (go2w_mid256hp_s1, go2w_mid256hpshare_s1) has ended and GPU1 has
# none of our trainings. 20-it smoke first ([HEADPEN], [SYM], [SYM-ISFIX], first-minibatch ratio line; no [LS]).
# Health lines at it 801 and 2501 (S36_PAF_H800 / S36_PAF_H2500) for the coordinator's check; the script does NOT stop the run.
# Evaluations (worker pshw1): PAF25 / PAF50 / PAF75 / PAF100 = the pphp job lines (B2, S3, S3t0; PAF50 / PAF100 also B2t0 and
# MIDA_ / MIDAt0_ / MIDB_ / MIDBt0_ / MIDN_), no prefix (plain actor). Queue position: before the first D720 line (priority
# PSF100 > MAG/MAF > M2H > PAF > D720).
I=/data3/robotic_dog/lyy_ws/gram_innov; RUNS=$I/runs/unitree_go2w_custom; SC=$I/scripts/cmap; ST=$I/logs_console/sp_status.log; J=$SC/ca_jobs_ppshare.txt
T=go2w_pphpaugfix_s1; SM=go2w_pphpaugfix_smoke; P=$I/results/ca/mid64_pick.txt; G=1; PL=logs_console/PAUSED_FOR_USER.txt
cd $I
alive() { ps -u robotic_dog -o args= | grep -v grep | grep -q -- "--run_name $1 "; }
wk() { ps -u robotic_dog -o args= | grep -v grep | grep -q "ca_worker.sh 1 pshw1 " || \
         setsid nohup bash $SC/ca_worker.sh 1 pshw1 $J > /dev/null 2>&1 < /dev/null & }
ours_gpu() { nvidia-smi --query-compute-apps=pid --format=csv,noheader -i $1 | while read -r p; do
      tr '\0' ' ' < /proc/$p/cmdline 2>/dev/null | grep -E -q "lyy_ws.*(source.train|train_moe_ft)" && echo x; done | wc -l; }
A=$(grep "^A_LIST=" $P | cut -d= -f2); B=$(grep "^B_LIST=" $P | cut -d= -f2)
ins() {   # insert stdin lines (not yet in J) before the first D720 line, else at the end; retried if J changed meanwhile
  L=$(cat); for i in 1 2 3 4 5 6 7 8 9 10; do cp $J $J.pt
    echo "$L" | while IFS= read -r l; do grep -q "^${l%%|*}|" $J.pt || echo "$l"; done > $J.pnl
    awk -v nf=$J.pnl 'BEGIN{while((getline l < nf) > 0) a[++n] = l} !d && /^D720/ {for (i = 1; i <= n; i++) print a[i]; d = 1} {print}
         END {if (!d) for (i = 1; i <= n; i++) print a[i]}' $J.pt > $J.ptn
    if cmp -s $J $J.pt; then mv $J.ptn $J; rm -f $J.pt $J.pnl; return; fi; rm -f $J.pt $J.ptn $J.pnl; sleep 3; done; }
q() {   # q <key> <ckpt> [mid]
  grep -q "^$1|" $SC/cm_models.txt || echo "$1|$T|contextual_rl|full|$2" >> $SC/cm_models.txt
  { for s in B2 S3 S3t0 ${3:+B2t0}; do
      src=${s/S3t0/S3}; l=$(grep -h "^${src}_PP|" $SC/*.txt | head -1)
      l=$(echo "$l" | awk -F'|' -v id="${s}_$1" -v m="$1" 'BEGIN{OFS="|"} {$1=id; $3=m; print}')
      [ $s = S3t0 ] && l=$(echo "$l" | sed "s/W_ONSET=250/W_ONSET=0/")
      echo "$l"; done
    if [ -n "${3:-}" ]; then
      echo "MIDA_$1|ca|$1|4096|W_DMASK=grp:$A W_ONSET=250 W_MASK_SEED=11||full"
      echo "MIDAt0_$1|ca|$1|4096|W_DMASK=grp:$A W_ONSET=0 W_MASK_SEED=11||full"
      echo "MIDB_$1|ca|$1|4096|W_DMASK=grp:$B W_ONSET=250 W_MASK_SEED=11||full"
      echo "MIDBt0_$1|ca|$1|4096|W_DMASK=grp:$B W_ONSET=0 W_MASK_SEED=11||full"
      echo "MIDN_$1|ca|$1|1024|W_DMASK=grp:; W_ONSET=250 W_MASK_SEED=11||full"; fi; } | ins
  echo "S36_PAF_QUEUED $1 $2 $(date +%m-%d_%H:%M)" >> $ST; wk; }
hl() {   # health line at iteration $1
  L=runs/_console/$T.log
  echo "S36_PAF_H$1 $(grep -a -A40 "Learning iteration $(( $1 + 1 ))/" $L | grep -a -E 'Mean episode length|Surrogate loss|Mean action noise std' | tr -s ' ' | tr '\n' ';') | $(grep -a '\[SYM\] it ' $L | tail -3 | sed 's/.*mean //' | tr '\n' ' ') | $(grep -a '\[SYM\] first minibatch' $L | head -1 | cut -c1-200) tb=$(grep -a -c Traceback $L) $(date +%m-%d_%H:%M)" >> $ST; }
alive $T && exit 1
until ! alive go2w_mid256hp_s1 && ! alive go2w_mid256hpshare_s1 && [ $(grep -c "S33_M2H_TRAINED" $ST) -ge 2 ]; do sleep 60; done
echo "S36_PAF_WAITING for GPU$G free of our trainings $(date +%m-%d_%H:%M)" >> $ST
until [ "$(ours_gpu $G)" = 0 ]; do sleep 60; done
export GRAM_FAULT_FAMILY=1 GRAM_FF_MODE=kdead GRAM_HEAD_PEN=1 GRAM_SYM_AUG=1 GRAM_SYM_AUG_ISFIX=1
AR=$(sed "s/--max_iterations 10000/--max_iterations 20/" tmp/pp_args.txt)
bash scripts/run_wfam.sh $G $SM 1 $AR >> $ST
echo "$(date -Is) started $SM (§7.22 smoke, 20 it, GPU$G)" >> $PL
SL=runs/_console/$SM.log; t0=$(date +%s)
until grep -a -q "Learning iteration 19/20" $SL || ! alive $SM || [ $(( $(date +%s) - t0 )) -gt 900 ]; do sleep 10; done; sleep 20
if alive $SM; then
  for p in $(ps -u robotic_dog -o pid=,args= | grep -v grep | grep -- "source.train --run_name $SM " | grep -v timeout | awk '{print $1}'); do
    kill -INT $p && echo "$(date -Is) SIGINT $SM python pid $p (smoke done / validation phase; cmdline+owner checked by ps -u)" >> $PL; done
  sleep 40; fi
tb=$(grep -a -c Traceback $SL); last=$(grep -a "Learning iteration" $SL | tail -1 | grep -o "[0-9]*/" | tr -d /)
bad=$(grep -a "Mean reward:" $SL | awk '{v=$NF} v=="nan" || v=="inf" || v=="-inf" {n++} END {print n+0}')
hp=$(grep -a -c "\[HEADPEN\]" $SL); ls_=$(grep -a -c "\[LS\]" $SL); s1=$(grep -a -c "\[SYM\] GRAM_SYM_AUG=1" $SL); s4=$(grep -a -c "\[SYM-ISFIX\]" $SL)
s3=$(grep -a "\[SYM\] first minibatch" $SL | head -1)
echo "S36_PAF_SMOKE last_it $last tb $tb nonfinite $bad headpen $hp ls $ls_ sym $s1 isfix $s4 | $s3 $(date +%m-%d_%H:%M)" >> $ST
rm -rf $RUNS/*_$SM $I/cache/kit/$SM; echo "$(date -Is) deleted $SM run dir" >> $PL
if [ "$tb" != 0 ] || [ "$last" != 19 ] || [ "$bad" != 0 ] || [ "$hp" = 0 ] || [ "$s1" = 0 ] || [ "$s4" = 0 ] || [ -z "$s3" ] || [ "$ls_" != 0 ]; then
  echo "S36_PAF_SMOKE_FAILED $(date +%m-%d_%H:%M)" >> $ST; exit 1; fi
A_=$(cat tmp/pp_args.txt)
GRAM_SAVE_EVERY=2500 bash scripts/run_wfam.sh $G $T 20 $A_ >> $ST
echo "$(date -Is) started $T (§7.22, EXP-P + GRAM_HEAD_PEN=1 + GRAM_SYM_AUG=1 + GRAM_SYM_AUG_ISFIX=1, GPU$G alone)" >> $PL
echo "S36_PAF_TRAIN_START gpu$G $(date +%m-%d_%H:%M)" >> $ST
unset GRAM_FF_MODE GRAM_FAULT_FAMILY GRAM_HEAD_PEN GRAM_SYM_AUG GRAM_SYM_AUG_ISFIX
L=runs/_console/$T.log; sleep 120; d=$(ls -d $RUNS/*_$T | tail -1)
until grep -a -q "Learning iteration 801/" $L || ! alive $T; do sleep 60; done; hl 800
until grep -a -q "Learning iteration 2501/" $L || ! alive $T; do sleep 60; done; hl 2500
for c in 2500:PAF25:: 5000:PAF50:m: 7500:PAF75::; do
  n=${c%%:*}; r=${c#*:}; k=${r%%:*}; r=${r#*:}; mm=${r%%:*}
  until [ -f $d/model_$n.pt ] || ! alive $T; do sleep 120; done
  [ -f $d/model_$n.pt ] && { sleep 60; q $k model_$n.pt $mm; }
done
while alive $T; do sleep 120; done; sleep 60
ck=$(ls $d | grep "^model_[0-9]*.pt$" | sort -t_ -k2 -n | tail -1)
echo "S36_PAF_TRAINED $ck tb=$(grep -a -c Traceback $L) $(date +%m-%d_%H:%M)" >> $ST
[ "$ck" = model_9999.pt ] && q PAF100 $ck m
