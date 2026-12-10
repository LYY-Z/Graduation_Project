#!/bin/bash
# 12-10 ~18:30 coordinator, S7.33 C3c (OUR ADAPTATION, not the paper): identical to C3 (gpu_q14.sh c3: demos tmp/gsl/gsl_S.pt,
# coef 0.5 constant, demo minibatch 64 every 4th PPO minibatch, max-advantage scaling, 1500 it from pphpshare model_9999, NORM_RESUME,
# same env, shared actor) except GRAM_GSL_FORM=logp: loss -= 0.5 * max_adv * mean(log pi(a_demo|s_demo)) (DAPG form), plus
# GRAM_GSL_GRADCHK=1 (actor gradient norms of the surrogate and of the demo term at updates 1 and 501). Priority 66 (after PAN 65,
# before RJM 70). Keys TCHu10 / TCHu15 (prefix GRAM_LEGSHARE=1). Status lines S67_*. Helpers copied from gpu_q14.sh unchanged
# except the status prefix and two extra smoke checks ([GSL] form logp line, [GSL-GRAD] update 1 line).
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
  echo "S67_QUEUED $K $2 $3 $(date +%m-%d_%H:%M)" >> $ST; wk; }
lgen() {   # lgen <tag> <env string> <args sed> <iterations> <hours> <load_run or -> <ckpt> <gpu>
  ( export $2; AR=$(sed "s/--max_iterations 10000/--max_iterations $4/; $3" tmp/pp_args.txt)
    if [ "$6" = - ]; then bash scripts/run_wfam.sh $8 $1 $5 $AR >> $ST; else bash scripts/run_wfam.sh $8 $1 $5 $AR --load_run $6 --checkpoint $7 >> $ST; fi ); }

collect() {   # collect <prio> <name> <load_run> <ckpt> <env string> <steps> <out>; returns 1 on failure
  local P=$1 N=$2 T=go2w_gslc$2; local L=runs/_console/$T.log
  [ -s $7 ] && { echo "S67_COLLECT_$N already there $7 $(date +%m-%d_%H:%M)" >> $ST; return 0; }
  take $P $T lgen $T "$5 GRAM_GSL_COLLECT=$7 GRAM_GSL_COLLECT_STEPS=$6" "s/--num_envs 4096/--num_envs 1024/" 400 2 $3 $4
  echo "$(date -Is) started $T (§7.33 C3 demo collection $N, $3/$4, GPU$GG, no update)" >> $PL
  while alive $T; do sleep 20; done; sleep 10
  echo "S67_COLLECT_$N $T gpu$GG tb $(grep -a -c Traceback $L) | $(grep -a '\[GSL-COLLECT\] it ' $L | tail -1 | cut -c1-260) | $(ls -la $7 2>/dev/null | awk '{print $5}') bytes $(date +%m-%d_%H:%M)" >> $ST
  rm -rf $RUNS/*_$T $I/cache/kit/$T; echo "$(date -Is) deleted $T run dir" >> $PL
  [ -s $7 ] && [ "$(grep -a -c Traceback $L)" = 0 ]; }
build() { ( cd code/gram_wfam && $PY -u $SC/gsl_build.py "$@" ) >> runs/_console/gsl_build.log 2>&1; local r=$?
  echo "S67_BUILD $(grep '^\[GSL-BUILD\]' runs/_console/gsl_build.log | tail -1 | cut -c1-400) exit $r $(date +%m-%d_%H:%M)" >> $ST; return $r; }

gslrun() {   # gslrun <prio> <name> <tag> <load_run> <env string> <base checks: mavg|ls> <eval prefix> <key10> <key15>; 0 ok, 2 non-finite, 1 fail
  local P=$1 N=$2 T=$3 SM=${3/_s1/_smoke} E="$5"; local SL=runs/_console/$SM.log L=runs/_console/$T.log
  take $P $SM lgen $SM "$E" "" 20 1 $4 model_9999.pt; echo "$(date -Is) started $SM (§7.33 $N smoke, 20 it, GPU$GG)" >> $PL
  smoke_end $SM 10018
  local tb=$(grep -a -c Traceback $SL) last=$(grep -a "Learning iteration" $SL | tail -1 | grep -o "[0-9]*/" | tr -d /)
  local nr=$(grep -a -c "\[NORM-RESUME\] GRAM_NORM_RESUME_COUNT=1" $SL) ld=$(grep -a "Loading model checkpoint" $SL | head -1 | grep -o "[^/]*/model_9999.pt")
  local g0=$(grep -a "\[GSL\] GRAM_GSL=" $SL | head -1 | cut -c1-300) g1=$(grep -a "\[GSL\] first demo minibatch" $SL | head -1 | cut -c1-260)
  local g2=$(grep -a "\[GSL\] it 10000" $SL | head -1 | cut -c1-300) up=$(grep -a "\[UPW\] GRAM_TEACH_UPW" $SL | head -1 | cut -c1-200)
  local fm=$(grep -a -c "\[GSL\] form logp" $SL) gg=$(grep -a "\[GSL-GRAD\] update 1:" $SL | head -1 | cut -c1-330)
  local hp=$(grep -a -c "\[HEADPEN\]" $SL) ls1=$(grep -a -c "\[LS\] GRAM_LEGSHARE=1" $SL) mv=$(grep -a -c "\[MAVG\] GRAM_MIRROR_AVG=1" $SL) te=$(grep -a -c "\[TEACH\]" $SL)
  echo "S67_SMOKE_$N $SM gpu$GG last_it $last tb $tb norm_resume $nr headpen $hp ls $ls1 mavg $mv teach $te | $g0 | $g1 | $g2 | $up | $ld | form_logp $fm | $gg $(date +%m-%d_%H:%M)" >> $ST
  rm -rf $RUNS/*_$SM $I/cache/kit/$SM; echo "$(date -Is) deleted $SM run dir" >> $PL
  local ok=1 s; for s in 8+12 9+13 4+8 5+9; do echo "$up" | grep -q "'$s'" || ok=0; done
  [ "$6" = ls ] && { [ "$ls1" != 0 ] && [ "$mv" = 0 ] || ok=0; }
  [ "$6" = mavg ] && { [ "$mv" != 0 ] && [ "$ls1" = 0 ] || ok=0; }
  if echo "$g2 $g1" | grep -q -E "non-finite terms [1-9]|nan|inf"; then echo "S67_NONFINITE $N smoke $(date +%m-%d_%H:%M)" >> $ST; return 2; fi
  [ "$fm" != 0 ] && [ -n "$gg" ] || ok=0
  [ "$tb" = 0 ] && [ "$last" = 10018 ] && [ "$nr" != 0 ] && [ "$hp" != 0 ] && [ "$te" = 0 ] && [ -n "$g0" ] && [ -n "$g1" ] && [ -n "$g2" ] && \
    [ "$ld" = "$4/model_9999.pt" ] && [ $ok = 1 ] || { echo "S67_STOPPED $N: smoke failed $(date +%m-%d_%H:%M)" >> $ST; echo "$(date -Is) gpu_q17 $N stopped: smoke failed" >> $PL; return 1; }
  take $P $T lgen $T "$E GRAM_SAVE_EVERY=500" "" $NIT 10 $4 model_9999.pt; local G=$GG; touch $Q/${P}_$N.started
  echo "$(date -Is) started $T (§7.33 $N, $E, from $4 model_9999, $NIT it, GPU$G)" >> $PL; echo "S67_TRAIN_START $T gpu$G $(date +%m-%d_%H:%M)" >> $ST
  sleep 150; [ "$(cnt $G)" -ge 3 ] && { sigint $T "GPU$G had 3 of our trainings"; echo "S67_STOPPED $N: 3 trainings on GPU$G $(date +%m-%d_%H:%M)" >> $ST; return 1; }
  sleep 50; local d=$(ls -d $RUNS/*_$T | tail -1)
  until [ -f $d/model_11000.pt ] || ! alive $T; do sleep 120; done
  [ -f $d/model_11000.pt ] && { sleep 60; qk $8 $T model_11000.pt "$7"; }
  while alive $T; do sleep 120; done; sleep 30
  local ck=$(ls $d | grep "^model_[0-9]*.pt$" | sort -t_ -k2 -n | tail -1) nf=$(grep -a "\[GSL\] it " $L | grep -c -E "non-finite terms [1-9]")
  echo "S67_GRADCHK $T | $(grep -a '\[GSL-GRAD\]' $L | cut -c1-330 | tr '
' '|') $(date +%m-%d_%H:%M)" >> $ST
  echo "S67_TRAINED $T $ck tb=$(grep -a -c Traceback $L) nonfinite_lines $nf | $(grep -a '\[GSL\] it ' $L | tail -1 | cut -c1-260) $(date +%m-%d_%H:%M)" >> $ST
  [ "$nf" != 0 ] && { echo "S67_NONFINITE $N run $(date +%m-%d_%H:%M)" >> $ST; return 2; }
  [ "$ck" = $LAST ] && [ "$(grep -a -c Traceback $L)" = 0 ] || { echo "S67_STOPPED $N: did not finish cleanly (last ckpt $ck) $(date +%m-%d_%H:%M)" >> $ST; return 1; }
  qk $9 $T $LAST "$7"; return 0; }

EG="GRAM_FAULT_FAMILY=1 GRAM_FF_MODE=kdead GRAM_HEAD_PEN=1 GRAM_TEACH_UPW=0.10 GRAM_TEACH_SETS=8+12;4+8 GRAM_NORM_RESUME_COUNT=1 GRAM_GSL_COEF=0.5 GRAM_GSL_BS=64 GRAM_GSL_FREQ=4"
[ "${1:-}" = run ] || { echo "SRCS=$SRCS cnt0=$(cnt 0) cnt1=$(cnt 1) markers: $(ls $Q | tr '
' ' ') prio_ok66=$(prio_ok 66 && echo y || echo n) gsl_S $(ls -la $DG/gsl_S.pt | awk '{print $5}')"; exit 0; }
[ -s $DG/gsl_S.pt ] || { echo "S67_C3c_END no gsl_S.pt $(date +%m-%d_%H:%M)" >> $ST; exit 1; }
touch $Q/66_C3c.wait
echo "S67_Q17_START 66 C3c GSL log-likelihood form (our adaptation) $(date +%m-%d_%H:%M)" >> $ST
gslrun 66 C3c go2w_gslU_s1 $SRCS "$EG GRAM_LEGSHARE=1 GRAM_GSL=$DG/gsl_S.pt GRAM_GSL_FORM=logp GRAM_GSL_GRADCHK=1" ls GRAM_LEGSHARE=1 TCHu10 TCHu15; r=$?
touch $Q/66_C3c.started
echo "S67_C3c_END exit $r (0 ok, 1 failed, 2 non-finite) $(date +%m-%d_%H:%M)" >> $ST
echo "$(date -Is) gpu_q17 C3c end exit $r" >> $PL
