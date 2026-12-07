# E｜2024｜Learning Robust Autonomous Navigation and Locomotion for Wheeled-Legged Robots
- 作者与单位：Joonho Lee, Marko Bjelonic, Alexander Reske, Lorenz Wellhausen, Takahiro Miki, Marco Hutter。ETH Zurich Robotic Systems Lab（RSL）；Lee 同时挂 Neuromeka（首尔），Bjelonic/Reske/Wellhausen 同时挂 Swiss-Mile Robotics AG（PDF p.1）。
- 出处与状态：**已正式发表**。Science Robotics, Vol.9, Issue 89, 2024，DOI 10.1126/scirobotics.adi9641。核验处：(1) PDF p.1 页眉 "This is the accepted version of Science Robotics Vol. 9, Issue 89, adi9641 (2024)"（注意：这个 PDF 是 accepted version，不是出版社排版版）；(2) arXiv 2405.01792 页面 Journal reference；(3) Crossref API 返回 container=Science Robotics, vol 9, issue 89, issued 2024-04-24, Crossref 被引 173（2026-12 查）。arXiv 只有 v1（2024-05-03，CC BY 4.0）。
- 篇幅与格式：arXiv 版共 22 页有内容：正文 + Methods 约 14 页（含 Statistical Analysis），参考文献 p.14–16（82 条），补充材料 p.17–22（实现细节、奖励、对比与消融、超参）。双栏。有 Movie 1、S1–S4、Dryad 数据代码（DOI 10.5061/dryad.gxd2547tg，p.16）。
- 全文获取与本卡读法：arXiv PDF（27 MB，已存 `01_papers/exemplars/2024_lee_wheeledlegged_scirob.pdf`）；txt 在 `.../exemplars_1207/txt/E_2024_lee_wheeledlegged_scirob.CN.txt`（layout）和 `.raw.txt`（无 layout，引文建议在 raw 里核）。全文通读，p.12–14 方法与 p.17–21 补充精读。注意：本论文 PDF 中的撇号在 layout 版会乱码，故下文引文都避开了带撇号的句子。
- 为什么选它：c 类（轮足学习）。Science Robotics 级别的"系统论文"范本：怎样把一个学习控制器写成一个完整故事（实机公里级部署 + 对比 + 补充材料里的消融）。

## 1. 研究点（一句话 claim）
用无人工步态先验的 model-free RL 训出轮足机器人的混合运动控制器（LLC），再用分层 RL 把导航策略（HLC）与它紧耦合，做成可在城市里公里级自主运行的完整系统。摘要原话："This work introduces a fully integrated system comprising adaptive locomotion control, mobility-aware local navigation planning, and large-scale path planning within the city."（摘要，p.1）

## 2. 他们怎么陈述 gap、怎么引出动机
- 引言结构：大背景（城市最后一公里物流）→ 为什么需要轮足（ANYmal 只能续航 1 小时、速度仅为人步行一半；纯轮式过不了台阶）→ 三个具体难点（混合运动、导航、系统集成）→ 本文方案。引言**没有**写贡献列表，而是在 p.3 用一段话概括做法与结果。
- 难点一（运动）："Firstly, hybrid locomotion remains a challenging area in legged robotics. Existing approaches for hybrid locomotion build upon simple heuristics to decide when to step and when to drive [10] or rely on pre-defined gait sequences [11, 12]."（引言，p.1）
- 难点二（导航）："Secondly, traditional navigation planning methods often overlook the unique characteristics of highly dynamic robots, leading to sub-optimal navigation plans."（引言，p.3）
- 难点三（集成）：以 Team Cerberus 在 DARPA SubT 中机器人"中途停下重规划、走之字形"为例（p.3），说明模块各自开发、靠启发式拼接会出问题。
- gap 证据类型：**文献论证 + 他们自己团队的前作失败经验**（引 Cerberus 的现场问题），引言本身没有预实验图；定量证据放在后面的对比实验（Fig.7）和补充 Table S1。
- 判断：gap 是"工程型"的（系统缺口），不是"理论缺口"；之所以能上 Science Robotics，是靠公里级真实部署的分量，而不是单点算法新意。

## 3. 问题形式化
- 两层 MDP。LLC：观测 = IMU 原始加速度/角速度 + 关节编码器 + 足部高度扫描（经验：不用状态估计器，p.4）+ 速度指令；动作 = 16 维（12 个关节位置 + 4 个轮速度指令，p.14）。HLC：观测 = LLC 的 RNN 隐状态、机器人周围高度图、最近 20 个历史位置（每 0.5 m 一个）与访问时长、两个路点及历史动作（p.13）；动作 = 基座速度指令 vx∈[-1,2]、vy∈[-0.75,0.75]、ωz∈[-1.25,1.25]，用 Beta 分布保证有界（p.13）。
- 没有"故障/扰动变量"形式化：鲁棒性来自特权学习（teacher 能看到摩擦、接触力等，student 只看带噪声的观测，p.12、p.21）。扰动是随机化的地形与摩擦、动态障碍（0.1–0.5 m/s，p.13）。
- 评价指标：机械运输成本 COT（式 1，p.5）、SPL（式 26，p.19）。

## 4. 方法结构与关键方程
- 框图 Fig.2（p.4）：全局导航图 → 两个路点 → HLC（10 Hz）→ 速度指令 + LLC 隐状态回传 → LLC（50 Hz）→ 关节位置 / 轮速。
- 训练三阶段（p.12）：(1) PPO 训 teacher LLC（特权信息）；(2) DAgger 蒸馏 GRU student（式 31 MSE 损失，p.21）；(3) 冻结 student，PPO 训 HLC。作者明说"交替微调只有边际提升，故未做"。
- 关键式：式 (2)/(10) 稠密路点奖励（离路点 <0.75 m 给 1，否则按速度在路点方向的投影）：引导 HLC 沿图最短路径；式 (3)/(12) 探索奖励：离路点远却停在旧位置附近则按驻留步数扣分（逼出"绕路探索"）；式 (4)–(8) 轮电机用神经网络做 actuator network（轮没有力矩传感器，所以学"速度指令历史→电流"）；式 (30) 地形参数的最小准则遗传筛选（只保留成功率在 [tl, th] 的地形）。
- 特点：**去掉了前作的 CPG 步态先验**，换来自发的步态切换（p.4、p.6）。

## 5. 理论
无。没有定理或稳定性证明。替代方式：文献论证（HRL 的分层优势引 Nachum 等，p.12、p.19）、消融表（Table S1）、实机统计。分量：0。

## 6. 实验设计
- 实机（主体）：苏黎世 Glattpark 与西班牙塞维利亚。13 个目标点任意顺序，总距离 8.3 km（"Our robot covered a total distance of 8.3 km with minimal human intervention."，p.6）；平均速度 1.68 m/s，机械 COT 0.16，对比 ANYmal 速度 3 倍、COT 低 53%（p.6；ANYmal 数据来自 SubT 视频 [33]，不是同条件重测）。峰值速度 5.0 m/s（p.8）。
- 对比实验（Fig.7，p.10–11）：与 Wellhausen 的采样式局部规划器（Cerberus 用的）在同一 LLC 下对比；仿真环境来自激光扫描；每方法重复 10 次（"The experiments were repeated 10 times per method."，Fig.7 注，p.10）。指标：失败率、碰撞率、规划时间（HLC 0.34 ms vs baseline >1 s）、速度跟踪误差（0.24 vs 0.45 m/s）。
- 消融（补充 p.19–20，Table S1）：5 个 baseline——无路径采样、无 WFC 地形特征、无记忆、无时间抽象（HLC 也 50 Hz）、端到端。指标 SPL 与成功率，1000 个随机地形，路径 5–10 m 与 10–20 m。结果：Ours 0.897/0.689（SPL），端到端 0.304/0.045，差距最大。
- 失败案例：Fig.7D 四类（记忆满了卡住、无记忆陷局部极小、baseline 对遮挡过度自信、baseline 跟踪误差大）；Fig.4B 三次人工干预（儿童、高草挡路、长走廊定位退化，p.6–8）。
- 统计：只报"mean and standard deviation over the full trajectory"（p.14），**没有**显著性检验、置信区间；仿真种子数未核到。
- sim→real：actuator network + 特权学习 + 原始 IMU（避免状态估计误差，p.4、p.14）。

## 7. 图表
- 主文 Fig.1 teaser（城市部署地点，p.2）；Fig.2 系统框图（p.4）；Fig.3 公里级任务热图 + 速度/COT 直方图（p.5）；Fig.4 城市挑战与三次干预（p.6）；Fig.5 局部导航五个场景（p.7）；Fig.6 步态与可通过性（p.9）；Fig.7 对比与失败案例（p.10）；Fig.8 程序化地形生成（p.13）。共 **8 图，主文 0 表**；补充有 Table S1（消融）、S2/S3（超参）和 Fig.S1（步态选择对比）。
- 判断：图多为多面板快照序列，几乎每个行为主张都有一张图撑着。

## 8. 论文骨架与篇幅分配
Abstract（0.3 栏）→ Introduction（约 2 栏，含文献综述）→ Results（System Overview 约 1.5 栏、公里级部署约 3 栏、Local Navigation 约 1.5 栏、Hybrid Locomotion 约 2 栏、与传统方法对比约 3 栏）→ Discussion（约 1.5 栏）→ Materials and Methods（约 5 栏）→ 补充材料约 6 页（含完整消融）。判断：Science Robotics 格式把"结果"放在"方法"前，消融和基线放补充；主文留给实机故事。

## 9. 作者承认的局限与未来工作
- "Another important requirement is fast perception with a wide field of view."（Discussion，p.11）；硬件可达 6.2 m/s，但因地图延迟只能在自主部署中用较低速度（p.11）。
- 语义信息（人行道识别等）几乎没用（p.11）；"reducing human labor in map creation"（p.11）。
- 补充：未做交替微调；去掉原始地形图改用原始传感流是未来方向（p.17）。

## 10. 审稿人可能想要什么（判断）
- 无公开评审（Science Robotics 不公开审稿记录；OpenReview 无此论文）。
- 判断：审稿人大概会追问 (1) ANYmal 对比数据不是同条件（p.6 作者自己写了"Note that we only compared the output mechanical power"）；(2) 实机统计缺少失败/成功次数的明确分母；(3) 大部分实验在特定平台（Swiss-Mile 轮足）上，通用性未验证；(4) 去掉 CPG 的收益只有定性对比（补充 Fig.S1）。

## 11. 写作上值得学的 2–4 点（判断）
1. 先陈述三个"现状如何、为何不够"的问题，再一次性回答（引言 p.1 的 "Firstly… Secondly… Lastly…" 结构）。
2. 用一句话点明唯一的技术核心："The primary technical contribution of this work lies in the development of our HLC."（p.3）——别人读完就知道哪部分是新的，其余是集成。
3. 失败写进正文：Fig.4B 专门画出三次干预，Fig.7D 专门画失败案例；这让"公里级部署"可信。
4. 把对设计选择的理由写成"Defining Hierarchy"小节（p.12），逐条说明为什么选显式子目标而不是端到端或隐子目标（"for practical reasons"）。

## 12. 核对清单（供协调者抽查，建议在 .raw.txt 中核）
1. 状态："This is the accepted version of Science Robotics Vol. 9, Issue 89, adi9641 (2024)"，p.1。
2. 8.3 km："Our robot covered a total distance of 8.3 km with minimal human intervention."，p.6。
3. 速度/COT："Our robot achieved an average speed of 1.68 m/s with a mechanical COT of 0.16."，p.6。
4. 重复次数："The experiments were repeated 10 times per method."，Fig.7 注，p.10。
5. 消融规模："This was done using 1,000 randomly generated terrains"，p.19；Table S1 中 Ours 5–10 m 为 0.897 (0.901)，端到端为 0.304 (0.318)，p.20。
6. 限制："Another important requirement is fast perception with a wide field of view."，p.11。
