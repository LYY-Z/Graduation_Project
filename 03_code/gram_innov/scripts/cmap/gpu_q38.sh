#!/bin/bash
# 12-11 ~19:00 coordinator: final checkpoints of RJAm (go2w_rjam_s1 model_9999) and MOE100c (model_19999).
# No training. Pre-adds the RJAm100 eval job lines WITH explicit --checkpoint model_9999.pt (rule from 12-11 17:00)
# as soon as model_9999.pt exists and the run has ended, before gpu_q29 would add its own lines (its add() skips
# existing ids). MOE200_* evals are run by gpu_q28 with the explicit exported TorchScript path.
# Then waits for all 12 result files, runs ckcheck.py and writes the readout to results/ca/final_rjam_moe.md.
# Status lines S91_*. Usage: bash gpu_q38.sh
I=/data3/robotic_dog/lyy_ws/gram_innov; SC=$I/scripts/cmap; ST=$I/logs_console/sp_status.log; J=$SC/ca_jobs_ppshare.txt
PL=$I/logs_console/PAUSED_FOR_USER.txt; PY=/data3/robotic_dog/lyy_ws/gram_compatibility/envs/lyy_gram_smoke_py311/bin/python
cd $I; T=go2w_rjam_s1; d=$(ls -d $I/runs/unitree_go2w_custom/*_$T | tail -1)
alive() { ps -u robotic_dog -o args= | grep -v grep | grep -q -- "--run_name $1 "; }
add() { grep -q "^${1%%|*}|" $J || echo "$1" >> $J; }
echo "S91_WAIT RJAm model_9999 + MOE200 $(date +%m-%d_%H:%M)" >> $ST
echo "$(date -Is) started gpu_q38.sh (waiter only, no training: queue RJAm100 evals with explicit --checkpoint, ckcheck)" >> $PL
until [ -f $d/model_9999.pt ] && ! alive $T; do alive $T || [ -f $d/model_9999.pt ] || { echo "S91_RJAM_ENDED_WITHOUT_9999 $(date +%m-%d_%H:%M)" >> $ST; break; }; sleep 10; done
if [ -f $d/model_9999.pt ]; then
  grep -q "^RJAm100|" $SC/cm_models.txt || echo "RJAm100|$T|domain_rand|full|model_9999.pt" >> $SC/cm_models.txt
  for s in B2 S3 S3t0 B2t0; do l=$(grep "^${s}_RJAm50|" $J | head -1)
    add "$(echo "$l" | awk -F'|' 'BEGIN{OFS="|"} {sub(/RJAm50/,"RJAm100",$1); $3="RJAm100"; $6=$6" --checkpoint model_9999.pt"; print}')"; done
  for s in D720b D720a; do l=$(grep "^RJAm25_${s}|" $J | head -1)
    add "$(echo "$l" | awk -F'|' 'BEGIN{OFS="|"} {sub(/RJAm25/,"RJAm100",$1); $3="RJAm100"; $6=$6" --checkpoint model_9999.pt"; print}')"; done
  echo "S91_QUEUED RJAm100 (6 lines, --checkpoint model_9999.pt) $(date +%m-%d_%H:%M)" >> $ST
fi
F="B2_RJAm100 S3_RJAm100 S3t0_RJAm100 B2t0_RJAm100 RJAm100_D720b RJAm100_D720a MOE200_B2 MOE200_D720b MOE200_D720a MOE200_S3 MOE200_S3t0 MOE200_B2t0"
t0=$(date +%s)
while :; do n=0; for f in $F; do [ -f results/ca/$f.json ] && n=$((n+1)); done; [ $n = 12 ] && break
  [ $(( $(date +%s) - t0 )) -gt 21600 ] && { echo "S91_TIMEOUT $n/12 $(date +%m-%d_%H:%M)" >> $ST; break; }; sleep 60; done
O=results/ca/final_rjam_moe.md
{ echo "# final RJAm100 / MOE200 readout $(date +%m-%d_%H:%M)"; for f in $F; do echo "$f $(python3 -c "import json; print(json.load(open('results/ca/$f.json')).get('checkpoint','?')[-70:])" 2>&1)"; done
  for f in MOE200_B2 MOE200_D720b MOE200_D720a MOE200_S3 MOE200_S3t0 MOE200_B2t0; do echo "$f $(grep -a 'MoE-FT TorchScript policy' logs_console/ca/$f.log | head -1 | grep -o 'moeft_moe100c_x[0-9a-z]*\|exported/policy.pt' | tr '\n' ' ')"; done
  python3 $SC/ckcheck.py 2>&1 | head -1
  $PY $SC/ca_tch.py results/ca results/ca/groups_B2.json PHS100 PHP100 RJMm100 RJAm100 2>&1 | grep -v Warn | grep "^|"; } > $O 2>&1
echo "S91_END $O $(date +%m-%d_%H:%M)" >> $ST
