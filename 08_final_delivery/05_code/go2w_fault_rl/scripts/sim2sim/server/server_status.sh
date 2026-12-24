#!/bin/bash
# One-page progress of the server run (no results are shown).
L="$(cd "$(dirname "$0")/../.." && pwd)/logs"
date '+%F %T %z'
p=$(cat "$L/driver.pid" 2>/dev/null); [ -n "$p" ] && [ -e /proc/$p ] && echo "driver alive, pid $p" || echo "driver not running"
for f in DONE STOPPED STOP; do [ -e "$L/$f" ] && echo "marker: $f"; done
echo "finished cells: $(ls "$L/../code/results/formal"/*.json 2>/dev/null | wc -l) of 33 (36 with plain seed 5)"
grep -E "start |done |validity|stopped|finished" "$L/driver.log" | tail -n 3
grep -E "blocks" "$L/driver.log" | tail -n 1
tail -n 2 "$L/watchdog.log" 2>/dev/null
