#!/bin/bash
# Capability map unattended chain (12-06).  Usage: cm_chain.sh "<gpu>:<n> ..." "<gpu>[:wait_suffix] ..." [tag]
#   arg1: eval workers per GPU, e.g. "0:2 1:2"
#   arg2: training slots, e.g. "1 0:go2w_dr_nofault_s1" (GPU1 slot starts now; GPU0 slot waits until M0 training ends)
#   arg3: worker name tag
# Everything is started with setsid nohup (no tty, parent = init), so it survives closing the ssh session.
# All eval workers share ONE job list (scripts/cmap/cm_jobs.txt, top-down = priority), so a GPU never idles while
# the other still has work. Workers/trainers skip finished items, so the chain can be restarted at any time.
# Progress at a glance:  cat logs_console/QUEUE_STATUS.txt     Full log: logs_console/cmap_status.log
# Stop: touch results/cmap/STOP (eval workers), results/cmap/STOP_TRAIN (training slots, after the current training),
#       results/cmap/STOP_DAEMON; remove the files before restarting.
I=/data3/robotic_dog/lyy_ws/gram_innov; cd $I
WSPEC=${1-"0:2 1:2"}; TSPEC=${2:-""}; TAG=${3:-c}
for ts in $TSPEC; do g=${ts%%:*}; w=""; [ "$ts" != "$g" ] && w=${ts#*:}
  setsid nohup scripts/cmap/cm_train.sh $g t$g $w > /dev/null 2>&1 < /dev/null &
  sleep 5
done
for gs in $WSPEC; do g=${gs%%:*}; k=${gs##*:}
  for ((w=0; w<k; w++)); do
    setsid nohup scripts/cmap/cm_worker.sh $g ${TAG}${g}_$w scripts/cmap/cm_jobs.txt > /dev/null 2>&1 < /dev/null &
    sleep 20
  done
done
if ! ps -u $(id -u) -o args= | grep -v grep | grep -q cm_daemon.sh; then
  setsid nohup scripts/cmap/cm_daemon.sh > /dev/null 2>&1 < /dev/null &
fi
echo "started: workers=$WSPEC trainers=$TSPEC tag=$TAG $(date -Is)"
