#!/bin/bash
# 12-07: refresh index.md / VERIFY.txt after each rebuild of vid_chain3.sh
I=/data3/robotic_dog/lyy_ws/gram_innov; S=$I/scripts/cmap; R=$I/play/videos/1207raw; O=$I/play/videos/1207
until grep -q VID_CHAIN3_FLAT_DONE $R/STATUS; do sleep 300; done
python3 $S/mk_index.py $S/vid_manifest.txt $O >> $R/STATUS 2>&1; echo "INDEX_FLAT_DONE $(date -Is)" >> $R/STATUS
until grep -q VID_CHAIN3_ROUGH_DONE $R/STATUS; do sleep 600; done
python3 $S/mk_index.py $S/vid_manifest.txt $O >> $R/STATUS 2>&1; echo "INDEX_ROUGH_DONE $(date -Is)" >> $R/STATUS
