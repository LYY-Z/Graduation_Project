#!/bin/bash
# Server-side wait (12-10 coordinator: few local ssh launches). Prints new event lines vs the snapshot tmp/waitev.snap and
# exits as soon as there is at least one, or after ${1:-560} s. Events: status lines S5x/S6x, result jsons of interest, trace npz.
I=/data3/robotic_dog/lyy_ws/gram_innov; cd $I; SN=tmp/waitev.snap; touch $SN
ev() { grep -E "^S(5[3-9]|6[0-9])_" logs_console/sp_status.log | grep -v QUEUED | cut -c1-400
       ls results/ca | grep -E "^(B2_SPK|B2_TCH|MIDA_MMLo|SPC_e_5s_SPCe|B2_RJ|B2_PLR).*json$"; ls results/ca/trace | grep npz; }
t=0; while [ $t -lt ${1:-560} ]; do
  ev | sort > tmp/waitev.cur; n=$(comm -13 $SN tmp/waitev.cur)
  [ -n "$n" ] && { echo "$n"; cp tmp/waitev.cur $SN; exit 0; }
  sleep 30; t=$((t+30)); done
echo "(no new events in ${1:-560} s)"
