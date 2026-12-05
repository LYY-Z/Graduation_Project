#!/bin/bash
# Capability map (12-05): start job workers.  Usage: cm_chain.sh "<gpu>:<n> [<gpu>:<n> ...]" [tag]
# e.g. cm_chain.sh "0:2 1:3" a   -> workers a0_0 a0_1 on GPU0 and a1_0..a1_2 on GPU1, all reading scripts/cmap/cm_jobs.txt.
# Workers skip finished jobs (results/cmap/<model>/<suite>/<tag>.json), so the chain can be restarted at any time.
# Jobs of M0 (native DR, still training) become runnable when runs/.../model_9999.pt exists.
# Stop: touch results/cmap/STOP (workers finish their current job and exit); remove the file before restarting.
# Progress / failures: logs_console/cmap_status.log (one OK or FAILED line per job); per-job logs in logs_console/cmap/.
I=/data3/robotic_dog/lyy_ws/gram_innov; cd $I
SPEC=${1:-"0:2 1:3"}; TAG=${2:-a}
for gs in $SPEC; do g=${gs%%:*}; k=${gs##*:}
  for ((w=0; w<k; w++)); do
    setsid nohup scripts/cmap/cm_worker.sh $g ${TAG}${g}_$w scripts/cmap/cm_jobs.txt > /dev/null 2>&1 < /dev/null &
    sleep 20
  done
done
echo "started workers: $SPEC tag=$TAG $(date -Is)"
