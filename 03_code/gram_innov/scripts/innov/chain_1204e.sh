#!/bin/bash
# 7.24 A2: second method family (teacher-student / RMA-style, explicit identification) with vs without fault training.
I=/data3/robotic_dog/lyy_ws/gram_innov; X=$I/scripts/evalx.sh; SC=$I/scripts/x/sc_body.txt; L=$I/logs_console/chain_1204e.log
echo "wait $(date -Is)" > $L
while ! grep -q 'gpu0 lane done' $I/logs_console/chain_1204b.log 2>/dev/null; do sleep 60; done
( $X 0 contextual_rl 2026-11-26_22-44-36_contextual_rl_default_s1 body_ts_nofault_s1 gram,full $SC 2048
  $X 0 contextual_rl 2026-11-27_21-17-14_ctx_fault_known_s1 body_ts_fault_s1 gram,full $SC 2048
  echo "lane0 done $(date -Is)" >> $L ) &
( while ! grep -q 'gpu1 lane done' $I/logs_console/chain_1204b.log 2>/dev/null; do sleep 60; done
  $X 1 contextual_rl 2026-11-28_11-09-29_ctx_fault_known_s2_student body_ts_fault_s2 gram,full $SC 2048
  $X 1 contextual_rl 2026-11-30_14-30-52_ctx_fault_known_s3 body_ts_fault_s3 gram,full $SC 2048
  echo "lane1 done $(date -Is)" >> $L ) &
wait; echo "all done $(date -Is)" >> $L
