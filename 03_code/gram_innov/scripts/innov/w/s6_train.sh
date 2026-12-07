#!/bin/bash
# 12-08 step 6 training queue (unattended), re-prioritised 03:40 (coordinator): wide run (b) go2w_ppw15_s1 paused (SIGSTOP, pid 493333).
#  GPU1: when P2 go2w_nfo_s1 ends -> P6 go2w_p6_s1 on GPU1, then SIGCONT the wide run (shares GPU1 with P6)
#  GPU0: when P0 go2w_pp20_s1 / P1 go2w_mini_s1 end -> P3 go2w_gk2_s1, then MoE-FT moeft_s1 (at most 2 of ours on GPU0)
#  P4 go2w_pphard_s1 last: first GPU with fewer than 2 of our trainings after both lines above have started theirs
#  P3: GRAM, kdead, continue from M4 s1 (go2w_wfam_ft_s1 model_18998) --max_iterations 2500 --finetune_iterations 1500
#  P6: EXP-P +3000 it, policy context from the round-3 MLP classifier (probabilities, GRAM_XC_TRAIN_CLF); base = EXP-P 20000 (go2w_pp20_s1)
#      if its B2 evaluation exists and is better on 2 dead (leg joints), else go2w_pp_s1 model_9999
#  MoE-FT: authors' moe-rsl-rl unchanged (moe_ws/moe_ft/run_moe_ft.sh), as-released 6-class rule, kdead, 4096 x 10000, seed 1
#  P4: EXP-P (true info), kdead with GRAM_FF_KP=0.10,0.15,0.25,0.25,0.20 and whole leg 0.05, 10000 it
I=/data3/robotic_dog/lyy_ws/gram_innov; ST=$I/logs_console/sp_status.log; RUNS=$I/runs/unitree_go2w_custom
PY=/data3/robotic_dog/lyy_ws/gram_compatibility/envs/lyy_gram_smoke_py311/bin/python
cd $I
A=$(cat tmp/pp_args.txt)
export GRAM_FAULT_FAMILY=1 GRAM_FF_MODE=kdead
alive() { ps -u robotic_dog -o args= | grep -v grep | grep -q -- "--run_name $1 "; }
n0() { local c=0 t; for t in go2w_pp20_s1 go2w_mini_s1 go2w_gk2_s1 moeft_s1 go2w_pphard_s1; do [ "$(cat tmp/gpu_$t 2>/dev/null)" = 0 ] && alive $t && c=$((c + 1)); done; echo $c; }
n1() { local c=0 t; for t in go2w_nfo_s1 go2w_ppw15_s1 go2w_p6_s1 go2w_pphard_s1; do [ "$(cat tmp/gpu_$t 2>/dev/null)" = 1 ] && alive $t && c=$((c + 1)); done; echo $c; }
echo 0 > tmp/gpu_go2w_pp20_s1; echo 0 > tmp/gpu_go2w_mini_s1; echo 1 > tmp/gpu_go2w_nfo_s1; echo 1 > tmp/gpu_go2w_ppw15_s1
start() {   # $1 job $2 gpu
  case $1 in
    gk2)
      A3=$(echo "$A" | sed "s/--alg_name contextual_rl/--alg_name gram/; s/--max_iterations 10000 --finetune_iterations 0/--max_iterations 2500 --finetune_iterations 1500/")
      bash scripts/run_wfam.sh $2 go2w_gk2_s1 12 $A3 --load_run 2026-12-05_14-42-03_go2w_wfam_ft_s1 --checkpoint model_18998.pt >> $ST; t=go2w_gk2_s1;;
    p6)
      base=$(ls -d $RUNS/*_go2w_pp_s1 | tail -1); ck=model_9999.pt; why="P0 result not available"
      if [ -f results/ca/B2_P20b.json ]; then
        better=$($PY -c "
import json, numpy as np
g = np.array(json.load(open('results/ca/groups_B2.json'))['class']); C2 = ['2_sameleg_joints','2_sameleg_joint+wheel','2_diagonal','2_mirrored','2_sameside']
def v(f):
    d = np.load(f); u = d['full_surv'] * d['full_up998']; c = g[d['fgrp']]; return np.mean([u[c == k].mean() for k in C2])
print(1 if v('results/ca/B2_P20b.npz') > v('results/ca/B2_PP.npz') else 0)")
        if [ "$better" = 1 ]; then base=$(ls -d $RUNS/*_go2w_pp20_s1 | tail -1); ck=$(cd $base && ls model_1999?.pt | tail -1); why="P0 20000 better on 2 dead"; else why="P0 20000 not better on 2 dead"; fi
      fi
      A6=$(echo "$A" | sed "s/--max_iterations 10000/--max_iterations 3000/")
      GRAM_XC_TRAIN_CLF=$I/results/xi/xi_clf_H16_d3.pt bash scripts/run_wfam.sh $2 go2w_p6_s1 8 $A6 --load_run $(basename $base) --checkpoint $ck >> $ST
      echo "S6_P6_BASE $(basename $base)/$ck ($why)" >> $ST; t=go2w_p6_s1;;
    moeft)
      ( cd /data3/robotic_dog/lyy_ws/moe_ws && MOEFT_SAVE_EVERY=1000 ./moe_ft/run_moe_ft.sh $2 moeft_s1 16 --num_envs 4096 --max_iterations 10000 ) >> $ST; t=moeft_s1;;
    pphard)
      GRAM_FF_KP=0.10,0.15,0.25,0.25,0.20 GRAM_FF_WHOLELEG=0.05 bash scripts/run_wfam.sh $2 go2w_pphard_s1 14 $A >> $ST; t=go2w_pphard_s1;;
  esac
  echo $2 > tmp/gpu_$t
  echo "S6_TRAIN_START $1 gpu$2 $(date +%m-%d_%H:%M)" >> $ST
}
rm -f tmp/s6_gpu0_done tmp/s6_gpu1_done
(   # GPU1 line
  while alive go2w_nfo_s1; do sleep 120; done
  start p6 1; sleep 180
  p=493333
  if grep -q "go2w_ppw15_s1" /proc/$p/cmdline 2>/dev/null && case "$(readlink /proc/$p/cwd)" in /data3/robotic_dog/lyy_ws/*) true;; *) false;; esac; then
    kill -CONT $p && echo "S6_PPW15_RESUMED $(date +%m-%d_%H:%M)" >> $ST
    echo "$(date -Is) SIGCONT go2w_ppw15_s1 pid $p (ours) after P6 started on GPU1" >> logs_console/PAUSED_FOR_USER.txt
  else echo "S6_PPW15_RESUME_FAILED pid $p not found $(date +%m-%d_%H:%M)" >> $ST; fi
  touch tmp/s6_gpu1_done
) &
(   # GPU0 line
  for job in gk2 moeft; do
    while [ $(n0) -ge 2 ]; do sleep 120; done
    start $job 0; sleep 300
  done
  touch tmp/s6_gpu0_done
) &
until [ -f tmp/s6_gpu0_done ] && [ -f tmp/s6_gpu1_done ]; do sleep 120; done
while true; do
  [ $(n0) -lt 2 ] && { start pphard 0; break; }
  [ $(n1) -lt 2 ] && { start pphard 1; break; }
  sleep 120
done
wait
