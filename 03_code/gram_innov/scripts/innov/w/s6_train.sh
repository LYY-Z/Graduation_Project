#!/bin/bash
# 12-08 step 6 training queue (unattended): start P3 then P4 as soon as a GPU has fewer than 2 of our trainings.
# Our step-6 trainings and their GPU: go2w_pp20_s1 0, go2w_mini_s1 0, go2w_ppw15_s1 1, go2w_nfo_s1 1 (+ the ones started here).
#  P3 go2w_gk2_s1: GRAM, kdead, continue from M4 s1 (go2w_wfam_ft_s1 model_18998) --max_iterations 2500 --finetune_iterations 1500
#  P4 go2w_pphard_s1: EXP-P (contextual_rl, true info), kdead with GRAM_FF_KP=0.10,0.15,0.25,0.25,0.20 and whole leg 0.05, 10000 it
I=/data3/robotic_dog/lyy_ws/gram_innov; ST=$I/logs_console/sp_status.log
cd $I
A=$(cat tmp/pp_args.txt)
declare -A GPU=([go2w_pp20_s1]=0 [go2w_mini_s1]=0 [go2w_ppw15_s1]=1 [go2w_nfo_s1]=1)
alive() { ps -u robotic_dog -o args= | grep -v grep | grep -q -- "--run_name $1 "; }
nfree() { local c=0 t; for t in "${!GPU[@]}"; do [ "${GPU[$t]}" = "$1" ] && alive $t && c=$((c + 1)); done; echo $c; }
pick() { local g; for g in 0 1; do [ $(nfree $g) -lt 2 ] && { echo $g; return; }; done; echo none; }
for job in gk2 pphard; do
  while true; do g=$(pick); [ "$g" != none ] && break; sleep 120; done
  export GRAM_FAULT_FAMILY=1 GRAM_FF_MODE=kdead
  if [ $job = gk2 ]; then
    A3=$(echo "$A" | sed "s/--alg_name contextual_rl/--alg_name gram/; s/--max_iterations 10000 --finetune_iterations 0/--max_iterations 2500 --finetune_iterations 1500/")
    bash scripts/run_wfam.sh $g go2w_gk2_s1 12 $A3 --load_run 2026-12-05_14-42-03_go2w_wfam_ft_s1 --checkpoint model_18998.pt >> $ST
    GPU[go2w_gk2_s1]=$g
  else
    GRAM_FF_KP=0.10,0.15,0.25,0.25,0.20 GRAM_FF_WHOLELEG=0.05 bash scripts/run_wfam.sh $g go2w_pphard_s1 14 $A >> $ST
    GPU[go2w_pphard_s1]=$g
  fi
  echo "S6_TRAIN_START $job gpu$g $(date +%m-%d_%H:%M)" >> $ST
  sleep 300
done
