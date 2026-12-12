#!/bin/bash
# 12-12 §7.60 (replaces after_g1b.sh): after all G1b arms incl. the lr-replay arm are launched, start q_main3.sh (ordered queue:
# PLAINC, S2, S1 chain, GSL, then PLR PAN PARKOUR PHPC MAS MML) and qguard.sh.
cd /data3/robotic_dog/lyy_ws/gram_innov; QS=results/p0/QUEUE_STATUS.txt; PL=logs_console/PAUSED_FOR_USER.txt
until grep -q "RUNNING G1B P1LR1\|FAILED G1B P1LR1" $QS; do sleep 60; done
nohup setsid bash scripts/cmap/q_main3.sh > logs_console/q_main3.out 2>&1 < /dev/null &
sleep 5; nohup setsid bash scripts/cmap/qguard.sh > logs_console/qguard3.out 2>&1 < /dev/null &
echo "$(date -Is) after_g1b2: all G1b arms launched; started q_main3.sh (PLAINC, S2, S1 chain, GSL, then PLR PAN PARKOUR PHPC MAS MML) and qguard.sh" >> $PL
