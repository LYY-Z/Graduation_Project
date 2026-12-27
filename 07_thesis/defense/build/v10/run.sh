#!/bin/bash
# 出图 → 构建 → 校验 → 字号审计 → 渲染。用法：bash run.sh [输出名.pptx] [渲染目录名]
# 环境变量：PPTX_SKILL（pptx 技能目录）、NODE_PATH（含 pptxgenjs）、PY（带 pywin32、lxml 的 Python）、FPY（带 matplotlib、Pillow 的 Python；Anaconda 主环境的 matplotlib 与 numpy 版本不兼容，不能用）
set -e
cd "$(dirname "$0")"
export PYTHONIOENCODING=utf-8
PY="${PY:-D:/sortware/Anaconda/Install/python.exe}"
FPY="${FPY:-D:/sortware/Python/Install/python.exe}"
OUT="${1:-答辩PPT_v10.pptx}"; RD="${2:-render_v10}"
for f in ../../figs/make_figs_v10*.py; do [ -f "$f" ] && "$FPY" "$f"; done
node build.js "$OUT"
"$PY" "$PPTX_SKILL/scripts/office/validate.py" "../../$OUT"
"$PY" audit.py "../../$OUT"
"$PY" render.py "../../$OUT" "../../$RD"
