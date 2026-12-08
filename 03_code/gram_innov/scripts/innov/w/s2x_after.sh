#!/bin/bash
# 12-08 S2 extra (coordinator, added after the early look): single-actuator faults (each of the 16 actuators alone + none),
# 2048 robots, fault at 5 s and from t=0, true info, on S2's final model once s2_run.sh has registered MS5k. GPU1, one worker.
I=/data3/robotic_dog/lyy_ws/gram_innov; SC=$I/scripts/cmap; ST=$I/logs_console/sp_status.log; J=$SC/ca_jobs_s2x.txt
cd $I
until grep -q "^MS5k|" $SC/cm_models.txt; do sleep 120; done
G1="grp:;0;1;2;3;4;5;6;7;8;9;10;11;12;13;14;15"
grep -q "^S1A_MS5k|" $J || { echo "S1A_MS5k|ca|MS5k|2048|GRAM_LEGSHARE=1 W_DMASK=$G1 W_ONSET=250 W_MASK_SEED=11||full"
  echo "S1At0_MS5k|ca|MS5k|2048|GRAM_LEGSHARE=1 W_DMASK=$G1 W_ONSET=0 W_MASK_SEED=11||full"; } >> $J
ps -u robotic_dog -o args= | grep -v grep | grep -q "ca_worker.sh 1 s2xw1 " || \
  setsid nohup bash $SC/ca_worker.sh 1 s2xw1 $J > /dev/null 2>&1 < /dev/null &
echo "S7_S2X_QUEUED MS5k $(date +%m-%d_%H:%M)" >> $ST
until [ -f results/ca/S1A_MS5k.json ] && [ -f results/ca/S1At0_MS5k.json ]; do
  [ "$(cat results/ca/.fail/S1At0_MS5k 2>/dev/null || echo 0)" -ge 2 ] && break; sleep 120; done
echo "S7_S2X_ALL_DONE $(date +%m-%d_%H:%M)" >> $ST
