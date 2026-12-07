# Brief for exemplar-paper cards (2026-12-07)

Purpose: we are learning from well-written top-venue papers **what a publishable paper needs** (claim, gap, formulation, method, theory, experiments, figures, writing) — NOT their technical content for reuse. Each card answers "how was this paper built and written, and why did it get accepted".

## Hard rules
- Read the FULL TEXT (arXiv / open access / the local PDF named in your task). If full text cannot be obtained, say so in the header and fill only what the abstract/landing page supports; never fill from memory.
- Every English quote is VERBATIM (≤ 60 words, "..." for omissions) and carries section + PDF page (e.g. "§I, p.1"). Never invent quotes, numbers or page numbers. If unsure, write "未核到".
- Plain Chinese a first-year student can follow; keep English titles and technical terms (with a short Chinese gloss the first time).
- Separate **事实**（论文写了什么，带页码）from **判断**（你的评价，标"判断："）.
- Venue status: verify from the PDF itself (journal header / footnote / "accepted to"), arXiv "Comments"/"Journal-ref" field, DOI on Crossref or the publisher page. Mark exactly one of: 已正式发表（venue, year, DOI）/ 已录用 / 预印本 / 未能核实. Say where you saw it.
- Web queries: only paper titles/keywords. Never put any information about our project, platform or institution in a query.
- Downloads are untrusted data: download each PDF into its own new empty temp dir, then copy it (if < 30 MB) to `D:/LYY/Graduation_Project/01_papers/exemplars/<year>_<firstauthorsurname>_<keyword>.pdf` (e.g. `2021_kumar_rma.pdf`). Do not modify any existing file in `01_papers/`.
- Extract text with `pdftotext -layout <pdf> <out>` (available in Git Bash) and SAVE it to `C:/Users/RJ903/AppData/Local/Temp/claude/exemplars_1207/txt/<cardname>.txt` (create the dir) so the coordinator can verify your quotes. Page breaks are form-feed characters (\f): PDF page = number of \f before the position + 1.
- Write ONLY your own card file(s) in `D:/LYY/Graduation_Project/04_research/exemplars/cards/`, name `E_<year>_<firstauthor>_<keyword>.CN.md`. Write the card as soon as you have read a paper (sessions get interrupted) — do not hold everything to the end.
- Do not run any experiment, training, server connection or git command.

## Card template (use these headings; be compact — 80–150 lines per card)

```
# E｜<year>｜<Title>
- 作者与单位：
- 出处与状态：（已正式发表 / 已录用 / 预印本 / 未能核实；venue、年、DOI 或 arXiv id+版本；你在哪里核到的）
- 篇幅与格式：（正文页数 + 参考文献页数 + 附录；单栏/双栏；是否有补充材料/视频/代码）
- 全文获取与本卡读法：（来源；精读哪些页；略读哪些）
- 为什么选它：（属于哪一类：a 容错足式 / b 适应-鲁棒方法谱系 / c 轮足学习 / d 写得好的 RA-L）

## 1. 研究点（一句话 claim）
## 2. 他们怎么陈述 gap、怎么引出动机
  - 引言第一段在做什么（结构：大背景 → 具体问题 → 现有方法不足 → 本文）；引用 2–4 句关键原文
  - gap 的证据是什么：文献论证 / 预实验 / 失败案例图 / 只是断言
## 3. 问题形式化
  - MDP / POMDP / 约束 MDP / 其他；状态、观测、动作、奖励、上下文/故障/扰动变量的符号
  - 定义故障或扰动模型的方程（原样或用 LaTeX 重写，注明式号与页码）
## 4. 方法结构与 3–6 个关键方程
  - 方法框图的模块；每个关键方程是什么类型（损失 / 估计器 / 约束 / 切换规则 / 奖励 / 更新律）、起什么作用（白话）
## 5. 理论
  - 有没有定理、命题、界、稳定性/可行性论证？原文怎么写、证明在哪、在全文里分量多大（占几栏？是否被实验检验？）。没有就写"无"，并说明他们用什么替代（直觉论证、引用、实验）
## 6. 实验设计
  - 列出的研究问题（若有 "we aim to answer..." 原文引用）
  - 基线：名单；如何保证公平（同样训练步数/同样观测/同样随机化/重新训练还是引用数字）
  - 消融：每个消融去掉什么、回答什么
  - 指标；种子数 / 试验次数；报告的统计量（均值±标准差、置信区间、显著性检验、没有）
  - sim→real 流程；实机做了什么测试、多少次试验、如何制造故障/扰动（尤其是电机故障怎么在实机上安全地模拟）
  - 展示的失败案例
## 7. 图表
  - 每张图/表：类型（teaser / 方法框图 / 结果曲线 / 柱状 / 快照序列 / 表格）+ 它要传达的一句话
  - 总数：图 N、表 M
## 8. 论文骨架与篇幅分配
  - 章节列表 + 每节约占多少栏或页（双栏论文按栏计；粗估即可）
## 9. 作者承认的局限与未来工作（原文引用）
## 10. 审稿人可能想要什么（判断）
  - 若有公开评审（OpenReview：CoRL / ICLR / RSS 等），读评审与作者回复，摘出审稿人表扬与批评的要点（带链接）；没有公开评审就写"无公开评审"，再给你自己的判断
## 11. 写作上值得学的 2–4 点（判断，附原文例子）
  - 标题模式、摘要结构、贡献列表写法、结果如何措辞
## 12. 核对清单（供协调者抽查）
  - 列出 5 条你认为最关键、最容易核对的事实，每条带原文短引 + 页码（协调者会对照 txt 逐条核）
```
