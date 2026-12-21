#!/bin/sh
# 在本目录依次运行（python -I，仅依赖 numpy、matplotlib）
for f in repro b1 b2_1 b2_1b b2_2 tables figs build_results; do python -I $f.py || exit 1; done
