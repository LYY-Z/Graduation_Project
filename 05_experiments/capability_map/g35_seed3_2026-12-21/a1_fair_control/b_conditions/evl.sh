#!/bin/bash
# manual re-implementation of qctl.sh evlines() ; usage evl.sh <key> <ckpt> <EPRE>  # 运行前需自行设置：把占位符 /path/to/ws、gram_py311_env 换成自己的值
I=/path/to/ws/gram_innov; cd $I; SC=$I/scripts/cmap; PY=/path/to/ws/gram_compatibility/envs/gram_py311_env/bin/python
K=$1; ck=$2; e=$3
{ $PY $SC/p1b_jobs.py dev $K $ck; $PY $SC/p1b_jobs.py tc $K $ck; } | sed "s/GRAM_LEGSHARE=1 //" |
 awk -F'|' -v m=0 -v e="$e" 'BEGIN {OFS="|"} {if (e != "") $5 = e " " $5; print}'
