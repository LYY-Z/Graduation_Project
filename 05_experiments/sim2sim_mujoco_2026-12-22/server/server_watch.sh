#!/bin/bash
# Watchdog, same rules as watch_formal.ps1. Start detached:  bash server_watch.sh start [workers]
# No new line in driver.log for 30 min -> end the driver's process group and start it again (at most 5 times).
# Writes logs/watchdog.log, logs/DONE or logs/STOPPED. Safe stop of everything: touch logs/STOP
B="$(cd "$(dirname "$0")/../.." && pwd)"; L="$B/logs"; SELF="$(cd "$(dirname "$0")" && pwd)/server_watch.sh"
WORKERS=${2:-40}; STALL=1800; MAX=5
if [ "$1" = start ]; then
  setsid nohup nice -n 19 bash "$SELF" loop "$WORKERS" >> "$L/console.out" 2>&1 < /dev/null &
  sleep 1; echo "watchdog pid $(cat "$L/watchdog.pid")"; exit 0
fi
echo $$ > "$L/watchdog.pid"
say() { echo "$(date '+%F %T %z') $*" >> "$L/watchdog.log"; }
# only processes of the recorded group that run from our own venv are touched
members() { local g; g=$(cat "$L/driver.pid" 2>/dev/null) || return; ps -e -o pid=,pgid=,args= | awk -v g="$g" -v v="$B/venv/bin/python" '$2==g && index($0, v) {print $1}'; }
alive() { local p; p=$(cat "$L/driver.pid" 2>/dev/null) && tr '\0' ' ' < "/proc/$p/cmdline" 2>/dev/null | grep -q "$B/code/run_formal.py"; }
stop_driver() { local m; m=$(members); [ -n "$m" ] && kill -TERM $m 2>/dev/null; sleep 10; m=$(members); [ -n "$m" ] && kill -KILL $m 2>/dev/null; }
n=0; since=$(date +%s)
say "watching, pid $$, stall ${STALL}s, at most $MAX restarts, workers $WORKERS"
while true; do
  if [ -e "$L/STOP" ]; then stop_driver; say "STOP file found: processes ended"; break; fi
  last=$(grep -v '^[[:space:]]*$' "$L/driver.log" | tail -n 1)
  if ! alive; then
    case "$last" in
      *"driver finished"*) { date '+%F %T %z'; echo "$last"; } > "$L/DONE"; say "driver finished: DONE written"; break;;
      *"stopped: check the interface"*|*"stopped after two failures"*) echo "$last" > "$L/STOPPED"; say "driver stopped by itself: not restarting"; break;;
    esac
  fi
  now=$(date +%s); m=$(stat -c %Y "$L/driver.log"); [ "$m" -lt "$since" ] && m=$since
  if [ $((now - m)) -gt $STALL ]; then
    if [ $n -ge $MAX ]; then stop_driver; echo "restart limit reached" > "$L/STOPPED"; say "restart limit reached: processes ended"; break; fi
    n=$((n + 1)); say "no new line for $((now - m))s: restart $n of $MAX"
    stop_driver; say "restarted: $(bash "$B/code/server/server_start.sh" all "$WORKERS")"; since=$(date +%s)
  fi
  sleep 60
done
