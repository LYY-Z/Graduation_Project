#!/bin/bash
# 12-18 G34 batch 2 chain (coordinator 12-18 16:2x: server loses power 12-19; GPUs used fully tonight, gate tmp/G34B2_GO set by the coordinator).
# msymB: prep (60-it smoke + eval-line load test) then run, both through g34probe.sh; launch() waits for a free training slot (cap 3), i.e. after msymA ends.
# fixA / fixB: only after both ali trainings have ended (coordinator order), then prep + run each, in parallel.
I=/data3/robotic_dog/lyy_ws/gram_innov; cd $I; PL=logs_console/PAUSED_FOR_USER.txt
alive() { ps -u robotic_dog -o args= | grep -v grep | grep -q -- "--run_name $1 "; }
chain() { bash scripts/cmap/g34probe.sh $1 prep >> logs_console/g34prep_$1.out 2>&1 && bash scripts/cmap/g34probe.sh $1 run >> logs_console/g34run_$1.out 2>&1; }
case $1 in
  msymB) chain msymB;;
  fix) sleep 60; while alive go2w_p34ali_a_s1 || alive go2w_p34ali_b_s1 || ! grep -q "QUEUED G34 P34ALIA9999 " results/p0/QUEUE_STATUS.txt || ! grep -q "QUEUED G34 P34ALIB9999 " results/p0/QUEUE_STATUS.txt; do
         { alive go2w_p34ali_a_s1 || alive go2w_p34ali_b_s1; } || grep -q "FAILED G34 P34ALI\|STOPPED G34 P34ALI" results/p0/QUEUE_STATUS.txt && ! { alive go2w_p34ali_a_s1 || alive go2w_p34ali_b_s1; } && break
         sleep 60; done
       echo "$(date -Is) b2chain: both ali trainings ended; starting fixA and fixB (prep + run)" >> $PL
       chain fixA & sleep 5; chain fixB & wait;;
esac
