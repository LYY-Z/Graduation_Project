#!/bin/bash
# 12-09 §7.25 (coordinator ~20:50): upper-bound check for the front-leg weak spots. Four specialists fine-tuned from pphpshare
# model_9999 (go2w_pphpshare_s1: shared-leg actor with bit, GRAM_HEAD_PEN=1, EXP-P recipe tmp/pp_args.txt), 1500 it each, one
# fixed dead set each, fault from t=0 in every episode (GRAM_FAULT_FAMILY=1 GRAM_FF_MODE=sets GRAM_FF_SETS=<set> GRAM_FF_ONSET0=1):
#   bFL 8+12 (FL knee+wheel), bRL 10+14 (RL knee+wheel), aFL 4+8 (FL thigh+knee), aRL 6+10 (RL thigh+knee).
# GPU0, two side by side at a time. Usage: spec_run.sh smoke | run.  smoke: 20 it of bFL (resumed from model_9999).
# Evaluations (worker pshw1, before the first D720 line): each specialist on its own set, 4096 robots, fault at 5 s and from t0,
# mode full (normal eval rule), next to PHS100 and PP on the same set: SPC_<case>_{5s,t0}_<model>.
I=/data3/robotic_dog/lyy_ws/gram_innov; RUNS=$I/runs/unitree_go2w_custom; SC=$I/scripts/cmap; ST=$I/logs_console/sp_status.log; J=$SC/ca_jobs_ppshare.txt
MODE=${1:-smoke}; G=0; PL=logs_console/PAUSED_FOR_USER.txt; NIT=1500; LAST=model_11498.pt
SRC=$(ls $RUNS | grep "_go2w_pphpshare_s1$" | tail -1)
CASES="bFL:8+12 bRL:10+14 aFL:4+8 aRL:6+10"
cd $I
alive() { ps -u robotic_dog -o args= | grep -v grep | grep -q -- "--run_name $1 "; }
wk() { ps -u robotic_dog -o args= | grep -v grep | grep -q "ca_worker.sh 1 pshw1 " || \
         setsid nohup bash $SC/ca_worker.sh 1 pshw1 $J > /dev/null 2>&1 < /dev/null & }
ours_gpu() { nvidia-smi --query-compute-apps=pid --format=csv,noheader -i $1 | while read -r p; do
      tr '\0' ' ' < /proc/$p/cmdline 2>/dev/null | grep -E -q "lyy_ws.*(source.train|train_moe_ft)" && echo x; done | wc -l; }
ins() {
  L=$(cat); for i in 1 2 3 4 5 6 7 8 9 10; do cp $J $J.st
    echo "$L" | while IFS= read -r l; do grep -q "^${l%%|*}|" $J.st || echo "$l"; done > $J.snl
    awk -v nf=$J.snl 'BEGIN{while((getline l < nf) > 0) a[++n] = l} !d && /^D720/ {for (i = 1; i <= n; i++) print a[i]; d = 1} {print}
         END {if (!d) for (i = 1; i <= n; i++) print a[i]}' $J.st > $J.stn
    if cmp -s $J $J.st; then mv $J.stn $J; rm -f $J.st $J.snl; return; fi; rm -f $J.st $J.stn $J.snl; sleep 3; done; }
launch() {   # launch <tag> <set> <iterations>
  ( export GRAM_FAULT_FAMILY=1 GRAM_FF_MODE=sets GRAM_FF_SETS="$2" GRAM_FF_ONSET0=1 GRAM_HEAD_PEN=1 GRAM_LEGSHARE=1 GRAM_SAVE_EVERY=500
    AR=$(sed "s/--max_iterations 10000/--max_iterations $3/" tmp/pp_args.txt)
    bash scripts/run_wfam.sh $G $1 8 $AR --load_run $SRC --checkpoint model_9999.pt >> $ST ); }
if [ "$MODE" = smoke ]; then
  SM=go2w_spec_smoke
  until [ "$(ours_gpu $G)" -le 1 ]; do sleep 60; done
  launch $SM 8+12 20
  echo "$(date -Is) started $SM (§7.25 smoke, 20 it from pphpshare model_9999, GPU$G)" >> $PL
  SL=runs/_console/$SM.log; t0=$(date +%s)
  until grep -a -q "Learning iteration 10018/" $SL || ! alive $SM || [ $(( $(date +%s) - t0 )) -gt 900 ]; do sleep 10; done; sleep 20
  if alive $SM; then
    for p in $(ps -u robotic_dog -o pid=,args= | grep -v grep | grep -- "source.train --run_name $SM " | grep -v timeout | awk '{print $1}'); do
      kill -INT $p && echo "$(date -Is) SIGINT $SM python pid $p (smoke done / validation phase; cmdline+owner checked by ps -u)" >> $PL; done
    sleep 40; fi
  tb=$(grep -a -c Traceback $SL); first=$(grep -a "Learning iteration" $SL | head -1 | tr -s ' '); last=$(grep -a "Learning iteration" $SL | tail -1 | tr -s ' ')
  ld=$(grep -a "Loading model checkpoint" $SL | head -1 | cut -c1-200); ls1=$(grep -a -c "\[LS\] GRAM_LEGSHARE=1" $SL); hp=$(grep -a -c "\[HEADPEN\]" $SL)
  ff=$(grep -a -o "\[FF\] mode sets: [0-9]* equally likely sets \[[^]]*\]" $SL | head -1); o0=$(grep -a -o "onset0=[0-9.]*" $SL | head -1)
  el=$(grep -a "Mean episode length" $SL | head -3 | tr -s ' ' | tr '\n' ';')
  echo "S39_SPEC_SMOKE tb $tb | $first | $last | $ld | ls $ls1 headpen $hp | $ff $o0 | $el $(date +%m-%d_%H:%M)" >> $ST
  rm -rf $RUNS/*_$SM $I/cache/kit/$SM; echo "$(date -Is) deleted $SM run dir" >> $PL
  if [ "$tb" != 0 ] || [ -z "$ld" ] || [ "$ls1" = 0 ] || [ "$hp" = 0 ] || [ "$o0" != "onset0=1.0" ]; then echo "S39_SPEC_SMOKE_FAILED $(date +%m-%d_%H:%M)" >> $ST; exit 1; fi
  exit 0; fi
[ "$MODE" = run ] || exit 1
# baseline evaluations on the same sets can run at once (eval only)
{ for c in $CASES; do k=${c%%:*}; s=${c#*:}
    for m in PHS100:GRAM_LEGSHARE=1 PP:; do mk=${m%%:*}; pf=${m#*:}; pf=${pf:+$pf }
      echo "SPC_${k}_5s_$mk|ca|$mk|4096|${pf}W_DMASK=grp:$s W_ONSET=250 W_MASK_SEED=11||full"
      echo "SPC_${k}_t0_$mk|ca|$mk|4096|${pf}W_DMASK=grp:$s W_ONSET=0 W_MASK_SEED=11||full"; done; done; } | ins
wk; echo "S39_SPEC_BASE_QUEUED $(date +%m-%d_%H:%M)" >> $ST
for c in $CASES; do k=${c%%:*}; s=${c#*:}; tag=go2w_spec${k}_s1
  until [ "$(ours_gpu $G)" -lt 2 ]; do sleep 60; done
  launch $tag $s $NIT
  echo "$(date -Is) started $tag (§7.25 specialist dead [$s] from t0, from pphpshare model_9999, $NIT it, GPU$G)" >> $PL
  echo "S39_SPEC_TRAIN_START $tag [$s] gpu$G $(date +%m-%d_%H:%M)" >> $ST
  ( L=runs/_console/$tag.log; sleep 200; while alive $tag; do sleep 120; done; sleep 30
    d=$(ls -d $RUNS/*_$tag | tail -1); ck=$(ls $d | grep "^model_[0-9]*.pt$" | sort -t_ -k2 -n | tail -1)
    echo "S39_SPEC_TRAINED $tag $ck tb=$(grep -a -c Traceback $L) | $(grep -a 'Mean episode length' $L | tail -1 | tr -s ' ') $(date +%m-%d_%H:%M)" >> $ST
    if [ "$ck" = $LAST ]; then K=SPC$k
      grep -q "^$K|" $SC/cm_models.txt || echo "$K|$tag|contextual_rl|full|$ck" >> $SC/cm_models.txt
      { echo "SPC_${k}_5s_$K|ca|$K|4096|GRAM_LEGSHARE=1 W_DMASK=grp:$s W_ONSET=250 W_MASK_SEED=11||full"
        echo "SPC_${k}_t0_$K|ca|$K|4096|GRAM_LEGSHARE=1 W_DMASK=grp:$s W_ONSET=0 W_MASK_SEED=11||full"; } | ins
      echo "S39_SPEC_QUEUED $K $(date +%m-%d_%H:%M)" >> $ST; wk; fi ) &
  sleep 240
done
wait
echo "S39_SPEC_ALL_DONE $(date +%m-%d_%H:%M)" >> $ST
