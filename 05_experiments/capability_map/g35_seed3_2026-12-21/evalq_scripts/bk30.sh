#!/bin/bash
# bk30.sh -- server-side backup loop, every 30 min (2026-12-21). Copies SMALL things and the main read-point checkpoints of every g35 training to the SYSTEM disk  # 运行前需自行设置：把占位符 /path/to/ws、/path/to/home_ws、/path/to/datadisk、gram_py311_env 换成自己的值
# (/path/to/home_ws/g35_backup/bk30/, not /path/to/datadisk). Never copies a file when the system disk would drop below 160 GB free. Verifies every copy by checksum.
# Start: cd /path/to/ws/gram_innov; setsid nohup bash tmp/g35/bk30/bk30.sh loop > tmp/g35/bk30/bk30.out 2>&1 < /dev/null &
# Once: bk30.sh once      Stop: touch tmp/g35/bk30/STOP (exits within a minute)       Log: tmp/g35/bk30/BACKUP30_LOG.txt (copy in bk30/ on the system disk)
# What: extraction files (tmp/g35/extract: old / evalq / new), backlog-eval raw outputs (tmp/g35/evalq/out), control files (validity log, evalq jobs/events, queue,
#       events, watch, B7_READY, DEVIATIONS), main read-point checkpoints (10000-it runs: model_9999; 23500-it runs: model_10000 + model_23499; old seed 1/2 main points).
set -u
I=/path/to/ws/gram_innov; G=$I/tmp/g35; B=/path/to/home_ws/g35_backup/bk30; L=$G/bk30/BACKUP30_LOG.txt; MINFREE=160
PY=/path/to/ws/gram_compatibility/envs/gram_py311_env/bin/python; RUNS=$I/runs/unitree_go2w_custom
mkdir -p $B/extract $B/evalq_out $B/control $B/ckpt $G/bk30
lg() { echo "$(date -Is) $*" | tee -a $L >> $B/BACKUP30_LOG.txt; }
free_gb() { df -BG --output=avail / | tail -1 | tr -dc 0-9; }
sync_dir() {   # sync_dir <src> <dst> : rsync, then checksum dry-run must report no difference
  local n d; rsync -a --out-format=%n "$1" "$2" > $G/bk30/last_rsync.txt 2>&1 || { lg "RSYNC ERROR $1"; return 1; }
  n=$(grep -c -v '/$' $G/bk30/last_rsync.txt); d=$(rsync -a -c -n --out-format=%n "$1" "$2" | grep -v '/$' | wc -l); lg "sync $1 -> $2: $n transferred, $d differ after checksum check"; [ "$d" = 0 ]; }
cp_ck() {   # cp_ck <src file> <dst dir>
  local s=$1 d=$2/$(basename $1); [ -f $s ] || return 0; mkdir -p $2
  if [ -f $d ] && cmp -s $s $d; then return 0; fi
  [ $(free_gb) -lt $((MINFREE + 1)) ] && { lg "SKIP $s: system disk free $(free_gb) GB"; return 1; }
  cp -p $s $d.part && mv $d.part $d && cmp -s $s $d && lg "ckpt $s -> $d md5 $(md5sum < $d | cut -c1-32)" || lg "COPY FAILED $s"; }
once() {
  lg "== backup round start; system disk free $(free_gb) GB"
  nice $PY $G/extract.py new > $G/bk30/extract_new.out 2>&1; tail -1 $G/bk30/extract_new.out | tee -a $L >> $B/BACKUP30_LOG.txt
  nice $PY $G/extract.py evalq > $G/bk30/extract_evalq.out 2>&1; tail -1 $G/bk30/extract_evalq.out | tee -a $L >> $B/BACKUP30_LOG.txt
  # control files
  for f in VALIDITY_LOG.txt queue.txt events.txt watch.txt RESTART_NOTES.txt SEALED.txt B7_READY.txt DEVIATIONS_evalq.txt DRIFT_CHECK.txt; do [ -f $G/$f ] && cp -p $G/$f $B/control/; done
  mkdir -p $B/control/evalq $B/control/validity; for f in jobs.txt events.txt RESTART_NOTES.txt evalq.sh evq_one.sh baseline_stale.txt; do [ -f $G/evalq/$f ] && cp -p $G/evalq/$f $B/control/evalq/; done
  rsync -a $G/evalq/gen/ $B/control/evalq/gen/; rsync -a $G/evalq/fail/ $B/control/evalq/fail/ 2>/dev/null
  for f in validity.py vloop.sh VALIDITY_DRYRUN.txt; do [ -f $G/validity/$f ] && cp -p $G/validity/$f $B/control/validity/; done
  cp -p $G/extract.py $G/bk30/bk30.sh $B/control/ 2>/dev/null
  sync_dir $G/extract/ $B/extract/
  if [ $(free_gb) -ge $((MINFREE + 5)) ]; then sync_dir $G/evalq/out/ $B/evalq_out/; else lg "SKIP evalq/out: system disk free $(free_gb) GB"; fi
  # main read-point checkpoints
  for spec in go2w_r18phc_s1:9999 go2w_r18phc_s2:9999 go2w_r18phc23_s1:10000,23499 go2w_r18msym_s1:10000 go2w_r18msym_s2:10000 go2w_r18msym23_s1:10000,23499 go2w_r18lsc_s1:10000 go2w_r18lsc_s2:10000,23499; do
    r=${spec%%:*}; for n in $(echo ${spec#*:} | tr , ' '); do d=$(ls -d $RUNS/*_$r 2>/dev/null | tail -1); [ -n "$d" ] && cp_ck $d/model_$n.pt $B/ckpt/$r; done; done
  grep -v '^#' $G/queue.txt | while IFS='|' read -r run net seed iters key xenv reads prio; do [ -z "$run" ] && continue
    d=$(ls -d $RUNS/*_$run 2>/dev/null | tail -1); [ -z "$d" ] && continue
    if [ "$iters" = 10000 ]; then ms="9999"; else ms="10000 $((iters - 1))"; fi
    for n in $ms; do cp_ck $d/model_$n.pt $B/ckpt/$run; done; done
  ( cd $B && find . -type f ! -name MD5SUMS ! -name '*.part' | sort | xargs md5sum > MD5SUMS ); lg "MD5SUMS $(wc -l < $B/MD5SUMS) files, bk30 size $(du -sh $B | cut -f1), system disk free $(free_gb) GB"
  date -Is > $G/bk30/last_round.txt; }
case "${1:-once}" in
  once) once;;
  loop) exec 6> $G/bk30/bk30.lock; flock -n 6 || { echo already running; exit 0; }; echo $$ > $G/bk30/bk30.pid
        while true; do [ -f $G/bk30/STOP ] && { lg "STOP file: exit"; rm -f $G/bk30/bk30.pid; exit 0; }; once; for i in $(seq 1 30); do [ -f $G/bk30/STOP ] && break; sleep 60; done; done;;
esac
