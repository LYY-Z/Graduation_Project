#!/bin/bash
# 12-09 §7.27 (coordinator 20:55 + 21:00 noise guard): teacher-guidance fine-tunes, GPU0, two side by side, 1500 it each,
# all with GRAM_TEACH_UPW=0.10 GRAM_TEACH_SETS=<the 4 specialist sets> (sampler: 4 sets + 4 mirrors among faulted episodes):
#   (a) go2w_tchS_s1  pphpshare-10k + GRAM_TEACH=tmp/teach (beta 1.0)      (b) go2w_upwS_s1  pphpshare-10k, upweighting only
#   (c) go2w_tchP_s1  pphp-10k (plain) + GRAM_TEACH=tmp/teach (beta 1.0)    (d) go2w_upwP_s1  pphp-10k, upweighting only
# Saved every 500 it; evaluated at model_11000 (~1000 it) and model_11498 (1500 it): D720 cases b and a (normal mode, 4 groups
# FL/FR/RL/RR), B2, S3. Noise reference: PHS100 on the same D720 jobs with eval seeds 2 and 3 (also mask seeds 12 / 13).
# 12-09 23:25 (coordinator): ONE teacher = bFL (t0 specialist, FL knee+wheel 8+12, model_11498); its mirror covers FR (9+13);
# GRAM_TEACH_SETS=8+12 -> guided / upweighted sets = 8+12 and its mirror 9+13. Smoke check: teacher count = lines of teachers.txt.
# Evals also in TB mode (D720bTB / D720aTB) for the coordinator's no-rule report.
# Starts only via gpu0_plan.sh after tmp/teach_go (written by hand after the §7.27 condition was checked; tmp/teach/teachers.txt).
I=/data3/robotic_dog/lyy_ws/gram_innov; RUNS=$I/runs/unitree_go2w_custom; SC=$I/scripts/cmap; ST=$I/logs_console/sp_status.log; J=$SC/ca_jobs_ppshare.txt
MODE=${1:-run}; G=0; PL=logs_console/PAUSED_FOR_USER.txt; NIT=1500
SRCS=$(ls $RUNS | grep "_go2w_pphpshare_s1$" | tail -1); SRCP=$(ls $RUNS | grep "_go2w_pphp_s1$" | tail -1)
TS=$(cut -d'|' -f1 $I/tmp/teach/teachers.txt | grep -v '^#' | tr '\n' ';' | sed 's/;$//')
COM="GRAM_FAULT_FAMILY=1 GRAM_FF_MODE=kdead GRAM_HEAD_PEN=1 GRAM_TEACH_UPW=0.10 GRAM_TEACH_SETS=$TS GRAM_SAVE_EVERY=500"
TCH="GRAM_TEACH=$I/tmp/teach GRAM_TEACH_BETA=1.0"
cd $I
alive() { ps -u robotic_dog -o args= | grep -v grep | grep -q -- "--run_name $1 "; }
wk() { ps -u robotic_dog -o args= | grep -v grep | grep -q "ca_worker.sh 1 pshw1 " || \
         setsid nohup bash $SC/ca_worker.sh 1 pshw1 $J > /dev/null 2>&1 < /dev/null & }
ours_gpu() { nvidia-smi --query-compute-apps=pid --format=csv,noheader -i $1 | while read -r p; do
      tr '\0' ' ' < /proc/$p/cmdline 2>/dev/null | grep -E -q "lyy_ws.*(source.train|train_moe_ft)" && echo x; done | wc -l; }
add() { grep -q "^${1%%|*}|" $J || echo "$1" >> $J; }
launch() {   # launch <tag> <env> <src run> <iterations>
  ( export $2; AR=$(sed "s/--max_iterations 10000/--max_iterations $4/" tmp/pp_args.txt)
    bash scripts/run_wfam.sh $G $1 8 $AR --load_run $3 --checkpoint model_9999.pt >> $ST ); }
smoke() {   # smoke <tag> <env> <src>
  local SM=$1 SL=runs/_console/$1.log
  until [ "$(ours_gpu $G)" -le 1 ]; do sleep 60; done
  launch $SM "$2" $3 20; echo "$(date -Is) started $SM (§7.27 smoke, 20 it, GPU$G: $2)" >> $PL; local t0=$(date +%s)
  until grep -a -q "Learning iteration 10018/" $SL || ! alive $SM || [ $(( $(date +%s) - t0 )) -gt 900 ]; do sleep 10; done; sleep 20
  if alive $SM; then
    for p in $(ps -u robotic_dog -o pid=,args= | grep -v grep | grep -- "source.train --run_name $SM " | grep -v timeout | awk '{print $1}'); do
      kill -INT $p && echo "$(date -Is) SIGINT $SM python pid $p (smoke done / validation phase; cmdline+owner checked)" >> $PL; done
    sleep 40; fi
  local tb=$(grep -a -c Traceback $SL) last=$(grep -a "Learning iteration" $SL | tail -1 | grep -o "[0-9]*/" | tr -d /)
  local nt=$(grep -a -c "\[TEACH\]   teacher" $SL) t1=$(grep -a "\[TEACH\] GRAM_TEACH=" $SL | head -1 | cut -c1-160)
  local fm=$(grep -a "\[TEACH\] first minibatch" $SL | head -1) up=$(grep -a "\[UPW\]" $SL | head -1 | cut -c1-200)
  local ld=$(grep -a "Loading model checkpoint" $SL | head -1 | grep -o "[^/]*/model_9999.pt")
  echo "S43_TCH_SMOKE $SM last_it $last tb $tb teachers $nt | $t1 | $fm | $up | $ld | $(grep -a '\[TEACH\] it ' $SL | tail -1) $(date +%m-%d_%H:%M)" >> $ST
  rm -rf $RUNS/*_$SM $I/cache/kit/$SM; echo "$(date -Is) deleted $SM run dir" >> $PL
  [ "$tb" = 0 ] && [ "$last" = 10018 ] && [ "$nt" = "$(grep -v '^#' $I/tmp/teach/teachers.txt | grep -c .)" ] && [ -n "$t1" ] && [ -n "$fm" ] && [ -n "$up" ] && [ -n "$ld" ]; }
qk() {   # qk <key> <tag> <ckpt> <prefix or ->
  local K=$1 PF=$4; [ "$PF" = - ] && PF=""; PF=${PF:+$PF }
  grep -q "^$K|" $SC/cm_models.txt || echo "$K|$2|contextual_rl|full|$3" >> $SC/cm_models.txt
  add "${K}_D720b|ca|$K|4096|${PF}W_DMASK=grp:8+12;9+13;10+14;11+15 W_ONSET=250 W_MASK_SEED=11||full"
  add "${K}_D720a|ca|$K|4096|${PF}W_DMASK=grp:4+8;5+9;6+10;7+11 W_ONSET=250 W_MASK_SEED=11||full"
  add "${K}_D720bTB|ca|$K|4096|${PF}W_DMASK=grp:8+12;9+13;10+14;11+15 W_ONSET=250 W_MASK_SEED=11 W_TERMBASE=1||full"
  add "${K}_D720aTB|ca|$K|4096|${PF}W_DMASK=grp:4+8;5+9;6+10;7+11 W_ONSET=250 W_MASK_SEED=11 W_TERMBASE=1||full"
  for s in B2 S3; do l=$(grep -h "^${s}_PP|" $SC/*.txt | head -1)
    add "$(echo "$l" | awk -F'|' -v id="${K}_$s" -v m="$K" -v pf="$PF" 'BEGIN{OFS="|"} {$1=id; $3=m; $5=pf $5; print}')"; done
  echo "S43_TCH_QUEUED $K $2 $3 $(date +%m-%d_%H:%M)" >> $ST; wk; }
watch_run() {   # watch_run <tag> <key letter> <prefix or ->: queue evals at model_11000 and at the end
  local T=$1 L=runs/_console/$1.log; sleep 200; local d=$(ls -d $RUNS/*_$T | tail -1)
  # coordinator 21:40: episode length of non-guided faulted episodes at it ~500 vs the first [UPW] line (its 0-100): report a drop > 20 %
  until grep -a -q "\[UPW\] it~500:" $L || ! alive $T; do sleep 120; done
  local e1=$(grep -a "\[UPW\] it~100:" $L | head -1 | sed 's/.*not guided) [0-9]* \/ \([0-9.]*\).*/\1/') e5=$(grep -a "\[UPW\] it~500:" $L | head -1 | sed 's/.*not guided) [0-9]* \/ \([0-9.]*\).*/\1/')
  local fl=$(awk -v a="$e1" -v b="$e5" 'BEGIN{print (a > 0 && b < 0.8 * a) ? "DROP_OVER_20PCT" : "ok"}')
  echo "S43_TCH_EPLEN500 $T non-guided faulted mean episode length it~100 $e1 -> it~500 $e5 : $fl | $(grep -a '\[TEACH\] it ' $L | tail -1 | cut -c1-200) $(date +%m-%d_%H:%M)" >> $ST
  until [ -f $d/model_11000.pt ] || ! alive $T; do sleep 120; done
  [ -f $d/model_11000.pt ] && { sleep 60; qk TCH${2}10 $T model_11000.pt $3; }
  while alive $T; do sleep 120; done; sleep 30
  local ck=$(ls $d | grep "^model_[0-9]*.pt$" | sort -t_ -k2 -n | tail -1)
  echo "S43_TCH_TRAINED $T $ck tb=$(grep -a -c Traceback $L) | $(grep -a '\[TEACH\] it ' $L | tail -1 | cut -c1-220) $(date +%m-%d_%H:%M)" >> $ST
  [ "$ck" = model_11498.pt ] && qk TCH${2}15 $T $ck $3; }
pair() {   # pair <tagX> <envX> <srcX> <keyX> <pfX> <tagY> <envY> <srcY> <keyY> <pfY>
  until [ "$(ours_gpu $G)" = 0 ]; do sleep 60; done
  launch $1 "$2" $3 $NIT; echo "$(date -Is) started $1 (§7.27, $2, from $3 model_9999, $NIT it, GPU$G)" >> $PL
  echo "S43_TCH_TRAIN_START $1 $(date +%m-%d_%H:%M)" >> $ST; watch_run $1 $4 $5 & sleep 240
  launch $6 "$7" $8 $NIT; echo "$(date -Is) started $6 (§7.27, $7, from $8 model_9999, $NIT it, GPU$G)" >> $PL
  echo "S43_TCH_TRAIN_START $6 $(date +%m-%d_%H:%M)" >> $ST; watch_run $6 $9 ${10} & sleep 240; wait; }
[ "$MODE" = run ] || exit 1
echo "S43_TCH_START sets $TS $(date +%m-%d_%H:%M)" >> $ST
# noise reference (eval only)
for s in 2 3; do
  add "TCHN_D720b_PHS100_s$s|ca|PHS100|4096|GRAM_LEGSHARE=1 W_DMASK=grp:8+12;9+13;10+14;11+15 W_ONSET=250 W_MASK_SEED=1$s|--seed $s|full"
  add "TCHN_D720a_PHS100_s$s|ca|PHS100|4096|GRAM_LEGSHARE=1 W_DMASK=grp:4+8;5+9;6+10;7+11 W_ONSET=250 W_MASK_SEED=1$s|--seed $s|full"; done
wk
smoke go2w_tchS_smoke "$COM GRAM_LEGSHARE=1 $TCH" $SRCS || { echo "S43_TCH_SMOKE_FAILED shared: stage stopped $(date +%m-%d_%H:%M)" >> $ST; exit 1; }
smoke go2w_tchP_smoke "$COM $TCH" $SRCP || { echo "S43_TCH_SMOKE_FAILED plain: stage stopped $(date +%m-%d_%H:%M)" >> $ST; exit 1; }
pair go2w_tchS_s1 "$COM GRAM_LEGSHARE=1 $TCH" $SRCS a GRAM_LEGSHARE=1  go2w_upwS_s1 "$COM GRAM_LEGSHARE=1" $SRCS b GRAM_LEGSHARE=1
pair go2w_tchP_s1 "$COM $TCH" $SRCP c -  go2w_upwP_s1 "$COM" $SRCP d -
echo "S43_TCH_ALL_DONE $(date +%m-%d_%H:%M)" >> $ST
