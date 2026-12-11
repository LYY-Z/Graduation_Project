#!/bin/bash
# 12-11 §7.47 item 4, slot D chain after X1a (coordinator): all = X1 recipe (gpu_q19.sh X1: tmp/mini_args.txt, contextual_rl,
# GRAM_HEAD_PEN=1, GRAM_SYM_AUG=1, no faults = GRAM_FAULT_FAMILY=1 GRAM_FF_MODE=sets GRAM_FF_SETS=, seed 1, from scratch) +:
#   D1 X1c go2w_x747probe_s1 : GRAM_SYM_RATIO_PROBE=50 (printing only), 300 it
#   D2 X1d go2w_x747isfix_s1 : GRAM_SYM_AUG_ISFIX=1 (exact old log-prob of the mirrored copies; existing §7.21 B switch) + probe, 1500 it
#   X1e    go2w_x747augml_s1 : GRAM_MIRROR_LOSS=4.0 GRAM_SYM_AUG_MLOSS=1 (aug + detached mirror loss, official repeat form) + probe, 1500 it
# Each: 240 s check, at the end x742.py / x747.py readouts and [SYMPROBE] lines -> results/ca/x747_<N>.md, MIDN eval (key <N>NF).
# Runs one after the other on the given GPU; waits for X1a (go2w_x747lrfix_s1) first. Status S83_*. Usage: gpu_q32.sh run <gpu>
I=/data3/robotic_dog/lyy_ws/gram_innov; RUNS=$I/runs/unitree_go2w_custom; SC=$I/scripts/cmap; ST=$I/logs_console/sp_status.log; J=$SC/ca_jobs_ppshare.txt
PL=logs_console/PAUSED_FOR_USER.txt; PY=/data3/robotic_dog/lyy_ws/gram_compatibility/envs/lyy_gram_smoke_py311/bin/python
cd $I
alive() { ps -u robotic_dog -o args= | grep -v grep | grep -q -- "--run_name $1 "; }
wk() { ps -u robotic_dog -o args= | grep -v grep | grep -q "ca_worker.sh 1 pshw1 " || \
         setsid nohup bash $SC/ca_worker.sh 1 pshw1 $J > /dev/null 2>&1 < /dev/null & }
ours_ps() { local n=0; for p in $(ps -u robotic_dog -o pid=,args= | grep -v grep | grep -E "python -u (-m source.train|\S*train_moe_ft.py) --run_name" | grep -v "timeout" | grep -v "max_iterations 0" | awk '{print $1}'); do
    tr '\0' '\n' < /proc/$p/environ 2>/dev/null | grep -q "^CUDA_VISIBLE_DEVICES=$1$" && n=$((n+1)); done; echo $n; }
add() { grep -q "^${1%%|*}|" $J || echo "$1" >> $J; }
sigint() { for p in $(ps -u robotic_dog -o pid=,args= | grep -v grep | grep -- "source.train --run_name $1 " | grep -v timeout | awk '{print $1}'); do
    kill -INT $p && echo "$(date -Is) SIGINT $1 python pid $p ($2; cmdline+owner checked by ps -u)" >> $PL; done; }
BASE="GRAM_FAULT_FAMILY=1 GRAM_FF_MODE=sets GRAM_FF_SETS= GRAM_HEAD_PEN=1 GRAM_SAVE_EVERY=500 GRAM_SYM_AUG=1"
one() {   # one <name> <tag> <extra env> <its> <required regex ;-separated> <forbidden regex>
  local N=$1 T=$2 EXT="$3" NIT=$4 L=runs/_console/$2.log K=${1}NF
  [ "$(ours_ps $G)" -le 1 ] || { echo "S83_STOPPED $N: GPU$G has 2 of ours $(date +%m-%d_%H:%M)" >> $ST; echo "$(date -Is) gpu_q32 $N not started: GPU$G has 2 of ours" >> $PL; return 1; }
  ( export $BASE $EXT; AR=$(sed "s/--max_iterations 10000/--max_iterations $NIT/" tmp/mini_args.txt); bash scripts/run_wfam.sh $G $T 4 $AR >> $ST )
  echo "$(date -Is) started $T (§7.47 item 4 $N: X1 recipe, no faults, $EXT, $NIT it, GPU$G)" >> $PL; echo "S83_TRAIN_START $N $T gpu$G $(date +%m-%d_%H:%M)" >> $ST
  sleep 150; [ "$(ours_ps $G)" -ge 3 ] && { sigint $T "GPU$G had 3 of our trainings"; echo "S83_STOPPED $N 3 trainings" >> $ST; return 1; }
  sleep 90
  local ok=1 c miss=""; IFS=';' read -ra CH <<< "$5"; for c in "${CH[@]}"; do grep -a -q -E -- "$c" $L || { ok=0; miss="$miss|$c"; }; done
  [ -n "$6" ] && grep -a -q -E -- "$6" $L && { ok=0; miss="$miss|forbidden $6"; }
  local tb=$(grep -a -c Traceback $L)
  echo "S83_CHECK $N $T ok $ok tb $tb missing[$miss] | $(grep -a '\[SYMPROBE\] update 0 minibatch 0' $L | head -1 | cut -c1-330) | $(grep -a 'Learning iteration' $L | tail -1 | tr -s ' ') $(date +%m-%d_%H:%M)" >> $ST
  if [ $ok = 0 ] || [ "$tb" != 0 ]; then
    if alive $T; then sigint $T "§7.47 $N start check failed"; echo "S83_STOPPED $N start check failed" >> $ST; return 1; fi
    echo "S83_NOTE $N ended within 240 s (tb $tb) - recorded as a result $(date +%m-%d_%H:%M)" >> $ST; fi
  local d=$(ls -d $RUNS/*_$T | tail -1)
  while alive $T; do sleep 120; done; sleep 30
  local ck=$(ls $d | grep "^model_[0-9]*.pt$" | sort -t_ -k2 -n | tail -1) last=$(grep -a "Learning iteration" $L | tail -1 | grep -o "[0-9]*/" | tr -d /)
  echo "S83_TRAINED $N $T last_it $last $ck tb=$(grep -a -c Traceback $L) nan=$(grep -a -c -i 'nan' $L) $(date +%m-%d_%H:%M)" >> $ST
  local pts="100,200,299"; [ $NIT -gt 300 ] && pts="500,800,900,1000,1100,1200,1300,1400,1499"
  { echo "## $N $T (last it $last, $ck)"; $PY $SC/x742.py $pts ${T#go2w_} 2>&1 | grep -v Warn; echo; $PY $SC/x747.py 0 $NIT 100 ${T#go2w_} 2>&1 | grep -v Warn
    echo; echo '### [SYMPROBE] lines'; grep -a "\[SYMPROBE\]" $L | sed 's/^/    /'; } > results/ca/x747_$N.md
  echo "S83_READ $N $(grep "^| ${T#go2w_} | 1499 \|^| ${T#go2w_} | 299 " results/ca/x747_$N.md | head -1) $(date +%m-%d_%H:%M)" >> $ST
  [ -n "$ck" ] && { grep -q "^$K|" $SC/cm_models.txt || echo "$K|$T|contextual_rl|full|$ck" >> $SC/cm_models.txt
    add "MIDN_$K|ca|$K|1024|W_DMASK=grp:; W_ONSET=250 W_MASK_SEED=11||full"; wk; }
  echo "S83_END $N $(date +%m-%d_%H:%M)" >> $ST; }
G=${2:-}
[ "${1:-}" = run ] && [ -n "$G" ] || { echo "dry: cnt0=$(ours_ps 0) cnt1=$(ours_ps 1) X1a alive $(alive go2w_x747lrfix_s1 && echo y || echo n)"; exit 0; }
while alive go2w_x747lrfix_s1; do sleep 120; done; sleep 60
one X1c go2w_x747probe_s1 "GRAM_SYM_RATIO_PROBE=50" 300 "\[FF\] mode sets: 1 equally;\[HEADPEN\];\[SYM\] GRAM_SYM_AUG=1;\[SYMPROBE\] update 0 minibatch 0" "SYM-ISFIX|\[LRFIX\]|\[MLOSS\]"
one X1d go2w_x747isfix_s1 "GRAM_SYM_AUG_ISFIX=1 GRAM_SYM_RATIO_PROBE=50" 1500 "\[FF\] mode sets: 1 equally;\[HEADPEN\];\[SYM-ISFIX\];ISFIX 1\): max \|ratio-1\| original half 0.00e\+00 mirrored half 0.00e\+00" "\[LRFIX\]|\[MLOSS\]"
one X1e go2w_x747augml_s1 "GRAM_MIRROR_LOSS=4.0 GRAM_SYM_AUG_MLOSS=1 GRAM_SYM_RATIO_PROBE=50" 1500 "\[FF\] mode sets: 1 equally;\[HEADPEN\];\[SYM-MLOSS\];\[MLOSS\] GRAM_MIRROR_LOSS=4.0" "SYM-ISFIX|\[LRFIX\]"
echo "S83_CHAIN_END $(date +%m-%d_%H:%M)" >> $ST
