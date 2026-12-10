#!/bin/bash
# 12-10 ~19:15 coordinator, S7.40 causal test H: does the healthy-phase posture alone produce the onset survival? Continue pphpshare
# model_9999 for 1500 it with exactly g's env (kdead, head penalty, shared actor, UPW 0.10 on 8+12;4+8 + mirrors, NORM_RESUME); the
# ONLY guidance: on samples whose context shows no dead actuator, student mean pulled to the frozen TCHg15 (go2w_tchS2dec_s1
# model_11498) mean (16-dim squared error, as the teacher loss), beta 1 decaying linearly to 0 over 500 it (GRAM_TEACH_HEALTHY=1,
# empty teachers.txt in tmp/teach_h, GRAM_TEACH_ANCHOR=TCHg15). No specialist teacher, nothing after onset. Priority 67.
# Keys TCHv10 / TCHv15 (6 evals each, prefix GRAM_LEGSHARE=1) + trace jobs TR_bFL_TCHv15 / TR_aFL_TCHv15 (tr_jobs.txt). Status S68_*.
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
  echo "S68_QUEUED $K $2 $3 $(date +%m-%d_%H:%M)" >> $ST; wk; }
lgen() {   # lgen <tag> <env string> <args sed> <iterations> <hours> <load_run or -> <ckpt> <gpu>
  ( export $2; AR=$(sed "s/--max_iterations 10000/--max_iterations $4/; $3" tmp/pp_args.txt)
    if [ "$6" = - ]; then bash scripts/run_wfam.sh $8 $1 $5 $AR >> $ST; else bash scripts/run_wfam.sh $8 $1 $5 $AR --load_run $6 --checkpoint $7 >> $ST; fi ); }

collect() {   # collect <prio> <name> <load_run> <ckpt> <env string> <steps> <out>; returns 1 on failure
  local P=$1 N=$2 T=go2w_gslc$2; local L=runs/_console/$T.log
  [ -s $7 ] && { echo "S68_COLLECT_$N already there $7 $(date +%m-%d_%H:%M)" >> $ST; return 0; }
  take $P $T lgen $T "$5 GRAM_GSL_COLLECT=$7 GRAM_GSL_COLLECT_STEPS=$6" "s/--num_envs 4096/--num_envs 1024/" 400 2 $3 $4
  echo "$(date -Is) started $T (§7.33 C3 demo collection $N, $3/$4, GPU$GG, no update)" >> $PL
  while alive $T; do sleep 20; done; sleep 10
  echo "S68_COLLECT_$N $T gpu$GG tb $(grep -a -c Traceback $L) | $(grep -a '\[GSL-COLLECT\] it ' $L | tail -1 | cut -c1-260) | $(ls -la $7 2>/dev/null | awk '{print $5}') bytes $(date +%m-%d_%H:%M)" >> $ST
  rm -rf $RUNS/*_$T $I/cache/kit/$T; echo "$(date -Is) deleted $T run dir" >> $PL
  [ -s $7 ] && [ "$(grep -a -c Traceback $L)" = 0 ]; }
build() { ( cd code/gram_wfam && $PY -u $SC/gsl_build.py "$@" ) >> runs/_console/gsl_build.log 2>&1; local r=$?
  echo "S68_BUILD $(grep '^\[GSL-BUILD\]' runs/_console/gsl_build.log | tail -1 | cut -c1-400) exit $r $(date +%m-%d_%H:%M)" >> $ST; return $r; }


G15=$RUNS/$(ls $RUNS | grep "_go2w_tchS2dec_s1$" | tail -1)/model_11498.pt
mkdir -p tmp/teach_h; [ -f tmp/teach_h/teachers.txt ] || echo "# 12-10 S7.40: no specialist teacher (healthy-only anchor run)" > tmp/teach_h/teachers.txt
EH="GRAM_FAULT_FAMILY=1 GRAM_FF_MODE=kdead GRAM_HEAD_PEN=1 GRAM_LEGSHARE=1 GRAM_TEACH_UPW=0.10 GRAM_TEACH_SETS=8+12;4+8 GRAM_NORM_RESUME_COUNT=1 GRAM_TEACH=$I/tmp/teach_h GRAM_TEACH_HEALTHY=1 GRAM_TEACH_ANCHOR=$G15 GRAM_TEACH_ANCHOR_BETA=1.0 GRAM_TEACH_DECAY_ITS=500"
[ "${1:-}" = run ] || { echo "SRCS=$SRCS G15=$G15 $(ls -la $G15 | awk '{print $5}') cnt0=$(cnt 0) cnt1=$(cnt 1) markers: $(ls $Q | tr '
' ' ') prio_ok67=$(prio_ok 67 && echo y || echo n)"; exit 0; }
P=67; N=H; T=go2w_tchV_s1; SM=go2w_tchV_smoke; SL=runs/_console/$SM.log; L=runs/_console/$T.log; M=$Q/67_H
stop1() { echo "S68_STOPPED H: $1 $(date +%m-%d_%H:%M)" >> $ST; echo "$(date -Is) gpu_q18 H stopped: $1 (no retry)" >> $PL; touch $M.started; exit 1; }
[ -f $G15 ] || stop1 "no TCHg15 checkpoint"
touch $M.wait; echo "S68_Q18_START 67 H healthy-only anchor (S7.40) $(date +%m-%d_%H:%M)" >> $ST
take $P $SM lgen $SM "$EH" "" 20 1 $SRCS model_9999.pt; echo "$(date -Is) started $SM (S7.40 H smoke, 20 it, GPU$GG)" >> $PL
smoke_end $SM 10018
tb=$(grep -a -c Traceback $SL); last=$(grep -a "Learning iteration" $SL | tail -1 | grep -o "[0-9]*/" | tr -d /)
nr=$(grep -a -c "\[NORM-RESUME\] GRAM_NORM_RESUME_COUNT=1" $SL); ld=$(grep -a "Loading model checkpoint" $SL | head -1 | grep -o "[^/]*/model_9999.pt")
up=$(grep -a "\[UPW\] GRAM_TEACH_UPW" $SL | head -1 | cut -c1-200); hp=$(grep -a -c "\[HEADPEN\]" $SL); ls1=$(grep -a -c "\[LS\] GRAM_LEGSHARE=1" $SL)
h0=$(grep -a -c "\[TEACH-HEALTHY\] GRAM_TEACH_HEALTHY=1" $SL); h1=$(grep -a "\[TEACH-HEALTHY\] first minibatch" $SL | head -1 | cut -c1-200)
h2=$(grep -a "\[TEACH-HEALTHY\] it 10000" $SL | head -1 | cut -c1-200); an=$(grep -a -c "\[TEACH-ANCHOR\] GRAM_TEACH_ANCHOR=" $SL); nt=$(grep -a -c "\[TEACH\]   teacher" $SL)
echo "S68_SMOKE_H $SM gpu$GG last_it $last tb $tb norm_resume $nr headpen $hp ls $ls1 healthy $h0 anchor $an teacher_lines $nt | $h1 | $h2 | $up | $ld $(date +%m-%d_%H:%M)" >> $ST
rm -rf $RUNS/*_$SM $I/cache/kit/$SM; echo "$(date -Is) deleted $SM run dir" >> $PL
ok=1; for s in 8+12 9+13 4+8 5+9; do echo "$up" | grep -q "'$s'" || ok=0; done
[ "$tb" = 0 ] && [ "$last" = 10018 ] && [ "$nr" != 0 ] && [ "$hp" != 0 ] && [ "$ls1" != 0 ] && [ "$h0" != 0 ] && [ -n "$h1" ] && [ -n "$h2" ] && [ "$an" != 0 ] && [ "$nt" = 1 ] &&   [ "$ld" = "$SRCS/model_9999.pt" ] && [ $ok = 1 ] || stop1 "smoke failed"
take $P $T lgen $T "$EH GRAM_SAVE_EVERY=500" "" $NIT 10 $SRCS model_9999.pt; G=$GG; touch $M.started
echo "$(date -Is) started $T (S7.40 H, from pphpshare model_9999, $NIT it, GPU$G)" >> $PL; echo "S68_TRAIN_START $T gpu$G $(date +%m-%d_%H:%M)" >> $ST
sleep 150; [ "$(cnt $G)" -ge 3 ] && { sigint $T "GPU$G had 3 of our trainings"; stop1 "3 trainings on GPU$G"; }
sleep 50; d=$(ls -d $RUNS/*_$T | tail -1)
until [ -f $d/model_11000.pt ] || ! alive $T; do sleep 120; done
[ -f $d/model_11000.pt ] && { sleep 60; qk TCHv10 $T model_11000.pt GRAM_LEGSHARE=1; }
while alive $T; do sleep 120; done; sleep 30
ck=$(ls $d | grep "^model_[0-9]*.pt$" | sort -t_ -k2 -n | tail -1)
echo "S68_TRAINED $T $ck tb=$(grep -a -c Traceback $L) | $(grep -a '\[TEACH-HEALTHY\] it' $L | tail -1 | cut -c1-200) $(date +%m-%d_%H:%M)" >> $ST
[ "$ck" = $LAST ] && [ "$(grep -a -c Traceback $L)" = 0 ] || stop1 "did not finish cleanly (last ckpt $ck)"
qk TCHv15 $T $LAST GRAM_LEGSHARE=1
for pr in "bFL 8+12" "aFL 4+8"; do set -- $pr
  grep -q "^TR_$1_TCHv15|" $SC/tr_jobs.txt || echo "TR_$1_TCHv15|ca|TCHv15|1024|GRAM_LEGSHARE=1 W_DMASK=grp:$2 W_ONSET=250 W_MASK_SEED=11 W_TRACE=$I/results/ca/trace/TR_$1_TCHv15.npz||full" >> $SC/tr_jobs.txt; done
echo "S68_H_END queued TCHv15 evals + 2 trace jobs $(date +%m-%d_%H:%M)" >> $ST
