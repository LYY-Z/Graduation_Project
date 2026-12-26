#!/bin/bash
# vloop.sh -- independent watcher: every 60 s run validity.py scan (verdict of each new training at its 10000-iteration read point -> tmp/g35/VALIDITY_LOG.txt).  # 运行前需自行设置：把占位符 /path/to/ws、gram_py311_env 换成自己的值
# Start: cd /path/to/ws/gram_innov; setsid nohup bash tmp/g35/validity/vloop.sh > tmp/g35/validity/vloop.out 2>&1 < /dev/null &
# Stop:  touch tmp/g35/validity/STOP (exits within 60 s).  Single instance (flock).  Does not touch qctl.sh / queue.txt / any training.
I=/path/to/ws/gram_innov; V=$I/tmp/g35/validity; PY=/path/to/ws/gram_compatibility/envs/gram_py311_env/bin/python
cd $I; exec 6> $V/vloop.lock; flock -n 6 || { echo "already running"; exit 0; }; echo $$ > $V/vloop.pid
while true; do
  [ -f $V/STOP ] && { echo "$(date -Is) stop file, exit"; rm -f $V/vloop.pid; exit 0; }
  nice $PY $V/validity.py scan 2>&1 | tail -5 | sed "s/^/$(date -Is) scan-output: /"
  date -Is > $V/last_scan.txt; sleep 60
done
