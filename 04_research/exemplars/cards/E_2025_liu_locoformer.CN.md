# E｜2025｜LocoFormer: Generalist Locomotion via Long-context Adaptation
- 作者与单位：Min Liu, Deepak Pathak, Ananye Agarwal（arXiv 版署名 Skild AI，PDF p.1）。
- 出处与状态：**已正式发表**。CoRL 2025（9th Conference on Robot Learning, Seoul），PMLR vol.305, pp.532–546, 2025-10-07，**Oral**。核验处：(1) 本地 PDF p.1 脚注 "9th Conference on Robot Learning (CoRL 2025), Seoul, Korea."（arXiv:2509.23745v1，2025-09-28）；(2) PMLR 页面 proceedings.mlr.press/v305/liu25a.html（citation_firstpage=532, lastpage=546）；(3) OpenReview 记录（forum id VqmAvBkFhw）venue 字段 "CoRL 2025 Oral"。本地 PDF 是 arXiv v1，不是 PMLR 排版版（两者都是 15 页，PMLR 摘要措辞略有不同，如 "weight and motor failures"）。
- 篇幅与格式：正文 8 页（到 Conclusion）+ Limitations 1 页 + 参考文献 3 页（p.10–12，43 条）+ 附录 3 页（p.13–15）。单栏。附带 supplementary.pdf（5 页，附录的详细版，含域随机化范围表、奖励权重、训练规模）、video.mp4（本地 91 MB，未看）、项目页 generalist-locomotion.github.io。代码：作者官方未发布（只见到第三方 PyPI 包，未核其关系）。
- 全文获取与本卡读法：本地 `01_papers/locoformer/paper.pdf` 与 `supplementary.pdf`（未复制，只提取文本）。txt：`.../exemplars_1207/txt/E_2025_liu_locoformer.CN.txt`（layout）、`E_2025_liu_locoformer.raw.txt`（无 layout，引文建议在这里核）、`E_2025_liu_locoformer_supp.txt`。全文通读，Fig.1 的内容仅读了图注。
- 为什么选它：c 类（轮足学习）+ a 类（容错）交叉：含 Go2-W 的实机"锁轮子 / 锁腿"实验，且是 CoRL Oral，可学"一篇训练配方型论文怎样组织"。

## 1. 研究点（一句话 claim）
在程序化生成的大量腿式/轮腿机器人上做超大规模 RL + 极强域随机化，并把策略的上下文（memory）拉长几个数量级、跨越 episode 边界，得到一个能零样本控制未见机器人、并在测试时自适应形态变化（锁腿、锁轮、断腿）的通用策略。摘要："Second, in contrast to previous policies that are myopic with short context lengths, we extend context by orders of magnitude to span episode boundaries."（Abstract，p.1）

## 2. 他们怎么陈述 gap、怎么引出动机
- 引言结构：生物类比（动物出生后很快学会走、截肢后适应）→ 机器人现状（每个机体单独调）→ 为何现有方法不够（上下文太短）→ 假设（宽任务分布 + 强随机化 + 长上下文）→ 本文做法与结果（Go2/Go2-W/G1/H1）。
- 关键句："Although such policies adapt to some randomization, this is very narrow and myopic over a timescale of a few hundred milliseconds [11, 12, 5]."（§1，p.2）
- 第二个关键句："Unfortunately, existing approaches are unable to learn effective policies in this task space. These only maintain a few hundred milliseconds of environment interaction in context."（§1，p.2）
- 类比 LLM："A similar phenomenon is observed in LLMs where web-scale pretraining leads to the ability to adapt in-context to new tasks at test time [13]."（§1，p.2）
- gap 证据：**预实验图**——Fig.2（p.2）把域随机化范围加倍，比较"短上下文 vs 长上下文"随时间的奖励，用作开篇的动机图；其余是文献论证。
- 判断：gap 本质是"尺度问题"（上下文长度、任务多样性、算力），不是新理论缺口；写法上把它包装成"一个简单配方"，并先给出动机图再讲方法，这是它被选 Oral 的叙事基础。

## 3. 问题形式化
- MDP 族：M=(S,A,T,R,ρ0,γ,T)；"trial" = 单条轨迹；"episode" 含 k 个 trial，k~Uniform(1..K)；历史依赖策略 π_θ(a_t | s_{0:t}, a_{0:t-1})（§2.1，p.3）。
- 目标（式 1，p.4）：对机器人分布 ρ_M 和 trial 数 k 取期望，最大化跨 trial 累计折扣回报，折扣指数含 H_{i-1}（此前所有 trial 的累计长度）——即跨 trial 记忆。这是 RL² 式（Duan 等，引用 [15]）的元强化学习目标。
- 实际改写（p.4）：不直接采样 trial 数，而是采样"适应时间预算" u~Uniform(0,U)，在预算内允许任意多个 trial，再接一个最终评估 trial。
- 统一空间：观测/动作用"关节超集"对齐；动作为目标关节位置；奖励是速度跟踪 + 力矩/平滑/防损伤罚项（p.4，附录 A.3 列 13 项权重）。
- **没有显式故障模型**：锁腿、锁轮是实机现场用软件改 PD 设定值/增益实现的，训练里没有这类故障（p.7）。训练里只有宽范围域随机化：电机强度 [0.5,2.0]，负载 [0,10]，摩擦 [0.4,1.6]，延迟 {0,0.02}（supp 表 1，p.1）。

## 4. 方法结构与关键方程
- 两部分（p.3）：2.1 预训练目标（跨 trial 上下文 + 程序化机器人）；2.2 架构（Transformer-XL）。框图 Fig.3（p.3）画的是 TXL 的段缓存机制，不是整个系统流程。
- 式 (2)–(4)（p.5）：TXL 的段级递归。上一段隐状态 SG(h) 与当前段拼接作为 key/value，但不回传梯度。作用：把有效上下文放大到 O(N·L)；文中算例 6 层×段长 128 → 896 步 ≈ 18 s（50 Hz）（p.5）。
- KV-cache 推理加速（p.5）：部署时只保留最近 2L−1 步。
- 训练两阶段（p.4）：先短 trial、小 U 学适应行为，再拉长 trial 与适应时间准备上实机。
- 规模：128 GPU × 每卡 2048 并行环境，四类形态 GPU 比例 1:1:3:3（supp p.3）；总算力是专家策略的 500 倍，但覆盖 10 万个机器人，摊销每个机器人 0.005 天 vs 1 天（附录 C，p.13）。

## 5. 理论
无。没有定理或界。替代方式：生物/LLM 类比、RL² 引用、仿真中的表征聚类分析（Fig.4b）和对"适应时间预算"的扫描（Fig.4a）。分量：0；"为什么长上下文有效"完全靠实验说明。

## 6. 实验设计
- 仿真对比（§3.1，p.5–6）：10 个未见机器人（5 双足、3 四足、2 轮式含 Go2-W 与 TRON1-W），每个机器人 1,000 个随机化仿真环境，指标=朝随机目标的归一化位移，表内为 mean±std（Table 1，p.5）。
- 基线：GRU（同设置训练，测架构）、Conditioning（Transformer + 特权运动学输入，但上下文只有 64，测"知道形态 vs 记忆"）、Expert（在目标机器人上直接训练，作上界）。LocoFormer 分 zero-shot 与 few-shot（先给 5 s 适应窗口）。结果：平均 0.96 / 0.98，GRU 0.37，Conditioning 0.78，Expert 0.99（Table 1）。公平性：GRU 与 LocoFormer 同设置训练；种子数未核到；std 来自 1000 个环境而非多个训练种子。
- 消融：**没有传统消融**（没有"去掉 X"表）。替代为：(a) 适应时间预算扫描（Fig.4a，6 s 滚动，50K episode/设置）；(b) 表征随时间聚类（Fig.4b，4096 个零样本滚动）；(c) 附录 Fig.9：GPU 数与 TXL 层数 vs 性能。
- 实机（§3.2，p.6–8）：Unitree G1、H1、Go2、Go2-W（含只用后腿的双足模式）。**全部为定性演示，没有成功率或重复次数统计**。故障制造方式：锁膝=覆盖 PD 设定值；锁轮="we programmatically lock the wheels during execution by setting the gains to zero in software"（§3.2 C，p.7）；加载=加负载；高跷；剪断小腿（物理改造，p.8）。
- 失败案例：Fig.5B 与附录 Fig.8——第 1 次 trial 失败、第 3/4 次才成功，作为"跨 trial 适应"证据；这是展示式失败，不是统计失败。
- sim→real：无额外微调，纯零样本（p.6）。

## 7. 图表
- 图 9 张（主文 5 张 + 附录 4 张），表 1 张（主文 Table 1）+ supp 表 1 张（随机化范围）。
- Fig.1（p.1）：teaser，多种真实机器人与程序化机器人。Fig.2（p.2）：动机曲线，加倍随机化下"长上下文 vs 短上下文"。Fig.3（p.3）：TXL 段缓存示意。Table 1（p.5）：10 机器人 × 5 方法。Fig.4a/b（p.6）：适应预算曲线与表征聚类。Fig.5（p.7）：六种实机扰动的快照序列（A 锁膝、B 多 trial、C 锁轮/加载、D 高跷、E 锁一/二腿、F 剪腿）。附录 Fig.6–9：程序化机器人样例、10 个对比机器人、TRON1 跨 trial 适应、算力-性能权衡。

## 8. 论文骨架与篇幅分配
Abstract + Fig.1（约 0.7 页）→ 1 Introduction（约 1 页，含 Fig.2）→ 2 Method（约 2.3 页：2.1 预训练约 1.3 页，2.2 架构约 1 页）→ 3 Experiments（约 2.7 页：仿真 1.5 页，实机 1.2 页）→ 4 Related Work（约 0.7 页）→ 5 Conclusion（约 0.2 页）→ 6 Limitations（半页）→ 附录。判断：方法与实验相当，且**无理论、无消融**，靠"规模 + 多机体实机演示"撑 Oral。

## 9. 作者承认的局限与未来工作
- "Training LocoFormer is highly resource-intensive compared to a specialist policy."（§6，p.9）
- "LocoFormer relies on a procedurally generated task space which is hand-crafted."（§6，p.9）；未来用 LLM 或网络规模数据自动生成任务。
- 附录 A.4（supp p.3）：双足在崎岖地形上有明显的地面穿透，导致踝关节姿态不自然，"future versions" 改用平地。

## 10. 审稿人可能想要什么（判断）
- **公开评审：未找到。** OpenReview 论文页 https://openreview.net/forum?id=VqmAvBkFhw 需要浏览器验证（WebFetch 只看到 "Verifying your browser"）；OpenReview 搜索 API 能返回该投稿本身（Submission50，venue "CoRL 2025 Oral"，含 pdf 与 supplementary 附件），但在该投稿及另外两个 CoRL 2025 投稿（Submission1011、Submission60）下都查不到 Official_Review / Meta_Review / Decision 笔记；而 CoRL 2024 的投稿（如 Submission669）能查到公开评审。推断 CoRL 2025 未公开评审，但我没有登录权限，不能保证。
- 判断（审稿人最可能要的）：(1) 实机没有重复次数或成功率；(2) 缺"去掉长上下文/去掉跨 trial"的直接消融（GRU 基线同时改了架构与记忆，混淆了两个因素）；(3) 算力 500 倍，与专家策略对比的公平性（同等算力下的专家？）；(4) 锁轮/锁腿类故障没有训练分布内外的清晰界定；(5) 对长上下文为何有效缺理论。
- 论文本身的写作瑕疵（可作反面教材）：正文 p.6 引用 "Fig. 6c / 6d"，但对应图其实是 Fig.4a/4b（Fig.6 是机器人样例图）；"Fig 2" 的图注里 "Figure design from [1]"。

## 11. 写作上值得学的 2–4 点（判断）
1. 标题＝"名字: 能力 via 机制"（"Generalist Locomotion via Long-context Adaptation"），一眼知道做什么、靠什么。
2. 摘要用 "We find that two key choices enable adaptation. First,... Second,..." 把贡献收成两条，后文全程围绕这两条。
3. 动机图前置（Fig.2 放引言）：先让读者看到"短上下文在 OOD 下不再进步"，再讲方法。
4. 局限节只写两条且都是"资源/任务生成"，避开关键方法弱点；这也是它被批评"局限写得太轻"的风险点（判断）。

## 12. 核对清单（供协调者抽查，建议在 .raw.txt 中核）
1. 状态："9th Conference on Robot Learning (CoRL 2025), Seoul, Korea."，Abstract 页脚，p.1。
2. 上下文量级："we extend context by orders of magnitude to span episode boundaries"，Abstract，p.1。
3. 评估规模："We evaluate each method across 10 previously unseen robots spanning three categories in 1,000 simulation environments per robot"，Table 1 注，p.5。
4. 平均成绩：Table 1 Average 行 "0.96±0.19 0.98±0.13 0.37±0.41 0.78±0.37 0.99±0.07"（Ours zero-shot / few-shot / GRU / Conditioning / Expert），p.5。
5. 锁轮实机："we programmatically lock the wheels during execution by setting the gains to zero in software"，§3.2 C，p.7。
6. 局限："LocoFormer relies on a procedurally generated task space which is hand-crafted."，§6，p.9。
7. 算力："LocoFormer takes 500 times more compute for 100000 more robots"，附录 C，p.13。
