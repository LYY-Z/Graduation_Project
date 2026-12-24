#!/bin/bash
# Ends the driver's process group (only processes of that group running from our venv). Finished shards are kept.
B="$(cd "$(dirname "$0")/../.." && pwd)"; g=$(cat "$B/logs/driver.pid") || exit 1
members() { ps -e -o pid=,pgid=,args= | awk -v g="$g" -v v="$B/venv/bin/python" '$2==g && index($0, v) {print $1}'; }
m=$(members); echo "group $g: $(echo $m | wc -w) processes"; [ -n "$m" ] && kill -TERM $m; sleep 8
m=$(members); [ -n "$m" ] && kill -KILL $m; sleep 1; echo "left: $(members | wc -l)"
