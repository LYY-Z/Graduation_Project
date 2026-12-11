#!/bin/bash
# 12-11 P0 (§7.51) slot-aware launcher, eval only. Usage: bash p0_q.sh <jobs_file> [max_hours]
# Every 5 min: for GPU g in 0 1, used(g) = lyy-env python processes on g (nvidia-smi compute apps, cmdline has
# lyy_gram_smoke_py311) + ca_worker.sh processes for g (any owner agent) that have no python child right now.
# If used(g) <= 1 and none of OUR p0 workers runs on g -> start ca_worker.sh g p0w<g> <jobs_file> (ours; logged).
# Ends when every job id of the file has a result json or after max_hours (default 8). Never stops anything.
I=/data3/robotic_dog/lyy_ws/gram_innov; SC=$I/scripts/cmap; PL=$I/logs_console/PAUSED_FOR_USER.txt; J=$1; H=${2:-8}
cd $I; t0=$(date +%s)
echo "$(date -Is) P0 (S7.51) started p0_q.sh $J (launcher only; at most one p0 worker per GPU, only when used(g) <= 1)" >> $PL
underworker() { local p=$1 i; for i in 1 2 3 4 5 6; do p=$(ps -o ppid= -p $p 2>/dev/null | tr -d ' '); [ -z "$p" ] || [ "$p" -le 1 ] && return 1
    ps -o args= -p $p | grep -q "ca_worker.sh" && return 0; done; return 1; }
used() { local g=$1 n u
  # every ca_worker.sh for GPU g is one slot (running a job or about to start one) ...
  # (a running job forks a subshell with the same command line -> count distinct worker ids)
  n=$(ps -u robotic_dog -o args= | grep -v grep | grep -o "ca_worker.sh $g [^ ]*" | sort -u | wc -l)
  # ... plus every lyy-env python on GPU g that is not under a ca_worker (training runs, other agents' direct evals)
  u=$(nvidia-smi --query-gpu=uuid --format=csv,noheader -i $g)
  for p in $(nvidia-smi --query-compute-apps=pid,gpu_uuid --format=csv,noheader | grep "$u" | cut -d, -f1); do
    tr '\0' ' ' < /proc/$p/cmdline 2>/dev/null | grep -q lyy_gram_smoke_py311 || continue
    underworker $p || n=$((n+1)); done
  # reserve GPU1's slot for gpu_q39.sh's eval worker pshw1 (it starts without a slot check after its training ends)
  if [ $g = 1 ] && ps -u robotic_dog -o args= | grep -v grep | grep -q "gpu_q39.sh" && \
     ! ps -u robotic_dog -o args= | grep -v grep | grep -q "ca_worker.sh 1 pshw1 "; then n=$((n+1)); fi
  echo $n; }
left() { local n=0; for id in $(grep -v '^#' $J | cut -d'|' -f1); do [ -f results/ca/$id.json ] || n=$((n+1)); done; echo $n; }
while [ $(left) -gt 0 ] && [ $(( $(date +%s) - t0 )) -lt $(( H * 3600 )) ]; do
  for g in 0 1; do
    ps -u robotic_dog -o args= | grep -v grep | grep -q "ca_worker.sh $g p0w$g " && continue
    if [ $(used $g) -le 1 ]; then
      setsid nohup bash $SC/ca_worker.sh $g p0w$g $J > /dev/null 2>&1 < /dev/null &
      sleep 2; echo "$(date -Is) P0 (S7.51) started ca_worker.sh $g p0w$g $J (pid $!, used before $(used $g))" >> $PL
      sleep 200   # let it start its job before re-counting
    fi
  done
  sleep 300
done
echo "$(date -Is) P0 (S7.51) p0_q.sh $J ended (jobs left $(left))" >> $PL
