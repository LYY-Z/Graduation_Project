# 参考文献联网核对报告（2026-12-24）

范围：任务指定的 9 项。只写本报告，未改 `refs.md`、`ch*.md`，未做 git。
合稿编号按 ch1–ch6 的首次引用顺序用脚本算出：[6]=`kumar2021rma`，[28]=`wei2025msppo`，[38]=`unitree2026urdf`，[39]=`robotlab`，[44]=`rslrl`，[45]=`pinto2018asymmetric`，[46]=`page1954cusum`，[47]=`todorov2012mujoco`，[48]=`toppo`。

读法标注：**原文** = 下载 PDF 或网页源码后直接检索、阅读；**摘取** = 经网页抓取工具由小模型抽取的页面内容。

## 零、必须处理的问题（按重要性）

1. **[39] robot_lab 的作者和题名与官方引用格式不符**（第 2 节）。
2. **6.3 节对 TOPPO 组件的描述有误**：优势归一化不是 TOPPO 的组件（第 3 节）。
3. **Fu 等的实机描述不完整**：原文图 2 还有四足实机照片，含整腿损伤（第 4 节）。
4. **JHA 建议补引**，并收窄两句"缺少……分层评测"（第 9 节）。

## 1. Page 1954 [46]、Todorov 等 2012 [47]

| 项 | 核实结果 | 来源 |
|---|---|---|
| Page | E. S. Page, Continuous inspection schemes, *Biometrika*, 1954, 41(1-2): 100-115, DOI 10.1093/biomet/41.1-2.100（摘取） | https://api.crossref.org/works/10.1093/biomet/41.1-2.100 |
| Todorov | Emanuel Todorov, Tom Erez, Yuval Tassa；2012 IEEE/RSJ International Conference on Intelligent Robots and Systems；pp. 5026-5033；IEEE；DOI 10.1109/IROS.2012.6386109（摘取） | https://api.crossref.org/works/10.1109/IROS.2012.6386109 |

结论：两条现稿写法**无误，不用改**。只需把 `refs.md` 的"核验 D"更新为 Crossref 已核。

## 2. [6]、[45]、[38]、[44]、[39]

### [6] `kumar2021rma`、[45] `pinto2018asymmetric`（缺出版者）

- 现稿：`…[C/OL]//Robotics: Science and Systems XVII. 2021[2026-12-22]. https://doi.org/…`
- 核实：两条的出版者都是 **Robotics: Science and Systems Foundation**；Crossref 没有出版地。题名、卷次（XVII、XIV）、年份、DOI 相符。RMA 共 4 位作者（Kumar, Fu, Pathak, Malik），Pinto 文 5 位。
- 来源：https://api.crossref.org/works/10.15607/RSS.2021.XVII.011 、 https://api.crossref.org/works/10.15607/RSS.2018.XIV.008
- 建议（出版地按 GB/T 7714 写 `[S.l.]`）：
  - `Kumar A, Fu Z, Pathak D, et al. RMA: rapid motor adaptation for legged robots[C/OL]//Robotics: Science and Systems XVII. [S.l.]: Robotics: Science and Systems Foundation, 2021[2026-12-22]. https://doi.org/10.15607/RSS.2021.XVII.011.`
  - `Pinto L, Andrychowicz M, Welinder P, et al. Asymmetric actor critic for image-based robot learning[C/OL]//Robotics: Science and Systems XIV. [S.l.]: Robotics: Science and Systems Foundation, 2018[2026-12-22]. https://doi.org/10.15607/RSS.2018.XIV.008.`

### [38] `unitree2026urdf`（缺更新日期）

- 核实：`unitree_ros` 仓库中该文件最近一次提交为 **2025-06-19**（a3b70cae），首次加入为 2024-09-09。
- 来源：https://api.github.com/repos/unitreerobotics/unitree_ros/commits?path=robots/go2w_description/urdf/go2w_description.urdf
- 建议：`Unitree Robotics. go2w_description.urdf[EB/OL]. (2025-06-19)[2026-12-24]. https://github.com/unitreerobotics/unitree_ros/blob/master/robots/go2w_description/urdf/go2w_description.urdf.`
- 提醒：训练实际用的是 robot_lab v2.3.2 里的 URDF（`03_code/go2w_fault_rl/THIRD_PARTY.md`）。ch2 第 60 行已写明这一点；本条只对应 ch2 第 5 行的关节定义。两份文件是否一致未核实。

### [44] `rslrl`（只有年份）

- 核实（摘取）：Schwarke C, Mittal M, Rudin N, Hoeller D, Hutter M；只有 v1，2025-09-13；无期刊或会议信息。
- 来源：https://arxiv.org/abs/2509.10771
- 需要改（补日期）：`Schwarke C, Mittal M, Rudin N, et al. RSL-RL: a learning library for robotics research[EB/OL]. (2025-09-13)[2026-12-22]. https://arxiv.org/abs/2509.10771.`

### [39] `robotlab`（只有年份）——**作者和题名需改**

- 现稿：`Fan Z, Shi H, Wang Z, et al. Robot-Lab: a unified platform for robot learning[EB/OL]. (2024)…`
- 核实（原文）：README 的官方引用块只有**一位作者 Ziqi Fan**，题名 **robot_lab: RL Extension Library for Robots, Based on IsaacLab**，year 2024。main 分支和 v2.3.2 标签一致。LICENSE 版权人也只有 Ziqi Fan。现稿的 "Shi H, Wang Z" 和副题名在官方引用里没有出现，应视为错误。
- 本项目用的版本：v2.3.2（`03_code/go2w_fault_rl/MANIFEST.md`），发布日期 2026-02-03。
- 来源：https://github.com/fan-ziqi/robot_lab 、 https://raw.githubusercontent.com/fan-ziqi/robot_lab/v2.3.2/README.md 、 https://api.github.com/repos/fan-ziqi/robot_lab/releases
- 建议：`Fan Z. robot_lab: RL extension library for robots, based on IsaacLab: v2.3.2[CP/OL]. (2026-02-03)[2026-12-24]. https://github.com/fan-ziqi/robot_lab.`
  （`[CP/OL]` 是计算机程序的文献类型标识；要与全表统一也可保留 `[EB/OL]`。）

## 3. TOPPO [48]

- 现稿：`Li Y, Lin G, Qu A, et al. TOPPO: … [EB/OL]. (2026-05-12)…`
- 核实：题名相符；作者 Yuanpeng Li, Gefei Lin, Annie Qu, Rui Miao；v1 2026-05-12，v2 2026-11-03，v3 2026-11-07；arXiv 备注栏写 "Accepted at NeurIPS 2026. Camera-ready version"（摘取）。论文集卷次和页码**未能核实**。
- 来源：https://arxiv.org/abs/2605.11473 、 https://arxiv.org/pdf/2605.11473
- 著录建议（引当前版本，仍按预印本著录）：`Li Y, Lin G, Qu A, et al. TOPPO: rethinking PPO for multi-task reinforcement learning with critic balancing[EB/OL]. (2026-11-07)[2026-12-24]. https://arxiv.org/abs/2605.11473.`

**正文描述需改。** `ch6.md` 第 33 行："引入多任务强化学习中的优势归一化与价值网络层归一化等训练组件[@toppo]"。

- 原文（直接检索）：TOPPO 的四个模块是 **PopArt、价值网络层归一化（LN-c）、FairGrad（α=1）、actor 端 PCGrad**。
- 原文实验设置明确写：普通多任务 PPO 基线去掉这四项后，**仍保留按任务的优势归一化**。所以优势归一化不能算作该文提出的组件。
- "价值网络层归一化"这一半相符。
- 建议改为："在共享网络上引入多任务强化学习中的价值网络层归一化、按任务回报归一化等价值网络训练组件[@toppo]，以提高……"
- 备注：项目里的 PANC 实验用的是"按任务优势归一化 + critic LayerNorm"（`04_research/method_design/thesis_closing_experiments_2026-12-21.CN.md` 第 548 行）。正文或附录若提到它，也不要把优势归一化归给 TOPPO。

## 4. Fu 等 [26] `ceirl`

- 著录：作者 Yangqing Fu, Yang Zhang, Qiyue Yang, Liyun Yan, Zhanxiang Cao, Yue Gao；CoRL 2025，PMLR 305: 3285-3303。**现稿无误。**
- 来源：https://proceedings.mlr.press/v305/fu25b.html 、 PDF https://raw.githubusercontent.com/mlresearch/v305/main/assets/fu25b/fu25b.pdf

正文（`ch1.md` 第 27 行）："Fu 等在四足仿真中测试了单关节零力矩，在六足实机上测试了两个关节同时失去力矩"。核对结果（原文）：

| 内容 | 原文 |
|---|---|
| 四足单关节零力矩 | 表 1 逐个关节列出 12 项，含 Zero Torque 和 Lock Joint 两类。相符 |
| 六足实机两关节 | 4.3 节：两条中腿的大腿关节受损，力矩保持为零。相符 |
| 四足实机 | 引言称在四足和六足上都做了仿真与实机实验；**图 2 是四足实机照片**（多种地形，其中一张标 "Whole Leg Damage"）。正文未给四足实机的定量结果。**现稿漏掉了** |
| 三个关节 | 附录 B.3 还在六足上做了三关节损伤的鲁棒性评测，原文没有写清是仿真还是实机 |

现稿没有写错的事实，但读者会以为该文没有四足实机，且整腿损伤属于多关节。建议改为："Fu 等在四足仿真中定量测试了单关节零力矩与锁死，在四足实机上作了演示（含整腿损伤），在六足实机上测试了两个关节同时失去力矩[@ceirl]。"

`refs.md` 第 59 行"正文已标【待核对】"的备注可以更新。

## 5. 表 1-1 的 Xu 等（AcL）[24]

- 现稿："四足 | 零力矩 | 4 | 有（1–2 个关节）"。
- 原文：实机为 Go2，"single- and double-joint faults"；故障方式是把受损关节的电机输出力矩置零，仿真与实机相同；最多 4 个关节，分布在一条或两条腿上。
- 结论：**现稿准确，不用改。**
- 著录：Tianyu Xu, Yaoyu Cheng, Pinxi Shen, Lin Zhao；v1 2025-03-27，v2 2025-03-28；未见正式出版信息。现稿日期是 v1 日期，可保留；要与引当前版本的做法统一则写 2025-03-28。
- 来源：https://arxiv.org/abs/2503.21401 、 https://arxiv.org/pdf/2503.21401

## 6. `sun2026damage` [27]、`you2026higher` [19]

### Sun 等

- 核实到：本地保存的全文首页印有 "10th Conference on Robot Learning (CoRL 2026), Austin, Texas, USA"，作者与现稿一致（原文）；https://paperswithcode.co/paper/132586 列为 CoRL 2026（二级来源，摘取）。
- **未能核实**：是否已正式出版、页码、DOI。OpenReview 页面要求浏览器验证，抓取不到；arXiv 接口按题名检索为 0 条；DBLP 拒绝访问；CoRL 官网抓到的页面不含论文列表。
- 结论：**现稿写法保留**（不写页码）。提交前用浏览器打开 https://openreview.net/forum?id=JwpvRd730L 看一眼。
- 正文描述（"Go2""行驶中的单关节失效""训练仅单关节"）与本地原文相符：训练只用单关节故障，评测另含同一条腿的双关节，实机为 Go2。

### You 等

- 核实：Derek You, Zafir Shamsi, Keqin Wang, Christine Allen-Blanchette；只有 v1，2026-10-07；备注 "Accepted to IROS Workshop BLPC 2026"；无期刊或会议论文集信息（摘取）。
- 来源：https://arxiv.org/abs/2610.10934
- 结论：**现稿无误**，按预印本著录。

## 7. [28] `wei2025msppo`

- 现稿题名 "Beyond topology: a morphological symmetry graph representation for locomotion policy learning" 是 v3（2026-11-09）的题名。作者 Wei S, Chen X, Xie F 等 6 人。**著录无误。**
- 方法名：**v3 并没有废弃 MS-PPO**。v3 摘要（原文）写的是：图表示方法 "instantiated as MS-PPO with PPO on Go2 and MS-SAC with FastSAC on G1"。改掉的是题名（v1 题名为 "MS-PPO: Morphological-Symmetry-Equivariant Policy for Legged Robot Locomotion"）。
  - 所以正文若要称呼 Go2 上的方法，写 "MS-PPO" 仍然正确。现稿不写名称也没有问题。
- 正文"在 Go2 上做了单关节零力矩实验"相符（原文：单关节指令力矩整回合置零，含实机）。
- 来源：https://arxiv.org/abs/2512.00727 、 https://arxiv.org/abs/2512.00727v1

## 8. 三篇中文文献 [9]–[11]

三篇都读了期刊官网页面的 citation 元数据（原文）。题名、作者、年、卷、期、页码**全部相符，不用改**。

| 键 | 官网核实 | 来源 |
|---|---|---|
| `wu2021biped` | 吴晓光, 刘绍维, 杨磊, 邓文强, 贾哲恒；自动化学报；2021, 47(8): 1976-1987；DOI 10.16383/j.aas.c190547 | https://www.aas.net.cn/cn/article/doi/10.16383/j.aas.c190547 |
| `zhu2023gait` | 朱晓庆, 陈江涛, 张思远, 刘鑫源, 阮晓钢；北京理工大学学报；2023, 43(11): 1197-1204；DOI 10.15918/j.tbit1001-0645.2022.213 | https://journal.bit.edu.cn/zr/article/doi/10.15918/j.tbit1001-0645.2022.213 |
| `chen2025codesign` | 陈词, 余纪宇, 李超, 陆豪健, 高洪波, 熊蓉, 王越；机器人；2025, 47(5): 625-635；DOI 10.13973/j.cnki.robot.240239 | https://robot.sia.cn/article/cstr/32165.14.robot.240239 |

`refs.md` 里"中文题名未逐字比对"的备注可以去掉。

## 9. 是否补引 JHA

### 核实到的事实

- 题名：Joint-Health-Aware Reinforcement Learning for Robust Robot Control Under Actuator Degradation
- 作者：Haifa Zhang, Yijing Wang, Zhiqiang Zuo
- 状态：arXiv 预印本 2610.41348，只有 v1（2026-10-30），未见录用信息
- 来源：https://arxiv.org/abs/2610.41348 、 https://arxiv.org/pdf/2610.41348 （实验部分为原文）
- 项目记录：`04_research/novelty/motivation_survey_2026-12-14/reverify_2026-12-18_batch2.md` D3 节

| 项 | 内容 |
|---|---|
| 故障类型 | 出力退化：动作目标偏移量乘健康系数。通用设置的取值为 {0.7, 0.5, 0.3, 0.0}，0.0 即通道完全失效。Go2 一节没有单独重申取值。这是缩放动作目标，不等同于电机力矩置零 |
| 时间 | 除另有说明外，回合内固定。**但 Go2 的案例图（图 5）在 t = 1.5 s 注入 5 关节退化**，所以不能笼统说该文没有突发情形。Go2 训练时是否中途注入，原文未说明 |
| 关节数 | Go2 的 12 个腿关节中同时 1–8 个退化 |
| 平台 | Go2（Isaac Lab，平地与粗糙地形），另有 Walker、Cassie、Panda；**无实机** |
| 评测分层 | 固定采样网格：单关节 48 种，d=2–8 各 256 种，每任务 1840 种；按低（1–2）、中（3–5）、高（6–8）报告，图 6 给出逐个 d 的曲线。指标是回报。关节组合怎样抽取，原文未说明 |
| 其他 | 3 个种子；有"退化训练但无健康估计"基线；单一整机策略，无腿间参数共享 |

### (a) 不引用时哪些话站不住

- `ch1.md` 第 46 行第三点："缺少从全部组合中系统抽取、按失效电机数分层的评测。"
- `ch1.md` 第 27 行末："缺少面向任意组合、按失效电机数分层的系统评测。"

JHA 在 Go2 上按 1–8 个关节分层评测了上千种条件，且取值含完全失效。本文对"失效"的定义是零力矩，严格说两句还能辩护；但只要审阅者知道这篇，就会认为表述过宽。

不受影响的：第 46 行第一点（"较少"）、第二点（腿间共享），第 44 行末句（以参数共享为前提）。

### (b) 补引写法

放在第 27 行，Sun 等之前或之后：

> 出力退化方面，Zhang 等在 Go2 仿真中训练基于关节健康估计的策略，并按退化关节数（1–8 个）评测，退化程度最重为完全失效[@zhang2026jha]。

接区别句（可放在第 46 行之后或第 29 行前）：

> 与之相比，本文研究轮足平台（含轮电机的 16 个电机）在行驶中突发的零力矩失效，以四腿共享参数的策略应对，并从全部失效组合中抽取评测类，按失效电机数考察直立保持与速度跟随。

两句"缺少"同时收窄：

- 第 27 行末："……缺少针对任意组合突发零力矩失效、按失效电机数分层的系统评测。"
- 第 46 行第三点："第三，多电机零力矩失效的评测多只报告少数指定组合，缺少针对突发失效、从全部组合中系统抽取并按失效电机数分层的评测。"

不要写"JHA 只考虑回合内固定故障"或"JHA 没有系统抽取"，原文支持不了。

GB/T 7714 著录：

`Zhang H, Wang Y, Zuo Z. Joint-health-aware reinforcement learning for robust robot control under actuator degradation[EB/OL]. (2026-10-30)[2026-12-24]. https://arxiv.org/abs/2610.41348.`

表 1-1 不必加行。如要加：`JHA | Go2 | 出力退化（含完全失效） | 8 | 无`。

### (c) 建议：**补引**

它与本文同平台（Go2 系列）、同样按同时故障关节数分层，是第三点不足最直接的反例。补引的代价是两三句话，区别点（零力矩、突发、轮足、腿间共享、实际成功率指标）清楚。补引后其后的文献编号顺移，`TODO_FOR_AUTHOR.md` 里写的编号需重新核对；`refs.md` 第 125 行的"未用到"清单同步删掉它。

## 汇总

| 条目 | 结论 |
|---|---|
| Page、Todorov、Xu 表格行、You、Wei 著录、三篇中文 | 无误 |
| [6]、[45] | 补出版者 |
| [38] | 补更新日期 2025-06-19 |
| [44] | 日期改为 2025-09-13 |
| [39] | 改作者、题名，补版本和日期 |
| TOPPO | 改 ch6 组件描述；日期可改 2026-11-07 |
| Fu 等 | 著录无误；正文补四足实机 |
| Sun 等 | 出版状态、页码、DOI 未能核实；现稿保留 |
| JHA | 建议补引，并收窄两句 |
