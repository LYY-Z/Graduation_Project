#!/bin/bash
# d3a_auto.sh -- releases the B7 test-set gate without the main thread, once the frozen readout has decided H3 and H4.
# Registered in the freeze record (2026-12-22 late evening, before any A1 evaluation value was read).
# It reads no evaluation value itself: it only checks that the H3/H4 rows of H_summary.md no longer say "待数据",
# archives the readout output (conclusions + pre-written sentences) with md5, then builds/unlocks/queues B7 for valid models only.
cd /path/to/ws/gram_innov || exit 1
G=tmp/g35; R=$G/readout; LOG=$G/d3a_auto.log
say(){ echo "$(date '+%F %T%z') $*" >> $LOG; }
say "started pid $$"
while true; do
  [ -f $G/D3A_AUTO_STOP ] && { say "STOP file, exit"; exit 0; }
  [ -f $G/D3A_DONE ] && { say "D3A_DONE already exists, exit"; exit 0; }
  if [ -f $R/D3A_DATA_READY.txt ] && [ -f $R/LATEST_SERVER.txt ]; then
    D=$(cat $R/LATEST_SERVER.txt); H=$D/H_summary.md
    if [ -f "$H" ] && grep -q '^| H3 ' "$H" && grep -q '^| H4 ' "$H" && ! grep -E '^\| H[1-4] ' "$H" | grep -q '待数据'; then
      A=$G/D3A_ARCHIVE_$(date +%Y%m%d_%H%M%S); mkdir -p $A && cp -r $D/. $A/ && ( cd $A && md5sum H_summary.md H_summary.csv ALL_TABLES.md READOUT_REPORT.CN.md > MD5_D3A.txt 2>/dev/null )
      echo "auto-archived from $D at $(date '+%F %T%z'); H1-H4 categories and pre-written sentences are those in H_summary.md (frozen readout rules); main thread absent (window closed)" > $A/ARCHIVE_NOTE.txt
      say "archived $D -> $A ; md5: $(md5sum $A/H_summary.md | cut -d' ' -f1)"
      sed 's/^KEYS_PHC=.*/KEYS_PHC="R18PHC9999 R18PHCS29999 R18PHCS410000 R18PHCL23499 R18PHCS423499"/' $G/b7_build.sh > $G/b7_build_valid.sh
      rm -f $G/B7_jobs/*.LOCKED $G/B7_jobs/*.txt
      bash $G/b7_build_valid.sh >> $LOG 2>&1
      n=$(cat $G/B7_jobs/B7_all.txt.LOCKED 2>/dev/null | wc -l)
      if [ "$n" -lt 10 ]; then say "B7 build produced $n lines, NOT releasing; exit for main thread"; exit 2; fi
      if grep -q 'PHCS3\|PHCS5' $G/B7_jobs/B7_all.txt.LOCKED; then say "invalid seed key found in B7 jobs, NOT releasing"; exit 3; fi
      touch $G/D3A_DONE; say "D3A_DONE written"
      for f in $G/B7_jobs/*.LOCKED; do mv $f ${f%.LOCKED}; done
      bash $G/evalq/evalq.sh add $G/B7_jobs/B7_all.txt >> $LOG 2>&1; say "B7 queued: $n lines"
      echo "$(date '+%F %T%z') d3a_auto: archive $A, D3A_DONE written, B7 queued ($n lines)" >> logs_console/PAUSED_FOR_USER.txt
      exit 0
    fi
  fi
  sleep 300
done
