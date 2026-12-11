#!/bin/bash
# 12-11 §7.47 item 2 (coordinator): RJAm = Kim et al. "+Masking" mechanism on OUR fault distribution (我们的适配).
# domain_rand plain actor (no fault information), critic input = actor input (--no_robust_use_latent_critic), dead motors:
# torque 0 + action 0 before env.step (GRAM_FF_MASK_ACTION=1, all dead actuators incl. wheels, from onset on), our standard
# kdead draw (P(k dead) 0.30/0.25/0.25/0.10/0.10, whole leg 0.05) and our standard onset (onset0 0.5, onset_max 750),
# head penalty; NO GRAM_FF_RJM (no curriculum, no single-joint draw), NO GRAM_FF_ONSET0. 10000 it from scratch, seed 1.
# Smoke 20 it first (as gpu_q24 job()). Evals with W_MASK_ACTION=1 + --no_robust_use_latent_critic: RJAm25 (B2 + D720b/a),
# RJAm50 (B2/S3/S3t0/B2t0), RJAm100 (B2/S3/S3t0/B2t0/D720b/D720a). GPU fixed by argument. Status S79_*. Usage: gpu_q29.sh run <gpu>
XA="--no_robust_use_latent_critic"
I=/data3/robotic_dog/lyy_ws/gram_innov; RUNS=$I/runs/unitree_go2w_custom; SC=$I/scripts/cmap; ST=$I/logs_console/sp_status.log; J=$SC/ca_jobs_ppshare.txt
PL=logs_console/PAUSED_FOR_USER.txt
cd $I
alive() { ps -u robotic_dog -o args= | grep -v grep | grep -q -- "--run_name $1 "; }
wk() { ps -u robotic_dog -o args= | grep -v grep | grep -q "ca_worker.sh 1 pshw1 " || \
         setsid nohup bash $SC/ca_worker.sh 1 pshw1 $J > /dev/null 2>&1 < /dev/null & }
ours_ps() { local n=0; for p in $(ps -u robotic_dog -o pid=,args= | grep -v grep | grep -E "python -u (-m source.train|\S*train_moe_ft.py) --run_name" | grep -v "timeout" | grep -v "max_iterations 0" | awk '{print $1}'); do
    tr '\0' '\n' < /proc/$p/environ 2>/dev/null | grep -q "^CUDA_VISIBLE_DEVICES=$1$" && n=$((n+1)); done; echo $n; }
add() { grep -q "^${1%%|*}|" $J || echo "$1" >> $J; }
sigint() { for p in $(ps -u robotic_dog -o pid=,args= | grep -v grep | grep -- "source.train --run_name $1 " | grep -v timeout | awk '{print $1}'); do
    kill -INT $p && echo "$(date -Is) SIGINT $1 python pid $p ($2; cmdline+owner checked by ps -u)" >> $PL; done; }
smoke_end() { local SM=$1 SL=runs/_console/$1.log t0=$(date +%s)
  until grep -a -q "Learning iteration $2/" $SL || ! alive $SM || [ $(( $(date +%s) - t0 )) -gt 900 ]; do sleep 10; done; sleep 20
  alive $SM && { sigint $SM "smoke done"; sleep 40; }; }
lgen() {   # lgen <tag> <env string> <alg> <iterations> <hours> <gpu>
  ( export $2; AR=$(sed "s/--max_iterations 10000/--max_iterations $4/; s/--alg_name contextual_rl/--alg_name $3/" tmp/pp_args.txt)
    bash scripts/run_wfam.sh $6 $1 $5 $AR $XA >> $ST ); }
qline() { local s=$1 K=$2 PF="$3 " l; l=$(grep -h "^${s}_PP|" $SC/*.txt | head -1)
  add "$(echo "$l" | awk -F'|' -v id="${s}_$K" -v m="$K" -v pf="$PF" -v xa="$XA" 'BEGIN{OFS="|"} {$1=id; $3=m; $5=pf $5; $6=xa; print}')"; }
qd() { local K=$1 PF="$2 "
  add "${K}_D720b|ca|$K|4096|${PF}W_DMASK=grp:8+12;9+13;10+14;11+15 W_ONSET=250 W_MASK_SEED=11|$XA|full"
  add "${K}_D720a|ca|$K|4096|${PF}W_DMASK=grp:4+8;5+9;6+10;7+11 W_ONSET=250 W_MASK_SEED=11|$XA|full"; }
qe() {   # qe <key> <tag> <ckpt> <alg> <prefix> <specs: B2 S3 ... D720>
  local K=$1 T=$2 CK=$3 A=$4 PF="$5"; shift 5
  grep -q "^$K|" $SC/cm_models.txt || echo "$K|$T|$A|full|$CK" >> $SC/cm_models.txt
  for s in "$@"; do if [ $s = D720 ]; then qd $K "$PF"; else qline $s $K "$PF"; fi; done
  echo "S79_QUEUED $K $T $CK ($*) $(date +%m-%d_%H:%M)" >> $ST; wk; }
G=${2:-}; N=RJAm; T=go2w_rjam_s1; SM=go2w_rjam_smoke; A=domain_rand; PF="W_MASK_ACTION=1"; K=RJAm
SL=runs/_console/$SM.log; L=runs/_console/$T.log
E="GRAM_FAULT_FAMILY=1 GRAM_FF_MODE=kdead GRAM_HEAD_PEN=1 GRAM_FF_MASK_ACTION=1"
[ "${1:-}" = run ] && [ -n "$G" ] || { echo "dry: XA=$XA E=$E cnt0=$(ours_ps 0) cnt1=$(ours_ps 1) $(grep -h '^B2_PP|' $SC/*.txt | head -1 | cut -c1-60)"; exit 0; }
stop1() { echo "S79_STOPPED $N: $1 $(date +%m-%d_%H:%M)" >> $ST; echo "$(date -Is) gpu_q29 $N stopped: $1 (no retry)" >> $PL; exit 1; }
alive $T && stop1 "$T already running"
[ "$(ours_ps $G)" -le 1 ] || stop1 "GPU$G already has 2 of our trainings"
lgen $SM "$E" $A 20 1 $G; echo "$(date -Is) started $SM (§7.47 item 2 RJAm smoke, 20 it from scratch, GPU$G)" >> $PL
sleep 30; smoke_end $SM 19
tb=$(grep -a -c Traceback $SL); last=$(grep -a "Learning iteration" $SL | tail -1 | grep -o "[0-9]*/" | tr -d /)
bad=$(grep -a "Mean reward:" $SL | awk '{v=$NF} v=="nan" || v=="inf" || v=="-inf" {n++} END {print n+0}')
hp=$(grep -a -c "\[HEADPEN\]" $SL); ff=$(grep -a "\[FF\] mode kdead\|\[FF\] enabled" $SL | cut -c1-200 | tr '\n' '|')
tags=$(grep -a "\[RJM\]\|\[PLR\]\|\[FF-MASK\]\|\[LS\] GRAM_LEGSHARE" $SL | cut -c1-260 | head -12 | tr '\n' '|')
echo "S79_SMOKE_$N $SM gpu$G last_it $last tb $tb nonfinite $bad headpen $hp | $ff | $tags $(date +%m-%d_%H:%M)" >> $ST
ok=1
for c in "\[FF-MASK\] GRAM_FF_MASK_ACTION=1" "\[FF-MASK\] action column" "\[FF-MASK\] step [0-9]*: masked action entries [1-9]" "onset0=0.5" "whole leg 0.05" "P\(k dead, k=0..4\) \[0.3"; do
  grep -a -q -E -- "$c" $SL || { ok=0; echo "S79_SMOKE_$N missing: $c" >> $ST; }; done
grep -a -q -E -- "\[RJM\]|\[PLR\]|\[LS\] GRAM_LEGSHARE|onset0=1.0" $SL && { ok=0; echo "S79_SMOKE_$N forbidden present" >> $ST; }
ci=$(grep -a -A1 "Robust Critic MLP" $SL | grep -o "in_features=[0-9]*" | head -1); echo "S79_SMOKE_$N robust critic $ci (must be 53 = actor obs)" >> $ST
[ "$ci" = in_features=53 ] || ok=0
rm -rf $RUNS/*_$SM $I/cache/kit/$SM; echo "$(date -Is) deleted $SM run dir" >> $PL
[ "$tb" = 0 ] && [ "$last" = 19 ] && [ "$bad" = 0 ] && [ "$hp" != 0 ] && [ $ok = 1 ] || stop1 "smoke failed"
[ "$(ours_ps $G)" -le 1 ] || stop1 "GPU$G already has 2 of our trainings (after smoke)"
lgen $T "$E GRAM_SAVE_EVERY=2500" $A 10000 20 $G
echo "$(date -Is) started $T (§7.47 item 2 RJAm: +Masking mechanism on our kdead distribution, $A $XA, $E, from scratch, 10000 it, GPU$G)" >> $PL; echo "S79_TRAIN_START $T gpu$G $(date +%m-%d_%H:%M)" >> $ST
sleep 150; [ "$(ours_ps $G)" -ge 3 ] && { sigint $T "GPU$G had 3 of our trainings"; stop1 "3 trainings on GPU$G"; }
sleep 50; d=$(ls -d $RUNS/*_$T | tail -1)
until [ -f $d/model_2500.pt ] || ! alive $T; do sleep 300; done
[ -f $d/model_2500.pt ] && { sleep 60; qe ${K}25 $T model_2500.pt $A "$PF" B2 D720; }
until [ -f $d/model_5000.pt ] || ! alive $T; do sleep 300; done
[ -f $d/model_5000.pt ] && { sleep 60; qe ${K}50 $T model_5000.pt $A "$PF" B2 S3 S3t0 B2t0; }
while alive $T; do sleep 300; done; sleep 30
ck=$(ls $d | grep "^model_[0-9]*.pt$" | sort -t_ -k2 -n | tail -1)
echo "S79_TRAINED $T $ck tb=$(grep -a -c Traceback $L) $(date +%m-%d_%H:%M)" >> $ST
[ "$ck" = model_9999.pt ] && [ "$(grep -a -c Traceback $L)" = 0 ] || stop1 "did not finish cleanly (last ckpt $ck)"
qe ${K}100 $T model_9999.pt $A "$PF" B2 S3 S3t0 B2t0 D720
echo "S79_END $(date +%m-%d_%H:%M)" >> $ST
