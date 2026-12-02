#!/bin/bash
# 12-02 chain (7.16). Lane gpu0 / gpu1, runs sequentially without the chat session.
I=/data3/robotic_dog/lyy_ws/gram_innov; G=$I/scripts/generality_suite.sh
GS1=2026-11-30_13-55-58_gram_group_s1; GS2=2026-11-30_13-55-58_gram_group_s2
if [ "$1" = gpu0 ]; then
  $G 0 gram_group $GS1 sweep_group_s1 gram,scaleact_0.75,scaleact_0.5,scaleact_0.25,zero_act gram_group "" sweep
  $G 0 gram_group $GS1 conf_group_s1 gram,plaus_gate,zero_act gram_group $I/results/plaus/gate_s1.pt conf
  $G 0 contextual_rl 2026-11-27_21-17-14_ctx_fault_known_s1 conf_t1_s1 full,gram gram
else
  $G 1 gram_group $GS2 sweep_group_s2 gram,scaleact_0.75,scaleact_0.5,scaleact_0.25,zero_act gram_group "" sweep
  $G 1 gram 2026-11-28_11-09-29_gram_fault_s1 conf_gramfault_s1 full,zero,gram gram
  $G 1 gram 2026-11-26_22-44-37_gram_default_s1 conf_gramorig_s1 full,zero,gram gram
fi
echo "chain $1 done $(date -Is)" >> $I/logs_console/chain_1202.log
