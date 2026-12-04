#!/bin/bash
# 12-04 17:40 re-prioritised queue. GPU0: wide-mass fault baseline NOW (dec2 stopped), then its evals.
# GPU1: decctx2 finishes -> eval -> no-fault seeds 2,3.  Unseen-condition sweep (eval-only) runs alongside.
I=/data3/robotic_dog/lyy_ws/gram_innov; X=$I/scripts/evalx2.sh; SC=$I/scripts/x/sc_main.txt; SH=$I/scripts/x/sc_held.txt; L=$I/logs_console/chain_1204i.log
R=$I/runs/unitree_go2_custom; T=$I/scripts/run_code.sh; echo "start $(date -Is)" > $L
F=""; for i in $(seq 12); do F="$F --motor_fault_indices -1"; done; for i in $(seq 0 11); do F="$F --motor_fault_indices $i"; done
run_of() { ls $R | grep "_$1$" | tail -1; }
waitfor() { while [ ! -f $R/$(run_of $1)/model_14999.pt ]; do sleep 120; done; sleep 90; echo "$1 finished $(date -Is)" >> $L; }
( CODE=gram_group $T 0 gram_widefault_s1 14 --alg_name gram --id_context wide --num_envs 4096 --seed 1 $F >> $L
  $X 0 gram 2026-11-28_11-09-29_gram_fault_s1 held_gram_fault_s1 gram,zero,full $SH 2048
  $X 0 gram 2026-11-30_14-37-52_gram_fault_s3 held_gram_fault_s3 gram,zero,full $SH 2048
  waitfor gram_widefault_s1
  IDC=wide $X 0 gram $(run_of gram_widefault_s1) main_widefault_s1 gram,zero,full $SC 2048
  IDC=wide $X 0 gram $(run_of gram_widefault_s1) held_widefault_s1 gram,zero,full $SH 2048 ) &
( $X 1 gram 2026-11-26_22-44-37_gram_default_s1 held_gram_nofault_s1 gram,zero,full $SH 2048
  $X 1 gram 2026-11-28_11-09-29_gram_fault_s2 held_gram_fault_s2 gram,zero,full $SH 2048
  waitfor gram_decctx2_all_s1
  CODE=gram_dec CTXW=1 $X 1 gram $(run_of gram_decctx2_all_s1) main_decctx2_all_s1 gram,zero,full $SC 2048
  for s in 2 3; do
    CODE=gram_group $T 1 gram_nofault_s$s 14 --alg_name gram --id_context default --num_envs 4096 --seed $s >> $L; sleep 600
    waitfor gram_nofault_s$s
    $X 1 gram $(run_of gram_nofault_s$s) main_gram_nofault_s$s gram,zero,full $SC 2048
    $X 1 gram $(run_of gram_nofault_s$s) held_gram_nofault_s$s gram,zero,full $SH 2048
  done ) &
wait; echo "all done $(date -Is)" >> $L
