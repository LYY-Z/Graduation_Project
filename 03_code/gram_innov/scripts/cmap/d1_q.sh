#!/bin/bash
# 12-12 D1 (§7.53) copy of p0_q.sh (workers d1w<g>), eval only. Usage: bash d1_q.sh <jobs_file> [max_hours]
# Every 5 min, for GPU g in 0 1 (idle worker loops of other agents use no GPU and are not counted).
# If used(g) < 2 (our d1 workers + other lyy python on g) -> start one more ca_worker.sh g d1w<g>x<k> (ours; logged); at most 2 per GPU.
# Ends when every job id of the file has a result json or after max_hours (default 8). Never stops anything.
I=/data3/robotic_dog/lyy_ws/gram_innov; SC=$I/scripts/cmap; PL=$I/logs_console/PAUSED_FOR_USER.txt; J=$1; H=${2:-8}
cd $I; t0=$(date +%s)
echo "$(date -Is) D1 (S7.53) started d1_q.sh $J (launcher only; workers d1w<g>x<k>; at most 2 lyy processes per GPU)" >> $PL
underworker() { local p=$1 i; for i in 1 2 3 4 5 6; do p=$(ps -o ppid= -p $p 2>/dev/null | tr -d ' '); [ -z "$p" ] || [ "$p" -le 1 ] && return 1
    ps -o args= -p $p | grep -q "ca_worker.sh" && return 0; done; return 1; }
inD1() { local p=$1 g=$2 i; for i in 1 2 3 4 5 6 7; do p=$(ps -o ppid= -p $p 2>/dev/null | tr -d ' '); [ -z "$p" ] || [ "$p" -le 1 ] && return 1
    ps -o args= -p $p | grep -q "ca_worker.sh $g d1w" && return 0; done; return 1; }
used() { local g=$1 n u   # 12-12 D1: slots = our d1 worker loops on GPU g + lyy-env python on g not under them (trainings, other agents)
  n=$(ps -u robotic_dog -o args= | grep -v grep | grep -o "ca_worker.sh $g d1w[^ ]*" | sort -u | wc -l)
  u=$(nvidia-smi --query-gpu=uuid --format=csv,noheader -i $g)
  for p in $(nvidia-smi --query-compute-apps=pid,gpu_uuid --format=csv,noheader | grep "$u" | cut -d, -f1); do
    tr '\0' ' ' < /proc/$p/cmdline 2>/dev/null | grep -q lyy_gram_smoke_py311 || continue
    inD1 $p $g || n=$((n+1)); done
  echo $n; }
left() { local n=0; for id in $(grep -v '^#' $J | cut -d'|' -f1); do [ -f results/ca/$id.json ] || n=$((n+1)); done; echo $n; }
while [ $(left) -gt 0 ] && [ $(( $(date +%s) - t0 )) -lt $(( H * 3600 )) ]; do
  for g in 0 1; do
    if [ $(used $g) -lt 2 ]; then
      k=0; while ps -u robotic_dog -o args= | grep -v grep | grep -q "ca_worker.sh $g d1w${g}x$k "; do k=$((k+1)); done
      setsid nohup bash $SC/ca_worker.sh $g d1w${g}x$k $J > /dev/null 2>&1 < /dev/null &
      sleep 2; echo "$(date -Is) D1 (S7.53) started ca_worker.sh $g d1w${g}x$k $J (pid $!, slots used now $(used $g) of 2)" >> $PL
      sleep 200   # let it start its job before re-counting
    fi
  done
  sleep 300
done
echo "$(date -Is) D1 (S7.53) d1_q.sh $J ended (jobs left $(left))" >> $PL
