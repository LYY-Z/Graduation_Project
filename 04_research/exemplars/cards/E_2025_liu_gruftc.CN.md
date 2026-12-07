# E｜2025｜Fault Joint Detection and Adaptive Fault-Tolerant Control of Legged Robots Under Joint Partial Failures
- 作者与单位：Kaige Liu*, Zhixiang Wang*, Bolin Li, Lijun Zhu（通讯）, Han Ding；华中科技大学人工智能与自动化学院 / 数字制造装备国家重点实验室（*同等贡献；§首页 p.1）。
- 出处与状态：**已正式发表**。IEEE Robotics and Automation Letters, Vol.10, No.10, Oct 2025, pp.10234–10241, DOI 10.1109/LRA.2025.3598620。核实处：(1) PDF 页眉与脚注 "Received 26 March 2025; accepted 4 August 2025. Date of publication 13 August 2025"（p.1）；(2) Crossref API 返回 container=IEEE Robotics and Automation Letters、卷10期10、页码 10234-10241、基金 NSFC 62173155/52188102。编辑 O. Stasse，副编辑 M. Benallegue（p.1）。
- 篇幅与格式：IEEE 双栏 RA-L letter，**共 8 页**（10234–10241）：正文到第 8 页上部结论，第 8 页下部与右栏为 20 条参考文献；无附录；有补充视频（DOI 同上）和开源数据集 https://github.com/zhongrenjiexing/GRUFD-FTC.git（p.1 脚注）。即用满了 "6 页 + 2 页超页"。
- 全文获取与本卡读法：本地 PDF（IEEE Xplore 下载版）全文精读；Eq.(3) 所在 p.4 和表 II–IV 所在 p.5–6 用页面图像核对了被 pdftotext 丢掉的希腊字母与表格。txt 存于 `C:/Users/RJ903/AppData/Local/Temp/claude/exemplars_1207/txt/E_2025_liu_gruftc.txt`。
- 为什么选它：类 d + 类 a。已发表的 RA-L、问题类（腿足关节部分失效、力矩乘系数）与我们最近，且带"模型基自适应律"；重点看它的形式化、**理论的有无**和 8 页怎么排。

## 1. 研究点（一句话 claim）
在 MPC+WBC 框架下，先用一个 GRU 检测器找出"哪些关节部分失效"并给出初始力矩保留率，再用一个基于关节位置/速度误差的自适应律连续估计保留率并补偿力矩。（摘要 p.1："a gait recurrent unit based fault detector is proposed ... Subsequently, a fault-tolerant controller based on joint states is proposed to accurately estimate the joint torque retention rates."）

## 2. 他们怎么陈述 gap、怎么引出动机
- 引言结构（p.1–2）：大背景（四足用于搜救）→ 现状（"Current research ... has primarily focused on agile movement [3], [4], with limited attention to fault tolerant control"，p.1）→ MPC-WBC 介绍 → 现有容错分两类（规划类/学习类，一段列 9 篇）→ gap → 4 条贡献。**没有独立的 Related Work 一节**，文献综述压缩成引言里一段。
- 关键原文（gap）：
  - "However, existing approaches predominantly address scenarios involving joint complete failures (e.g., "locked" or "uncontrollable" joints [13]), leaving joint partial failures largely unexplored."（§I, p.2）
  - "Traditional methods rely solely on joint states to determine whether a joint is functioning properly. However, such approaches may fail under these conditions."（§I, p.2；论据是"一个关节坏会使机身姿态突变，进而影响其他所有关节的状态"）
  - "prior research did not consider the simultaneous detection and compensation of multiple faults."（§I, p.2）
- gap 的证据类型：**文献论证 + 物理断言**。没有预实验或失败案例图；"部分失效源自电机过热/电磁饱和"（p.2）没有引文。
- 判断：差异化手法很清楚——挑出 [12] FT-Net（"enabling basic locomotion under reduced torque"）说"我们是主动补偿"，把 gap 钉在"部分失效 + 多关节 + 可用于 MPC-WBC（不重训）"三点上。

## 3. 问题形式化
- 框架：确定性连续时间**约束最优控制问题**（非 MDP）：min φ(x(T)) + ∫ l dt，s.t. 动力学 ẋ=f^c(x,u,t)、初值、等式/不等式约束（式1a–1f，§II-B, p.2）。
- 状态/变量：q=[p_B, θ_B, q_j]（广义位置），q_j∈R^12，接触力 λ_i，接触集合 C（§II-A, p.2）。
- **故障模型（式2，§II-C, p.2）**：τ_real = η τ_cmd，η = diag{η_1,…,η_j}，η_j∈[0,1]，"η = 1 corresponds to full torque output"。假设："we assume that the joint sensors still send the feedback of position and velocity precisely"（p.2）。即故障＝乘性力矩衰减，传感器完好，故障时刻未知。
- 目标（p.2）："the purpose of this paper is to accurately estimate the torque retention rate η, and compensate the output torque"。
- 故障进入动力学：式(4) M q̈ + n = Sᵀ η̂ τ_cmd + ΣJᵀλ，再拆成无驱动部分(5)和有驱动部分(6)（p.4）。

## 4. 方法结构与 3–6 个关键方程
- 框图 Fig.2（p.3）+ Algorithm 1（p.3）：训练阶段离线训 GRUFD；部署：GRUFD 50 Hz 输出 η̂ → 低通 → 阈值判故障 → 初始化 FTC → FTC 100 Hz 更新 η̂_j → 更新动力学 M(η̂) → 底层 500 Hz 出力矩。
- 式(3c)：**自适应更新律** η̂̇ = Γ ξ(q̃_j, q̃̇_j)，ξ := q̃_j + μ q̃̇_j，μ>0，Γ∈R^{12×12} 正定（p.4–5，经页面图像确认）。类型：积分型自适应估计器（梯度律形式）。白话：关节误差持续存在 → η̂ 持续被推动 → 直到误差消失。
- 式(3d)：η̂(0)=η̂_{j,0}，初值来自 GRUFD（p.4）。作用：把检测器和自适应律接起来，也是"为什么要两阶段"的实质——原文："under the MPC-WBC framework, both position and velocity errors are inevitable, even for normal joints. This temporal error characteristic causes oscillatory fluctuations in torque retention rate estimations across all joints."（§IV-A, p.4）
- GRUFD：输入 57 维，隐层 256，输出 12，MSE 损失（表 I, p.5；§III, p.3–4）。数据来自 Gazebo 里 legged_control 的专家控制器，仅仿真数据、无微调直接上实机。
- 式(4)–(7)：WBC 的 QP 中把 τ 前乘 η̂；"the estimated torque retention rate directly scales the commanded torques"（§IV-C, p.5）。
- 判断（关键）：(i) 式(3c) 没给符号约定、没给 η̂∈[0,1] 的投影/限幅、没给 Γ 的选取规则；实验里 μ=0.2, Γ_k=0.05（p.5）。(ii) 式(3a)–(3h) 是写成"自适应最优控制"的形式，但实际并不是联合求解，MPC 与 WBC 沿用现成框架（p.4）。(iii) 文中引用 [20]（Culbertson/Slotine/Schwager）只用来定义滑模面 S，**没有借用其稳定性证明**。

## 5. 理论
- **无。** 全文没有定理、命题、引理、Lyapunov 函数、收敛性或稳定性声明，也没有"证明在附录"之类的说法（逐页核过 p.1–8，无 "Theorem/Proposition/Lemma/Lyapunov/stability proof"）。0 栏。
- 替代：(a) **物理直觉段**，一句话："As these errors persist, the estimated torque retention rate gradually decreases until it converges to the actual torque retention rate."（§IV-A, p.4）——这是"收敛"的唯一表述，是断言，没有条件；(b) **实验验证**：表 II 报稳态误差 η_ess 与 MSE（p.5），图 3/5 看 η̂ 贴近 η（p.6–7）。
- 与题目"adaptive"的关系：标题与贡献 2 用 "Adaptive ... estimation"，但"自适应"完全是设计+实验，不是证明。
- 判断：**RA-L 的 6(+2) 页里，没有理论也能发**。它靠的是"问题新（部分失效+多关节）+ 完整系统（检测+估计+补偿）+ 开源数据集 + 仿真/人形/真机三层验证"。若我们要写 Lyapunov 型保证，它不是模板；它给的是"页面预算上完全不需要理论"的下限。

## 6. 实验设计
- 研究问题（§V, p.5，原文）："Can GRUFD accurately detect the location of faulty joints? Can FTC accurately estimate the torque retention rate? Are both GRUFD and FTC indispensable? How versatile is the proposed GRUFD-FTC control scheme?"（4 问）
- 基线：**仅两个消融式基线**——GRU-only、FTC-only（p.5）。**没有外部方法对比**（如 FT-Net 等 RL 方法）、也没有"无容错"基线放进表（"No Failure" 只作为视频空白对照，p.6）。公平性：同样控制器参数，同一 MPC-WBC。
- 消融：GRU-only = 去掉 FTC，回答"检测器单独够不够"（答：定位对、估值抖，η_ess 0.3007）；FTC-only = 去掉 GRUFD，回答"检测器是否必要"（答：误判多个关节，图 3a/4）。
- 指标：η_ess、η_MSE（表 II）；系统级 MAE(ω, v, ω̇, v̇)、最大高度误差、平均/最大姿态偏差（表 III 仿真；表 IV 实机，含功耗）。样本：仿真 4 个案例（单/双故障，速度 0–0.5 m/s，η=0.4–0.5，p.5）；人形仿真 4 个关节。
- 统计：**无均值±方差、无置信区间、无种子数**。表 III/IV 为单值，表里"所有指标 GRUFD-FTC 最优"。
- 数据点：表 II 单故障 η_ess：GRUFD-FTC 0.0420 / GRU 0.3007 / FTC 0.0579；双故障 0.0321 / 0.3172 / 0.1298（p.5 页面图像）。判断：对 FTC-only 的优势在单故障时不大（0.0420 vs 0.0579）。
- sim→real：Unitree A1 + Intel NUC，"A total of 48 real-world experiments were conducted, covering 4 control strategies (including a "No Failure" condition), 4 types of faults, and 3 locomotion speeds."（§V-B, p.6）。**故障制造：纯软件**——"we introduced simulated faults by scaling the desired motor torque by a predefined torque retention rate after a specific time t = 15 s"（p.6），"The controller operated without awareness of the fault occurrence time."（p.6）。即不动电机硬件，安全。
- 展示失败/局限：(a) 真机 GRU 检测不稳（Fig.5 说明老化与 IMU 漂移影响，p.7）；(b) 无故障注入时：原文 "the GRU-based detector failed to identify any faulty joints because the degradation was too subtle to fall below the detection threshold"（§V-B, p.8）。这是本文少有的直接写出的负面结果。
- 判断：表 IV 标题称 three strategies，正文 p.6 称 4 个策略；表 II 正文称 "four scenarios" 实为单/双故障两行——小的不一致，但没妨碍发表。

## 7. 图表
- **图 5 幅**：Fig.1 teaser（故障→识别→补偿三联图，p.2）；Fig.2 框架图（训练/部署两阶段，p.3）；Fig.3 人形机器人 η̂ 时间曲线四宫格（FTC-only/GRU-only/GRUFD/FTC 部分，p.6）；Fig.4 A1 真机两个基线在 4 种故障下的 η̂（p.7）；Fig.5 A1 真机 GRUFD-FTC 的 η̂（p.7）。
- **表 4 个**：表 I GRUFD 超参；表 II 估计精度；表 III 仿真系统级（四足+人形）；表 IV 真机系统级。外加 Algorithm 1 一个。
- 一句话：图 3–5 都要说"η̂ 追上 η，且只有故障关节被激活"。

## 8. 论文骨架与篇幅分配（粗估，页）
- 摘要+引言 p.1–2（约 1.4 页，含 teaser 与贡献列表）；II 背景与框架 p.2–3（约 1.0 页，含式 1–2、Fig.2、Algorithm 1）；III GRUFD p.3–4（约 0.5 页）；IV FTC p.4–5（约 0.9 页，式 3–7）；V 结果 p.5–8（约 3 页，其中图表占一多半）；VI 结论 p.8（约 0.2 页）；参考文献 p.8（20 条，约 0.7 页）。**理论 0；结果+图表约占 45%；方法（式 3–7）不到 1 页。**

## 9. 作者承认的局限与未来工作
- "when IMU drift causes the A1 robot to gradually deviate during in-place stepping, the FTC-only strategy can mitigate part of the drift, while our proposed method, due to the use of threshold-based detection, is less effective in this scenario--highlighting a current limitation of our approach."（§VI, p.8）。无"未来工作"句。
- 假设限制：传感器无故障（p.2）；故障形式仅乘性力矩衰减（式 2）。

## 10. 审稿人可能想要什么（判断）
- 无公开评审（RA-L 评审不公开；正文只写 "recommended for publication ... upon evaluation of the reviewers' comments"，p.1）。
- 我的判断：审稿人大概会问 (1) 为什么不与 RL 容错方法比；(2) 自适应律的稳定性/收敛条件；(3) 阈值 0.7 与低通参数的灵敏度；(4) 仅仿真数据训练的检测器泛化。论文以"局限性"段和真机负面结果部分回应了(4)，其余没回应——说明 RA-L 对此的门槛不高。

## 11. 写作上值得学的 2–4 点（判断，附原文例子）
1. **标题 = 问题 + 做法 + 对象**："Fault Joint Detection and Adaptive Fault-Tolerant Control of Legged Robots Under Joint Partial Failures"；摘要先区分"不只是锁死，还有部分失效"（p.1）。
2. **贡献列表四条，每条首句是名词短语+粗体能力**（"Real-time localization of multiple faulty joints."，p.2），第 3、4 条分别是数据集与真机，成为"工程贡献"的固定写法。
3. **先问 "是否还需要检测器" 再答**：§III 末尾自设疑问 "it is natural to ask whether a separate fault detector is still necessary"（p.4），把消融的动机写在方法里，省了 Related Work 的篇幅。
4. **用 Algorithm 1 + 一张框图承担 1/3 的方法说明**，式子很少；把"频率 50/100/500 Hz"写进算法行内，工程可信度高。
5. 慎学：结论段 3 句，把"局限"也写进结论，简短诚实（p.8）。

## 12. 核对清单（供协调者抽查）
1. 已发表信息："Received 26 March 2025; accepted 4 August 2025. Date of publication 13 August 2025"（p.1）。
2. 故障模型："τ_real = η τ_cmd ... η_j ∈ [0, 1]"，且 "we assume that the joint sensors still send the feedback of position and velocity precisely"（§II-C, p.2）。
3. 自适应律：式 (3c) η̂̇ = Γ ξ(q̃_j, q̃̇_j)，ξ := q̃_j + μ q̃̇_j（p.4）；实验参数 "μ = 0.2 and Γ_k = 0.05"（p.5）。
4. 收敛的唯一表述："the estimated torque retention rate gradually decreases until it converges to the actual torque retention rate"（§IV-A, p.4）；全文无定理/Lyapunov。
5. 真机：48 次实验 + 软件缩放力矩 "after a specific time t = 15 s"（p.6）；局限句 "the GRU-based detector failed to identify any faulty joints because the degradation was too subtle"（p.8）。
