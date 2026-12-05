#!/bin/bash
# 12-05 command-governor feasibility test on GPU1 (deployed mode only, 2048 envs). Runs after chain_1205dr.sh.
I=/data3/robotic_dog/lyy_ws/gram_innov; W=$I/scripts/weval.sh; SC=$I/scripts/w
declare -A RUNS=([s1]=2026-11-30_21-45-47_go2w_gram_fault_s1 [s2]=2026-12-04_17-41-24_go2w_gram_fault_s2)
for s in s1 s2; do
  for c in none vy:0.7 vy:0.5 vy:0.3 vy:0.1 vy:0.0; do
    nm=wcc_$(echo $c | tr -d ':.')_$s
    if [ $c = none ]; then unset W_CMDCLIP; else export W_CMDCLIP=$c; fi
    $W 1 go2w ${RUNS[$s]} $nm $SC/sc_wcc.txt 2048 gram
  done
  for c in vx:0.5 wz:0.5; do
    export W_CMDCLIP=$c; $W 1 go2w ${RUNS[$s]} wcc_$(echo $c | tr -d ':.')_$s $SC/sc_wcc_hip.txt 2048 gram
  done
  unset W_CMDCLIP
done
echo "task B done $(date -Is)"
# Task C: capability map (fixed grid commands), 4096 envs, deployed mode
unset W_CMDCLIP; export W_CMDGRID=1
for s in s1 s2; do $W 1 go2w ${RUNS[$s]} wcap_$s $SC/sc_wcap.txt 4096 gram; done
unset W_CMDGRID
echo "task C done $(date -Is)"
