#!/bin/bash
# g35 incremental backup. Usage: bk35.sh build | ack.  build: stage (tmp/bk35/stage) + tar of files whose md5 differs from tmp/bk35/sent -> tmp/bk35/inc.tar. ack: mark sent.
set -u; I=/path/to/ws/gram_innov; cd $I; B=tmp/bk35; ST=$B/stage; mkdir -p $B
case $1 in
build)
  rm -rf $ST; mkdir -p $ST
  cp_rel() { for f in "$@"; do [ -f "$f" ] && { mkdir -p $ST/$(dirname $f); cp -p "$f" $ST/$f; }; done; }
  cp_rel $(ls results/ca/* 2>/dev/null | grep -E "R18(PHC|MSYM|LSC)S[34][0-9]")
  cp_rel $(ls logs_console/ca/*R18PHCS[34]*.log logs_console/ca/*R18MSYMS[34]*.log logs_console/ca/*R18LSCS[34]*.log 2>/dev/null)
  cp_rel tmp/g35/queue.txt tmp/g35/events.txt tmp/g35/watch.txt tmp/g35/RESTART_NOTES.txt tmp/g35/PRELAUNCH.txt tmp/g35/qctl.sh logs_console/PAUSED_FOR_USER.txt tmp/pp_args.txt
  grep "G35" results/p0/QUEUE_STATUS.txt > $ST/G35_status_lines.txt
  mkdir -p $ST/runs/_console
  for L in runs/_console/go2w_r18phc_s[34].log runs/_console/go2w_r18msym_s[34].log runs/_console/go2w_r18lsc_s[34].log; do [ -f $L ] || continue; b=$(basename $L .log)
    grep -a -E "^GRAM_|^W_|^cmd:|^start:|\[LS\]|\[MAVG\]|\[STIE\]|\[FF\]|\[HEADPEN\]|\[PASSIVE\]|\[CLIPFIX\]" $L | head -60 > $ST/runs/_console/$b.envargs.txt
    grep -a -E "Learning iteration|Mean reward|Mean episode length|Iteration time" $L > $ST/runs/_console/$b.curve.txt; cp -p $L $ST/runs/_console/; d=$(ls -d runs/unitree_go2w_custom/*_$b 2>/dev/null | tail -1)
    [ -n "$d" ] && for c in model_5000.pt model_10000.pt model_14500.pt model_19000.pt model_23499.pt; do [ -f $d/$c ] && { mkdir -p $ST/$d; cp -p $d/$c $ST/$d/; }; done; done
  H1=$(hostname); H2=$(hostname -f 2>/dev/null); A=$(hostname -I 2>/dev/null)
  for f in $(grep -rlI -F -e "$H1" $( [ -n "$H2" ] && echo "-e $H2") $(for a in $A; do echo "-e $a"; done) $ST 2>/dev/null); do sed -i "s/$H1/<host>/g" $f; [ -n "$H2" ] && sed -i "s/$H2/<host>/g" $f; for a in $A; do sed -i "s/$a/<addr>/g" $f; done; done
  find $ST -name "*.log" -size +1M -exec gzip -9 {} \;
  ( cd $ST; find . -type f ! -name MD5SUMS | sort | xargs md5sum > MD5SUMS )
  # second copy on the system disk (not /path/to/datadisk), no big checkpoints; only while the system disk keeps >= 160 GB free
  av=$(df -BG --output=avail / | tail -1 | tr -dc 0-9); if [ "${av:-0}" -ge 160 ]; then mkdir -p /path/to/home_ws/g35_backup; ( cd $ST; tar cf - --exclude=./runs/unitree_go2w_custom . ) | tar xf - -C /path/to/home_ws/g35_backup; else echo "home copy skipped: system disk avail ${av} GB"; fi
  touch $B/sent; rm -rf $B/inc; mkdir -p $B/inc
  comm -23 <(sort $ST/MD5SUMS) <(sort $B/sent) | sed 's/^[0-9a-f]*  //' > $B/inc.list
  ( cd $ST; tar cf - -T ../inc.list MD5SUMS ) > $B/inc.tar
  echo "changed $(wc -l < $B/inc.list) tar $(stat -c %s $B/inc.tar) md5 $(md5sum < $B/inc.tar | cut -c1-32) leftover_host_refs $(grep -rlI -F -e "$H1" $ST 2>/dev/null | wc -l)";;
ack) cp $ST/MD5SUMS $B/sent; sync; echo "acked, synced $(date -Is)";;
esac
