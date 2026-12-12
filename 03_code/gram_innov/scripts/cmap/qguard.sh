#!/bin/bash
# 12-12 21:20 §7.56: trainings were starved by the eval workers (eval workers restart back-to-back; q_main / gsl5 launchers only poll).
# Rule: while fewer of our trainings run than min(3, pipelines in tmp/qrun), set results/ca/P1HOLD (eval workers finish their current job
# but claim no new one); otherwise remove it. So up to 3 trainings run and >= 1 of our 4 GPU slots stays with the evals.
# Ends when tmp/qrun is empty and q_main / gsl5 have exited. Logs transitions to PAUSED.
I=/data3/robotic_dog/lyy_ws/gram_innov; cd $I; QD=tmp/qrun; H=results/ca/P1HOLD; PL=logs_console/PAUSED_FOR_USER.txt; s=""
while true; do
  q=$(ls $QD | wc -l); tr=$(ps -u robotic_dog -o args= | grep -v grep | grep "python -u -m source.train --run_name" | grep -v timeout | wc -l)
  want=$(( q < 3 ? q : 3 ))
  if [ $tr -lt $want ]; then [ -f $H ] || { touch $H; echo "$(date -Is) qguard: P1HOLD set ($tr trainings running, $q pipelines waiting/active)" >> $PL; }
  else [ -f $H ] && { rm -f $H; echo "$(date -Is) qguard: P1HOLD removed ($tr trainings running, $q pipelines)" >> $PL; }; fi
  if [ $q -eq 0 ] && ! ps -u robotic_dog -o args= | grep -v grep | grep -q "q_main.sh\|q_main2.sh\|q_main3.sh\|gsl5.sh"; then rm -f $H; echo "$(date -Is) qguard ended" >> $PL; exit 0; fi
  sleep 30; done
