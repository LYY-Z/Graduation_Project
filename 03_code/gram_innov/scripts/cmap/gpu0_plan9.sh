#!/bin/bash
# 12-10 11:25 coordinator (§7.31): two 1500-it fine-tunes side by side on GPU0, both GRAM_NORM_RESUME_COUNT=1, save every 500, evals
# at model_11000 / model_11498 (teach_run qk: _D720b _D720a _D720bTB _D720aTB _B2 _S3):
#  (i) go2w_tchP2decN_s1, keys TCHi10 / TCHi15: PLAIN actor from pphp model_9999 + two teachers (tmp/teach2: bFL 8+12, aFL 4+8),
#      GRAM_TEACH_BETA=1.0 GRAM_TEACH_DECAY_ITS=500, UPW 0.10 over 8+12;4+8 (+ mirrors). Eval prefix: none.
#  (j) go2w_upwS2N_s1, keys TCHj10 / TCHj15: shared actor from pphpshare model_9999, UPW 0.10 over 8+12;4+8 (+ mirrors), NO teacher.
#      Eval prefix GRAM_LEGSHARE=1.
# Each: 20-it smoke (no traceback, it 10018, [NORM-RESUME], model_9999 of the right run loaded, [UPW] with the four sets, [HEADPEN];
# (i) also 2 teacher lines, [TEACH] first minibatch, [TEACH-DECAY]; (j) no [TEACH] lines; (i) no [LS] line, (j) [LS] line).
# Slots: launches serialised with tmp/g0_launch.lock; count of our GPU0 trainings (max of ps + CUDA_VISIBLE_DEVICES, nvidia-smi) <= 1.
I=/data3/robotic_dog/lyy_ws/gram_innov; RUNS=$I/runs/unitree_go2w_custom; SC=$I/scripts/cmap; ST=$I/logs_console/sp_status.log; J=$SC/ca_jobs_ppshare.txt
G=0; PL=logs_console/PAUSED_FOR_USER.txt; NIT=1500; LAST=model_11498.pt; LK=$I/tmp/g0_launch.lock
cd $I
SRCS=$(ls $RUNS | grep "_go2w_pphpshare_s1$" | tail -1); SRCP=$(ls $RUNS | grep "_go2w_pphp_s1$" | tail -1)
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
  echo "S54_QUEUED $K $2 $3 $(date +%m-%d_%H:%M)" >> $ST; wk; }
launch() {   # launch <tag> <env> <iterations> <src run>
  ( export $2; AR=$(sed "s/--max_iterations 10000/--max_iterations $3/" tmp/pp_args.txt)
    bash scripts/run_wfam.sh $G $1 8 $AR --load_run $4 --checkpoint model_9999.pt >> $ST ); }
take() { local T=$1; shift
  while true; do
    if mkdir $LK 2> /dev/null; then
      if [ "$(cnt)" -le 1 ]; then "$@"; local t0=$(date +%s); until alive $T || [ $(( $(date +%s) - t0 )) -gt 120 ]; do sleep 5; done; sleep 10; rmdir $LK; break; fi
      rmdir $LK; fi
    sleep 30; done; }
smoke_end() { local SM=$1 SL=runs/_console/$1.log t0=$(date +%s)
  until grep -a -q "Learning iteration 10018/" $SL || ! alive $SM || [ $(( $(date +%s) - t0 )) -gt 900 ]; do sleep 10; done; sleep 20
  if alive $SM; then
    for p in $(ps -u robotic_dog -o pid=,args= | grep -v grep | grep -- "source.train --run_name $SM " | grep -v timeout | awk '{print $1}'); do
      kill -INT $p && echo "$(date -Is) SIGINT $SM python pid $p (smoke done; cmdline+owner checked by ps -u)" >> $PL; done; sleep 40; fi; }
arm() {   # arm <name> <tag> <env> <src run> <key10> <key15> <eval prefix or -> <teacher: 1|0>
  local A=$1 T=$2 EV=$3 SRC=$4 K10=$5 K15=$6 PF=$7 TC=$8 SM=${2%_s1}_smoke; local SL=runs/_console/$SM.log L=runs/_console/$2.log
  astop() { echo "S54_STOPPED $A ($T): $1 $(date +%m-%d_%H:%M)" >> $ST; echo "$(date -Is) gpu0_plan9 $A stopped: $1 (no retry)" >> $PL; exit 1; }
  take $SM launch $SM "$EV" 20 $SRC; echo "$(date -Is) started $SM (§7.31 $A smoke, 20 it, GPU$G, from $SRC model_9999: $EV)" >> $PL
  smoke_end $SM
  local tb=$(grep -a -c Traceback $SL) last=$(grep -a "Learning iteration" $SL | tail -1 | grep -o "[0-9]*/" | tr -d /)
  local nr=$(grep -a -c "\[NORM-RESUME\] GRAM_NORM_RESUME_COUNT=1" $SL) ld=$(grep -a "Loading model checkpoint" $SL | head -1 | grep -o "[^/]*/model_9999.pt")
  local up=$(grep -a "\[UPW\] GRAM_TEACH_UPW" $SL | head -1 | cut -c1-220) hp=$(grep -a -c "\[HEADPEN\]" $SL) ls1=$(grep -a -c "\[LS\] GRAM_LEGSHARE=1" $SL)
  local nt=$(grep -a -c "\[TEACH\]   teacher" $SL) fm=$(grep -a "\[TEACH\] first minibatch" $SL | head -1 | cut -c1-120) dc=$(grep -a -c "\[TEACH-DECAY\] GRAM_TEACH_DECAY_ITS=500" $SL)
  echo "S54_SMOKE_$A $SM last_it $last tb $tb norm_resume $nr headpen $hp ls $ls1 teachers $nt decay $dc | $fm | $up | $ld $(date +%m-%d_%H:%M)" >> $ST
  rm -rf $RUNS/*_$SM $I/cache/kit/$SM; echo "$(date -Is) deleted $SM run dir" >> $PL
  local ok=1; for s in 8+12 9+13 4+8 5+9; do echo "$up" | grep -q "'$s'" || ok=0; done
  [ "$tb" = 0 ] && [ "$last" = 10018 ] && [ "$nr" != 0 ] && [ "$hp" != 0 ] && [ "$ld" = "$SRC/model_9999.pt" ] && [ $ok = 1 ] || astop "smoke failed (common checks)"
  if [ $TC = 1 ]; then [ "$nt" = 2 ] && [ -n "$fm" ] && [ "$dc" != 0 ] && [ "$ls1" = 0 ] || astop "smoke failed (teacher / plain checks)"
  else [ "$nt" = 0 ] && [ -z "$fm" ] && [ "$ls1" != 0 ] || astop "smoke failed (no-teacher / shared checks)"; fi
  take $T launch $T "$EV" $NIT $SRC
  echo "$(date -Is) started $T (§7.31 $A, $EV, from $SRC model_9999, $NIT it, GPU$G)" >> $PL; echo "S54_TRAIN_START $T gpu$G $(date +%m-%d_%H:%M)" >> $ST
  sleep 150
  if [ "$(cnt)" -ge 3 ]; then
    for p in $(ps -u robotic_dog -o pid=,args= | grep -v grep | grep -- "source.train --run_name $T " | grep -v timeout | awk '{print $1}'); do
      kill -INT $p && echo "$(date -Is) SIGINT $T python pid $p: GPU0 had 3 of our trainings" >> $PL; done; astop "3 trainings on GPU0"; fi
  sleep 50; local d=$(ls -d $RUNS/*_$T | tail -1)
  grep -a -q Traceback $L && { sleep 30; alive $T || astop "$T traceback at start"; }
  until grep -a -q "\[UPW\] it~500:" $L || ! alive $T; do sleep 120; done
  echo "S54_EPLEN500 $T $(grep -a '\[UPW\] it~100:' $L | head -1 | cut -c1-170) || $(grep -a '\[UPW\] it~500:' $L | head -1 | cut -c1-170) $(date +%m-%d_%H:%M)" >> $ST
  until [ -f $d/model_11000.pt ] || ! alive $T; do sleep 120; done
  [ -f $d/model_11000.pt ] && { sleep 60; qk $K10 $T model_11000.pt $PF; }
  while alive $T; do sleep 120; done; sleep 30
  local ck=$(ls $d | grep "^model_[0-9]*.pt$" | sort -t_ -k2 -n | tail -1)
  echo "S54_TRAINED $T $ck tb=$(grep -a -c Traceback $L) | $(grep -a '\[TEACH\] it ' $L | tail -1 | cut -c1-150) $(date +%m-%d_%H:%M)" >> $ST
  [ "$ck" = $LAST ] && [ "$(grep -a -c Traceback $L)" = 0 ] || astop "$T did not finish cleanly (last ckpt $ck)"
  qk $K15 $T $LAST $PF; exit 0; }
[ "${1:-}" = run ] || { echo "SRCS=$SRCS SRCP=$SRCP cnt0=$(cnt) lock=$([ -d $LK ] && echo HELD || echo free)"; cat tmp/teach2/teachers.txt; exit 0; }
rmdir $LK 2> /dev/null
echo "S54_G0_PLAN9_START (i) go2w_tchP2decN_s1 TCHi* | (j) go2w_upwS2N_s1 TCHj* $(date +%m-%d_%H:%M)" >> $ST
COM="GRAM_FAULT_FAMILY=1 GRAM_FF_MODE=kdead GRAM_HEAD_PEN=1 GRAM_TEACH_UPW=0.10 GRAM_TEACH_SETS=8+12;4+8 GRAM_SAVE_EVERY=500 GRAM_NORM_RESUME_COUNT=1"
( arm i go2w_tchP2decN_s1 "$COM GRAM_TEACH=$I/tmp/teach2 GRAM_TEACH_BETA=1.0 GRAM_TEACH_DECAY_ITS=500" $SRCP TCHi10 TCHi15 - 1 ) &
sleep 30
( arm j go2w_upwS2N_s1 "$COM GRAM_LEGSHARE=1" $SRCS TCHj10 TCHj15 GRAM_LEGSHARE=1 0 ) &
wait
echo "S54_G0_PLAN9_DONE $(date +%m-%d_%H:%M)" >> $ST
