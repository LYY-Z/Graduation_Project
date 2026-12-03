#!/bin/bash
# 7.24 A: does fault-tolerance training make adaptive policies fragile to body-level non-fault changes? (eval only)
I=/data3/robotic_dog/lyy_ws/gram_innov; X=$I/scripts/evalx.sh; SC=$I/scripts/x/sc_body.txt; L=$I/logs_console/chain_1204b.log
R=$I/runs/unitree_go2_custom
for r in 2026-11-26_22-44-37_gram_default_s1 2026-11-28_11-09-29_gram_fault_s1 2026-11-28_11-09-29_gram_fault_s2 2026-11-30_14-37-52_gram_fault_s3; do
  [ -d $R/$r ] || { echo "missing $r" >> $L; exit 1; }; done
( $X 0 gram 2026-11-26_22-44-37_gram_default_s1 body_gram_nofault_s1 gram,zero,full $SC 2048
  $X 0 gram 2026-11-28_11-09-29_gram_fault_s1 body_gram_fault_s1 gram,zero,full $SC 2048
  echo "gpu0 lane done $(date -Is)" >> $L ) &
( while pgrep -f chain_1204a.sh > /dev/null; do sleep 60; done
  $X 1 gram 2026-11-28_11-09-29_gram_fault_s2 body_gram_fault_s2 gram,zero,full $SC 2048
  $X 1 gram 2026-11-30_14-37-52_gram_fault_s3 body_gram_fault_s3 gram,zero,full $SC 2048
  echo "gpu1 lane done $(date -Is)" >> $L ) &
wait; echo "all done $(date -Is)" >> $L
