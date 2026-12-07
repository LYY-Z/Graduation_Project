#!/bin/bash
# 12-07 EXP-P (scope cut: one normal-width run only). When go2w_pp_s1 (contextual_rl, GRAM_FF_MODE=kdead, 512-256-128,
# final model_9999.pt) exists:
#  1. B2_PP: B2 (160 configurations incl. 16 no-fault groups = nominal tracking; onset 5 s; 4096 robots), mode full = true context
#     (16 motor strengths, dead = -5). Plus the whole-leg / thigh+knee set (S3_PP), same mode.
#  2. EXP-I data from PP itself (mode full drives; same fault mix as the M3/M4 data): XI_PP_mix21 / mix22 / leg.
#  3. classifier H = 16 retrained on the PP data (results/xi/xi_clf_H16_pp.pt, report results/xi/ca_xi_pp.md); the M3/M4 classifier
#     (xi_clf_H16.pt) gives 86 % false alarms on another policy's behaviour (17:36 check), so the closed loop uses the PP-data one.
#  4. B2_PPxc: B2, mode xc = motor entries of the context from that classifier instead of the truth (closed loop).
# Unattended; status lines in logs_console/sp_status.log.
I=/data3/robotic_dog/lyy_ws/gram_innov; RUNS=$I/runs/unitree_go2w_custom; J=$I/scripts/cmap/ca_jobs6.txt; ST=$I/logs_console/sp_status.log
PY=/data3/robotic_dog/lyy_ws/gram_compatibility/envs/lyy_gram_smoke_py311/bin/python
cd $I; touch $J
until d=$(ls -d $RUNS/*_go2w_pp_s1 2>/dev/null | tail -1) && [ -f $d/model_9999.pt ]; do sleep 300; done
sleep 60
grep -q "^PP|" scripts/cmap/cm_models.txt || echo "PP|go2w_pp_s1|contextual_rl|full|model_9999.pt" >> scripts/cmap/cm_models.txt
b2=$(grep -h "^B2_M4s1|" scripts/cmap/*.txt | head -1 | cut -d'|' -f5)
s3=$(grep -h "^S3_M4s1|" scripts/cmap/*.txt | head -1 | cut -d'|' -f5)
P="W_ONSET=250 W_DUMP_PRE=100 W_DUMP_POST=60"; MIX="mix:0.30,0.25,0.25,0.10,0.10"; LEG="grp:0+4+8+12;1+5+9+13;2+6+10+14;3+7+11+15"
if ! grep -q "^B2_PP|" $J; then
  echo "B2_PP|ca|PP|4096|$b2||full" >> $J
  echo "XI_PP_mix21|ca|PP|4096|W_DMASK=$MIX W_MASK_SEED=21 $P W_DUMP=$I/results/xi/XI_PP_mix21.npz||full" >> $J
  echo "XI_PP_mix22|ca|PP|4096|W_DMASK=$MIX W_MASK_SEED=22 $P W_DUMP=$I/results/xi/XI_PP_mix22.npz||full" >> $J
  echo "XI_PP_leg|ca|PP|4096|W_DMASK=$LEG W_MASK_SEED=21 $P W_DUMP=$I/results/xi/XI_PP_leg.npz||full" >> $J
  echo "S3_PP|ca|PP|4096|$s3||full" >> $J
fi
echo "EXPP_EVAL_QUEUED PP $(date +%m-%d_%H:%M)" >> $ST
for g in 0 1; do setsid nohup bash $I/scripts/cmap/ca_worker.sh $g p$g $J > /dev/null 2>&1 < /dev/null & sleep 30; done
until [ -f results/xi/XI_PP_mix21.npz ] && [ -f results/xi/XI_PP_mix22.npz ] && [ -f results/xi/XI_PP_leg.npz ]; do sleep 120; done
sleep 30
( cd results/xi && CUDA_VISIBLE_DEVICES=1 PYTHONNOUSERSITE=1 XI_ITERS=20000 XI_TRAIN=XI_PP_mix21,XI_PP_mix22,XI_PP_leg XI_TEST2=none XI_TAG=_pp \
    $PY -u $I/scripts/cmap/ca_xi.py . 16 > ca_xi_pp.md 2> ca_xi_pp.err )
echo "EXPI_PP_CLASSIFIER_DONE $(date +%m-%d_%H:%M)" >> $ST
echo "B2_PPxc|ca|PP|4096|$b2 W_XC_CLF=$I/results/xi/xi_clf_H16_pp.pt||xc" >> $J
for g in 0 1; do ps -u robotic_dog -o args= | grep -v grep | grep -q "ca_worker.sh $g p$g " || \
  setsid nohup bash $I/scripts/cmap/ca_worker.sh $g p$g $J > /dev/null 2>&1 < /dev/null & done
until [ -f results/ca/B2_PPxc.json ] || [ "$(cat results/ca/.fail/B2_PPxc 2>/dev/null || echo 0)" -ge 2 ]; do sleep 120; done
echo "EXPP_ALL_DONE $(date +%m-%d_%H:%M)" >> $ST
