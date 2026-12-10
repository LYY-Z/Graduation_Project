#!/bin/bash
# 12-10 17:15 coordinator, S7.38: TOPPO per-task advantage normalisation + critic LayerNorm (GRAM_PAN=1), shared actor + head
# penalty, kdead, contextual_rl, 5000 it from scratch, seed 1, priority 65 (after 60 C3b, before 70 RJM). Keys PAN25 / PAN50
# (+ PAN100 only if pan_rule.py says HELPS: then the same run is continued from model_4999 to 10000). Status lines S65_*.
I=/data3/robotic_dog/lyy_ws/gram_innov; RUNS=$I/runs/unitree_go2w_custom; SC=$I/scripts/cmap; ST=$I/logs_console/sp_status.log; J=$SC/ca_jobs_ppshare.txt
PL=logs_console/PAUSED_FOR_USER.txt; Q=$I/tmp/q13; PY=/data3/robotic_dog/lyy_ws/gram_compatibility/envs/lyy_gram_smoke_py311/bin/python
cd $I; mkdir -p $Q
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
smoke_end() { local SM=$1 SL=runs/_console/$1.log t0=$(date +%s)
  until grep -a -q "Learning iteration $2/" $SL || ! alive $SM || [ $(( $(date +%s) - t0 )) -gt 900 ]; do sleep 10; done; sleep 20
  alive $SM && { sigint $SM "smoke done"; sleep 40; }; }
lgen() {   # lgen <tag> <env string> <alg> <iterations> <hours> <gpu>
  ( export $2; AR=$(sed "s/--max_iterations 10000/--max_iterations $4/; s/--alg_name contextual_rl/--alg_name $3/" tmp/pp_args.txt)
    bash scripts/run_wfam.sh $6 $1 $5 $AR >> $ST ); }
qe() {   # qe <key> <tag> <ckpt> <alg> <prefix>
  local K=$1 PF="$5 "
  grep -q "^$K|" $SC/cm_models.txt || echo "$K|$2|$4|full|$3" >> $SC/cm_models.txt
  for s in B2 S3 S3t0 B2t0; do l=$(grep -h "^${s}_PP|" $SC/*.txt | head -1)
    add "$(echo "$l" | awk -F'|' -v id="${s}_$K" -v m="$K" -v pf="$PF" 'BEGIN{OFS="|"} {$1=id; $3=m; $5=pf $5; print}')"; done
  echo "S65_QUEUED $K $2 $3 $(date +%m-%d_%H:%M)" >> $ST; wk; }

pan() {
  local P=65 N=PAN T=go2w_pan_s1 SM=go2w_pan_smoke A=contextual_rl PF="GRAM_LEGSHARE=1"; local SL=runs/_console/$SM.log L=runs/_console/$T.log M=$Q/65_PAN
  local E="GRAM_FAULT_FAMILY=1 GRAM_FF_MODE=kdead GRAM_HEAD_PEN=1 GRAM_LEGSHARE=1 GRAM_PAN=1 GRAM_PAN_LN=1"
  stop1() { echo "S65_STOPPED PAN: $1 $(date +%m-%d_%H:%M)" >> $ST; echo "$(date -Is) gpu_q16 PAN stopped: $1 (no retry)" >> $PL; touch $M.started; exit 1; }
  take $P $SM lgen $SM "$E" $A 20 1; echo "$(date -Is) started $SM (S7.38 PAN smoke, 20 it from scratch, GPU$GG)" >> $PL
  smoke_end $SM 19
  local tb=$(grep -a -c Traceback $SL) last=$(grep -a "Learning iteration" $SL | tail -1 | grep -o "[0-9]*/" | tr -d /)
  local bad=$(grep -a "Mean reward:" $SL | awk '{v=$NF} v=="nan" || v=="inf" || v=="-inf" {n++} END {print n+0}')
  local hp=$(grep -a -c "\[HEADPEN\]" $SL) p0=$(grep -a "\[PAN\] GRAM_PAN=1" $SL | head -1 | cut -c1-260) p1=$(grep -a "\[PAN\] it 0:" $SL | head -1 | cut -c1-300) ls1=$(grep -a -c "\[LS\] GRAM_LEGSHARE=1" $SL)
  echo "S65_SMOKE_PAN $SM gpu$GG last_it $last tb $tb nonfinite $bad headpen $hp ls $ls1 | $p0 | $p1 $(date +%m-%d_%H:%M)" >> $ST
  rm -rf $RUNS/*_$SM $I/cache/kit/$SM; echo "$(date -Is) deleted $SM run dir" >> $PL
  [ "$tb" = 0 ] && [ "$last" = 19 ] && [ "$bad" = 0 ] && [ "$hp" != 0 ] && [ "$ls1" != 0 ] && echo "$p0" | grep -q "critic LayerNorm True on 3 hidden" && [ -n "$p1" ] || stop1 "smoke failed"
  take $P $T lgen $T "$E GRAM_SAVE_EVERY=2500" $A 5000 10; local G=$GG; touch $M.started
  echo "$(date -Is) started $T (S7.38 PAN, from scratch, 5000 it, GPU$G)" >> $PL; echo "S65_TRAIN_START $T gpu$G $(date +%m-%d_%H:%M)" >> $ST
  sleep 150; [ "$(cnt $G)" -ge 3 ] && { sigint $T "GPU$G had 3 of our trainings"; stop1 "3 trainings on GPU$G"; }
  sleep 50; local d=$(ls -d $RUNS/*_$T | tail -1)
  until [ -f $d/model_2500.pt ] || ! alive $T; do sleep 120; done
  [ -f $d/model_2500.pt ] && { sleep 60; qe PAN25 $T model_2500.pt $A "$PF"; }
  while alive $T; do sleep 120; done; sleep 30
  local ck=$(ls $d | grep "^model_[0-9]*.pt$" | sort -t_ -k2 -n | tail -1)
  echo "S65_TRAINED $T $ck tb=$(grep -a -c Traceback $L) | $(grep -a '\[PAN\] it' $L | tail -1 | cut -c1-300) $(date +%m-%d_%H:%M)" >> $ST
  [ "$ck" = model_4999.pt ] && [ "$(grep -a -c Traceback $L)" = 0 ] || stop1 "did not finish cleanly (last ckpt $ck)"
  qe PAN50 $T model_4999.pt $A "$PF"
  until [ -f results/ca/B2_PAN50.json ]; do sleep 120; done; sleep 30
  local v=$($PY $SC/pan_rule.py PHS50 PAN50 2>&1 | tail -1); echo "S65_RULE $v $(date +%m-%d_%H:%M)" >> $ST
  echo "$v" | grep -q "PAN_RULE HELPS" || { echo "S65_PAN_END no continuation (rule: no effect) $(date +%m-%d_%H:%M)" >> $ST; exit 0; }
  # rule met: continue the same run from model_4999 to 10000 (S7.38)
  local T2=go2w_pan_c_s1
  take $P $T2 lgen2 $T2 "$E GRAM_SAVE_EVERY=2500 GRAM_NORM_RESUME_COUNT=1" $A 5001 10 $(basename $d) model_4999.pt
  local G2=$GG; echo "$(date -Is) started $T2 (S7.38 PAN continuation from $(basename $d)/model_4999 to 10000, GPU$G2)" >> $PL; echo "S65_CONT_START $T2 gpu$G2 $(date +%m-%d_%H:%M)" >> $ST
  sleep 150; [ "$(cnt $G2)" -ge 3 ] && { sigint $T2 "GPU$G2 had 3 of our trainings"; stop1 "3 trainings on GPU$G2 (continuation)"; }
  sleep 50; local d2=$(ls -d $RUNS/*_$T2 | tail -1)
  while alive $T2; do sleep 120; done; sleep 30
  local ck2=$(ls $d2 | grep "^model_[0-9]*.pt$" | sort -t_ -k2 -n | tail -1)
  echo "S65_TRAINED $T2 $ck2 tb=$(grep -a -c Traceback runs/_console/$T2.log) $(date +%m-%d_%H:%M)" >> $ST
  [ "$ck2" = model_9999.pt ] || stop1 "continuation did not finish cleanly (last ckpt $ck2)"
  qe PAN100 $T2 model_9999.pt $A "$PF"; exit 0; }
lgen2() {   # lgen2 <tag> <env string> <alg> <iterations> <hours> <load_run> <ckpt> <gpu>
  ( export $2; AR=$(sed "s/--max_iterations 10000/--max_iterations $4/; s/--alg_name contextual_rl/--alg_name $3/" tmp/pp_args.txt)
    bash scripts/run_wfam.sh $8 $1 $5 $AR --load_run $6 --checkpoint $7 >> $ST ); }

[ "${1:-}" = run ] || { echo "cnt0=$(cnt 0) cnt1=$(cnt 1) markers: $(ls $Q | tr '
' ' ') prio_ok65=$(prio_ok 65 && echo y || echo n)"; exit 0; }
touch $Q/65_PAN.wait
echo "S65_Q16_START 65 PAN (S7.38) $(date +%m-%d_%H:%M)" >> $ST
( pan )
echo "S65_Q16_DONE $(date +%m-%d_%H:%M)" >> $ST
