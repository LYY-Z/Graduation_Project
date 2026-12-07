#!/bin/bash
# 12-07 step 4: after all specialist evaluations are done -> rebuild the step-4 table (results/ca/ca_s3.md, specialist column filled)
# and record clips "specialist vs generalist (M4 s1) on the same configuration, motors dead from t=0" (scripts/cmap/sc_sp1207.txt).
I=/data3/robotic_dog/lyy_ws/gram_innov; PY=/data3/robotic_dog/lyy_ws/gram_compatibility/envs/lyy_gram_smoke_py311/bin/python
ST=$I/logs_console/sp_status.log; cd $I
# 16:35 restart: switch jobs fixed (ca_eval.py deepcopy of iterator attributes) and rerun with the delay sweep, plus SC<k>_<model>
# (M2/M4 on the same configuration and robots) -> wait for 14 SP + 28 SC results, or until those jobs failed twice.
nres() { ls results/ca/SP?_t0.json results/ca/SP?_sw.json results/ca/SC?_M*.json 2>/dev/null | wc -l; }
nfail() { for f in results/ca/.fail/SP?_sw results/ca/.fail/SC?_M*; do [ -f $f ] && [ $(cat $f) -ge 2 ] && echo $f; done 2>/dev/null | wc -l; }
until [ $(( $(nres) + $(nfail) )) -ge 42 ]; do sleep 120; done
$PY scripts/cmap/ca_s3_table.py results/ca results/ca/groups_B2S.json 2>&1 | grep -v Warn > results/ca/ca_s3.md
$PY scripts/cmap/ca_sp.py results/ca 2>&1 | grep -v Warn > results/ca/ca_sp.md
echo "SP_TABLE_DONE $(date +%m-%d_%H:%M)" >> $ST
J=scripts/cmap/rec_sp_jobs.txt
{ echo "# label|policy|alg|mode|scenario names (sc_sp1207.txt)"
  for k in a c d e f; do
    nm=$(grep "^sp_${k}_" scripts/cmap/sc_sp1207.txt | cut -d'|' -f1 | tr -d ' ')
    echo "SP${k}|go2w_sp_${k}|domain_rand|gram|$nm"
  done
  echo "M4|wfam|gram|gram|$(grep '^sp_' scripts/cmap/sc_sp1207.txt | cut -d'|' -f1 | tr -d ' ' | paste -sd,)"
} > $J
SCEN=$I/scripts/cmap/sc_sp1207.txt bash scripts/cmap/rec_v1207.sh $I/$J
echo "SP_CLIPS_DONE $(date +%m-%d_%H:%M)" >> $ST
