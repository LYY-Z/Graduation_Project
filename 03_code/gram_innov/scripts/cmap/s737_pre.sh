#!/bin/bash
# 12-10 S7.37 pre-smoke (no training: GRAM_M736 eval-only loop, no gradients, normalisers frozen), 1024 envs, GPU1, one after
# the other: env-side switches RJM (+ stage advance with threshold -1000 so it moves at once), RJA (kdead + action mask),
# PLR (kdead + PLR). Status lines S63_PRE_*.
R=/data3/robotic_dog/lyy_ws/gram_innov; cd $R; ST=logs_console/sp_status.log
RUNS=code/gram_wfam/logs/unitree_go2w_custom
NF=$(ls $RUNS | grep "_go2w_nfo_s1$" | tail -1); PS=$(ls $RUNS | grep "_go2w_pphpshare_s1$" | tail -1)
one() {   # <tag> <alg> <load_run> <env>
  local AR=$(sed "s/--max_iterations 10000/--max_iterations 106/; s/--num_envs 4096/--num_envs 1024/; s/--alg_name contextual_rl/--alg_name $2/" tmp/pp_args.txt)
  ( export GRAM_FAULT_FAMILY=1 GRAM_FF_MODE=kdead GRAM_HEAD_PEN=1 GRAM_M736=$R/tmp/s737pre_$1.pt GRAM_M736_GRAD=0 GRAM_M736_BURN=100 GRAM_M736_ITS=5 GRAM_M736_SETS=1 $4
    bash scripts/run_wfam.sh 1 $1 1 $AR --load_run $3 --checkpoint model_9999.pt >> $ST )
  sleep 20; while ps -u robotic_dog -o args= | grep -v grep | grep -q -- "--run_name $1 "; do sleep 15; done
  local L=runs/_console/$1.log
  echo "S63_PRE $1 tb $(grep -a -c Traceback $L) done $(grep -a -c '\[M736\] done' $L) | $(grep -a '\[RJM\]\|\[PLR\]\|\[FF-MASK\]' $L | cut -c1-330 | tr '\n' '|') $(date +%m-%d_%H:%M)" >> $ST
  rm -rf $RUNS/*_$1 cache/kit/$1; }
one go2w_s737pre_rjm domain_rand $NF "GRAM_FF_RJM=1 GRAM_FF_MASK_ACTION=1 GRAM_FF_ONSET0=1 GRAM_RJM_THR=-1000"
one go2w_s737pre_rja domain_rand $NF "GRAM_FF_MASK_ACTION=1"
one go2w_s737pre_plr contextual_rl $PS "GRAM_FF_PLR=1 GRAM_LEGSHARE=1"
echo "S63_PRE_DONE $(date +%m-%d_%H:%M)" >> $ST
