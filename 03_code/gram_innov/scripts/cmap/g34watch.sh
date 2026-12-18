#!/bin/bash
# 12-18 G34 batch-1 watcher (read-only; starts / stops nothing). Every 600 s: snapshot -> tmp/p34/g34_watch.txt;
# events (new G34 QUEUE_STATUS lines, Traceback, stall = alive and no new iteration for 30 min, held-out / superset count > 0,
# eval FAILED lines) appended to tmp/p34/g34_events.txt. Exits when all three runs are TRAINED and their 39 eval files exist.
I=/data3/robotic_dog/lyy_ws/gram_innov; cd $I; QS=results/p0/QUEUE_STATUS.txt; W=tmp/p34/g34_watch.txt; EV=tmp/p34/g34_events.txt
declare -A last lastt; seen=$(grep -c "G34" $QS)
ev() { echo "$(date -Is) $*" >> $EV; }
while true; do
  now=$(date +%s); { echo "== $(date -Is)"
  for T in go2w_p34ali_a_s1 go2w_p34ali_b_s1 go2w_p34msym_a_s1; do L=runs/_console/$T.log
    al=$(ps -u robotic_dog -o args= | grep -v grep | grep -c -- "--run_name $T ")
    it=$(grep -a "Learning iteration" $L 2>/dev/null | tail -1 | sed 's/.*iteration \([0-9]*\)\/.*/\1/'); tb=$(grep -a -c Traceback $L 2>/dev/null)
    hl=$(grep -a "\[HOLD\] it~" $L 2>/dev/null | tail -1 | grep -o "held-out: .*redrawn [0-9]*")
    echo "$T alive=$al it=${it:-none} tb=${tb:-0} | $hl"
    [ "${tb:-0}" -gt 0 ] && ! grep -q "TB $T" $EV 2>/dev/null && ev "TB $T Traceback in log"
    echo "$hl" | grep -q "held-out: draws 0 onsets 0 | supersets: draws 0 onsets 0" || { [ -n "$hl" ] && ! grep -q "LEAK $T" $EV 2>/dev/null && ev "LEAK $T $hl"; }
    if [ "$al" -gt 0 ]; then
      if [ "${it:-x}" != "${last[$T]:-y}" ]; then last[$T]=$it; lastt[$T]=$now
      elif [ $((now - ${lastt[$T]:-$now})) -ge 1800 ]; then ev "STALL $T no new iteration for $(( (now - lastt[$T]) / 60 )) min (it ${it})"; lastt[$T]=$now; fi; fi
  done
  n=$(ls results/ca/G1W_P34*9999_*.json results/ca/P34F_*_P34*9999.json 2>/dev/null | wc -l); echo "eval files of the batch: $n / 39"
  grep "FAILED [GP][13][W4]*[F_]*.*P34" logs_console/ca_status.log | tail -3; } > $W.new; mv $W.new $W
  c=$(grep -c "G34" $QS); [ $c -gt $seen ] && { tail -n $((c - seen)) <(grep "G34" $QS) | while read -r l; do ev "QS $l"; done; seen=$c; }
  grep -q "FAILED.*P34.*9999" logs_console/ca_status.log && ! grep -q "EVFAIL" $EV 2>/dev/null && ev "EVFAIL $(grep 'FAILED.*P34.*9999' logs_console/ca_status.log | tail -1 | cut -c1-120)"
  [ $(grep -c "TRAINED G34 P34" $QS) -ge 3 ] && [ $n -ge 39 ] && { ev "DONE all three trained, 39 eval files"; exit 0; }
  sleep 600; done
