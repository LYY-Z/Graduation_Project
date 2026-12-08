#!/bin/bash
# 12-08 P6b step 2: classifier round on noisy-action (sampled) rollouts of EXP-P (true info drives, labels true) mixed with the
# existing round-3 data -> xi_clf_H16_n1.pt; then re-measure as step 1 (mode xcv, B2, noise-free and sampled actions).
I=/data3/robotic_dog/lyy_ws/gram_innov; X=$I/results/xi; SC=$I/scripts/cmap; ST=$I/logs_console/sp_status.log; J=$SC/ca_jobs_p6b.txt
PY=/data3/robotic_dog/lyy_ws/gram_compatibility/envs/lyy_gram_smoke_py311/bin/python
cd $I
until [ -f $X/XI_PPn_mix21.npz ] && [ -f $X/XI_PPn_mix22.npz ] && [ -f $X/XI_PPn_leg.npz ]; do sleep 60; done; sleep 30
D=""; for t in f d1 d2 d3 n; do for r in mix21 mix22 leg; do D="$D,XI_PP${t}_$r"; done; done; D=${D#,}
( cd $X && CUDA_VISIBLE_DEVICES=0 PYTHONNOUSERSITE=1 XI_ITERS=20000 XI_T0=16 XI_TRAIN=$D XI_TEST2=none XI_TAG=_n1 $PY -u $SC/ca_xi.py . 16 > ca_xi_n1.md 2> ca_xi_n1.err )
echo "S6_P6B_CLF_N1 $(date +%m-%d_%H:%M) $(ls $X/xi_clf_H16_n1.pt 2>&1 | cut -c1-80)" >> $ST
b2=$(grep -h "^B2_M4s1|" $SC/*.txt | head -1 | cut -d'|' -f5)
{ echo "P6B2_det|ca|PP|4096|$b2 W_XC_CLF=$X/xi_clf_H16_n1.pt||xcv"; echo "P6B2_smp|ca|PP|4096|$b2 W_XC_CLF=$X/xi_clf_H16_n1.pt W_SAMPLE=1||xcv"; } >> $J
for g in 0 1; do ps -u robotic_dog -o args= | grep -v grep | grep -q "ca_worker.sh $g p6b$g " || setsid nohup bash $SC/ca_worker.sh $g p6b$g $J > /dev/null 2>&1 < /dev/null & done
until [ -f $I/results/ca/P6B2_det.json ] && [ -f $I/results/ca/P6B2_smp.json ]; do sleep 60; done
$PY $SC/ca_p6b.py results/ca results/ca/groups_B2.json P6B1_det P6B1_smp P6B2_det P6B2_smp > results/ca/ca_p6b_step12.md
echo "S6_P6B_STEP2_DONE $(date +%m-%d_%H:%M)" >> $ST
