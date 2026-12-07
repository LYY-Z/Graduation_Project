# 范文卡核对记录（主编者，2026-12-07）

方法：(1) 用脚本把卡中每条英文引文（ASCII 为主、≥ 25 字符，按 "..." 分段）与我自己用 `pdftotext`（阅读顺序，非 layout）从 PDF 重新抽的文本逐字比对（只保留字母数字后比较）；(2) 另挑 ≥ 3 条关键事实（数字、页码、"无定理"类否定说法）按 `\f` 分页定位页码。脚本与文本在会话临时目录 `exemplars_1207/`（不入库）。

| 卡 | 脚本：引文通过 / 未通过 | 主编者抽查的事实（全部按页核到，除非注明） |
|---|---|---|
| E_2025_liu_gruftc | 29 / 1（未通过的是卡里的检索词列表，不是引文） | ① 全文无 Theorem / Lemma / Proposition / Lyapunov（0 处）；② "A total of 48" 实机实验在 p.6；③ 四个研究问题 "Can GRUFD accurately…" 在 p.5；④ 软件缩放力矩模拟故障 p.6；⑤ 正文 8 页 |
| E_2025_lee_dreamflex | 14 / 1（未通过一条只是跨行断词，原文 p.6 有该句） | ① "36.49" p.5；② 表 III 均值 0.3710 / 0.2812 / 0.1786 p.6；③ "100 agents" p.5；④ 无 Theorem、无 "seed" |
| E_2024_lee_wheeledlegged_scirob | 17 / 0 | ① "8.3 km" p.6；② "repeated 10 times" p.10；③ "1,000 randomly generated terrains" p.19；④ 无 Theorem |
| E_2024_wang_cts | 22 / 0 | ① 5 个种子、"same network scale and random seeds" p.5–6；② 无 Theorem / Proposition / Lemma；③ 8 页 |
| E_2025_wu_learntoteach | 15 / 0 | ① 全文无训练种子数（"seed" 只出现在 "poppy seeds"，p.7，卡里"种子数未核到"正确）；② "we do not claim" p.6；③ DWL 未复现 p.6；④ 8 页 |
| E_2026_zhong_ftwbc | 22 / 2（未通过两条均为项目页原文，不在 PDF 里，属正常） | ① "concurrent multi-joint" 局限 p.8；② "1,000" 随机试验 p.6；③ 无 Theorem、无 "seed"；④ 18 页（单栏 CoRL 模板） |
| E_2026_turrisi_moeft | 22 / 0 | ① 无 Theorem、无 "seed"；② "16,384" 在 p.7（卡里写的 8,192 vs >16,384 不一致属实：8,192 以 "8192" 形式出现与否未单独查）；③ 7 页 |
| E_2021_kumar_rma | 15 / 2（一条是 RSS 题录，来自外部；一条含下标符号 ẑ，提取后不可比） | ① 无 Theorem / Proposition；② 无 "seed"；③ 本地 PDF 15 页（会议版 + 附录） |
| E_2026_gravina_adaptivegaittiming | 25 / 2（一条是 arXiv Comments 原文，已用 arXiv API 核到；一条是卡里自拼的贡献标题列表） | ① "five independent training runs" p.5；② "1024 agents" p.5；③ 95% 置信区间 p.5；④ Crossref：IROS 2026，DOI 10.1109/IROS61738.2026.11777386（主编者亲自查）；⑤ 未来工作 "hybrid wheeled-legged" p.7 |
| E_2024_hou_multitaskftc | 20 / 4（未通过的是 arXiv Comments、卡内环境标签和摘要的改写短语，非逐字引文） | ① "1600" 环境 p.5；② 实机锁死用"larger PD"模拟：Fig.1 图注 "locking(we simulate with larger PD)" p.1–2（脚本未用 "PD gain" 命中，主编者人工核到）；③ 无 Theorem、无 "seed" |
| E_2025_liu_locoformer | 16 / 0 | ① "Go2-W" 出现在 p.5、6、7、15；② 无 Theorem、无 "seed" |
| DreamFLEX 补充 | — | Crossref：ICRA 2025，DOI 10.1109/ICRA55743.2025.11127805（主编者亲自查） |
| E_2015_cully_adaptlikeanimals | 19 / 2（两条跨行断词 / 图中文字，原文 p.1、p.4 人工核到） | 第一次下载的 PDF 实为 Lee 2024（与另一代理文件 md5 相同），已让代理重下并重写；重下后 PDF 首页为 arXiv 1407.3501v4。① "two minutes" p.1；② 无 Theorem；③ "six damage" 条件 p.8–10；④ p 值 / Wilcoxon p.18、p.20–21 |
| E_2024_kim_randomjointmasking | 14 / 1（含特殊字符 ï 的一句） | ① 表 II 平均 0.5787 / 0.1951 在 PDF 中；② 无 Theorem；③ "publicly unavailable" 无法比较 p.5 |
| E_2026_queeney_gram | 28 / 8（未通过的均标明出自 arXiv v1 或 RA-L 网页，v1 未存档，主编者未核） | ① "105 controlled hardware trials" p.9（本地 MERL 版页码）；② 困难场景 15/15、12/15、2/15 p.9；③ 远 OOD 0.58 p.8；④ CMDP 形式化 p.4；⑤ 无 Theorem / Lemma / Proposition；⑥ RA-L 版正文无 "seed" |
| E_2023_liu_savinglimping | 16 / 3（arXiv Comments、Crossref 题名、含下标符号的一句） | ① 3D 打印外部锁具原句在 PDF 中；② 每种地形 1500 个实例；③ 无 Theorem |
| E_2023_luo_ftnet | 未获全文，只有题录卡 | Crossref 题录由代理核到；卡中无引文 |
| E_2025_zhang_sacloco | 22 / 1（Crossref 会议名，非 PDF 内容） | ① 表 V 消融 90.77 / 68.38 p.7；② 无 Theorem / Lemma / Proposition、无 "seed"；③ "We collect 5 failures for each baseline" 与 2304 种扰动配置在 PDF 中；④ Crossref：IROS 2026，DOI 10.1109/IROS61738.2026.11776849（主编者亲自查） |
| E_2025_jiang_rfm | 21 / 0 | ① PDF 页眉 "ACCEPTED NOVEMBER" p.1；② Crossref：RA-L 10(2) pp.1481–1488（主编者亲查）；③ 无 Theorem、无 "seed"；④ 8 页 |
