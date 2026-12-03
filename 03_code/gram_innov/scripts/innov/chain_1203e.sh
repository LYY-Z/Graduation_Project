#!/bin/bash
# 7.23 (eval only) on GPU1: unified-path latency decomposition, teacher replacement / mismatch, whole vs actuator-only fast gate.
I=/data3/robotic_dog/lyy_ws/gram_innov; GPU=1
for SD in 1 2; do
  RUN=$(ls $I/runs/unitree_go2_custom | grep "_gram_group_s$SD$" | head -1); GATE=$I/results/plaus/gate_s$SD.pt
  { [ -z "$RUN" ] || [ ! -f "$GATE" ]; } && { echo "missing s$SD" >> $I/logs_console/chain_1203e.log; exit 1; }
  $I/scripts/generality_suite.sh $GPU gram_group $RUN causal_s$SD gram,scaledg_0.25_25,scaledg_0.25_100,scaledg_0_100,teacher_act,teacher_env,shuffle_act gram_group "" sweep
  echo "causal s$SD done $(date -Is)" >> $I/logs_console/chain_1203e.log
  SCREEN_GATE_START=10 SCREEN_GATE_WINDOW=10 $I/scripts/generality_suite.sh $GPU gram_group $RUN gateall_10_10_s$SD gram,plaus_gate,gateall gram_group $GATE sweep
  echo "gateall s$SD done $(date -Is)" >> $I/logs_console/chain_1203e.log
done
