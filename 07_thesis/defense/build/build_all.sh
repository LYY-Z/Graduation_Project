#!/usr/bin/env bash
# 第 2 版一键重建：读数 → 图 → 10 页版与 9 页版 → 校验 → 渲染。在 Git Bash 中运行。
# 需要：python（matplotlib）、node（pptxgenjs，路径由 NODE_PATH 给出）、pptx 技能目录（PPTX_SKILL）、
#       装有 pywin32 的 python（PY_WIN）与本机 PowerPoint（渲染用）。
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"; ROOT="$HERE/.."
UH="$(cygpath -m "$HOME")"
export NODE_PATH="${PPT_NODE_MODULES:-$UH/.claude/jobs/a7351bb3/tmp/ppt/node_modules}"   # 装有 pptxgenjs 的 node_modules；换机器时设 PPT_NODE_MODULES
export PPTX_SKILL="${PPTX_SKILL:-$UH/.claude/skills/synced/3c9a5bf7-7789-4eb8-af97-4eab9c40ec1e_e99546d4-a439-4ccf-a1db-01c628381e3e/pptx}"
PY_WIN="${PY_WIN:-/d/sortware/Anaconda/Install/python.exe}"
export PYTHONIOENCODING=utf-8
cd "$ROOT/figs"
python read_readout.py                 # 读数目录取 05_experiments/final_results/LATEST.txt 所指
python prep_media_v2.py                # 素材裁切、标注、压缩（没有素材目录时跳过）
python make_defense_figs_v2.py
cd "$ROOT"
node build/build_deck_v2.js
PAGES=9 node build/build_deck_v2.js
"$PY_WIN" "$PPTX_SKILL/scripts/office/validate.py" "答辩PPT_v3.8.pptx"
"$PY_WIN" "$PPTX_SKILL/scripts/office/validate.py" "答辩PPT_v3.8_9页.pptx"
L=$(python -c "import json;print(','.join(json.load(open('build/deck_meta_10.json',encoding='utf-8'))['labels']))")
DECK_VER=v3.8 N_MAIN=10 ANIM_SLIDE=5 B_LABELS="$L" "$PY_WIN" build/render.py
DECK_VER=v3.8_9页 N_MAIN=9 ANIM_SLIDE=4 B_LABELS="$L" "$PY_WIN" build/render.py "$ROOT/render_v3.8_9页"
