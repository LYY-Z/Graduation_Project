#!/bin/bash
# Usage: stopjob.sh <exact substring of the target command line>   (never matches itself or the ssh shell)
PAT="$1"
for pid in $(ps -eo pid=); do
  [ "$pid" = "$$" ] && continue; [ "$pid" = "$PPID" ] && continue
  c=$(tr '\0' ' ' < /proc/$pid/cmdline 2>/dev/null) || continue
  case "$c" in *stopjob.sh*|*bash\ -c*) continue;; esac
  case "$c" in *"$PAT"*) echo "kill $pid: ${c:0:100}"; kill -INT $pid;; esac
done
