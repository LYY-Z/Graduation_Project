#!/bin/bash
# Linux counterpart of start_formal.ps1: runs the frozen run_formal.py detached and at the lowest priority.
# Layout: <base>/{venv,code,weights,logs}; this file lives in <base>/code/server.
#   bash server_start.sh healthy|all [workers]
# The evaluation code and reading rule are the same files; only this wrapper differs: setsid/nohup/nice instead of the
# Windows detached process, flock instead of the msvcrt lock, no sleep prevention.
set -e
B="$(cd "$(dirname "$0")/../.." && pwd)"
STAGE=${1:?healthy or all}; WORKERS=${2:-40}
mkdir -p "$B/logs"
[ -e "$B/logs/STOP" ] && { echo "remove $B/logs/STOP first"; exit 1; }
setsid nohup bash -c '
  exec 9>"$0/logs/driver.lock"
  flock -n 9 || { echo "another driver holds the lock"; exit 1; }
  echo $$ > "$0/logs/driver.pid"
  cd "$0/code" && PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 \
    exec nice -n 19 "$0/venv/bin/python" "$0/code/run_formal.py" --weights "$0/weights" --logs "$0/logs" --stage "$1" --workers "$2"
' "$B" "$STAGE" "$WORKERS" >> "$B/logs/console.out" 2>&1 < /dev/null &
sleep 2
echo "driver pid (= process group) $(cat "$B/logs/driver.pid")"
