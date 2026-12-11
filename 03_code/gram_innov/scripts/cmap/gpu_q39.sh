#!/bin/bash
# 12-11 ~19:10 coordinator: MAS5k un-cancelled (pre-registered in §7.47.4 / X1e: "X1e 在不坏时正常 -> 64 组坏法配方上跑 5000 次, 键 MAS5k,
# 套 §7.21 的条件"). Recipe = mid64hp exactly as MML5k (scripts/cmap/mid64var_run.sh: tmp/mini_args.txt, contextual_rl, true health,
# GRAM_FAULT_FAMILY=1 GRAM_FF_MODE=sets, 640-entry list A x7 + 192 empties, GRAM_HEAD_PEN=1, GRAM_SAVE_EVERY=2500, seed 1, 4096 envs,
# 5000 it, from scratch) + X1e's form: GRAM_SYM_AUG=1 GRAM_MIRROR_LOSS=4.0 GRAM_SYM_AUG_MLOSS=1 GRAM_SYM_RATIO_PROBE=50 (ISFIX off).
# GPU0 only. Steps: smoke 80 it (checks + s/it), run 5000 it, collapse checks at it 1001 and 2501 (§7.21 rule, vs go2w_mid64hp_s1),
# evals MIDA/MIDAt0/MIDN/MIDB/MIDBt0 of MAS5k with explicit --checkpoint model_4999.pt, ckcheck, ca_mid readout. Status S92_*.
I=/data3/robotic_dog/lyy_ws/gram_innov; RUNS=$I/runs/unitree_go2w_custom; SC=$I/scripts/cmap; ST=$I/logs_console/sp_status.log
J=$SC/ca_jobs_ppshare.txt; PL=$I/logs_console/PAUSED_FOR_USER.txt; PY=/data3/robotic_dog/lyy_ws/gram_compatibility/envs/lyy_gram_smoke_py311/bin/python
G=0; T=go2w_mid64hpaugml_s1; SM=go2w_mid64hpaugml_smoke; K=MAS5k; P=$I/results/ca/mid64_pick.txt; cd $I
EXT="GRAM_SYM_AUG=1 GRAM_MIRROR_LOSS=4.0 GRAM_SYM_AUG_MLOSS=1 GRAM_SYM_RATIO_PROBE=50"
alive() { ps -u robotic_dog -o args= | grep -v grep | grep -q -- "--run_name $1 "; }
wk() { ps -u robotic_dog -o args= | grep -v grep | grep -q "ca_worker.sh 1 pshw1 " || \
         setsid nohup bash $SC/ca_worker.sh 1 pshw1 $J > /dev/null 2>&1 < /dev/null & }
sigint() { for p in $(ps -u robotic_dog -o pid=,args= | grep -v grep | grep -- "source.train --run_name $1 " | grep -v timeout | awk '{print $1}'); do
    kill -INT $p && echo "$(date -Is) SIGINT $1 python pid $p ($2; cmdline+owner checked by ps -u)" >> $PL; done; }
add() { grep -q "^${1%%|*}|" $J || echo "$1" >> $J; }
A=$(grep "^A_LIST=" $P | cut -d= -f2); B=$(grep "^B_LIST=" $P | cut -d= -f2)
SETS=""; for c in ${A//;/ }; do for r in 1 2 3 4 5 6 7; do SETS="$SETS;$c"; done; done
for r in $(seq 192); do SETS="$SETS;"; done; SETS=${SETS#;}
alive $T && exit 1
echo "$(date -Is) started gpu_q39.sh (MAS5k, coordinator 12-11 ~19:10; GPU0 only; smoke 80 it then 5000 it)" >> $PL
# ---- smoke 80 it
( export GRAM_FAULT_FAMILY=1 GRAM_FF_MODE=sets GRAM_FF_SETS="$SETS" GRAM_HEAD_PEN=1 $EXT
  AR=$(sed "s/--max_iterations 10000/--max_iterations 80/" tmp/mini_args.txt); bash scripts/run_wfam.sh $G $SM 1 $AR >> $ST )
echo "$(date -Is) started $SM (MAS5k smoke, 80 it, GPU$G)" >> $PL; echo "S92_SMOKE_START $SM gpu$G $(date +%m-%d_%H:%M)" >> $ST
SL=runs/_console/$SM.log; t0=$(date +%s)
until grep -a -q "Learning iteration 79/80" $SL || ! alive $SM || [ $(( $(date +%s) - t0 )) -gt 1500 ]; do sleep 10; done; sleep 20
alive $SM && { sigint $SM "smoke done"; sleep 40; }
tb=$(grep -a -c Traceback $SL); last=$(grep -a "Learning iteration" $SL | tail -1 | grep -o "[0-9]*/" | tr -d /)
bad=$(grep -a -i "Mean reward:\|Mean value loss\|Mean surrogate loss" $SL | awk '{v=$NF} v ~ /nan|inf/ {n++} END {print n+0}')
sit=$(grep -a "Iteration time" $SL | awk 'NR>20 {s+=$(NF); n++} END {if (n) printf "%.2f", s/n; else print "na"}' | tr -d s)
chk="ff640 $(grep -a -c '\[FF\] mode sets: 640 equally' $SL) headpen $(grep -a -c '\[HEADPEN\]' $SL) sym $(grep -a -c '\[SYM\] GRAM_SYM_AUG=1' $SL) symml $(grep -a -c '\[SYM-MLOSS\]' $SL) mloss4 $(grep -a -c '\[MLOSS\] GRAM_MIRROR_LOSS=4.0' $SL) probe $(grep -a -c '\[SYMPROBE\]' $SL) isfix $(grep -a -c 'SYM-ISFIX' $SL) ls $(grep -a -c '\[LS\]' $SL)"
echo "S92_SMOKE $SM last_it $last tb $tb nonfinite $bad s/it $sit | $chk | $(grep -a '\[SYMPROBE\] update 0 minibatch 0' $SL | head -1 | cut -c1-200) $(date +%m-%d_%H:%M)" >> $ST
rm -rf $RUNS/*_$SM $I/cache/kit/$SM; echo "$(date -Is) deleted $SM run dir" >> $PL
ok=1; [ "$tb" = 0 ] && [ "$last" = 79 ] && [ "$bad" = 0 ] || ok=0
for w in ff640 headpen sym symml mloss4 probe; do [ "$(echo $chk | grep -o "$w [0-9]*" | cut -d' ' -f2)" -ge 1 ] || ok=0; done
[ "$(echo $chk | grep -o 'isfix [0-9]*' | cut -d' ' -f2)" = 0 ] && [ "$(echo $chk | grep -o 'ls [0-9]*' | cut -d' ' -f2)" = 0 ] || ok=0
[ $ok = 1 ] || { echo "S92_SMOKE_FAILED $(date +%m-%d_%H:%M)" >> $ST; exit 1; }
# ---- full run
( export GRAM_FAULT_FAMILY=1 GRAM_FF_MODE=sets GRAM_FF_SETS="$SETS" GRAM_HEAD_PEN=1 GRAM_SAVE_EVERY=2500 $EXT
  AR=$(sed "s/--max_iterations 10000/--max_iterations 5000/" tmp/mini_args.txt); bash scripts/run_wfam.sh $G $T 12 $AR >> $ST )
echo "$(date -Is) started $T (MAS5k: mid64hp + $EXT, 5000 it, GPU$G)" >> $PL; echo "S92_TRAIN_START $T gpu$G $(date +%m-%d_%H:%M)" >> $ST
sleep 240; L=runs/_console/$T.log
echo "S92_CHECK $T tb $(grep -a -c Traceback $L) $(grep -a -o '\[FF\] mode sets: [0-9]* equally' $L | head -1) headpen $(grep -a -c '\[HEADPEN\]' $L) symml $(grep -a -c '\[SYM-MLOSS\]' $L) probe $(grep -a -c '\[SYMPROBE\]' $L) | $(grep -a 'Learning iteration' $L | tail -1 | tr -s ' ') $(date +%m-%d_%H:%M)" >> $ST
# ---- collapse checks (§7.21 rule, pre-written in §7.47.4): windows from x747.py (TensorBoard), reference go2w_mid64hp_s1
prevmm=""
for C in 1000 2500; do
  until grep -a -q "Learning iteration $((C+1))/" $L || ! alive $T; do sleep 60; done; alive $T || break; sleep 90
  X=$($PY $SC/x747.py 0 $C 100 ${T#go2w_} 2>/dev/null | grep "^| [0-9]"); R=$($PY $SC/x747.py $((C-100)) $C 100 mid64hp_s1 2>/dev/null | grep "^| [0-9]")
  el=$(echo "$X" | tail -1 | awk -F'|' '{print $3+0}'); tr=$(echo "$X" | tail -1 | awk -F'|' '{print $4+0}'); er=$(echo "$R" | tail -1 | awk -F'|' '{print $3+0}')
  sur=$(echo "$X" | awk -F'|' 'NR>1 {print $10+0}' | tr '\n' ' '); mm=$(grep -a "\[MLOSS\] it [0-9]*: mirror loss\|\[SYM\] it [0-9]*: mirror loss" $L | tail -1 | grep -o "mean [0-9.eE+-]*" | cut -d' ' -f2)
  c1=$(awk -v a=$el -v b=$er 'BEGIN{print (a < 0.4*b) ? 1 : 0}')
  c2=$(awk -v m=${mm:-0} -v p=${prevmm:-0} 'BEGIN{print (m > 5 && m > p) ? 1 : 0}')
  c3=$(echo "$sur" | awk '{ok=1; for (i=1;i<=NF;i++) if ($i <= 0) ok=0; print (ok && $NF >= 0.01 && $NF <= 0.1) ? 1 : 0}')
  echo "S92_H$C $T ep_len $el (mid64hp $er) track $tr surrogate_windows_from_100 [$sur] mirror $mm | collapse: len<40% $c1 mirror>5&rising $c2 surrogate+ $c3 $(date +%m-%d_%H:%M)" >> $ST
  if [ "$c1$c2$c3" != 000 ]; then sigint $T "MAS5k collapsed by the pre-written §7.21 rule at it $C ($c1$c2$c3)"; sleep 60
    echo "S92_COLLAPSED $T it $C ($c1$c2$c3) $(date +%m-%d_%H:%M)" >> $ST; exit 0; fi
  prevmm=$mm; done
d=$(ls -d $RUNS/*_$T | tail -1)
while alive $T; do sleep 120; done; sleep 30
ck=$(ls $d | grep "^model_[0-9]*.pt$" | sort -t_ -k2 -n | tail -1)
echo "S92_TRAINED $T $ck tb=$(grep -a -c Traceback $L) $(date +%m-%d_%H:%M)" >> $ST
[ "$ck" = model_4999.pt ] || { echo "S92_NOT_FINISHED $ck $(date +%m-%d_%H:%M)" >> $ST; exit 1; }
grep -q "^$K|" $SC/cm_models.txt || echo "$K|$T|contextual_rl|full|model_4999.pt" >> $SC/cm_models.txt
X="--checkpoint model_4999.pt"
add "MIDA_$K|ca|$K|4096|W_DMASK=grp:$A W_ONSET=250 W_MASK_SEED=11|$X|full"
add "MIDAt0_$K|ca|$K|4096|W_DMASK=grp:$A W_ONSET=0 W_MASK_SEED=11|$X|full"
add "MIDN_$K|ca|$K|1024|W_DMASK=grp:; W_ONSET=250 W_MASK_SEED=11|$X|full"
add "MIDB_$K|ca|$K|4096|W_DMASK=grp:$B W_ONSET=250 W_MASK_SEED=11|$X|full"
add "MIDBt0_$K|ca|$K|4096|W_DMASK=grp:$B W_ONSET=0 W_MASK_SEED=11|$X|full"
echo "S92_QUEUED $K (5 evals, $X) $(date +%m-%d_%H:%M)" >> $ST; wk
t0=$(date +%s)
until [ -f results/ca/MIDA_$K.json ] && [ -f results/ca/MIDAt0_$K.json ] && [ -f results/ca/MIDN_$K.json ] && [ -f results/ca/MIDB_$K.json ] && [ -f results/ca/MIDBt0_$K.json ] || [ $(( $(date +%s) - t0 )) -gt 14400 ]; do sleep 60; wk; done
{ python3 $SC/ckcheck.py 2>&1 | head -1; $PY $SC/ca_mid.py results/ca MH5k MML5k $K MHS5k 2>&1 | grep -v Warn; } > results/ca/mas5k.md
echo "S92_END results/ca/mas5k.md $(date +%m-%d_%H:%M)" >> $ST
