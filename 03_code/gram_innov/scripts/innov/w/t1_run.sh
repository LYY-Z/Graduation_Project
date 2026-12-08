#!/bin/bash
# 12-08 T1 (coordinator, main line = fault-onset transient): multi-onset fault schedule (GRAM_FF_MULTI=1, kdead),
# resume EXP-P go2w_pp_s1 model_9999 exactly as P0 (go2w_pp20_s1) did, +5000 it, go2w_ppmo_s1, save every 2500.
# 12-08 11:55 coordinator final ordering: takes the GPU0 slot freed by P4 (go2w_pphard_s1); S2 took the P6b2 slot. Steps:
#  0. queue S3t0_P20a now (P0 at 15000, fault from t=0: needed for the onset loss; copy of S3_P20a with W_ONSET=0).
#  1. 200-it smoke go2w_ppmo_smoke (same resume): must reach the end, no Traceback, finite rewards, 0 context/torque
#     mismatches, mid-episode onsets per episode in [2, 10]; else stop.
#  2. go2w_ppmo_s1 (+5000).  3. evaluate checkpoints 12500 (if present) and the final one: B2, S3 (5 s), S3 t0.
I=/data3/robotic_dog/lyy_ws/gram_innov; RUNS=$I/runs/unitree_go2w_custom; SC=$I/scripts/cmap; ST=$I/logs_console/sp_status.log; J=$SC/ca_jobs_t1.txt
cd $I
alive() { ps -u robotic_dog -o args= | grep -v grep | grep -q -- "--run_name $1 "; }
wk() { for g in 0 1; do ps -u robotic_dog -o args= | grep -v grep | grep -q "ca_worker.sh $g t1w$g " || \
         setsid nohup bash $SC/ca_worker.sh $g t1w$g $J > /dev/null 2>&1 < /dev/null & done; }
mk() {  # mk <new id> <template id> <model key> [onset0]
  l=$(grep -h "^$2|" $SC/ca_jobs_*.txt $SC/*.txt 2>/dev/null | head -1)
  l=$(echo "$l" | awk -F'|' -v id="$1" -v m="$3" 'BEGIN{OFS="|"} {$1=id; $3=m; print}')
  [ -n "$4" ] && l=$(echo "$l" | sed "s/W_ONSET=250/W_ONSET=0/")
  echo "$l" >> $J; }
touch $J
grep -q "^S3t0_P20a|" $J || mk S3t0_P20a S3_P20a P20a t0
wk
while alive go2w_pphard_s1; do sleep 120; done
export GRAM_FAULT_FAMILY=1 GRAM_FF_MODE=kdead GRAM_FF_MULTI=1
LR="--load_run 2026-12-07_16-49-01_go2w_pp_s1 --checkpoint model_9999.pt"
A=$(sed "s/--max_iterations 10000/--max_iterations 200/" tmp/pp_args.txt)
GRAM_FF_MULTI_TRACE=60 bash scripts/run_wfam.sh 0 go2w_ppmo_smoke 1 $A $LR >> $ST
echo "$(date -Is) started go2w_ppmo_smoke (T1 smoke, GPU0)" >> logs_console/PAUSED_FOR_USER.txt
sleep 60; while alive go2w_ppmo_smoke; do sleep 30; done
L=runs/_console/go2w_ppmo_smoke.log
tb=$(grep -a -c Traceback $L); last=$(grep -a "Learning iteration" $L | tail -1 | grep -o "[0-9]*/" | tr -d /)
bad=$(grep -a "Mean reward:" $L | awk '{v=$NF} v=="nan" || v=="inf" || v=="-inf" {n++} END {print n+0}')
mm=$(grep -a "\[FF\] MULTI it" $L | awk -F'mismatching env-steps ' '{s+=$2} END {print s+0}')
on=$(grep -a "\[FF\] MULTI it" $L | tail -100 | awk -F'per episode ' '{split($2,a,","); s+=a[1]; n++} END {if (n) printf "%.2f", s/n; else print "nan"}')
t0=$(grep -a "\[FF\] MULTI it" $L | tail -100 | awk -F'from step 0 ' '{split($2,a,","); s+=a[1]; n++} END {if (n) printf "%.2f", s/n; else print "nan"}')
rw=$(grep -a "Mean reward:" $L | awk 'NR==1||NR==50||NR==100||NR==150||NR==200{printf "%s ", $NF}')
echo "S8_T1_SMOKE last_it $last tb $tb nonfinite $bad mismatches $mm onsets/episode $on t0-faulted/episode $t0 rewards(1,50,100,150,200) $rw $(date +%m-%d_%H:%M)" >> $ST
ok=$(awk -v o="$on" 'BEGIN {print (o >= 2 && o <= 10) ? 1 : 0}')
if [ "$tb" != 0 ] || [ "$last" != 10199 ] || [ "$bad" != 0 ] || [ "$mm" != 0 ] || [ "$ok" != 1 ]; then echo "S8_T1_SMOKE_FAILED $(date +%m-%d_%H:%M)" >> $ST; exit 0; fi
A=$(sed "s/--max_iterations 10000/--max_iterations 5000/" tmp/pp_args.txt)
GRAM_SAVE_EVERY=2500 GRAM_FF_MULTI_TRACE=0 bash scripts/run_wfam.sh 0 go2w_ppmo_s1 12 $A $LR >> $ST
echo "$(date -Is) started go2w_ppmo_s1 (T1, GPU0)" >> logs_console/PAUSED_FOR_USER.txt
echo "S8_T1_TRAIN_START $(date +%m-%d_%H:%M)" >> $ST
unset GRAM_FAULT_FAMILY GRAM_FF_MODE GRAM_FF_MULTI
sleep 300; d=$(ls -d $RUNS/*_go2w_ppmo_s1 | tail -1)
until [ -f $d/model_12500.pt ] || ! alive go2w_ppmo_s1; do sleep 300; done
if [ -f $d/model_12500.pt ]; then sleep 60
  grep -q "^MO12k|" $SC/cm_models.txt || echo "MO12k|go2w_ppmo_s1|contextual_rl|full|model_12500.pt" >> $SC/cm_models.txt
  mk B2_MO12k B2_P20a MO12k; mk S3_MO12k S3_P20a MO12k; mk S3t0_MO12k S3_P20a MO12k t0; wk
  echo "S8_T1_QUEUED MO12k $(date +%m-%d_%H:%M)" >> $ST; fi
while alive go2w_ppmo_s1; do sleep 300; done; sleep 60
ck=$(basename $(ls $d/model_*.pt | sort -t_ -k2 -n | tail -1))
echo "S8_T1_TRAINED $ck tb=$(grep -a -c Traceback runs/_console/go2w_ppmo_s1.log) $(date +%m-%d_%H:%M)" >> $ST
grep -q "^MO15k|" $SC/cm_models.txt || echo "MO15k|go2w_ppmo_s1|contextual_rl|full|$ck" >> $SC/cm_models.txt
mk B2_MO15k B2_P20a MO15k; mk S3_MO15k S3_P20a MO15k; mk S3t0_MO15k S3_P20a MO15k t0; wk
echo "S8_T1_QUEUED MO15k $ck $(date +%m-%d_%H:%M)" >> $ST
until [ -f results/ca/B2_MO15k.json ] && [ -f results/ca/S3_MO15k.json ] && [ -f results/ca/S3t0_MO15k.json ] && [ -f results/ca/S3t0_P20a.json ]; do
  [ "$(cat results/ca/.fail/S3t0_MO15k 2>/dev/null || echo 0)" -ge 2 ] && break; sleep 120; done
echo "S8_T1_ALL_DONE $(date +%m-%d_%H:%M)" >> $ST
