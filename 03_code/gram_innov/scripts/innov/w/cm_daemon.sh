#!/bin/bash
# Capability map status/summary daemon (12-06). Usage: cm_daemon.sh
# Every 2 min: rewrite logs_console/QUEUE_STATUS.txt; when a new model x axis block has completed since the last summary,
# rerun cm_summ.py into results/capmap/summary/ (tables.md, gaps.md, cm_all.csv, figs/*.png) and log a SUMMARY line.
# Exits (after a final summary) when no worker and no training slot has been alive for two consecutive checks.
# Stop: touch results/cmap/STOP_DAEMON
set -u
I=/data3/robotic_dog/lyy_ws/gram_innov; PY=/data3/robotic_dog/lyy_ws/gram_compatibility/envs/lyy_gram_smoke_py311/bin/python
RD=$I/results/cmap; ST=$I/logs_console/cmap_status.log; SO=$I/results/capmap/summary; SC=$I/scripts/cmap
mkdir -p $SO; export PYTHONNOUSERSITE=1 MPLBACKEND=Agg; unset PYTHONPATH PYTHONHOME
echo "daemon start $(date -Is)" >> $ST
summ() {
  if ( cd $SC && timeout 15m $PY cm_summ.py $RD $SO > $SO/summ.log 2>&1 ); then
    cp $RD/.blocks_done $RD/.blocks_summarized
    echo "SUMMARY ok $(date +%m-%d_%H:%M) blocks=$(grep -c . $RD/.blocks_done) -> results/capmap/summary" >> $ST
    # 12-07: pre-registered verdicts (E1.1, E3.1), v2 axes, random-scenario search clustering
    for x in cm_verdict.py cm_impress.py cm_search.py; do
      ( cd $SC && timeout 10m $PY $x $RD $SO >> $SO/summ.log 2>&1 ) || echo "SUMMARY_PART FAILED $x $(date +%m-%d_%H:%M) | $(tail -1 $SO/summ.log | cut -c1-160)" >> $ST
    done
  else
    cp $RD/.blocks_done $RD/.blocks_summarized   # do not retry the same state in a loop
    echo "SUMMARY FAILED $(date +%m-%d_%H:%M) | $(tail -1 $SO/summ.log | cut -c1-200)" >> $ST
  fi; }
idle=0
while true; do
  [ -f $RD/STOP_DAEMON ] && { echo "daemon stop file seen $(date -Is)" >> $ST; exit 0; }
  timeout 120 $PY $SC/cm_qstatus.py > /dev/null 2>&1
  cmp -s $RD/.blocks_done $RD/.blocks_summarized || summ
  if ps -u $(id -u) -o args= | grep -v grep | grep -q -e cm_worker.sh -e cm_train.sh -e rl_worker.sh -e rl_train.sh; then idle=0; else idle=$((idle + 1)); fi
  if [ $idle -ge 2 ]; then summ; echo "daemon: no workers/trainers left, exit $(date -Is)" >> $ST
    timeout 120 $PY $SC/cm_qstatus.py > /dev/null 2>&1; exit 0; fi
  sleep 120
done
