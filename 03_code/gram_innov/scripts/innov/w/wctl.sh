#!/bin/bash
# Second-window controller: every line you type is sent to the running simulation (play.sh).
# Usage: wctl.sh            then type e.g.  kill FL_calf   |   cmd 1 0 0   |   status   |   help   (Ctrl+D or 'bye' to leave)
P=/data3/robotic_dog/lyy_ws/gram_innov/play; CTL=$P/ctl.txt; ST=$P/state.txt
[ -f $CTL ] || { echo "no simulation running (no $CTL). Start play.sh first."; exit 1; }
echo "connected. type commands (help = list, status = state, bye = leave this window; the simulation keeps running)"
while read -e -p "w> " line; do
  [ "$line" = bye ] && break
  [ -z "$line" ] && continue
  history -s "$line"; echo "$line" >> $CTL; sleep 0.8; cat $ST
done
