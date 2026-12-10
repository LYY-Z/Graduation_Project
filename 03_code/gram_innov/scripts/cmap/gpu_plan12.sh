#!/bin/bash
# 12-10 15:15 coordinator (§7.34): class-level specialists. Recipe = bFL / aFL specialist recipe (shared actor, head penalty,
# pp_args, from pphpshare model_9999, 1500 it, save every 500, GRAM_NORM_RESUME_COUNT=1) but the fault draw is the generalist's
# kdead sampler restricted to one class with EXISTING switches only:
#   K4: GRAM_FF_MODE=kdead GRAM_FF_KP=0,0,0,0,1 GRAM_FF_WHOLELEG=0  (every episode: 4 dead, uniform over all C(16,4) sets)
#   K3: GRAM_FF_MODE=kdead GRAM_FF_KP=0,0,0,1,0 GRAM_FF_WHOLELEG=0  (every episode: 3 dead, uniform over all C(16,3) sets)
# Onset = the generalist's training setting (GRAM_FF_ONSET0 unset -> 0.5 at step 0, else uniform in [1, 750] steps); before onset healthy.
# Slots: never displace C1 / C2 / D. GPU0 only after C2 (go2w_mid64hpmlo_s1) has started training (or C2 stopped), GPU0 lock
# tmp/g0_launch.lock shared with gpu0_plan11; GPU1 only after D (go2w_tchK_s1) has started training (or D stopped), lock
# tmp/g1_launch.lock. Launch only if that GPU has <= 1 of our trainings; guard 150 s later: >= 3 -> SIGINT the new run.
# Smoke 20 it each (it 10018, tb 0, [NORM-RESUME], [LS], [HEADPEN], "[FF] mode kdead" line with the one-hot KP and whole leg 0.0,
# loads pphpshare model_9999). Evals: standard B2 job (copy of the B2_PHS100 line, GRAM_LEGSHARE=1): SPK<k>_10 (model_11000),
# SPK<k>_15 (model_11498).
I=/data3/robotic_dog/lyy_ws/gram_innov; RUNS=$I/runs/unitree_go2w_custom; SC=$I/scripts/cmap; ST=$I/logs_console/sp_status.log; J=$SC/ca_jobs_ppshare.txt
PL=logs_console/PAUSED_FOR_USER.txt; NIT=1500; LAST=model_11498.pt
cd $I
SRC=$(ls $RUNS | grep "_go2w_pphpshare_s1$" | tail -1)
alive() { ps -u robotic_dog -o args= | grep -v grep | grep -q -- "--run_name $1 "; }
wk() { ps -u robotic_dog -o args= | grep -v grep | grep -q "ca_worker.sh 1 pshw1 " || \
         setsid nohup bash $SC/ca_worker.sh 1 pshw1 $J > /dev/null 2>&1 < /dev/null & }
ours_gpu() { nvidia-smi --query-compute-apps=pid --format=csv,noheader -i $1 | while read -r p; do
      tr '\0' ' ' < /proc/$p/cmdline 2>/dev/null | grep -E -q "lyy_ws.*(source.train|train_moe_ft)" && echo x; done | wc -l; }
ours_ps() { local n=0; for p in $(ps -u robotic_dog -o pid=,args= | grep -v grep | grep -E "python -u -m source.train --run_name" | grep -v "timeout" | awk '{print $1}'); do
    tr '\0' '\n' < /proc/$p/environ 2>/dev/null | grep -q "^CUDA_VISIBLE_DEVICES=$1$" && n=$((n+1)); done; echo $n; }
cnt() { local a=$(ours_ps $1) b=$(ours_gpu $1); echo $(( a > b ? a : b )); }
elig() {   # elig <gpu>: may this plan use the GPU at all yet
  if [ $1 = 0 ]; then grep -q "S56_TRAIN_START go2w_mid64hpmlo_s1\|S56_STOPPED C2" $ST
  else grep -q "S57_TRAIN_START go2w_tchK_s1\|S57_STOPPED" $ST; fi; }
add() { grep -q "^${1%%|*}|" $J || echo "$1" >> $J; }
qb() {   # qb <key> <tag> <ckpt>: register model + standard B2 job (same groups / onset / seed as B2_PHS100)
  grep -q "^$1|" $SC/cm_models.txt || echo "$1|$2|contextual_rl|full|$3" >> $SC/cm_models.txt
  add "$(grep "^B2_PHS100|" $J | head -1 | sed "s/^B2_PHS100|ca|PHS100|/B2_$1|ca|$1|/")"; wk; }
launch() {   # launch <gpu> <tag> <kp> <iterations>
  ( export GRAM_FAULT_FAMILY=1 GRAM_FF_MODE=kdead GRAM_FF_KP="$3" GRAM_FF_WHOLELEG=0 GRAM_HEAD_PEN=1 GRAM_LEGSHARE=1 GRAM_SAVE_EVERY=500 GRAM_NORM_RESUME_COUNT=1
    AR=$(sed "s/--max_iterations 10000/--max_iterations $4/" tmp/pp_args.txt)
    bash scripts/run_wfam.sh $1 $2 8 $AR --load_run $SRC --checkpoint model_9999.pt >> $ST ); }
take() {   # take <tag> <kp> <iterations>; sets global GG = the GPU used
  local T=$1
  while true; do
    for g in 0 1; do
      elig $g || continue
      local LK=$I/tmp/g${g}_launch.lock
      if mkdir $LK 2> /dev/null; then
        if [ "$(cnt $g)" -le 1 ]; then
          launch $g "$@"; local t0=$(date +%s); until alive $T || [ $(( $(date +%s) - t0 )) -gt 120 ]; do sleep 5; done; sleep 10; rmdir $LK
          GG=$g; return 0; fi
        rmdir $LK; fi
    done
    sleep 30; done; }
sigint() { for p in $(ps -u robotic_dog -o pid=,args= | grep -v grep | grep -- "source.train --run_name $1 " | grep -v timeout | awk '{print $1}'); do
    kill -INT $p && echo "$(date -Is) SIGINT $1 python pid $p ($2; cmdline+owner checked by ps -u)" >> $PL; done; }
arm() {   # arm <K4|K3> <kp>
  local k=$1 kp=$2 T=go2w_spk${1:1}_s1 SM=go2w_spk${1:1}_smoke; local SL=runs/_console/$SM.log L=runs/_console/$T.log
  local kl="[$(echo $kp | sed 's/\([0-9]\)/\1.0/g; s/,/, /g')]"
  astop() { echo "S58_STOPPED $k ($T): $1 $(date +%m-%d_%H:%M)" >> $ST; echo "$(date -Is) gpu_plan12 $k stopped: $1 (no retry)" >> $PL; exit 1; }
  take $SM $kp 20; echo "$(date -Is) started $SM (§7.34 smoke, 20 it, GPU$GG, KP $kp, from $SRC model_9999)" >> $PL
  local t0=$(date +%s)
  until grep -a -q "Learning iteration 10018/" $SL || ! alive $SM || [ $(( $(date +%s) - t0 )) -gt 900 ]; do sleep 10; done; sleep 20
  alive $SM && { sigint $SM "smoke done"; sleep 40; }
  local tb=$(grep -a -c Traceback $SL) last=$(grep -a "Learning iteration" $SL | tail -1 | grep -o "[0-9]*/" | tr -d /)
  local nr=$(grep -a -c "\[NORM-RESUME\] GRAM_NORM_RESUME_COUNT=1" $SL) ld=$(grep -a "Loading model checkpoint" $SL | head -1 | grep -o "[^/]*/model_9999.pt")
  local ff=$(grep -a "\[FF\] mode kdead" $SL | head -1 | cut -c1-120) on=$(grep -a "onset0=" $SL | head -1 | grep -o "onset0=[^ ]* onset_max=[^ ]*")
  local hp=$(grep -a -c "\[HEADPEN\]" $SL) ls1=$(grep -a -c "\[LS\] GRAM_LEGSHARE=1" $SL)
  echo "S58_SMOKE_$k $SM gpu$GG last_it $last tb $tb norm_resume $nr headpen $hp ls $ls1 | $ff | $on | $ld $(date +%m-%d_%H:%M)" >> $ST
  rm -rf $RUNS/*_$SM $I/cache/kit/$SM; echo "$(date -Is) deleted $SM run dir" >> $PL
  [ "$tb" = 0 ] && [ "$last" = 10018 ] && [ "$nr" != 0 ] && [ "$hp" != 0 ] && [ "$ls1" != 0 ] && [ "$ld" = "$SRC/model_9999.pt" ] && \
    echo "$ff" | grep -q -F "$kl whole leg 0.0" && [ "$on" = "onset0=0.5 onset_max=750" ] || astop "smoke failed"
  take $T $kp $NIT; local G=$GG
  echo "$(date -Is) started $T (§7.34 class specialist $k, KP $kp, from $SRC model_9999, $NIT it, GPU$G)" >> $PL; echo "S58_TRAIN_START $T gpu$G $(date +%m-%d_%H:%M)" >> $ST
  sleep 150
  [ "$(cnt $G)" -ge 3 ] && { sigint $T "GPU$G had 3 of our trainings"; astop "3 trainings on GPU$G"; }
  sleep 50; local d=$(ls -d $RUNS/*_$T | tail -1)
  grep -a -q Traceback $L && { sleep 30; alive $T || astop "$T traceback at start"; }
  until [ -f $d/model_11000.pt ] || ! alive $T; do sleep 120; done
  [ -f $d/model_11000.pt ] && { sleep 60; qb SP${k}_10 $T model_11000.pt; echo "S58_QUEUED SP${k}_10 $T model_11000.pt $(date +%m-%d_%H:%M)" >> $ST; }
  while alive $T; do sleep 120; done; sleep 30
  local ck=$(ls $d | grep "^model_[0-9]*.pt$" | sort -t_ -k2 -n | tail -1)
  echo "S58_TRAINED $T $ck tb=$(grep -a -c Traceback $L) | $(grep -a 'Mean episode length' $L | tail -1 | tr -s ' ') $(date +%m-%d_%H:%M)" >> $ST
  [ "$ck" = $LAST ] && [ "$(grep -a -c Traceback $L)" = 0 ] || astop "$T did not finish cleanly (last ckpt $ck)"
  qb SP${k}_15 $T $LAST; echo "S58_QUEUED SP${k}_15 $T $LAST $(date +%m-%d_%H:%M)" >> $ST; exit 0; }
[ "${1:-}" = run ] || { echo "SRC=$SRC cnt0=$(cnt 0) cnt1=$(cnt 1) elig0=$(elig 0 && echo y || echo n) elig1=$(elig 1 && echo y || echo n) B2line=$(grep -c '^B2_PHS100|' $J)"; exit 0; }
echo "S58_PLAN12_START §7.34 class specialists K4 (KP 0,0,0,0,1) and K3 (KP 0,0,0,1,0), first free slots after C2 / D start $(date +%m-%d_%H:%M)" >> $ST
( arm K4 0,0,0,0,1 ) &
sleep 45
( arm K3 0,0,0,1,0 ) &
wait
echo "S58_PLAN12_DONE $(date +%m-%d_%H:%M)" >> $ST
