#!/bin/bash
# 12-13 S7.70: gate between the consistency check and the new-caliber dev set (coordinator item 5 -> 6).
# Waits until the consistency runner (pid $1, moe_w_run.sh moe_jobs_w_chk.txt) has exited, runs moe_b2_chk.py
# (exit 0 only if every B2 class rate and the tracking are within tolerance, same cmap_env, same groups);
# only then runs moe_w_run.sh on moe_jobs_w_dev.txt (one eval at a time, slot rule of d1_worker2). On FAIL: stop, no dev evals.
# Usage: nohup setsid bash moe_w_chain.sh <pid of the check runner> > logs_console/moe_w_chain.log 2>&1 &
set -u
I=/data3/robotic_dog/lyy_ws/gram_innov; PY=/data3/robotic_dog/lyy_ws/gram_compatibility/envs/lyy_gram_smoke_py311/bin/python
PL=$I/logs_console/PAUSED_FOR_USER.txt; cd $I
echo "$(date -Is) moe_w_chain.sh pid $$ start: waits for check runner pid $1, then gate moe_b2_chk.py, then dev set (no GPU use itself)" >> $PL
while kill -0 $1 2>/dev/null; do sleep 30; done
( unset PYTHONPATH PYTHONHOME; export PYTHONNOUSERSITE=1; $PY scripts/cmap/moe_b2_chk.py MOE200_B2 MOEW_MOE200_B2CHK > logs_console/moe_b2_chk.txt 2>&1 )
rc=$?
if [ $rc = 0 ]; then
  echo "$(date -Is) moe_w_chain.sh pid $$ gate PASS (logs_console/moe_b2_chk.txt) -> starting dev set runner" >> $PL
  bash scripts/cmap/moe_w_run.sh scripts/cmap/moe_jobs_w_dev.txt
  ( unset PYTHONPATH PYTHONHOME; export PYTHONNOUSERSITE=1; $PY scripts/cmap/moe_w_read.py --out results/p0/moe_w_read.json > logs_console/moe_w_read.txt 2>&1 )
  echo "$(date -Is) moe_w_chain.sh pid $$ dev set done, reader exit $? (logs_console/moe_w_read.txt)" >> $PL
else
  echo "$(date -Is) moe_w_chain.sh pid $$ gate FAIL rc $rc (logs_console/moe_b2_chk.txt) -> no dev evals" >> $PL
fi
