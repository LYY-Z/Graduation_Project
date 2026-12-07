#!/bin/bash
# 12-07 10:30 dead-motor investigation, round 2 (unattended). GPU $1.
# (1) redo K2 k16_zeroact_base (10:14 run picked up the new strict default by mistake);
# (2) K2 with robot_lab's reset-time Kp/Kd randomisation off (W_NOGAINRAND=1): does eval-time gain randomisation explain the residual?
I=/data3/robotic_dog/lyy_ws/gram_innov; S=$I/scripts/cmap; ST=$I/logs_console/dd/STATUS
echo "DD2_START $(date -Is)" >> $ST
DD_JOBS="k16_zeroact|W_DMASK=rand:16:all W_ZEROACT=1" bash $S/dd_chain.sh K2 $1
DD_TAG=_nogr DD_BASE=0 DD_JOBS="k01|W_DMASK=rand:1:all W_NOGAINRAND=1
k02|W_DMASK=rand:2:all W_NOGAINRAND=1
thigh1|W_DMASK=rand:1:thigh W_NOGAINRAND=1
calf1|W_DMASK=rand:1:calf W_NOGAINRAND=1
k04_zeroact|W_DMASK=rand:4:all W_ZEROACT=1 W_NOGAINRAND=1
k04|W_DMASK=rand:4:all W_NOGAINRAND=1" bash $S/dd_chain.sh K2 $1
echo "DD2_DONE $(date -Is)" >> $ST
