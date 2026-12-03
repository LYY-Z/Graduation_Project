#!/bin/bash
# 7.22 fast graded response (eval only): plaus_soft (7.15 mapping, hi=1.5 thr, unchanged) with the 7.20 fast window (10,10). Usage: <gpu> <seed>
I=/data3/robotic_dog/lyy_ws/gram_innov; GPU=$1; SD=$2
RUN=$(ls $I/runs/unitree_go2_custom | grep "_gram_group_s$SD$" | head -1); GATE=$I/results/plaus/gate_s$SD.pt
{ [ -z "$RUN" ] || [ ! -f "$GATE" ]; } && { echo "missing s$SD" >> $I/logs_console/chain_1203d.log; exit 1; }
SCREEN_GATE_START=10 SCREEN_GATE_WINDOW=10 SCREEN_SOFT_HI=1.5 $I/scripts/generality_suite.sh $GPU gram_group $RUN fastsoft_10_10_s$SD gram,plaus_soft gram_group $GATE sweep
echo "fastsoft s$SD done $(date -Is)" >> $I/logs_console/chain_1203d.log
