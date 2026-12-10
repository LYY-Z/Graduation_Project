#!/bin/bash
# 12-10 15:45 coordinator / user: keep both GPUs full (2 of ours each), literature baselines first. Replaces gpu_plan12.sh (K4/K3,
# nothing launched yet) and gpu1_plan4.sh (D, still waiting; it needed 0 of ours on GPU1). Shared priority queue (markers in
# tmp/q13/<prio>_<job>.wait / .started; a job may take a free slot only if no lower-numbered job is waiting): 10 K4, 20 K3, 30 D;
# later scripts add 40 C3, 50 C1b, 60 C3b with the same markers. A slot = a GPU with <= 1 of our trainings (ps + nvidia-smi),
# under that GPU's launch lock tmp/g<g>_launch.lock; guard 150 s after a launch: >= 3 of ours on that GPU -> SIGINT the new run.
#   K4 / K3 (§7.34): as gpu_plan12.sh (specialist recipe from pphpshare model_9999, kdead KP one-hot 4 / 3 dead, WHOLELEG 0,
#     generalist onset; smoke checks; evals B2 SPK<k>_10 / SPK<k>_15).
#   D (§7.33): as gpu1_plan4.sh (g recipe on pphpavg model_9999 with GRAM_MIRROR_AVG=1; smoke checks; qk TCHk10 / TCHk15),
#     eligible once S53_PAV_TRAINED; any GPU.
I=/data3/robotic_dog/lyy_ws/gram_innov; RUNS=$I/runs/unitree_go2w_custom; SC=$I/scripts/cmap; ST=$I/logs_console/sp_status.log; J=$SC/ca_jobs_ppshare.txt
PL=logs_console/PAUSED_FOR_USER.txt; NIT=1500; LAST=model_11498.pt; Q=$I/tmp/q13
cd $I; mkdir -p $Q
SRCS=$(ls $RUNS | grep "_go2w_pphpshare_s1$" | tail -1)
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
smoke_end() {   # smoke_end <smoke tag>: wait for it 10018 (or exit / 900 s), SIGINT if still alive
  local SM=$1 SL=runs/_console/$1.log t0=$(date +%s)
  until grep -a -q "Learning iteration 10018/" $SL || ! alive $SM || [ $(( $(date +%s) - t0 )) -gt 900 ]; do sleep 10; done; sleep 20
  alive $SM && { sigint $SM "smoke done"; sleep 40; }; }
guard() {   # guard <tag> <gpu> <stopfn>
  sleep 150; [ "$(cnt $2)" -ge 3 ] && { sigint $1 "GPU$2 had 3 of our trainings"; $3 "3 trainings on GPU$2"; }; }

# ---------------- K4 / K3 (§7.34) ----------------
lk() {   # lk <tag> <kp> <iterations> <gpu>
  ( export GRAM_FAULT_FAMILY=1 GRAM_FF_MODE=kdead GRAM_FF_KP="$2" GRAM_FF_WHOLELEG=0 GRAM_HEAD_PEN=1 GRAM_LEGSHARE=1 GRAM_SAVE_EVERY=500 GRAM_NORM_RESUME_COUNT=1
    AR=$(sed "s/--max_iterations 10000/--max_iterations $3/" tmp/pp_args.txt)
    bash scripts/run_wfam.sh $4 $1 8 $AR --load_run $SRCS --checkpoint model_9999.pt >> $ST ); }
qb() { grep -q "^$1|" $SC/cm_models.txt || echo "$1|$2|contextual_rl|full|$3" >> $SC/cm_models.txt
  add "$(grep "^B2_PHS100|" $J | head -1 | sed "s/^B2_PHS100|ca|PHS100|/B2_$1|ca|$1|/")"; wk; }
armk() {   # armk <prio> <K4|K3> <kp>
  local P=$1 k=$2 kp=$3 T=go2w_spk${2:1}_s1 SM=go2w_spk${2:1}_smoke; local SL=runs/_console/$SM.log L=runs/_console/$T.log M=$Q/$1_$2
  local kl="[$(echo $kp | sed 's/\([0-9]\)/\1.0/g; s/,/, /g')]"
  astop() { echo "S58_STOPPED $k ($T): $1 $(date +%m-%d_%H:%M)" >> $ST; echo "$(date -Is) gpu_q13 $k stopped: $1 (no retry)" >> $PL; touch $M.started; exit 1; }
  touch $M.wait
  take $P $SM lk $SM $kp 20; echo "$(date -Is) started $SM (§7.34 smoke, 20 it, GPU$GG, KP $kp, from $SRCS model_9999)" >> $PL
  smoke_end $SM
  local tb=$(grep -a -c Traceback $SL) last=$(grep -a "Learning iteration" $SL | tail -1 | grep -o "[0-9]*/" | tr -d /)
  local nr=$(grep -a -c "\[NORM-RESUME\] GRAM_NORM_RESUME_COUNT=1" $SL) ld=$(grep -a "Loading model checkpoint" $SL | head -1 | grep -o "[^/]*/model_9999.pt")
  local ff=$(grep -a "\[FF\] mode kdead" $SL | head -1 | cut -c1-120) on=$(grep -a "onset0=" $SL | head -1 | grep -o "onset0=[^ ]* onset_max=[^ ]*")
  local hp=$(grep -a -c "\[HEADPEN\]" $SL) ls1=$(grep -a -c "\[LS\] GRAM_LEGSHARE=1" $SL)
  echo "S58_SMOKE_$k $SM gpu$GG last_it $last tb $tb norm_resume $nr headpen $hp ls $ls1 | $ff | $on | $ld $(date +%m-%d_%H:%M)" >> $ST
  rm -rf $RUNS/*_$SM $I/cache/kit/$SM; echo "$(date -Is) deleted $SM run dir" >> $PL
  [ "$tb" = 0 ] && [ "$last" = 10018 ] && [ "$nr" != 0 ] && [ "$hp" != 0 ] && [ "$ls1" != 0 ] && [ "$ld" = "$SRCS/model_9999.pt" ] && \
    echo "$ff" | grep -q -F "$kl whole leg 0.0" && [ "$on" = "onset0=0.5 onset_max=750" ] || astop "smoke failed"
  take $P $T lk $T $kp $NIT; local G=$GG; touch $M.started
  echo "$(date -Is) started $T (§7.34 class specialist $k, KP $kp, from $SRCS model_9999, $NIT it, GPU$G)" >> $PL; echo "S58_TRAIN_START $T gpu$G $(date +%m-%d_%H:%M)" >> $ST
  guard $T $G astop
  sleep 50; local d=$(ls -d $RUNS/*_$T | tail -1)
  grep -a -q Traceback $L && { sleep 30; alive $T || astop "$T traceback at start"; }
  until [ -f $d/model_11000.pt ] || ! alive $T; do sleep 120; done
  [ -f $d/model_11000.pt ] && { sleep 60; qb SP${k}_10 $T model_11000.pt; echo "S58_QUEUED SP${k}_10 $T model_11000.pt $(date +%m-%d_%H:%M)" >> $ST; }
  while alive $T; do sleep 120; done; sleep 30
  local ck=$(ls $d | grep "^model_[0-9]*.pt$" | sort -t_ -k2 -n | tail -1)
  echo "S58_TRAINED $T $ck tb=$(grep -a -c Traceback $L) | $(grep -a 'Mean episode length' $L | tail -1 | tr -s ' ') $(date +%m-%d_%H:%M)" >> $ST
  [ "$ck" = $LAST ] && [ "$(grep -a -c Traceback $L)" = 0 ] || astop "$T did not finish cleanly (last ckpt $ck)"
  qb SP${k}_15 $T $LAST; echo "S58_QUEUED SP${k}_15 $T $LAST $(date +%m-%d_%H:%M)" >> $ST; exit 0; }

# ---------------- D (§7.33) ----------------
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
EDD="GRAM_FAULT_FAMILY=1 GRAM_FF_MODE=kdead GRAM_HEAD_PEN=1 GRAM_MIRROR_AVG=1 GRAM_TEACH=$I/tmp/teach2 GRAM_TEACH_SETS=8+12;4+8 GRAM_TEACH_UPW=0.10 GRAM_TEACH_BETA=1.0 GRAM_TEACH_DECAY_ITS=500 GRAM_SAVE_EVERY=500 GRAM_NORM_RESUME_COUNT=1"
ld_() {   # ld_ <tag> <iterations> <gpu>
  ( export $EDD; AR=$(sed "s/--max_iterations 10000/--max_iterations $2/" tmp/pp_args.txt)
    bash scripts/run_wfam.sh $3 $1 8 $AR --load_run $SRCA --checkpoint model_9999.pt >> $ST ); }
armd() {
  local P=30 T=go2w_tchK_s1 SM=go2w_tchK_smoke; local SL=runs/_console/$SM.log L=runs/_console/$T.log M=$Q/30_D
  stop() { echo "S57_STOPPED D: $1 $(date +%m-%d_%H:%M)" >> $ST; echo "$(date -Is) gpu_q13 D stopped: $1 (no retry)" >> $PL; touch $M.started; exit 1; }
  until grep -q "S53_PAV_TRAINED" $ST; do sleep 60; done
  SRCA=$(ls $RUNS | grep "_go2w_pphpavg_s1$" | tail -1); [ -f $RUNS/$SRCA/model_9999.pt ] || stop "no pphpavg model_9999"
  touch $M.wait
  take $P $SM ld_ $SM 20; echo "$(date -Is) started $SM (§7.33 D smoke, 20 it, GPU$GG, from $SRCA model_9999)" >> $PL
  smoke_end $SM
  local tb=$(grep -a -c Traceback $SL) last=$(grep -a "Learning iteration" $SL | tail -1 | grep -o "[0-9]*/" | tr -d /)
  local nr=$(grep -a -c "\[NORM-RESUME\] GRAM_NORM_RESUME_COUNT=1" $SL) ld=$(grep -a "Loading model checkpoint" $SL | head -1 | grep -o "[^/]*/model_9999.pt")
  local mv=$(grep -a -c "\[MAVG\] GRAM_MIRROR_AVG=1" $SL) nt=$(grep -a -c "\[TEACH\]   teacher" $SL) fm=$(grep -a "\[TEACH\] first minibatch" $SL | head -1 | cut -c1-120)
  local dc=$(grep -a -c "\[TEACH-DECAY\] GRAM_TEACH_DECAY_ITS=500" $SL) up=$(grep -a "\[UPW\] GRAM_TEACH_UPW" $SL | head -1 | cut -c1-200)
  local hp=$(grep -a -c "\[HEADPEN\]" $SL) ls1=$(grep -a -c "\[LS\] GRAM_LEGSHARE=1" $SL)
  echo "S57_SMOKE_D $SM gpu$GG last_it $last tb $tb norm_resume $nr mavg $mv teachers $nt decay $dc headpen $hp ls $ls1 | $fm | $up | $ld $(date +%m-%d_%H:%M)" >> $ST
  rm -rf $RUNS/*_$SM $I/cache/kit/$SM; echo "$(date -Is) deleted $SM run dir" >> $PL
  local ok=1 s; for s in 8+12 9+13 4+8 5+9; do echo "$up" | grep -q "'$s'" || ok=0; done
  [ "$tb" = 0 ] && [ "$last" = 10018 ] && [ "$nr" != 0 ] && [ "$mv" != 0 ] && [ "$nt" = 2 ] && [ -n "$fm" ] && [ "$dc" != 0 ] && [ "$hp" != 0 ] && \
    [ "$ls1" = 0 ] && [ "$ld" = "$SRCA/model_9999.pt" ] && [ $ok = 1 ] || stop "smoke failed"
  take $P $T ld_ $T $NIT; local G=$GG; touch $M.started
  echo "$(date -Is) started $T (§7.33 D, $EDD, from $SRCA model_9999, $NIT it, GPU$G)" >> $PL; echo "S57_TRAIN_START $T gpu$G $(date +%m-%d_%H:%M)" >> $ST
  guard $T $G stop
  sleep 50; local d=$(ls -d $RUNS/*_$T | tail -1)
  grep -a -q Traceback $L && { sleep 30; alive $T || stop "traceback at start"; }
  until [ -f $d/model_11000.pt ] || ! alive $T; do sleep 120; done
  [ -f $d/model_11000.pt ] && { sleep 60; qk TCHk10 $T model_11000.pt GRAM_MIRROR_AVG=1; }
  while alive $T; do sleep 120; done; sleep 30
  local ck=$(ls $d | grep "^model_[0-9]*.pt$" | sort -t_ -k2 -n | tail -1)
  echo "S57_TRAINED $T $ck tb=$(grep -a -c Traceback $L) | $(grep -a '\[TEACH\] it ' $L | tail -1 | cut -c1-150) $(date +%m-%d_%H:%M)" >> $ST
  [ "$ck" = $LAST ] && [ "$(grep -a -c Traceback $L)" = 0 ] || stop "did not finish cleanly (last ckpt $ck)"
  qk TCHk15 $T $LAST GRAM_MIRROR_AVG=1; exit 0; }

[ "${1:-}" = run ] || { echo "SRCS=$SRCS cnt0=$(cnt 0) cnt1=$(cnt 1) markers: $(ls $Q | tr '\n' ' ') prio_ok40=$(prio_ok 40 && echo y || echo n)"; exit 0; }
echo "S59_Q13_START priority queue: 10 K4, 20 K3, 30 D (after PAV); any GPU with <= 1 of ours $(date +%m-%d_%H:%M)" >> $ST
( armk 10 K4 0,0,0,0,1 ) &
sleep 2
( armk 20 K3 0,0,0,1,0 ) &
( armd ) &
wait
echo "S59_Q13_DONE $(date +%m-%d_%H:%M)" >> $ST
