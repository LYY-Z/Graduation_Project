# E｜2026｜Mixture-of-Experts RL for Fault-Tolerant Legged Locomotion
- 作者与单位：Giulio Turrisi¹, Ozan Pali¹, Luca Oneto², Claudio Semini¹；¹ 意大利技术研究院 IIT（Dynamic Legged Systems Lab），² 热那亚大学 DIBRIS（p.1）。
- 出处与状态：**预印本**。arXiv 2606.25965v2 [cs.RO]，v1 2026-06-24，v2 2026-06-30（PDF 页边戳 p.1；arXiv abs 页核对）。arXiv 页 Comments / Journal-ref 均为空；PDF 无 "accepted to" 或会议页脚；网页检索（仅用标题与作者名）未找到会议/期刊信息。→ 记 "预印本（版式为 IEEE 双栏会议/Letter 样式，投稿去向未能核实）"。
- 篇幅与格式：IEEE 双栏，**共 7 页**：正文约 6 页（结论与局限段跨 p.6–7），参考文献 22 条在 p.7；无附录；有补充视频（"The reader is referred to the supplementary video"，p.6）与代码仓库 https://github.com/iit-DLSLab/fault-locomotion-isaaclab（摘要 p.1）。
- 全文获取与本卡读法：本地 PDF 全文精读（只有 7 页）；txt 存于 `C:/Users/RJ903/AppData/Local/Temp/claude/exemplars_1207/txt/E_2026_moeft.txt`。图 4、5（小提琴图/柱状图）为图片，数值不可读，只读了图注与正文。
- 为什么选它：类 a（最近的容错足式工作）。它代表"一个很薄的学习类容错论文长什么样"，可对照 RA-L 的 Liu 一文看"最低量"。

## 1. 研究点（一句话 claim）
用"故障检测网络的输出"直接 one-hot 选择一个专家子策略（不学路由），比同规模单体 PPO 策略在腿部故障下得分更高，并且在缩小网络容量时退化更少。（摘要 p.1："explicit fault-conditioned modular policies consistently outperform monolithic policies of comparable size"。）

## 2. 他们怎么陈述 gap、怎么引出动机
- 引言结构（p.1–2）：大背景（行星探索，"Legged robots are increasingly being considered for planetary exploration"，p.1）→ RL 强但"monolithic"→ MoE 常见做法 → 需要学路由（额外开销）→ 但故障往往已可诊断 → 本文。
- 关键原文：
  - "most existing methods rely on monolithic neural policies that must simultaneously encode terrain perception, locomotion control, and fault adaptation within a single network [11]."（§I, p.1）
  - "In many robotic systems, however, actuator faults can already be identified through onboard health-monitoring systems, diagnostic modules, or past state signals. This information provides an opportunity to directly exploit fault knowledge in the design of the control architecture."（§I, p.1）
- gap 证据：**只是断言 + 对 MoE 文献 [13][14] 的类比**。没有预实验显示"单体策略在多故障下表现差"，没有失败案例图；"representational interference"（§II-A, p.3）纯属直觉。
- 判断：动机其实有两条混在一起——"性能更好"与"算力更省"（以行星探索为情景）；摘要最后强调后者，但实验里只做了"缩小演员网络"，没有测推理时间。

## 3. 问题形式化
- **没有正式的 MDP/POMDP 定义**，只有观测与奖励表。观测 o = (o_prop, o_terrain, v_des, ω_des)，o_prop = (v, ω, g̃, q, q̇) 并堆叠 H 步历史（式1–2，§II-A, p.3）；critic 额外用特权信息（PD 增益、接触状态、摆动/支撑计时，p.3）。
- 故障变量：腿级的离散模式 k（No Fail / LF / LH / LH+RH，p.5），用故障腿数 n_f 开关奖励项（表 I, p.4–5）。"A leg l_i is considered failed whenever at least one of its actuated joints experiences a fault."（§III, p.5）。
- **没有给出故障的物理模型方程**（没有 τ=ητ_cmd，也没有"锁死/断电"的定义）。仿真里"故障"如何实施（力矩置零？位置锁死？）正文未写；实机是"deactivated"（p.6）。这是一个明显的信息缺口。

## 4. 方法结构与关键方程
- 框图 Fig.2（p.2）：状态估计网 + 故障检测网（二者吃同样的堆叠本体感觉）→ 策略网（共享编码器 + 按故障选专家）→ 关节动作。
- 式(3) o_lat = z(o)：共享编码器，得到潜变量（p.3）。
- 式(4)–(5)：标准 MoE 的 softmax 门控 a=Σ ĝ_i e_i(o_lat)；本文改成 one-hot（"the corresponding expert can be directly activated through a simpler one-hot selection mechanism"，§II-A, p.3）。
- 式(6)–(7)：推理代价 C_active = C_enc + C_k vs 稠密 MoE C_dense = C_enc + ΣC_k（p.3）。类型：代价论证，不是实验量。
- 式(8)–(9)：速度估计器，MSE 损失，仿真真值监督（p.4）。借自 Ji et al. 的 concurrent training [19]。
- 式(10)–(11)：故障检测网 f_fault，交叉熵损失，"Following the approach of RMA [20]"（§II-C, p.4）。关键假设写得很明白："A key assumption of the proposed framework is the availability of information about the current actuator failure condition."（§II-C, p.4）
- 表 I：约 23 项奖励，每项标注在哪些故障档位启用（p.4–5）。这是实际的"故障适应"所在：按 n_f 开关高度/姿态/接触奖励。判断：这部分手工设计其实比"MoE"更决定行为，但论文把功劳全归专家结构，**没有消融**去检验。

## 5. 理论
- **无**。没有定理/界/稳定性论证。唯一的"分析"是推理代价式(6)(7)（参数随 K 线性增长、激活代价不变）。替代：实验曲线 + 直觉。0 栏。

## 6. 实验设计
- 研究问题（§III, p.5，原文）：比较两方面——"1) locomotion performance, measured through the cumulative episodic reward; 2) learning performance degradation, analyzed by studying how network size affects the quality of the final policy."
- 基线：**仅一个**：单体 PPO（同样观测/奖励），三档大小 Large/Medium/Small = 隐层 [128×3]/[64×3]/[32×3]；critic 不变（p.6）。没有 RMA、没有其他容错方法、没有"无专家、只给故障向量"的消融（这个消融恰恰能回答 "专家结构 vs. 故障信息" 谁起作用）。
- 指标：累计 episode 回报（小提琴图 Fig.4，8,192 机器人，p.6）。**不是任务指标**（速度跟踪误差、存活率等都没有）。种子数未写；统计只有分布图，无检验。
- 判断：回报是"各自训练的奖励"，MoE 与单体用同一奖励，可比；但一个专家只见到其故障档位的数据，回报分布的差异也可能来自样本分配。作者自己也提到样本问题（§IV, p.7）。
- sim→real：仿真 IsaacLab + Go2；**实机仅一次定性演示**（p.6，Fig.1）：先在岩石地形走（No Fail）→ "both hind legs were deactivated" 后用前腿在平地走回起点 → 恢复 → 再造成左后腿故障做三足走。故障如何"deactivate"：原文只写这一个词，没写是软件置零还是别的。无试验次数、无成功率。
- 失败案例：无（局限里写的是训练样本效率，不是实机失败）。
- 小不一致：Fig.3 图注写 "No Fail, LF Fail, RH Fail, and LH+RH Fail"（p.5），正文与 Fig.4 写 "LH Fail"；Fig.4 图注 8,192 机器人而 §IV 写 ">16,384 parallel simulation environments"（p.5/p.7）。

## 7. 图表
- 图 5 幅：Fig.1 teaser（Go2 在乱石地形，三种故障状态叠加红色，p.1）；Fig.2 方框图（p.2）；Fig.3 四种故障模式示意（含高程图红点，p.5）；Fig.4 小提琴图：MoE vs 单体，四个故障档的回报分布（p.6）；Fig.5 三档网络容量下 MoE vs 单体的对比（p.6）。
- 表 1 个：表 I 奖励项与启用档位（p.4–5）。
- 一句话：Fig.4 "MoE 一直更好、故障越重差距越大"；Fig.5 "Small 的 MoE ≈ Large 的单体"。

## 8. 论文骨架与篇幅分配（粗估，栏）
- 摘要+引言+贡献 p.1–2（约 3 栏，含 Fig.1 大图）；II 方法 p.2–4（约 4 栏：MoE 1.5、状态估计 0.8、故障检测 0.8，另 Fig.2）；表 I 奖励表约 1 栏；III 结果 p.4–7（约 3.5 栏，其中仿真 1.5、实机 0.7）；IV 结论与局限 p.6–7（约 1 栏）；参考文献约 2 栏。理论 0。

## 9. 作者承认的局限与未来工作
- "Since the expert networks do not share all parameters, the resulting policy-gradient estimates are noisier than those of a monolithic baseline."（§IV, p.7）；"the sample efficiency of the proposed approach is expected to decrease as the number of experts increases. Consequently, scaling the architecture to a larger number of fault conditions may require either additional simulation environments or more sophisticated parameter-sharing strategies among experts."（§IV, p.7）
- 隐含局限（作者未写）：依赖检测器无误（"A key assumption"，p.4）；没有检测错误或延迟的实验；只有离散模式，不覆盖连续严重度。

## 10. 审稿人可能想要什么（判断）
- 无公开评审（OpenReview 检索未发现，且尚未确定投稿去向）。
- 我的判断：会问 (1) 与"单体策略 + 故障向量输入"的对比（核心消融缺失）；(2) 检测器出错时 MoE 的退化（硬路由比软路由更脆）；(3) 实机多次试验与指标；(4) 推理耗时实测；(5) 新颖性——"MoE + 条件"在 [13][14] 已有。该文更像 workshop/短文水平，**可作"最低量"参照，不作质量标杆**。

## 11. 写作上值得学的 2–4 点（判断，附原文例子）
1. 摘要三句：问题（"monolithic policies can struggle..."）→ 做法（"explicitly leverages fault-diagnosis information to activate specialized control experts"）→ 结果+场景（"competitive performance even under significantly reduced network capacity"），并附代码地址（p.1）。
2. 引言里用一个 "Outline" 小节交代结构（p.2），7 页论文这样做略显多余，但对结构清楚。
3. 对"我们为什么不用稀疏 MoE"主动做了对比段（"modern sparse-routing MoE architectures [17] can achieve a computational complexity similar..."，p.3），堵住显而易见的质疑——值得学。
4. 反例：把关键假设放在 §II-C 中间（p.4）、把故障物理模型完全省略，会让审稿人无法判断结论的适用范围。

## 12. 核对清单（供协调者抽查）
1. 状态：arXiv:2606.25965v2 [cs.RO] 30 Jun 2026（p.1 页边）；arXiv 页无 Journal-ref。
2. 核心设计："Instead of relying on learned routing, we explicitly associate specialized control experts with different fault conditions"（§I, p.1–2）。
3. 关键假设："A key assumption of the proposed framework is the availability of information about the current actuator failure condition."（§II-C, p.4）
4. 实机仅定性："both hind legs were deactivated"（§III-B, p.6）；无试验次数。
5. 局限："the resulting policy-gradient estimates are noisier than those of a monolithic baseline."（§IV, p.7）
