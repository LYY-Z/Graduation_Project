#!/bin/bash
# 12-10 21:30 copy with priority 92 instead of 68 (coordinator queue reorder; logic unchanged)
# 12-10 ~20:00 coordinator, S7.42: are the symmetry-method failures specific to the fault task? Priority 68 (after H, before PLR).
#   X1 = mid64hpaugstd's recipe (tmp/mini_args.txt, contextual_rl, GRAM_HEAD_PEN=1, GRAM_SYM_AUG=1, ISFIX off) with NO faults
#   X2 = mid64hpml's recipe (GRAM_MIRROR_LOSS=<tmp/ml_coeff.txt>, detached target) with NO faults
# No faults = GRAM_FAULT_FAMILY=1 GRAM_FF_MODE=sets with GRAM_FF_SETS empty: the list is one empty set, so every episode is
# healthy (fault_family.py: km = setmask[randint], setmask all False); motor-strength domain randomisation (U[0.8,1.2]) unchanged.
# 1500 it from scratch, seed 1, 4096 envs, GRAM_SAVE_EVERY=500. No separate smoke: 240 s after launch the log must show
# '[FF] mode sets: 1 equally', [HEADPEN], the method's switch line and no Traceback, else the run is stopped (SIGINT) and reported.
# At the end: x742.py readout (it 500/1000/1499) to results/ca/x742_<N>.md and one MIDN eval (no-fault tracking) of the last ckpt.
# Usage: gpu_q19.sh X1|X2 [run]   (without "run": dry check only). Status S69_*.
I=/data3/robotic_dog/lyy_ws/gram_innov; RUNS=$I/runs/unitree_go2w_custom; SC=$I/scripts/cmap; ST=$I/logs_console/sp_status.log; J=$SC/ca_jobs_ppshare.txt
PL=logs_console/PAUSED_FOR_USER.txt; NIT=1500; Q=$I/tmp/q13; PY=/data3/robotic_dog/lyy_ws/gram_compatibility/envs/lyy_gram_smoke_py311/bin/python
cd $I; mkdir -p $Q
alive() { ps -u robotic_dog -o args= | grep -v grep | grep -q -- "--run_name $1 "; }
wk() { ps -u robotic_dog -o args= | grep -v grep | grep -q "ca_worker.sh 1 pshw1 " || \
         setsid nohup bash $SC/ca_worker.sh 1 pshw1 $J > /dev/null 2>&1 < /dev/null & }
ours_gpu() { nvidia-smi --query-compute-apps=pid --format=csv,noheader -i $1 | while read -r p; do
      tr '\0' ' ' < /proc/$p/cmdline 2>/dev/null | grep -E -q "lyy_ws.*(source.train|train_moe_ft)" && echo x; done | wc -l; }
ours_ps() { local n=0; for p in $(ps -u robotic_dog -o pid=,args= | grep -v grep | grep -E "python -u -m source.train --run_name" | grep -v "timeout" | awk '{print $1}'); do
    tr '\0' '\n' < /proc/$p/environ 2>/dev/null | grep -q "^CUDA_VISIBLE_DEVICES=$1$" && n=$((n+1)); done; echo $n; }
cnt() { local a=$(ours_ps $1) b=$(ours_gpu $1); echo $(( a > b ? a : b )); }
add() { grep -q "^${1%%|*}|" $J || echo "$1" >> $J; }
prio_ok() { local me=$1 w b; for w in $Q/*.wait; do [ -e "$w" ] || continue; b=$(basename $w .wait)
    [ "${b%%_*}" -lt "$me" ] && [ ! -e $Q/$b.started ] && return 1; done; return 0; }
take() {   # take <prio> <tag> <launcher> <args...>; sets GG
  local P=$1 T=$2; shift 2
  while true; do
    if prio_ok $P; then for g in 0 1; do
      local LK=$I/tmp/g${g}_launch.lock
      if mkdir $LK 2> /dev/null; then
        if [ "$(cnt $g)" -le 1 ] && prio_ok $P; then
          "$@" $g; local t0=$(date +%s); until alive $T || [ $(( $(date +%s) - t0 )) -gt 120 ]; do sleep 5; done; sleep 10; rmdir $LK
          GG=$g; return 0; fi
        rmdir $LK; fi
    done; fi
    sleep 30; done; }
sigint() { for p in $(ps -u robotic_dog -o pid=,args= | grep -v grep | grep -- "source.train --run_name $1 " | grep -v timeout | awk '{print $1}'); do
    kill -INT $p && echo "$(date -Is) SIGINT $1 python pid $p ($2; cmdline+owner checked by ps -u)" >> $PL; done; }
lmid() {   # lmid <tag> <env string> <gpu>: mini_args recipe from scratch, NIT iterations
  ( export $2; AR=$(sed "s/--max_iterations 10000/--max_iterations $NIT/" tmp/mini_args.txt)
    bash scripts/run_wfam.sh $3 $1 4 $AR >> $ST ); }

N=$1; CF=$(cat tmp/ml_coeff.txt 2>/dev/null)
BASE="GRAM_FAULT_FAMILY=1 GRAM_FF_MODE=sets GRAM_FF_SETS= GRAM_HEAD_PEN=1 GRAM_SAVE_EVERY=500"
case $N in
  X1) T=go2w_x742nfaug_s1; K=X1NF; EXT="GRAM_SYM_AUG=1"; REQ='\[SYM\] GRAM_SYM_AUG=1';;
  X2) T=go2w_x742nfml_s1; K=X2NF; EXT="GRAM_MIRROR_LOSS=$CF"; REQ='\[MLOSS\] GRAM_MIRROR_LOSS=';;
  *) echo "usage: gpu_q19.sh X1|X2 [run]"; exit 1;;
esac
[ "${2:-}" = run ] || { echo "$N T=$T env=$BASE $EXT cf=$CF cnt0=$(cnt 0) cnt1=$(cnt 1) markers: $(ls $Q | tr '\n' ' ') prio_ok92=$(prio_ok 92 && echo y || echo n)"; exit 0; }
L=runs/_console/$T.log; M=$Q/92_$N
stop1() { echo "S69_STOPPED $N: $1 $(date +%m-%d_%H:%M)" >> $ST; echo "$(date -Is) gpu_q19 $N stopped: $1 (no retry)" >> $PL; touch $M.started; exit 1; }
[ $N = X2 ] && [ -z "$CF" ] && stop1 "no tmp/ml_coeff.txt"
alive $T && stop1 "$T already running"
touch $M.wait; echo "S69_Q19_START 92 $N $T no-fault ($EXT) $(date +%m-%d_%H:%M)" >> $ST
take 92 $T lmid $T "$BASE $EXT"; G=$GG; touch $M.started
echo "$(date -Is) started $T (S7.42 $N, no faults, $EXT, $NIT it, GPU$G)" >> $PL; echo "S69_TRAIN_START $T gpu$G $(date +%m-%d_%H:%M)" >> $ST
sleep 150; [ "$(cnt $G)" -ge 3 ] && { sigint $T "GPU$G had 3 of our trainings"; stop1 "3 trainings on GPU$G"; }
sleep 90
ff=$(grep -a -c "\[FF\] mode sets: 1 equally" $L); hp=$(grep -a -c "\[HEADPEN\]" $L); rq=$(grep -a -E "$REQ" $L | head -1 | cut -c1-200); tb=$(grep -a -c Traceback $L)
echo "S69_CHECK $T ff1 $ff headpen $hp tb $tb | $rq | $(grep -a 'Learning iteration' $L | tail -1 | tr -s ' ') $(date +%m-%d_%H:%M)" >> $ST
if [ "$ff" = 0 ] || [ "$hp" = 0 ] || [ -z "$rq" ] || [ "$tb" != 0 ]; then sigint $T "S7.42 start check failed"; stop1 "start check failed"; fi
d=$(ls -d $RUNS/*_$T | tail -1)
while alive $T; do sleep 120; done; sleep 30
ck=$(ls $d | grep "^model_[0-9]*.pt$" | sort -t_ -k2 -n | tail -1)
echo "S69_TRAINED $T $ck tb=$(grep -a -c Traceback $L) $(date +%m-%d_%H:%M)" >> $ST
$PY $SC/x742.py 500,1000,1499 ${T#go2w_} > results/ca/x742_$N.md 2>&1
echo "S69_READ $N $(grep "^| ${T#go2w_} | 1499 " results/ca/x742_$N.md | head -1) $(date +%m-%d_%H:%M)" >> $ST
[ -n "$ck" ] || stop1 "no checkpoint"
grep -q "^$K|" $SC/cm_models.txt || echo "$K|$T|contextual_rl|full|$ck" >> $SC/cm_models.txt
add "MIDN_$K|ca|$K|1024|W_DMASK=grp:; W_ONSET=250 W_MASK_SEED=11||full"; wk
echo "S69_END $N queued MIDN_$K ($ck) $(date +%m-%d_%H:%M)" >> $ST
