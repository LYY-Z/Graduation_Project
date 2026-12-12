#!/bin/bash
# 12-12 §7.59: eval workers restart back-to-back and take a freed slot between the 20-s polls of the G1b launcher, so G1b arms waited.
# Hold the eval workers (results/ca/P1HOLD: they finish the current job, claim no new one) while a G1b arm is waiting to launch:
# from now until the lr-replay arm (the last one) is RUNNING or FAILED. Logs set / release to PAUSED.
cd /data3/robotic_dog/lyy_ws/gram_innov; QS=results/p0/QUEUE_STATUS.txt; PL=logs_console/PAUSED_FOR_USER.txt; H=results/ca/P1HOLD
touch $H; echo "$(date -Is) g1b_hold: P1HOLD set until all G1b arms incl. go2w_p1lr_s1 are launched (eval workers were taking freed slots first)" >> $PL
until grep -q "RUNNING G1B P1LR1\|FAILED G1B P1LR1" $QS; do [ -f $H ] || touch $H; sleep 30; done
rm -f $H; echo "$(date -Is) g1b_hold: P1HOLD released (all G1b arms launched)" >> $PL
