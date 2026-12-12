#!/bin/bash
# 12-12 ¡ì7.59: start the baseline queue (q_main2.sh, gsl5.sh resumed) and qguard.sh only after all G1b arms incl. the lr-replay arm are launched
cd /data3/robotic_dog/lyy_ws/gram_innov; QS=results/p0/QUEUE_STATUS.txt; PL=logs_console/PAUSED_FOR_USER.txt
until grep -q "RUNNING G1B P1LR1\|FAILED G1B P1LR1" $QS; do sleep 60; done
nohup setsid bash scripts/cmap/q_main2.sh > logs_console/q_main2.out 2>&1 < /dev/null &
sleep 5; nohup setsid bash scripts/cmap/gsl5.sh > logs_console/gsl5b.out 2>&1 < /dev/null &
sleep 5; nohup setsid bash scripts/cmap/qguard.sh > logs_console/qguard2.out 2>&1 < /dev/null &
echo "$(date -Is) after_g1b: all G1b arms launched; started q_main2.sh (group-4/4b baselines, st() fixed), gsl5.sh (resume: demos kept, rebuild + smoke + 1500), qguard.sh" >> $PL
