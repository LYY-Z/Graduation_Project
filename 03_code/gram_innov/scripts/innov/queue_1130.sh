#!/bin/bash
# Server-side job queue (11-30). Runs without the chat session. One instance per GPU lane.
# Usage: queue_1130.sh <lane: gpu0|gpu1>
set -u
I=/data3/robotic_dog/lyy_ws/gram_innov; LOG=$I/logs_console/queue_$1.log; U=$I/runs/unitree_go2_custom
F=""; for i in $(seq 12); do F="$F --motor_fault_indices -1"; done; for m in $(seq 0 11); do F="$F --motor_fault_indices $m"; done
FW=""; for i in $(seq 16); do FW="$FW --motor_fault_indices -1"; done; for m in $(seq 0 15); do FW="$FW --motor_fault_indices $m"; done
say(){ echo "$(date -Is) $*" >> $LOG; }
waitfor(){ while pgrep -f "$1" >/dev/null; do sleep 60; done; }   # wait until no process matches
say "queue $1 start"
if [ "$1" = gpu0 ]; then
  waitfor "misattr_suite.sh 0"; say "misattr gpu0 done"
  $I/scripts/run_innov.sh 0 ctx_fault_known_s3 30 --alg_name contextual_rl --id_context default --num_envs 4096 --seed 3 $F >> $LOG 2>&1
  waitfor "run_name gram_group_s1 "; say "gram_group_s1 training ended"
  G=$(ls $U | grep "_gram_group_s1$"); $I/scripts/fault_eval_group.sh 0 gram_group $G gram_group_s1 full,zero,gram >> $LOG 2>&1; say "eval gram_group_s1 done"
  $I/scripts/run_innov_go2w.sh 0 go2w_gram_fault_s1 30 --task Isaac-Velocity-Custom-Unitree-Go2W-v0 --alg_name gram --id_context default --num_envs 4096 --seed 1 $FW >> $LOG 2>&1
  say "go2w fault training launched"
else
  waitfor "misattr_suite.sh 1"; say "misattr gpu1 done"
  $I/scripts/run_innov.sh 1 gram_fault_s3 30 --alg_name gram --id_context default --num_envs 4096 --seed 3 $F >> $LOG 2>&1
  waitfor "run_name gram_group_s2 "; say "gram_group_s2 training ended"
  G=$(ls $U | grep "_gram_group_s2$"); $I/scripts/fault_eval_group.sh 1 gram_group $G gram_group_s2 full,zero,gram >> $LOG 2>&1; say "eval gram_group_s2 done"
fi
say "queue $1 finished"
