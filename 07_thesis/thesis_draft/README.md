# 毕业论文源稿与合稿

**现行论文是 [08_final_delivery/01_thesis/](../../08_final_delivery/01_thesis/) 中的 Word，53 页，正文 45 页。** 它由本目录的 v5u（2026-12-25，52 页）合稿而来，之后作者填写个人信息，2027-01-01 又直接在 Word 中小改文字、写入致谢并调整排版，见[改动清单](../thesis_edits_2027-01-01.CN.md)。本目录的源稿没有同步这些改动，**不要重新合稿覆盖交付文件**。本目录存放源稿、插图和合稿脚本。

| 位置 | 内容 | 状态 |
|---|---|---|
| [v5_staging/](v5_staging/) | **定稿源稿** `ch0_abstract.md` 至 `ch6.md`、`refs.md`；[变更记录](v5_staging/CHANGELOG_v5.md)、[图表清单](v5_staging/FIGURE_TABLE_LIST.md)、[作者清单](v5_staging/TODO_FOR_AUTHOR.md)、[文献核对](v5_staging/REFS_VERIFY_2026-12-24.md) | v5u 源稿，未含 2027-01-01 的小改 |
| `ack.md` | 早期致谢草稿 | 旧稿；定稿致谢见[底稿](../acknowledgement.CN.md) |
| [figs/](figs/README.md) | 插图与作图脚本 | 现行 |
| [build/](build/README.md) | 填数、合稿与导出 PDF 的脚本及说明；`build/out/` 为中间产物，不入库 | 现行 |
| [FORMAT_SPEC.md](FORMAT_SPEC.md) | 学校格式要求的可执行清单 | 现行 |
| `v5_filled/` | 填入数字后的源稿，由脚本生成，只在本地 | 中间产物 |
| 第 2 至 4 版分章稿、各版 docx 与 PDF | 2027-01-02 已清理；曾入库的可从 Git 标签 `archive-all-versions-2027-01-02` 找回。`build/out/` 也已清空，运行合稿脚本会重新生成 | 已清理 |
| `REVIEW_*.md`、`*_REPORT.md`、`FIX_LOG.md`、`ERRATA_PENDING.md`、[OPEN_ISSUES_FOR_USER.md](OPEN_ISSUES_FOR_USER.md) 等 | 各轮审稿、修改与问题记录 | 历史记录 |

生成流程：`v5_staging/` 经 `build/fill_results.py`（用 `--src` 指定 `v5_staging`）填入最终读数，得到 `v5_filled/`；再由 `build/build_thesis.py` 合成 docx 与 PDF。
