#!/bin/bash
# 12-12 (coordinator 06:40): builds scripts/cmap/ca_jobs_g1.txt for g1_worker.sh as the batch-1 models get registered in cm_models.txt
# (key written by gpu_q45/gpu_q46 only if model_15996.pt exists). Order: P1-11 s3 (P1M3) teacher combos + dev first once it exists;
# then teacher combinations of P1M1 P1C1 P1X1 P1M2, then their development-set lines. Rebuilt every 2 min (atomic mv); creates
# results/ca/G1_LAST once P1M3 is in. Ends then.
I=/data3/robotic_dog/lyy_ws/gram_innov; cd $I; J=scripts/cmap/ca_jobs_g1.txt; PL=logs_console/PAUSED_FOR_USER.txt
PY=/data3/robotic_dog/lyy_ws/gram_compatibility/envs/lyy_gram_smoke_py311/bin/python; CK=model_15996.pt
reg() { grep -q "^$1|.*|$CK$" scripts/cmap/cm_models.txt; }
last=""
for i in $(seq 1 300); do
  R=""; for k in P1M1 P1C1 P1X1 P1M2 P1M3; do reg $k && R="$R $k"; done
  if [ "$R" != "$last" ]; then
    { echo "# G1 evals (§7.54), rebuilt $(date -Is) for:$R"
      reg P1M3 && { $PY scripts/cmap/p1b_jobs.py tc P1M3 $CK; $PY scripts/cmap/p1b_jobs.py dev P1M3 $CK; }
      for k in P1M1 P1C1 P1X1 P1M2; do reg $k && $PY scripts/cmap/p1b_jobs.py tc $k $CK; done
      for k in P1M1 P1C1 P1X1 P1M2; do reg $k && $PY scripts/cmap/p1b_jobs.py dev $k $CK; done; true; } > $J.tmp; mv $J.tmp $J
    echo "$(date -Is) G1 job file rebuilt for:$R ($(grep -c -v '^#' $J) lines)" >> $PL; last=$R
  fi
  reg P1M3 && { touch results/ca/G1_LAST; echo "$(date -Is) g1_qwait ended (G1_LAST set)" >> $PL; exit 0; }
  sleep 120
done
