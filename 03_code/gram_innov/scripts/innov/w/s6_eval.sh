#!/bin/bash
# 12-08 step 6 (unattended): evaluate every checkpoint of the step-6 runs as soon as it exists (2 min old), true info where relevant.
#  PW5k/PW10k/PW15k go2w_ppw15_s1 (1024-512-256) B2+S3 full (12-08 00:10: deadline relaxed, wide run goes to 15000)
#  GK          go2w_gk2_s1 (P3, GRAM + kdead from M4 s1) final, B2+S3 modes gram,zero,full;  PH go2w_pphard_s1 (P4) final, B2+S3 full
#  P20a/P20b   go2w_pp20_s1 (EXP-P resumed) model_15000 / final, B2+S3 full
#  MG5k/MG10k  go2w_mini_s1 (P1) S3 + S3 with onset 0 (S3t0), full;  S3t0_PP = EXP-P true info with onset 0
#  NF          go2w_nfo_s1 (P2, domain_rand) final, B2+S3 gram
#  HY          P5 hybrids (EXP-P + round-3 classifier, fallback P2 final) B2+S3, modes xch03,xch10,xchu,xchd
# Job file scripts/cmap/ca_jobs_s6.txt, workers on GPU0 and GPU1. Status lines S6_* in logs_console/sp_status.log.
I=/data3/robotic_dog/lyy_ws/gram_innov; RUNS=$I/runs/unitree_go2w_custom; SC=$I/scripts/cmap; J=$SC/ca_jobs_s6.txt; ST=$I/logs_console/sp_status.log
cd $I; touch $J
b2=$(grep -h "^B2_M4s1|" $SC/*.txt | head -1 | cut -d'|' -f5)
s3=$(grep -h "^S3_M4s1|" $SC/*.txt | head -1 | cut -d'|' -f5)
s3t0=$(echo "$s3" | sed 's/W_ONSET=250/W_ONSET=0/')
WIDE="--actor_hidden_dims 1024 512 256 --critic_hidden_dims 1024 512 256"
LIST="PW5k:go2w_ppw15_s1:contextual_rl:model_5000.pt:W:BS PW10k:go2w_ppw15_s1:contextual_rl:model_10000.pt:W:BS PW15k:go2w_ppw15_s1:contextual_rl:model_14999.pt:W:BS GK:go2w_gk2_s1:gram:model_2299?.pt::BS3 PH:go2w_pphard_s1:contextual_rl:model_9999.pt::BS P20a:go2w_pp20_s1:contextual_rl:model_15000.pt::BS P20b:go2w_pp20_s1:contextual_rl:model_1999?.pt::BS MG5k:go2w_mini_s1:contextual_rl:model_5000.pt::ST MG10k:go2w_mini_s1:contextual_rl:model_9999.pt::ST NF:go2w_nfo_s1:domain_rand:model_9999.pt::BSg"
grep -q "^S3t0_PP|" $J || echo "S3t0_PP|ca|PP|4096|$s3t0||full" >> $J
echo "S6_EVAL_START $(date +%m-%d_%H:%M)" >> $ST
wk() { for g in 0 1; do ps -u robotic_dog -o args= | grep -v grep | grep -q "ca_worker.sh $g s6w$g " || \
         setsid nohup bash $SC/ca_worker.sh $g s6w$g $J > /dev/null 2>&1 < /dev/null & done; }
while true; do
  left=0
  for e in $LIST; do
    IFS=':' read -r key run alg ck w kind <<< "$e"
    if ! grep -q "|$key|" $J; then
      d=$(ls -d $RUNS/*_$run 2>/dev/null | tail -1); f=$(ls $d/$ck 2>/dev/null | tail -1)
      if [ -n "$f" ] && [ $(( $(date +%s) - $(stat -c %Y $f) )) -gt 120 ]; then
        grep -q "^$key|" $SC/cm_models.txt || echo "$key|$run|$alg|full|$(basename $f)" >> $SC/cm_models.txt
        a=""; [ "$w" = W ] && a="$WIDE"
        case $kind in
          BS) echo "B2_$key|ca|$key|4096|$b2|$a|full" >> $J; echo "S3_$key|ca|$key|4096|$s3|$a|full" >> $J;;
          BSg) echo "B2_$key|ca|$key|4096|$b2|$a|gram" >> $J; echo "S3_$key|ca|$key|4096|$s3|$a|gram" >> $J
               echo "HY_B2|ca|PP|4096|$b2 W_XC_CLF=$I/results/xi/xi_clf_H16_d3.pt W_SWITCH_CK=$f W_HY_CHECK=1||xch03,xch10,xchu,xchd" >> $J
               echo "HY_S3|ca|PP|4096|$s3 W_XC_CLF=$I/results/xi/xi_clf_H16_d3.pt W_SWITCH_CK=$f W_HY_CHECK=1||xch03,xch10,xchu,xchd" >> $J;;
          BS3) echo "B2_$key|ca|$key|4096|$b2|$a|gram,zero,full" >> $J; echo "S3_$key|ca|$key|4096|$s3|$a|gram,zero,full" >> $J;;
          ST) echo "S3_$key|ca|$key|4096|$s3|$a|full" >> $J; echo "S3t0_$key|ca|$key|4096|$s3t0|$a|full" >> $J;;
        esac
        echo "S6_QUEUED $key $(basename $f) $(date +%m-%d_%H:%M)" >> $ST
      fi
    fi
  done
  while IFS='|' read -r id _; do
    [ -z "$id" ] && continue
    [ -f $I/results/ca/$id.json ] || [ "$(cat $I/results/ca/.fail/$id 2>/dev/null || echo 0)" -ge 2 ] || left=$((left + 1))
  done < $J
  [ $left -gt 0 ] && wk
  n=0; for e in $LIST; do grep -q "|${e%%:*}|" $J && n=$((n + 1)); done
  [ $left = 0 ] && [ $n = 10 ] && grep -q "^HY_S3|" $J && break
  sleep 120
done
echo "S6_EVAL_ALL_DONE $(date +%m-%d_%H:%M)" >> $ST
