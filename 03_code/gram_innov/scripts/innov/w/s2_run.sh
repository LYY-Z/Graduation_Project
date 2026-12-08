#!/bin/bash
# 12-08 S2 (coordinator's design): shared-leg actor (GRAM_LEGSHARE=1) in exactly the P1 mini-generalist setting
# (GRAM_FF_MODE=sets, the 8 equally likely sets incl. none, true info, seed 1, 4096 envs), 5000 it, go2w_minishare_s1.
# Waits for P6b2 (go2w_p6b2_s1) to end so that GPU0 has a free slot (max 2 of ours per GPU; one training only).
#  1. 200-it smoke go2w_minishare_smoke: must reach it 199 without Traceback with finite rewards, else stop.
#  2. go2w_minishare_s1, 5000 it.  3. Register MS5k; evaluate S3 (fault at 5 s and from t=0), mode full, GRAM_LEGSHARE=1.
I=/data3/robotic_dog/lyy_ws/gram_innov; RUNS=$I/runs/unitree_go2w_custom; SC=$I/scripts/cmap; ST=$I/logs_console/sp_status.log; J=$SC/ca_jobs_s2.txt
cd $I
alive() { ps -u robotic_dog -o args= | grep -v grep | grep -q -- "--run_name $1 "; }
export GRAM_FAULT_FAMILY=1 GRAM_FF_MODE=sets GRAM_FF_SETS=";4+8;8+12;8+11;4+5;0+4+8+12;4+8+11;3+4+6+11" GRAM_LEGSHARE=1
while alive go2w_p6b2_s1; do sleep 120; done
[ "$(ps -u robotic_dog -o args= | grep -v grep | grep -c 'source.train .*--run_name go2w_minishare')" = 0 ] || exit 1
A=$(sed "s/--max_iterations 10000/--max_iterations 200/" tmp/mini_args.txt)
bash scripts/run_wfam.sh 0 go2w_minishare_smoke 1 $A >> $ST
echo "$(date -Is) started go2w_minishare_smoke (S2 smoke, GPU0)" >> logs_console/PAUSED_FOR_USER.txt
sleep 60; while alive go2w_minishare_smoke; do sleep 30; done
L=runs/_console/go2w_minishare_smoke.log
tb=$(grep -a -c Traceback $L); last=$(grep -a "Learning iteration" $L | tail -1 | grep -o "[0-9]*/" | tr -d /)
bad=$(grep -a "Mean reward:" $L | awk '{v=$NF} v!=v+0 || v=="nan" || v=="inf" || v=="-inf" {n++} END {print n+0}')
rw=$(grep -a "Mean reward:" $L | awk 'NR==1||NR==50||NR==100||NR==150||NR==200{printf "%s ", $NF}')
ns=$(grep -a "Mean action noise std" $L | tail -1 | awk '{print $NF}')
echo "S7_S2_SMOKE last_it $last tb $tb nonfinite $bad rewards(1,50,100,150,200) $rw noise $ns $(date +%m-%d_%H:%M)" >> $ST
if [ "$tb" != 0 ] || [ "$last" != 199 ] || [ "$bad" != 0 ]; then echo "S7_S2_SMOKE_FAILED $(date +%m-%d_%H:%M)" >> $ST; exit 0; fi
A=$(sed "s/--max_iterations 10000/--max_iterations 5000/" tmp/mini_args.txt)
bash scripts/run_wfam.sh 0 go2w_minishare_s1 10 $A >> $ST
echo "$(date -Is) started go2w_minishare_s1 (S2, GPU0)" >> logs_console/PAUSED_FOR_USER.txt
echo "S7_S2_TRAIN_START $(date +%m-%d_%H:%M)" >> $ST
sleep 120; while alive go2w_minishare_s1; do sleep 300; done; sleep 60
d=$(ls -d $RUNS/*_go2w_minishare_s1 | tail -1); ck=$(basename $(ls $d/model_*.pt | sort -t_ -k2 -n | tail -1))
grep -q "^MS5k|" $SC/cm_models.txt || echo "MS5k|go2w_minishare_s1|contextual_rl|full|$ck" >> $SC/cm_models.txt
echo "S7_S2_TRAINED $ck tb=$(grep -a -c Traceback runs/_console/go2w_minishare_s1.log) $(date +%m-%d_%H:%M)" >> $ST
G="grp:;0+4+8+12;1+5+9+13;2+6+10+14;3+7+11+15;4+8;5+9;6+10;7+11;8+12;8+11;4+5;4+8+11;3+4+6+11"
{ echo "S3_MS5k|ca|MS5k|4096|GRAM_LEGSHARE=1 W_DMASK=$G W_ONSET=250 W_MASK_SEED=11||full"
  echo "S3t0_MS5k|ca|MS5k|4096|GRAM_LEGSHARE=1 W_DMASK=$G W_ONSET=0 W_MASK_SEED=11||full"; } > $J
unset GRAM_LEGSHARE GRAM_FF_MODE GRAM_FF_SETS GRAM_FAULT_FAMILY
for g in 0 1; do ps -u robotic_dog -o args= | grep -v grep | grep -q "ca_worker.sh $g s2w$g " || \
  setsid nohup bash $SC/ca_worker.sh $g s2w$g $J > /dev/null 2>&1 < /dev/null & done
until [ -f results/ca/S3_MS5k.json ] && [ -f results/ca/S3t0_MS5k.json ]; do
  [ "$(cat results/ca/.fail/S3_MS5k 2>/dev/null || echo 0)" -ge 2 ] && break; [ "$(cat results/ca/.fail/S3t0_MS5k 2>/dev/null || echo 0)" -ge 2 ] && break; sleep 120; done
echo "S7_S2_ALL_DONE $(date +%m-%d_%H:%M)" >> $ST
