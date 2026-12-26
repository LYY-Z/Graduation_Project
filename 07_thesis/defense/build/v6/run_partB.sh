#!/bin/bash
# 第 9–19 页：出图 → 构建 → 校验 → 字号审计 → 渲染（环境变量同 run.sh）
set -e
cd "$(dirname "$0")"; export PYTHONIOENCODING=utf-8
PY="${PY:-D:/sortware/Anaconda/Install/python.exe}"; FPY="${FPY:-D:/sortware/Python/Install/python.exe}"
(cd ../../figs && "$FPY" make_figs_v6_b.py)
node build.js 答辩PPT_v6_partB.pptx 9 10 11 12 13 14 15 16 17 18 19
"$PY" "$PPTX_SKILL/scripts/office/validate.py" ../../答辩PPT_v6_partB.pptx
"$PY" audit.py ../../答辩PPT_v6_partB.pptx
"$PY" render.py ../../答辩PPT_v6_partB.pptx ../../render_v6_partB
