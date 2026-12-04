#!/bin/bash
# 12-04 evening: main line = wheel-leg redundancy. GPU0: Go2-W fault seed 2 then seed 3; GPU1: Go2-W no-fault s1 (already running).
# Each finished model is evaluated with the main, mechanism and two-fault suites.
I=/data3/robotic_dog/lyy_ws/gram_innov; W=$I/scripts/weval.sh; T=$I/scripts/run_innov_go2w.sh; L=$I/logs_console/chain_1204w.log
R=$I/runs/unitree_go2w_custom; echo "start $(date -Is)" > $L
F=""; for i in $(seq 16); do F="$F --motor_fault_indices -1"; done; for i in $(seq 0 15); do F="$F --motor_fault_indices $i"; done
A="--task Isaac-Velocity-Custom-Unitree-Go2W-v0 --alg_name gram --id_context default --num_envs 4096"
run_of() { ls $R | grep "_$1$" | tail -1; }
waitfor() { while [ ! -f $R/$(run_of $1)/model_14999.pt ]; do sleep 120; done; sleep 90; echo "$1 finished $(date -Is)" >> $L; }
suites() { for s in wmain wmech wmulti; do $W $1 go2w $(run_of $2) ${s}_$3 $I/scripts/w/sc_$s.txt 2048 gram,zero,full; done; }
( for s in 2 3; do
    $T 0 go2w_gram_fault_s$s 16 $A --seed $s $F >> $L; sleep 600
    waitfor go2w_gram_fault_s$s; suites 0 go2w_gram_fault_s$s wfault_s$s
  done ) &
( waitfor go2w_gram_nofault_s1; suites 1 go2w_gram_nofault_s1 wnofault_s1 ) &
wait; echo "all done $(date -Is)" >> $L
