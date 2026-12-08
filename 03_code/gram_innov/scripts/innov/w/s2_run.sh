#!/bin/bash
# 12-08 S2 (coordinator's design): shared-leg actor (GRAM_LEGSHARE=1) in exactly the P1 mini-generalist setting
# (GRAM_FF_MODE=sets, the 8 equally likely sets incl. none, true info, seed 1, 4096 envs), 5000 it, go2w_minishare_s1.
# 12-08 12:05 coordinator "speed up": start NOW on GPU0 (P4 go2w_pphard_s1 is SIGSTOPped, pid 665890), save every 2500,
# evaluate model_2500 (early look) and the final model on GPU1 (one worker); SIGCONT P4 when S2's training has ended.
#  1. 200-it smoke go2w_minishare_smoke: must reach it 199 without Traceback with finite rewards, else stop (and resume P4).
#  2. go2w_minishare_s1, 5000 it.  3. S3 (fault at 5 s and from t=0), mode full, GRAM_LEGSHARE=1, at 2500 and final.
I=/data3/robotic_dog/lyy_ws/gram_innov; RUNS=$I/runs/unitree_go2w_custom; SC=$I/scripts/cmap; ST=$I/logs_console/sp_status.log; J=$SC/ca_jobs_s2.txt
P4PID=665890
cd $I
alive() { ps -u robotic_dog -o args= | grep -v grep | grep -q -- "--run_name $1 "; }
resume_p4() {
  if [ -d /proc/$P4PID ] && tr '\0' ' ' < /proc/$P4PID/cmdline | grep -q "run_name go2w_pphard_s1 " && [ "$(readlink /proc/$P4PID/cwd)" = "$I/code/gram_wfam" ]; then
    kill -CONT $P4PID; echo "$(date -Is) SIGCONT go2w_pphard_s1 pid $P4PID ($1)" >> logs_console/PAUSED_FOR_USER.txt
    echo "S7_P4_RESUMED $(date +%m-%d_%H:%M)" >> $ST; fi; }
wk() { ps -u robotic_dog -o args= | grep -v grep | grep -q "ca_worker.sh 1 s2w1 " || \
         setsid nohup bash $SC/ca_worker.sh 1 s2w1 $J > /dev/null 2>&1 < /dev/null & }
G="grp:;0+4+8+12;1+5+9+13;2+6+10+14;3+7+11+15;4+8;5+9;6+10;7+11;8+12;8+11;4+5;4+8+11;3+4+6+11"
q() {   # q <key> <ckpt>
  grep -q "^$1|" $SC/cm_models.txt || echo "$1|go2w_minishare_s1|contextual_rl|full|$2" >> $SC/cm_models.txt
  echo "S3_$1|ca|$1|4096|GRAM_LEGSHARE=1 W_DMASK=$G W_ONSET=250 W_MASK_SEED=11||full" >> $J
  echo "S3t0_$1|ca|$1|4096|GRAM_LEGSHARE=1 W_DMASK=$G W_ONSET=0 W_MASK_SEED=11||full" >> $J
  echo "S7_S2_QUEUED $1 $2 $(date +%m-%d_%H:%M)" >> $ST; wk; }
touch $J
# 12-08 11:58 restart after the smoke failure (validation path bug, fixed): P4 was resumed by the failure branch -> pause it again
if [ -d /proc/$P4PID ] && tr '\0' ' ' < /proc/$P4PID/cmdline | grep -q "run_name go2w_pphard_s1 " && [ "$(readlink /proc/$P4PID/cwd)" = "$I/code/gram_wfam" ]; then
  kill -STOP $P4PID; echo "$(date -Is) SIGSTOP go2w_pphard_s1 pid $P4PID again (S2 restarted after the smoke fix)" >> logs_console/PAUSED_FOR_USER.txt; echo "S7_P4_PAUSED $(date +%m-%d_%H:%M)" >> $ST; fi
[ "$(ps -u robotic_dog -o args= | grep -v grep | grep -c 'source.train .*--run_name go2w_minishare')" = 0 ] || exit 1
export GRAM_FAULT_FAMILY=1 GRAM_FF_MODE=sets GRAM_FF_SETS=";4+8;8+12;8+11;4+5;0+4+8+12;4+8+11;3+4+6+11" GRAM_LEGSHARE=1
A=$(sed "s/--max_iterations 10000/--max_iterations 200/" tmp/mini_args.txt)
bash scripts/run_wfam.sh 0 go2w_minishare_smoke 1 $A >> $ST
echo "$(date -Is) started go2w_minishare_smoke (S2 smoke, GPU0)" >> logs_console/PAUSED_FOR_USER.txt
sleep 60; while alive go2w_minishare_smoke; do sleep 20; done
L=runs/_console/go2w_minishare_smoke.log
tb=$(grep -a -c Traceback $L); last=$(grep -a "Learning iteration" $L | tail -1 | grep -o "[0-9]*/" | tr -d /)
bad=$(grep -a "Mean reward:" $L | awk '{v=$NF} v=="nan" || v=="inf" || v=="-inf" {n++} END {print n+0}')
rw=$(grep -a "Mean reward:" $L | awk 'NR==1||NR==50||NR==100||NR==150||NR==200{printf "%s ", $NF}')
ns=$(grep -a "Mean action noise std" $L | tail -1 | awk '{print $NF}')
echo "S7_S2_SMOKE last_it $last tb $tb nonfinite $bad rewards(1,50,100,150,200) $rw noise $ns $(date +%m-%d_%H:%M)" >> $ST
if [ "$tb" != 0 ] || [ "$last" != 199 ] || [ "$bad" != 0 ]; then echo "S7_S2_SMOKE_FAILED $(date +%m-%d_%H:%M)" >> $ST; resume_p4 "S2 smoke failed"; exit 0; fi
A=$(sed "s/--max_iterations 10000/--max_iterations 5000/" tmp/mini_args.txt)
GRAM_SAVE_EVERY=2500 bash scripts/run_wfam.sh 0 go2w_minishare_s1 10 $A >> $ST
echo "$(date -Is) started go2w_minishare_s1 (S2, GPU0)" >> logs_console/PAUSED_FOR_USER.txt
echo "S7_S2_TRAIN_START $(date +%m-%d_%H:%M)" >> $ST
unset GRAM_LEGSHARE GRAM_FF_MODE GRAM_FF_SETS GRAM_FAULT_FAMILY
sleep 120; d=$(ls -d $RUNS/*_go2w_minishare_s1 | tail -1)
until [ -f $d/model_2500.pt ] || ! alive go2w_minishare_s1; do sleep 120; done
[ -f $d/model_2500.pt ] && { sleep 30; q MS2k5 model_2500.pt; }
while alive go2w_minishare_s1; do sleep 120; done; sleep 30
resume_p4 "S2 training ended"
ck=$(basename $(ls $d/model_*.pt | sort -t_ -k2 -n | tail -1))
echo "S7_S2_TRAINED $ck tb=$(grep -a -c Traceback runs/_console/go2w_minishare_s1.log) $(date +%m-%d_%H:%M)" >> $ST
[ "$ck" != model_2500.pt ] && q MS5k $ck
until [ -f results/ca/S3_MS5k.json ] && [ -f results/ca/S3t0_MS5k.json ]; do
  [ "$(cat results/ca/.fail/S3_MS5k 2>/dev/null || echo 0)" -ge 2 ] && break; [ "$(cat results/ca/.fail/S3t0_MS5k 2>/dev/null || echo 0)" -ge 2 ] && break; sleep 120; done
echo "S7_S2_ALL_DONE $(date +%m-%d_%H:%M)" >> $ST
