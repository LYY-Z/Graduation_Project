#!/bin/bash
# 12-11 §7.47 E5 slot B after RJAm (go2w_rjam_s1): GRAM as published (definition A, coordinator): --alg_name gram, our standard env
# (GRAM_FAULT_FAMILY=1 GRAM_FF_MODE=kdead GRAM_HEAD_PEN=1), tmp/pp_args.txt otherwise (seed 1, 4096 envs, plain GRAM actor), from
# scratch, --max_iterations 10000 --finetune_iterations 5000 (= our CLI defaults; phase 2 trains the history adaptation module).
# PHP100 is NOT config-identical to GRAM phase 1 (agent.yaml: robust_as_zeros / history_epinet / adversary_prob / adapt_train_only;
# env.yaml: adversary magnitude) -> full run (case ii). Smoke 20 it (10 + 10) must pass the phase switch.
# Evals, mode gram (deployment: history latent with epinet gating), args copied from the PHP100 jobs: GRM125 (model_12500) B2;
# GRM150 (last) D720b, D720a, D720bTB, D720aTB, B2, S3; plus GRM150 B2 in mode full (same policy with the true context, reference).
# Status S87_*. Usage: gpu_q35.sh run <gpu>
I=/data3/robotic_dog/lyy_ws/gram_innov; RUNS=$I/runs/unitree_go2w_custom; SC=$I/scripts/cmap; ST=$I/logs_console/sp_status.log; J=$SC/ca_jobs_ppshare.txt
PL=logs_console/PAUSED_FOR_USER.txt; T=go2w_gramhp_s1; SM=go2w_gramhp_smoke
cd $I
alive() { ps -u robotic_dog -o args= | grep -v grep | grep -q -- "--run_name $1 "; }
wk() { ps -u robotic_dog -o args= | grep -v grep | grep -q "ca_worker.sh 1 pshw1 " || \
         setsid nohup bash $SC/ca_worker.sh 1 pshw1 $J > /dev/null 2>&1 < /dev/null & }
ours_ps() { local n=0; for p in $(ps -u robotic_dog -o pid=,args= | grep -v grep | grep -E "python -u (-m source.train|\S*train_moe_ft.py) --run_name" | grep -v "timeout" | grep -v "max_iterations 0" | awk '{print $1}'); do
    tr '\0' '\n' < /proc/$p/environ 2>/dev/null | grep -q "^CUDA_VISIBLE_DEVICES=$1$" && n=$((n+1)); done; echo $n; }
add() { grep -q "^${1%%|*}|" $J || echo "$1" >> $J; }
sigint() { for p in $(ps -u robotic_dog -o pid=,args= | grep -v grep | grep -- "source.train --run_name $1 " | grep -v timeout | awk '{print $1}'); do
    kill -INT $p && echo "$(date -Is) SIGINT $1 python pid $p ($2; cmdline+owner checked by ps -u)" >> $PL; done; }
qe() {   # qe <key> <ckpt> <mode> <spec...>
  local K=$1 CK=$2 MO=$3; shift 3
  grep -q "^$K|" $SC/cm_models.txt || echo "$K|$T|gram|full|$CK" >> $SC/cm_models.txt
  for s in "$@"; do
    l=$(grep -h "^${s}_PHP100|" $J | head -1); [ -n "$l" ] || l=$(grep -rh "^PHP100_${s}|" $SC/*.txt | head -1)
    [ -n "$l" ] || { echo "S87_NOJOB ${s} PHP100" >> $ST; continue; }
    id="${s}_$K"; [ "$MO" = full ] && id="${s}full_$K"
    l=$(echo "$l" | awk -F'|' -v id="$id" -v m="$K" -v mo="$MO" 'BEGIN{OFS="|"} {$1=id; $3=m; $7=mo; print}')
    add "$l"; done
  echo "S87_QUEUED $K $CK $MO $* $(date +%m-%d_%H:%M)" >> $ST; wk; }
G=${2:-}
[ "${1:-}" = run ] && [ -n "$G" ] || { echo "dry: cnt0=$(ours_ps 0) cnt1=$(ours_ps 1) rjam alive $(alive go2w_rjam_s1 && echo y || echo n)"; exit 0; }
while alive go2w_rjam_s1; do sleep 120; done; sleep 60
E="GRAM_FAULT_FAMILY=1 GRAM_FF_MODE=kdead GRAM_HEAD_PEN=1"
ar() { sed "s/--max_iterations 10000/--max_iterations $1/; s/--finetune_iterations 0/--finetune_iterations $2/; s/--alg_name contextual_rl/--alg_name gram/" tmp/pp_args.txt; }
[ "$(ours_ps $G)" -le 1 ] || { echo "S87_NOT_STARTED GPU$G has 2 of ours $(date +%m-%d_%H:%M)" >> $ST; exit 1; }
( export $E; bash scripts/run_wfam.sh $G $SM 1 $(ar 10 10) >> $ST )
echo "$(date -Is) started $SM (§7.47 E5 smoke, 10 + 10 it, GPU$G: $E, alg gram)" >> $PL; SL=runs/_console/$SM.log; t0=$(date +%s)
until grep -a -q "Learning iteration 19/20" $SL || ! alive $SM || [ $(( $(date +%s) - t0 )) -gt 900 ]; do sleep 10; done; sleep 20
alive $SM && { sigint $SM "smoke done"; sleep 40; }
tb=$(grep -a -c Traceback $SL); last=$(grep -a "Learning iteration" $SL | tail -1 | grep -o "[0-9]*/" | tr -d /)
bad=$(grep -a "Mean reward:" $SL | awk '{v=$NF} v=="nan" || v=="inf" || v=="-inf" {n++} END {print n+0}')
hp=$(grep -a -c "\[HEADPEN\]" $SL); ff=$(grep -a -c "BEGIN FINETUNE PHASE" $SL); kd=$(grep -a "kdead" $SL | head -1 | cut -c1-120)
alg=$(grep -a -o "alg_name gram " $SL | head -1); ls1=$(grep -a -c "\[LS\]" $SL)
echo "S87_SMOKE $SM last_it $last tb $tb nonfinite $bad headpen $hp finetune_phase $ff ls $ls1 | $alg | $kd $(date +%m-%d_%H:%M)" >> $ST
d0=$(ls -d $RUNS/*_$SM | tail -1); echo "S87_SMOKE_FILES $(ls $d0 2>/dev/null | tr '\n' ' ') | $(grep -a 'adversary_prob\|robust_as_zeros\|history_epinet\|finetune_iterations' $d0/params/agent.yaml | tr -s ' ' | tr '\n' ';')" >> $ST
rm -rf $RUNS/*_$SM $I/cache/kit/$SM; echo "$(date -Is) deleted $SM run dir" >> $PL
[ "$tb" = 0 ] && [ "$last" = 19 ] && [ "$bad" = 0 ] && [ "$hp" != 0 ] && [ "$ff" != 0 ] && [ "$ls1" = 0 ] || { echo "S87_SMOKE_FAILED $(date +%m-%d_%H:%M)" >> $ST; exit 1; }
[ "$(ours_ps $G)" -le 1 ] || { echo "S87_NOT_STARTED GPU$G has 2 of ours after smoke $(date +%m-%d_%H:%M)" >> $ST; exit 1; }
( export $E GRAM_SAVE_EVERY=2500; bash scripts/run_wfam.sh $G $T 40 $(ar 10000 5000) >> $ST )
echo "$(date -Is) started $T (§7.47 E5 GRAM as published, $E, alg gram, 10000 + 5000 finetune from scratch, GPU$G)" >> $PL
echo "S87_TRAIN_START $T gpu$G $(date +%m-%d_%H:%M)" >> $ST
sleep 240; L=runs/_console/$T.log; d=$(ls -d $RUNS/*_$T | tail -1)
grep -a -q Traceback $L && { sleep 30; alive $T || { echo "S87_STOPPED traceback at start $(date +%m-%d_%H:%M)" >> $ST; exit 1; }; }
echo "S87_CHECK $T $(grep -a 'Learning iteration' $L | tail -1 | tr -s ' ') $(date +%m-%d_%H:%M)" >> $ST
until [ -f $d/model_12500.pt ] || ! alive $T; do sleep 300; done
echo "S87_PHASE $(grep -a -c 'BEGIN FINETUNE PHASE' $L) finetune switch line(s); ckpts $(ls $d | grep '^model_' | tr '\n' ' ') $(date +%m-%d_%H:%M)" >> $ST
[ -f $d/model_12500.pt ] && { sleep 90; qe GRM125 model_12500.pt gram B2; }
while alive $T; do sleep 300; done
ck=$(ls $d | grep '^model_[0-9]*.pt$' | sort -t_ -k2 -n | tail -1)
echo "S87_TRAINED $T $ck tb=$(grep -a -c Traceback $L) $(date +%m-%d_%H:%M)" >> $ST
n=$(echo $ck | grep -o "[0-9]*"); [ -n "$n" ] && [ "$n" -ge 14990 ] && { qe GRM150 $ck gram D720b D720a D720bTB D720aTB B2 S3; qe GRM150 $ck full B2; }
echo "S87_END $(date +%m-%d_%H:%M)" >> $ST
