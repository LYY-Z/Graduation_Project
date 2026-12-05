#!/bin/bash
# 12-05: evaluate the non-GRAM baseline go2w_dr_fault_s1 (deployed/robust mode only) on GPU1
I=/data3/robotic_dog/lyy_ws/gram_innov; RUN=2026-12-04_18-04-40_go2w_dr_fault_s1
export ALG=domain_rand
$I/scripts/weval.sh 1 go2w $RUN wmain_wdr_s1 $I/scripts/w/sc_wmain.txt 2048 gram
$I/scripts/weval.sh 1 go2w $RUN wmech_wdr_s1 $I/scripts/w/sc_wmech.txt 2048 gram
$I/scripts/weval.sh 1 go2w $RUN wmulti_wdr_s1 $I/scripts/w/sc_wmulti.txt 2048 gram
