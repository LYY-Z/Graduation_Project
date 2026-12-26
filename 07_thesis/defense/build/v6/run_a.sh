#!/bin/bash
# 第 2–7 页：构建 → 校验 → 字号审计 → 渲染。环境变量同 run.sh。输出 答辩PPT_v6_partA.pptx、render_v6_partA/
set -e
cd "$(dirname "$0")"
export PYTHONIOENCODING=utf-8
OUT=答辩PPT_v6_partA.pptx
node build.js "$OUT" 2 3 4 5 6 7
"$PY" "$PPTX_SKILL/scripts/office/validate.py" "../../$OUT"
"$PY" audit.py "../../$OUT"
"$PY" render.py "../../$OUT" "../../render_v6_partA" "$@"
