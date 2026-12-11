#!/bin/bash
# 12-11 §7.47 RJF = Kim, Shin, Kim ICRA 2024 full method ("Ours", Table II): random joint masking (GRAM_FF_RJM=1, one leg joint,
# torque 0 + action 0 before env.step, from episode start) + teacher/student joint status estimator (contextual_rl: context encoder
# on e_t = [friction, restitution, mask index] (GRAM_RJF_CTX=1) trained by PPO; history encoder on o_{t-30}..o_{t-1}
# (GRAM_RJF_HPREV=1, --obs_history_length 31) trained by L_KD = ||z_hat - z||^2 (--train_and_finetune, separate Adam)) +
# Algorithm 1 curriculum literally (GRAM_RJF_CURR=1, thresholds GRAM_RJF_TH). Plain (non-legshare) actor, head penalty, 10000 it
# from scratch, seed 1. Slot C: waits for C1c (go2w_pkSc_s1) to end. Smoke 20 it first; if it fails: S88_SMOKE_FAILED and exit.
# Evals (deployment = mode hist: student latent; mode full = teacher latent with true e_t, reference):
#   RJF25: B2, D720b, D720a + self-check KSZ / KSL;  RJF100: D720b, D720a, D720bTB, D720aTB, B2, S3 (PHP100 lines) + KSZ / KSL;
#   RJMm100 (the paper's "+Masking" column): KSZ / KSL.
#   KSZ = paper's own test (Table II): single impaired leg joint FL / RR x hip roll, hip pitch, knee pitch (actuators 0, 4, 8, 3, 7,
#   11) and none, zero torque, from t = 0, forward command 1.0 m/s; KSL = same with the joint locked (W_MFAULT=hardlock).
# Status S88_*. Usage: gpu_q36.sh run <gpu>
I=/data3/robotic_dog/lyy_ws/gram_innov; RUNS=$I/runs/unitree_go2w_custom; SC=$I/scripts/cmap; ST=$I/logs_console/sp_status.log; J=$SC/ca_jobs_ppshare.txt
PL=logs_console/PAUSED_FOR_USER.txt; T=go2w_rjf_s1; SM=go2w_rjf_smoke
cd $I
alive() { ps -u robotic_dog -o args= | grep -v grep | grep -q -- "--run_name $1 "; }
wk() { ps -u robotic_dog -o args= | grep -v grep | grep -q "ca_worker.sh 1 pshw1 " || \
         setsid nohup bash $SC/ca_worker.sh 1 pshw1 $J > /dev/null 2>&1 < /dev/null & }
ours_ps() { local n=0; for p in $(ps -u robotic_dog -o pid=,args= | grep -v grep | grep -E "python -u (-m source.train|\S*train_moe_ft.py) --run_name" | grep -v "timeout" | grep -v "max_iterations 0" | awk '{print $1}'); do
    tr '\0' '\n' < /proc/$p/environ 2>/dev/null | grep -q "^CUDA_VISIBLE_DEVICES=$1$" && n=$((n+1)); done; echo $n; }
add() { grep -q "^${1%%|*}|" $J || echo "$1" >> $J; }
sigint() { for p in $(ps -u robotic_dog -o pid=,args= | grep -v grep | grep -- "source.train --run_name $1 " | grep -v timeout | awk '{print $1}'); do
    kill -INT $p && echo "$(date -Is) SIGINT $1 python pid $p ($2; cmdline+owner checked by ps -u)" >> $PL; done; }
PF="GRAM_RJF_CTX=1 GRAM_RJF_HPREV=1 W_MASK_ACTION=1"; XA="--obs_history_length 31"
KS="W_DMASK=grp:;0;4;8;3;7;11 W_ONSET=0 W_CMDSET=1.0,0,0 W_MASK_SEED=11"
ks() {   # ks <key> <prefix> <extra args> <modes>: the paper's own test conditions
  add "KSZ_$1|ca|$1|4096|$2 $KS|$3|$4"; add "KSL_$1|ca|$1|4096|$2 $KS W_MFAULT=hardlock|$3|$4"; }
qe() {   # qe <key> <ckpt> <spec...>: copy the PHP100 job line of each spec (same alg, contextual_rl), swap key, prefix, args, modes
  local K=$1 CK=$2; shift 2
  grep -q "^$K|" $SC/cm_models.txt || echo "$K|$T|contextual_rl|full|$CK" >> $SC/cm_models.txt
  for s in "$@"; do
    l=$(grep -h "^${s}_PHP100|" $J | head -1); [ -n "$l" ] || { echo "S88_NOJOB ${s}_PHP100" >> $ST; continue; }
    l=$(echo "$l" | awk -F'|' -v id="${s}_$K" -v m="$K" -v pf="$PF" -v xa="$XA" 'BEGIN{OFS="|"} {$1=id; $3=m; $5=pf " " $5; gsub(/W_CA_TSMODES=full/, "W_CA_TSMODES=hist", $5); $6=xa; $7="hist,full"; print}')
    add "$l"; done
  ks $K "$PF" "$XA" "hist,full"
  echo "S88_QUEUED $K $CK $* KSZ KSL $(date +%m-%d_%H:%M)" >> $ST; wk; }
G=${2:-}
[ "${1:-}" = run ] && [ -n "$G" ] || { echo "dry: cnt0=$(ours_ps 0) cnt1=$(ours_ps 1) C1c alive $(alive go2w_pkSc_s1 && echo y || echo n)"; exit 0; }
while alive go2w_pkSc_s1; do sleep 120; done; sleep 60
E="GRAM_FAULT_FAMILY=1 GRAM_FF_MODE=kdead GRAM_HEAD_PEN=1 GRAM_FF_RJM=1 GRAM_FF_MASK_ACTION=1 GRAM_FF_ONSET0=1 GRAM_RJF_CTX=1 GRAM_RJF_HPREV=1 GRAM_RJF_CURR=1 GRAM_RJF_TH=10.30,11.32,12.35"
A="--train_and_finetune --obs_history_length 31"
[ "$(ours_ps $G)" -le 1 ] || { echo "S88_NOT_STARTED GPU$G has 2 of ours $(date +%m-%d_%H:%M)" >> $ST; exit 1; }
( export $E; AR=$(sed "s/--max_iterations 10000/--max_iterations 20/" tmp/pp_args.txt); bash scripts/run_wfam.sh $G $SM 1 $AR $A >> $ST )
echo "$(date -Is) started $SM (§7.47 RJF smoke, 20 it, GPU$G: $E $A)" >> $PL; SL=runs/_console/$SM.log; t0=$(date +%s)
until grep -a -q "Learning iteration 19/20" $SL || ! alive $SM || [ $(( $(date +%s) - t0 )) -gt 900 ]; do sleep 10; done; sleep 20
alive $SM && { sigint $SM "smoke done"; sleep 40; }
tb=$(grep -a -c Traceback $SL); last=$(grep -a "Learning iteration" $SL | tail -1 | grep -o "[0-9]*/" | tr -d /)
bad=$(grep -a "Mean reward:" $SL | awk '{v=$NF} v=="nan" || v=="inf" || v=="-inf" {n++} END {print n+0}')
hp=$(grep -a -c "\[HEADPEN\]" $SL); rc=$(grep -a -c "\[RJF\] GRAM_RJF_CTX=1" $SL); rh=$(grep -a -c "\[RJF\] GRAM_RJF_HPREV=1: history encoder input = the 30 frames" $SL)
rcc=$(grep -a -c "\[RJFC\] Algorithm 1" $SL); rjm=$(grep -a -c "\[RJM\] GRAM_FF_RJM=1" $SL); fm=$(grep -a -c "\[FF-MASK\] GRAM_FF_MASK_ACTION=1" $SL)
o0=$(grep -a -c "onset0=1.0" $SL); ls1=$(grep -a -c "\[LS\]" $SL); old=$(grep -a -c "> stage\|GRAM_RJM_STAGE0" $SL)
cei=$(grep -a -A1 "Context Encoder MLP" $SL | grep -o "in_features=[0-9]*" | head -1); hei=$(grep -a -A2 "History Encoder" $SL | grep -o "in_features=[0-9]*" | head -1)
hl=$(grep -a "History loss:" $SL | awk '{print $NF}' | head -3 | tr '\n' ' ')
echo "S88_SMOKE $SM last_it $last tb $tb nonfinite $bad headpen $hp rjf_ctx $rc rjf_hprev $rh rjfc $rcc rjm $rjm ffmask $fm onset0 $o0 legshare $ls1 old_rule $old ctx_enc $cei hist_enc $hei | history loss $hl | $(grep -a '\[RJFC\] it 0' $SL | head -1 | cut -c1-160) $(date +%m-%d_%H:%M)" >> $ST
rm -rf $RUNS/*_$SM $I/cache/kit/$SM; echo "$(date -Is) deleted $SM run dir" >> $PL
[ "$tb" = 0 ] && [ "$last" = 19 ] && [ "$bad" = 0 ] && [ "$hp" != 0 ] && [ "$rc" != 0 ] && [ "$rh" != 0 ] && [ "$rcc" != 0 ] && [ "$rjm" != 0 ] \
  && [ "$fm" != 0 ] && [ "$o0" != 0 ] && [ "$ls1" = 0 ] && [ "$old" = 0 ] && [ "$cei" = in_features=3 ] && [ "$hei" = in_features=1590 ] \
  && [ "$(echo $hl | awk '{print ($1 > 0)}')" = 1 ] || { echo "S88_SMOKE_FAILED $(date +%m-%d_%H:%M)" >> $ST; exit 1; }
[ "$(ours_ps $G)" -le 1 ] || { echo "S88_NOT_STARTED GPU$G has 2 of ours after smoke $(date +%m-%d_%H:%M)" >> $ST; exit 1; }
( export $E GRAM_SAVE_EVERY=2500; AR=$(cat tmp/pp_args.txt); bash scripts/run_wfam.sh $G $T 30 $AR $A >> $ST )
echo "$(date -Is) started $T (§7.47 RJF, $E $A, 10000 it from scratch, save every 2500, GPU$G)" >> $PL
echo "S88_TRAIN_START $T gpu$G $(date +%m-%d_%H:%M)" >> $ST
sleep 240; L=runs/_console/$T.log; d=$(ls -d $RUNS/*_$T | tail -1)
grep -a -q Traceback $L && { sleep 30; alive $T || { echo "S88_STOPPED traceback at start $(date +%m-%d_%H:%M)" >> $ST; exit 1; }; }
echo "S88_CHECK $T $(grep -a 'Learning iteration' $L | tail -1 | tr -s ' ') | $(grep -a '\[RJFC\]' $L | tail -1 | cut -c1-160) $(date +%m-%d_%H:%M)" >> $ST
ks RJMm100 "W_MASK_ACTION=1" "--no_robust_use_latent_critic" "full"; wk
until [ -f $d/model_2500.pt ] || ! alive $T; do sleep 120; done
[ -f $d/model_2500.pt ] && { sleep 90; qe RJF25 model_2500.pt B2 D720b D720a; }
until [ -f $d/model_9999.pt ] || ! alive $T; do sleep 120; done
while alive $T; do sleep 120; done
echo "S88_TRAINED $T $(ls $d | grep '^model_[0-9]*.pt$' | sort -t_ -k2 -n | tail -1) tb=$(grep -a -c Traceback $L) | $(grep -a '\[RJFC\]' $L | tail -1 | cut -c1-160) $(date +%m-%d_%H:%M)" >> $ST
[ -f $d/model_9999.pt ] && qe RJF100 model_9999.pt D720b D720a D720bTB D720aTB B2 S3
echo "S88_END $(date +%m-%d_%H:%M)" >> $ST
