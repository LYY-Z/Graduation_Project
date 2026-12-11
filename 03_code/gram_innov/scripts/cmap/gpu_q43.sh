#!/bin/bash
# 12-12 D1 / branch B plateau extension (master plan N3/M1 + design §6.1 J3: neither arm flat at it 3000 -> both +1500):
# B-base on GPU0 from go2w_bbase_s1 model_12998, B-delay on GPU1 from go2w_bdelay_s1 model_12998, 1500 its each, same switches. Health checks at it 500 / 1500 (episode length, reward, tracebacks, non-finite; no decisions).
# Status lines S96_* in logs_console/sp_status.log. No evaluation is queued here.
set -u
I=/data3/robotic_dog/lyy_ws/gram_innov; cd $I
ST=logs_console/sp_status.log; PL=logs_console/PAUSED_FOR_USER.txt; RUNS=runs/unitree_go2w_custom
COM="GRAM_FAULT_FAMILY=1 GRAM_FF_MODE=kdead GRAM_HEAD_PEN=1 GRAM_LEGSHARE=1 GRAM_SAVE_EVERY=500 GRAM_NORM_RESUME_COUNT=1 GRAM_DEP_TRAIN=1 GRAM_PASSIVE_RAND=0.2,0.5 GRAM_PASSIVE_CORNER=0.30"
alive() { ps -u robotic_dog -o args= | grep -v grep | grep -q -- "--run_name $1 "; }
ngpu() { local u=$(nvidia-smi --query-gpu=index,uuid --format=csv,noheader | awk -F', ' -v g=$1 '$1==g{print $2}') n=0
  for p in $(nvidia-smi --query-compute-apps=gpu_uuid,pid --format=csv,noheader | awk -F', ' -v u=$u '$1==u{print $2}'); do
    ps -o args= -p $p 2>/dev/null | grep -q lyy_ws && n=$((n+1)); done; echo $n; }
health() { local T=$1 L=runs/_console/$1.log K=$2
  echo "S96_H$K $T $(grep -a 'Learning iteration' $L | tail -1 | tr -s ' ' | cut -c1-40) | ep_len last5 $(grep -a 'Mean episode length' $L | tail -5 | awk '{print $NF}' | tr '\n' ' ')" \
       "| reward last5 $(grep -a 'Mean reward' $L | tail -5 | awk '{print $NF}' | tr '\n' ' ') | tb $(grep -a -c Traceback $L) nonfinite $(grep -a -c -i -w 'nan\|inf' $L)" \
       "| s/it last20 $(grep -a 'Iteration time' $L | tail -20 | awk '{s+=$3; n++} END{if(n) printf "%.2f", s/n}') $(date +%m-%d_%H:%M)" >> $ST; }
arm() {   # arm <tag> <gpu> <extra env> <source tag>
  local T=$1 G=$2 L=runs/_console/$1.log SRCS=$(ls $RUNS | grep "_$4$" | tail -1)
  until [ "$(ngpu $G)" -le 1 ]; do sleep 60; done
  ( export $COM $3; AR=$(sed "s/--max_iterations 10000/--max_iterations 1500/" tmp/pp_args.txt)
    bash scripts/run_wfam.sh $G $T 10 $AR --load_run $SRCS --checkpoint model_12998.pt >> $ST )
  echo "$(date -Is) D1/branch B started $T (plateau extension 1500 it, GPU$G, from $SRCS model_12998; $COM $3; GPU$G had $(ngpu $G) lyy_ws processes before)" >> $PL
  echo "S96_START $T gpu$G $(date +%m-%d_%H:%M)" >> $ST
  sleep 240; grep -a -q Traceback $L && echo "S96_TB_AT_START $T $(date +%m-%d_%H:%M)" >> $ST
  until grep -a -q "Learning iteration 13499/" $L || ! alive $T; do sleep 120; done; health $T 500
  until grep -a -q "Learning iteration 14399/" $L || ! alive $T; do sleep 120; done; health $T 1400
  while alive $T; do sleep 120; done; sleep 30
  local d=$(ls -d $RUNS/*_$T | tail -1) ck=$(ls $(ls -d $RUNS/*_$T | tail -1) | grep "^model_[0-9]*.pt$" | sort -t_ -k2 -n | tail -1)
  health $T END
  echo "S96_TRAINED $T $ck dir $(basename $d) tb=$(grep -a -c Traceback $L) $(date +%m-%d_%H:%M)" >> $ST; }
echo "S96_GO $(date +%m-%d_%H:%M)" >> $ST
( arm go2w_bbasex_s1 0 "" go2w_bbase_s1 ) &
sleep 20
( arm go2w_bdelayx_s1 1 "GRAM_FLAG_DELAY_MAX=10" go2w_bdelay_s1 ) &
wait
echo "S96_END $(date +%m-%d_%H:%M)" >> $ST
