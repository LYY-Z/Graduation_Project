#!/bin/bash
# 12-08 MoE-FT follow-up (unattended):
#  1. 10 min after moeft_s1 starts: record the measured iteration time (timing at 4096 envs) in sp_status.log (S6_MOE_TIMING)
#  2. when the training has ended and exported/policy.pt exists: evaluate with the TRUE fault status (mode moe) on B2 and S3
#     (same masks / onset / seed as the EXP-P rows) -> results/ca/MOE_B2.{json,npz}, MOE_S3.{json,npz}
I=/data3/robotic_dog/lyy_ws/gram_innov; W=/data3/robotic_dog/lyy_ws/moe_ws; ST=$I/logs_console/sp_status.log
alive() { ps -u robotic_dog -o args= | grep -v grep | grep -q -- "--run_name moeft_s1 "; }
until alive; do sleep 120; done
echo "S6_MOE_STARTED $(date +%m-%d_%H:%M)" >> $ST
sleep 600
echo "S6_MOE_TIMING $(date +%m-%d_%H:%M) $(grep -a -i "iteration time\|Learning iteration\|time elapsed\|ETA" $W/console/moeft_s1.log | tail -4 | tr -s ' ' | tr '\n' ';' | cut -c1-400)" >> $ST
while alive; do sleep 300; done
sleep 60
d=$(ls -d $W/logs/moe_ft_go2w/*_moeft_s1 | tail -1)
[ -f $d/exported/policy.pt ] || { echo "S6_MOE_FAILED no exported policy in $d $(date +%m-%d_%H:%M)" >> $ST; exit 1; }
echo "S6_MOE_TRAINED $d $(ls $d | grep -c model_) checkpoints $(date +%m-%d_%H:%M)" >> $ST
pick() { local g best=0 bu=999999 u; for g in 0 1; do u=$(nvidia-smi --query-gpu=memory.used --format=csv,noheader,nounits -i $g); [ $u -lt $bu ] && { bu=$u; best=$g; }; done; echo $best; }
for sp in B2 S3; do
  g=$(pick)
  SPEC=$sp EVAL_TIMEOUT=60m bash $W/moe_ft/moe_eval_smoke.sh $g $d $I/results/ca/MOE_$sp 4096 moe > $I/logs_console/ca/MOE_$sp.log 2>&1
  if [ -f $I/results/ca/MOE_$sp.json ]; then echo "OK MOE_$sp gpu$g $(date +%m-%d_%H:%M) | $(grep -h '^\[W\]' $I/logs_console/ca/MOE_$sp.log | tr '\n' ';' | cut -c1-120)" >> $I/logs_console/ca_status.log
  else echo "FAILED MOE_$sp gpu$g $(date +%m-%d_%H:%M) tb=$(grep -c Traceback $I/logs_console/ca/MOE_$sp.log)" >> $I/logs_console/ca_status.log; fi
done
echo "S6_MOE_ALL_DONE $(date +%m-%d_%H:%M)" >> $ST
