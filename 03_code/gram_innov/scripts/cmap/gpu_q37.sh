#!/bin/bash
# 12-11 ~15:50 coordinator, S7.47: X2n = X2 (go2w_x742nfml_s1: no faults + mirror loss 4.0, DETACHED target) with
#   GRAM_MIRROR_LOSS_NODETACH=1 (both sides get gradients = Yu et al. official-code form, as MMLo / MMLc). The only new run allowed.
# Rule (S7.42, written before the result): it 1499 episode length >= 900 and tracking >= 0.70 -> "trains normally: the both-sides
#   form fails only with faults"; otherwise "collapses: the form itself is unstable in our setup regardless of faults".
# Slot: the first one that frees = after C1c (wrapper gpu_q30.sh gone and go2w_pkSc_s1 not training) or after the X1 chain
#   (wrapper gpu_q32.sh gone). Waiting on the wrappers (not on a momentary GPU count) so we never take the gap between X1c/X1d/X1e.
# Then the GPU must have <= 1 of our trainings on two checks 120 s apart. Same recipe/launcher as gpu_q19.sh X2, 1500 it, seed 1.
# Usage: gpu_q37.sh [run]   (without "run": dry check only). Status S90_*.
I=/data3/robotic_dog/lyy_ws/gram_innov; RUNS=$I/runs/unitree_go2w_custom; SC=$I/scripts/cmap; ST=$I/logs_console/sp_status.log; J=$SC/ca_jobs_ppshare.txt
PL=logs_console/PAUSED_FOR_USER.txt; NIT=1500; PY=/data3/robotic_dog/lyy_ws/gram_compatibility/envs/lyy_gram_smoke_py311/bin/python
cd $I
alive() { ps -u robotic_dog -o args= | grep -v grep | grep -q -- "--run_name $1 "; }
wrap() { ps -u robotic_dog -o args= | grep -v grep | grep -q "bash .*$1"; }
wk() { ps -u robotic_dog -o args= | grep -v grep | grep -q "ca_worker.sh 1 pshw1 " || \
         setsid nohup bash $SC/ca_worker.sh 1 pshw1 $J > /dev/null 2>&1 < /dev/null & }
ours_gpu() { nvidia-smi --query-compute-apps=pid --format=csv,noheader -i $1 | while read -r p; do
      tr '\0' ' ' < /proc/$p/cmdline 2>/dev/null | grep -E -q "lyy_ws.*(source.train|train_moe_ft)" && echo x; done | wc -l; }
ours_ps() { local n=0; for p in $(ps -u robotic_dog -o pid=,args= | grep -v grep | grep -E "python -u -m source.train --run_name" | grep -v "timeout" | awk '{print $1}'); do
    tr '\0' '\n' < /proc/$p/environ 2>/dev/null | grep -q "^CUDA_VISIBLE_DEVICES=$1$" && n=$((n+1)); done; echo $n; }
cnt() { local a=$(ours_ps $1) b=$(ours_gpu $1); echo $(( a > b ? a : b )); }
add() { grep -q "^${1%%|*}|" $J || echo "$1" >> $J; }
sigint() { for p in $(ps -u robotic_dog -o pid=,args= | grep -v grep | grep -- "source.train --run_name $1 " | grep -v timeout | awk '{print $1}'); do
    kill -INT $p && echo "$(date -Is) SIGINT $1 python pid $p ($2; cmdline+owner checked by ps -u)" >> $PL; done; }
lmid() { ( export $2; AR=$(sed "s/--max_iterations 10000/--max_iterations $NIT/" tmp/mini_args.txt)
    bash scripts/run_wfam.sh $3 $1 4 $AR >> $ST ); }
CF=$(cat tmp/ml_coeff.txt 2>/dev/null)
T=go2w_x742nfmlo_s1; K=X2nNF; N=X2n
BASE="GRAM_FAULT_FAMILY=1 GRAM_FF_MODE=sets GRAM_FF_SETS= GRAM_HEAD_PEN=1 GRAM_SAVE_EVERY=500"; EXT="GRAM_MIRROR_LOSS=$CF GRAM_MIRROR_LOSS_NODETACH=1"
# Freed = the wrapper wrote its end/stop status line and the training is gone (a wrapper's setsid eval-worker fork keeps the
# wrapper's command line in ps, so ps on the wrapper name is not usable). X1 chain: its last run X1e (go2w_x747augml_s1 / S83_END X1e).
freed() { if grep -a -q "^S80_END\|^S80_STOPPED" $ST && ! alive go2w_pkSc_s1; then echo C; return 0; fi
          if grep -a -q "^S83_END X1e\|^S83_STOPPED" $ST && ! ps -u robotic_dog -o args= | grep -v grep | grep -q -- "--run_name go2w_x747"; then echo D; return 0; fi; return 1; }
[ "${1:-}" = run ] || { echo "$N T=$T env=$BASE $EXT cf=$CF cnt0=$(cnt 0) cnt1=$(cnt 1) q30=$(wrap gpu_q30.sh && echo up || echo gone) q32=$(wrap gpu_q32.sh && echo up || echo gone) pkSc=$(alive go2w_pkSc_s1 && echo up || echo gone) freed=$(freed || echo none)"; exit 0; }
L=runs/_console/$T.log
stop1() { echo "S90_STOPPED $N: $1 $(date +%m-%d_%H:%M)" >> $ST; echo "$(date -Is) gpu_q37 $N stopped: $1 (no retry)" >> $PL; exit 1; }
[ "$CF" = 4.0 ] || stop1 "tmp/ml_coeff.txt is '$CF', expected 4.0 (X2's weight)"
alive $T && stop1 "$T already running"
echo "S90_WAIT $N $T no-fault ($EXT) waits for C1c or X1 chain to free a slot $(date +%m-%d_%H:%M)" >> $ST
while true; do
  if S=$(freed); then
    for g in 0 1; do
      if [ "$(cnt $g)" -le 1 ]; then sleep 120; if [ "$(cnt $g)" -le 1 ]; then G=$g; break 2; fi; fi
    done
  fi
  sleep 60
done
lmid $T "$BASE $EXT" $G
echo "$(date -Is) started $T (S7.47 X2n: X2 + NODETACH, no faults, $EXT, $NIT it, GPU$G, slot freed by $S; coordinator 12-11 ~15:50)" >> $PL
echo "S90_TRAIN_START $T gpu$G slot $S $(date +%m-%d_%H:%M)" >> $ST
sleep 150; [ "$(cnt $G)" -ge 3 ] && { sigint $T "GPU$G had 3 of our trainings"; stop1 "3 trainings on GPU$G"; }
sleep 90
ff=$(grep -a -c "\[FF\] mode sets: 1 equally" $L); hp=$(grep -a -c "\[HEADPEN\]" $L); ml=$(grep -a "\[MLOSS\] GRAM_MIRROR_LOSS=" $L | head -1 | cut -c1-200)
nd=$(grep -a -c "\[MLOSS\] GRAM_MIRROR_LOSS_NODETACH=1: target M mean(o, c) NOT detached" $L); tb=$(grep -a -c Traceback $L)
echo "S90_CHECK $T ff1 $ff headpen $hp nodetach-lines $nd tb $tb | $ml | $(grep -a 'Learning iteration' $L | tail -1 | tr -s ' ') $(date +%m-%d_%H:%M)" >> $ST
if [ "$ff" = 0 ] || [ "$hp" = 0 ] || [ -z "$ml" ] || [ "$nd" = 0 ] || [ "$tb" != 0 ]; then sigint $T "X2n start check failed"; stop1 "start check failed"; fi
d=$(ls -d $RUNS/*_$T | tail -1)
while alive $T; do sleep 300; done; sleep 30
ck=$(ls $d | grep "^model_[0-9]*.pt$" | sort -t_ -k2 -n | tail -1)
echo "S90_TRAINED $T $ck tb=$(grep -a -c Traceback $L) $(date +%m-%d_%H:%M)" >> $ST
$PY $SC/x742.py 100,200,300,400,500,800,1000,1200,1499 ${T#go2w_} x742nfml_s1 > results/ca/x742_$N.md 2>&1
echo "S90_READ $N $(grep "^| ${T#go2w_} | 1499 " results/ca/x742_$N.md | head -1) $(date +%m-%d_%H:%M)" >> $ST
[ -n "$ck" ] || stop1 "no checkpoint"
grep -q "^$K|" $SC/cm_models.txt || echo "$K|$T|contextual_rl|full|$ck" >> $SC/cm_models.txt
add "MIDN_$K|ca|$K|1024|W_DMASK=grp:; W_ONSET=250 W_MASK_SEED=11||full"; wk
echo "S90_END $N queued MIDN_$K ($ck) $(date +%m-%d_%H:%M)" >> $ST
