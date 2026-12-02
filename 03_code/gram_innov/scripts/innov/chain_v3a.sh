#!/bin/bash
# After v3a training (gram_trust_s<seed>) finishes on <gpu>, run the graded-trust sweep on it. Usage: chain_v3a.sh <gpu> <seed>
I=/data3/robotic_dog/lyy_ws/gram_innov; GPU=$1; SD=$2
while ps -eo args | grep -v grep | grep -q "run_name gram_trust_s$SD "; do sleep 300; done
RUN=$(ls -t $I/runs/unitree_go2_custom | grep "_gram_trust_s$SD$" | head -1)
echo "v3a s$SD train ended $(date -Is) run=$RUN" >> $I/logs_console/chain_v3a.log
$I/scripts/generality_suite.sh $GPU gram_group $RUN sweep_trust_s$SD gram,scaleact_0.75,scaleact_0.5,scaleact_0.25,zero_act gram_trust "" sweep
echo "v3a s$SD sweep done $(date -Is)" >> $I/logs_console/chain_v3a.log
