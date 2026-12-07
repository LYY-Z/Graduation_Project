#!/bin/bash
# 12-08 P7: GRU-50 classifier in the closed loop with the frozen EXP-P policy (PP), DAgger exactly as step 5.4 (dag.sh), no policy training.
#  g0 = GRU trained on the 12 step-5.4 dumps (XI_PP{f,d1,d2,d3}_{mix21,mix22,leg}) -> xi_gru_g0.pt
#  g<k> (k=1..3) = GRU on those 12 + the closed-loop dumps of g0..g<k-1> (labels = true health)   -> xi_gru_g<k>.pt
#  every g<k>: B2 + S3 (whole legs, nominal) with mode xc (no latch: the latch was worse in every 5.4 round) -> results/ca/DGg<k>_{B2,S3}
#  warm-up: GRU runs over the steps seen so far, its decision is discarded for t < 50 (1 s); would-be flags logged as xc_ffw.
# One evaluation worker on GPU0 at a time (fits into the evaluation gaps); classifier training ~5 min on GPU0.
I=/data3/robotic_dog/lyy_ws/gram_innov; ST=$I/logs_console/sp_status.log; X=$I/results/xi; SC=$I/scripts/cmap
PY=/data3/robotic_dog/lyy_ws/gram_compatibility/envs/lyy_gram_smoke_py311/bin/python
cd $I
b2=$(grep -h "^B2_M4s1|" $SC/*.txt | head -1 | cut -d'|' -f5)
s3=$(grep -h "^S3_M4s1|" $SC/*.txt | head -1 | cut -d'|' -f5)
P="W_ONSET=250 W_DUMP_PRE=250 W_DUMP_POST=250"; MIX="mix:0.30,0.25,0.25,0.10,0.10"; LEG="grp:0+4+8+12;1+5+9+13;2+6+10+14;3+7+11+15"
stage() {   # $1 = job file; one worker on GPU0; wait until every job has a json or failed twice
  ps -u robotic_dog -o args= | grep -v grep | grep -q "ca_worker.sh 0 p7w0 $1" || \
    setsid nohup bash $SC/ca_worker.sh 0 p7w0 $1 > /dev/null 2>&1 < /dev/null &
  sleep 20
  while true; do
    left=0
    while IFS='|' read -r id _; do
      [ -z "$id" ] && continue
      [ -f $I/results/ca/$id.json ] || [ "$(cat $I/results/ca/.fail/$id 2>/dev/null || echo 0)" -ge 2 ] || left=$((left + 1))
    done < $1
    [ $left = 0 ] && break; sleep 30
  done
}
dumps() { for r in mix21 mix22 leg; do dm=$MIX; sd=21; [ $r = mix22 ] && sd=22; [ $r = leg ] && dm=$LEG
  echo "XI_PP$1_$r|ca|PP|4096|W_DMASK=$dm W_MASK_SEED=$sd $P W_DUMP=$X/XI_PP$1_$r.npz W_XC_CLF=$2||xc"; done; }
evals() { echo "DG$1_B2|ca|PP|4096|$b2 W_XC_CLF=$2||xc"; echo "DG$1_S3|ca|PP|4096|$s3 W_XC_CLF=$2||xc"; }
train() {   # $1 = tag, $2 = comma list of dumps
  [ -f $X/xi_gru_$1.pt ] || ( cd $X && CUDA_VISIBLE_DEVICES=0 PYTHONNOUSERSITE=1 XG_ITERS=20000 XG_TRAIN=$2 XG_OUT=$X/xi_gru_$1.pt \
      $PY -u $SC/ca_xg.py >> ca_xg.md 2>> ca_xg.err )
  echo "S6_P7_TRAINED $1 $(date +%m-%d_%H:%M) $(ls $X/xi_gru_$1.pt 2>&1 | cut -c1-80)" >> $ST
  [ -f $X/xi_gru_$1.pt ] || { echo "S6_P7_FAILED train $1" >> $ST; exit 1; }
}
d() { echo XI_PP$1_mix21,XI_PP$1_mix22,XI_PP$1_leg; }
echo "S6_P7_START $(date +%m-%d_%H:%M)" >> $ST
DATA=$(d f),$(d d1),$(d d2),$(d d3)
J=$SC/ca_jobs_p7.txt; : > $J
for k in 0 1 2 3; do
  if [ $k -gt 0 ]; then DATA=$DATA,$(d g$((k - 1))); fi
  train g$k $DATA
  { [ $k -lt 3 ] && dumps g$k $X/xi_gru_g$k.pt; evals g$k $X/xi_gru_g$k.pt; } >> $J
  stage $J
  if [ $k -lt 3 ]; then for r in mix21 mix22 leg; do [ -f $X/XI_PPg${k}_$r.npz ] || { echo "S6_P7_FAILED dump g$k $r" >> $ST; exit 1; }; done; fi
done
echo "S6_P7_ALL_DONE $(date +%m-%d_%H:%M)" >> $ST
