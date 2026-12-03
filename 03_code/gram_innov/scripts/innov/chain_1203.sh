#!/bin/bash
# 7.19 latency decomposition on gram_group (eval only). Usage: chain_1203.sh <gpu> <seed>
I=/data3/robotic_dog/lyy_ws/gram_innov; GPU=$1; SD=$2
RUN=$(ls $I/runs/unitree_go2_custom | grep "_gram_group_s$SD$" | head -1)
[ -z "$RUN" ] && { echo "no run for seed $SD" >> $I/logs_console/chain_1203.log; exit 1; }
$I/scripts/generality_suite.sh $GPU gram_group $RUN latency_group_s$SD gram,scaleact_0.25,scaled_0.25_25,scaled_0.25_50,scaled_0.25_100,scaled_0_100 gram_group "" sweep
echo "latency s$SD done $(date -Is)" >> $I/logs_console/chain_1203.log
