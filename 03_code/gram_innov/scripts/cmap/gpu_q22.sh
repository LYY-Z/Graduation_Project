#!/bin/bash
# 12-10 ~20:50 server time, coordinator rule (C) short before long: evals of the it-2500 (and it-5000) checkpoints, no training.
#   PHS25 (pphpshare model_2500 = PLR's base recipe, shared actor) now: B2 + D720b + D720a.
#   RJM / RJA / PLR: when model_2500.pt appears -> key <K>25 (B2 + D720b + D720a); when model_5000.pt appears -> D720b + D720a
#   for <K>50 (gpu_q15 already queues B2/S3/S3t0/B2t0 for <K>50). Eval prefixes as gpu_q15 (RJM/RJA W_MASK_ACTION=1, PLR GRAM_LEGSHARE=1).
# Status lines S72_*.
I=/data3/robotic_dog/lyy_ws/gram_innov; RUNS=$I/runs/unitree_go2w_custom; SC=$I/scripts/cmap; ST=$I/logs_console/sp_status.log; J=$SC/ca_jobs_ppshare.txt
cd $I
add() { grep -q "^${1%%|*}|" $J || echo "$1" >> $J; }
wk() { ps -u robotic_dog -o args= | grep -v grep | grep -q "ca_worker.sh 1 pshw1 " || \
         setsid nohup bash $SC/ca_worker.sh 1 pshw1 $J > /dev/null 2>&1 < /dev/null & }
q() {   # q <key> <tag> <ckpt> <alg> <prefix> <with B2: 1/0>
  local K=$1 PF="$5 "
  grep -q "^$K|" $SC/cm_models.txt || echo "$K|$2|$4|full|$3" >> $SC/cm_models.txt
  if [ "$6" = 1 ]; then l=$(grep -h "^B2_PP|" $SC/*.txt | head -1)
    add "$(echo "$l" | awk -F'|' -v id="B2_$K" -v m="$K" -v pf="$PF" 'BEGIN{OFS="|"} {$1=id; $3=m; $5=pf $5; print}')"; fi
  add "${K}_D720b|ca|$K|4096|${PF}W_DMASK=grp:8+12;9+13;10+14;11+15 W_ONSET=250 W_MASK_SEED=11||full"
  add "${K}_D720a|ca|$K|4096|${PF}W_DMASK=grp:4+8;5+9;6+10;7+11 W_ONSET=250 W_MASK_SEED=11||full"
  echo "S72_QUEUED $K $2 $3 $(date +%m-%d_%H:%M)" >> $ST; wk; }
[ "${1:-}" = run ] || { echo "dry: PHS25 in cm_models $(grep -c '^PHS25|' $SC/cm_models.txt); B2_PP line $(grep -h '^B2_PP|' $SC/*.txt | head -1 | cut -c1-80)"; exit 0; }
q PHS25 go2w_pphpshare_s1 model_2500.pt contextual_rl "" 1
done25=""; done50=""
while true; do
  for x in "RJM go2w_rjm_s1 domain_rand W_MASK_ACTION=1" "RJA go2w_rja_s1 domain_rand W_MASK_ACTION=1" "PLR go2w_plr_s1 contextual_rl GRAM_LEGSHARE=1"; do
    set -- $x; d=$(ls -d $RUNS/*_$2 2>/dev/null | tail -1); [ -n "$d" ] || continue
    if [ -f $d/model_2500.pt ] && ! echo "$done25" | grep -q " $1"; then sleep 60; q ${1}25 $2 model_2500.pt $3 "$4" 1; done25="$done25 $1"; fi
    if [ -f $d/model_5000.pt ] && ! echo "$done50" | grep -q " $1"; then sleep 60; q ${1}50 $2 model_5000.pt $3 "$4" 0; done50="$done50 $1"; fi
  done
  [ "$(echo $done50 | wc -w)" = 3 ] && break
  sleep 300
done
echo "S72_END $(date +%m-%d_%H:%M)" >> $ST
