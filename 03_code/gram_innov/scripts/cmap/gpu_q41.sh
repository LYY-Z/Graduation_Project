#!/bin/bash
# 12-12 D1 / branch B smoke only (no full runs): 80 its of B-delay on GPU $1 (default 0), from go2w_pphpshare_s1 model_9999,

#   recipe = TCHj15 minus UPW / teacher, plus GRAM_DEP_TRAIN=1 GRAM_PASSIVE_RAND=0.2,0.5 GRAM_PASSIVE_CORNER=0.30 GRAM_FLAG_DELAY_MAX=10
# Starts only when GPU $G has <= 1 process of user robotic_dog (ours + P0 agent's). Status lines S94_* in logs_console/sp_status.log.
set -u
G=${1:-0}
I=/data3/robotic_dog/lyy_ws/gram_innov; cd $I
ST=logs_console/sp_status.log; PL=logs_console/PAUSED_FOR_USER.txt; RUNS=runs/unitree_go2w_custom
SRCS=$(ls $RUNS | grep "_go2w_pphpshare_s1$" | tail -1)
COM="GRAM_FAULT_FAMILY=1 GRAM_FF_MODE=kdead GRAM_HEAD_PEN=1 GRAM_LEGSHARE=1 GRAM_SAVE_EVERY=500 GRAM_NORM_RESUME_COUNT=1"
alive() { ps -u robotic_dog -o args= | grep -v grep | grep -q -- "--run_name $1 "; }
ngpu() { local u=$(nvidia-smi --query-gpu=index,uuid --format=csv,noheader | awk -F', ' -v g=$G '$1==g{print $2}') n=0
  for p in $(nvidia-smi --query-compute-apps=gpu_uuid,pid --format=csv,noheader | awk -F', ' -v u=$u '$1==u{print $2}'); do
    ps -o args= -p $p 2>/dev/null | grep -q lyy_ws && n=$((n+1)); done; echo $n; }   # ours + P0 (lyy_ws); not /data3/RL_L (same account)
smoke() {   # smoke <tag> <extra env>
  local SM=$1 SL=runs/_console/$1.log
  until [ "$(ngpu)" -le 1 ]; do sleep 60; done
  echo "$(date -Is) D1 started $SM (80-it smoke, GPU$G, from $SRCS model_9999; $COM $2; GPU$G had $(ngpu) robotic_dog processes)" >> $PL
  ( export $COM $2; AR=$(sed "s/--max_iterations 10000/--max_iterations 80/" tmp/pp_args.txt)
    bash scripts/run_wfam.sh $G $SM 2 $AR --load_run $SRCS --checkpoint model_9999.pt >> $ST )
  local t0=$(date +%s); sleep 60
  until grep -a -q "Learning iteration 10078/" $SL || ! alive $SM || [ $(( $(date +%s) - t0 )) -gt 1500 ]; do sleep 15; done; sleep 25
  if alive $SM; then
    for p in $(ps -u robotic_dog -o pid=,args= | grep -v grep | grep -- "source.train --run_name $SM " | grep -v timeout | awk '{print $1}'); do
      kill -INT $p && echo "$(date -Is) D1 SIGINT $SM python pid $p (smoke done; owner checked by ps -u robotic_dog)" >> $PL; done; sleep 40; fi
  local last=$(grep -a "Learning iteration" $SL | tail -1 | grep -o "[0-9]*/" | tr -d /)
  local ep=$(grep -a "Mean episode length" $SL | awk '{print $NF}' | tail -5 | tr '\n' ' ')
  local rw=$(grep -a "Mean reward" $SL | awk '{print $NF}' | tail -5 | tr '\n' ' ')
  local itt=$(grep -a "Iteration time" $SL | tail -20 | awk '{s+=$3; n++} END{if(n) printf "%.2f", s/n}')
  echo "S94_SMOKE $SM last_it $last tb $(grep -a -c Traceback $SL) nonfinite $(grep -a -c -i "nan\b\|inf\b" $SL) norm_resume $(grep -a -c '\[NORM-RESUME\]' $SL)" \
       "headpen $(grep -a -c '\[HEADPEN\]' $SL) ls $(grep -a -c '\[LS\] GRAM_LEGSHARE=1' $SL) upw $(grep -a -c '\[UPW\]' $SL) teach $(grep -a -c '\[TEACH' $SL)" \
       "flagdelay $(grep -a -c '\[FLAGDELAY\]' $SL) passive $(grep -a -c '\[PASSIVE\]' $SL) d1 $(grep -a -c '\[D1\]' $SL) | load $(grep -a 'Loading model checkpoint' $SL | head -1 | grep -o '[^/]*/model_9999.pt')" \
       "| ep_len last5 $ep | reward last5 $rw | s/it last20 $itt $(date +%m-%d_%H:%M)" >> $ST
  grep -a "\[FLAGDELAY\]\|\[FF\] mode\|\[D1\]\|\[PASSIVE\]" $SL | sed "s/^/S94_LINE $SM /" | cut -c1-1400 >> $ST
  cp $SL logs_console/d1_smoke_$SM.log
  rm -rf $RUNS/*_$SM cache/kit/$SM; echo "$(date -Is) D1 deleted $SM run dir (console log kept as logs_console/d1_smoke_$SM.log)" >> $PL; }
echo "S94_START B-delay smoke GPU$G src $SRCS $(date +%m-%d_%H:%M)" >> $ST
smoke go2w_bdelay_smoke "GRAM_DEP_TRAIN=1 GRAM_PASSIVE_RAND=0.2,0.5 GRAM_PASSIVE_CORNER=0.30 GRAM_FLAG_DELAY_MAX=10"
echo "S94_END $(date +%m-%d_%H:%M)" >> $ST
