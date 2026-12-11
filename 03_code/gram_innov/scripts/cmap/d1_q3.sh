#!/bin/bash
# 12-12 D1 (S7.53) launcher v3 (03:50: workers d1_worker2.sh, P1HOLD aware; replaces d1_q2.sh). Usage: bash d1_q2.sh <jobs_file> [max_hours 12]
# Slot count = OUR GPU processes on GPU g (lyy-env python running source.train / source.ca_eval / ca_rl_eval with
# CUDA_VISIBLE_DEVICES == g; same count as d1_worker2.sh), so idle worker loops (e.g. pshw1) do not take a slot.
# Every 5 min, per GPU: if count < 2 and fewer than 2 d1_worker loops on g -> start d1_worker2.sh g d1u<g>x<k> (logged).
# The workers themselves re-check before every job (race guard). Never stops anything. Ends when every job has a json.
I=/data3/robotic_dog/lyy_ws/gram_innov; SC=$I/scripts/cmap; PL=$I/logs_console/PAUSED_FOR_USER.txt; J=$1; H=${2:-12}
cd $I; t0=$(date +%s)
echo "$(date -Is) D1 (S7.53) started d1_q2.sh $J (launcher only; workers d1_worker2.sh d1u<g>x<k>; at most 2 of our GPU processes per GPU)" >> $PL
ours() { D1_OURS_ONLY=1 bash $SC/d1_worker2.sh $1 count /dev/null; }
loops() { ps -u robotic_dog -o args= | grep -v grep | grep -o "d1_worker2.sh $1 d1u[^ ]*" | sort -u | wc -l; }
left() { local n=0; for id in $(grep -v '^#' $J | cut -d'|' -f1); do [ -f results/ca/$id.json ] || n=$((n+1)); done; echo $n; }
while [ $(left) -gt 0 ] && [ $(( $(date +%s) - t0 )) -lt $(( H * 3600 )) ]; do
  for g in 0 1; do
    if [ ! -f results/ca/P1HOLD ] && [ $(ours $g) -lt 2 ] && [ $(loops $g) -lt 2 ]; then
      k=0; while ps -u robotic_dog -o args= | grep -v grep | grep -q "d1_worker2.sh $g d1u${g}x$k "; do k=$((k+1)); done
      setsid nohup bash $SC/d1_worker2.sh $g d1u${g}x$k $J > /dev/null 2>&1 < /dev/null &
      sleep 2; echo "$(date -Is) D1 (S7.53) started d1_worker2.sh $g d1u${g}x$k $J (pid $!)" >> $PL
      sleep 120; echo "$(date -Is) D1 (S7.53) GPU $g: $(ours $g) of our GPU processes after start" >> $PL
    fi
  done
  sleep 300
done
echo "$(date -Is) D1 (S7.53) d1_q2.sh $J ended (jobs left $(left))" >> $PL
