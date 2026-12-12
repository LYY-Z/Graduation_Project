#!/bin/bash
# 12-12 08:10: trainings ahead of evals. g1_worker.sh removes P1HOLD when G1 is done; this re-sets it at once (5 s poll) and keeps it
# until gpu_q47 has started the last batch-1 training (S98_START go2w_p15tg_s1), then removes it (D1 workers resume: P1-5 evals first).
I=/data3/robotic_dog/lyy_ws/gram_innov; cd $I; RD=results/ca; PL=logs_console/PAUSED_FOR_USER.txt; ST=logs_console/sp_status.log
while [ -f $RD/G1EVAL ]; do sleep 5; done
touch $RD/P1HOLD; echo "$(date -Is) p1hold_keep: G1 evals done, P1HOLD re-set until the last P1-5 training has started" >> $PL
until grep -q "S98_START go2w_p15tg_s1" $ST; do sleep 20; done; sleep 60
rm -f $RD/P1HOLD; echo "$(date -Is) p1hold_keep: TG started, P1HOLD removed (D1 eval workers resume)" >> $PL
