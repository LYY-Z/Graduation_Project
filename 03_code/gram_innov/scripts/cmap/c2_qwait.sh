#!/bin/bash
# 12-12 09:15 G1 pre-failure step: when the P1-1 control seed 2 (key P1C2) is registered, write its 5 teacher-combination lines
# (then its 9 dev lines, report only) to scripts/cmap/ca_jobs_g1c2.txt and start one g1_worker.sh on that file (G1_LAST already set,
# so the worker ends when the file is done). Checks every 2 min.
I=/data3/robotic_dog/lyy_ws/gram_innov; cd $I; J=scripts/cmap/ca_jobs_g1c2.txt; PL=logs_console/PAUSED_FOR_USER.txt
PY=/data3/robotic_dog/lyy_ws/gram_compatibility/envs/lyy_gram_smoke_py311/bin/python
until grep -q "^P1C2|.*|model_15996.pt$" scripts/cmap/cm_models.txt; do sleep 120; done
{ $PY scripts/cmap/p1b_jobs.py tc P1C2 model_15996.pt; $PY scripts/cmap/p1b_jobs.py dev P1C2 model_15996.pt; } > $J
touch results/ca/G1_LAST
nohup bash scripts/cmap/g1_worker.sh g1c $J > logs_console/g1_worker_c.out 2>&1 &
echo "$(date -Is) c2_qwait: P1C2 registered; $(grep -c . $J) lines in $J; started g1_worker.sh g1c pid $!" >> $PL
