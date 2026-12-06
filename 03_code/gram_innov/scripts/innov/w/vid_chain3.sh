#!/bin/bash
# 12-07: rebuild the captioned clips once the K2 flat clips exist (and again after the K2 rough clips). Resumable.
I=/data3/robotic_dog/lyy_ws/gram_innov; S=$I/scripts/cmap; R=$I/play/videos/1207raw; O=$I/play/videos/1207
until grep -q VID_CHAIN2_DONE $R/STATUS && grep -q "checkpoint K2r" $R/STATUS_K2; do sleep 120; done
python3 $S/mk_videos.py $S/vid_manifest.txt $R $O; echo "VID_CHAIN3_FLAT_DONE $(date -Is)" >> $R/STATUS
until grep -q REC_K2_DONE $R/STATUS_K2; do sleep 600; done
python3 $S/mk_videos.py $S/vid_manifest.txt $R $O; echo "VID_CHAIN3_ROUGH_DONE $(date -Is)" >> $R/STATUS
