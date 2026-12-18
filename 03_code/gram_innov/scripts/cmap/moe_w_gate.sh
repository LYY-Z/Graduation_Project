#!/bin/bash
# 12-13 S7.70 v2 (coordinator change 23:20): the MoE consistency check must not take a training slot.
# 1. wait until results/p0/QUEUE_STATUS.txt has "RUNNING G18 R18PH " or "FAILED G18 R18PH", and the same for R18LS
#    (patterns as g18b.sh uses them);
# 2. wait until tmp/g19b_ev_P19BS2.txt and tmp/g19b_ev_P19BS3.txt exist and results/ca/<id>.json exists for every id in them;
# 3. under flock on scripts/cmap/ca_jobs_d1c.txt.vrlock: move pending BLN_ lines (no json, no .lock dir = not running) from
#    ca_jobs_d1c.txt to tmp/ca_jobs_bln_parked_moe.txt (P19A and all other lines stay);
# 4. moe_w_run.sh moe_jobs_w_chk.txt -> moe_b2_chk.py gate -> (PASS only) moe_w_run.sh moe_jobs_w_dev.txt -> moe_w_read.py;
# 5. trap on EXIT / INT / TERM: restore the parked lines to ca_jobs_d1c.txt under the same flock (skip ids already present).
# Every step logged in PAUSED_FOR_USER.txt. Usage: nohup setsid bash moe_w_gate.sh > logs_console/moe_w_gate.log 2>&1 &
set -u
I=/data3/robotic_dog/lyy_ws/gram_innov; PY=/data3/robotic_dog/lyy_ws/gram_compatibility/envs/lyy_gram_smoke_py311/bin/python
cd $I; PL=logs_console/PAUSED_FOR_USER.txt; QS=results/p0/QUEUE_STATUS.txt; Q=scripts/cmap/ca_jobs_d1c.txt; PK=tmp/ca_jobs_bln_parked_moe.txt
log() { echo "$(date -Is) moe_w_gate.sh pid $$ $*" >> $PL; }
PARKED=0
restore() {
  [ $PARKED = 1 ] && [ -f $PK ] || return 0
  ( flock 8
    n=0; while IFS= read -r l || [ -n "$l" ]; do id=${l%%|*}; [ -z "$id" ] && continue
      grep -q "^$id|" $Q || { echo "$l" >> $Q; n=$((n+1)); }; done < $PK
    echo $n > $PK.restored_n ) 8>$Q.vrlock
  log "restored $(cat $PK.restored_n) parked BLN lines to $Q (ids already present skipped); parked copy kept as $PK.restored"
  mv $PK $PK.restored; PARKED=0; }
trap 'restore' EXIT
trap 'log "signal received, exiting"; exit 1' INT TERM
log "start (S7.70 v3): waits for G18 R18LS running and all 19-B eval lines done, then parks BLN lines, then MoE check/gate/dev"
until grep -q "RUNNING G18 R18LS \|FAILED G18 R18LS" $QS 2>/dev/null; do sleep 60; done   # 12-13 23:5x: R18PH held, gate = R18LS only
log "G18 condition met: $(grep -h 'RUNNING G18 R18PH \|FAILED G18 R18PH\|RUNNING G18 R18LS \|FAILED G18 R18LS' $QS | cut -c1-60 | tr '\n' ';')"
while true; do
  left=-1
  if [ -f tmp/g19b_ev_P19BS2.txt ] && [ -f tmp/g19b_ev_P19BS3.txt ]; then
    left=0; for id in $(cat tmp/g19b_ev_P19BS2.txt tmp/g19b_ev_P19BS3.txt | grep -v '^#' | cut -d'|' -f1); do [ -f results/ca/$id.json ] || left=$((left+1)); done
  fi
  [ $left = 0 ] && break; sleep 60
done
log "19-B eval condition met: all $(cat tmp/g19b_ev_P19BS2.txt tmp/g19b_ev_P19BS3.txt | grep -v '^#' | grep -c .) ids in tmp/g19b_ev_P19BS{2,3}.txt have results/ca/<id>.json"
PARKED=1
( flock 8
  : > $PK.tmp; : > $Q.keep
  while IFS= read -r l || [ -n "$l" ]; do id=${l%%|*}
    if [[ "$id" == BLN_* ]] && [ ! -f results/ca/$id.json ] && [ ! -d results/ca/.lock/$id ]; then echo "$l" >> $PK.tmp; else echo "$l" >> $Q.keep; fi
  done < $Q
  cat $Q.keep > $Q; rm -f $Q.keep; mv $PK.tmp $PK ) 8>$Q.vrlock
PARKED=1
log "parked $(grep -c . $PK) pending BLN lines from $Q into $PK (under flock $Q.vrlock); $(grep -c '^P19A' $Q) P19A lines stay"
bash scripts/cmap/moe_w_run.sh scripts/cmap/moe_jobs_w_chk.txt
( unset PYTHONPATH PYTHONHOME; export PYTHONNOUSERSITE=1; $PY scripts/cmap/moe_b2_chk.py MOE200_B2 MOEW_MOE200_B2CHK > logs_console/moe_b2_chk.txt 2>&1 )
rc=$?
if [ $rc = 0 ]; then
  log "consistency gate PASS (logs_console/moe_b2_chk.txt) -> dev set"
  bash scripts/cmap/moe_w_run.sh scripts/cmap/moe_jobs_w_dev.txt
  ( unset PYTHONPATH PYTHONHOME; export PYTHONNOUSERSITE=1; $PY scripts/cmap/moe_w_read.py --out results/p0/moe_w_read.json > logs_console/moe_w_read.txt 2>&1 )
  log "dev set done, reader exit $? (logs_console/moe_w_read.txt, results/p0/moe_w_read.json)"
else
  log "consistency gate FAIL rc $rc (logs_console/moe_b2_chk.txt) -> no dev evals"
fi
log "end"
