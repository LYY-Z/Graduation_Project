#!/bin/bash
# 7.20 fast plausibility gate (eval only, no threshold retuning). Usage: chain_1203b.sh <gpu> <seed>
I=/data3/robotic_dog/lyy_ws/gram_innov; GPU=$1; SD=$2
RUN=$(ls $I/runs/unitree_go2_custom | grep "_gram_group_s$SD$" | head -1)
GATE=$I/results/plaus/gate_s$SD.pt
{ [ -z "$RUN" ] || [ ! -f "$GATE" ]; } && { echo "missing run/gate s$SD" >> $I/logs_console/chain_1203b.log; exit 1; }
for cfg in "25 25" "50 25" "10 10"; do
  set -- $cfg
  SCREEN_GATE_START=$1 SCREEN_GATE_WINDOW=$2 $I/scripts/generality_suite.sh $GPU gram_group $RUN fastgate_${1}_${2}_s$SD gram,plaus_gate gram_group $GATE sweep
  echo "fastgate $1/$2 s$SD done $(date -Is)" >> $I/logs_console/chain_1203b.log
done
# held-out suite is NOT run here (reserved for the final method)
