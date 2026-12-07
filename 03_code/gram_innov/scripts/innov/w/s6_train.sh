#!/bin/bash
# 12-08 step 6 training queue (unattended): start P3, then P6, then MoE-FT, then P4, each as soon as a GPU has fewer than 2 of our trainings.
# Our step-6 trainings and their GPU: go2w_pp20_s1 0, go2w_mini_s1 0, go2w_ppw15_s1 1, go2w_nfo_s1 1 (+ the ones started here).
#  P3 go2w_gk2_s1: GRAM, kdead, continue from M4 s1 (go2w_wfam_ft_s1 model_18998) --max_iterations 2500 --finetune_iterations 1500
#  P6 go2w_p6_s1: EXP-P continued +3000 it with the policy context from the round-3 classifier (probabilities, GRAM_XC_TRAIN_CLF);
#     base = EXP-P resumed final (go2w_pp20_s1) if its B2+S3 evaluation exists and is better on 2 dead (leg joints), else go2w_pp_s1 model_9999
#  MoE-FT moeft_s1: authors' moe-rsl-rl unchanged (moe_ws/moe_ft/run_moe_ft.sh), as-released 6-class rule, kdead, 4096 x 10000, seed 1
#  P4 go2w_pphard_s1: EXP-P (true info), kdead with GRAM_FF_KP=0.10,0.15,0.25,0.25,0.20 and whole leg 0.05, 10000 it
I=/data3/robotic_dog/lyy_ws/gram_innov; ST=$I/logs_console/sp_status.log; RUNS=$I/runs/unitree_go2w_custom
PY=/data3/robotic_dog/lyy_ws/gram_compatibility/envs/lyy_gram_smoke_py311/bin/python
cd $I
A=$(cat tmp/pp_args.txt)
declare -A GPU=([go2w_pp20_s1]=0 [go2w_mini_s1]=0 [go2w_ppw15_s1]=1 [go2w_nfo_s1]=1)
alive() { ps -u robotic_dog -o args= | grep -v grep | grep -q -- "--run_name $1 "; }
nrun() { local c=0 t; for t in "${!GPU[@]}"; do [ "${GPU[$t]}" = "$1" ] && alive $t && c=$((c + 1)); done; echo $c; }
pick() { local g; for g in 0 1; do [ $(nrun $g) -lt 2 ] && { echo $g; return; }; done; echo none; }
for job in gk2 p6 moeft pphard; do
  while true; do g=$(pick); [ "$g" != none ] && break; sleep 120; done
  export GRAM_FAULT_FAMILY=1 GRAM_FF_MODE=kdead
  case $job in
    gk2)
      A3=$(echo "$A" | sed "s/--alg_name contextual_rl/--alg_name gram/; s/--max_iterations 10000 --finetune_iterations 0/--max_iterations 2500 --finetune_iterations 1500/")
      bash scripts/run_wfam.sh $g go2w_gk2_s1 12 $A3 --load_run 2026-12-05_14-42-03_go2w_wfam_ft_s1 --checkpoint model_18998.pt >> $ST
      GPU[go2w_gk2_s1]=$g;;
    p6)
      base=$(ls -d $RUNS/*_go2w_pp_s1 | tail -1); ck=model_9999.pt; why="P0 result not available"
      if [ -f results/ca/B2_P20b.json ] && [ -f results/ca/S3_P20b.json ]; then
        better=$($PY -c "
import json, numpy as np
g = np.array(json.load(open('results/ca/groups_B2.json'))['class']); C2 = ['2_sameleg_joints','2_sameleg_joint+wheel','2_diagonal','2_mirrored','2_sameside']
def v(f):
    d = np.load(f); u = d['full_surv'] * d['full_up998']; c = g[d['fgrp']]; return np.mean([u[c == k].mean() for k in C2])
print(1 if v('results/ca/B2_P20b.npz') > v('results/ca/B2_PP.npz') else 0)")
        if [ "$better" = 1 ]; then base=$(ls -d $RUNS/*_go2w_pp20_s1 | tail -1); ck=$(cd $base && ls model_1999?.pt | tail -1); why="P0 20000 better on 2 dead"; else why="P0 20000 not better on 2 dead"; fi
      fi
      A6=$(echo "$A" | sed "s/--max_iterations 10000/--max_iterations 3000/")
      GRAM_XC_TRAIN_CLF=$I/results/xi/xi_clf_H16_d3.pt bash scripts/run_wfam.sh $g go2w_p6_s1 8 $A6 --load_run $(basename $base) --checkpoint $ck >> $ST
      echo "S6_P6_BASE $(basename $base)/$ck ($why)" >> $ST
      GPU[go2w_p6_s1]=$g;;
    moeft)
      ( cd /data3/robotic_dog/lyy_ws/moe_ws && MOEFT_SAVE_EVERY=1000 ./moe_ft/run_moe_ft.sh $g moeft_s1 16 --num_envs 4096 --max_iterations 10000 ) >> $ST
      GPU[moeft_s1]=$g;;
    pphard)
      GRAM_FF_KP=0.10,0.15,0.25,0.25,0.20 GRAM_FF_WHOLELEG=0.05 bash scripts/run_wfam.sh $g go2w_pphard_s1 14 $A >> $ST
      GPU[go2w_pphard_s1]=$g;;
  esac
  echo "S6_TRAIN_START $job gpu$g $(date +%m-%d_%H:%M)" >> $ST
  sleep 300
done
