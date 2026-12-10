#!/bin/bash
# 12-10 S7.36: evaluation-only interference measurement, PHS100 (with gradients) then pphp model_9999 (no gradients), GPU0,
# one after the other, as an eval-class process (no training slot). Status lines S62_*.
R=/data3/robotic_dog/lyy_ws/gram_innov; cd $R
ST=logs_console/sp_status.log
AR=$(sed "s/--max_iterations 10000/--max_iterations 232/" tmp/pp_args.txt)
one() {   # <tag> <load_run> <out> <grad> <extra env>
  ( export GRAM_FAULT_FAMILY=1 GRAM_FF_MODE=kdead GRAM_HEAD_PEN=1 GRAM_M736=$R/results/m736/$3 GRAM_M736_GRAD=$4 $5
    bash scripts/run_wfam.sh 0 $1 3 $AR --load_run $2 --checkpoint model_9999.pt >> $ST )
  echo "S62_M736_START $1 $(date +%m-%d_%H:%M)" >> $ST
  while ps -u robotic_dog -o args= | grep -v grep | grep -q "run_name $1 "; do sleep 30; done
  echo "S62_M736_END $1 $(grep -a -c '\[M736\] saved' runs/_console/$1.log) sets saved, done $(grep -a -c '\[M736\] done' runs/_console/$1.log) $(date +%m-%d_%H:%M)" >> $ST
}
one go2w_m736phs 2026-12-09_11-01-01_go2w_pphpshare_s1 m736_phs100.pt 1 GRAM_LEGSHARE=1
one go2w_m736pphp 2026-12-09_07-25-10_go2w_pphp_s1 m736_pphp.pt 0 GRAM_M736_SETS=3
