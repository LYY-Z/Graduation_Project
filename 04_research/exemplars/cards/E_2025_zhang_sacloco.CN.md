# E｜2025｜SAC-Loco: Safe and Adjustable Compliant Quadrupedal Locomotion
- 作者与单位：Aoqian Zhang、Chunzheng Wang、Shuzhi Sam Ge、Fan Shi、Cheng Xiang（新加坡国立大学 ECE）；Zixuan Zhuang（中山大学计算机学院）（首页作者行与脚注，p.1）。
- 出处与状态：**已正式发表（IROS 2026，DOI 10.1109/IROS61738.2026.11776849，pp. 14369–14376，Pittsburgh，2026-09-27 至 10-01）**。核对来源：仅 Crossref 记录（container-title "2026 IEEE/RSJ International Conference on Intelligent Robots and Systems (IROS)"，作者与标题一致）。**本地下载的 arXiv v2 PDF 本身和 arXiv 摘要页都没有写任何 venue（无 journal-ref/评论栏）**，所以 venue 只靠 Crossref 这一个来源；未在 IEEE Xplore 页面二次核对。arXiv：2509.23223，v1 2025-09-27，v2 2026-03-07。
- 说明：标题是 "Safe and Adjustable Compliant"，不是"不确定性"论文；它用**学习到的安全价值（safety critic，二分类"能否恢复"）**做策略切换，不含认知不确定性估计。适合与 GRAM 的"不确定性 α 混合"对比"硬切换"路线。
- 篇幅与格式：IEEE 双栏，arXiv v2 共 9 页（正文到 p.8，参考文献 p.8–9，20 条）；IROS 版页码范围 8 页。无附录；arXiv PDF 内未提补充视频/代码链接（全文无 video/code 字样）。
- 全文获取与本卡读法：arXiv v2 PDF（存为 `01_papers/exemplars/2025_zhang_sacloco.pdf`，8.7 MB），pdftotext 全文已读；Table I 另渲染页面图确认对勾。页码为 arXiv PDF 页码。
- 为什么选它：b 类（适应-鲁棒方法谱系中"多策略 + 学习式切换"一支）；也是 GRAM 相关工作里点名的"在任务策略与恢复策略之间切换以保证安全"这类方法的 2025 年实例；Go2 平台，与我们的硬件同款。

## 1. 研究点（一句话 claim）
训练一个"可调顺应度"的外力顺应策略（教师-学生，不需要力传感器）+ 一个基于"修正捕获点（CCP）"训练的恢复策略，再训练一个"安全评论家"实时判断当前状态是否还能被顺应策略救回，不能就切到恢复策略，从而在大外力下既顺应又不摔。

## 2. 他们怎么陈述 gap、怎么引出动机
- 引言结构（约 1 页）：第 1 段生物类比（动物对外力既能"顺"也能"抗"）→ 第 2 段 RL 控制器强但多关注严格跟踪，忽略大/持续外力 → 现有方法"行为多样性有限" → 本文方案 + 4 条贡献。
- 关键原文：
  - "However, these methods often produce limited behavioral diversity, leading to failures when facing large or prolonged disturbances." (§I, p.1)
  - "A learned safety critic that evaluates the robot's recoverability, ensuring smooth compliance under safe interactions and timely recovery when destabilized by large disturbances." (§I 贡献列表, p.1)
- gap 的证据类型：**文献论证 + 能力对比表**。Table I（p.2）以四列（ES 不需额外传感器、VC 速度顺应、AC 统一策略内可调顺应、LT 大冲击容忍）比较 Kang、Hartmann、Zhou（HAC-Loco）、Xu（FACET）与本方法：只有最后一行 SAC-Loco 四项全打勾。无预实验、无失败案例图。
- 判断：对比表是"自己定义列、自己全勾"的写法，说服力靠后面的仿真（Table IV，p.6）补；列的选择有明显利己倾向。相关工作里对竞争对手逐条写局限（如 FACET "its success rate decreases when external forces exceed 500N"，p.2）并说明"Concurrently with our work"，写法诚实。

## 3. 问题形式化
- 没有写成 MDP/POMDP/约束 MDP 元组，直接写控制目标。命令 c=[v_x', v_y', ω_z', k]（线速度、角速度、顺应度参数 k），外力 F=[F_x,F_y,F_z]；"failure"定义："In this work, a failure is defined as the quadruped robot's base making contact with the ground or the robot falling over." (§III-A, p.2)。
- 观测：式(1) s_t=[g_t, ω_t, q_t, q̇_t, a_{t-1}, c_t]（投影重力、角速度、12 关节位置和速度、上一动作、命令；纯本体感知）；动作 a_t ∈ R^12 目标关节位置，PD 控制。
- 顺应机制（式(2)(3)）：期望速度 v* = clip(v' + k·F, ±v_max)——外力越大、k 越大，机器人越"顺着走"。策略训练时用特权观测 o_t（式(4)：高度、姿态、速度、外力、外力矩）。
- 扰动模型：外力 F_xy∈[-700,700] N、F_z∈[-50,50] N、力矩、冲击时长 T_F∈[0.5,3] s，一回合内施加 4 次；另有质量、摩擦、Kp/Kd、传感器噪声的随机化（Table III，p.5）。**扰动是外力，不是执行器故障。**

## 4. 方法结构与关键方程
- 框图 Fig. 2（p.3）：compliant 教师→学生；失败轨迹收进 D_unsafe；safe 教师（以 D_unsafe 初始化 + 大外力）→学生；safety critic V_safe 部署时选策略。
- 关键方程：
  1. 式(2)(3) 速度调制器：把外力折算为期望速度偏移（奖励型"设定点"，不是显式阻抗控制）。
  2. 式(6)(7) 蒸馏损失 L=‖π_T(o_t)−π_S(ô_t)‖²，L_total=L_distill+L_PPO（PPO 蒸馏），学生用长度 20 的观测历史（式(5)）；另加两个"动作相似/方向相似"奖励（式(8)）。
  3. 式(9)–(12) 恢复策略目标：支撑多边形质心 SPC 与"修正捕获点 CCP"偏移 Δx,Δy=(z/g)·v ± F·z/(mg)，以及偏航偏移 θ（把侧向力转成纵向力，p.4）。**这是基于线性倒立摆的模型启发式，不是定理。**
  4. Alg. 1 安全评论家训练（p.4）：收集顺应策略的失败回放前 150 步 → D_unsafe → 用 D_unsafe 状态初始化并执行恢复策略 → 恢复成功/失败当标签 y → 用 BCE 损失训练 V_safe（两层 GRU，隐层 256，p.5）。
  5. **切换规则**：V_safe∈[0,1] 低于阈值就启用 safe（阈值取 0.9，p.5；符号在 txt 中丢失）。
- 创新点原文："Unlike prior policy switching approaches (e.g. [4], [17]), which rely on fixed policy switching rules or only condition on a single policy, our proposed critic leverages information from both policies during training and serves as a policy switching mechanism with more robustness guarantee." (§III-D, p.4)
- 判断：这里的 "robustness guarantee" 没有理论支撑，只是"用恢复策略的实际成败做标签"的经验保证；这是写作上的措辞放大。

## 5. 理论
- **无**定理/命题/界。只有 CCP 的解析公式（式(9)–(12)）作为奖励设计的依据，来自引用 [7][16]；"安全"一词的证据完全来自仿真和实机成功率。
- 判断：作为 IROS 论文可接受；但"safety critic ... with more robustness guarantee"这类说法容易被审稿人质疑。

## 6. 实验设计
- 研究问题（p.5，原文列出 Q1–Q4）："Specifically, we answer the following questions: Q1 Does our switched-policy method achieve both adjustable compliance locomotion and safety under a wide range of external force disturbances? Q2 How does the tunable parameter ..." (§IV, p.5)，Q3 教师-学生是否必要，Q4 与基线比较。小节 B–E 与问题大致对应。
- 基线：HAC-Loco [12]、FACET [13]。公平性："We re-implemented both baselines using the same disturbance settings as our method." (§IV-A, p.5)；基线的顺应度分别取各自最高/最低设定。
- 消融（Table V，p.7）：(1) w/o teacher（直接用学生观测训练）；(2) safe w/o o_unsafe（恢复策略不用失败状态初始化）；(3) safe w/o CCP（不用两阶段和 CCP 启发式，直接用惩罚）；(4) w/o V_safe（换成规则状态机"角速度>1 rad/s 就切"）。结果："Using rule based policy switching also results in more failure, highlighting the effectivess of the safety critic." (§IV-E, p.7)
- 阈值敏感性（Fig. 5，p.6）：阈值从 0 到 0.9 扫描，每个值 40,000 个评估回合。
- 指标：有效顺应范围 C（式(13)）、无外力时段的速度跟踪误差 e_v（式(14)）、成功率 SR、平均电机功率（式(15)）。
- 种子与统计：全文**无 seed 字样**，未写训练种子数；Table IV/V 为 mean ± std（标题注明 "MEAN ± STD DEV"），但是跨评估回合还是跨种子未说明（未核到）。评估量大：每个 k 值 40,000 回合；安全测试 2304 种扰动配置 × 每种 30 回合（"resulting in a total of 2304 disturbance configurations. Each configuration is evaluated with 30 episodes with randomized commands in Table III."，p.6）。
- 结果要点（Table IV，p.6，300–400 N 以上区间）：500–600 N 时 SAC-Loco 成功率 84.11%，HAC-Loco 18.22%，FACET 35.93%（行对齐见 layout txt）。
- sim→real：Isaac Gym 训练（4096 环境，PPO），Go2 + Jetson Orin NX，50 Hz（p.7）。实机三个测试：(1) 另一台机器人/坐着人的办公椅（约 70 kg）拖拽，改 k 看速度；(2) "dragging the robot using a rope connected to a digital force gauge"，每个基线收集 5 次失败："We collect 5 failures for each baseline."（p.8）——HAC-Loco 平均峰值力 120.4 N 时失败，FACET 193.8 N，SAC-Loco 此实验 0 次失败（"In contrast, SAC-Loco has 0 failures in this experiment."，p.8）；(3) 最大速度 2.5 m/s 下测能抵抗的最大拉力 10.54 kg（前）/ 10.45 kg（后），对比 FACET 报告的 7.5 / 10 kg（引用数字，不是重测，p.8）。
- 判断：实机用"人拉绳子、力计读峰值"制造扰动，安全且可量化，值得学；但"基线收集 5 次失败 vs 本方法 0 次失败"的实验设计让本方法的试验次数未写明。
- 失败案例：只展示成功的切换快照（Fig. 7，p.7）；没有展示本方法自己的失败。

## 7. 图表
- Fig. 1（p.1）：teaser（跟随领队机器人、拖人、被拉后跳跃恢复）；Fig. 2（p.3）：方法总览；Fig. 3（p.5）：有效顺应 C 随 k 单调上升 + 与基线的范围对比；Fig. 4（p.6）：成功率极坐标热图（力方向 × 大小）和（力大小 × 冲击时长）；Fig. 5（p.6）：阈值敏感性；Fig. 6（p.7）：教师 vs 学生速度曲线；Fig. 7（p.7）：两个被拖拽后切换/回切的快照序列；Fig. 8（p.8）：拉办公椅快照。
- Table I 能力对比（p.2）；Table II 奖励函数（p.4）；Table III 域随机化参数（p.5）；Table IV 仿真分力区间结果（p.6）；Table V 消融（p.7）；Alg. 1（p.4）。
- 总数：图 8，表 5，算法 1。

## 8. 论文骨架与篇幅分配（双栏，粗估）
- I 引言 ~0.9 页（含 Fig.1）；II 相关工作 ~0.6 页 + Table I；III 方法 ~2.2 页（A 形式化 0.3、B 顺应 0.6、C 恢复 0.6、D 安全评论家 0.5、E 训练细节 0.2，含奖励表与 Alg.1）；IV 仿真实验 ~2.6 页（指标 + 5 小节）；V 实机 ~0.7 页；VI 结论 ~0.15 页；参考文献 ~0.9 页。IROS 8 页上限内。
- 判断：方法 + 仿真各占 2 页以上，实机只有 0.7 页；Q1–Q4 的组织让仿真部分结构清晰。

## 9. 作者承认的局限与未来工作
- "This work opens avenues for future research including adaptive adjustment of compliance level in response to varying environments and integration of the safety mechanism into highly dynamic quadruped maneuvers." (§VI, p.8)
- 没有单独的局限段落；只有这一句未来工作。判断：局限（只测外力扰动、阈值需调、安全评论家依赖 D_unsafe 覆盖面）未自述。

## 10. 审稿人可能想要什么（判断）
- 无公开评审（IROS 不公开）。
- 判断：(1) 种子数与方差来源；(2) 与更多切换式方法（如 Recovery RL、规则状态机之外的基线）对比；(3) "robustness guarantee"的依据；(4) 实机试验次数偏少，基线次数不对等；(5) 评论家只在顺应策略的失败分布上训练，对未见扰动类型是否仍可靠（没有不确定性估计，正好是 GRAM 的角度）。

## 11. 写作上值得学的 2–4 点（判断）
1. **用能力矩阵写 gap**（Table I，四个字母缩写列），一眼看出自己与四篇近作的差别，并配一段逐篇的局限说明。
2. **把方法拆成三个编号模块并在 §III 开头一句话总览**（"composed of three learned modules ... (Section III-B) ... (Section III-C) ... (Section III-D)"），读者能对应图、章节和消融。
3. **研究问题 Q1–Q4 放在实验开头，随后章节按序回答**，消融（Table V）每一行对应一个模块，易核对。
4. **实机扰动用力计量化**（"digital force gauge ... records the peak force"），把"摔倒"变成可比较的力数值。

## 12. 核对清单（供协调者抽查）
1. 摘要："Finally, we introduce a learned safety critic that monitors the robot's safety in real time and coordinates between compliant locomotion and recovery behaviors." (p.1)
2. failure 定义："In this work, a failure is defined as the quadruped robot's base making contact with the ground or the robot falling over." (§III-A, p.2)
3. 切换创新点："Unlike prior policy switching approaches (e.g. [4], [17]), which rely on fixed policy switching rules or only condition on a single policy, our proposed critic leverages information from both policies during training ..." (§III-D, p.4)
4. 安全测试规模："resulting in a total of 2304 disturbance configurations. Each configuration is evaluated with 30 episodes" (§IV-B, p.6)
5. 实机失败对比："We collect 5 failures for each baseline." 与 "In contrast, SAC-Loco has 0 failures in this experiment." (§V, p.8)
