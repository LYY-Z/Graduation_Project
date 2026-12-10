#!/bin/bash
# 12-10 §7.35 low-priority trace evals: runs the jobs of scripts/cmap/tr_jobs.txt one at a time (ca_worker.sh on GPU1, worker id
# trw1, a one-line jobs file per job), each only when the main eval queue (ca_jobs_ppshare.txt) has no pending job (no result json,
# fewer than 2 failures) and no job lock. Re-reads tr_jobs.txt after every job (jobs can be appended later). Stop: touch tmp/trace/STOP.
I=/data3/robotic_dog/lyy_ws/gram_innov; SC=$I/scripts/cmap; RD=$I/results/ca; MJ=$SC/ca_jobs_ppshare.txt; TJ=$SC/tr_jobs.txt; ST=$I/logs_console/sp_status.log
cd $I; mkdir -p tmp/trace results/ca/trace
pend() { local id rest nf; while IFS='|' read -r id rest; do [ -z "$id" ] && continue; case "$id" in \#*) continue;; esac
    [ -f $RD/$id.json ] && continue; nf=$(cat $RD/.fail/$id 2>/dev/null || echo 0); [ "$nf" -ge 2 ] && continue; echo "$id"; done < $1; }
echo "S61_TR_START §7.35 trace evals (low priority) $(date +%m-%d_%H:%M)" >> $ST
while true; do
  [ -f tmp/trace/STOP ] && { echo "S61_TR_STOP $(date +%m-%d_%H:%M)" >> $ST; exit 0; }
  nxt=$(pend $TJ | head -1)
  [ -z "$nxt" ] && { sleep 120; continue; }
  if [ -n "$(pend $MJ | head -1)" ] || ls $RD/.lock/ 2>/dev/null | grep -q .; then sleep 60; continue; fi
  grep "^$nxt|" $TJ > tmp/trace/one.txt
  echo "S61_TR_RUN $nxt $(date +%m-%d_%H:%M)" >> $ST
  bash $SC/ca_worker.sh 1 trw1 tmp/trace/one.txt
  echo "S61_TR_END $nxt json $([ -f $RD/$nxt.json ] && echo yes || echo no) trace $(ls -la $RD/trace/$nxt.npz 2>/dev/null | awk '{print $5}') bytes $(date +%m-%d_%H:%M)" >> $ST
done
