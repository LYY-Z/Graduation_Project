#!/bin/bash
# 12-12 branch B (coordinator 03:45, order (a)/(b) first): when a specialist's final checkpoint is registered in cm_models.txt
# (key P1S<k>, written by gpu_q44b_p1.sh only if model_15996.pt exists), PREPEND its 4 gap / P1-12 job lines (p1_jobs.py) to the
# D1 job file, so the eval workers take them before the remaining report-only D1 lines. Checks every 2 min, ends when all 5 are in.
# Usage: bash p1_qwait.sh <jobs_file>
I=/data3/robotic_dog/lyy_ws/gram_innov; cd $I; J=$1; PL=logs_console/PAUSED_FOR_USER.txt
PY=/data3/robotic_dog/lyy_ws/gram_compatibility/envs/lyy_gram_smoke_py311/bin/python
done_=""
for i in $(seq 1 240); do
  for k in bFL aFL g m f; do
    case " $done_ " in *" $k "*) continue;; esac
    grep -q "^P1S$k|.*|model_15996.pt$" scripts/cmap/cm_models.txt || continue
    $PY scripts/cmap/p1_jobs.py model_15996.pt BBASEX model_14497.pt | grep "^P1G[WN]_${k}_" > tmp/p1q_$k.txt
    grep -v -F -f <(cut -d'|' -f1 tmp/p1q_$k.txt | sed 's/$/|/') $J > tmp/p1q_rest.txt
    cat tmp/p1q_$k.txt tmp/p1q_rest.txt > tmp/p1q_new.txt && mv tmp/p1q_new.txt $J
    echo "$(date -Is) P1 (branch B) queued $(wc -l < tmp/p1q_$k.txt) gap / P1-12 lines of P1S$k at the top of $J" >> $PL
    done_="$done_ $k"
  done
  [ $(echo $done_ | wc -w) -ge 5 ] && break
  sleep 120
done
echo "$(date -Is) P1 p1_qwait.sh ended (queued:$done_)" >> $PL
