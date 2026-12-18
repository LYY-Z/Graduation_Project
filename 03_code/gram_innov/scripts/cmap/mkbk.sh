#!/bin/bash
# 12-18 backup before the 12-19 power cut (coordinator order B). Read-only on everything except tmp/bk/. Usage: mkbk.sh p34|r18|ckpt
# Builds tmp/bk/<set>.tar of a staging tree (paths relative to gram_innov), with MD5SUMS (per file) inside; text files scrubbed of
# this machine's host names / addresses (replaced by <host> / <addr>; only counts are printed, never the values).
set -u; I=/data3/robotic_dog/lyy_ws/gram_innov; cd $I; SET=$1; ST=tmp/bk/stage_$SET; rm -rf $ST; mkdir -p $ST
cp_rel() { for f in "$@"; do [ -f "$f" ] && { mkdir -p $ST/$(dirname $f); cp -p "$f" $ST/$f; }; done; }
case $SET in
p34)
  cp_rel $(ls results/ca/* | grep -E "P34|G34T_")
  cp_rel results/p0/* tmp/p34/* tmp/g34_ev_*.txt tmp/pp_args.txt tmp/G34_GO tmp/G34B2_GO logs_console/PAUSED_FOR_USER.txt logs_console/ca_status.log logs_console/sp_status.log
  cp_rel logs_console/g34*.out logs_console/b2chain*.out
  cp_rel scripts/cmap/p34_*.py scripts/cmap/g34probe.sh* scripts/cmap/ut_p34.py scripts/cmap/cm_models.txt scripts/cmap/ca_jobs_d1c.txt scripts/cmap/d1_worker2.sh scripts/cmap/d1_worker.sh scripts/run_wfam.sh
  cp_rel code/gram_wfam/source/envs/fault_family.py* code/gram_wfam/source/algs/gram/legshare.py* code/gram_w/source/algs/gram/legshare.py*
  cp_rel $(ls logs_console/ca/*P34*.log logs_console/ca/G34T_*.log 2>/dev/null)
  mkdir -p $ST/runs/_console; for L in runs/_console/go2w_p34*.log; do b=$(basename $L .log)
    grep -a "\[HOLD\]" $L > $ST/runs/_console/$b.HOLD.txt; grep -a -E "^GRAM_|^W_|^cmd:|\[LS\]|\[LSFIX\]|\[MAVG\]|\[STIE\]|\[FF\]|\[HEADPEN\]|\[PASSIVE\]|\[CLIPFIX\]" $L | head -60 > $ST/runs/_console/$b.envargs.txt
    grep -a -E "Learning iteration|Mean reward|Mean episode length|Iteration time" $L > $ST/runs/_console/$b.curve.txt; cp -p $L $ST/runs/_console/; done
  grep -E "G34|P34" results/p0/QUEUE_STATUS.txt > $ST/G34_status_lines.txt;;
r18)
  cp_rel $(ls results/ca/* | grep -E "R18(LSC|MSYM|PHC|PANCL)")
  mkdir -p $ST/runs/_console; for T in r18lsc_s1 r18lsc_s2 r18msym_s1 r18msym_s2 r18phc_s1 r18phc_s2 r18phc23_s1 r18msym23_s1 r18panc23_s1; do
    L=runs/_console/go2w_$T.log; cp -p $L $ST/runs/_console/; grep -a -E "^GRAM_|^W_|^cmd:" $L | head -60 > $ST/runs/_console/go2w_$T.envargs.txt; done
  cp_rel $(ls logs_console/ca/*R18LSC*.log logs_console/ca/*R18MSYM*.log logs_console/ca/*R18PHC*.log logs_console/ca/*R18PANCL*.log 2>/dev/null);;
ckpt)
  R=runs/unitree_go2w_custom; : > $ST/CHECKPOINT_MANIFEST.txt
  echo "# key | run | checkpoint path (relative to gram_innov) | bytes | md5   -- every read point in scripts/cmap/cm_models.txt whose key starts R18 or P34, written $(date -Is)" >> $ST/CHECKPOINT_MANIFEST.txt
  grep -E "^(R18|P34)" scripts/cmap/cm_models.txt | while IFS='|' read k run a b ck; do d=$(ls -d $R/*_$run 2>/dev/null | tail -1); f=$d/$ck
    [ -f "$f" ] && echo "$k | $run | $f | $(stat -c %s $f) | $(md5sum < $f | cut -c1-32)" >> $ST/CHECKPOINT_MANIFEST.txt || echo "$k | $run | $f | MISSING" >> $ST/CHECKPOINT_MANIFEST.txt; done
  for x in "r18lsc_s1 model_10000.pt" "r18lsc_s2 model_10000.pt" "r18lsc_s2 model_23499.pt" "r18msym_s1 model_10000.pt" "r18msym_s2 model_10000.pt" "r18msym_s2 model_14499.pt" \
           "r18phc_s1 model_9999.pt" "r18phc_s2 model_9999.pt" "r18phc23_s1 model_23499.pt" "r18msym23_s1 model_23499.pt" "r18panc23_s1 model_23499.pt" \
           "p34ali_a_s1 model_9999.pt" "p34ali_b_s1 model_9999.pt" "p34msym_a_s1 model_9999.pt" "p34msym_b_s1 model_9999.pt" "p34fix_a_s1 model_9999.pt" "p34fix_b_s1 model_9999.pt"; do
    set -- $x; d=$(ls -d $R/*_go2w_$1 2>/dev/null | tail -1); [ -n "$d" ] && [ -f $d/$2 ] && { mkdir -p $ST/$d; cp -p $d/$2 $ST/$d/; }; done;;
esac
# scrub (text files only): host names and addresses of this machine
H1=$(hostname); H2=$(hostname -f 2>/dev/null); A=$(hostname -I 2>/dev/null); n=0
for f in $(grep -rlI -F -e "$H1" $( [ -n "$H2" ] && echo "-e $H2") $(for a in $A; do echo "-e $a"; done) $ST 2>/dev/null); do
  sed -i "s/$H1/<host>/g" $f; [ -n "$H2" ] && sed -i "s/$H2/<host>/g" $f; for a in $A; do sed -i "s/$a/<addr>/g" $f; done; n=$((n+1)); done
left=$(grep -rlI -F -e "$H1" $(for a in $A; do echo "-e $a"; done) $ST 2>/dev/null | wc -l)
find $ST -name "*.log" -size +1M -exec gzip -9 {} \;
( cd $ST; find . -type f ! -name MD5SUMS | sort | xargs md5sum > MD5SUMS )
tar cf tmp/bk/$SET.tar -C $ST . ; echo "$SET: files $(($(wc -l < $ST/MD5SUMS))) bytes $(du -sb $ST | cut -f1) tar $(stat -c %s tmp/bk/$SET.tar) md5 $(md5sum < tmp/bk/$SET.tar | cut -c1-32) scrubbed $n files, host/addr left $left"
