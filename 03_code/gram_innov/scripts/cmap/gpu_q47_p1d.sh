#!/bin/bash
# 12-12 gpu_q47 = gpu_q46_p1c.sh with one change (08:10, to get the G1 readout earlier): while G1EVAL exists, at most 3 of our trainings
# while P1-11 s3 is still training, at most 2 once it has finished (its slot then goes to a second G1 eval worker g1b for s3's lines).
# subshells keep running). Order: P1-11 s3, P1-5 S1, S2, then S3, T8, TG. While results/ca/G1EVAL exists (g1_worker.sh alive), at most
# 3 of our trainings run, so one of the 4 slots stays with the G1 eval worker. Same launch / health / registration as gpu_q45 (S98_*).
set -u
I=/data3/robotic_dog/lyy_ws/gram_innov; cd $I; RD=$I/results/ca
source <(sed -n '/^MODE=/,/^pick()/p' scripts/cmap/gpu_q45_p1b.sh | grep -v "^MODE=\|^pick()")
ntrain() { local n=0 p; for p in $(ps -u robotic_dog -o pid=,args= | awk '$2 ~ /lyy_gram_smoke_py311\/bin\/python$/ && /source\.train/ {print $1}'); do n=$((n+1)); done; echo $n; }
pick2() { while true; do
    cap=3; alive go2w_p1m_s3 || cap=2; if [ ! -f $RD/G1EVAL ] || [ $(ntrain) -lt $cap ]; then for g in 0 1; do [ $(ours $g) -lt 2 ] && { echo $g; return; }; done; fi
    sleep 60; done; }
health() { local T=$1 L=runs/_console/$1.log K=$2
  echo "S98_H$K $T $(grep -a 'Learning iteration' $L | tail -1 | tr -s ' ' | cut -c1-40) | ep_len last5 $(grep -a 'Mean episode length' $L | tail -5 | awk '{print $NF}' | tr '\n' ' ')" \
       "| reward last5 $(grep -a 'Mean reward' $L | tail -5 | awk '{print $NF}' | tr '\n' ' ') | noise $(grep -a 'Mean action noise std' $L | tail -1 | awk '{print $NF}') | tb $(grep -a -c Traceback $L) nonfinite $(grep -a -c -i -w 'nan\|inf' $L)" \
       "| s/it last20 $(grep -a 'Iteration time' $L | tail -20 | awk '{s+=$3; n++} END{if(n) printf "%.2f", s/n}') $(date +%m-%d_%H:%M)" >> $ST; }
echo "S98_GO3 (gpu_q47, remaining 3) $(date +%m-%d_%H:%M)" >> $ST
for T in go2w_p15s3_s1 go2w_p15t8_s1 go2w_p15tg_s1; do SD=${T##*_s}
  [ -n "$(ls -d $RUNS/*_$T 2>/dev/null)" ] && { echo "S98_SKIP $T exists" >> $ST; continue; }
  G=$(pick2); launch $T "${EX[$T]}" $NIT $SD $G
  ( L=runs/_console/$T.log; sleep 240; grep -a -q Traceback $L && echo "S98_TB_AT_START $T $(date +%m-%d_%H:%M)" >> $ST
    until grep -a -q "Learning iteration $((B0 + 499))/" $L || ! alive $T; do sleep 120; done; health $T 500
    until grep -a -q "Learning iteration $((B0 + 1399))/" $L || ! alive $T; do sleep 120; done; health $T 1400
    while alive $T; do sleep 120; done; sleep 30
    d=$(ls -d $RUNS/*_$T | tail -1); ck=$(ls $d | grep "^model_[0-9]*.pt$" | sort -t_ -k2 -n | tail -1); health $T END
    echo "S98_TRAINED $T $ck (expected $LAST) dir $(basename $d) tb=$(grep -a -c Traceback $L) $(date +%m-%d_%H:%M)" >> $ST
    [ "$ck" = $LAST ] && { grep -q "^${KEY[$T]}|" $SC/cm_models.txt || echo "${KEY[$T]}|$T|contextual_rl|full|$LAST" >> $SC/cm_models.txt; } ) &
  sleep 60
done
wait
echo "S98_ALL_TRAINED (gpu_q47) $(date +%m-%d_%H:%M)" >> $ST
