#!/bin/bash
# 12-10 15:00 coordinator (§7.33): GPU0 first free slot C1, second free slot C2. Launch lock tmp/g0_launch.lock, <= 2 of ours on GPU0.
# C1 go2w_pkS_s1 (Parkour in the Wild as published, shared actor, FROM SCRATCH, pp_args, 1500 it, save every 500):
#    GRAM_DISTILL_ITS=500 (DAgger distillation: student rolls out, MSE to expert mean on every sample, no RL loss),
#    GRAM_DISTILL_WARM_ITS=100 (critic warm-up, policy frozen), then plain PPO without teacher (it 600-1499);
#    experts: tmp/teach2 (bFL 8+12, aFL 4+8, + mirrors), anchor = pphpshare model_9999 on every other sample;
#    noise / reduced initial std = pphpshare model_9999 log_std (GRAM_DISTILL_STD_FROM); env as g (kdead, head pen, UPW 0.10).
#    Smoke: same env with GRAM_DISTILL_ITS=6 GRAM_DISTILL_WARM_ITS=6, 20 it: phases distill / warm / rl at k 0 / 6 / 12, actor and
#    context-encoder sums identical at k 6 and k 12 (frozen in warm-up), critic sum changed, [DISTILL] first minibatch line,
#    2 teacher lines + anchor line, [UPW] 4 sets, [LS], [HEADPEN], it 19, tb 0, finite rewards.
#    Evals (teach_run qk, prefix GRAM_LEGSHARE=1): TCHp05 = model_500 (end of distillation), TCHp15 = model_1499.
# C2 go2w_mid64hpmlo_s1 = mid64hp + GRAM_MIRROR_LOSS=4.0 + GRAM_MIRROR_LOSS_NODETACH=1 (as mid64var_run.sh's ml run, 5000 it,
#    save every 2500); smoke 20 it ([MLOSS] NODETACH line, [HEADPEN], no [LS]); evals MMLo5k = MIDA/MIDAt0/MIDN/MIDB/MIDBt0.
I=/data3/robotic_dog/lyy_ws/gram_innov; RUNS=$I/runs/unitree_go2w_custom; SC=$I/scripts/cmap; ST=$I/logs_console/sp_status.log; J=$SC/ca_jobs_ppshare.txt
G=0; PL=logs_console/PAUSED_FOR_USER.txt; LK=$I/tmp/g0_launch.lock
cd $I
SRCS=$(ls $RUNS | grep "_go2w_pphpshare_s1$" | tail -1); GEN=$RUNS/$SRCS/model_9999.pt
P=$I/results/ca/mid64_pick.txt; A=$(grep "^A_LIST=" $P | cut -d= -f2); B=$(grep "^B_LIST=" $P | cut -d= -f2)
alive() { ps -u robotic_dog -o args= | grep -v grep | grep -q -- "--run_name $1 "; }
wk() { ps -u robotic_dog -o args= | grep -v grep | grep -q "ca_worker.sh 1 pshw1 " || \
         setsid nohup bash $SC/ca_worker.sh 1 pshw1 $J > /dev/null 2>&1 < /dev/null & }
ours_gpu() { nvidia-smi --query-compute-apps=pid --format=csv,noheader -i $1 | while read -r p; do
      tr '\0' ' ' < /proc/$p/cmdline 2>/dev/null | grep -E -q "lyy_ws.*(source.train|train_moe_ft)" && echo x; done | wc -l; }
ours_ps() { local n=0; for p in $(ps -u robotic_dog -o pid=,args= | grep -v grep | grep -E "python -u -m source.train --run_name" | grep -v "timeout" | awk '{print $1}'); do
    tr '\0' '\n' < /proc/$p/environ 2>/dev/null | grep -q "^CUDA_VISIBLE_DEVICES=$1$" && n=$((n+1)); done; echo $n; }
cnt() { local a=$(ours_ps $G) b=$(ours_gpu $G); echo $(( a > b ? a : b )); }
add() { grep -q "^${1%%|*}|" $J || echo "$1" >> $J; }
qk() {   # = teach_run.sh qk <key> <tag> <ckpt> <prefix or ->
  local K=$1 PF=$4; [ "$PF" = - ] && PF=""; PF=${PF:+$PF }
  grep -q "^$K|" $SC/cm_models.txt || echo "$K|$2|contextual_rl|full|$3" >> $SC/cm_models.txt
  add "${K}_D720b|ca|$K|4096|${PF}W_DMASK=grp:8+12;9+13;10+14;11+15 W_ONSET=250 W_MASK_SEED=11||full"
  add "${K}_D720a|ca|$K|4096|${PF}W_DMASK=grp:4+8;5+9;6+10;7+11 W_ONSET=250 W_MASK_SEED=11||full"
  add "${K}_D720bTB|ca|$K|4096|${PF}W_DMASK=grp:8+12;9+13;10+14;11+15 W_ONSET=250 W_MASK_SEED=11 W_TERMBASE=1||full"
  add "${K}_D720aTB|ca|$K|4096|${PF}W_DMASK=grp:4+8;5+9;6+10;7+11 W_ONSET=250 W_MASK_SEED=11 W_TERMBASE=1||full"
  for s in B2 S3; do l=$(grep -h "^${s}_PP|" $SC/*.txt | head -1)
    add "$(echo "$l" | awk -F'|' -v id="${K}_$s" -v m="$K" -v pf="$PF" 'BEGIN{OFS="|"} {$1=id; $3=m; $5=pf $5; print}')"; done
  echo "S56_QUEUED $K $2 $3 $(date +%m-%d_%H:%M)" >> $ST; wk; }
qm() {   # mid64 eval set <key>
  add "MIDA_$1|ca|$1|4096|W_DMASK=grp:$A W_ONSET=250 W_MASK_SEED=11||full"
  add "MIDAt0_$1|ca|$1|4096|W_DMASK=grp:$A W_ONSET=0 W_MASK_SEED=11||full"
  add "MIDN_$1|ca|$1|1024|W_DMASK=grp:; W_ONSET=250 W_MASK_SEED=11||full"
  add "MIDB_$1|ca|$1|4096|W_DMASK=grp:$B W_ONSET=250 W_MASK_SEED=11||full"
  add "MIDBt0_$1|ca|$1|4096|W_DMASK=grp:$B W_ONSET=0 W_MASK_SEED=11||full"
  echo "S56_QUEUED $1 $(date +%m-%d_%H:%M)" >> $ST; wk; }
SETS=""; for c in ${A//;/ }; do for r in 1 2 3 4 5 6 7; do SETS="$SETS;$c"; done; done
for r in $(seq 192); do SETS="$SETS;"; done; SETS=${SETS#;}
launch() {   # launch <tag> <args file> <iterations> <hours>   (env exported by caller subshell)
  ( AR=$(sed "s/--max_iterations 10000/--max_iterations $3/" $2); bash scripts/run_wfam.sh $G $1 $4 $AR >> $ST ); }
take() { local T=$1; shift
  while true; do
    if mkdir $LK 2> /dev/null; then
      if [ "$(cnt)" -le 1 ]; then "$@"; local t0=$(date +%s); until alive $T || [ $(( $(date +%s) - t0 )) -gt 120 ]; do sleep 5; done; sleep 10; rmdir $LK; break; fi
      rmdir $LK; fi
    sleep 30; done; }
smoke_end() { local SM=$1 SL=runs/_console/$1.log t0=$(date +%s)
  until grep -a -q "Learning iteration 19/20" $SL || ! alive $SM || [ $(( $(date +%s) - t0 )) -gt 900 ]; do sleep 10; done; sleep 20
  if alive $SM; then
    for p in $(ps -u robotic_dog -o pid=,args= | grep -v grep | grep -- "source.train --run_name $SM " | grep -v timeout | awk '{print $1}'); do
      kill -INT $p && echo "$(date -Is) SIGINT $SM python pid $p (smoke done; cmdline+owner checked by ps -u)" >> $PL; done; sleep 40; fi; }
guard() { sleep 150
  if [ "$(cnt)" -ge 3 ]; then
    for p in $(ps -u robotic_dog -o pid=,args= | grep -v grep | grep -- "source.train --run_name $1 " | grep -v timeout | awk '{print $1}'); do
      kill -INT $p && echo "$(date -Is) SIGINT $1 python pid $p: GPU0 had 3 of our trainings" >> $PL; done; return 1; fi; }
c1() {
  local T=go2w_pkS_s1 SM=go2w_pkS_smoke; local SL=runs/_console/$SM.log L=runs/_console/$T.log
  local EC="GRAM_FAULT_FAMILY=1 GRAM_FF_MODE=kdead GRAM_HEAD_PEN=1 GRAM_LEGSHARE=1 GRAM_TEACH=$I/tmp/teach2 GRAM_TEACH_SETS=8+12;4+8 GRAM_TEACH_UPW=0.10 GRAM_TEACH_BETA=1.0 GRAM_TEACH_ANCHOR=$GEN GRAM_DISTILL_STD_FROM=$GEN"
  stop1() { echo "S56_STOPPED C1: $1 $(date +%m-%d_%H:%M)" >> $ST; echo "$(date -Is) gpu0_plan11 C1 stopped: $1 (no retry)" >> $PL; exit 1; }
  l1s() { ( export $EC GRAM_DISTILL_ITS=6 GRAM_DISTILL_WARM_ITS=6; launch $SM tmp/pp_args.txt 20 1 ); }
  l1t() { ( export $EC GRAM_DISTILL_ITS=500 GRAM_DISTILL_WARM_ITS=100 GRAM_SAVE_EVERY=500; launch $T tmp/pp_args.txt 1500 10 ); }
  take $SM l1s
  echo "$(date -Is) started $SM (§7.33 C1 smoke, 20 it from scratch, distill 6 / warm 6, GPU$G)" >> $PL
  smoke_end $SM
  local tb=$(grep -a -c Traceback $SL) last=$(grep -a "Learning iteration" $SL | tail -1 | grep -o "[0-9]*/" | tr -d /)
  local bad=$(grep -a "Mean reward:" $SL | awk '{v=$NF} v=="nan" || v=="inf" || v=="-inf" {n++} END {print n+0}')
  local ph=$(grep -a "\[DISTILL\] it .*(k [0-9]*): phase" $SL | sed 's/.*(k \([0-9]*\)): phase \([a-z]*\); actor \/ context-encoder \/ critic parameter sums \([^;]*\);.*/k\1 \2 \3/' | tr '\n' '|')
  local fm=$(grep -a "\[DISTILL\] first minibatch" $SL | head -1 | cut -c1-200) nt=$(grep -a -c "\[TEACH\]   teacher" $SL)
  local up=$(grep -a "\[UPW\] GRAM_TEACH_UPW" $SL | head -1 | cut -c1-200) ls1=$(grep -a -c "\[LS\] GRAM_LEGSHARE=1" $SL) hp=$(grep -a -c "\[HEADPEN\]" $SL)
  echo "S56_SMOKE_C1 $SM last_it $last tb $tb nonfinite $bad teachers+anchor $nt ls $ls1 headpen $hp | $fm | $ph | $up $(date +%m-%d_%H:%M)" >> $ST
  rm -rf $RUNS/*_$SM $I/cache/kit/$SM; echo "$(date -Is) deleted $SM run dir" >> $PL
  local a6=$(echo "$ph" | tr '|' '\n' | grep "^k6 warm" | awk '{print $3, $5}') a12=$(echo "$ph" | tr '|' '\n' | grep "^k12 rl" | awk '{print $3, $5}')
  local c6=$(echo "$ph" | tr '|' '\n' | grep "^k6 warm" | awk '{print $7}') c12=$(echo "$ph" | tr '|' '\n' | grep "^k12 rl" | awk '{print $7}')
  local ok=1; for s in 8+12 9+13 4+8 5+9; do echo "$up" | grep -q "'$s'" || ok=0; done
  [ "$tb" = 0 ] && [ "$last" = 19 ] && [ "$bad" = 0 ] && [ "$nt" = 3 ] && [ -n "$fm" ] && [ "$ls1" != 0 ] && [ "$hp" != 0 ] && [ $ok = 1 ] && \
    echo "$ph" | grep -q "k0 distill" && [ -n "$a6" ] && [ "$a6" = "$a12" ] && [ -n "$c6" ] && [ "$c6" != "$c12" ] || stop1 "smoke failed (a6 [$a6] a12 [$a12] c6 [$c6] c12 [$c12])"
  echo "S56_C1_SMOKE_OK actor/context sums at warm start = at RL start ($a6), critic changed ($c6 -> $c12) $(date +%m-%d_%H:%M)" >> $ST
  take $T l1t
  echo "$(date -Is) started $T (§7.33 C1 Parkour as published, from scratch, 1500 it: distill 0-499, critic warm-up 500-599, PPO 600-1499, GPU$G)" >> $PL
  echo "S56_TRAIN_START $T gpu$G $(date +%m-%d_%H:%M)" >> $ST
  guard $T || stop1 "3 trainings on GPU0"
  sleep 50; local d=$(ls -d $RUNS/*_$T | tail -1)
  grep -a -q Traceback $L && { sleep 30; alive $T || stop1 "traceback at start"; }
  until [ -f $d/model_500.pt ] || ! alive $T; do sleep 120; done
  [ -f $d/model_500.pt ] && { sleep 60; qk TCHp05 $T model_500.pt GRAM_LEGSHARE=1; }
  while alive $T; do sleep 120; done; sleep 30
  local ck=$(ls $d | grep "^model_[0-9]*.pt$" | sort -t_ -k2 -n | tail -1)
  echo "S56_TRAINED $T $ck tb=$(grep -a -c Traceback $L) | $(grep -a '\[DISTILL\] it ' $L | tail -1 | cut -c1-160) $(date +%m-%d_%H:%M)" >> $ST
  [ "$ck" = model_1499.pt ] && [ "$(grep -a -c Traceback $L)" = 0 ] || stop1 "did not finish cleanly (last ckpt $ck)"
  qk TCHp15 $T model_1499.pt GRAM_LEGSHARE=1; exit 0; }
c2() {
  local T=go2w_mid64hpmlo_s1 SM=go2w_mid64hpmlo_smoke; local SL=runs/_console/$SM.log L=runs/_console/$T.log
  local EC="GRAM_FAULT_FAMILY=1 GRAM_FF_MODE=sets GRAM_HEAD_PEN=1 GRAM_MIRROR_LOSS=4.0 GRAM_MIRROR_LOSS_NODETACH=1"
  stop2() { echo "S56_STOPPED C2: $1 $(date +%m-%d_%H:%M)" >> $ST; echo "$(date -Is) gpu0_plan11 C2 stopped: $1 (no retry)" >> $PL; exit 1; }
  l2s() { ( export $EC; export GRAM_FF_SETS="$SETS"; launch $SM tmp/mini_args.txt 20 1 ); }
  l2t() { ( export $EC GRAM_SAVE_EVERY=2500; export GRAM_FF_SETS="$SETS"; launch $T tmp/mini_args.txt 5000 12 ); }
  take $SM l2s
  echo "$(date -Is) started $SM (§7.33 C2 smoke, 20 it, GPU$G)" >> $PL
  smoke_end $SM
  local tb=$(grep -a -c Traceback $SL) last=$(grep -a "Learning iteration" $SL | tail -1 | grep -o "[0-9]*/" | tr -d /)
  local bad=$(grep -a "Mean reward:" $SL | awk '{v=$NF} v=="nan" || v=="inf" || v=="-inf" {n++} END {print n+0}')
  local nd=$(grep -a -c "\[MLOSS\] GRAM_MIRROR_LOSS_NODETACH=1" $SL) ml=$(grep -a "\[MLOSS\] GRAM_MIRROR_LOSS=4.0" $SL | head -1 | cut -c1-80)
  local ls1=$(grep -a -c "\[LS\]" $SL) hp=$(grep -a -c "\[HEADPEN\]" $SL) ff=$(grep -a "\[FF\] mode sets" $SL | head -1 | cut -c1-60)
  echo "S56_SMOKE_C2 $SM last_it $last tb $tb nonfinite $bad nodetach $nd ls $ls1 headpen $hp | $ml | $ff $(date +%m-%d_%H:%M)" >> $ST
  rm -rf $RUNS/*_$SM $I/cache/kit/$SM; echo "$(date -Is) deleted $SM run dir" >> $PL
  [ "$tb" = 0 ] && [ "$last" = 19 ] && [ "$bad" = 0 ] && [ "$nd" != 0 ] && [ -n "$ml" ] && [ "$ls1" = 0 ] && [ "$hp" != 0 ] || stop2 "smoke failed"
  take $T l2t
  echo "$(date -Is) started $T (§7.33 C2 mirror loss without detach, 5000 it, GPU$G)" >> $PL; echo "S56_TRAIN_START $T gpu$G $(date +%m-%d_%H:%M)" >> $ST
  guard $T || stop2 "3 trainings on GPU0"
  sleep 50; local d=$(ls -d $RUNS/*_$T | tail -1)
  grep -a -q Traceback $L && { sleep 30; alive $T || stop2 "traceback at start"; }
  while alive $T; do sleep 120; done; sleep 30
  local ck=$(ls $d | grep "^model_[0-9]*.pt$" | sort -t_ -k2 -n | tail -1)
  echo "S56_TRAINED $T $ck tb=$(grep -a -c Traceback $L) | $(grep -a '\[MLOSS\] it ' $L | tail -1 | cut -c1-120) $(date +%m-%d_%H:%M)" >> $ST
  [ "$ck" = model_4999.pt ] && [ "$(grep -a -c Traceback $L)" = 0 ] || stop2 "did not finish cleanly (last ckpt $ck)"
  grep -q "^MMLo5k|" $SC/cm_models.txt || echo "MMLo5k|$T|contextual_rl|full|model_4999.pt" >> $SC/cm_models.txt
  qm MMLo5k; exit 0; }
[ "${1:-}" = run ] || { echo "SRCS=$SRCS GEN=$GEN cnt0=$(cnt) lock=$([ -d $LK ] && echo HELD || echo free) nsets=$(echo "$SETS" | tr ';' '\n' | wc -l)"; exit 0; }
echo "S56_G0_PLAN11_START §7.33 C1 go2w_pkS_s1 then C2 go2w_mid64hpmlo_s1 $(date +%m-%d_%H:%M)" >> $ST
( c1 ) &
until grep -q "S56_TRAIN_START go2w_pkS_s1\|S56_STOPPED C1" $ST; do sleep 60; done
( c2 ) &
wait
echo "S56_G0_PLAN11_DONE $(date +%m-%d_%H:%M)" >> $ST
