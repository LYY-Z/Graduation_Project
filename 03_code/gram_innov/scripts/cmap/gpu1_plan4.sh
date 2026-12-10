#!/bin/bash
# 12-10 15:00 coordinator (§7.33 D): after go2w_pphpavg_s1 has trained (S53_PAV_TRAINED) and GPU1 has none of our trainings:
# go2w_tchK_s1 = g recipe (two teachers tmp/teach2, beta 1.0, decay 500, UPW 0.10 on 8+12;4+8 + mirrors, GRAM_NORM_RESUME_COUNT=1)
# on the mirror-averaged plain model pphpavg model_9999 with GRAM_MIRROR_AVG=1; 1500 it, save every 500; evals TCHk10 (model_11000),
# TCHk15 (model_11498), teach_run qk jobs with prefix GRAM_MIRROR_AVG=1.
# Smoke 20 it: it 10018, tb 0, [NORM-RESUME], [MAVG] line, 2 teacher lines, [TEACH] first minibatch, [TEACH-DECAY], [UPW] 4 sets,
# [HEADPEN], no [LS], loads pphpavg model_9999.
I=/data3/robotic_dog/lyy_ws/gram_innov; RUNS=$I/runs/unitree_go2w_custom; SC=$I/scripts/cmap; ST=$I/logs_console/sp_status.log; J=$SC/ca_jobs_ppshare.txt
G=1; PL=logs_console/PAUSED_FOR_USER.txt; NIT=1500; LAST=model_11498.pt
cd $I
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
  echo "S57_QUEUED $K $2 $3 $(date +%m-%d_%H:%M)" >> $ST; wk; }
stop() { echo "S57_STOPPED D: $1 $(date +%m-%d_%H:%M)" >> $ST; echo "$(date -Is) gpu1_plan4 D stopped: $1 (no retry)" >> $PL; exit 1; }
[ "${1:-}" = run ] || { echo "cnt1=$(cnt) pav_trained=$(grep -c S53_PAV_TRAINED $ST)"; exit 0; }
echo "S57_G1_PLAN4_START §7.33 D go2w_tchK_s1 after PAV $(date +%m-%d_%H:%M)" >> $ST
until grep -q "S53_PAV_TRAINED" $ST && [ "$(cnt)" = 0 ]; do sleep 60; done
SRC=$(ls $RUNS | grep "_go2w_pphpavg_s1$" | tail -1); [ -f $RUNS/$SRC/model_9999.pt ] || stop "no pphpavg model_9999"
E="GRAM_FAULT_FAMILY=1 GRAM_FF_MODE=kdead GRAM_HEAD_PEN=1 GRAM_MIRROR_AVG=1 GRAM_TEACH=$I/tmp/teach2 GRAM_TEACH_SETS=8+12;4+8 GRAM_TEACH_UPW=0.10 GRAM_TEACH_BETA=1.0 GRAM_TEACH_DECAY_ITS=500 GRAM_SAVE_EVERY=500 GRAM_NORM_RESUME_COUNT=1"
T=go2w_tchK_s1; SM=go2w_tchK_smoke; SL=runs/_console/$SM.log; L=runs/_console/$T.log
launch() { ( export $E; AR=$(sed "s/--max_iterations 10000/--max_iterations $2/" tmp/pp_args.txt)
    bash scripts/run_wfam.sh $G $1 8 $AR --load_run $SRC --checkpoint model_9999.pt >> $ST ); }
launch $SM 20; echo "$(date -Is) started $SM (§7.33 D smoke, 20 it, GPU$G, from $SRC model_9999)" >> $PL; t0=$(date +%s)
until grep -a -q "Learning iteration 10018/" $SL || ! alive $SM || [ $(( $(date +%s) - t0 )) -gt 900 ]; do sleep 10; done; sleep 20
if alive $SM; then
  for p in $(ps -u robotic_dog -o pid=,args= | grep -v grep | grep -- "source.train --run_name $SM " | grep -v timeout | awk '{print $1}'); do
    kill -INT $p && echo "$(date -Is) SIGINT $SM python pid $p (smoke done; cmdline+owner checked by ps -u)" >> $PL; done; sleep 40; fi
tb=$(grep -a -c Traceback $SL); last=$(grep -a "Learning iteration" $SL | tail -1 | grep -o "[0-9]*/" | tr -d /)
nr=$(grep -a -c "\[NORM-RESUME\] GRAM_NORM_RESUME_COUNT=1" $SL); ld=$(grep -a "Loading model checkpoint" $SL | head -1 | grep -o "[^/]*/model_9999.pt")
mv=$(grep -a -c "\[MAVG\] GRAM_MIRROR_AVG=1" $SL); nt=$(grep -a -c "\[TEACH\]   teacher" $SL); fm=$(grep -a "\[TEACH\] first minibatch" $SL | head -1 | cut -c1-120)
dc=$(grep -a -c "\[TEACH-DECAY\] GRAM_TEACH_DECAY_ITS=500" $SL); up=$(grep -a "\[UPW\] GRAM_TEACH_UPW" $SL | head -1 | cut -c1-200)
hp=$(grep -a -c "\[HEADPEN\]" $SL); ls1=$(grep -a -c "\[LS\] GRAM_LEGSHARE=1" $SL)
echo "S57_SMOKE_D $SM last_it $last tb $tb norm_resume $nr mavg $mv teachers $nt decay $dc headpen $hp ls $ls1 | $fm | $up | $ld $(date +%m-%d_%H:%M)" >> $ST
rm -rf $RUNS/*_$SM $I/cache/kit/$SM; echo "$(date -Is) deleted $SM run dir" >> $PL
ok=1; for s in 8+12 9+13 4+8 5+9; do echo "$up" | grep -q "'$s'" || ok=0; done
[ "$tb" = 0 ] && [ "$last" = 10018 ] && [ "$nr" != 0 ] && [ "$mv" != 0 ] && [ "$nt" = 2 ] && [ -n "$fm" ] && [ "$dc" != 0 ] && [ "$hp" != 0 ] && \
  [ "$ls1" = 0 ] && [ "$ld" = "$SRC/model_9999.pt" ] && [ $ok = 1 ] || stop "smoke failed"
[ "$(cnt)" = 0 ] || stop "GPU1 not free"
launch $T $NIT; echo "$(date -Is) started $T (§7.33 D, $E, from $SRC model_9999, $NIT it, GPU$G)" >> $PL; echo "S57_TRAIN_START $T gpu$G $(date +%m-%d_%H:%M)" >> $ST
sleep 200; d=$(ls -d $RUNS/*_$T | tail -1)
grep -a -q Traceback $L && { sleep 30; alive $T || stop "traceback at start"; }
until [ -f $d/model_11000.pt ] || ! alive $T; do sleep 120; done
[ -f $d/model_11000.pt ] && { sleep 60; qk TCHk10 $T model_11000.pt GRAM_MIRROR_AVG=1; }
while alive $T; do sleep 120; done; sleep 30
ck=$(ls $d | grep "^model_[0-9]*.pt$" | sort -t_ -k2 -n | tail -1)
echo "S57_TRAINED $T $ck tb=$(grep -a -c Traceback $L) | $(grep -a '\[TEACH\] it ' $L | tail -1 | cut -c1-150) $(date +%m-%d_%H:%M)" >> $ST
[ "$ck" = $LAST ] && [ "$(grep -a -c Traceback $L)" = 0 ] || stop "did not finish cleanly (last ckpt $ck)"
qk TCHk15 $T $LAST GRAM_MIRROR_AVG=1
echo "S57_G1_PLAN4_DONE $(date +%m-%d_%H:%M)" >> $ST
