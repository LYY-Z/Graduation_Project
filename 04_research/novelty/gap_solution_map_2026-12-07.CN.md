# 候选 gap 的"解法地图"：已知方法用上之后还剩多少（2026-12-07 凌晨）

对象：[candidate_gaps](../../05_experiments/capability_map/candidate_gaps.CN.md) 的 #1–#5，加学生今晚手测的两条新线索（#6 边走边转笨拙、#7 零指令站姿漂移）。手测印象 (2)"外扰抗得好"(3)"关电机表现差且不单调"分别并入 #2、#4。
做法：7 个 Sonnet 代理各查一个 gap（跨领域找方法族、读 3–6 篇全文）；主编者把每份草稿里的全部英文引文对照代理保存的 pdftotext 文本逐条核对（7 份共约 190 条，未通过的只有检索式、题录和一处卡片转引），并对每份草稿抽查 ≥ 5 条引文的页码和 3 个关键数字（SAC-Loco 90.77/68.38、共形开关表 I、Go2-W 0.76 偏航力矩、轮距 0.55 m、robot_lab 配置行号），全部属实。
**数据边界不变**：我们的数字全部是 K1 / M0 **种子 1**；方法文献的结论标了读法（已读全文 / 已读相关章节 / 已读摘要 / 仅题录）。"判断"是主编者的推断。**本文不提完整方法**，每个 gap 最多一句"想法方向"，标明是想法。

## 摘要（≤ 50 行）

排序标准沿用 S1–S5（可行、复用、实机可证、查新风险、论文分量），这里只回答它们背后的一个问题："**已知方法都用上之后，还剩多大的空间**"。

| # | 候选 | 剩余空间 | 为什么（一句） | 最便宜的决定性实验 | 审稿人主要反对 | 想法方向（**想法**） |
|---|---|---|---|---|---|---|
| 4 | 电机失效 + 轮腿冗余 | **中** | 学习型轮腿容错仍未见（Gravina 列为未来工作，LocoFormer 只有 Go2-W 锁腿 / 锁轮的定性演示）；"按故障组合"报告的学习型工作也未见；但方法层（掩码 + 历史估计 + 课程）已被占 | **0 GPU**：用现有 npz 的逐只 `fmask`，比较"存活 ~ 坏的个数"与"存活 ~ 类型 + 位置 + 同腿"两种模型；在 M2/M4 上重复，分"没练到"与"做不到" | "练过故障就行（M2 0.97）"；"LocoFormer / Gravina 已做" | 用能力地图给 1–2 个电机的 136 种组合标存活，再用静态余量解释哪些"物理上就差"，剩下的当故障课程 |
| 1 | GRAM 门控该退不退 | **中偏小** | "按回报 / 价值 / 共形分位数切换"足式与其他领域已有；空位只剩"同一策略的自适应隐变量 vs 自身 z=0、秒级、信号不靠隐变量方差"；而且"完美门控上限"0.656 比"永远 z=0"0.648 只高 0.008，**与纯噪声能造出的量同级**（[方法笔记 §2](../method_notes_gap_finding.CN.md)） | **0 GPU**：npz 里比较 α、窗口跟踪误差、倾角对"会不会摔"的 AUROC（Z>G 与 G>Z 两组方向要一致）；再做强制 α 扫描（需批准） | "永远用 z=0 就够"；"按后果切换前人已做" | 只在"自适应改变了多少行为"（两分支动作差）大**且**一步预测残差在变坏时把 α 压向 0，残差阈值用在线共形分位数 |
| 3 | 组合扰动超加性 | **中（有条件）** | 训练（ADR、DMCM）与测试（自适应压力测试、覆盖数组）方法在别处成熟，足式无析因 + 机理区分；但"超加性"取决于零模型：6 格都低于与相关性无关的下界 max(0, S_A+S_B−1)，换成"余量可加"零模型后 12 kg / 6 kg / 侧向冲击三格可能只是尺度假象，**只有"摩擦 0.1"站得住** | 评测级：A、B、A+B 三格在力矩上限 ×1.0 与 ×2.0 下各测并记饱和占比（需批准）；0 GPU 部分：种子 2/3 到后按三种零模型 + 下界重算 | "组合更难是常识，LIBERO-Plus 已有方法" | 把交互拆成"物理余量用尽"与"没练到"，只让采样器去采"物理可行但策略失败"的组合边界 |
| 5 | 执行器整体变弱 | **中** | 最直接的答案是"扩大强度随机化"，但 GRAM 的对抗者只施加外力，**z=0 从没在电机变弱下练过**（GRAM p.4、表 II p.5，已读全文），所以退回点方向不对这一半没被任何文献检验；逐关节变弱（SG-CPG、Adapt、Liu）和热 / 电池预防性文献都不是全身统一变弱 + 部署时响应 | 评测级：强度 0.4 / 力矩上限 0.35 / Kp 0.5 下把指令统一乘 c ∈ {1, 0.75, 0.5, 0.25}（需批准）；0 GPU：npz 力矩饱和占比 | "把随机化范围放宽就好" | 训练指令范围随能力 s 缩小，学生从历史推断 ŝ，部署时自动降需求 |
| 2 | 持续侧向力 / 冲击 | **中→小** | 通用抗推方法足式已占满；Go2-W 上腿主动防倾已有实机（只用于自身转弯）；主编者按 URDF 粗算的**静态侧翻力约 68–75 N**（见 §2.2），我们的 60 N 已接近，所以大半可能是平台几何极限 | **0 GPU**：资产几何算侧翻力 / 绊倒摩擦（已粗算）+ npz 摔倒前左右轮垂向力；评测级：侧向冲击下扫轮地摩擦（预测：摩擦低反而活得多） | "侧向比前向弱是几何事实"；"同平台 LocoWM 结果相反" | 只有确认"策略没用好几何"后才值得：给 z=0 一个"降质心、向上风侧偏"的几何先验 |
| 6 | 边走边转笨拙（新线索） | **中偏小** | 没有论文在轮足上比较"前进 + 转弯组合 vs 单轴"跟踪；但同平台社区策略只练 ±0.5 rad/s、Go2-W 低层 RL 只交付 0.76 的偏航力矩、指令课程文献早说"边跑边转更难"——**大部分像训练配置 + 物理** | 评测级：固定 (vx, wz) 网格、关朝向控制，比较 GRAM 自然 / α=1 / α=0、M0、教师的交互项 err(vx,wz)−err(vx,0)−err(0,wz)；0 GPU：读训练配置统计 \|wz\| 分布 | "训练配置问题" | 只有若 α=1 能补回（门控把转向当扰动）才值得：门控里加"指令感知"项 |
| 7 | 零指令站姿漂移（新线索） | **腿：小（工程）；轮蠕动 + 隐变量：窄的真问题** | GRAM 训练没有站立环境、没有站立 / 关节偏离奖励，加上即可（社区常规）；但 robot_lab 的站立项**只作用于腿、轮速惩罚权重为 0**（主编者核过源码），轮子蠕动无带数字的文献；"历史编码器在没有激励时的隐变量行为"无人分析 | 评测级：零指令 60 s，记关节偏离、机身漂移、轮速、z/α 轨迹；对照 α=0 / α=1 / z=0、轮速强制 0、robot_lab 基线 | "缺站立奖励，加上就好" | 若固定 z 后漂移消失：静止检测时冻结 z（或退回 z=0），把"加奖励"与"改估计器"两条分开量 |

（课题范围是"自适应 / 鲁棒 / 失败恢复"，并未定为故障容错；下表排序对故障轴与非故障轴用同一套标准，#4 排第一只是因为剩余空间与证据形式，不代表预设方向。）

**推荐排序（判断）**：**#4 > #1 ≈ #3 > #5 > #2 > #6 > #7**。#4 第一的理由：剩余空间中等、有别人没有的数据形式（3 种子因果对照 + 16 电机地图）、决定性实验 0 GPU；#1 降到与 #3 并列：方法空位窄、上限在噪声量级，更稳的写法是"诊断"；#3 可以作为 #4 的"故障 + X"一章；#5 有一个干净的机理论点但"放宽随机化"是强反驳；#2、#6、#7 更像平台极限或训练配置，建议作为 GRAM 局限说明与工程修复，不作主线。

**明天的数据会怎样改变排序（事先写定）**：
1. **种子 2/3 → #1**：先算"部署 − z=0"的种子间标准差 s。若 s > 0.03，或按预设规则（≥ 2/3 种子在 ≥ 3 类非地形扰动上 z=0 ≥ 部署 + 0.05）不通过，#1 降到 #5 之后；若交叉拟合后的门控上限（种子 1 选模式、种子 2/3 打分）不高于"永远 z=0"，#1 只剩诊断价值。
2. **种子 2/3 → #3**：若三个种子都低于下界 max(0, S_A+S_B−1)，且"摩擦 0.1 + 坏 1 个"的交互稳定，#3 升到与 #4 并列；若只剩乘积零模型下的超加性，降到 #5 之后。
3. **种子 2/3 → #4**：若 `fmask` 分析在 3 个种子上都显示"组合比个数更能解释存活"（学生的非单调线索成立），#4 维持第一并多一个分析章节。
4. **K2（robot_lab）**：它练过 Kp/Kd ×U(0.5, 2)、外力推、站立奖励。(a) K2 在强度 0.4 / Kp 0.5 下好 → "放宽随机化就行"成立，#5 降到最后；(b) K2 在侧向 60 N 同样崩 → 支持几何极限，#2 维持低位；K2 不崩 → #2 升到 #5 前；(c) K2 的 (vx, wz) 组合跟踪好 → #6 关闭为配置问题；(d) K2 零指令姿态稳但轮子仍蠕动 → #7 只剩"轮蠕动"一小块；(e) K2 坏 1 个电机也 ≈ 0.6 → #4 不变。

---

## 1. 共同的发现（跨 gap，判断附依据）

- **"按闭环后果门控"是一条成熟的思想线，不是空白**：控制理论的监督切换 / 非证伪控制（Rohrs 1985、Hespanha 2003，卡片已读全文；Safonov & Tsao 1997 仅题录）、足式的价值切换（SAC-Loco）、回报老虎机（Zeng & Dixit）、共形分位数开关（Huang 等 2311.01457）。新出现的一个反面证据很关键：**学出来的仲裁在训练外反而不如手写阈值开关**（Conformal Policy Learning 表 I p.5：分位数当输入训练的 RL 策略在训练外速度存活 13.1–25.0 s，手写开关 37.8 s；已读全文，主编者核过表格）。
- **2026 年的综述开始点名"何时信任适应"**：Run & Ding 2026（非平稳 ICRL 综述，预印本）"A strong policy with a weak context manager can fail, while a modest policy with a good validity filter can recover quickly."（§10.3 p.47）；Bao 等 2025："a continually adapting policy is inherently non-stationary and difficult to verify."（§IV-A p.8）。树上新增节点 L10b（[02 R13](../survey_tree/02_tree_iterations.CN.md)）。
- **我们的统计做法本身有问题**（[方法笔记](../method_notes_gap_finding.CN.md)）：单种子、2048 只当重复单位、从 238 个条件里挑 ≥ 0.05、"逐条件选最好模式"的上限——这些会同时影响 #1 和 #3 的判断，明天先按笔记第 4 节改。

## 2. 逐个 gap：已知方法用上之后还剩什么

每节只写结论与证据；完整的方法族表（方法族 → 代表论文 → 需要什么 → 效果证据 → 局限 → 怎么用到 GRAM / Go2-W → **用了之后还剩什么**）在文末附录 A。

### 2.1 #1 门控（代理草稿 G1，全文 6 篇）
- **事实**：SAC-Loco（2509.23223，预印本，已读全文）用学到的安全价值切策略，300–600 N 外力成功率 90.77%，换成规则切换 68.38%（表 V p.7）；但价值网络用**训练内**失败数据训练（算法 1 p.4）。Zeng & Dixit（2510.14338，已读全文）："neither the most conservative policy nor nominal PPO is uniformly optimal."（p.5），但回合级、分钟量级、要速度真值。L1 自适应增强 RL（Cheng 等 2112.01953，已读全文）只补偿"匹配扰动"，"when the unmatched disturbance dominates the total disturbance, the performance of the proposed approach will be limited."（p.4）。Han & Feng（2605.27659，已读全文）按隐变量估计精度调风险水平，假设真实环境在训练分布内（假设 5.1 p.6）——与 GRAM 门控同类、同样不覆盖我们的失败。
- **用上之后还剩**：(a) 输入层不确定性对偏差类扰动不升高（Sinha 2022 卡）——再调阈值也不会改变"信号里没有这个信息"；(b) 价值 / 回报信号滞后，侧向冲击 1 秒内就摔，任何后果信号都可能来不及（**必须先量"扰动到摔倒的时间"**）；(c) 学到的仲裁 OOD 失灵（共形论文）。
- **判断**：最稳的论文角度是"诊断"——证明不确定性门控在偏差类扰动下漏触发，并检验简单、校准过的后果信号够不够；不声称"按后果切换"是新的。

### 2.2 #2 侧向力（G2，全文 1 篇 + 相关章节 4 篇）
- **事实**：Go2-W 赛车论文（2606.26313，已读全文）用左右膝不对称弯曲产生抗侧倾力矩，"the active roll control reduced the mean LTR by up to 44%"（p.5）——只用于自身转弯。LocoWM（2609.39179，相关章节）"all methods tolerate larger lateral pushes than forward or backward pushes"（p.8），但指标是"背上没固定的载荷不掉"、机器人 0.5 m/s 前进中推、训练推力侧向反而更小（p.17）——**与我们不是同一统计量**，大概率不矛盾（判断）。没有找到系统测"侧向持续力 / 大冲量"的轮足 RL 论文。
- **主编者补算（判断，准静态粗估）**：本地 URDF（`03_code/.../mech/go2w_description.urdf`）髋 y 偏置 0.0465 m + 大腿 y 偏置 0.0955 m → 轮接地点距中线约 0.142 m（轮距约 0.28 m，比赛车论文表里的 0.55 m 窄得多，后者可能指别的量，未核）；总质量约 19.5 kg；机身高度 0.40 m。准静态侧翻力 F ≈ m·g·(T/2)/h ≈ 19.5×9.81×0.142/0.40 ≈ **68 N**（质心取 0.36 m 时约 75 N）。我们的膝点 40 N（0.89）→ 60 N（0.24）正落在其下方 15–40%。前后方向轮子可以滚动让出，不必靠支撑多边形抵抗。**所以纵横不对称很可能主要来自平台几何**；策略能做的只有外展髋加宽站距、降低质心、向上风侧偏移质心。准静态模型在 12-05 被否定过作为"可恢复性预测器"，这里只作量级解释。
- **用上之后还剩**：若几何解释成立，剩下的是"平台极限刻画"，论文分量低；只有 npz 显示摔倒前 LTR 缓升（策略来得及但没动）时，"几何先验"才有方法空间。

### 2.3 #3 组合扰动（G3，相关章节 6 篇）
- **事实**：Dey & Koops（Proc. R. Soc. B 2021，已读全文）："the determination of synergistic or antagonistic stressor combinations can only be made by comparing the realized impact of multiple stressors to that predicted by a particular null model"；在 121 个析因实验里 24% 的联合效应超出全部零模型、22% 低于全部。ADR（1904.04762）："the sample complexity grows exponentially with the number of randomization parameters"（p.1）。四旋翼坏两个转子 + 风（Sun 等 T-RO 2020，2002.07837）把失稳归因于电机饱和与估计误差（p.13）。Robust Gymnasium 支持组合扰动但实验一次只开一类（卡 2025_gu_robustgymnasium）。
- **判断**：卡片 3 的 6 格都低于与相关性无关的下界 max(0, S_A+S_B−1)（代理用回推的单因素存活算；12 kg 下界 0.44、实测 0.20），说明确实有"单独各自能活、合起来就死"的个体；但换成"每个扰动消耗一部分余量"（probit 尺度可加）的零模型，12 kg、6 kg、侧向冲击三格不再超加，**只有"摩擦 0.1"（单独存活 1.00、联合 0.48）站得住**——因为二值存活把摩擦消耗的余量藏起来了。以后要用连续余量指标（力矩占比、倾角、跟踪误差）。
- **用上之后还剩**：如果力矩上限 ×2 让交互消失 → 物理饱和（诊断价值）；仍在 → "没练到"（加组合训练，新意小）；只有"练过组合仍对**未见组合**超加"才是大空间。

### 2.4 #4 电机失效 + 轮腿冗余（G4，全文 / 相关章节 7 篇）
- **事实**：Gravina 等（2608.07328，已读全文）平台 Kyon 在参考文献里叫轮足，但只用 12 个腿关节（p.5），结论把 "exploring fault tolerance in hybrid wheeled-legged systems" 列为未来工作（p.7）。LocoFormer（2509.23745，CoRL 2025，相关章节）在 Go2-W 上锁一两条腿、锁轮，"LocoFormer detects this discrepancy, as sending commands to the wheel no longer has the same effect."（p.7）——**只有定性视频，无数字**。过驱动六旋翼（2606.05663，已读相关章节）表 III：三转子失效 {1,3,6} 仍有 14.9 N 力余量，而相邻两转子失效只剩约 3.8–4.5 N——**故障组合比个数更重要**的先例（非足式）。UMC、Higher-Order Morphology Priors 对随机组合取平均，测不了学生的线索。
- **学生线索（关电机不单调）的初步核对（判断）**：我们自己的地图里坏 4 个轮 0.56 ≈ 坏 1 个腿关节 0.54，而随机坏 k 个里约 1/4 是轮——"个数"本来就混了类型，非单调可能只是组合差异。
- **用上之后还剩**："按组合画图 + 轮子顶替的因果证据 + 区分做不到与没练到"仍空；单纯"把轮腿放进训练"新意有限（IIT 同组已公开方向，抢发风险真实）。

### 2.5 #5 执行器整体变弱（G5，全文 6 篇）
- **事实**：GRAM（2412.04323，已读全文）"the adversary applies forward and lateral external forces to the robot's body 5% of the time during data collection"（p.4），电机强度只在 ID 上下文里，范围 [0.80, 1.20]（表 II p.5）。Dynamics Randomization Revisited（2011.02404）："randomization does not generally help robustness in our experiments"（p.5），有 DR 最高速 0.9 对无 DR 1.1 m/s（p.6）——唯一直接的"宽随机化代价"数字，但策略类型不同。参考调节器综述（Garone 等 Automatica 2017，MERL 开放版）："a non-conservative application of reference governors to systems with uncertain parameters being estimated online remains an area to be further explored"（p.27）。热 / 电池限制的 Go2（2611.22231）把速度调节器列为未来工作（p.7）。Adapt（2312.17606）单关节衰减 ≥ 0.9 时单一策略失败（p.8）。
- **用上之后还剩**：放宽随机化只解决"没练到"；"退回点 z=0 没见过变弱"要靠把强度也放进对抗训练——没人测过；部署时按估计能力缩指令的 RL 工作未见。
- **注意**：力矩上限型故障在需求低于上限时本体感知看不见（SG-CPG 卡 p.4），与强度缩放不是同一个问题，审稿人会拆开。

### 2.6 #6 边走边转（新线索；G6，相关章节 5 篇）
- **事实**：Margolis 等（2205.02824）"simultaneous running and turning are much more demanding than fast straight-line running or spinning in place."（p.4），并指出盒式均匀采样会频繁生成不可行的高速指令（p.6）。Go2-W 赛车论文：低层 RL 策略只交付 0.76 的偏航力矩（纵向 0.95、横滚 1.05，p.5）。Go2-W 导航论文（2606.21387）："The legs have no rotational degree of freedom about the vertical axis, preventing the steering of the wheels."（p.5），平地策略偏航只练 ±0.5 rad/s（表 7，主编者核过）。全向轮式四足（2601.10723）"each command is tested in isolation"（p.5）。
- **我们的数据**：同一环境、同一指令设置下 M0 比 GRAM 转得好（1 rad/s：存活 1.00 对 0.81）——所以不全是配置问题，剩下的是"鲁棒训练使策略保守"或"门控把持续转向当扰动"（α 0.76）。
- **用上之后还剩**：联合 (vx, wz) 课程 + 提高角速度权重是标准修法；只有当 α=1 能补回差距时，才是 GRAM 本身的缺陷。

### 2.7 #7 零指令站姿漂移（新线索；G7，全文 / 相关章节 4 篇）
- **事实**：van Marum 等（2404.19173，已读全文）："In many cases, these controllers do not have a native standing mode and instead walk in place."（p.2），并给出 1 / 5 / 30 s 漂移评测协议可借用。Li 等（2401.16889，Cassie，IJRR，相关章节）："RMA demonstrates the most obvious sagittal shift and it walks forward using a fast speed even with a zero velocity command."（p.15）——历史编码器类策略零指令下漂移的旁证。robot_lab Go2-W 配置（GitHub main，主编者核过）：`stand_still` 只作用于腿关节（第 170–171 行），`joint_vel_wheel_l2` 与 `wheel_vel_penalty` 权重都是 0（第 157、174 行）。积分作用（IASA，2201.13331，已读全文）把 DDPG 稳态表现改善 > 50%（p.9），但只在电网 / 电机上，电机例子里经典 PI 更好。Lee 等 2024 Annual Review（卡）："when data is collected from static postures of a robot, it inherently lacks complete information"（p.7）——无激励时辨识不出（树上新节点 L21）。
- **用上之后还剩**：腿的姿态保持是工程（加奖励 + 站立环境）；轮子蠕动没有现成方法；"隐变量 / α 在静止时怎么走"是唯一与 GRAM 本体相关的问题。手测印象要先变成数字（60 s 零指令评估）。

## 3. 覆盖与没做到的（诚实说明）

| 来源 | 情况 |
|---|---|
| arXiv API | 多数代理的关键词检索返回空（HTTP 下空、HTTPS 可用）或 429；`id_list` 核对多数可用 |
| Semantic Scholar / OpenAlex | 多数代理为避免 429 未调用；G3 调用时 429 / 当日额度用尽 |
| Crossref | 用于 DOI 与摘要核对（BH 1995、Nosek 2018、Safonov & Tsao、Anderson 等） |
| WebSearch / WebFetch | 主要检索手段 |
| Google Scholar、IEEE Xplore、知网、OpenReview | **本轮都没查**（前几轮已知被拦）；查询串见 [TODO §六](../survey_tree/TODO_for_student.CN.md) |
| 拿不到的全文 | *Machines* 14(5):568（MDPI 对脚本 403）、IEEE T-ASE 10.1109/TASE.2025.3620908（付费）、bioRxiv 转弯策略 10.64898/2026.01.12.699101（验证页）、Safonov & Tsao 1997、Anderson 等 2001、Sha 2001 Simplex（付费） |

"没找到"的把握都比平常弱一档。代理草稿、核对用文本和 PDF 在会话临时目录 `scratchpad/sol1207/`（不入库）；各草稿 §5 有完整检索记录和可直接粘贴的检索式。

---

## 附录 A：各 gap 的方法族全表（代理草稿原表，主编者已核引文；"判断"出自代理，未逐条复核）

### A.1 #4 电机失效 + 轮腿冗余（草稿 G4）


列：方法族 | 代表论文 | 需要什么 | 效果证据 | 已知局限 | 怎么用到 GRAM / Go2-W | **用了之后还剩什么没解决** | 读法

#### (a) 训练里放故障 + 故障标志/估计

| 项 | 内容 |
|---|---|
| 代表 | FT-WBC（卡 `P_2026_ftwbc`）；MoE（卡 `P_2026_moe_ftloco`）；SG-CPG（卡 `P_2026_sgcpg`）；**Gravina 等 arXiv 2608.07328（预印本，2026-08，IIT）**；DreamFLEX arXiv 2502.05817（ICRA 2025，已读摘要）；UMC arXiv 2502.03035（预印本，已读全文） |
| 需要 | 训练时特权的故障掩码（Gravina 用 critic 看到掩码，actor 从 3 步本体历史重建隐变量，§III-A p.3；UMC 在部署时要"损坏检测"信号去做注意力掩码，p.4–5）；每步故障调度；Gravina 用故障严重度课程（k_init = 0.25 逐步降到 0，p.4–5） |
| 效果证据 | UMC 表 2（A1，随机 4–5 个关节有故障，p.6）：Trf-UMC 距离 ≥ 1 单位 97%、≥ 5 单位 72%、摔倒 2%；对照 Trf-NM 81%/38%/摔倒 7%，BodyTrf 84%/36%/摔倒 10%。Gravina：Fig. 4/5 用曲线和箱线图，正文没有数字表（p.5），5 次训练；真机 Kyon 膝关节断电（p.6）。我们自己：练单故障 0.64→0.97 |
| 局限 | Gravina 每个 agent 在 t=5 s 只坏**一个**关节（p.5）；FT-WBC 自认没做多关节同时故障（卡，p.8）；UMC 的"损坏"含限幅、限速、关节观测置零，不是纯零力矩（附录表 10，p.13：Motor Limit 8）；UMC 掩码是外部给的检测信号 |
| 怎么用 | 把 16 维电机掩码并进 GRAM 的特权隐变量（教师）；学生用历史估计；训练时每个 episode 抽故障组合 |
| **用了之后还剩什么** | (1) **轮子**：Gravina 的 critic 掩码 `m_J` 只有 12 个关节（n_J = 12，p.5），"Faulty legs do not contribute to this reward term" 让故障腿的触地奖励被忽略（p.4）——这套设计默认故障腿只能"抬起"，没有"用自己的轮子代偿"。(2) **组合爆炸**：16 个电机的子集有 2^16 种，随机抽 k 个训练能否覆盖"危险组合"没人测；我们的 M4（3 个坏）只有 0.38。(3) 掩码估计错了怎么办：Gravina、UMC 均没有误诊实验（与 F 方向一致，见卡 04/06）。(4) 与 GRAM 的关系：我们 K1 的三模式相同（0.64）说明"故障进了训练"才是第一要素，门控是第二位 |
| 读法 | Gravina 已读全文；UMC 已读全文（相关章节）；DreamFLEX 已读摘要；其余见卡 |

#### (b) 不带故障标签的隐式适应

| 项 | 内容 |
|---|---|
| 代表 | RMA 式（ROLT 里的 RMA 基线）；**LocoFormer arXiv 2509.23745（CoRL 2025，正式发表）**；GRAM 本身（我们的事实） |
| 需要 | LocoFormer：程序生成的双足/四足/轮式机器人 + 激进域随机化 + 跨 episode 的超长上下文（Transformer-XL）+ 大规模 RL（p.2–4） |
| 效果证据 | LocoFormer 真机 Go2 与 Go2-W：锁一个膝（"A: A knee is locked ... not a part of training"）、"when one or two legs are locked, LocoFormer adapts its gait to redistribute load"（p.7）；锁轮子后切到步行、解锁后切回滚动（p.7）。**没有存活率或速度数字**，只有视频和图（Fig. 5）。ROLT 表 II（六足，p.5）：RMA 不同关节坏时走 1.83–13.83 m / 20 s |
| 局限 | LocoFormer 的故障全是"卡死/锁住"，不是零力矩失效；定性演示；需要超大规模训练；论文自己写到"may not adapt quickly enough"类的局限（项目页，非论文正文，未核）。RMA 式在 ROLT 里"fall in two out of three failures"（p.4） |
| 怎么用 | 我们的事实已经说明：GRAM 的隐变量适应在没练过的故障上不起作用（三模式相同）。LocoFormer 的做法是把"损坏"放进训练分布并拉长历史；对我们等价于"先练故障"（方法 a）再加长历史 |
| **用了之后还剩什么** | (1) 无数字：Go2-W 锁腿到底能保住多少，没人量化；(2) 锁死 ≠ 断电：断电的腿会自由摆动并碰地，我们 12-04 的"卡滞"实验就因关节没真锁住而作废；(3) 长上下文换来的适应需要几秒，而我们的存活判据是 20 s 内不摔——**"适应期内摔倒"** 无人测 |
| 读法 | LocoFormer 已读全文（相关章节：摘要、引言、§3.2、§4、结论）；ROLT 已读全文（相关章节） |

#### (c) 形态无关 / 图 / Transformer 策略，把坏关节当作形态变化

| 项 | 内容 |
|---|---|
| 代表 | **UMC**（注意力掩码，arXiv 2502.03035）；**ROLT**（body tokenization，arXiv 2507.04039，预印本）；**Higher-Order Morphology Priors**（Hodge 图，arXiv 2610.10934，预印本，Princeton 暑期项目）；URMA（arXiv 2409.06366 v4，已读相关章节：只测观测丢失，不测关节失效）；Body Transformer（作为 UMC 的基线） |
| 需要 | 把策略改成"每关节一个 token"；训练时仍需要故障样本（ROLT 训练只见 3 种故障，Table II，p.4） |
| 效果证据 | ROLT 表 II（p.5）：训练只见 FRT、MRT、MLC 三个关节失效，测试其余 9 个关节；ROLT 距离 12.56–16.06 m，**RMA 1.83–13.83 m**，且摔倒时间 ROLT 全是 20 s。UMC 表 2：BodyTrf 比普通 Transformer 只好 3 个百分点（84% 对 81%，1 单位），差得多的是加了掩码训练的 UMC。Hodge 表 II（p.4）：健康训练、坏两个电机测试，MLP-C 存活 0.69、Hodge-F 0.60——**结构先验不能替代训练** |
| 局限 | 都是 12 关节四足、六足或人形，**没有轮**；ROLT 的"damage"是单关节；Hodge 的结论来自 Go1 的两电机对，部分是弱化而非全断（评价取 {0,…,0.5} 九档，p.4） |
| 怎么用 | 把 16 个电机作为 16 个 token（腿关节 + 轮，各带"类型"标志），让"同一条腿内的关节间互相代偿"成为策略的结构；故障时把对应 token 置零（UMC 做法） |
| **用了之后还剩什么** | (1) 结构先验只在**训练过故障**之后有用（Hodge H→D 对比，p.4）；(2) 没人把"轮 token 顶替腿 token"当结构去测；(3) 这条路的创新性在架构，与我们的 GRAM 复现主线相距远 |
| 读法 | UMC、ROLT、Hodge、URMA：已读全文（相关章节） |

#### (d) 行为库 / 试错

| 项 | 内容 |
|---|---|
| 代表 | IT&E（卡 `N3_2020_chatzilygeroudis_fewtrials`）；ROAM（ROLT 里的基线，按价值选行为） |
| 需要 | 预先算好的行为库 + 在线试错；ROLT 里 ROAM 的结果：每个行为模块各自训练，三个测试失效全部失败（p.5） |
| 效果证据 | 卡（IT&E 在六足上数分钟内恢复）；ROLT 的 ROAM 数字：表 II 中 ROAM 在 FLC/FLT 只走 1.78–2.26 m |
| 局限 | 行为库只覆盖预想的故障；分钟级适应；摔倒不可逆 |
| 怎么用 | 对 Go2-W 可把"每个坏电机集合 → 一个专家"作为库；与 MoE（卡）等价 |
| **还剩什么** | 库的大小随组合爆炸；摔倒前没时间试 |
| 读法 | 卡 + ROLT 已读 |

#### (e) 控制分配 / 容错分配（飞机、车辆、船、多旋翼）

| 项 | 内容 |
|---|---|
| 代表 | Johansen & Fossen 2013（卡 `N2_2013_johansen_controlallocation`）；Blaha 2023（卡）；Stolte 2021（卡 `N2_2021_stolte_vehicleftc`，轮毂电机）；Liu 2026 轮毂电机综述（卡 `N6_2026_liu_inwheelmotor`）；**Yang 等 arXiv 2606.05663 v2（预印本，2026-09，过驱动六旋翼，已读全文相关章节）**；Du 等 arXiv 1307.0276（六旋翼，已读摘要） |
| 需要 | 已知效率矩阵 B（每个执行器对广义力的贡献）；故障标识或自适应更新 |
| 效果证据 | 2606.05663 表 III（p.6）给每种故障算"力余量 rF、力矩余量 rT"。见 §3.7 |
| 局限 | 足式的效率矩阵随接触周期变化（卡 Johansen p.13）；高层控制与分配"cannot always be independent"（卡，p.2）；表 III 是**悬停静态**分析 |
| 怎么用 | 不直接用；借"可达集合/余量"这一**分析工具**，按故障组合给出"物理上还剩多少裕度"，对应我们的 H2 |
| **还剩什么** | 足式的"可达集合"要含接触与步态，没有现成工具；12-05 我们的准静态判据已失败一次 |
| 读法 | 2606.05663 已读全文（摘要、引言、§II 表 III 相关段）；1307.0276 已读摘要；其余见卡 |

#### (f) 模型基足式容错

| 项 | 内容 |
|---|---|
| 代表 | Liu RA-L 2025（卡 `P_2025_liu_gruftc`：A1 + 人形，NMPC+WBC，1–2 关节，逐关节力矩保留率）；Yang 2002（卡 `P_2002_yang_ftgaits`：锁关节，运动学约束）；Chen 等 2022 "GF set theory" 一腿锁死步态（Mech. Mach. Theory；仅题录，见 Gravina 参考文献 [23]）；Cui 等 2022 姿态优化（Complex & Intell. Syst.，仅题录，Gravina [22]） |
| 需要 | 机器人模型；故障检测 |
| 效果证据 | 见卡 |
| 局限 | 没有轮；不是 RL；Liu 无估错实验 |
| **还剩什么** | 轮腿混合的模型基容错没找到 |
| 读法 | 卡 / 仅题录 |

#### (g) 混合轮腿容错（本节检索结果是负面的）

| 项 | 内容 |
|---|---|
| 代表 | **Gravina 等 2608.07328**：并不是轮腿容错——平台 Kyon 在参考文献 [5] 里被称为 "Kyon: Semi-modular wheel-legged quadruped with agile bimanual capability"（p.8），但论文只用 12 个腿关节（n_J = 12，p.5），结论把"轮腿混合系统的容错"列为**未来工作**（p.7）。**LocoFormer**：真机 Go2-W 上锁一条或两条腿、锁轮子（p.7），定性。 |
| 效果证据 | 无数字（见 (b)） |
| **还剩什么** | "坏腿自己的轮子顶替坏掉的大腿/膝"在文献里没人做过，也没人测过；同一作者组（IIT）已把方向写在未来工作里，**抢发风险真实存在**（与卡 04 一致，Gravina 是 IIT，MoE 也是 IIT） |
| 读法 | Gravina 已读全文；LocoFormer 已读全文（相关章节）；其余搜索见 §5 |

#### (h) 故障组合依赖与非单调性

| 项 | 内容 |
|---|---|
| 代表 | Yang 2002（卡）；**ROLT 表 II**（已读全文）；**2606.05663 表 III**（已读全文）；Du 等 1307.0276（六旋翼"过驱动但一个转子坏就不可控"，已读摘要）；UMC 表 2（按数量平均，不拆组合） |
| 效果证据 | ROLT：同一方法下不同关节坏，RMA 距离相差 7 倍；2606.05663：见 §3.7——三重故障（1,3,6）力余量 14.9 N 大于相邻双故障（2,3）4.5 N |
| 局限 | 没有学习型足式论文按故障**组合**报告表现随数量的变化；UMC、Hodge 都是对随机组合取平均，掩盖了组合差异 |
| **还剩什么** | 对**学习型足式**策略，"哪些组合可行"没有文献；我们的能力地图（npz 里每只狗的 `fmask`）正好能填这个空 |



### A.2 #1 门控（草稿 G1）


列：方法族 | 代表论文 | 需要什么 | 效果证据（页码） | 已知局限 | 怎么用到 GRAM / Go2-W | **用了之后还剩什么没解决** | 读法

（"卡"= `survey_tree/cards/` 里已有的卡片。VB-Com、ROAM、RAPT、CARO、PROOF 沿用前文 `candidate_gaps_prior_art_2026-12-06.CN.md` §2 的读法，本次未重读。）

| # | 方法族 | 代表论文 | 需要什么 | 效果证据 | 已知局限 | 怎么用到 GRAM / Go2-W | **用了之后还剩什么没解决** | 读法 |
|---|---|---|---|---|---|---|---|---|
| a | 输入层不确定性门控（epinet / 集成 / MC-dropout / 重建不确定性） | GRAM（arXiv 2412.04323，RA-L 2026，正式发表）；PROOF（2611.18305，预印本）；Han & Feng（2605.27659，ICML 2026，见 §3.6）；Conformal Policy Learning 里的 Dropout/集成/HAU 基线（2311.01457） | 不需要特权信息；多一个方差头或多个模型 | GRAM 表 III 远 OOD 0.58 对鲁棒 RL 0.59（前文）；Conformal 论文 p.4 图 2：在同一"碰撞频率"下，基于预测残差的共形开关比集成和 dropout 速度更高（只有图，无表） | Sinha 2022（卡 N5_2022_sinha_systemood）：输入层不确定性通常只对协变量偏移有效；PROOF 自承方差不是校准的度量 | 就是 GRAM 现状；可调 δ、β（H4） | 已知它对"偏差类/关系类"扰动（轮坏、IMU 偏、侧向恒力）不升高（我们的数据 α 0.6–0.96）。再调阈值不改变"信号里没有这个信息"这一点；要么换信号，要么承认只覆盖协变量偏移 | GRAM、Sinha 已读全文；PROOF 已读（前文）；其余见 §3 |
| b | 回报 / 价值驱动的策略切换 | VB-Com（2502.14814）；**SAC-Loco（2509.23223，预印本，v2 2026-03，§3.1）**；**Zeng & Dixit（2510.14338，预印本，§3.2）**；ROAM（2311.01059） | 估计回报的网络、或"可恢复性"价值网络（SAC-Loco 用失败数据监督训练）、或在线回合回报（Zeng） | SAC-Loco 表 V p.7：300–600 N 外力成功率，用价值切换 90.77%，换成规则切换 68.38%；Zeng 表 V p.6：2 分钟内收敛到最优策略 | SAC-Loco 的价值网络用**训练内**的失败数据训练（p.4 算法 1），OOD 失败没有标签；Zeng 回合级（T=10，分钟量级）、假设平稳回报（p.7）、奖励要靠动捕测速度（p.5）；VB-Com 只测了感知失效 | 把"价值网络"换成"分支比较器"：输入历史，输出 gram 与 zero 哪个会更好；标签可由我们已有的 Z/G 评估数据生成（同一初始状态跑两个分支） | 标签生成必须覆盖训练外扰动，否则在 OOD 上和 α 同样失灵；价值/回报是滞后信号（摔倒前几秒才变）；盲的 Go2-W 部署时没有基座速度真值，奖励要靠估计器 | SAC-Loco、Zeng 已读全文；VB-Com 已读全文（前文）；ROAM 已读摘要 |
| c | 监督切换 / 多模型自适应 / 非证伪控制 | Rohrs 1985（卡 NC_1985_rohrs_adaptive）；Hespanha, Liberzon, Morse 2003（卡 NC_2003_hespanha_switching）；Safonov & Tsao 1997 IEEE TAC 42(6):843–847，DOI 10.1109/9.587340；Anderson 等 2001 Int. J. Adapt. Control Signal Process.，DOI 10.1002/acs.684 | 一组候选控制器 + 一个由输入输出数据算出的"性能监视器"；不需要被控对象模型 | Rohrs p.888 建议在不能保证稳定时切到已知稳定的备份控制器；Hespanha p.51、p.53 按闭环输出预测误差的积分切换（卡内页码） | 都是线性或简化对象的理论；切换有"驻留时间"要求；监视器靠一个性能判据，要人设；Safonov 与 Anderson 本次只读到题录与检索摘要 | **最贴合我们的思想来源**：候选 = {z_adaptive, z=0}；监视器 = 过去 N 步里"若当时用该分支，跟踪误差/预测误差会是多少"。非证伪思路特别适合：只要数据没有证明 z=0 比自适应更差，就保持 z=0 | 候选控制器要能"反事实评估"：RL 策略的反事实回报不能直接算（部署时只跑了一个分支）；要靠一步预测残差之类的代理；理论保证在非线性、高维、接触切换的足式上没有 | Rohrs、Hespanha 已读全文；Safonov & Tsao 仅题录（Crossref 核了 DOI 与书目，检索摘要有概述）；Anderson 仅题录 |
| d | 运行时保证 / Simplex / 安全滤波 | Cai 等 2503.04794（预印本，Go2 + Isaac Gym，已读摘要+引言）；Hobbs 等 2023 IEEE Control Systems Magazine，DOI 10.1109/MCS.2023.3234380；Black-Box Simplex（2102.12981，仅题录）；安全滤波卡 N4_2024_hsu_safetyfilter | 一个**已验证的备份控制器** + 一个安全边界（Lyapunov 或可达集） | Cai：学生接近安全边界时由物理模型教师接管（摘要） | 需要一个定义"安全边界"的状态函数；Cai 的备份是基于物理模型的控制器，不是 RL；接管只保安全，不保性能 | 备份 = z=0 分支；边界 = 倾角/横滚率/关节力矩饱和等"快要摔"的可观测量 | 触发是"快摔"，已经很晚；对"变差但还没摔"的条件（跟踪分数降）没有作用；安全边界的阈值是人设的，和 H4 同类问题 | Cai 已读摘要+引言；其余仅题录 |
| e | 动力学预测残差 / 模型误差监视 | RAPT（2602.01515，50 Hz 概率模型监控，已读摘要）；CARO（2608.24217，已读摘要+引言）；Cai 同上；世界模型"惊讶度" | 用仿真数据学一个"正常执行"的预测模型（概率）；不需要特权信息，只要本体 | RAPT 报告 16 个真机故障根因识别率 75%（检索摘要，非逐页核）；Ward 等 2509.02808（见 k） | 都只报警或作输入，不切换；预测模型本身在 OOD 下也会不准 | 把一步预测残差当"后果信号"：这是**不依赖隐变量**的信号，对"关系变了"敏感（残差正是关系变了的度量） | 残差对"外力恒定但动力学可预测"的情形可能不升高（比如恒力被模型吸收）；残差阈值要校准（见 g）；残差不告诉你"退回会更好" | 已读摘要 |
| f | 学习式仲裁 / 门控网络 / 混合专家 | Conformal Policy Learning（2311.01457，§3.3）的"把分位数当输入训练 RL"；MoE-Loco（2503.08564，仅题录）；Wu 等 2602.00678（RSS 2026，Go2 MoE，已读摘要）；RPG（2604.21355，人形，仅题录） | 训练数据要包含两分支的对比；门控与专家联合或分阶段训练 | **Conformal 论文 p.5 表 I**：把分位数作为输入训练的 RL 策略，在训练外速度范围（20–40 m/s）存活 13.1–25.0 s，手写阈值开关 37.8 s | 训练时只见训练内分布，分位数永远小，所以学不会"大分位数时该做什么"（论文自己的假设，p.5） | 训一个"选分支"的小网络 | **论文自己的负面结果**：学出来的仲裁在 OOD 反而不如手写开关。所以要么用简单规则 + 校准，要么训练时必须包含 OOD 扰动（那样就不是 OOD 了） | Conformal 已读全文；其余仅题录 / 摘要 |
| g | 共形预测 / 校准监视器 | **Conformal Policy Learning（Huang 等，2311.01457，§3.3）**；SODA-MPC（2406.02436）、Fallback-safe MPC（2309.08603）、两阶段共形 + HJ（2511.07899）（后三篇只读到检索摘要） | 一个预测器 + 在线的真值反馈（预测几步后能对照实际）；不需要特权信息 | Conformal p.4 图 2、p.5 表 I：同一碰撞频率下速度更高；p.5 Go1 真机用于主动感知 | 保证的是"长期平均误覆盖率"，不是每一步（p.2–3 定理 1）；开关的安全性依赖"最终安全"假设 A1（p.3）：备份策略跑够久风险就低；需要在线真值 | 预测器 = 一步前向动力学预测（proprioception）；得分 = 预测误差；分位数在线跟踪；超阈就把 α 压向 0。**在线真值天然存在**：下一步观测就是真值 | "最终安全"假设对摔倒不成立（摔了就没有"跑够久"）；分位数跟踪有滞后；需要定义什么叫误差大（阈值仍是人设，但有"目标误覆盖率 ε"这个可解释参数） | Conformal 已读全文；其余已读检索摘要（标仅题录级） |
| h | L1 自适应 / 滤波限带宽的鲁棒-自适应混合 | **Cheng 等 2112.01953**（IEEE RA-L 2022，arXiv v7；已读全文，§3.5）；MULE 等是 L1 在四足上的应用（仅检索摘要） | 一个名义（控制仿射）模型 + 状态预测器 + 低通滤波；不改策略 | Cheng p.8：在无/小扰动下加 L1 不伤原策略；对 SAC、PILCO 在多数扰动场景由失败变成功 | **只补偿"匹配扰动"**，不匹配扰动占主导时性能受限（p.4）；需要控制仿射模型；至今未见 L1 与 RL 足式策略结合（检索未命中，非证明） | 把"自适应分支能动多快"用滤波器限住：α 不是 0/1 门，而是带宽；或用 L1 残差补偿 z=0 分支（让鲁棒分支也有一点自适应） | 解决的是"自适应过激"，不是"自适应选错方向"；Go2-W 的四肢-轮子模型不是干净的控制仿射；带宽怎么选仍是人设 | 已读全文 |
| i | 离线策略评估 / 策略选择 | MoE 的 RoboGauge（2602.00678，只读摘要）：用 sim-to-sim 套件在部署前选策略 | 部署前的评估套件，不是部署时 | 摘要：Go2 上在雪、沙、台阶、坡上稳 | 是**部署前**选，不是部署中门控；不解决在线 | 用于"选 δ、β"：把它当调参数的离线评测，不当门控本身 | 不能解决在线触发；只是把 H4 的调参做得更有依据 | 仅摘要 |
| j | 贝叶斯自适应 / 基于信念的元 RL（高信念不确定性时保守） | **Han & Feng（2605.27659，ICML 2026，§3.6）**；Automatic Risk Adaptation（Schubert 等，2106.06317，ICML 2021 workshop，RND 误差选风险水平，仅检索摘要）；VariBAD 一类（未查，不引用） | 隐变量编码器的后验 + 分布式 critic（IQN）+ 约束（成本） | Han & Feng p.8 图 3：随着收集的上下文增多，风险参数 τ 从风险敏感逐步降到更中性，成本一直低于阈值 | 假设真实环境落在训练分布内（假设 5.1，p.6）；用"上下文样本数 N_real"代理估计精度，不是真实误差；仅 PointGoal2 和一个跟驰驾驶，无足式 | 把 GRAM 的 α 理解成"风险水平"：α 随隐变量估计精度（不是方差）而动 | **同样靠隐变量自己的不确定性**，是 a 的变体；假设环境在分布内，所以不覆盖我们的 OOD 失败；没有一个信号能识别"估计看起来很准但分支比鲁棒点差" | Han & Feng 已读全文；ARA 仅题录 |
| k | 其他领域：空中 / 驾驶 / 操作 | Ward 等 2509.02808（归一化流 OOD 分数切到安全控制器，空中，已读摘要，前文）；TRIAGE 2603.08128（区分观测噪声与模型失配再路由，操作，已读摘要，前文）；Cerebellar 2602.07227（§3.4） | 见各自 | Cerebellar p.6：由奖励滑动平均驱动的"do-no-harm"门 | Cerebellar 仅 MuJoCo，且是残差而非切换；TRIAGE 提示"一个标量门不够"（噪声与失配要分开） | TRIAGE 的思路：把"信号变坏"拆成"测量噪声"与"模型失配"，只对后者退回；对应我们的"动作噪声 σ2 条件 zero 反而好"是否属于噪声类 | 拆分需要额外判别信号；足式上没有人做 | Cerebellar 已读全文；其余已读摘要 |



### A.3 #3 组合扰动（草稿 G3）


说明：每个方法族给 2–4 篇代表（尽量含足式以外领域和最新工作）。"用了之后还剩什么没解决"是最重要的一列。

| 方法族 | 代表论文（venue 状态） | 需要什么 | 效果证据（数字 + 页） | 已知局限 | 怎么用到 GRAM / Go2-W | **用了之后还剩什么没解决** | 读法 |
|---|---|---|---|---|---|---|---|
| **(a) 因子化 / 组合式的上下文表示** | DMCM（[2509.01297](https://arxiv.org/abs/2509.01297)，CoRL 2025，会议版式）；PA-LOCO（[2407.04224](https://arxiv.org/abs/2407.04224)，预印本，Go1）；Wu 等 Zero-Shot Policy Transfer with Disentangled Task Representation（[2210.00350](https://arxiv.org/abs/2210.00350)，预印本，发表状态未核） | 特权信息按因子分组标注；DMCM 要每个任务标"哪个因子变了"并按顺序喂数据；训练成本：DMCM 是 44 个地形 × 350 个机器人参数组（p6） | DMCM 的"训练范围外的机器人属性"（5–6 kg 负载 + Kp 降低 ΔKp −5~−4）成功计数：multi-DMCM 602/2000，单上下文 CAVIA 500/2000，普通策略 48/2000（Table 1，p7）；实机 5 次试验：80% 对 0%（单上下文）、40%（普通）（Table 3，p8） | 只拆成"地形 / 机器人属性"两组，不是逐个扰动；同组内多个扰动（负载、Kp、延迟、力矩上限）仍混在一个上下文里；上下文是拼接，没有建模因子间交互项；没有析因设计，没报交互 | GRAM 的单个 z 拆成几个子 z（如"故障 / 负载 / 摩擦"），同样配 epinet 与 z=0 回退 | 拆了表示也不保证组合时策略**行为**可组合；坏电机×负载这类"同一物理量（力矩余量）被两个因子同时消耗"的情形，拆开后它们仍要在策略里再次相加；没有测超加性本身 | 已读相关节 |
| **(b) 在扰动空间里做最坏情形 / 对抗搜索（训练时）** | ADR（[1904.04762](https://arxiv.org/abs/1904.04762)，疑 CoRL 2019，未核官方页）；Learning H∞ Locomotion Control（[2404.14405](https://arxiv.org/abs/2404.14405)，预印本 v2，Shanghai AI Lab）；Robust-Gymnasium 的对抗扰动模式（[2502.19652](https://arxiv.org/abs/2502.19652)，ICLR 2025）；PAIRED（[2012.02096](https://arxiv.org/abs/2012.02096)，仅题录）；Genetic Curriculum（[2202.08393](https://arxiv.org/abs/2202.08393)，已读摘要） | 一个可参数化的扰动空间 + 并行模拟器；ADR 用鉴别器（参考环境 vs 随机环境的轨迹）做奖励，不需要特权信息；H∞ 的"扰动器"要看机器人状态 | ADR：在 Pusher3Dof 的未见难测试区里，除一个区域外都好于均匀随机（p6，仅示意，我没抄数字）；ADR 的核心主张："sample complexity grows exponentially with the number of randomization parameters"（p1）。H∞：固定分布的推力 DR 难产生"最难但可恢复"的样本（p1） | ADR 在 LunarLander、两个机械臂任务，没有足式；H∞ 的对抗空间只有 3 维外力，不含故障、负载、摩擦；Robust-Gym 的组合模式只是"可选"，基准结果没按因子分解 | 把 GRAM 的"z=0 配对抗推力"扩成：在（故障掩码 × 负载 × 摩擦 × 推力）上用 ADR 式采样器，奖励 = 当前策略的失败率 | 对抗搜索会收敛到"单个最难因子"，不保证覆盖**交互区**；有些组合物理上不可行，对抗器会专挑它（需要可行性过滤，见 (d)）；训练出来也没有"哪些组合是超加性"的解释 | 已读相关节 |
| **(c) 对组合的课程（按表现调整采样范围）** | Sampling Strategies for Robust Universal Quadrupedal Locomotion（[2510.07094](https://arxiv.org/abs/2510.07094)，预印本，ANYmal）；Genetic Curriculum（[2202.08393](https://arxiv.org/abs/2202.08393)）；ADR | 一个"表现好 / 坏"的在线指标（命令跟踪率） | 2510.07094：自适应粒子滤波采样与 PAL、URMA 比，"equal or slightly higher robustness"（p6）；PD 增益组合的高成功率区域更大（p6）；Genetic Curriculum 摘要称失败概率降到 1/2–1/8（仅摘要，p1，未核） | 收益小；对象是 PD 增益 / 形态，不是故障 × 负载；评测仍是逐点 | 沿用 GRAM 的训练管线，加一个成功率驱动的组合范围课程 | 课程能让"训练过的组合"变好，不能回答"没练过的组合是否可组合"；没有与 (b) 比较 | 已读相关节 / 摘要 |
| **(d) 力矩饱和 / 可行性感知控制** | Sun 等 Incremental Nonlinear FTC of a Quadrotor with Complete Loss of Two Opposing Rotors（[2002.07837](https://arxiv.org/abs/2002.07837)，IEEE T-RO 2020，DOI 10.1109/TRO.2020.3010626，正式发表）；Learning Reference Governor（仅搜索摘要，**仅题录**）；足式：训练时把电机转矩-转速区作为约束（2023，搜索摘要，**仅题录**，未得 id） | 模型（可行集）或至少"是否在执行器极限"的信号；Sun 用 INDI，需要角加速度传感 | Sun：缺两个对角转子的四旋翼可在 >8 m/s 风中稳定（p2），INDI 在 8.8 m/s 失稳，原文归因于"saturation of motors under wind resistance"（p12–13） | 模型基、单个故障类型；"飞行包线"是风洞里**试**出来的，不是预测的 | 在评测里记录每步"关节力矩 / 上限"的比例（已有 npz `leg_tau_s`）；把它当"余量"信号（可喂给门控或指令限制器） | 对盲走 RL 策略，没有现成的"可行集"估计；饱和只是**诊断**，不改变策略；也说不清多少交互是物理必然 | 已读相关节 |
| **(e) 证伪 / 对抗压力测试 / 组合测试（信息物理系统与自动驾驶）** | AST，Lee 等（[1811.02188](https://arxiv.org/abs/1811.02188)，arXiv v3；期刊状态未核）；Corso 等 Black-Box Safety Validation 综述（[2005.02979](https://arxiv.org/abs/2005.02979)，已读摘要 + 目录，期刊状态未核）；Tuncali 等 Requirements-driven Test Generation（[1908.01094](https://arxiv.org/abs/1908.01094)，covering array + STL 鲁棒度优化，发表状态未核）；S-TaLiRo（DOI 10.1007/978-3-642-19835-9_21，Crossref 书目，**仅题录**）；ComOpT（[2110.00761](https://arxiv.org/abs/2110.00761)，**仅题录**） | 只要一个能跑的模拟器（黑盒）；AST 还要扰动的概率模型（奖励 = 对数似然） | AST：MCTS 在同样耗时下找到 Monte Carlo 找不到的失败（Fig. 17，p34，我只读了图题）；Tuncali：t 路组合覆盖，经验上 >90% 软件故障由 2–4 路组合触发（p6，**软件**，不是物理系统） | 找的是"某个失败"，不是"交互的大小"；覆盖数组为离散参数；经验"2–4 路"来自软件缺陷 | 把 Isaac Lab 的并行环境当黑盒模拟器：用覆盖数组选 2 路 / 3 路组合，再用 AST / 随机搜索在连续剂量上找"最可能的失败组合"，作为训练和评测的组合清单 | 这类方法回答"哪里会坏"，不回答"是不是超加性、为什么"；需要后接析因统计（见 (f)）；AST 的概率模型对"扰动先验"敏感 | 已读相关节（AST、Tuncali）/ 摘要（Corso）/ 仅题录 |
| **(f) 实验设计与交互统计** | Dey & Koops 零模型（Proc. R. Soc. B 2021，DOI 10.1098/rspb.2020.3126，正式发表，**已读全文**）；LIBERO-Plus（[2510.13626](https://arxiv.org/abs/2510.13626)，卡片 / 12-06 查新已读）；ORACLE（[2509.10825](https://arxiv.org/abs/2509.10825)，仅搜索摘要）；Shapley 交互指数 Grabisch & Roubens（DOI 10.1007/s001820050125，Crossref 书目，**仅题录**）；Bliss / Loewe 协同（PMC6901947 等，仅搜索摘要） | 析因实验（单因素 + 组合，每格足够样本）；明确指定零模型 | Dey & Koops：121 个析因实验里，24% 的联合效应超出**所有** 5 个零模型预测，22% 低于全部，54% 落在范围内（§3b）；多数零模型系统性低估联合死亡率（偏差 −6.9% 到 −12.9%，§3b） | 生物 / 生态场景；结论是"零模型选择决定结论"，而非给出统一检验；没有 RL 应用 | 把"相乘"降级为**其中一个**零模型，并同时报"弗雷歇下界"（见 §4.4）与"风险（hazard）尺度"；用 3 个种子 + 剂量网格做析因 | 统计只能证明"存在偏离某零模型"，不区分物理饱和（H1）与没练到（H2）；样本量与多重比较需要自己处理 | 已读全文（Dey）/ 已读摘要 / 仅题录 |
| **(g) 多故障 / 故障 + 外扰的容错控制** | Sun 等四旋翼（同 (d)）；AcL（[2503.21401](https://arxiv.org/abs/2503.21401)，12-06 查新已读：单 / 双关节故障 + 推 / 踢 / 背包演示）；MoE-RL for Fault-Tolerant Legged Locomotion（[2606.25965](https://arxiv.org/abs/2606.25965)，卡 P_2026_moe_ftloco）；Multi-Task Learning of Active FTC for Leg Failures（[2402.08996](https://arxiv.org/abs/2402.08996)，仅搜索摘要）；卡 N6_2021_fourlas_uavftc | 故障检测 / 辨识，或把故障掩码当特权信息 | Sun：Table III 给出不同增益下的最大风速（INDI 7.8–8.8 m/s；LQR 4.6–6.3 m/s，p11）；故障 + 风下"飞行包线"被压缩 | FTC 文献把"外扰"当鲁棒性余量，不把故障与外扰的**交互**当对象；多故障多指同类（多个执行器） | 借"飞行包线"概念：对每个故障状态画出（负载 × 摩擦 × 推力）下仍存活的区域，量化包线收缩 | 包线收缩≠超加性（见 §4.4 的零模型问题）；仍需要 (f) | 已读相关节 / 摘要 |

**这张表的整体读法（判断）**：(a)(b)(c) 是"怎么训练"，(e)(f) 是"怎么找 / 怎么量"，(d)(g) 是"物理上为什么"。没有一个方法族同时做到"训练 + 解释交互来源"。足式领域里 (b)(c) 只在单一类型扰动（外力或 PD 增益）上做过，没有故障 × 负载 × 摩擦的版本；(e) 的组合测试在足式 RL 里没找到（搜索记录见 §5）。



### A.4 #5 执行器整体变弱（草稿 G5）


七个方法族。"已读"标记写在代表论文后。未打开的论文只作线索，不进判断依据。

#### 族 a：加宽随机化范围（强度 / 增益 / 力矩上限）

| 项 | 内容 |
|---|---|
| 代表论文 | ① Xie 等 "Dynamics Randomization Revisited"，arXiv 2011.02404（预印本 v3；已读全文）。② GRAM Table II（2412.04323，已读相关章节）。③ Tao 等 2609.13289（RA-L 录用，已读相关章节）一句话："excessive randomization can limit the achievable performance ceiling"。④ 仅题录：Saving the Limping 2210.00474（检索摘要称其随机化了 motor strength，**未核**）；RMA 2107.04034（未核其强度范围）；BayRnTune 2310.10606（检索摘要称范围太宽会得到保守策略，**未核**）；HALO 2603.15084（检索摘要称重载人形过度随机化会保守，**未核**）。 |
| 需要什么 | 只改训练配置，不需要新传感器 |
| 效果证据 | Xie（Laikago，无历史编码的小策略）：加 DR 后小跑最大速度 0.9 m/s，不加 1.1 m/s（p.6）；加不必要的随机化在被随机化的维度上也没带来鲁棒性提升（p.5）。**这是"随机化有代价"的最直接数字，但它不是针对力矩强度，也不是自适应策略。** |
| 已知局限 | Xie 的随机化是 Mass/Inertia/Kp 偏置/Latency，没有"整体变弱到 0.3–0.5"；是 2020 年前后的参考轨迹式策略，不是历史编码 + 隐变量。Xie 自己也写了对延迟这种"确实有大误差"的参数，随机化有效（p.6）。 |
| 怎么用到 GRAM / Go2-W | 把强度范围从 0.8–1.2 放宽到例如 0.3–1.2；Kp、力矩上限同理。**要同时决定：宽范围放在 ID 上下文（教师看得见）里，还是也放进 z=0 的训练（对抗者）里。** |
| **用了之后还剩什么没解决** | (1) 没有人在"带隐变量的 RMA / GRAM 类策略"上量过"强度范围加宽"对无扰动跟踪的代价，也没量过对门控 α 的校准有什么影响（α 的 δ、β 取自训练范围内验证集方差的分位数，GRAM 正文，p.4 附近，已读）。范围一变，δ、β 都变。(2) 即使 ID 范围放宽，z=0 若仍只靠对抗外力训练，退回点依旧不抗变弱，H2 不会消失。(3) 在力矩上限（死区不可见）上，加宽范围能让策略"学会预留余量"，但不能让它"知道自己被截断了"。 |
| 读法 | Xie 已读全文；GRAM 已读相关章节；其余仅题录 |

#### 族 b：在线辨识 / 执行器模型 / 真实到仿真

| 项 | 内容 |
|---|---|
| 代表论文 | ① PACE：Bjelonic 等，IJRR，DOI 10.1177/02783649261459628，arXiv 2509.06342（正式发表，已读相关章节）。② Adapt：Wu 等，DAI'23，DOI 10.1145/3627676.3627686，arXiv 2312.17606（正式发表，已读正文）。③ 卡 P_2025_liu_gruftc（Liu RA-L 2025）。④ 卡 P_2026_sgcpg（SG-CPG，arXiv 2609.25687，预印本）。⑤ 仅题录：Hwangbo 等 2019 执行器网络（Sci. Robot. 4(26)，DOI 10.1126/scirobotics.aau5872，经 Xie p.6 与 2609.13289 p.2 的转述）。 |
| 需要什么 | PACE：每台机器人约 20 秒空中编码器数据（PACE p.20，Discussion）；Adapt / SG-CPG：训练时知道故障程度作为特权信息，学生从历史里推断 |
| 效果证据 | PACE：摘要写 "demonstrating reliable policy transfer without randomization of dynamic parameters"（p.1）。Adapt：只对单关节 degradation rate ∈ [0,1]；真机 A1 上把电流输出衰减来模拟，基线 Single Policy 与 MLP 在 rate ≥ 0.9 时失败，Adapt 通过转移重心切到三腿支撑步态完成（p.7、p.8）。SG-CPG（卡）：仿真 95% 力量损失仍可小跑；真机 28/29 次存活，但故障靠夹位置误差模拟、严重度手工设定。Liu（卡）：逐关节力矩保留率，1–2 关节，NMPC+WBC。 |
| 已知局限 | PACE 辨识的是**固定的标称**动力学，且 "we do not include saturation limits as free parameters in the identification"（p.8）；能量模型明说 "it does not explicitly model iron losses, inverter switching losses, temperature-dependent resistance, battery dynamics"（p.10）。Adapt 是 12 个单关节教师蒸馏，只处理一个关节。SG-CPG 单关节、严重度给定；力矩上限故障在未触顶前不可见（卡 p.4）。 |
| 怎么用到 GRAM / Go2-W | GRAM 的教师本来就吃特权信息（真实 DR 参数），已经站在 Adapt / SG-CPG 的位置；PACE 思路可用于把 Go2-W 的标称强度、Kp 标定准，但"变弱"是漂移，不是标定误差。 |
| **用了之后还剩什么没解决** | (1) **全部 16 个电机同时、同比例变弱**没有人做：Adapt、SG-CPG、Liu 都是"一个或两个关节"。(2) 估对之后"怎么办"：这些工作都用同一策略 + 估计值，没有看"估计很准也救不回来"的区间。**我们的数据正是这一区间**（强度 0.4 以下，教师真值也只有 0.84 → 0.4 时 K1 教师 0.40）。(3) 力矩上限类变弱，估计本身要等触顶才可观测（SG-CPG 的死区）。(4) 没有一篇在 16 电机轮腿上做。 |
| 读法 | PACE 已读相关章节；Adapt 已读全文（附录 B/C 扫读）；Liu、SG-CPG 为已有卡片（已读全文）；执行器网络仅题录 |

#### 族 c：热 / 电池 / 能量感知的运动

| 项 | 内容 |
|---|---|
| 代表论文 | ① Segas 等 "From Temperature-Limited to Battery-Limited Legged Locomotion"，arXiv 2611.22231（Go2，预印本，投稿 IEEE；已读全文）。② Wan 等 2605.27046（残差策略，A1，已读摘要 + 引言）。③ Qian 等 2603.01631（A1，温度导数的 CBF 奖励；本组未打开，细节经 2611.22231 p.2 转述，仅题录）。④ 2609.13289 引用的 "[22] models battery voltage dynamics within the control loop"（p.2，原文未查，仅题录）。 |
| 需要什么 | 电机热模型（2611：13 节点集总 RC，22 个参数，两条 4 小时跑数据拟合）；训练时奖励里加"预测渐近温度"项；策略不观测温度 |
| 效果证据 | 2611：5 kg 载荷、1 m/s，基线 19 分钟热关机，热感知策略 174 分钟耗尽电池，最热电机低于关机阈值 14 °C；功率 142 W 对 244 W（p.6）；代价是楼梯速度误差增加 18–19%（p.6）。2605：A1 载 3 kg，13 分钟以上对基线约 5 分钟过热（摘要）。 |
| 已知局限 | 这些处理的是"**发热是慢变量，用奖励让策略平时就少用力**"。2611 自己写："thermal time constants exceed the credit-assignment horizon of reinforcement learning by orders of magnitude"（p.1），所以它刻意让策略不看温度。2605 / 2603 的相关工作评述（经 2611 p.2）：温度项会让策略"tends to adopt conservative walking postures even when motor temperatures are low"。2611 未来工作才提到 governor（p.7）。 |
| 怎么用到 GRAM / Go2-W | 热模型的数学（Go2 参数表在 2611 Table II）可直接用来给"强度/力矩上限随温度下降"的曲线定量，使我们的扫描有物理依据；2611 的奖励思路可作为"平时省力"的基线（对比我们的"变弱后才退回"）。2611 p.1 还提到 Go2-W 实机长距离导航中热量集中在髋关节（Matsuzawa 等，2606.21387，经转述，仅题录）。 |
| **用了之后还剩什么没解决** | (1) 热感知策略是**预防性**的（让温度到不了降额点），不处理"已经变弱后的实时行为调整"；它的评测里电机没有真的变弱。(2) 没有一篇把"降额后的力矩上限"当作策略要在线适应的扰动。(3) 电池电压下降主要缩小**高速时**的力矩-转速包络（2609.13289 的精细模型思路），不是均匀缩放；我们的"强度 × s"是简化代理。(4) Go2-W 的轮电机与腿电机的热/电池特性未知。 |
| 读法 | 2611 已读全文；2605 已读摘要；2603、2606.21387 仅题录 |

#### 族 d：能力感知的指令整形（参考调节器 / 指令调节器 / 优雅降级）

| 项 | 内容 |
|---|---|
| 代表论文 | ① Garone, Di Cairano, Kolmanovsky 综述，Automatica 75:306–328（2017），DOI 10.1016/j.automatica.2016.08.013（正式发表；读的是 MERL 开放预印本 TR2016-102；已读相关章节）。② Hosseinzadeh, Kolmanovsky, Baruah, Sinopoli "Reference Governor-Based Fault-Tolerant Constrained Control"，arXiv 2107.08457（预印本，已读正文，证明未读）。③ 起源（仅题录，来自 2107.08457 参考文献表）：Bemporad 1998 IEEE TAC "Reference governor for constrained nonlinear systems"；Gilbert & Kolmanovsky 1999 CDC。④ 足式里最近的类比：Tao 等 2609.13289 的 ACS（RA-L 录用，已读相关章节），及卡 SG-CPG 的"幅度门"（弱腿缩短步幅）。 |
| 需要什么 | 参考调节器需要一个**已知模型 + 约束集**（"最大输出可容许集"），在线选一个能满足约束的修改后指令；故障后要换模型（Hosseinzadeh 用多模型估计器 MMAE 判断模式） |
| 效果证据 | 综述定义（p.3）："the reference governor is an add-on scheme for enforcing pointwise-in-time state and control constraints by modifying the reference command to a well-designed (for small signals) closed-loop system"。故障场景（§4.4，MERL 版 p.21）："after the occurrence of a fault (e.g. the loss of an actuator), a system is not able to achieve the same nominal performance that it had before the fault occurrence"，所以需要"改指令"而不只是"改控制器"。Hosseinzadeh：波音 747 垂尾失效，加探测目标后模式识别正确率 98.7%/100%（Table 1，p.12）。**这些是线性系统的仿真**。 |
| 已知局限 | 综述 §6.3（MERL 版 p.27）自己列为开放问题："a non-conservative application of reference governors to systems with uncertain parameters being estimated online remains an area to be further explored"；以及 "the infeasibility typically occurs as a result of the mismatch between the assumed model and the actual system response"（governor 会"挂起"）。Hosseinzadeh 假设线性、模型已知、"we assume that sensors are not affected by the faults"（p.3 邻近），两个模式之间"gap 为 1"（p.10）才好识别。ACS（2609.13289）是**训练时**对指令采样的约束："ACS dynamically constrains the command neighborhood relative to the robot's instantaneous velocity"（p.1），不是部署时的调节器。 |
| 怎么用到 GRAM / Go2-W | 概念可借：把"当前能力"作为约束，部署时把 vx、vy、wz 乘一个比例或加速度上限。但 Go2-W 策略是黑箱，没有可解析的"可容许集"。可行的版本是**学出来的**：用估计出的能力 s（或 GRAM 的 α / 教师价值）查一张"指令缩放表"，或把"能力"作为策略输入、训练时让指令范围随能力缩小（ACS 的思路反用）。 |
| **用了之后还剩什么没解决** | (1) 在**黑箱 RL 策略 + 在线估计的能力**上做指令调节，综述自己说是开放的（p.27）。(2) 哪个指令（vx、vy、wz）该降多少、降到什么程度存活率回升，在轮腿上没有数据；我们的偏航数据（卡片 7）暗示不同指令分量对能力的敏感度不同。(3) "降速"在任务层面有成本；没有任何工作量化"为变弱付出的任务成本 vs 存活提升"。(4) 2611 把"根据模型实时预测调速度的 governor"写成未来工作（p.7）：说明在足式里这是空的，也说明有人已经想到。 |
| 读法 | 综述已读相关章节（引言、§4.4、§6.3）；2107.08457 已读正文；2609.13289 已读相关章节；起源两篇仅题录 |

#### 族 e：姿态 / 步态 / 轮驱动以降低力矩需求

| 项 | 内容 |
|---|---|
| 代表论文 | ① 2611.22231（已读全文）：热奖励让身体"高"：直腿承重降低小腿力矩。② Adapt 2312.17606（已读）：变弱后策略把重心移到远离故障腿的位置，形成三腿支撑（p.7）。③ 卡 SG-CPG：幅度门缩短弱腿步幅。④ 轮足：ATRos arXiv 2510.09980（研讨会稿，仅题录，检索摘要称滚动在平地比抬腿省功率）；2601.10723 "Energy-Efficient Omnidirectional Locomotion for Wheeled Quadrupeds via Predictive Energy-Aware Nominal Gait Selection"（IROS 2025，检索摘要称按预测功率选步态，最多省 35%，仅题录）。 |
| 需要什么 | 奖励里的力矩 / 功率项，或步态选择器 |
| 效果证据 | 2611：基线 "crouched"、热策略 "level and upright"（p.6）；原文 "body height is unnecessary because supporting weight on straighter legs lowers calf torque, so a high-body stance emerges on its own"（p.5）。 |
| 已知局限 | 都是**平时就低力矩**的风格，评测里电机不变弱。轮足的省功率结果是能量意义上的（平地），不是"力矩上限降到 0.4 之后还能站得住"。 |
| 怎么用到 GRAM / Go2-W | 我们的环境**没有默认姿态奖励、没有站立环境**；策略的站姿是自由的。**判断：**这既是机会（有自由度可以让它蹲或抬高）也是风险（没有人约束它在变弱后换姿态）。轮子在平地上承担了更多水平推进力，理论上能降低腿关节负担，但轮电机本身也在变弱。数据里没有。 |
| **用了之后还剩什么没解决** | (1) 没有人测过"变弱到 0.4–0.5 时，换姿态 / 换步态 / 让轮多出力"能把膝点推多远。(2) Go2-W 策略此刻用的是哪种姿态与轮腿分工，我们没有统计（可以从现有 npz 看关节角与力矩）。(3) 换姿态需要策略知道"该换了"，即需要能力信号（回到族 b/d）。 |
| 读法 | 2611、Adapt 已读；其余仅题录（含检索摘要） |

#### 族 f：增益调度 / 自适应 PD / 执行器"有效性损失"的自适应控制（飞机文献）

| 项 | 内容 |
|---|---|
| 代表论文 | ① Tao & Joshi "Direct Adaptive Control of Systems with Actuator Failures: State of the Art and Continuing Challenges"（NASA NTRS 20080033124，会议论文；已读相关章节）。② Liu & Crespo "Adaptive Control Allocation in the Presence of Actuator Failures"（NASA NTRS 20110009999；已读摘要，摘要称在 "uncertain loss of effectiveness" 下保证闭环稳定与渐近跟踪）。③ 综述 2206.05596（检索摘要称乘性故障 = diagonal matrix 建模；仅题录）。 |
| 需要什么 | 线性（或可线性化）模型；匹配条件；足够的执行器冗余 |
| 效果证据 | "reduced effectiveness" 被写成 u = (I − ρ)v，ρ 对角、各元素 ∈ (0,1]（原文数学符号在文本中丢失，页 p.6）；Tao & Joshi 摘要："Adaptive control designs can be shown to effectively handle uncertain actuator failures without explicit failure detection"（p.1）。 |
| 已知局限 | "A certain degree of redundancy is necessary to accomplish failure compensation"（p.1）；matching condition 难满足；饱和与速率限制要另行处理："The actuators (control surfaces and engines) have finite response times, as well as magnitude and rate limits, that should be taken into account by the adaptive control schemes"（p.19，列为开放问题）。 |
| 怎么用到 GRAM / Go2-W | 概念：**均匀损失**（所有电机乘同一个 ρ）在线性理论里等于输入增益 B 变成 ρB，自适应律可以补偿"变弱"。但补偿 = 把指令放大。**判断：**这只在**未饱和**时有效；而我们的膝点正是需求力矩超过变弱后的能力上限的地方，放大指令不会再有帮助。这是族 f 和族 d（降需求）的分界线。 |
| **用了之后还剩什么没解决** | (1) 理论针对线性/低维；12–16 关节的接触动力学系统没有稳定性结论。(2) 变弱 + 饱和同时存在时，理论上只能"降需求"，即回到参考调节器。(3) 我们不需要推导定理，只需把"增益补偿 + 降需求"作为两个杠杆去区分膝点前后各自起什么作用。 |
| 读法 | Tao & Joshi 已读相关章节（引言、§III 乘性失效、§VI 挑战、结论）；Liu & Crespo 已读摘要；2206.05596 仅题录 |

#### 族 g：力矩上限感知的 RL（约束 / 动作空间限幅）

| 项 | 内容 |
|---|---|
| 代表论文 | ① Shin 等 "Actuator-Constrained Reinforcement Learning for High-Speed Quadrupedal Locomotion"，arXiv 2312.17507（后发于 IEEE RA Magazine，据检索结果；已读相关章节）。② Tao 等 2609.13289（RA-L 录用；已读相关章节）。③ 仅题录：CaT "Constraints as Terminations"，arXiv 2403.18765（预印本，本组未读）。④ 卡 SG-CPG 的 ceiling 故障（把力矩上限降为 (1 − α)·L_j）。 |
| 需要什么 | 电机的转矩-转速区域（规格书）；仿真里对超出的指令做限幅 |
| 效果证据 | 2312.17507：用线性不等式把不可行的力矩指令截到可行域，"This effectively clips the infeasible area in the real world to a feasible range for torque commands"（p.1）；45 kg 机器人跑到 6.5 m/s。2609.13289：精细执行器模型 + ACS，13.2 m/s；摘要 "show that ACS improves robustness without sacrificing performance"（p.1）。 |
| 已知局限 | 限幅边界是**固定的、来自规格书**的；策略不知道边界会变。2609.13289 消融里去掉精细包络模型后稳定性指标变差，说明"边界错了策略会利用非物理区"。没有一篇让边界在测试时变小。 |
| 怎么用到 GRAM / Go2-W | Isaac Lab 里"力矩上限乘 s"的随机化可直接做；关键是要把 s 作为训练的随机变量，让教师看到 s，让学生从历史推断 s。（这就是 SG-CPG 的 ceiling 设置，只是 SG-CPG 是单关节。） |
| **用了之后还剩什么没解决** | (1) 上限变化下的在线适应（学生推断 s）在**全身统一缩放**上没有人做。(2) 死区不可见性：未触顶时历史里没有 s 的信息，学生估不出；这决定了"力矩上限"和"强度缩放"能否用同一个解法。 |
| 读法 | 2312.17507、2609.13289 已读相关章节；CaT 仅题录 |



### A.5 #2 侧向力（草稿 G2）

> 主编者注：本表里按 0.55 m 轮距算的侧翻力（约 101 N）与本地 URDF 推出的轮距约 0.28 m（约 68–75 N）不一致，以正文 §2.2 为准，待学生确认（TODO §6.3）。


说明：「用了之后还剩什么」是本表最重要的一列。证据数字都带页码；页码为 txt 页。

| 方法族 | 代表论文（含最新；含足式以外） | 需要什么 | 效果证据（数字 + 页） | 已知局限 | 怎么用到 GRAM / Go2-W | **用了之后还剩什么没解决** | 读法 |
|---|---|---|---|---|---|---|---|
| **A. 对抗 / 推力课程、H∞ 式训练** | Learning H-Infinity Locomotion Control（[2404.14405](https://arxiv.org/abs/2404.14405)，预印本，Aliengo/A1，对抗力 ≤100 N，冲击 150 N，见 prior-art §3.3）；本次新读：RecoverFormer（[2604.22911](https://arxiv.org/abs/2604.22911)，预印本，G1 人形，侧向 180 N 冲击）；Racing 论文训练时加"随机冲击力和速度扰动"（2606.26313 p4） | 仿真里能施力；对抗器要训练（多一个网络，训练成本约 ×1.5–2）；无需特权观测到部署 | RecoverFormer 开阔地恢复成功率 50/100/150/200/250/300 N = 100/100/85/79/68/68%（p4，Table I）；H∞：见 prior-art，只给图 | 力是"推一下"，不是"持续拉"；按方向分别测的很少；对抗器常把力集中在最脆弱方向，却不保证方向覆盖 | 把 GRAM 现有的对抗推力在**侧向持续力**上加时长（5–20 s）和方向分层课程（侧向 / 前后向各自升课程）；5% 时间改成 15–25% | 课程只改变"见没见过"，**改变不了平台翻倒几何**（F_tip 上限）。若 F_tip≈55–74 N，则课程到 60 N 以上必然边际递减；还需要策略学会"主动改变几何"（见 H 行） | RecoverFormer 已读摘要+相关章节；H∞ 见 prior-art 已读全文（本代理未重读） |
| **B. 外力估计 + 柔顺 / 阻抗、扰动观测器** | FACET（[2505.06883](https://arxiv.org/abs/2505.06883)）、HAC-LOCO（[2507.02447](https://arxiv.org/abs/2507.02447)）、2506.00472、PACE（2611.27061）均足式，见 prior-art；**轮足**：Machines 14(5):568（DOI 10.3390/machines14050568，开放获取，2026，Crossref 摘要）：四足轮足、无力传感器、从本体历史里对比学习外力表征；2609.13779（轮足末端力估计，仅摘要） | 力估计头（我们的 GRAM 隐变量本来就是这个角色）；柔顺需要把力映射成速度 / 位姿偏移 | Machines：外扰下**侧向线速度跟踪误差** 0.2421 → 0.1319 m/s（摘要）；足式 FACET 实机拉 100 N（prior-art） | 柔顺 = 让出位置，对**持续力**意味着一直漂；对轮足侧向"让出"= 轮子侧滑，可能反而触发 trip（见 §1 判断）；Machines 的指标是速度误差不是存活，且全文无法下载（403） | GRAM 的隐变量 z 已隐含外力估计；可加一个**显式力估计头**（侧向力 N 的回归，用特权信号监督），既可当门控输入，也可当方向感知控制器的触发 | 估到力之后"怎么响应"仍没解决：让出会侧滑、顶住会翻。**估计≠控制**；GRAM 的门控本来就用不确定性，这里新增的是"力的方向和大小"作为门控特征 | Machines 已读摘要（Crossref）；FACET/HAC 见 prior-art 已读全文 |
| **C. 方向感知响应：偏航对准、切换滚行/迈步** | SAC-Loco（[2509.23223](https://arxiv.org/abs/2509.23223)，Go2，2026-03 v2）：偏航对准力方向，"converting lateral disturbances into longitudinal ones"（p4）；2601.10723（预印本，Go1 轮足）：学习式在"驱动 / 小跑"间切换；AWARE（[2604.23761](https://arxiv.org/abs/2604.23761)，预印本，M20 轮足）：侧向闪避用迈步，前向用滚行 | 力方向估计（或观测）；偏航对准需要能快速转向（Go2-W 无转向轮，只能差速：Racing 论文 p1–2） | 2601.10723 Table III（p6）：vy 指令在 [−1,1]、推 0.7 m/s，无切换/无步态基线 26.5%，"Ours w/o switching" 57.6%，完整方法 91.7%；SAC-Loco 的 yaw 对准消融见 prior-art | 2601.10723 的"侧向"是**指令**方向而非推力方向，且推力是速度扰动 ≤0.9 m/s，量级远小于我们的 3–4 m/s；SAC-Loco 无轮；AWARE 无推力评测 | 两种用法：(1) 观测到侧向力后偏航对准（Go2-W 差速转，转的过程中侧向力仍在）；(2) 侧向时把轮子抬起 / 切到迈步而不是被轮侧摩擦"卡死"。需要先有"迈步 / 滚动"两种模式（GRAM 目前一种混合） | 偏航对准要**时间**：持续力下转 90° 的 0.5–1 s 内已经在翻；冲量情形来不及。转的时候轮侧受力与翻倒的矛盾没人测过。切换模式要不要显式的模式信号也未解决 | 2601.10723、AWARE 已读相关章节；SAC-Loco 已读相关章节（本次重读 p4、p7）|
| **D. 模型法推扰恢复：捕获点、落脚点调整、迈步** | Chen 等 Quadruped Capturability（[2201.11928](https://arxiv.org/abs/2201.11928)，预印本，Mini Cheetah）；CPG lateral stepping（[1711.07044](https://arxiv.org/abs/1711.07044)，2017，Runner 四足，有侧向髋）；人形：Egle 等 cross-over stepping（[2411.01000](https://arxiv.org/abs/2411.01000)，RL 调落脚区和步时）；2611.04357（轮腿 MHE+MPC，只矢状面，仅摘要） | 状态估计（质心速度）；摆腿空间；对四足要有足够的侧向摆腿范围 | Chen：恢复区域随步态与冲击时刻变化，前向最大可拒 "about 2.5 m/s" 对 "up to about 6 m/s"（p21）；比基线可拒冲击"twice ... on average"（p21）；CPG：侧向冲击 160 N → 340 N（p7，仿真）；Egle：人形 800 N × 0.1 s 侧推恢复（p1 图 1） | 全是**迈步**机制；轮足的轮子着地时迈步 = 抬轮；实机常远低于仿真（Chen p26：仿真能拒 2 m/s 侧向，硬件"never achieve this number"） | 把"迈步"变成 Go2-W 的第二模式：检测到大侧向速度 / 力时把下风侧一条腿的轮抬起、向外落地扩大支撑；RL 可学，不需模型 | Go2-W 腿的摆幅与质量比 Mini Cheetah 差；抬一条腿等于少一个轮支撑 = 横滚更不稳；**迈步在轮足上是否有利没有人测**；训练时要有"迈步"奖励或课程，GRAM 没有 | Chen 已读相关章节；CPG 已读相关章节；Egle、2611.04357 已读摘要 |
| **E. 车辆防侧翻：负载转移率 LTR、主动防倾** | Racing a Wheeled Quadruped（[2606.26313](https://arxiv.org/abs/2606.26313)，AVEC'26 录用，**Go2-W 实机**）；SUV 防侧翻 LTR + 时延补偿（PLOS One 2025，PMC12121908，开放获取）；Solmaz 等鲁棒防侧翻控制（ACC 2007，仅题录） | LTR 需要左右轮垂直力（仿真里是特权量，实机需估计）；执行器：差动刹车 / 主动转向 / 主动防倾杆；Go2-W 用腿作主动悬架 | Racing：平均 LTR 最多降 44%，峰值侧向加速度 1.64 → 1.98 m/s²（+21.3%）（p5，Table 1，10 圈）；PLOS：LTR 估计相对误差 2.7%，预测提前量 0.2 s 内误差 ≤3.3%，触发阈值 0.8–0.85（§3–5） | 都是**自身转弯**引起的侧向加速度（可预测、渐变），不是外部突加冲量；Racing 的侧向加速度只有 ~2 m/s²，远小于我们的"冲量 4 m/s"；SUV 用差动刹车，Go2-W 没有对应执行器 | (1) 把 LTR（仿真特权量）加成 critic 观测与奖励项（|LTR|>0.8 惩罚），**提前**于摔倒给梯度；(2) 评测里用 LTR 峰值作"差一点翻"的软指标，比存活率信息量大；(3) 学 Racing 的做法，腿作主动防倾：往力的上风侧**偏移质心 / 倾斜车身** | LTR 只是"代理量 + 诊断"，不告诉策略往哪边动；LTR 在实机上要估计（轮垂直力不可直接测）；对外部冲量没有"预测"可用（冲量是突发的，PLOS 的 0.2 s 提前量在这里不成立） | Racing 已读全文；PLOS 已读相关章节（HTML 无页码，按 §）；Solmaz 仅题录 |
| **F. 人形 / 双足侧向推扰** | RecoverFormer（G1，2604.22911）；Egle 等（2411.01000）；2611.04204（iLQR-MPC 人形，左右耐推 175 N 对 80 N，prior-art）；Poddar 等（[2603.08619](https://arxiv.org/abs/2603.08619)，H1-2，一个 RL 策略含踝 / 髋 / 迈步策略，恢复率 93.4%，仅搜索摘要） | 迈步 + 手臂 + 躯干动作；人形有"踝—髋—迈步"三级策略 | 见 D、A 行 | 机构完全不同（有脚、可交叉腿） | 只有**思路**可借：分级响应（小扰动用姿态、大扰动用迈步），GRAM 的三模式门控本来就是分级的 | 同 D | 部分已读摘要 |
| **G. 奖励 / 观测改动** | PALo（[2503.04462](https://arxiv.org/abs/2503.04462)，姿态感知运动，仅题录）；Racing 的奖励含"轮接地丢失惩罚、偏离直立惩罚"（p4）；LocoWM 低层奖励含接触正则（2609.39179 p4） | 仅改奖励 / 观测 | Racing 未做该项消融；本代理**未找到**"加横滚角速度 / LTR 奖励项使侧向存活率提高"的受控消融 | 无受控证据 | 加：侧向"|LTR|>0.8"惩罚、横滚角速度惩罚、轮离地惩罚（与 robot_lab 的"4 轮着地 +0.1"同类） | 奖励只塑造行为，不加力矩或几何；也有副作用（惩罚太大，策略学会"不动"） | 仅题录 + Racing 已读 |
| **H. 形态 / 站姿：降低重心、加宽站距、偏移质心、辅助支撑** | Racing（腿不对称伸缩作防倾，p1）；ANYmal prongs（[2002.10552](https://arxiv.org/abs/2002.10552)，Smallest Unrejectable Force，扩大接地支撑，仅摘要+方法段）；Chen（落脚点与步态时刻决定可拒区域，p21） | 腿关节范围：外展（abduction）角、膝角；不需额外传感器 | Racing：靠膝关节不对称产生防倾力矩，LTR −44%（p5）；prongs：SUF 随支撑点距离增大（p3）| 都是静态 / 准静态；Racing 的"倾斜"来自可预测的离心力 | **最直接**：策略的"默认站姿"改为较低、较宽（外展角更大）；并让策略在检测到侧向力时主动**向上风侧偏移质心 / 抬高上风侧、降低下风侧**。F_tip = m·g·d/h 里，d（质心到下风侧接地线距离）可增大、h 可降低 | 站姿变宽会损失速度 / 通行性（窄门、楼梯）；对冲量（<0.3 s）来不及靠慢速几何变化；Go2-W 外展关节力矩有限（未核） | Racing 已读全文；prongs 已读摘要+方法段 |



### A.6 #6 边走边转（新线索）（草稿 G6）


说明：**"剩下什么"**列是最重要的一列，写的是用了这个方法之后，我们这个 gap 还留下的具体问题。

| 方法族 | 代表论文（含最新） | 需要什么 | 效果证据（数字 + 页码） | 已知局限 | 怎么用到 GRAM / Go2-W | **用了之后还剩什么没解决** | 读法 |
|---|---|---|---|---|---|---|---|
| A1 指令空间：联合分布 / 网格自适应课程 | Margolis 等 Rapid Locomotion（arXiv 2205.02824，预印本，原文页面未核正式发表状态）；Walk These Ways（2212.03238，同一方法，p5） | 在 (vx, wz) 平面上维护每格的采样概率，按跟踪奖励放大 | 网格课程比"盒子课程"覆盖更大的指令面积（command area，p5–6）；Mini Cheetah 最高偏航 5.7 rad/s（p6）。原文：独立采样会"frequently generate infeasible high-speed tasks"（p6） | 平台是四足，足端可以迈步转向；没有轮、没有差速。没有给"组合指令比单轴差多少"的单个数字 | 把 GRAM 的 vx、wz 采样改成 (vx, wz) 联合网格；配合朝向控制换成直接 wz 指令 | **只改了"练什么"，没解决"轮式差速打滑本身难"**。且 GRAM 的鲁棒潜变量 z=0 对组合指令是否有害，这条方法不回答。也不知道 Go2-W 的 (vx, wz) 可行边界是多少 | 已读全文（§I、§III-D、§IV-A） |
| A2 指令空间：宽范围 + 均匀 + 高频重采样 | Lee 等 Sci. Robot. 2024（arXiv 2405.01792，已正式发表，DOI 10.1126/scirobotics.adi9641） | 把 wz 范围放宽（±1.5），按需重采样 | yaw ±1.5，vx [-2.5,2.5]，vy ±1.2，每步 0.005 概率重采样（p14）；只报线速度误差 | 不报偏航误差，不报组合；不是消融 | 我们 ±1 偏窄；但**只放宽范围不改变组合稀少问题** | 没人量化过"盒子采样下 vx 大且 wz 大的角落占多少训练样本、跟踪多差" | 已读全文（方法 + 补充材料低层部分） |
| A3 指令空间：Go2-W 实机策略的做法 | Matsuzawa 等 2606.21387（预印本，v2，2026-11-13） | 窄偏航范围 | 平地策略 vx ±1.0，vy ±0.5，**wz ±0.5**（Table 7，p30）；粗糙地形策略 wz ±1.0 | 不报 wz 跟踪误差，Fig.7 只有 vx（p15） | 说明社区做法：Go2-W 实机策略本来就把偏航范围压窄 | 这是"回避"不是"解决"；没有人给出 Go2-W 在大 wz 下的能力数字 | 已读全文（相关节） |
| B 奖励设计：权重与核 | Lee 2024：yaw 核 exp(-2e²)（p18）；2601.10723：线 / 横各权重 2、yaw 权重 3，核 exp(-4e²)（p4）；Matsuzawa：平地策略线 2.0 / 角 1.0（Table 3，p11）；WTW：yaw 权重 0.01 vs 线 0.02（p4） | 调权重与核宽 | **没有论文做消融**：各家权重不同，但没有"yaw 权重 ×2 → 组合误差降多少"的数字 | 权重互相不可比（核宽不同） | 把 yaw 权重提到 ≥ 线速度，或核收紧到 exp(-err²/0.1) | 即使权重调对，**轮差速打滑造成的偏差仍在**；且 GRAM 的 z=0 鲁棒目标对权重敏感性未知 | 已读全文（奖励表） |
| B' 多头评论家 / 梯度冲突 | GCR-PPO（arXiv 2509.14816，预印本）：多头 critic，任务梯度优先于正则项 | 把"任务跟踪"与"正则项"分头算价值，冲突时投影 | 13 个 IsaacLab 任务平均 +4.6% SPC；Velocity-Rough-G1 +3.47%（p=0.022）；**Velocity-Rough-Unitree-Go2 −1.37%（p=0.043，显著变差）**（p5–6） | 评测的是 IsaacLab 标准速度任务，不是轮足偏航；Go2 上反而更差 | 概念上对应"鲁棒项压住转向项"（H4）；可作诊断而非解法 | 没有证据说明它能修轮足转向；Go2 结果是负的 | 已读摘要 + 结果节 |
| C1 运动学先验（差速 / ICR） | 2601.10723（轮式四足，预印本，Go1 改装）：名义轮速 v_wheel = −(vx − d·ωcmd)/R（式 3，p3）作为 RL 残差基线；经典 ICR 运动学 2006.04335（p1：ICR 运动学"only valid in low dynamics"）；2402.18065（skid-steer 高速转弯角速度预测误差突增，p6） | 把差速公式当作动作先验 | 2601.10723：去掉名义轮速后偏航 / 前向跟踪误差明显变大（Fig.5，p5，文中为定性描述，我没读到具体倍数） | 在 Go1 改装机上；每个指令单独测（p5）；ICR 模型在高速失效 | 在 Go2-W 的动作里加"差速先验"，策略只学残差，可能降低对"转向"的学习难度 | 先验只在低速成立；**打滑、载荷转移导致的高速偏差仍需策略自己补**；GRAM 的潜变量能不能感知"打滑系数"不明 | 已读全文（2601.10723）；其余已读摘要 + 相关段 |
| C2 轮腿协调：抬腿换步 / 髋偏航转向 | Go2-W 厂商控制器转弯时抬脚（2606.21387 §7.1.2，p27）；Matsuzawa 平地策略周期抬脚；FLORES（2507.22345）加髋偏航转向机构（仅搜索摘要）；Bjelonic 等（1909.07193，RA-L 2020）非转向轮 + 在线轨迹优化，假设"无侧滑"（p1、p4，已读摘要 + 片段） | 允许腿参与转向 | 2606.21387：厂商控制器转弯时抬脚使髋关节角回正（p27） | 没有量化"抬脚转向 vs 纯差速转向"的误差 | GRAM 动作本来包含腿位置，理论上能学到；**但训练里没有任何奖励鼓励抬脚** | 不知道 GRAM 现在转向是靠纯差速还是在抬脚；这可从日志直接看（轮接触率） | 已读全文（2606.21387 相关节）；其余已读摘要 |
| D 车辆偏航稳定 / 力矩矢量 / 载荷转移 | 2606.26313（MPC + RL，AVEC'26，录用）；Taherian 等 2103.14892（RL 调力矩矢量参数，低摩擦 / 高速仍稳，p1，已读摘要） | 车辆动力学模型或参数自适应 | 2606.26313：主动侧倾使峰值侧向加速度 1.64→1.98 m/s²（+21.3%），平均 LTR 最多降 44%（p5）；**低层 RL 策略只交付了 0.76 的偏航力矩（p5）** | 用的是自行车模型 + 侧倾；对象是"赛车式"纯轮驱动站姿，不是步态；没有对比不同训练方法 | 提供"物理上 yaw 本来就难交付"的实证；可以借"偏航力矩交付率"这一指标 | 这是**诊断量**，不是 GRAM 的解法；不比较 GRAM 与 DR | 已读全文（2606.26313） |
| E 步态 / 技能条件策略 | Walk These Ways（2212.03238）；2601.10723 在偏航时学出"轮驱动 → 小跑"切换（p6） | 行为参数输入 | 2601.10723：偏航时自动切换为小跑，主要靠腿（p6，定性） | 没有"哪种步态转向更好"的数字 | 给 GRAM 加步态 / 轮腿模式输入 | 工作量大；不确定 Go2-W 转向最优是轮还是腿 | 已读全文（2601.10723）；WTW 已读片段 |
| F 生物力学：动物转弯策略 | 速度依赖的转弯策略（bioRxiv 2026，计算建模）：低速躯干弯曲、中速侧向力、高速肢体侧移；山羊 90° 转弯（SICB 摘要）；敏捷犬外腿控制水平面转动 | — | 仅搜索摘要 | 全文未读（bioRxiv 与 PMC 对自动下载返回 403 / 验证页，未绕过）| 只能作为"转弯方式随速度切换"的类比 | 与 GRAM 距离远 | 仅题录（搜索摘要） |
| G 评测：怎么测曲线运动 | Margolis：vx–wz 平面的"command area"（在误差阈值内能跟踪的指令面积，p5–7）；2601.10723：每个指令单独测（p5）；Lee / Matsuzawa：只报 vx（p15）；2606.26313：交叉路径误差 CTE + LTR（p5） | 固定指令网格 | command area 是唯一把"组合"放进指标的 | 没有"路径曲率 / 横向误差 vs 速度"的统一标准 | **我们的评测工具可以直接做 vx × wz 固定网格，画 command area** | 这条是最便宜的第一步，但它回答"差多少"，不回答"为什么" | 已读全文（Margolis） |



### A.7 #7 零指令站姿漂移（新线索）（草稿 G7）


（"效果证据"只写我读到的数字；找不到数字的明确写"无数字"。）

| 方法族 | 代表论文（含最新与源头） | 需要什么 | 效果证据（数字 + 页码） | 已知局限 | 怎么用到 GRAM / Go2-W | **用了之后还剩什么没解决** | 读法 |
|---|---|---|---|---|---|---|---|
| **(a) 零指令 / stand-still 奖励 + 站立环境采样** | Ji et al. 2022, arXiv 2202.05481（10% 轨迹零指令，p3）；Thibault et al. 2024, arXiv 2407.05148（站立时 −0.5·Σ\|q−q_default\|，仅当归一化指令 < 0.1，p2）；van Marum et al. 2024, arXiv 2404.19173（不加显式站立项，靠已有项隐式奖励站立，p5）；robot_lab / Isaac Lab `rel_standing_envs`（代码） | 在指令采样里加站立环境 + 一项奖励 | 2404.19173 p6–7：旋转 30 s 的 xy 漂移图（RL 控制器显著小于厂家控制器，后者最大约 2 m）；**文字里没有零指令站立漂移的数值**。2202.05481、2407.05148 只给权重/比例，**无站立效果数字** | 这些论文都没做"站立不动 N 秒的漂移/关节偏离"的消融；2309.16683 p7 反过来提醒：惩罚项太多会让策略"学会站着不动"（对速度跟踪不利） | 加站立环境（如 2%→5–10%）+ 零指令关节偏离项（只拉腿，已有 robot_lab 实现） | ① 轮子蠕动没被约束（robot_lab 的 stand_still 不含轮子）；② 站立环境加进去后，对抗推力训练的"鲁棒隐变量 z=0"是否仍有效没人测过；③ 没有数字证明"够用" | 2404.19173 已读全文（p1–8）；2202.05481、2407.05148、2309.16683 已读相关段 |
| **(b) 默认姿态 / 关节偏离正则 + 对称损失** | SayTap 2306.07580（髋关节偏离 −0.03，搜索摘要）；CARO 2608.24217（站立项 L1(q−q_default)，−0.05，表 p9）；robot_lab（关节偏离 −1、对称 −0.05） | 一项奖励；对称需要左右关节配对 | 无消融数字（我读到的几篇都只列权重） | 默认姿态奖励在**行走时**会限制步态，需要用"指令门控"（只在指令≈0 时生效，robot_lab 就是这样） | 加门控的关节偏离项 | 能把 12 个腿关节拉回默认，但拉力大小与站立时的扰动（轮子推着机身走）怎么平衡没数据 | CARO、SayTap 仅读搜索摘要（**仅题录级**，权重值来自搜索摘要，需核对）|
| **(c) 指令条件化站立 / 模式指示** | Margolis & Agrawal, Walk These Ways, arXiv 2212.03238（步频是指令的一部分；"减速到静止"仍在小跑，p8）；Kim et al. 2025, arXiv 2409.15780（指令范数 < 0.2 触发站立模式指示，p4）；van Marum 2404.19173（反对显式双脚着地奖励，p5） | 观测里加站立模式位；或把"站立"作为指令维度 | 2409.15780 无站立数字（读了 stand-mode 段，p4） | 加模式位 = 改观测维度，要重训；WTW 没有真正的站立（小跑停下） | 在观测里加 1 位"站立指示"，指令 < 阈值时置 1 | 同样没有数字；且 GRAM 的编码器输入要不要含这一位、对 α 门有何影响，都没人做 | 2409.15780、2212.03238 已读相关段 |
| **(d) 混合站立/行走：独立站立技能、模式切换** | Li et al. 2024/25（IJRR），arXiv 2401.16889（Cassie：站立作为技能，单策略在站立与其他技能间过渡，p9；站立训练**不加外推扰动**，p12）；van Marum 2404.19173（p2：多数 RL 控制器没有原生站立，要么原地踏步，要么另训独立站立控制器）；Peng et al. 2025, arXiv 2505.20619（单策略步态条件，站立/行走/跑；摘要+搜索结果） | 额外的站立技能阶段，或第二个策略 + 切换逻辑 | 2401.16889 p20 图 11：只练站立的策略被推出支撑区会摔，站立+行走联合训练的更稳（图，定性，无数字） | 切换要调启发式（2404.19173 p2）；2401.16889 p33：加新技能有灾难性遗忘 | 站立阶段用独立策略（如一个小的站立 PD/MLP），指令≈0 时切过去 | GRAM 的三种模式（robust / adaptive / 混合）与站立策略如何切；切换瞬间的姿态跳变；站立策略自己的稳健性（推力、质量变化）没人解决 | 2401.16889 已读相关章节（p9–12、15–16、20–21）；2505.20619 仅读搜索结果 |
| **(e) 轮子蠕动：位置保持 / 制动 / 速度死区** | **没找到**足式-轮式 RL 论文专门处理零指令轮子蠕动（见 §5 "没找到"）。最近的：Song et al. 2025, arXiv 2507.22345（轮腿 PPO，轮速+关节位置输出，高度项在运动时关闭；无站立实验）；ATRos 2510.09980（混合行走-驱动，无站立）；Ollie 轮腿平衡（Frontiers 2022，非 RL，把速度调节到零，仅搜索摘要）；robot_lab Go2-W（轮速惩罚权重 0） | 可能要：零指令时给轮子加位置保持项（Kp>0 的位置模式）、或轮速平方惩罚、或死区 | **无数字**（没有任何论文报告 Go2-W 类的零指令轮子漂移距离） | 这一族在文献里几乎空白 | 候选：零指令时轮子目标速度强制置 0 的外环、或加轮速惩罚（只在 \|cmd\|<ε 时） | 全部没解决，且没有现成方法可抄 | 2507.22345 已读相关段（p4）；其他仅题录 |
| **(f) 稳态误差 / 积分作用 / 内模原理** | Weber, Schenke, Wallscheid 2022, arXiv 2201.13331（IASA：策略输出加积分状态，DDPG；p1、p3）；Wang & Zheng 2024, arXiv 2402.09075（把误差积分放进奖励，仅搜索摘要）；Li 2401.16889 p10（位置奖励项是"指令对时间积分"得到的位置，作用类似积分）；经典 PI / 内模原理（教科书，未查） | 加一个积分状态到观测或动作，改奖励 | 2201.13331 p9 表 II：稳态奖励 SEC -0.0273 vs 标准 DDPG -0.0528 vs PI -0.0276（取平均 20 次）；摘要"最多降 52%"；p10 "超过 38%" | 只在电机控制/电网上验证，**没有足式**；p10 自述需要硬件验证；积分饱和（要抗积分饱和） | 在观测里加"机身姿态误差的积分"或在动作里加每关节积分项（需重训） | 积分作用只纠正**被测量**的误差；若漂移来自"零空间"（关节组合变化但高度不变）或轮子在滚，积分的目标量要选对；训练中"积分状态"在随机指令切换下的行为没人研究；足式零指令积分作用**没有数字** | 2201.13331 已读全文（p1–3、9–10）；2402.09075 仅搜索摘要 |
| **(g) 估计器 / 隐变量在无激励时漂移；持续激励** | Rohrs et al. 1985（卡 NC_1985_rohrs_adaptive）；Physical AI 综述 2610.27045（p40：持续激励定义 (2.28)，"保持恒定姿态的机器人可能调节得很好，却几乎学不到惯性耦合"，p40；p171："历史必须…足够有信息"）；Yadav et al. 2026, arXiv 2606.09640（假设持续激励才保证参数有界，p9–10）；Li 2401.16889 p15（RMA 学生在**零指令**下反而快速前走） | 对估计器：在静止时加入微扰、或冻结估计、或加泄漏/投影（σ-修正）；对策略：训练里让编码器见过大量静止历史 | **有一条直接数字之外的直接观察**：2401.16889 p15 文字（RMA 零指令走得"fast speed"）+ p16 图 8（零速度下速度误差柱状图，定性，**文字里没有数值**） | 综述是二手来源；Yadav 2026 是机器人动力学在线适应，不是 RL 编码器；没有论文研究"RL 历史编码器在站立时的隐变量轨迹" | 评估：记录零指令下 z 与 α 的 60 s 轨迹；若漂移→考虑训练时加站立历史、或冻结 z | **关键空白**：没有论文分析过"history encoder 在静止（没有激励）时的行为"。这是唯一和 GRAM 方法本体直接相关的研究空间 | 2610.27045 已读相关节（p40、p171）；2606.09640 已读相关段（p9–10）；Rohrs 见卡 |
| **(h) 平滑 / Lipschitz 正则** | Mysore et al. 2021, CAPS, arXiv 2012.06644（时间+空间平滑，p1–2：无人机功耗降近 80%，平滑度提升 96%）；Chen et al. 2024/25, LCP, arXiv 2410.11825（梯度惩罚，输出平滑；表 p6） | 在损失里加项；LCP 只要几行代码 | 都是抖动/功耗指标，**没有零指令漂移指标** | 平滑≠保持姿态：一个平滑的策略可以平滑地漂走 | 可以降低零指令下的抖动，对"慢漂移"无效 | 慢漂移（低频、单向）几乎肯定不被它们解决 | CAPS、LCP 已读摘要+指标段 |

注：2506.08416 等其他"站立"论文只在搜索结果里出现，未收入表中。


