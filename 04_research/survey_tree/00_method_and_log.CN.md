# 综述生长树：方法与过程日志

开始日期：2026-12-05。本目录只做文献，不碰服务器、不跑实验、不提交 git。

## 一、方法（按学长教的原话整理）

> "按年份读综述，长出一棵看得见的树。"

具体步骤：

1. **找权威综述**：在这个领域里找最有分量的综述（顶级实验室写的、引用高的、发在顶刊顶会的）。
2. **从最早的一篇开始画树**：把它讲到的所有方法族画成树的枝干，把它说的局限挂在对应枝干上。
3. **换下一年的综述，更新这棵树**：标出
   - 这一年**新出现**了哪些方法；
   - 之前的哪些局限**被解决了**，被谁解决；
   - 哪些局限**仍然没解决**；
   - 作者**点名了哪些未来方向**。
4. **一直做到最新（2026 年）的综述**，每一轮都更新树。
5. **综述之后再补一轮**：综述总会落后 1–2 年，所以用 2025–2026 年的原始论文核对：树上的"未解决"有没有已经被人做了。
6. **最后得到一张图**：从图上能直接读出（a）方法版图，（b）今天仍未解决的局限，（c）可以下手的研究切入点。然后再判断哪些切入点适合我们自己。

为什么这样做（我们的理解）：单读一篇综述只能看到一个时间点；按年份连起来读，能看出"哪些问题被解决得快、哪些问题被反复提起却一直没解决"。**反复被点名、却一直没被解决的局限，才是真正的研究空白**；被解决得很快的方向，说明拥挤。

## 二、本次执行的约定

- **节点固定编号**：方法族 M1–M17，局限 L1–L14（见 `02_tree_iterations.CN.md` 开头）。所有综述卡都用同一套编号，这样不同年份才能对上。综述里出现词表外的重要内容，记为 `NEW-xxx`。
- **状态标记**（全程不变）：✅ 已解决　🟡 部分解决　🔴 仍开放　⭐ 被作者点名为未来方向　🆕 本轮新出现。
- **引文规则**：卡片里的英文引文必须逐字来自原文。所有卡片都用脚本（`tools/verify_quotes.py`，逻辑写在下方第四节）和原文 txt 做了逐条比对。
- **事实与判断分开**：卡片只写综述说了什么；"已解决/仍开放"的判断写在树里，并注明依据。
- **链条按"首次公开年份"排序**（综述内容反映的是它写作时的文献）；正式发表年份另外注明。

## 三、过程日志

### 2026-12-05

| # | 动作 | 结果 | 决定与原因 |
|---|---|---|---|
| 1 | 读仓库背景：`STATUS.CN.md`、`fault_tolerance_check.md`、`fault_identification_check.CN.md`、`proposal_brief.CN.md`、`adaptive_robust_locomotion_landscape.CN.md` | 已有约 60 篇一手论文的核查记录；GRAM 已复现；Go2-W 轮子顶替现象 3 种子成立 | 背景只在最后"适配度判断"使用；树从综述重新长 |
| 2 | 检索 "survey legged locomotion reinforcement learning 2026 robustness adaptation" | 命中 2026 非惯性环境足式综述（arXiv 2604.20990）、MDPI *Instruments* 2026 系统综述 | 前者保留为 2026 补充；后者期刊分量低、范围泛，不入主链 |
| 3 | 检索 "wheeled-legged robots review survey RL" | 未命中专门的轮足学习综述；命中 Ha 等 IJRR 2025、Bao 双足综述、轮足双足综述（J. Bionic Eng. 2023） | 轮足内容改从 Ha 等综述的轮足小节读 |
| 4 | 检索 "survey fault-tolerant locomotion legged robots damage recovery" | 未找到足式容错专门综述；命中 preprints.org 202609.2443（多类机器人故障诊断与容错综述，预印本） | 记为候选；preprints.org 对直接抓取返回 403，交给 2026 卡片代理再试 |
| 5 | 检索 sim-to-real 综述 2025 | Da 等 2025（arXiv 2502.13187，预印本）；**Aljalbout 等 2025（arXiv 2510.20808），arXiv 注明录用于 Annual Review of Control, Robotics, and Autonomous Systems 2026** | Aljalbout 入主链（作者含 NVIDIA、UW、UZH 等，期刊权威）；Da 与之重叠、未见正式发表，不入主链 |
| 6 | 检索人形综述 2025–2026 | Gu 等 2025（arXiv 2501.02116）；Bao 等双足综述 | Gu 入主链（覆盖面广，引用高） |
| 7 | 检索 2026 年四足综述、Annual Review / Science Robotics | Frontiers in Neurorobotics 2026（DOI 10.3389/fnbot.2026.1855550）；EAI、SSRN 各一篇 | 未找到 Science Robotics 或 Annual Review 的足式综述；Frontiers 2026 作为 2026 足式补充；EAI、SSRN 分量低，不用 |
| 8 | 抓取 arXiv 摘要页核对 Aljalbout、Tang 的发表状态 | 两者 arXiv comment 均写明录用于 Annual Review（CRAS） | 记入综述清单 |
| 9 | 用 curl 下载 9 篇 arXiv 综述 PDF，`pdftotext` 转文字 | 全部成功 | 全文可读 |
| 10 | Semantic Scholar 单篇查询被限流（429）；OpenAlex 也返回 429 | 改用 Semantic Scholar 批量接口，一次成功 | 引用数为 2026-12-05 的 S2 数值，仅作参考信号 |
| 11 | S2 批量结果发现：Beck 等的期刊版改名为 *A Tutorial on Meta-Reinforcement Learning*（Found. Trends Mach. Learn. 18:224–384）；Gu 等记录为 IEEE/ASME T-Mech 31:2300–2330 | 两条发表信息来自 S2 元数据 | 卡片代理再到 arXiv 页面核一次 |
| 12 | 检索 Moos 等 2022 鲁棒 RL 综述 | MDPI 开放获取；从 TU Darmstadt 下载期刊版 PDF（40 页） | 入主链（填 2022 空档） |
| 13 | 检索 Science Robotics 足式综述 | 未找到；只回到 Ha 等、Heliyon 2024 控制综述、Frontiers 2025 模仿学习综述 | 不入主链：前者偏模型基控制，后者偏模仿学习 |
| 14 | 检索轮足综述（两轮） | Bjelonic、Klemm、Lee、Hutter（ETH）*A Survey of Wheeled-Legged Robots*，CLAWAR 2022，LNNS 530:83–94；另有 Moreira 等 2023 混合腿轮平台综述 | Bjelonic 综述权威，但**没拿到全文**（ETH 库只找到 Bjelonic 博士论文），只列入清单、不入主链；轮足内容以 Ha 等 §8.5 为准 |
| 15 | 派出 8 个阅读代理写综述卡（每卡一篇，统一模板与节点词表），1 个代理做"综述之后"一手论文核查 | 见下 | 节点编号统一，便于拼树 |
| 16 | 写引文核对脚本：小写、只留字母数字后做子串匹配，"..." 处分段匹配；同时对照 `-layout` 和原始阅读顺序两种 txt（双栏 PDF 用 `-layout` 会串栏） | 第一次跑：Zhao 卡 10 条"失败"，原因是双栏串栏，不是引文有误；加原始顺序 txt 后全部通过 | 脚本保留，所有卡片完成后统一再跑 |

| 17 | 10 张卡片全部完成（统一模板见 `tools/CARD_BRIEF.md`） | 每张卡都标明全文来源、页码、"本轮未提"的节点 | 见下方"卡片完成与核对" |
| 18 | 发现 Beck 等的 txt 是 2025 年期刊版（v4），不是 2023 v1 | 内容可能包含 2023 年后的修订 | 卡片和树上都注明；链条位置仍按 2023 首次公开 |
| 19 | Gu 等的发表信息：arXiv 无 journal-ref；S2 与作者组页面写 IEEE/ASME T-Mech 31(2):2300–2330, 2026 | 未在期刊官网核实，未找到 DOI | 清单里写"很可能已发表，待核" |
| 20 | 2026 补充卡片：Frontiers 2026 开放获取 PDF 下载成功；preprints.org 容错综述再次 403 | 容错综述只有题目，作者未获取 | 容错综述不入树，只在 `04` 中作为线索 |
| 21 | "综述之后"一手论文核查完成（`_post_survey_primary_papers.CN.md`） | 10 个节点逐一判断；新发现：PROOF 实为 CoRL 2026 录用（仓库旧文档写预印本）；CoRL 2026 "Damage-Aware Quadruped Locomotion" 只见标题；arXiv 2611.30784 负载与摩擦**分别**测试 | 我自己又核了两条：Damage-Aware 检索不到 arXiv 版；2611.30784 摘要页确认未见组合或原因区分 |
| 22 | 把树的数据集中写在一个文件（`tools/tree_data.py` 节点与逐轮状态、`tools/details.py` 节点详情），用 `tools/gen_tree.py` 同时生成每轮的 Mermaid 图、最终图、逐轮状态总表和 `final_tree.html` | 保证 10 个版本的编号、标记、配色完全一致 | 想改树时只改数据文件，再运行生成器 |
| 23 | 设计取舍：在 R5、R6、R9、R10 把部分局限**拆出子节点**（如"四足盲走零样本上真机 ✅"是 L1 被解决的那部分） | 否则 L1 这种大节点永远是 🟡，读不出"哪部分已解决" | 子节点在图上与父节点同枝 |
| 24 | Mermaid 校验：本机没有 Mermaid 渲染器（按仓库规则不安装软件），改用脚本逐行检查语法（只允许 `id["标签"]`、`-->`、`-.->`、`classDef`、`class` 五种行；标签内不含引号、括号、尖括号；所有引用的 id 都已声明；不用保留字作 id） | 17 个图全部通过；把横向枝的 id 从 `X` 改为 `XB`，避免与 Mermaid 的 `--x` 箭头混淆 | GitHub 渲染效果仍建议推送后目视确认一次 |
| 25 | HTML 校验：Python `html.parser` 检查标签闭合；确认无外部 `src`/`href` 资源加载（论文链接只是普通超链接）；用 node + 极简 DOM 桩运行页面脚本，逐个点击 47 个节点，详情面板均正常生成 | 通过 | 浏览器里的实际外观未目视检查 |
| 26 | `details.py` 里的 42 条引文再用同一方法对照全部综述原文核对 | 42/42 通过 | — |

## 卡片完成与核对

| 卡片 | 引文数 | 脚本核对 | 备注 |
|---|---|---|---|
| 2020 Zhao | 18 | 全部通过 | 双栏 PDF，需用原始阅读顺序 txt |
| 2021 Ibarz | 21 | 全部通过 | |
| 2022 Moos | 19 | 全部通过 | 1 条在跨页处截断（句末 "performance." 在下一页），已注明 |
| 2023 Beck | 22 | 全部通过 | 另有 4 条"失败"是 arXiv 页面的元数据引用，不是综述原文 |
| 2024 Ha | 34 | 全部通过 | 1 条"失败"是 Beck 综述的题目 |
| 2024 Tang | 20 | 全部通过 | 1 条"失败"是 Ha 综述的题目 |
| 2025 Gu | 23 | 全部通过 | 1 条"失败"是期刊卷期字符串 |
| 2026 Aljalbout | 24 | 23 通过；1 条跨页（放在白话说明的括号里），人工核对属实 | |
| 2026 Frontiers | 34 | 全部通过（需用非 layout 模式 txt） | 1 条"失败"是 Aljalbout 综述题目 |
| 2026 非惯性环境 | 20 | 全部通过 | 1 条"失败"是 Aljalbout 综述题目 |

每张卡第 5 节"与上一篇相比"原本由阅读代理写为"由主编者补"（并行写卡时上一张卡还不存在），对比已统一在 `02_tree_iterations.CN.md` 各轮的变化表和分歧表中完成，卡片里加了链接。

## 五、没能做到或没能核实的事

1. 引用数只用了 Semantic Scholar（OpenAlex 被限流）；S2 对 Tang 等的 venue 字段有误（显示 AAAI），引用数仅作参考。
2. Gu 等的正式发表信息未在期刊官网核实；Bjelonic 等轮足综述（ETH，2022）没拿到全文；preprints.org 的容错综述没拿到全文和作者。
3. 2026 年没有找到顶级组写的足式综述，第 9 轮证据偏弱。
4. "综述之后"一轮的大部分一手论文只核到 arXiv 记录和摘要；IEEE Xplore 原生检索、Google Scholar、OpenReview、知网 / 万方未覆盖；12 月的新 arXiv 可能遗漏。
5. Mermaid 图没有在 GitHub 上实际渲染，只做了语法检查；HTML 没有在浏览器里目视检查外观。

## 六、文件与工具

- `tools/CARD_BRIEF.md`：阅读卡片的统一模板与节点词表。
- `tools/verify_quotes.py`：引文核对（需要先把综述 PDF 下载并用 `pdftotext` 转成 txt，路径在脚本开头）。
- `tools/tree_data.py`、`tools/details.py`、`tools/gen_tree.py`、`tools/tree_template.html`、`tools/02_template.md`、`tools/03_template.md`：树的数据、生成器与文档模板。改数据后运行 `python gen_tree.py <输出目录>`，再把生成的图贴回模板（本次的拼装步骤见日志第 22 条）。

## 四、引文核对的做法

- 原文：arXiv/期刊 PDF → `pdftotext`（两种模式）。
- 卡片中所有长度 ≥ 25 字符、不含中文的引号内容都被抽出，规范化后（小写、去掉空格标点、合并行尾连字符）必须是原文的子串；含 "..." 的引文分段比对。
- 不通过的引文：要么删除，要么在卡片中改为白话转述并去掉引号。跨页被页眉打断的两条（Moos 卡、Aljalbout 卡）人工核对属实，保留并注明"跨页"。
