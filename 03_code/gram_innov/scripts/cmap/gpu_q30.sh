#!/bin/bash
# 12-11 §7.47 item 3 (coordinator): C1c = Parkour two-stage on the shared-leg student, everything as C1 (gpu0_plan11.sh c1:
# kdead, head pen, GRAM_LEGSHARE=1, teachers tmp/teach2 bFL 8+12 / aFL 4+8 + mirrors, UPW 0.10, anchor = pphpshare model_9999,
# noise / reduced initial std from pphpshare model_9999, critic warm-up 100 it) EXCEPT:
#   distillation until converged: >= 1000 it, end when the specialist-guided loss falls < 3 % per 100 it, cap 1500
#   (GRAM_DISTILL_ITS=1500 GRAM_DISTILL_MIN=1000 GRAM_DISTILL_CONV=0.03);
#   RL stage 1000 it (GRAM_DISTILL_RL_ITS=1000) with lr fixed 1/3 of the standard initial 1e-3 (GRAM_DISTILL_RL_LR=3.3333e-4, no
#   adaptive change), clip 0.1 (GRAM_DISTILL_RL_CLIP=0.1), entropy unchanged (我们的适配: the paper says conservative, no values).
# Smoke: 20-it budget, cap 8 / min 4 / window 2 / warm 2 / RL 4 -> must stop at k <= 13 with 3 marks.
# Evals (prefix GRAM_LEGSHARE=1): TCHx00 = end of distillation, TCHx05 = +500 RL it: B2 + D720b + D720a; TCHx10 = end: qk six.
# GPU fixed by argument. Status S80_*. Usage: gpu_q30.sh run <gpu>
I=/data3/robotic_dog/lyy_ws/gram_innov; RUNS=$I/runs/unitree_go2w_custom; SC=$I/scripts/cmap; ST=$I/logs_console/sp_status.log; J=$SC/ca_jobs_ppshare.txt
PL=logs_console/PAUSED_FOR_USER.txt
cd $I
SRCS=$(ls $RUNS | grep "_go2w_pphpshare_s1$" | tail -1); GEN=$RUNS/$SRCS/model_9999.pt
alive() { ps -u robotic_dog -o args= | grep -v grep | grep -q -- "--run_name $1 "; }
wk() { ps -u robotic_dog -o args= | grep -v grep | grep -q "ca_worker.sh 1 pshw1 " || \
         setsid nohup bash $SC/ca_worker.sh 1 pshw1 $J > /dev/null 2>&1 < /dev/null & }
ours_ps() { local n=0; for p in $(ps -u robotic_dog -o pid=,args= | grep -v grep | grep -E "python -u (-m source.train|\S*train_moe_ft.py) --run_name" | grep -v "timeout" | grep -v "max_iterations 0" | awk '{print $1}'); do
    tr '\0' '\n' < /proc/$p/environ 2>/dev/null | grep -q "^CUDA_VISIBLE_DEVICES=$1$" && n=$((n+1)); done; echo $n; }
add() { grep -q "^${1%%|*}|" $J || echo "$1" >> $J; }
sigint() { for p in $(ps -u robotic_dog -o pid=,args= | grep -v grep | grep -- "source.train --run_name $1 " | grep -v timeout | awk '{print $1}'); do
    kill -INT $p && echo "$(date -Is) SIGINT $1 python pid $p ($2; cmdline+owner checked by ps -u)" >> $PL; done; }
launch() { ( AR=$(sed "s/--max_iterations 10000/--max_iterations $2/" tmp/pp_args.txt); bash scripts/run_wfam.sh $G $1 $3 $AR >> $ST ); }
qk() {   # = teach_run.sh qk (six evals)
  local K=$1 PF="$4 "
  grep -q "^$K|" $SC/cm_models.txt || echo "$K|$2|contextual_rl|full|$3" >> $SC/cm_models.txt
  add "${K}_D720b|ca|$K|4096|${PF}W_DMASK=grp:8+12;9+13;10+14;11+15 W_ONSET=250 W_MASK_SEED=11||full"
  add "${K}_D720a|ca|$K|4096|${PF}W_DMASK=grp:4+8;5+9;6+10;7+11 W_ONSET=250 W_MASK_SEED=11||full"
  add "${K}_D720bTB|ca|$K|4096|${PF}W_DMASK=grp:8+12;9+13;10+14;11+15 W_ONSET=250 W_MASK_SEED=11 W_TERMBASE=1||full"
  add "${K}_D720aTB|ca|$K|4096|${PF}W_DMASK=grp:4+8;5+9;6+10;7+11 W_ONSET=250 W_MASK_SEED=11 W_TERMBASE=1||full"
  for s in B2 S3; do l=$(grep -h "^${s}_PP|" $SC/*.txt | head -1)
    add "$(echo "$l" | awk -F'|' -v id="${K}_$s" -v m="$K" -v pf="$PF" 'BEGIN{OFS="|"} {$1=id; $3=m; $5=pf $5; print}')"; done
  echo "S80_QUEUED $K $2 $3 (six) $(date +%m-%d_%H:%M)" >> $ST; wk; }
q3() {   # B2 + D720b + D720a, TCH naming (<K>_B2, <K>_D720b/a)
  local K=$1 PF="$4 "
  grep -q "^$K|" $SC/cm_models.txt || echo "$K|$2|contextual_rl|full|$3" >> $SC/cm_models.txt
  add "${K}_D720b|ca|$K|4096|${PF}W_DMASK=grp:8+12;9+13;10+14;11+15 W_ONSET=250 W_MASK_SEED=11||full"
  add "${K}_D720a|ca|$K|4096|${PF}W_DMASK=grp:4+8;5+9;6+10;7+11 W_ONSET=250 W_MASK_SEED=11||full"
  l=$(grep -h "^B2_PP|" $SC/*.txt | head -1)
  add "$(echo "$l" | awk -F'|' -v id="${K}_B2" -v m="$K" -v pf="$PF" 'BEGIN{OFS="|"} {$1=id; $3=m; $5=pf $5; print}')"
  echo "S80_QUEUED $K $2 $3 (B2 D720b D720a) $(date +%m-%d_%H:%M)" >> $ST; wk; }
EC="GRAM_FAULT_FAMILY=1 GRAM_FF_MODE=kdead GRAM_HEAD_PEN=1 GRAM_LEGSHARE=1 GRAM_TEACH=$I/tmp/teach2 GRAM_TEACH_SETS=8+12;4+8 GRAM_TEACH_UPW=0.10 GRAM_TEACH_BETA=1.0 GRAM_TEACH_ANCHOR=$GEN GRAM_DISTILL_STD_FROM=$GEN"
EX="GRAM_DISTILL_CONV=0.03 GRAM_DISTILL_RL_LR=3.3333e-4 GRAM_DISTILL_RL_CLIP=0.1"
G=${2:-}; T=go2w_pkSc_s1; SM=go2w_pkSc_smoke; SL=runs/_console/$SM.log; L=runs/_console/$T.log
[ "${1:-}" = run ] && [ -n "$G" ] || { echo "dry: GEN=$(ls -la $GEN | cut -c40-) teach2=$(cat tmp/teach2/teachers.txt | tr '\n' ' ' | cut -c1-200) cnt0=$(ours_ps 0) cnt1=$(ours_ps 1)"; exit 0; }
stop1() { echo "S80_STOPPED C1c: $1 $(date +%m-%d_%H:%M)" >> $ST; echo "$(date -Is) gpu_q30 C1c stopped: $1 (no retry)" >> $PL; exit 1; }
alive $T && stop1 "$T already running"
[ "$(ours_ps $G)" -le 1 ] || stop1 "GPU$G already has 2 of our trainings"
( export $EC $EX GRAM_DISTILL_ITS=8 GRAM_DISTILL_MIN=4 GRAM_DISTILL_CONV_WIN=2 GRAM_DISTILL_WARM_ITS=2 GRAM_DISTILL_RL_ITS=4; launch $SM 20 1 )
echo "$(date -Is) started $SM (§7.47 item 3 C1c smoke: cap 8 / min 4 / window 2 / warm 2 / RL 4, from scratch, GPU$G)" >> $PL
sleep 30; t0=$(date +%s); while alive $SM && [ $(( $(date +%s) - t0 )) -lt 1200 ]; do sleep 15; done
alive $SM && { sigint $SM "smoke over 20 min"; sleep 40; }
sd=$(ls -d $RUNS/*_$SM 2>/dev/null | tail -1)
tb=$(grep -a -c Traceback $SL); last=$(grep -a "Learning iteration" $SL | tail -1 | grep -o "[0-9]*/" | tr -d /)
bad=$(grep -a "Mean reward:" $SL | awk '{v=$NF} v=="nan" || v=="inf" || v=="-inf" {n++} END {print n+0}')
cv=$(grep -a "\[DISTILL-CONV\]" $SL | cut -c1-220 | tr '\n' '|'); rs=$(grep -a "\[DISTILL-C1C\] it .*RL stage starts" $SL | head -1 | cut -c1-220)
mk=$(cat $sd/dist_marks.txt 2>/dev/null | tr '\n' ' '); st=$(grep -a -c "RL stage of 4 iterations done -> stop" $SL)
ph=$(grep -a "\[DISTILL\] it .*(k [0-9]*): phase" $SL | sed 's/.*(k \([0-9]*\)): phase \([a-z]*\);.*/k\1 \2/' | tr '\n' ' ')
nt=$(grep -a -c "\[TEACH\]   teacher" $SL); ls1=$(grep -a -c "\[LS\] GRAM_LEGSHARE=1" $SL); hp=$(grep -a -c "\[HEADPEN\]" $SL)
echo "S80_SMOKE $SM last_it $last tb $tb nonfinite $bad teachers+anchor $nt ls $ls1 headpen $hp | phases $ph | conv $cv | $rs | marks $mk | stop $st $(date +%m-%d_%H:%M)" >> $ST
nm=0; for w in distill_end rl_half end; do i=$(grep "^$w " $sd/dist_marks.txt 2>/dev/null | awk '{print $2}'); [ -n "$i" ] && [ -f $sd/model_$i.pt ] && nm=$((nm+1)); done
rm -rf $RUNS/*_$SM $I/cache/kit/$SM; echo "$(date -Is) deleted $SM run dir" >> $PL
[ "$tb" = 0 ] && [ "$bad" = 0 ] && [ "$nt" = 3 ] && [ "$ls1" != 0 ] && [ "$hp" != 0 ] && [ -n "$cv" ] && [ $nm = 3 ] && [ "$st" = 1 ] && \
  echo "$rs" | grep -q "lr 0.00033333 schedule fixed" && echo "$rs" | grep -q "clip 0.1 " && [ "${last:-99}" -le 13 ] || stop1 "smoke failed (marks $nm)"
[ "$(ours_ps $G)" -le 1 ] || stop1 "GPU$G already has 2 of our trainings (after smoke)"
( export $EC $EX GRAM_DISTILL_ITS=1500 GRAM_DISTILL_MIN=1000 GRAM_DISTILL_WARM_ITS=100 GRAM_DISTILL_RL_ITS=1000 GRAM_SAVE_EVERY=500; launch $T 2600 16 )
echo "$(date -Is) started $T (§7.47 item 3 C1c: from scratch, distill 1000-1500 it until < 3 %/100 it, warm-up 100, RL 1000 it lr 3.33e-4 fixed clip 0.1, GPU$G)" >> $PL
echo "S80_TRAIN_START $T gpu$G $(date +%m-%d_%H:%M)" >> $ST
sleep 150; [ "$(ours_ps $G)" -ge 3 ] && { sigint $T "GPU$G had 3 of our trainings"; stop1 "3 trainings on GPU$G"; }
sleep 50; d=$(ls -d $RUNS/*_$T | tail -1)
grep -a -q Traceback $L && { sleep 30; alive $T || stop1 "traceback at start"; }
mark() { grep "^$1 " $d/dist_marks.txt 2>/dev/null | awk '{print $2}'; }
until [ -n "$(mark distill_end)" ] || ! alive $T; do sleep 300; done
i=$(mark distill_end); [ -n "$i" ] && { sleep 60; echo "S80_DISTILL_END it $i | $(grep -a '\[DISTILL-CONV\]' $L | tail -1 | cut -c1-260) $(date +%m-%d_%H:%M)" >> $ST; q3 TCHx00 $T model_$i.pt GRAM_LEGSHARE=1; }
until [ -n "$(mark rl_half)" ] || ! alive $T; do sleep 300; done
i=$(mark rl_half); [ -n "$i" ] && { sleep 60; q3 TCHx05 $T model_$i.pt GRAM_LEGSHARE=1; }
while alive $T; do sleep 300; done; sleep 30
i=$(mark end); echo "S80_TRAINED $T end-mark ${i:-none} tb=$(grep -a -c Traceback $L) $(date +%m-%d_%H:%M)" >> $ST
[ -n "$i" ] && [ -f $d/model_$i.pt ] && [ "$(grep -a -c Traceback $L)" = 0 ] || stop1 "did not finish cleanly"
qk TCHx10 $T model_$i.pt GRAM_LEGSHARE=1
echo "S80_END $(date +%m-%d_%H:%M)" >> $ST
