#!/bin/bash
# 12-07 step 4: evaluate each specialist as soon as its training has finished (unattended, resumable).
# Per specialist x: (1) SPx_t0 = the specialist on its own configuration, dead from t=0 (2048 robots);
# (2) SPx_sw = M3 drives healthy until 5 s, the configuration dies at 5 s and the specialist takes over at that step
#     (oracle switch, mode sw; mode gram = M3 alone for reference). Jobs go to scripts/cmap/ca_jobs3.txt, run by ca_worker.sh on GPU1.
I=/data3/robotic_dog/lyy_ws/gram_innov; RUNS=$I/runs/unitree_go2w_custom; J=$I/scripts/cmap/ca_jobs3.txt; ST=$I/logs_console/sp_status.log
SPECS="a:4+8 b:8+12 c:8+11 d:4+5 e:0+4+8+12 f:4+8+11 g:3+4+6+11"; LAST=model_11498.pt
touch $J
while true; do
  left=0
  for sp in $SPECS; do
    k=${sp%%:*}; cfg=${sp#*:}; K=SP$k
    grep -q "^${K}_t0|" $J && continue
    left=1
    d=$(ls -d $RUNS/*_go2w_sp_$k 2>/dev/null | tail -1)
    [ -n "$d" ] && [ -f $d/$LAST ] || continue
    grep -q "^$K|" $I/scripts/cmap/cm_models.txt || echo "$K|go2w_sp_$k|domain_rand|gram|$LAST" >> $I/scripts/cmap/cm_models.txt
    echo "${K}_t0|ca|$K|2048|W_DMASK=grp:$cfg W_ONSET=0 W_MASK_SEED=11||gram" >> $J
    echo "${K}_sw|ca|M3|2048|W_DMASK=grp:$cfg W_ONSET=250 W_MASK_SEED=11 W_SWITCH_CK=$d/$LAST||gram,sw" >> $J
    echo "EVAL_QUEUED $K $(date +%m-%d_%H:%M)" >> $ST
    ps -u robotic_dog -o args= | grep -v grep | grep -q "ca_worker.sh 1 e1 " || \
      setsid nohup bash $I/scripts/cmap/ca_worker.sh 1 e1 $J > /dev/null 2>&1 < /dev/null &
  done
  [ $left = 0 ] && { echo "sp_eval all queued $(date -Is)" >> $ST; exit 0; }
  sleep 300
done
