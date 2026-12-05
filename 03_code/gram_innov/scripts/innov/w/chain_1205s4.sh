#!/bin/bash
# 12-05: replacement seed go2w_gram_fault_s4 on GPU0, exact s2 recipe (chain_1204w.sh), then wmain/wmech/wmulti suites.
I=/data3/robotic_dog/lyy_ws/gram_innov; W=$I/scripts/weval.sh; T=$I/scripts/run_innov_go2w.sh; L=$I/logs_console/chain_1205s4.log
R=$I/runs/unitree_go2w_custom; echo "start $(date -Is)" > $L
F=""; for i in $(seq 16); do F="$F --motor_fault_indices -1"; done; for i in $(seq 0 15); do F="$F --motor_fault_indices $i"; done
A="--task Isaac-Velocity-Custom-Unitree-Go2W-v0 --alg_name gram --id_context default --num_envs 4096"
run_of() { ls $R | grep "_$1$" | tail -1; }
waitfor() { while [ ! -f $R/$(run_of $1)/model_14999.pt ]; do sleep 120; done; sleep 90; echo "$1 finished $(date -Is)" >> $L; }
suites() { for s in wmain wmech wmulti; do $W $1 go2w $(run_of $2) ${s}_$3 $I/scripts/w/sc_$s.txt 2048 gram,zero,full; done; }
$T 0 go2w_gram_fault_s4 16 $A --seed 4 $F >> $L; sleep 600
waitfor go2w_gram_fault_s4; suites 0 go2w_gram_fault_s4 wfault_s4
echo "all done $(date -Is)" >> $L
