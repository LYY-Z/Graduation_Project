#!/bin/bash
# 12-12 §7.58: keep the baseline training pipelines waiting (3 placeholders VE1-3 in tmp/qrun) until all 126 V-rho eval results exist
# (3 arms x 3 checkpoints x 14 lines), so that after the arms end all free GPU slots go to these evals (decisive experiment first).
# Safety cap 5 h; a FAILED arm in QUEUE_STATUS releases the hold at once. Logs to PAUSED / QUEUE_STATUS.
I=/data3/robotic_dog/lyy_ws/gram_innov; cd $I; QD=tmp/qrun; QS=results/p0/QUEUE_STATUS.txt; PL=logs_console/PAUSED_FOR_USER.txt
touch $QD/VE1 $QD/VE2 $QD/VE3; echo "$(date -Is) HOLD V-RHO-EVALS placeholders VE1-3: baseline pipelines wait until the 126 V-rho eval results exist" >> $QS
t0=$(date +%s)
while true; do
  n=$(ls results/ca | grep -E "^(G1W|G1D15000W|G1D15500W)_P1V(03|1|3)_[a-z0-9]+\.json$|^(P1TW|P1TD15000|P1TD15500)_[a-zA-Z]+_P1V(03|1|3)\.json$" | wc -l)
  [ $n -ge 126 ] && break; grep -q "FAILED V-RHO" $QS && break; [ $(( $(date +%s) - t0 )) -gt 18000 ] && break; sleep 120; done
rm -f $QD/VE1 $QD/VE2 $QD/VE3; echo "$(date -Is) RELEASED V-RHO-EVALS hold ($n of 126 V-rho eval results)" >> $QS
echo "$(date -Is) vr_evhold.sh released the baseline pipelines ($n of 126 V-rho eval results)" >> $PL
