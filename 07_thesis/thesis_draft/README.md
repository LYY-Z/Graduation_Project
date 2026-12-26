# 毕业论文源稿与合稿

**定稿为 v5u（2026-12-25），52 页，正文 44 页。** 成品在 [08_final_delivery/01_thesis/](../../08_final_delivery/01_thesis/填写与导出步骤.md)；作者填写个人信息以该目录的待填 docx 为准。本目录存放源稿、插图和合稿脚本。

| 位置 | 内容 | 状态 |
|---|---|---|
| [v5_staging/](v5_staging/) | **定稿源稿** `ch0_abstract.md` 至 `ch6.md`、`refs.md`；[变更记录](v5_staging/CHANGELOG_v5.md)、[图表清单](v5_staging/FIGURE_TABLE_LIST.md)、[作者清单](v5_staging/TODO_FOR_AUTHOR.md)、[文献核对](v5_staging/REFS_VERIFY_2026-12-24.md) | 现行 |
| `ack.md` | 致谢草稿，合稿时使用 | 现行 |
| [figs/](figs/README.md) | 插图与作图脚本 | 现行 |
| [build/](build/README.md) | 填数、合稿与导出 PDF 的脚本及说明；`build/out/` 为中间产物，不入库 | 现行 |
| [FORMAT_SPEC.md](FORMAT_SPEC.md) | 学校格式要求的可执行清单 | 现行 |
| `v5_filled/` | 填入数字后的源稿，由脚本生成，只在本地 | 中间产物 |
| `v4_staging/`，本目录下的 `ch*.md`、`refs.md`、`thesis_draft_v*` | 第 4 版及更早的稿件 | 旧稿，留档 |
| `REVIEW_*.md`、`*_REPORT.md`、`FIX_LOG.md`、`ERRATA_PENDING.md`、[OPEN_ISSUES_FOR_USER.md](OPEN_ISSUES_FOR_USER.md) 等 | 各轮审稿、修改与问题记录 | 历史记录 |

生成流程：`v5_staging/` 经 `build/fill_results.py` 填入最终读数，得到 `v5_filled/`；再由 `build/build_thesis.py` 合成 docx 与 PDF。
