#!/bin/bash
# 12-10 coordinator "GO MMLc", S7.45 (4): Yu et al. 2018 full method = MMLo's recipe (gpu0_plan11.sh C2: tmp/mini_args.txt,
# contextual_rl, GRAM_FAULT_FAMILY=1 GRAM_FF_MODE=sets with the mid64 list (A x7 + 192 empties), GRAM_HEAD_PEN=1,
# GRAM_MIRROR_LOSS=4.0 GRAM_MIRROR_LOSS_NODETACH=1, seed 1, 4096 envs, 5000 it, save every 2500) + GRAM_YU_ASSIST=1
# (yu_assist.py: SPD balance + propelling forces, gain schedule, stage curriculum). Key MMLc5k, same five evals as MMLo (MIDA,
# MIDAt0, MIDN, MIDB, MIDBt0), evaluated WITHOUT assistance (ca_eval never loads yu_assist).
# Priority 95 (after PLR 90; MOE100 gets 92 when its gate passes). No separate smoke: 240 s after launch the log must show the
# switch lines, else SIGINT and report. Gate at it 500 (coordinator): STOP only if episode length at it 500 < at it 250 AND < 518
# (mid64hp at it 500); otherwise continue to 5000. Status S73_*.
I=/data3/robotic_dog/lyy_ws/gram_innov; RUNS=$I/runs/unitree_go2w_custom; SC=$I/scripts/cmap; ST=$I/logs_console/sp_status.log; J=$SC/ca_jobs_ppshare.txt
PL=logs_console/PAUSED_FOR_USER.txt; NIT=5000; Q=$I/tmp/q13; PY=/data3/robotic_dog/lyy_ws/gram_compatibility/envs/lyy_gram_smoke_py311/bin/python
cd $I; mkdir -p $Q
alive() { ps -u robotic_dog -o args= | grep -v grep | grep -q -- "--run_name $1 "; }
wk() { ps -u robotic_dog -o args= | grep -v grep | grep -q "ca_worker.sh 1 pshw1 " || \
         setsid nohup bash $SC/ca_worker.sh 1 pshw1 $J > /dev/null 2>&1 < /dev/null & }
ours_gpu() { nvidia-smi --query-compute-apps=pid --format=csv,noheader -i $1 | while read -r p; do
      tr '\0' ' ' < /proc/$p/cmdline 2>/dev/null | grep -E -q "lyy_ws.*(source.train|train_moe_ft)" && echo x; done | wc -l; }
ours_ps() { local n=0; for p in $(ps -u robotic_dog -o pid=,args= | grep -v grep | grep -E "python -u (-m source.train|\S*train_moe_ft.py) --run_name" | grep -v "timeout" | awk '{print $1}'); do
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
P=$I/results/ca/mid64_pick.txt; A=$(grep "^A_LIST=" $P | cut -d= -f2); B=$(grep "^B_LIST=" $P | cut -d= -f2)
SETS=""; for c in ${A//;/ }; do for r in 1 2 3 4 5 6 7; do SETS="$SETS;$c"; done; done
for r in $(seq 192); do SETS="$SETS;"; done; SETS=${SETS#;}
EC="GRAM_FAULT_FAMILY=1 GRAM_FF_MODE=sets GRAM_HEAD_PEN=1 GRAM_MIRROR_LOSS=4.0 GRAM_MIRROR_LOSS_NODETACH=1 GRAM_YU_ASSIST=1 GRAM_SAVE_EVERY=2500"
lyu() {   # lyu <tag> <gpu>
  ( export $EC; export GRAM_FF_SETS="$SETS"; AR=$(sed "s/--max_iterations 10000/--max_iterations $NIT/" tmp/mini_args.txt)
    bash scripts/run_wfam.sh $2 $1 14 $AR >> $ST ); }
qm() {   # mid64 eval set <key>
  add "MIDA_$1|ca|$1|4096|W_DMASK=grp:$A W_ONSET=250 W_MASK_SEED=11||full"
  add "MIDAt0_$1|ca|$1|4096|W_DMASK=grp:$A W_ONSET=0 W_MASK_SEED=11||full"
  add "MIDN_$1|ca|$1|1024|W_DMASK=grp:; W_ONSET=250 W_MASK_SEED=11||full"
  add "MIDB_$1|ca|$1|4096|W_DMASK=grp:$B W_ONSET=250 W_MASK_SEED=11||full"
  add "MIDBt0_$1|ca|$1|4096|W_DMASK=grp:$B W_ONSET=0 W_MASK_SEED=11||full"
  echo "S73_QUEUED $1 $(date +%m-%d_%H:%M)" >> $ST; wk; }
eplen() {   # eplen <run dir> <it>: Train/mean_episode_length at the last logged step <= it
  $PY - "$1" "$2" << 'EOF'
import sys, glob
from tensorboard.backend.event_processing.event_accumulator import EventAccumulator
ea = EventAccumulator(sys.argv[1], size_guidance={"scalars": 0}); ea.Reload()
ev = [e for e in ea.Scalars("Train/mean_episode_length") if e.step <= int(sys.argv[2])]
print(f"{ev[-1].value:.1f}" if ev else "nan")
EOF
}
T=go2w_mid64hpmlc_s1; K=MMLc5k; L=runs/_console/$T.log; M=$Q/95_MMLc
[ "${1:-}" = run ] || { echo "T=$T env=$EC nsets=$(echo "$SETS" | tr ';' '\n' | wc -l) cnt0=$(cnt 0) cnt1=$(cnt 1) prio_ok95=$(prio_ok 95 && echo y || echo n)"; exit 0; }
stop1() { echo "S73_STOPPED MMLc: $1 $(date +%m-%d_%H:%M)" >> $ST; echo "$(date -Is) gpu_q23 MMLc stopped: $1 (no retry)" >> $PL; touch $M.started; exit 1; }
alive $T && stop1 "$T already running"
touch $M.wait; echo "S73_Q23_START 95 MMLc $T ($EC) $(date +%m-%d_%H:%M)" >> $ST
take 95 $T lyu $T; G=$GG; touch $M.started
echo "$(date -Is) started $T (S7.45 MMLc, $EC, mid64 sets, from scratch, $NIT it, GPU$G)" >> $PL; echo "S73_TRAIN_START $T gpu$G $(date +%m-%d_%H:%M)" >> $ST
sleep 150; [ "$(cnt $G)" -ge 3 ] && { sigint $T "GPU$G had 3 of our trainings"; stop1 "3 trainings on GPU$G"; }
sleep 90
ff=$(grep -a -c "\[FF\] mode sets: 640 equally" $L); hp=$(grep -a -c "\[HEADPEN\]" $L); ml=$(grep -a -c "\[MLOSS\] GRAM_MIRROR_LOSS=4.0" $L)
nd=$(grep -a -c "\[MLOSS\] GRAM_MIRROR_LOSS_NODETACH=1" $L); yu=$(grep -a "\[YU\] GRAM_YU_ASSIST=1" $L | head -1 | cut -c1-300)
ck=$(grep -a "\[YU-CHK\]" $L | head -1 | cut -c1-300); ls1=$(grep -a -c "\[LS\]" $L); tb=$(grep -a -c Traceback $L)
echo "S73_CHECK $T ff640 $ff headpen $hp mloss $ml nodetach $nd ls $ls1 tb $tb | $yu | $ck | $(grep -a 'Learning iteration' $L | tail -1 | tr -s ' ') $(date +%m-%d_%H:%M)" >> $ST
if [ "$ff" = 0 ] || [ "$hp" = 0 ] || [ "$ml" = 0 ] || [ "$nd" = 0 ] || [ -z "$yu" ] || [ -z "$ck" ] || [ "$ls1" != 0 ] || [ "$tb" != 0 ]; then
  sigint $T "S7.45 MMLc start check failed"; stop1 "start check failed"; fi
d=$(ls -d $RUNS/*_$T | tail -1)
until grep -a -q "Learning iteration 502/" $L || ! alive $T; do sleep 120; done
alive $T || stop1 "ended before it 500 (tb $(grep -a -c Traceback $L))"
sleep 30; l250=$(eplen $d 250); l500=$(eplen $d 500)
ne=$(grep -a -c "stage advance (conditions met)" $L); nf=$(grep -a -c "stage advance (stage sample cap" $L)
echo "S73_GATE500 $T eplen it250 $l250 it500 $l500 (collapse = it500 < it250 and < 518) | advances earned $ne forced $nf | $(grep -a '\[YU\] it' $L | grep -v advance | tail -1 | cut -c1-400) $(date +%m-%d_%H:%M)" >> $ST
$PY $SC/x742.py 250,500 ${T#go2w_} > results/ca/x745_mmlc500.md 2>&1
if $PY -c "import sys; a, b = float(sys.argv[1]), float(sys.argv[2]); sys.exit(0 if (b < a and b < 518) else 1)" $l250 $l500; then
  sigint $T "S7.45 MMLc gate: collapsed at it 500"; stop1 "collapsed at it 500 (eplen $l250 -> $l500)"; fi
echo "S73_CONTINUE $T to $NIT $(date +%m-%d_%H:%M)" >> $ST
while alive $T; do sleep 120; done; sleep 30
ck=$(ls $d | grep "^model_[0-9]*.pt$" | sort -t_ -k2 -n | tail -1)
z0=$(grep -a "final: return threshold" $L | head -1 | cut -c1-200); off=$(grep -a "assistance off for the rest of training" $L | head -1 | cut -c1-200)
echo "S73_TRAINED $T $ck tb=$(grep -a -c Traceback $L) | schedule zero: ${z0:-never} | assistance off: ${off:-never} | advances earned $(grep -a -c 'stage advance (conditions met)' $L) forced $(grep -a -c 'stage advance (stage sample cap' $L) $(date +%m-%d_%H:%M)" >> $ST
[ "$ck" = model_4999.pt ] && [ "$(grep -a -c Traceback $L)" = 0 ] || stop1 "did not finish cleanly (last ckpt $ck)"
grep -q "^$K|" $SC/cm_models.txt || echo "$K|$T|contextual_rl|full|model_4999.pt" >> $SC/cm_models.txt
qm $K
echo "$(date -Is) gpu_q23 MMLc end, evals queued" >> $PL
