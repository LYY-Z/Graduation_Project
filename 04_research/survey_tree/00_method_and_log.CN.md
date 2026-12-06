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


### 2026-12-05 至 12-06（第二部分：邻近领域 + 2026 年综述专项）

起因：学生问"为什么只看足式综述，别的领域能不能用"。约定：问题（适应、鲁棒、执行器故障后恢复）在邻近领域研究得更久；只找那边成熟、而学习型足式 / 轮足还没用的想法，并判断"没迁移"是不是有原因。仍然只做文献，不碰服务器、不提交 git。

| # | 动作 | 结果 | 决定与原因 |
|---|---|---|---|
| 27 | WebSearch："survey reinforcement learning fault-tolerant control review arXiv" | 无 RL 容错专门综述；命中机械臂容错综述 arXiv 2402.02980、航空 RL 综述 2211.02147 | 2402.02980 入选 N3；航空 RL 综述只有一节容错，不选 |
| 28 | WebSearch：Johansen & Fossen 2013 PDF；NTNU 开放仓库接受稿 | 只有元数据；未找到合法开放版本 | 列入 TODO #3；用 Blaha 2023 + Stolte 2021 替代 |
| 29 | WebSearch：Zhang & Jiang 2008 PDF（含作者 Concordia 主页） | 只有元数据（dblp、typeset 等） | 列入 TODO #2；用 Abbaspour 2020 替代 |
| 30 | WebSearch："fault-tolerant control allocation survey over-actuated" | 找到 Stolte 2021 车辆执行器容错综述（arXiv）、Blaha 2023 航空控制分配综述（MDPI） | 两篇都入选 N2：前者是"功能冗余"的唯一系统综述 |
| 31 | arXiv API：标题 fault tolerant AND (survey OR review)；fault AND learning AND (survey OR review)；"control allocation" AND (survey OR review OR tutorial) | 前两条只有 2103.13671、2402.02980 与机器人相关；第三条 0 条 | 控制圈的容错 / 分配综述大多不在 arXiv，必须走期刊 |
| 32 | WebSearch：*Annual Reviews in Control* 与 *Annu. Rev. CRAS* 的容错综述 2022–2026 | 找到 Sheikhi 等 2026（*Annu. Rev. CRAS* 9，TU Delft 仓库有正式版）；Yu & Jiang 2015、Jiang & Yu 2012 只有元数据 | Sheikhi 入选 N1；另两篇列入 TODO #13 |
| 33 | WebSearch：多旋翼容错综述、四轮独立驱动电动车容错综述、韧性机器人综述、机器人失败检测综述 | Fourlas & Karras 2021（*Machines*）、Zhang 2017 Resilient Robots；电动车方向只有一手论文；失败检测找到 AweRoFaM 清单（24 篇综述），其中没有学习型策略失败检测的专门综述 | Fourlas 入选 N6；Zhang 入选 N3；Visinsky 1994、Khalastchi 2018 列入 TODO |
| 34 | Semantic Scholar 批量接口查 24 篇候选的引用数、出处、开放获取链接 | 一次成功；发现 Khan 等 2025 *AI Review* 开放获取（引用 42）、Visinsky 1994 有 Rice 仓库链接 | Khan 入选 N1 |
| 35 | curl 下载 18 个 PDF，`pdftotext` 两种模式转文字（存 scratchpad `survey_txt/`，命名 S_ / R_） | MDPI 直链被拦，改用 mdpi-res 附件地址后成功；Rice 仓库 403（已迁移）；ScienceDirect 两篇只返回网页 | 15 篇入选并读全文；Visinsky 列入 TODO #14 |
| 36 | 写 `tools/CARD_BRIEF_NEIGHBOR.md`（邻近领域卡片模板：领域方法族编号、"前提假设"列、"可借鉴点"小节）；扩展 `verify_quotes.py` 的映射 | — | 统一编号，便于拼 05 的小树 |
| 37 | 派 5 个阅读代理写 15 张邻近领域卡（按领域分组）；1 个代理检索"19 个想法是否已进入学习型足式 / 轮足"（arXiv API 45 条检索式 + WebSearch 13 次，结果写入 `_neighbor_transfer_check.CN.md`） | 全部完成 | — |
| 38 | 学生追加要求：每个领域（含主链）专门找 2026 年综述；写一份图书馆待办清单 | 派 1 个代理做 2026 专项检索：arXiv API 按提交时间倒序筛 2026；Crossref 拉 *Annu. Rev. CRAS* 第 9 卷全目录（25 篇）及 *Annual Reviews in Control*、*IEEE CSM*、*Prog. Aerosp. Sci.*、*Science Robotics*、*IJRR*、*T-RO*、*Automatica*、*RAS* 的 2026 目录；Unpaywall 查开放获取 | 结果见 `01_survey_list.CN.md` 第四节 |
| 39 | 2026 专项检索结果 | **找到 Frey 等 2026 *Science Robotics*（ETH Hutter 组）**，更正第 9 轮"2026 年没有顶级组足式综述"的说法；N2、N3 没有 2026 年专门综述；8 篇 2026 综述付费或脚本 403 | Frey 加入主链（R9c）；另 5 篇 2026 综述（Physical AI、Milz & Looye、Wang 等、No Free Checker、Zheng 等）入选并写卡；拿不到的列入 TODO |
| 40 | 按主编者的成本要求，6 张 2026 卡片改派 Sonnet 阅读代理（每个代理 1–3 篇） | 全部完成 | — |
| 41 | 核对所有新卡：`verify_quotes.py` 全部跑一遍；另写页码脚本（找到引文实际所在 PDF 页，与卡片标注对照）；Frey 卡 3 条、其他 2026 卡各 1 条引文读上下文 | 21 张新卡共约 650 条英文引文；剩余"失败"共 9 条，均为 arXiv 元数据字符串、参考文献题名、检索词列表、被拆开的表格单元格、跨页（Hsu 卡 1 条，人工核对属实）；页码不一致的全部是"论文题名在参考文献页"或第二份原文（QD 书章）未纳入脚本 | 无需删改引文 |
| 42 | 核对出版状态：Crossref 查 Frey（*Sci. Robot.* 11(116):eaee0787, 2026-07-29）、Zheng（*Annu. Rev. Control* 63:101086，卷年 2027）、Blaha（*Actuators* 12:282，DOI 10.3390/act12070282）、Brunke（*Annu. Rev. CRAS* 5:411–444）、Gu 2025 人形综述（*T-Mech* 31:2300–2330，DOI 10.1109/TMECH.2025.3579247）；arXiv API 查 2026 综述的 comment / journal-ref | 全部核到；Gu 人形综述的出处从"很可能"改为"已核" | 已改 Frey、Zheng 卡的状态行与 `01` 主链第 7 行 |
| 43 | 树：`tree_data.py` 加 NB 枝（5 个领域节点 + 15 个想法节点，颜色表示"迁移状态"）和 R9c、R11 两轮；`details.py` 加 NB 节点说明（引文全部取自已核卡片），并给 L5、L6、L14 各补一条 Frey 引文；`gen_tree.py` 让最终图的 🆕 仍只标 R10 节点；模板加 NB 枝的图例 | 详情里 70 条引文对照原文 68 条通过，另 2 条是 Gravina 一手论文（不在综述原文里，此前已核 PDF） | — |
| 44 | 重新生成并校验：Mermaid 语法脚本（02 中 11 个、03 中 9 个、05 中 6 个、生成文件 21 个，全部 0 错误）；HTML 标签闭合、无外部资源；node + DOM 桩逐个点击 67 个节点，详情面板均正常 | 通过 | 浏览器外观与 GitHub 渲染仍未目视检查 |
| 45 | 写 `TODO_for_student.CN.md`（29 项，按重要性排序）、`05_neighbor_fields.CN.md`、02 的 R9c 节、`01` 第四、五节、`04` 第三部分 | 05 中 35 条英文引文片段全部对照原文通过 | — |
| 46 | 写完后对照 `STATUS.CN.md` 决策日志，发现本组 12-05 已用准静态受力可行性模型做过事先定规则的预测检验且未通过（`05_experiments/wheel_leg_redundancy.CN.md` §9） | 初稿把 T5（可达力集）排为最值得迁移、并给 A 的 S5 加 1，与本组实验矛盾 | 更正：T5 降为机理解释工具；A 维持 19 分；05 第 3–5 节与 04 第三部分已改 |

### 2026-12-06（第三部分：学生用学校账号下载的 22 个全文 PDF）

起因：学生把 TODO 中的大部分文献下载到 `01_papers/survey_tree/`（22 个文件，不移动、不改名）。约定：阅读由 Sonnet 代理按全文写卡，主编者逐卡抽查引文（每卡 ≥ 3 条）对照 PDF 原文；只做文献，不碰服务器、不提交 git。

| # | 动作 | 结果 | 决定与原因 |
|---|---|---|---|
| 47 | `pdfinfo` + `pdftotext`（-layout 与 -raw 两种）把 22 个 PDF 转成文字，存 scratchpad `ft1206/`（S_Pxx / R_Pxx，`index.txt` 记编号→文件名→页数） | 全部成功 | 编号 P01–P22 按文件名字母序 |
| 48 | 核对每个文件到底是什么 | **三处与预期不符**：(1) `A Survey of Wheeled-Legged Robots.pdf`（Git LFS，约 100 MB）是整本 CLAWAR 2022 论文集（633 页），Bjelonic 综述在 PDF 第 109–119 页（书页 83–93）；同书 PDF 第 145–153 页另有 Lee、Bjelonic、Hutter 的轮足 RL 论文。(2) 原以为含两篇的 Jiang & Yu 文件实际**只有 Yu & Jiang 2015**（12 页，Annu. Rev. Control 39:46–57），**Jiang & Yu 2012 不在其中**。(3) `Bibliographical review on reconfigurable FTC` 是 **2003 年 IFAC SAFEPROCESS 会议版**（12 页，扫描 OCR），不是 2008 年 *Annual Reviews in Control* 期刊版（24 页） | (2)(3) 在 TODO 中标为"部分完成"，卡片注明读的是哪个版本 |
| 49 | Blanke 教材（701 页）定位章节：第 1 章 PDF 20–54、第 4 章 94–133、第 5 章 134–228、第 8 章 356–400、第 9 章 401–478 | — | 只读第 1、4、5、8、9 章中与可诊断性、容错结构、重构与冗余有关的部分 |
| 50 | 写 `tools/CARD_BRIEF_FULLTEXT_1206.md`（全文批次的补充模板：一手论文卡 9 节、"专项检索"关键词组、"与旧卡的差别"） | — | — |
| 51 | 协调者决定：TODO #6（CoRL 2026 "Damage-Aware Quadruped Locomotion"）学生用学校账号也检索不到，**关闭为"拿不到全文"**，只保留为低权重风险备注，不再花检索 | — | 见下方 TODO 更新 |
| 52 | 会话中断一次；重启后确认 `cards/` 中尚无新卡，重新派出全部阅读代理 | — | — |
| 53 | 派 9 个 Sonnet 阅读代理（每个 1–3 个 PDF；Blanke 教材、三篇一手论文各单独或一组）；`verify_quotes.py` 增加 22 个新卡到 ft1206 文本的映射，Frey 卡改为对照正式版 | 21 张新卡 + Frey 卡升级，全部写完 | — |
| 54 | 主编者核对：`verify_quotes.py` 全量跑；另写 `spot1206.py`（找出每条引文实际所在 PDF 页，与卡片标注对照）；每张卡至少抽查 3 条引文的页码，三篇一手论文另外核对关键事实（故障类型、真值 / 估计、误诊实验、表 2 平均值） | 新卡引文全部逐字通过；剩余"失败"均为关键词列表、文件名、参考文献题名、OCR 版权行。**改了 2 处**：Manchester 卡 SDP 引文页码 p.8 → p.10；Liu 轮毂电机卡一处 "to" → "into"（原文 "phase lag into the motor drive system"）。Kurniawan 卡 1 条跨页引文（中间夹页眉）人工核对属实。FT-WBC 表 2 在提取文本中行错位，只核了平均行（91.8 = 六个关节"Ours"的均值） | 核对明细见下方"第三部分卡片核对"表 |
| 55 | 发现需要更正的旧说法 9 条（TODO #2、#7、#13 文件内容；迁移表 T4、T18；MoE 权重的仓库记录；Gu 2026 第一作者；Frey 正式版计数；"Pillai 是唯一含足式的容错综述"） | 写入 02 的 R12 节 | — |
| 56 | 填 `_neighbor_transfer_check.CN.md` 的"未核"格（T1、T4、T5、T6、T8、T10、T17、T18 共 10 处，标 [全文已核 12-06]），补置信度说明第 3、4、6、7 条 | — | — |
| 57 | 树：`tree_data.py` 加节点 L19 和旁支轮 R12（无颜色变化，⭐ 8 个）；`details.py` 末尾加 12-06 补充块（M12W、L15、NT17、NT10、NT4、NT5、NT3、NT18、L6、L12 的新引文与说明，新节点 L19）。改前备份在 scratchpad | `gen_tree.py` 重新生成；`final_tree.html` HTML 标签闭合检查 0 错误、无外部资源、node + DOM 桩点击 68 个节点全部正常；02、03、05 共 27 个 Mermaid 块语法脚本 0 错误 | 03 只替换了 4 个变化的图块（总图两张、D 枝、NB 枝） |
| 58 | 写 02 R12 节、03 头部与速查表、05 第 7 节、04 第四部分（重新打分）、TODO 末节（还缺什么）、`06_fulltext_update_2026-12-06.CN.md`；STATUS 决策日志加一条 | 分数只改一处：F 的 S5 3 → 4（18 → 19）；无切入点被关闭 | 理由见 04 第四部分 B |

### 2026-12-07 凌晨（第四部分：候选 gap 的解法地图 + 树补薄处 R13 + 找 gap 的方法文献）

起因：协调者布置夜间文献工作：(A) 对候选 gap #1–#5 和学生今晚手测得到的两条新线索（边走边转笨拙、零指令站姿漂移）做"解法地图"；(B) 树在非故障候选上偏薄，补 6 个方向的权威综述（R13）；(C) 找 gap 的方法文献；(D) 早上用的汇总。只做文献，不碰服务器、不提交 git。

| # | 动作 | 结果 | 决定与原因 |
|---|---|---|---|
| 59 | 读 STATUS、candidate_gaps、查新 12-06、03、04、06、本日志、TODO；查 capability_map §7.3 训练配置 | 新线索的直接依据：GRAM 训练**没有零指令环境、没有零指令静止奖励和关节偏离奖励**，robot_lab 有（−2、−1、+0.1、2% 静止）；指令用朝向控制 | 零指令站姿漂移先按"没练过"假设处理，查新重点放在"加奖励之后还剩什么" |
| 60 | 写共用简报 `scratchpad/sol1207/BRIEF_1207.md`、`scratchpad/r13/BRIEF_R13.md`；先建 `novelty/gap_solution_map_2026-12-07.CN.md` 骨架（含进度表） | — | 会话可能中断，先留进度 |
| 61 | 并行派 14 个 Sonnet 代理：7 个 gap 解法地图（G1–G7，每个读 3–5 篇全文，文本存 `scratchpad/sol1207/txt/`）、6 个 R13 综述卡（PDF 存 `01_papers/survey_tree/`，文本存 `scratchpad/r13/txt/`）、1 个方法文献（C） | 13 路已交稿（轮足综述一路未交） | 每路全文由主编者用 `scratchpad/sol1207/vq.py` 全量核引文，并抽查 ≥ 3 条页码 |
| 62 | 逐份核对代理草稿：脚本 `scratchpad/editor/vq_ed.py` 把英文引文对照 pdftotext 文本（我原来的 `vq.py` 被一个代理覆盖，重写）；每份抽查 ≥ 5 处页码和关键数字 | G1 19/19、G2 24/26、G3 30/31、G4 26/27、G5 48/54、G6 19/19、G7 21/23、C 36/45 通过；未通过的都已解释：检索式、arXiv 元数据、只读摘要 / 题录的条目（笔记里已标）、跨页或连字符断行的引文。数字核对：SAC-Loco 90.77/68.38（表 V p.7）、共形开关表 I、Go2-W 0.76 偏航力矩（p.5）、2606.21387 表 7 偏航 ±0.5、robot_lab 第 157/170–171/174 行、Dey & Koops 24% / 22% | 全部属实，草稿可用；代理的"判断"只作参考，汇总时由主编者重写 |
| 63 | 核对 R13 的 10 张卡（Bao、Lee、Hobbs、Zheng、Hodge、Nasvytis、Kirk、Run、Schott、Robust Gymnasium） | 脚本全部通过，抽查页码全部对得上 | 入树。轮足 2026 综述的代理到写本行时仍未交卡，R13 先不改 M16 / L12 |
| 64 | 主编者补算侧翻力：本地 URDF 髋 y 偏置 0.0465 + 大腿 y 偏置 0.0955 → 轮接地点距中线约 0.142 m；总质量约 19.5 kg；机身高度 0.40 m → 准静态侧翻力约 68–75 N | 与 G2 草稿用的 0.55 m 轮距（来自赛车论文的表，含义未核）不一致；我们的膝点 40 → 60 N 正落在 68 N 下方 | 候选 #2 的剩余空间从"中"改为"中→小"；把"确认轮距"写进 TODO §6.3 |
| 65 | 写 `novelty/gap_solution_map_2026-12-07.CN.md`：≤ 50 行摘要表（剩余空间、理由、最便宜的决定性实验、审稿人反对、一句"想法"）、排序与事先写定的改判条件、逐 gap 结论、覆盖说明、附录 A（7 份代理方法族全表） | 排序 #4 > #1 ≈ #3 > #5 > #2 > #6 > #7 | #1 降到与 #3 并列：门控上限 0.656 对"永远 z=0"0.648 只差 0.008，在噪声量级（方法笔记 §2）；#3 的"超加性"取决于零模型，只有"摩擦 0.1"在余量零模型下仍成立 |
| 66 | 树 R13：`tree_data.py` 加 L10b、L10c、L21、L12b、L12c 和 R13 轮；`details.py` 加新节点与 L15、L2、L3、NT13、NT15 的核对过的原文；`gen_tree.py` 把 R13 新节点也标 🆕；生成到临时目录 → 23 个 Mermaid 块语法检查 0 错、HTML 标签配对 0 错、无外部资源、节点桩点击 73/73 有面板 → 复制 `final_tree.html`；用生成的块替换 03 的 9 个图，02 加 R13 节并重生成逐轮总表，03 头部 / 图例 / 速查表、05 §8 | 已有节点颜色都不变 | 修改前备份在 `scratchpad/editor/*.bak.*` |
| 67 | TODO §六（付费 / 被拦全文 11 条，DOI 于 12-07 经 Crossref 核对，Anderson 2001 的题名据此更正；6 个新主题的 Xplore / Scholar / 知网 / OpenReview 检索式；两件不用账号就能做的事）；DOCS_INDEX 加 4 行；STATUS 决策日志加一条 | — | 未提交、未连服务器、未跑实验 |
| 68 | 覆盖与失败（如实记录） | arXiv API：关键词检索常返回空或 429，按 id 取多数可用；Semantic Scholar、OpenAlex：429 / 当日额度用尽，多数代理没有调用；MDPI、bioRxiv：对脚本 403；Google Scholar、IEEE Xplore、知网、OpenReview：本轮没查 | 所以"没找到"的把握都比平常弱一档，已写进解法地图 §3 |
| 69 | 会话中断后重启：核对磁盘上的交付物（解法地图、方法笔记、02/03/05、TODO、DOCS_INDEX、STATUS、10 张 R13 卡都在），只有轮足综述卡缺失 → 重派 1 个 Sonnet 代理；核对卡 `2026_petri_wheellegged`：脚本 21/23 通过（未过的是刊名元数据和一条跨 p.10–11 页脚的引文，人工确认），抽查 3 处页码、Crossref 核 DOI，PDF 头确为 %PDF；L12a 加 ⭐、M16 加原文，重生成树（22 个 Mermaid 块 0 错、点击 73/73），02/03/TODO 更新；删除代理早先存下的 MDPI "Access Denied" 假 PDF | Petri 2026 只讲被动轮；主动轮足 2024–2026 开放获取综述检索未见（arXiv API、Crossref 可用；OpenAlex、Semantic Scholar 429；MDPI 403） | 已有节点颜色不变；Gomes & Pinto 2024（DOI 已核）列入 TODO |

### 第三部分卡片核对（2026-12-06）

| 卡片 | 版本 | 脚本逐字核对 | 主编者页码抽查 |
|---|---|---|---|
| P_2026_ftwbc | arXiv v2 | 20/20 | 5 条 + 表 2 平均行 + "w/o FE"两处矛盾描述，全部属实 |
| P_2026_moe_ftloco | arXiv v2 | 21/21 | 3 条 + "诊断网络用仿真真值标签监督"（p.4）原文上下文 |
| P_2026_sgcpg | arXiv v1 | 32/32 | 4 条 + "100% 只对 flown pair"、表 IV 离线估计 |
| P_2002_yang_ftgaits | IEEE 期刊版 | 19/19（1 条关键词） | 3 条，按单页提取核对印刷页码 |
| 2022_bjelonic_wheeledlegged | LNNS 章节 | 37/37 | 5 条 |
| 2026_frey_legged_scirob（升级） | Sci. Robot. 正式版 | 只对正式版：68/68 | 6 条 |
| 2026_gu_humanoid_scirob | Sci. Robot. 正式版 | 45/45 | 4 条 |
| 2026_kurniawan_perceptive | RAM 正式版 | 46/47（1 条跨页，人工属实） | 4 条 |
| 2026_cao_humanoid_unstructured | RAM 早期访问版 | 47/47 | 4 条 |
| N1_2016_blanke_textbook | 第 3 版 | 78/80（2 条关键词） | 6 条 |
| N1_2003_zhang_reconfigftc | IFAC 2003 会议版（OCR） | 31/33（版权行、表格词） | 5 条 |
| N1_2015_yu_safetyftc | 期刊版 | 44/48（文件名、参考文献片段） | 4 条 |
| N1_2026_noun_rlftc | 期刊版 | 61/62（1 条关键词） | 5 条 |
| N1_2026_pillai_robotpdm | Preprints.org v1 | 35/35 | 6 条 |
| N1_2018_khalastchi_robotfdd | ACM CSUR | 37/37 | 3 条 |
| N3_2026_french_manipulatorfd | RAS 期刊版 | 40/40 | 6 条 |
| N2_2013_johansen_controlallocation | Automatica | 59/60（1 条关键词） | 5 条 |
| N6_2026_aner_uavftc | AST 期刊版 | 73/73 | 6 条 |
| N6_2026_liu_inwheelmotor | MST 期刊版 | 32/32（改 1 处后） | 4 条 |
| N6_2026_wang_wheelforce | Annu. Rev. Control | 33/33 | 4 条 |
| N4_2026_manchester_nnloop | Annu. Rev. CRAS | 35/35 | 6 条（改 1 处页码） |
| N4_2026_robey_contextsafety | Sci. Robot. 观点文章 | 27/27 | 5 条 |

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
2. ~~Gu 等的正式发表信息未在期刊官网核实~~（2026-12-06 已由 Crossref 核到）；Bjelonic 等轮足综述（ETH，2022）没拿到全文；preprints.org 的容错综述没拿到全文和作者。
3. ~~2026 年没有找到顶级组写的足式综述，第 9 轮证据偏弱~~（2026-12-06 第二次检索找到 Frey 等 2026 *Science Robotics*，加为 R9c）。
4. "综述之后"一轮的大部分一手论文只核到 arXiv 记录和摘要；IEEE Xplore 原生检索、Google Scholar、OpenReview、知网 / 万方未覆盖；12 月的新 arXiv 可能遗漏。
5. Mermaid 图没有在 GitHub 上实际渲染，只做了语法检查；HTML 没有在浏览器里目视检查外观。
6. 第二部分（邻近领域）：三篇锚点文献（Zhang & Jiang 2008、Johansen & Fossen 2013、Blanke 教材）和 8 篇 2026 综述没拿到全文，统一列在 [`TODO_for_student.CN.md`](TODO_for_student.CN.md)；迁移核查同样没有覆盖 IEEE Xplore、Google Scholar、OpenReview、知网。

7. 第三部分（12-06 全文补读）：Blanke 教材只读 5 章；Pillai 转述的 Liu RA-L 2025、Wang TIE 2025、Allard Nat. Commun. 2026 原文未读；Zhang & Jiang 只有 2003 会议版、Jiang & Yu 2012 缺；`final_tree.html` 仍未在浏览器里目视检查。

## 六、文件与工具

- `tools/CARD_BRIEF.md`：阅读卡片的统一模板与节点词表；`tools/CARD_BRIEF_NEIGHBOR.md`：邻近领域卡片的补充模板（领域方法族编号）。
- `tools/verify_quotes.py`：引文核对（需要先把综述 PDF 下载并用 `pdftotext` 转成 txt，路径在脚本开头）。
- `tools/tree_data.py`、`tools/details.py`、`tools/gen_tree.py`、`tools/tree_template.html`、`tools/02_template.md`、`tools/03_template.md`：树的数据、生成器与文档模板。改数据后运行 `python gen_tree.py <输出目录>`，再把生成的图贴回模板（本次的拼装步骤见日志第 22 条）。

## 四、引文核对的做法

- 原文：arXiv/期刊 PDF → `pdftotext`（两种模式）。
- 卡片中所有长度 ≥ 25 字符、不含中文的引号内容都被抽出，规范化后（小写、去掉空格标点、合并行尾连字符）必须是原文的子串；含 "..." 的引文分段比对。
- 不通过的引文：要么删除，要么在卡片中改为白话转述并去掉引号。跨页被页眉打断的两条（Moos 卡、Aljalbout 卡）人工核对属实，保留并注明"跨页"。
