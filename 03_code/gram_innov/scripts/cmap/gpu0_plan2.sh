#!/bin/bash
# 12-09 22:10 GPU0 plan v2 (coordinator 22:05): the specialists (spec_run.sh run, already running), then the teacher stage
# (tmp/teach_go -> teach_run.sh run; tmp/teach_skip -> skipped), then nothing new: logs S46_G0_IDLE when GPU0 has none of our trainings.
I=/data3/robotic_dog/lyy_ws/gram_innov; SC=$I/scripts/cmap; ST=$I/logs_console/sp_status.log
cd $I
alive_sh() { ps -u robotic_dog -o args= | grep -v grep | grep -q "$1"; }
ours_gpu() { nvidia-smi --query-compute-apps=pid --format=csv,noheader -i $1 | while read -r p; do
      tr '\0' ' ' < /proc/$p/cmdline 2>/dev/null | grep -E -q "lyy_ws.*(source.train|train_moe_ft)" && echo x; done | wc -l; }
echo "S46_G0_PLAN2_START $(date +%m-%d_%H:%M)" >> $ST
while alive_sh "spec_run.sh run"; do sleep 120; done
echo "S46_G0 specialists ended $(date +%m-%d_%H:%M)" >> $ST
until [ -f tmp/teach_go ] || [ -f tmp/teach_skip ]; do sleep 60; done
if [ -f tmp/teach_go ]; then bash $SC/teach_run.sh run; echo "S46_G0 teacher stage ended $(date +%m-%d_%H:%M)" >> $ST
else echo "S46_G0 teacher stage skipped: $(head -1 tmp/teach_skip) $(date +%m-%d_%H:%M)" >> $ST; fi
until [ "$(ours_gpu 0)" = 0 ]; do sleep 60; done
echo "S46_G0_IDLE GPU0 has none of our trainings $(date +%m-%d_%H:%M)" >> $ST
