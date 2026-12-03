#!/bin/bash
# s3 evaluation for 3-seed statistics. GPU1: ungated modes. GPU0: plaus data -> gate_s3 -> fast gate / gateall.
I=/data3/robotic_dog/lyy_ws/gram_innov; P=/data3/robotic_dog/lyy_ws/gram_compatibility/envs/lyy_gram_smoke_py311/bin/python
L=$I/logs_console/chain_1204a.log; RUN=$(ls $I/runs/unitree_go2_custom | grep "_gram_group_s3$" | head -1)
[ -f $I/runs/unitree_go2_custom/$RUN/model_14999.pt ] || { echo "missing s3 model" > $L; exit 1; }
echo "start $RUN $(date -Is)" > $L
( $I/scripts/generality_suite.sh 1 gram_group $RUN causal_s3 gram,zero_act,zero,scaledg_0.25_25,scaledg_0_100,teacher_act,shuffle_act gram_group "" sweep; echo "causal s3 done $(date -Is)" >> $L ) &
( $I/scripts/plaus_trans_train.sh 0 $RUN $I/results/plaus_s3; echo "s3 data done $(date -Is)" >> $L
  CUDA_VISIBLE_DEVICES=0 $P $I/scripts/build_plaus_gate.py $I/results/plaus_s3 $I/results/plaus/gate_s3.pt >> $L 2>&1
  [ -f $I/results/plaus/gate_s3.pt ] || { echo "gate_s3 build FAILED" >> $L; exit 1; }
  echo "s3 gate built $(date -Is)" >> $L
  SCREEN_GATE_START=10 SCREEN_GATE_WINDOW=10 $I/scripts/generality_suite.sh 0 gram_group $RUN gateall_10_10_s3 gram,plaus_gate,gateall gram_group $I/results/plaus/gate_s3.pt sweep
  echo "gateall s3 done $(date -Is)" >> $L ) &
wait; echo "all done $(date -Is)" >> $L
