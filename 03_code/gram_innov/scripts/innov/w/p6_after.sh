#!/bin/bash
# 12-08 P6 follow-up (unattended): when go2w_p6_s1 has its final checkpoint:
#  1. register key P6 (contextual_rl); closed-loop rollouts of P6 + round-3 classifier (mode xcp = probabilities), window 0..499, labels = true health
#  2. one more DAgger round: classifier retrained on round-3 data + these rollouts -> results/xi/xi_clf_H16_p6.pt
#  3. evaluate on B2 + S3: P6C3 = P6 + round-3 classifier, P6C4 = P6 + new classifier, modes xcp (probabilities, as trained) and xc (threshold 0.5)
I=/data3/robotic_dog/lyy_ws/gram_innov; RUNS=$I/runs/unitree_go2w_custom; SC=$I/scripts/cmap; X=$I/results/xi; ST=$I/logs_console/sp_status.log
PY=/data3/robotic_dog/lyy_ws/gram_compatibility/envs/lyy_gram_smoke_py311/bin/python; J=$SC/ca_jobs_p6.txt
cd $I
until d=$(ls -d $RUNS/*_go2w_p6_s1 2>/dev/null | tail -1) && [ -n "$d" ] && ! ps -u robotic_dog -o args= | grep -v grep | grep -q -- "--run_name go2w_p6_s1 " \
      && ls $d/model_*.pt > /dev/null 2>&1 && [ $(ls $d/model_*.pt | wc -l) -ge 2 ]; do sleep 300; done
sleep 60
ck=$(ls $d/model_*.pt | sort -t_ -k2 -n | tail -1); ck=$(basename $ck)
grep -q "^P6|" $SC/cm_models.txt || echo "P6|go2w_p6_s1|contextual_rl|full|$ck" >> $SC/cm_models.txt
echo "S6_P6_TRAINED $ck $(date +%m-%d_%H:%M)" >> $ST
b2=$(grep -h "^B2_M4s1|" $SC/*.txt | head -1 | cut -d'|' -f5); s3=$(grep -h "^S3_M4s1|" $SC/*.txt | head -1 | cut -d'|' -f5)
P="W_ONSET=250 W_DUMP_PRE=250 W_DUMP_POST=250"; MIX="mix:0.30,0.25,0.25,0.10,0.10"; LEG="grp:0+4+8+12;1+5+9+13;2+6+10+14;3+7+11+15"
C3=$X/xi_clf_H16_d3.pt
{ echo "XI_PPp6_mix21|ca|P6|4096|W_DMASK=$MIX W_MASK_SEED=21 $P W_DUMP=$X/XI_PPp6_mix21.npz W_XC_CLF=$C3||xcp"
  echo "XI_PPp6_mix22|ca|P6|4096|W_DMASK=$MIX W_MASK_SEED=22 $P W_DUMP=$X/XI_PPp6_mix22.npz W_XC_CLF=$C3||xcp"
  echo "XI_PPp6_leg|ca|P6|4096|W_DMASK=$LEG W_MASK_SEED=21 $P W_DUMP=$X/XI_PPp6_leg.npz W_XC_CLF=$C3||xcp"
  echo "P6C3_B2|ca|P6|4096|$b2 W_XC_CLF=$C3||xcp,xc"; echo "P6C3_S3|ca|P6|4096|$s3 W_XC_CLF=$C3||xcp,xc"; } > $J
wk() { for g in 0 1; do ps -u robotic_dog -o args= | grep -v grep | grep -q "ca_worker.sh $g p6w$g " || \
         setsid nohup bash $SC/ca_worker.sh $g p6w$g $J > /dev/null 2>&1 < /dev/null & done; }
wk
until [ -f $X/XI_PPp6_mix21.npz ] && [ -f $X/XI_PPp6_mix22.npz ] && [ -f $X/XI_PPp6_leg.npz ]; do sleep 60; done; sleep 30
D=""; for t in f d1 d2 d3 p6; do for r in mix21 mix22 leg; do D="$D,XI_PP${t}_$r"; done; done; D=${D#,}
( cd $X && CUDA_VISIBLE_DEVICES=1 PYTHONNOUSERSITE=1 XI_ITERS=20000 XI_T0=16 XI_TRAIN=$D XI_TEST2=none XI_TAG=_p6 $PY -u $SC/ca_xi.py . 16 > ca_xi_p6.md 2> ca_xi_p6.err )
echo "S6_P6_CLF4 $(date +%m-%d_%H:%M) $(ls $X/xi_clf_H16_p6.pt 2>&1 | cut -c1-80)" >> $ST
{ echo "P6C4_B2|ca|P6|4096|$b2 W_XC_CLF=$X/xi_clf_H16_p6.pt||xcp,xc"; echo "P6C4_S3|ca|P6|4096|$s3 W_XC_CLF=$X/xi_clf_H16_p6.pt||xcp,xc"; } >> $J
wk
until [ -f $I/results/ca/P6C4_S3.json ] && [ -f $I/results/ca/P6C4_B2.json ] && [ -f $I/results/ca/P6C3_B2.json ] && [ -f $I/results/ca/P6C3_S3.json ]; do
  [ "$(cat $I/results/ca/.fail/P6C4_S3 2>/dev/null || echo 0)" -ge 2 ] && break; sleep 120; done
echo "S6_P6_ALL_DONE $(date +%m-%d_%H:%M)" >> $ST
