#!/bin/bash
# 7.25 evaluation of the three new trainings as soon as each finishes; plus extra scenarios for baselines.
I=/data3/robotic_dog/lyy_ws/gram_innov; X=$I/scripts/evalx2.sh; SC=$I/scripts/x/sc_main.txt; L=$I/logs_console/chain_1204g.log
R=$I/runs/unitree_go2_custom; echo "wait $(date -Is)" > $L
run_of() { ls $R | grep "_$1$" | tail -1; }
waitfor() { while [ ! -f $R/$(run_of $1)/model_14999.pt ]; do sleep 120; done; sleep 60; echo "$1 finished $(date -Is)" >> $L; }
( for m in 2026-11-28_11-09-29_gram_fault_s1 2026-11-28_11-09-29_gram_fault_s2 2026-11-30_14-37-52_gram_fault_s3 2026-11-26_22-44-37_gram_default_s1; do
    $X 1 gram $m extra_${m##*_gram_} gram,zero,full $I/scripts/x/sc_extra.txt 2048; done
  echo "baseline extras done $(date -Is)" >> $L ) &
( waitfor gram_dec_all_s1;    CODE=gram_dec $X 0 gram $(run_of gram_dec_all_s1) main_dec_all_s1 gram,zero,full $SC 2048 ) &
( waitfor gram_decctx_all_s1; CODE=gram_dec CTXW=1 $X 0 gram $(run_of gram_decctx_all_s1) main_decctx_all_s1 gram,zero,full $SC 2048 ) &
( waitfor gram_widefault_s1;  IDC=wide $X 1 gram $(run_of gram_widefault_s1) main_widefault_s1 gram,zero,full $SC 2048 ) &
wait; echo "all done $(date -Is)" >> $L
