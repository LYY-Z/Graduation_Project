#!/bin/bash
# 12-12 09:25 diagnostic (诊断，不参与 G1 判定; coordinator): method s1 (P1M1) and control s1 (P1C1) at model_15000 / model_15500 on the
# 10 teacher combinations (p1b_jobs.py tc lines, ids P1TD<it>_<k>_<KEY>, explicit --checkpoint). Waits until the control seed 2 has
# started (must not delay it), then writes scripts/cmap/ca_jobs_g1diag.txt and starts one g1_worker.sh (g1d) on it.
I=/data3/robotic_dog/lyy_ws/gram_innov; cd $I; J=scripts/cmap/ca_jobs_g1diag.txt; PL=logs_console/PAUSED_FOR_USER.txt
PY=/data3/robotic_dog/lyy_ws/gram_compatibility/envs/lyy_gram_smoke_py311/bin/python
until grep -q "S98_START go2w_p1c_s2" logs_console/sp_status.log; do sleep 30; done
{ for it in 15000 15500; do for K in P1M1 P1C1; do $PY scripts/cmap/p1b_jobs.py tc $K model_$it.pt | sed "s/^P1TW_/P1TD${it}_/"; done; done; } > $J
touch results/ca/G1_LAST
nohup bash scripts/cmap/g1_worker.sh g1d $J > logs_console/g1_worker_d.out 2>&1 &
echo "$(date -Is) diag_qwait: C2 started; $(grep -c . $J) diagnostic lines in $J; started g1_worker.sh g1d pid $!" >> $PL
