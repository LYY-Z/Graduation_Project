#!/bin/bash
# 12-13 14:5x coordinator: eval-queue watchdog. Every 60 s: if eval lines are pending (no result json) and no eval process of ours runs
# (source.ca_eval / ca_rl_eval), count; after 15 min in a row write one STALL line to QUEUE_STATUS (with P1HOLD state and our
# trainings); a new STALL line only after the queue moved again. Read-only otherwise.
I=/data3/robotic_dog/lyy_ws/gram_innov; cd $I; QS=results/p0/QUEUE_STATUS.txt; JF=scripts/cmap/ca_jobs_d1c.txt; RD=results/ca
n=0; flagged=0
while true; do
  np=0; for id in $(cut -d"|" -f1 $JF); do [ -f $RD/$id.json ] || { np=1; break; }; done
  ne=$(ps -u robotic_dog -o args= | grep -v grep | grep -c "source.ca_eval\|ca_rl_eval.py")
  if [ $np = 1 ] && [ $ne = 0 ]; then n=$((n + 1)); else n=0; flagged=0; fi
  if [ $n -ge 15 ] && [ $flagged = 0 ]; then
    echo "$(date -Is) STALL eval queue: lines pending, no eval process for 15 min; P1HOLD $([ -f $RD/P1HOLD ] && echo set || echo absent); trainings $(ps -u robotic_dog -o args= | grep -v grep | grep source.train | grep -v timeout | grep -o 'run_name [^ ]*' | sort -u | cut -d' ' -f2 | tr '\n' ' ')" >> $QS
    flagged=1; fi
  sleep 60; done
