#!/bin/bash
# 12-04 conductor queue: evaluate the two method runs when done, then train the decisive controls:
#   GPU0: wide-mass fault baseline (the "just widen DR" objection);  GPU1: no-fault baseline seeds 2,3 (headline rests on one seed).
I=/data3/robotic_dog/lyy_ws/gram_innov; X=$I/scripts/evalx2.sh; SC=$I/scripts/x/sc_main.txt; L=$I/logs_console/chain_1204h.log
R=$I/runs/unitree_go2_custom; T=$I/scripts/run_code.sh; echo "wait $(date -Is)" > $L
F=""; for i in $(seq 12); do F="$F --motor_fault_indices -1"; done; for i in $(seq 0 11); do F="$F --motor_fault_indices $i"; done
run_of() { ls $R | grep "_$1$" | tail -1; }
waitfor() { while [ ! -f $R/$(run_of $1)/model_14999.pt ]; do sleep 120; done; sleep 90; echo "$1 finished $(date -Is)" >> $L; }
( waitfor gram_dec2_all_s1
  CODE=gram_dec $X 0 gram $(run_of gram_dec2_all_s1) main_dec2_all_s1 gram,zero,full $SC 2048
  CODE=gram_group $T 0 gram_widefault_s1 14 --alg_name gram --id_context wide --num_envs 4096 --seed 1 $F >> $L; sleep 600
  waitfor gram_widefault_s1
  IDC=wide $X 0 gram $(run_of gram_widefault_s1) main_widefault_s1 gram,zero,full $SC 2048 ) &
( waitfor gram_decctx2_all_s1
  CODE=gram_dec CTXW=1 $X 1 gram $(run_of gram_decctx2_all_s1) main_decctx2_all_s1 gram,zero,full $SC 2048
  for s in 2 3; do
    CODE=gram_group $T 1 gram_nofault_s$s 14 --alg_name gram --id_context default --num_envs 4096 --seed $s >> $L; sleep 600
    waitfor gram_nofault_s$s
    $X 1 gram $(run_of gram_nofault_s$s) main_gram_nofault_s$s gram,zero,full $SC 2048
  done ) &
wait; echo "all done $(date -Is)" >> $L
