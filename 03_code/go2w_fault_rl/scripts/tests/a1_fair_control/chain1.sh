#!/bin/bash
cd /path/to/ws/gram_innov
while ps -u SERVER_USER -o args= | grep -a -- "--run_name go2w_a1_smoke60 " | grep -v grep > /dev/null; do sleep 10; done
echo "$(date -Is) a1-agent: B1 14-line eval smoke (gram_w_c, 64 envs, sequential, GPU1) started" >> logs_console/PAUSED_FOR_USER.txt
bash tmp/g35/a1/eval14.sh 1
echo "$(date -Is) a1-agent: B1 14-line eval smoke finished; starting B2 canary (6 old seed-1/2 eval lines from gram_w_c, GPU1)" >> logs_console/PAUSED_FOR_USER.txt
bash tmp/g35/a1/canary.sh 1 gram_w_c tmp/g35/a1/canary_copy G1W_R18MSYML10000_fa0 G1W_R18LSCS210000_fa0 G1W_R18PHCL10000_fa0 P1TW_g_R18MSYML10000 P1TW_g_R18LSCS210000 P1TW_g_R18PHCL10000
echo "$(date -Is) a1-agent: B2 canary finished" >> logs_console/PAUSED_FOR_USER.txt
