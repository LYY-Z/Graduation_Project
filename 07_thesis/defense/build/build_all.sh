#!/bin/sh
# 一键重建：图 → 占位画面 → PPT 与讲稿 → 校验 → 逐页渲染。在 Git Bash 中运行；路径按本机改。
set -e
HERE="$(cd "$(dirname "$0")" && pwd)"
PY_FIG="${PY_FIG:-python}"                                         # 有 matplotlib、opencv、Pillow 的 Python
PY_OFFICE="${PY_OFFICE:-/d/sortware/Anaconda/Install/python.exe}"  # 有 pywin32、lxml、defusedxml 的 Python
export NODE_PATH="${NODE_PATH:-$HOME/.claude/jobs/a7351bb3/tmp/ppt/node_modules}"   # 装有 pptxgenjs 的 node_modules
export PPTX_SKILL="${PPTX_SKILL:-$HOME/.claude/skills/synced/3c9a5bf7-7789-4eb8-af97-4eab9c40ec1e_e99546d4-a439-4ccf-a1db-01c628381e3e/pptx}"
"$PY_FIG" "$HERE/../figs/read_readout.py"        # 从解封读数表更新 defense_fig_data.json（目录可作参数传入）
"$PY_FIG" "$HERE/../figs/make_defense_figs.py"
"$PY_FIG" "$HERE/make_media.py"
node "$HERE/build_deck.js"
"$PY_OFFICE" "$PPTX_SKILL/scripts/office/validate.py" "$HERE/../答辩PPT_v0.pptx"
"$PY_OFFICE" "$HERE/render.py"
