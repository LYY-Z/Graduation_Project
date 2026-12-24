#!/usr/bin/env bash
# 重跑全部统计（只读本地数据，约 1 分钟）
cd "$(dirname "$0")" && mkdir -p out
for s in s0_check:s0 s1_relative:s1 s2_classes:s2 s3_groups_time:s3 s4_speed:s4 s5_video:s5 s6_extra:s6 s7_pairmix:s7; do python -X utf8 ${s%%:*}.py > out/${s##*:}.txt || exit 1; done
