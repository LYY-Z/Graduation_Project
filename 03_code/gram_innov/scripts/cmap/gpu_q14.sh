#!/bin/bash
# 12-10 16:00 coordinator / user: literature baselines queued after gpu_q13.sh's K4 / K3 / D, same priority markers (tmp/q13):
#   40 C3  GSL as published, shared base: offline demos (successful episodes only) by bFL on 8+12 and aFL on 4+8 (their own
#          training env: sets, onset 0; + left-right mirror copies via M -> 9+13 / 5+9) and by the generalist pphpshare model_9999 on
#          its own training env with the teacher sets excluded; merge = PPO from pphpshare model_9999, env as g (kdead, head pen,
#          shared actor, UPW 0.10 on 8+12;4+8 + mirrors, NORM_RESUME), GRAM_GSL demo term (coef 0.5, bs 64, every 4th minibatch),
#          1500 it, save 500; evals qk TCHs10 / TCHs15 (prefix GRAM_LEGSHARE=1). If the smoke or the run shows non-finite GSL terms:
#          record it, then the std-floor variant GRAM_GSL_MINSTD=0.5 (TCHsm10 / TCHsm15).
#   50 C1b Parkour as published (as C1) with the mirror-averaged plain student (GRAM_MIRROR_AVG=1, no GRAM_LEGSHARE), experts
#          unchanged (tmp/teach2 + anchor pphpshare model_9999), std from pphpavg model_9999; qk TCHq05 / TCHq15 (GRAM_MIRROR_AVG=1).
#   60 C3b GSL as published on the mirror-averaged plain base pphpavg model_9999 (GRAM_MIRROR_AVG=1); specialist demos = C3's;
#          generalist demos from pphpavg itself; qk TCHt10 / TCHt15 (GRAM_MIRROR_AVG=1).
# Demo collection = a train.py run with GRAM_GSL_COLLECT (1024 envs, no update, stops at the target; counts as one of our runs).
I=/data3/robotic_dog/lyy_ws/gram_innov; RUNS=$I/runs/unitree_go2w_custom; SC=$I/scripts/cmap; ST=$I/logs_console/sp_status.log; J=$SC/ca_jobs_ppshare.txt
PL=logs_console/PAUSED_FOR_USER.txt; NIT=1500; LAST=model_11498.pt; Q=$I/tmp/q13; DG=$I/tmp/gsl; PY=/data3/robotic_dog/lyy_ws/gram_compatibility/envs/lyy_gram_smoke_py311/bin/python
cd $I; mkdir -p $Q $DG
SRCS=$(ls $RUNS | grep "_go2w_pphpshare_s1$" | tail -1); GEN=$RUNS/$SRCS/model_9999.pt
RB=$(dirname $(grep "^8+12|" tmp/teach2/teachers.txt | cut -d'|' -f2)); RA=$(dirname $(grep "^4+8|" tmp/teach2/teachers.txt | cut -d'|' -f2))
EXC="8+12;9+13;4+8;5+9"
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
smoke_end() {   # smoke_end <tag> <last it>
  local SM=$1 SL=runs/_console/$1.log t0=$(date +%s)
  until grep -a -q "Learning iteration $2/" $SL || ! alive $SM || [ $(( $(date +%s) - t0 )) -gt 900 ]; do sleep 10; done; sleep 20
  alive $SM && { sigint $SM "smoke done"; sleep 40; }; }
qk() {   # = teach_run.sh qk <key> <tag> <ckpt> <prefix>
  local K=$1 PF="$4 "
  grep -q "^$K|" $SC/cm_models.txt || echo "$K|$2|contextual_rl|full|$3" >> $SC/cm_models.txt
  add "${K}_D720b|ca|$K|4096|${PF}W_DMASK=grp:8+12;9+13;10+14;11+15 W_ONSET=250 W_MASK_SEED=11||full"
  add "${K}_D720a|ca|$K|4096|${PF}W_DMASK=grp:4+8;5+9;6+10;7+11 W_ONSET=250 W_MASK_SEED=11||full"
  add "${K}_D720bTB|ca|$K|4096|${PF}W_DMASK=grp:8+12;9+13;10+14;11+15 W_ONSET=250 W_MASK_SEED=11 W_TERMBASE=1||full"
  add "${K}_D720aTB|ca|$K|4096|${PF}W_DMASK=grp:4+8;5+9;6+10;7+11 W_ONSET=250 W_MASK_SEED=11 W_TERMBASE=1||full"
  for s in B2 S3; do l=$(grep -h "^${s}_PP|" $SC/*.txt | head -1)
    add "$(echo "$l" | awk -F'|' -v id="${K}_$s" -v m="$K" -v pf="$PF" 'BEGIN{OFS="|"} {$1=id; $3=m; $5=pf $5; print}')"; done
  echo "S60_QUEUED $K $2 $3 $(date +%m-%d_%H:%M)" >> $ST; wk; }
lgen() {   # lgen <tag> <env string> <args sed> <iterations> <hours> <load_run or -> <ckpt> <gpu>
  ( export $2; AR=$(sed "s/--max_iterations 10000/--max_iterations $4/; $3" tmp/pp_args.txt)
    if [ "$6" = - ]; then bash scripts/run_wfam.sh $8 $1 $5 $AR >> $ST; else bash scripts/run_wfam.sh $8 $1 $5 $AR --load_run $6 --checkpoint $7 >> $ST; fi ); }

collect() {   # collect <prio> <name> <load_run> <ckpt> <env string> <steps> <out>; returns 1 on failure
  local P=$1 N=$2 T=go2w_gslc$2; local L=runs/_console/$T.log
  [ -s $7 ] && { echo "S60_COLLECT_$N already there $7 $(date +%m-%d_%H:%M)" >> $ST; return 0; }
  take $P $T lgen $T "$5 GRAM_GSL_COLLECT=$7 GRAM_GSL_COLLECT_STEPS=$6" "s/--num_envs 4096/--num_envs 1024/" 400 2 $3 $4
  echo "$(date -Is) started $T (§7.33 C3 demo collection $N, $3/$4, GPU$GG, no update)" >> $PL
  while alive $T; do sleep 20; done; sleep 10
  echo "S60_COLLECT_$N $T gpu$GG tb $(grep -a -c Traceback $L) | $(grep -a '\[GSL-COLLECT\] it ' $L | tail -1 | cut -c1-260) | $(ls -la $7 2>/dev/null | awk '{print $5}') bytes $(date +%m-%d_%H:%M)" >> $ST
  rm -rf $RUNS/*_$T $I/cache/kit/$T; echo "$(date -Is) deleted $T run dir" >> $PL
  [ -s $7 ] && [ "$(grep -a -c Traceback $L)" = 0 ]; }
build() { ( cd code/gram_wfam && $PY -u $SC/gsl_build.py "$@" ) >> runs/_console/gsl_build.log 2>&1; local r=$?
  echo "S60_BUILD $(grep '^\[GSL-BUILD\]' runs/_console/gsl_build.log | tail -1 | cut -c1-400) exit $r $(date +%m-%d_%H:%M)" >> $ST; return $r; }

gslrun() {   # gslrun <prio> <name> <tag> <load_run> <env string> <base checks: mavg|ls> <eval prefix> <key10> <key15>; 0 ok, 2 non-finite, 1 fail
  local P=$1 N=$2 T=$3 SM=${3/_s1/_smoke} E="$5"; local SL=runs/_console/$SM.log L=runs/_console/$T.log
  take $P $SM lgen $SM "$E" "" 20 1 $4 model_9999.pt; echo "$(date -Is) started $SM (§7.33 $N smoke, 20 it, GPU$GG)" >> $PL
  smoke_end $SM 10018
  local tb=$(grep -a -c Traceback $SL) last=$(grep -a "Learning iteration" $SL | tail -1 | grep -o "[0-9]*/" | tr -d /)
  local nr=$(grep -a -c "\[NORM-RESUME\] GRAM_NORM_RESUME_COUNT=1" $SL) ld=$(grep -a "Loading model checkpoint" $SL | head -1 | grep -o "[^/]*/model_9999.pt")
  local g0=$(grep -a "\[GSL\] GRAM_GSL=" $SL | head -1 | cut -c1-300) g1=$(grep -a "\[GSL\] first demo minibatch" $SL | head -1 | cut -c1-260)
  local g2=$(grep -a "\[GSL\] it 10000" $SL | head -1 | cut -c1-300) up=$(grep -a "\[UPW\] GRAM_TEACH_UPW" $SL | head -1 | cut -c1-200)
  local hp=$(grep -a -c "\[HEADPEN\]" $SL) ls1=$(grep -a -c "\[LS\] GRAM_LEGSHARE=1" $SL) mv=$(grep -a -c "\[MAVG\] GRAM_MIRROR_AVG=1" $SL) te=$(grep -a -c "\[TEACH\]" $SL)
  echo "S60_SMOKE_$N $SM gpu$GG last_it $last tb $tb norm_resume $nr headpen $hp ls $ls1 mavg $mv teach $te | $g0 | $g1 | $g2 | $up | $ld $(date +%m-%d_%H:%M)" >> $ST
  rm -rf $RUNS/*_$SM $I/cache/kit/$SM; echo "$(date -Is) deleted $SM run dir" >> $PL
  local ok=1 s; for s in 8+12 9+13 4+8 5+9; do echo "$up" | grep -q "'$s'" || ok=0; done
  [ "$6" = ls ] && { [ "$ls1" != 0 ] && [ "$mv" = 0 ] || ok=0; }
  [ "$6" = mavg ] && { [ "$mv" != 0 ] && [ "$ls1" = 0 ] || ok=0; }
  if echo "$g2 $g1" | grep -q -E "non-finite terms [1-9]|nan|inf"; then echo "S60_NONFINITE $N smoke $(date +%m-%d_%H:%M)" >> $ST; return 2; fi
  [ "$tb" = 0 ] && [ "$last" = 10018 ] && [ "$nr" != 0 ] && [ "$hp" != 0 ] && [ "$te" = 0 ] && [ -n "$g0" ] && [ -n "$g1" ] && [ -n "$g2" ] && \
    [ "$ld" = "$4/model_9999.pt" ] && [ $ok = 1 ] || { echo "S60_STOPPED $N: smoke failed $(date +%m-%d_%H:%M)" >> $ST; echo "$(date -Is) gpu_q14 $N stopped: smoke failed" >> $PL; return 1; }
  take $P $T lgen $T "$E GRAM_SAVE_EVERY=500" "" $NIT 10 $4 model_9999.pt; local G=$GG; touch $Q/${P}_$N.started
  echo "$(date -Is) started $T (§7.33 $N, $E, from $4 model_9999, $NIT it, GPU$G)" >> $PL; echo "S60_TRAIN_START $T gpu$G $(date +%m-%d_%H:%M)" >> $ST
  sleep 150; [ "$(cnt $G)" -ge 3 ] && { sigint $T "GPU$G had 3 of our trainings"; echo "S60_STOPPED $N: 3 trainings on GPU$G $(date +%m-%d_%H:%M)" >> $ST; return 1; }
  sleep 50; local d=$(ls -d $RUNS/*_$T | tail -1)
  until [ -f $d/model_11000.pt ] || ! alive $T; do sleep 120; done
  [ -f $d/model_11000.pt ] && { sleep 60; qk $8 $T model_11000.pt "$7"; }
  while alive $T; do sleep 120; done; sleep 30
  local ck=$(ls $d | grep "^model_[0-9]*.pt$" | sort -t_ -k2 -n | tail -1) nf=$(grep -a "\[GSL\] it " $L | grep -c -E "non-finite terms [1-9]")
  echo "S60_TRAINED $T $ck tb=$(grep -a -c Traceback $L) nonfinite_lines $nf | $(grep -a '\[GSL\] it ' $L | tail -1 | cut -c1-260) $(date +%m-%d_%H:%M)" >> $ST
  [ "$nf" != 0 ] && { echo "S60_NONFINITE $N run $(date +%m-%d_%H:%M)" >> $ST; return 2; }
  [ "$ck" = $LAST ] && [ "$(grep -a -c Traceback $L)" = 0 ] || { echo "S60_STOPPED $N: did not finish cleanly (last ckpt $ck) $(date +%m-%d_%H:%M)" >> $ST; return 1; }
  qk $9 $T $LAST "$7"; return 0; }

EG="GRAM_FAULT_FAMILY=1 GRAM_FF_MODE=kdead GRAM_HEAD_PEN=1 GRAM_TEACH_UPW=0.10 GRAM_TEACH_SETS=8+12;4+8 GRAM_NORM_RESUME_COUNT=1 GRAM_GSL_COEF=0.5 GRAM_GSL_BS=64 GRAM_GSL_FREQ=4"
c3() {
  local P=40; touch $Q/40_C3.wait
  fin() { touch $Q/40_C3.started; echo "$(date -Is) gpu_q14 C3: $1" >> $PL; echo "S60_C3_END $1 $(date +%m-%d_%H:%M)" >> $ST; exit 0; }
  collect 40 bFL $(basename $RB) model_11498.pt "GRAM_FAULT_FAMILY=1 GRAM_FF_MODE=sets GRAM_FF_SETS=8+12 GRAM_FF_ONSET0=1 GRAM_HEAD_PEN=1 GRAM_LEGSHARE=1" 100000 $DG/demo_bFL.pt || fin "collect bFL failed"
  collect 40 aFL $(basename $RA) model_11498.pt "GRAM_FAULT_FAMILY=1 GRAM_FF_MODE=sets GRAM_FF_SETS=4+8 GRAM_FF_ONSET0=1 GRAM_HEAD_PEN=1 GRAM_LEGSHARE=1" 100000 $DG/demo_aFL.pt || fin "collect aFL failed"
  collect 40 genS $SRCS model_9999.pt "GRAM_FAULT_FAMILY=1 GRAM_FF_MODE=kdead GRAM_HEAD_PEN=1 GRAM_LEGSHARE=1 GRAM_GSL_EXCLUDE=$EXC" 400000 $DG/demo_genS.pt || fin "collect generalist failed"
  build $DG/gsl_S.pt $DG/demo_bFL.pt $DG/demo_aFL.pt $DG/demo_genS.pt || fin "build failed"
  gslrun 40 C3 go2w_gslS_s1 $SRCS "$EG GRAM_LEGSHARE=1 GRAM_GSL=$DG/gsl_S.pt" ls GRAM_LEGSHARE=1 TCHs10 TCHs15; local r=$?
  [ $r = 0 ] && fin "done"
  [ $r = 1 ] && fin "failed"
  gslrun 40 C3m go2w_gslSm_s1 $SRCS "$EG GRAM_LEGSHARE=1 GRAM_GSL=$DG/gsl_S.pt GRAM_GSL_MINSTD=0.5" ls GRAM_LEGSHARE=1 TCHsm10 TCHsm15
  fin "as-published run non-finite; std-floor variant exit $?"; }
c1b() {
  local P=50 T=go2w_pkQ_s1 SM=go2w_pkQ_smoke; local SL=runs/_console/$SM.log L=runs/_console/$T.log M=$Q/50_C1b
  stop1() { echo "S60_STOPPED C1b: $1 $(date +%m-%d_%H:%M)" >> $ST; echo "$(date -Is) gpu_q14 C1b stopped: $1 (no retry)" >> $PL; touch $M.started; exit 1; }
  until grep -q "S53_PAV_TRAINED" $ST; do sleep 60; done
  local SA=$(ls $RUNS | grep "_go2w_pphpavg_s1$" | tail -1); [ -f $RUNS/$SA/model_9999.pt ] || stop1 "no pphpavg model_9999"
  local EC="GRAM_FAULT_FAMILY=1 GRAM_FF_MODE=kdead GRAM_HEAD_PEN=1 GRAM_MIRROR_AVG=1 GRAM_TEACH=$I/tmp/teach2 GRAM_TEACH_SETS=8+12;4+8 GRAM_TEACH_UPW=0.10 GRAM_TEACH_BETA=1.0 GRAM_TEACH_ANCHOR=$GEN GRAM_DISTILL_STD_FROM=$RUNS/$SA/model_9999.pt"
  touch $M.wait
  take $P $SM lgen $SM "$EC GRAM_DISTILL_ITS=6 GRAM_DISTILL_WARM_ITS=6" "" 20 1 - -; echo "$(date -Is) started $SM (§7.33 C1b smoke, GPU$GG)" >> $PL
  smoke_end $SM 19
  local tb=$(grep -a -c Traceback $SL) last=$(grep -a "Learning iteration" $SL | tail -1 | grep -o "[0-9]*/" | tr -d /)
  local bad=$(grep -a "Mean reward:" $SL | awk '{v=$NF} v=="nan" || v=="inf" || v=="-inf" {n++} END {print n+0}')
  local ph=$(grep -a "\[DISTILL\] it .*(k [0-9]*): phase" $SL | sed 's/.*(k \([0-9]*\)): phase \([a-z]*\); actor \/ context-encoder \/ critic parameter sums \([^;]*\);.*/k\1 \2 \3/' | tr '\n' '|')
  local fm=$(grep -a "\[DISTILL\] first minibatch" $SL | head -1 | cut -c1-200) nt=$(grep -a -c "\[TEACH\]   teacher" $SL) sd=$(grep -a "\[DISTILL\] GRAM_DISTILL_ITS" $SL | grep -o "GRAM_DISTILL_STD_FROM = [^;]*\]" | head -1)
  local up=$(grep -a "\[UPW\] GRAM_TEACH_UPW" $SL | head -1 | cut -c1-200) ls1=$(grep -a -c "\[LS\] GRAM_LEGSHARE=1" $SL) hp=$(grep -a -c "\[HEADPEN\]" $SL) mv=$(grep -a -c "\[MAVG\] GRAM_MIRROR_AVG=1" $SL)
  echo "S60_SMOKE_C1b $SM gpu$GG last_it $last tb $tb nonfinite $bad teachers+anchor $nt ls $ls1 mavg $mv headpen $hp | $fm | $ph | $sd | $up $(date +%m-%d_%H:%M)" >> $ST
  rm -rf $RUNS/*_$SM $I/cache/kit/$SM; echo "$(date -Is) deleted $SM run dir" >> $PL
  local a6=$(echo "$ph" | tr '|' '\n' | grep "^k6 warm" | awk '{print $3, $5}') a12=$(echo "$ph" | tr '|' '\n' | grep "^k12 rl" | awk '{print $3, $5}')
  local c6=$(echo "$ph" | tr '|' '\n' | grep "^k6 warm" | awk '{print $7}') c12=$(echo "$ph" | tr '|' '\n' | grep "^k12 rl" | awk '{print $7}')
  local ok=1 s; for s in 8+12 9+13 4+8 5+9; do echo "$up" | grep -q "'$s'" || ok=0; done
  [ "$tb" = 0 ] && [ "$last" = 19 ] && [ "$bad" = 0 ] && [ "$nt" = 3 ] && [ -n "$fm" ] && [ "$ls1" = 0 ] && [ "$mv" != 0 ] && [ "$hp" != 0 ] && [ $ok = 1 ] && \
    echo "$ph" | grep -q "k0 distill" && [ -n "$a6" ] && [ "$a6" = "$a12" ] && [ -n "$c6" ] && [ "$c6" != "$c12" ] || stop1 "smoke failed (a6 [$a6] a12 [$a12] c6 [$c6] c12 [$c12])"
  take $P $T lgen $T "$EC GRAM_DISTILL_ITS=500 GRAM_DISTILL_WARM_ITS=100 GRAM_SAVE_EVERY=500" "" 1500 10 - -; local G=$GG; touch $M.started
  echo "$(date -Is) started $T (§7.33 C1b Parkour as published, mirror-averaged plain student, from scratch, 1500 it, GPU$G)" >> $PL
  echo "S60_TRAIN_START $T gpu$G $(date +%m-%d_%H:%M)" >> $ST
  sleep 150; [ "$(cnt $G)" -ge 3 ] && { sigint $T "GPU$G had 3 of our trainings"; stop1 "3 trainings on GPU$G"; }
  sleep 50; local d=$(ls -d $RUNS/*_$T | tail -1)
  until [ -f $d/model_500.pt ] || ! alive $T; do sleep 120; done
  [ -f $d/model_500.pt ] && { sleep 60; qk TCHq05 $T model_500.pt GRAM_MIRROR_AVG=1; }
  while alive $T; do sleep 120; done; sleep 30
  local ck=$(ls $d | grep "^model_[0-9]*.pt$" | sort -t_ -k2 -n | tail -1)
  echo "S60_TRAINED $T $ck tb=$(grep -a -c Traceback $L) | $(grep -a '\[DISTILL\] it ' $L | tail -1 | cut -c1-160) $(date +%m-%d_%H:%M)" >> $ST
  [ "$ck" = model_1499.pt ] && [ "$(grep -a -c Traceback $L)" = 0 ] || stop1 "did not finish cleanly (last ckpt $ck)"
  qk TCHq15 $T model_1499.pt GRAM_MIRROR_AVG=1; exit 0; }
c3b() {
  local P=60; local M=$Q/60_C3b
  fin() { touch $M.started; echo "$(date -Is) gpu_q14 C3b: $1" >> $PL; echo "S60_C3b_END $1 $(date +%m-%d_%H:%M)" >> $ST; exit 0; }
  until grep -q "S53_PAV_TRAINED" $ST && [ -s $DG/demo_bFL.pt ] && [ -s $DG/demo_aFL.pt ]; do
    grep -q "S60_C3_END collect [ab]FL failed" $ST && fin "no specialist demos"; sleep 60; done
  local SA=$(ls $RUNS | grep "_go2w_pphpavg_s1$" | tail -1); [ -f $RUNS/$SA/model_9999.pt ] || fin "no pphpavg model_9999"
  touch $M.wait
  collect 60 genA $SA model_9999.pt "GRAM_FAULT_FAMILY=1 GRAM_FF_MODE=kdead GRAM_HEAD_PEN=1 GRAM_MIRROR_AVG=1 GRAM_GSL_EXCLUDE=$EXC" 400000 $DG/demo_genA.pt || fin "collect pphpavg failed"
  build $DG/gsl_A.pt $DG/demo_bFL.pt $DG/demo_aFL.pt $DG/demo_genA.pt || fin "build failed"
  gslrun 60 C3b go2w_gslA_s1 $SA "$EG GRAM_MIRROR_AVG=1 GRAM_GSL=$DG/gsl_A.pt" mavg GRAM_MIRROR_AVG=1 TCHt10 TCHt15; local r=$?
  [ $r = 0 ] && fin "done"
  [ $r = 1 ] && fin "failed"
  gslrun 60 C3bm go2w_gslAm_s1 $SA "$EG GRAM_MIRROR_AVG=1 GRAM_GSL=$DG/gsl_A.pt GRAM_GSL_MINSTD=0.5" mavg GRAM_MIRROR_AVG=1 TCHtm10 TCHtm15
  fin "as-published run non-finite; std-floor variant exit $?"; }

[ "${1:-}" = run ] || { echo "SRCS=$SRCS RB=$RB RA=$RA cnt0=$(cnt 0) cnt1=$(cnt 1) markers: $(ls $Q | tr '\n' ' ')"; exit 0; }
echo "S60_Q14_START 40 C3 GSL (shared), 50 C1b Parkour (mirror-avg plain), 60 C3b GSL (mirror-avg plain) $(date +%m-%d_%H:%M)" >> $ST
( c3 ) &
sleep 2
( c1b ) &
( c3b ) &
wait
echo "S60_Q14_DONE $(date +%m-%d_%H:%M)" >> $ST
