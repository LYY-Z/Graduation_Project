#!/bin/bash
# 12-10 ~21:45 coordinator, S7.37 RJMm = Kim et al. ICRA 2024 Table II "+Masking" column exactly: baseline + random joint
# masking only. domain_rand plain actor (no fault information), critic input = actor input (--no_robust_use_latent_critic:
# no context latent / motor health), one leg joint per faulted episode, torque 0 + action 0 before env.step, NO curriculum
# (GRAM_RJM_STAGE0=3: normal + 12 joints equally likely, 1/13 each, from it 0), drawn at episode start (GRAM_FF_ONSET0=1),
# head penalty, 10000 it from scratch, seed 1. Evals with W_MASK_ACTION=1: RJMm25 (B2 + D720b/a), RJMm50 / RJMm100
# (B2 / S3 / S3t0 / B2t0). Built from gpu_q15.sh's job() (smoke 20 it, then the run); priority 80 (before PLR 90).
# Status lines S74_*.
XA="--no_robust_use_latent_critic"
I=/data3/robotic_dog/lyy_ws/gram_innov; RUNS=$I/runs/unitree_go2w_custom; SC=$I/scripts/cmap; ST=$I/logs_console/sp_status.log; J=$SC/ca_jobs_ppshare.txt
PL=logs_console/PAUSED_FOR_USER.txt; Q=$I/tmp/q13
cd $I; mkdir -p $Q
alive() { ps -u robotic_dog -o args= | grep -v grep | grep -q -- "--run_name $1 "; }
wk() { ps -u robotic_dog -o args= | grep -v grep | grep -q "ca_worker.sh 1 pshw1 " || \
         setsid nohup bash $SC/ca_worker.sh 1 pshw1 $J > /dev/null 2>&1 < /dev/null & }
ours_gpu() { nvidia-smi --query-compute-apps=pid --format=csv,noheader -i $1 | while read -r p; do
      tr '\0' ' ' < /proc/$p/cmdline 2>/dev/null | grep -E -q "lyy_ws.*(source.train|train_moe_ft)" && echo x; done | wc -l; }
ours_ps() { local n=0; for p in $(ps -u robotic_dog -o pid=,args= | grep -v grep | grep -E "python -u (-m source.train|\S*train_moe_ft.py) --run_name" | grep -v "timeout" | awk '{print $1}'); do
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
    bash scripts/run_wfam.sh $6 $1 $5 $AR $XA >> $ST ); }
qe() {   # qe <key> <tag> <ckpt> <alg> <prefix>
  local K=$1 PF="$5 "
  grep -q "^$K|" $SC/cm_models.txt || echo "$K|$2|$4|full|$3" >> $SC/cm_models.txt
  for s in B2 S3 S3t0 B2t0; do l=$(grep -h "^${s}_PP|" $SC/*.txt | head -1)
    add "$(echo "$l" | awk -F'|' -v id="${s}_$K" -v m="$K" -v pf="$PF" -v xa="$XA" 'BEGIN{OFS="|"} {$1=id; $3=m; $5=pf $5; $6=xa; print}')"; done
  echo "S74_QUEUED $K $2 $3 $(date +%m-%d_%H:%M)" >> $ST; wk; }

job() {   # job <prio> <name> <tag base> <alg> <env> <eval prefix> <key> <check regex list (;-separated, each must appear)> <forbidden regex>
  local P=$1 N=$2 T=${3}_s1 SM=${3}_smoke A=$4 E="$5" PF="$6" K=$7; local SL=runs/_console/$SM.log L=runs/_console/${3}_s1.log M=$Q/${P}_$N
  stop1() { echo "S74_STOPPED $N: $1 $(date +%m-%d_%H:%M)" >> $ST; echo "$(date -Is) gpu_q24 $N stopped: $1 (no retry)" >> $PL; touch $M.started; return 1; }
  take $P $SM lgen $SM "$E" $A 20 1; echo "$(date -Is) started $SM (S7.37 $N smoke, 20 it from scratch, GPU$GG)" >> $PL
  smoke_end $SM 19
  local tb=$(grep -a -c Traceback $SL) last=$(grep -a "Learning iteration" $SL | tail -1 | grep -o "[0-9]*/" | tr -d /)
  local bad=$(grep -a "Mean reward:" $SL | awk '{v=$NF} v=="nan" || v=="inf" || v=="-inf" {n++} END {print n+0}')
  local hp=$(grep -a -c "\[HEADPEN\]" $SL) ff=$(grep -a "\[FF\] mode kdead\|\[FF\] enabled" $SL | cut -c1-200 | tr '\n' '|')
  local tags=$(grep -a "\[RJM\]\|\[PLR\]\|\[FF-MASK\]\|\[LS\] GRAM_LEGSHARE" $SL | cut -c1-260 | head -12 | tr '\n' '|')
  echo "S74_SMOKE_$N $SM gpu$GG last_it $last tb $tb nonfinite $bad headpen $hp | $ff | $tags $(date +%m-%d_%H:%M)" >> $ST
  rm -rf $RUNS/*_$SM $I/cache/kit/$SM; echo "$(date -Is) deleted $SM run dir" >> $PL
  local ok=1 c; IFS=';' read -ra CH <<< "$8"; for c in "${CH[@]}"; do grep -a -q -E -- "$c" $SL || { ok=0; echo "S74_SMOKE_$N missing: $c" >> $ST; }; done
  [ -n "$9" ] && grep -a -q -E -- "$9" $SL && { ok=0; echo "S74_SMOKE_$N forbidden present: $9" >> $ST; }
  local ci=$(grep -a -A1 "Robust Critic MLP" $SL | grep -o "in_features=[0-9]*" | head -1); echo "S74_SMOKE_$N robust critic $ci (must be 53 = actor obs)" >> $ST
  [ "$ci" = in_features=53 ] || ok=0
  [ "$tb" = 0 ] && [ "$last" = 19 ] && [ "$bad" = 0 ] && [ "$hp" != 0 ] && [ $ok = 1 ] || { stop1 "smoke failed"; return 1; }
  take $P $T lgen $T "$E GRAM_SAVE_EVERY=2500" $A 10000 16; local G=$GG; touch $M.started
  echo "$(date -Is) started $T (S7.37 $N = Kim et al. +Masking column, $A $XA, $E, from scratch, 10000 it, GPU$G)" >> $PL; echo "S74_TRAIN_START $T gpu$G $(date +%m-%d_%H:%M)" >> $ST
  sleep 150; [ "$(cnt $G)" -ge 3 ] && { sigint $T "GPU$G had 3 of our trainings"; stop1 "3 trainings on GPU$G"; return 1; }
  sleep 50; local d=$(ls -d $RUNS/*_$T | tail -1)
  until [ -f $d/model_2500.pt ] || ! alive $T; do sleep 120; done
  [ -f $d/model_2500.pt ] && { sleep 60; q25 ${K}25 $T model_2500.pt $A "$PF"; }
  until [ -f $d/model_5000.pt ] || ! alive $T; do sleep 120; done
  [ -f $d/model_5000.pt ] && { sleep 60; qe ${K}50 $T model_5000.pt $A "$PF"; }
  while alive $T; do sleep 120; done; sleep 30
  local ck=$(ls $d | grep "^model_[0-9]*.pt$" | sort -t_ -k2 -n | tail -1)
  echo "S74_TRAINED $T $ck tb=$(grep -a -c Traceback $L) | $(grep -a '\[RJM\] it\|\[PLR\] it' $L | tail -1 | cut -c1-300) $(date +%m-%d_%H:%M)" >> $ST
  [ "$ck" = model_9999.pt ] && [ "$(grep -a -c Traceback $L)" = 0 ] || { stop1 "did not finish cleanly (last ckpt $ck)"; return 1; }
  qe ${K}100 $T model_9999.pt $A "$PF"; }
q25() {   # q25 <key> <tag> <ckpt> <alg> <prefix>: as gpu_q22 (B2 + D720b + D720a)
  local K=$1 PF="$5 "
  grep -q "^$K|" $SC/cm_models.txt || echo "$K|$2|$4|full|$3" >> $SC/cm_models.txt
  l=$(grep -h "^B2_PP|" $SC/*.txt | head -1)
  add "$(echo "$l" | awk -F'|' -v id="B2_$K" -v m="$K" -v pf="$PF" -v xa="$XA" 'BEGIN{OFS="|"} {$1=id; $3=m; $5=pf $5; $6=xa; print}')"
  add "${K}_D720b|ca|$K|4096|${PF}W_DMASK=grp:8+12;9+13;10+14;11+15 W_ONSET=250 W_MASK_SEED=11|$XA|full"
  add "${K}_D720a|ca|$K|4096|${PF}W_DMASK=grp:4+8;5+9;6+10;7+11 W_ONSET=250 W_MASK_SEED=11|$XA|full"
  echo "S74_QUEUED $K $2 $3 $(date +%m-%d_%H:%M)" >> $ST; wk; }

[ "${1:-}" = run ] || { echo "XA=$XA cnt0=$(cnt 0) cnt1=$(cnt 1) prio_ok80=$(prio_ok 80 && echo y || echo n)"; exit 0; }
touch $Q/80_RJMm.wait
echo "S74_Q24_START 80 RJMm (S7.37, Kim et al. +Masking column) $(date +%m-%d_%H:%M)" >> $ST
EB="GRAM_FAULT_FAMILY=1 GRAM_FF_MODE=kdead GRAM_HEAD_PEN=1"
job 80 RJMm go2w_rjmm domain_rand "$EB GRAM_FF_RJM=1 GRAM_RJM_STAGE0=3 GRAM_FF_MASK_ACTION=1 GRAM_FF_ONSET0=1" "W_MASK_ACTION=1" RJMm     "\[RJM\] GRAM_FF_RJM=1;\[RJM\] GRAM_RJM_STAGE0=3;\[FF-MASK\] GRAM_FF_MASK_ACTION=1;\[FF-MASK\] action column;onset0=1.0;\[RJM\] it 0: stage 3" "\[LS\] GRAM_LEGSHARE|\[PLR\]|-> stage"
echo "S74_Q24_DONE $(date +%m-%d_%H:%M)" >> $ST
