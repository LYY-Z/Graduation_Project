#!/bin/bash
# 12-18 incremental backup (coordinator update: power cut possibly any time). Usage: bkinc.sh build | ack
# build: refresh stages p34 and ckpt (mkbk.sh), tar the files whose md5 differs from what the local side has acknowledged
#        (tmp/bk/<set>.sent) into tmp/bk/inc.tar (paths prefixed p34/ or ckpt/; both MD5SUMS files always included). ack: mark sent; sync.
I=/data3/robotic_dog/lyy_ws/gram_innov; cd $I/tmp/bk
case $1 in
build) cd $I; bash tmp/p34/mkbk.sh p34 > tmp/bk/p34.build.txt; bash tmp/p34/mkbk.sh ckpt > tmp/bk/ckpt.build.txt; cd tmp/bk; rm -rf inc; mkdir inc
  for s in p34 ckpt; do mkdir -p inc/$s; touch $s.sent
    comm -23 <(sort stage_$s/MD5SUMS) <(sort $s.sent) | sed 's/^[0-9a-f]*  //' > inc/$s.list
    ( cd stage_$s; tar cf - -T ../inc/$s.list MD5SUMS ) | tar xf - -C inc/$s; done
  tar cf inc.tar -C inc p34 ckpt; echo "changed p34 $(wc -l < inc/p34.list) ckpt $(wc -l < inc/ckpt.list) tar $(stat -c %s inc.tar) md5 $(md5sum < inc.tar | cut -c1-32)";;
ack) for s in p34 ckpt; do cp stage_$s/MD5SUMS $s.sent; done; sync; echo "acked, synced $(date -Is)";;
esac
