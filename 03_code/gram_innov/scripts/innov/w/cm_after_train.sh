#!/bin/bash
# (12-06) When both training slots have exited, start one extra eval worker per GPU so both GPUs stay loaded.
I=/data3/robotic_dog/lyy_ws/gram_innov; cd $I
echo "after_train watcher start $(date -Is)" >> logs_console/cmap_status.log
while ps -u $(id -u) -o args= | grep -v grep | grep -q cm_train.sh; do sleep 300; done
echo "after_train: training slots gone, adding workers $(date -Is)" >> logs_console/cmap_status.log
scripts/cmap/cm_chain.sh "0:1 1:1" "" d >> logs_console/cmap_status.log 2>&1
