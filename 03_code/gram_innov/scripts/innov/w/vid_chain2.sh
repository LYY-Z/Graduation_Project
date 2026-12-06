#!/bin/bash
# 12-07: after the main recorder chain ends, record the G6 picks, then build all captioned / side-by-side clips (mk_videos.py).
I=/data3/robotic_dog/lyy_ws/gram_innov; S=$I/scripts/cmap; R=$I/play/videos/1207raw; O=$I/play/videos/1207
until grep -q REC_DONE $R/STATUS; do sleep 60; done
SCEN=$S/sc_search.txt $S/rec_v1207.sh $S/rec_search_jobs.txt
mkdir -p $O; python3 $S/mk_videos.py $S/vid_manifest.txt $R $O
echo "VID_CHAIN2_DONE $(date -Is)" >> $R/STATUS
