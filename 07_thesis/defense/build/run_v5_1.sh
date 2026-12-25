#!/bin/bash
# 生成 PPT、校验并导出。需要环境变量 PPTX_SKILL、NODE_PATH；PY 为带 pywin32 的 Python
set -e
cd "$(dirname "$0")"
node build_deck_v5_1.js
"$PY" "$PPTX_SKILL/scripts/office/validate.py" ../答辩PPT_v5.1.pptx
"$PY" render_v5_1.py "$@"
