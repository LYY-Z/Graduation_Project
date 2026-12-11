#!/bin/bash
# 12-11 §7.47 item 4 (coordinator): X1a = X1 (gpu_q19.sh X1: tmp/mini_args.txt, contextual_rl, GRAM_HEAD_PEN=1, GRAM_SYM_AUG=1, ISFIX off,
# NO faults = GRAM_FAULT_FAMILY=1 GRAM_FF_MODE=sets GRAM_FF_SETS=, 1500 it from scratch, seed 1, save every 500) with ONE change:
# the adaptive-KL learning-rate schedule replaced by a fixed lr = our standard initial value 1e-3 (GRAM_LR_FIXED=1e-3).
# (X1b "KL on the original half only" is NOT run: gram_ppo.py already does exactly that, as rsl-rl-lib 5.5.1 ppo.py:236-244.)
# 240 s check: [FF] mode sets: 1 equally, [HEADPEN], [SYM] GRAM_SYM_AUG=1, [LRFIX] line, no Traceback. End: x742.py every 100 it
# 500..1499 -> results/ca/x742_X1a.md, MIDN eval (key X1aNF). GPU fixed by argument. Status S81_*. Usage: gpu_q31.sh run <gpu>
I=/data3/robotic_dog/lyy_ws/gram_innov; RUNS=$I/runs/unitree_go2w_custom; SC=$I/scripts/cmap; ST=$I/logs_console/sp_status.log; J=$SC/ca_jobs_ppshare.txt
PL=logs_console/PAUSED_FOR_USER.txt; NIT=1500; PY=/data3/robotic_dog/lyy_ws/gram_compatibility/envs/lyy_gram_smoke_py311/bin/python
cd $I
alive() { ps -u robotic_dog -o args= | grep -v grep | grep -q -- "--run_name $1 "; }
wk() { ps -u robotic_dog -o args= | grep -v grep | grep -q "ca_worker.sh 1 pshw1 " || \
         setsid nohup bash $SC/ca_worker.sh 1 pshw1 $J > /dev/null 2>&1 < /dev/null & }
ours_ps() { local n=0; for p in $(ps -u robotic_dog -o pid=,args= | grep -v grep | grep -E "python -u (-m source.train|\S*train_moe_ft.py) --run_name" | grep -v "timeout" | grep -v "max_iterations 0" | awk '{print $1}'); do
    tr '\0' '\n' < /proc/$p/environ 2>/dev/null | grep -q "^CUDA_VISIBLE_DEVICES=$1$" && n=$((n+1)); done; echo $n; }
add() { grep -q "^${1%%|*}|" $J || echo "$1" >> $J; }
sigint() { for p in $(ps -u robotic_dog -o pid=,args= | grep -v grep | grep -- "source.train --run_name $1 " | grep -v timeout | awk '{print $1}'); do
    kill -INT $p && echo "$(date -Is) SIGINT $1 python pid $p ($2; cmdline+owner checked by ps -u)" >> $PL; done; }
lmid() { ( export $2; AR=$(sed "s/--max_iterations 10000/--max_iterations $NIT/" tmp/mini_args.txt); bash scripts/run_wfam.sh $3 $1 4 $AR >> $ST ); }
BASE="GRAM_FAULT_FAMILY=1 GRAM_FF_MODE=sets GRAM_FF_SETS= GRAM_HEAD_PEN=1 GRAM_SAVE_EVERY=500"
N=X1a; T=go2w_x747lrfix_s1; K=X1aNF; EXT="GRAM_SYM_AUG=1 GRAM_LR_FIXED=1e-3"; L=runs/_console/$T.log; G=${2:-}
[ "${1:-}" = run ] && [ -n "$G" ] || { echo "dry: $N T=$T env=$BASE $EXT cnt0=$(ours_ps 0) cnt1=$(ours_ps 1)"; exit 0; }
stop1() { echo "S81_STOPPED $N: $1 $(date +%m-%d_%H:%M)" >> $ST; echo "$(date -Is) gpu_q31 $N stopped: $1 (no retry)" >> $PL; exit 1; }
alive $T && stop1 "$T already running"
[ "$(ours_ps $G)" -le 1 ] || stop1 "GPU$G already has 2 of our trainings"
lmid $T "$BASE $EXT" $G
echo "$(date -Is) started $T (§7.47 item 4 $N: X1 recipe, no faults, $EXT, $NIT it, GPU$G)" >> $PL; echo "S81_TRAIN_START $T gpu$G $(date +%m-%d_%H:%M)" >> $ST
sleep 150; [ "$(ours_ps $G)" -ge 3 ] && { sigint $T "GPU$G had 3 of our trainings"; stop1 "3 trainings on GPU$G"; }
sleep 90
ff=$(grep -a -c "\[FF\] mode sets: 1 equally" $L); hp=$(grep -a -c "\[HEADPEN\]" $L); sy=$(grep -a -c "\[SYM\] GRAM_SYM_AUG=1" $L); tb=$(grep -a -c Traceback $L)
lf=$(grep -a "\[LRFIX\]" $L | head -1 | cut -c1-200); isf=$(grep -a -c "SYM-ISFIX" $L)
echo "S81_CHECK $T ff1 $ff headpen $hp sym $sy isfix-lines $isf tb $tb | $lf | $(grep -a 'Learning iteration' $L | tail -1 | tr -s ' ') $(date +%m-%d_%H:%M)" >> $ST
if [ "$ff" = 0 ] || [ "$hp" = 0 ] || [ "$sy" = 0 ] || [ "$isf" != 0 ] || [ "$tb" != 0 ] || ! echo "$lf" | grep -q "lr 0.001 fixed, schedule fixed"; then sigint $T "§7.47 X1a start check failed"; stop1 "start check failed"; fi
d=$(ls -d $RUNS/*_$T | tail -1)
while alive $T; do sleep 300; done; sleep 30
ck=$(ls $d | grep "^model_[0-9]*.pt$" | sort -t_ -k2 -n | tail -1)
echo "S81_TRAINED $T $ck tb=$(grep -a -c Traceback $L) $(date +%m-%d_%H:%M)" >> $ST
$PY $SC/x742.py 500,800,900,1000,1100,1200,1300,1400,1499 ${T#go2w_} > results/ca/x742_$N.md 2>&1
echo "S81_READ $N $(grep "^| ${T#go2w_} | 1499 " results/ca/x742_$N.md | head -1) $(date +%m-%d_%H:%M)" >> $ST
[ -n "$ck" ] || stop1 "no checkpoint"
grep -q "^$K|" $SC/cm_models.txt || echo "$K|$T|contextual_rl|full|$ck" >> $SC/cm_models.txt
add "MIDN_$K|ca|$K|1024|W_DMASK=grp:; W_ONSET=250 W_MASK_SEED=11||full"; wk
echo "S81_END $N queued MIDN_$K ($ck) $(date +%m-%d_%H:%M)" >> $ST
