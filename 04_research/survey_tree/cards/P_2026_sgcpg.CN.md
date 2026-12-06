# 2026｜SG-CPG: Severity-Gated Central Pattern Generators for Adaptive Quadruped Locomotion under Continuous Actuator Degradation
- 作者与单位：Adarsh Kumar Kosta（博士生）、Kaushik Roy；普渡大学电气与计算机工程系（PDF p.1）。
- 出处与状态：arXiv 2609.25687v1 [cs.RO]，2026-09-22（p.1 页边戳）。PDF 没有会议行，预印本。
- 链接：arXiv 2609.25687。
- 全文获取：已读全文（arXiv PDF v1，共 8 页：正文 1-7，p.7 末尾为结论，p.8 为结论末段+参考文献）。
- 本卡读法：全文逐页精读（方法、实验、硬件全部读过）；参考文献只扫了容错相关条目。

## 1. 一句话做了什么（白话）
不把故障当成"好/坏"二选一，而是当成"力气掉了多少"的连续量（严重度 α∈[0,1)）。在一个冻结的健康 CPG（中枢模式发生器，一种让腿按节律摆动的振荡器）策略上加两个"随严重度打开的门"：残差门让四条腿一起重新协调；幅度门缩短弱腿的步幅，让它少受力。严重度为 0 时两个门都关，等价于原来的健康策略。仿真里 95% 力量损失还能小跑；真机 Go2 上 28/29 次存活，但故障是**用夹位置误差模拟的**、严重度是**手工设定的**。

## 2. 故障模型
- 故障类型：两种"连续退化"机制（§III-B，p.4）：
  - ceiling（力矩上限下降）：PD 增益不变，力矩限幅降为 (1-α)·L_j；仿真里缩放整个直流电机转矩-转速包络。作者强调这会产生"死区"：
    "While the PD demand stays within the lowered limit the joint moves exactly as a healthy one would, so the fault sits in a dead band that proprioception cannot see, which is why ceiling carries our main results."（p.4）
  - gain（增益下降）：PD 输出乘 (1-α)，等于 FT-Net 的有效性模型（p.4）。
  - 锁死：**未使用**。故障向量里有 12 个"lock flag"，但 "twelve lock flags that stay zero in this work"（p.4）。零力矩/自由摆也不是单独类型（α→0.99 近似）。严重度上限 0.99（p.4）。
- 哪些关节：12 个腿关节（髋/大腿/小腿 × 4 腿）都扫；每个训练 episode 只削弱**一个**关节（"weakens one uniformly drawn joint"，p.5）；论文范围声明："a severity-gated CPG controller for quadruped locomotion with a single weakened joint over flat ground"（p.2）。
- 单故障还是多故障：**只有单关节**。作者在相关工作里写："Unlike FT-CPG, which detects concurrent faults within one leg online, SG-CPG is evaluated with the severity of a single weakened joint provided as true or hand-set information."（p.3）
- 严重度范围：训练时从"该关节开始起作用的最小值"到 0.99 均匀采样（p.5）；直线评测扫 α=0,0.1,…,0.9,0.95,0.97,0.99；全向评测 0,0.3,0.5,0.7,0.8,0.9,0.95,0.99（p.5）。硬件上限约 0.93（p.7）。
- 注入时间：训练 episode 在前 3 s 内的某一时刻、固定严重度（p.5）；评测从 4 s 开始（"Each cell weakens one joint to a fixed severity from 4s"，p.5），起点和注入时刻有抖动。严重度在 episode 内是常数，不是连续变化的过程（尽管标题叫 continuous degradation，指的是"严重度取值连续"）。
- 训练与测试差别：训练残差在无随机化（SG-CPG）或有摩擦/质量/推力随机化（ZBLV 版）下进行（p.5、表 II）；测试加了摩擦、载荷、增益、关节速度噪声、推力的单项扰动（表 III，p.5）。

## 3. 机器人与实验
- 平台：Unitree Go2（p.1、p.5）。仿真：Isaac Lab，平地，20 s episode，100 Hz 策略、1 kHz 物理（p.5）。
- 统计：评测表述为 "Each arm is one training seed, run with its mean action in three repeats per cell from random phases."（p.5）。即**每个设置只有 1 个训练种子**，每格 3 次重复；直线扫描图 4 是 36 个 episode / 严重度（p.6），表 III 为每格 40 个 episode（p.5）。指标：存活率、速度跟踪误差、运输代价（CoT）、力矩限幅比例、机身倾斜。
- 实机（§VI，p.7）：Go2，用"夹位置误差"模拟力矩上限，因为"the motor command has no torque-limit field"；故障关节是前腿小腿（正文）。严重度为手工设定。前向 20 次、转向 9 次，α=0.85–0.93，前向摔 1/20，转向摔 0/9（总计 28/29 存活，摘要 p.1）；α≥0.95 摔倒频繁（表 V，p.7）。另外还做了大腿 α=0.80 的 4 次（4/4 站稳；去掉残差则两次倾倒，p.7）和"仅幅度门"对比。
- 仿真→实机还需要"匹配执行器模型"重训：没有重训时，后右腿小腿指令的 8 Hz 以上功率占比从 0.08 升到 0.61，前进速度由 0.27 降到 0.13 m/s；用匹配模型重训后回到 0.05、0.28 m/s（p.7）。
- 论文自身不一致：Table V 标题写 "ceiling fault with severity ... on FL calf"（p.7），正文与 Fig. 1、Fig. 5 写的是前右（FR）小腿；表 III 又写 FL/RR 小腿（p.5）。

## 4. 故障如何被检测/表示
- 有没有估计器：有，但**不在主闭环里**。策略观测里有故障向量 Z（24 维：12 个 lock flag 恒为 0 + 12 个严重度）（p.4）。
  - 训练和仿真评测：严重度是"oracle"（仿真真值）："It is trained with PPO on the simulator's true (oracle) severity in four arms that cross both mechanisms with the two healthy bases"（p.4）。
  - 硬件：手工设定（Fig. 2 标注 "true (sim) / hand-set (HW)"，p.3）；"On hardware, severity is hand-set and the torque ceiling is approximated by clamping position error."（p.2）
  - 估计器：作为单独研究，另训并比较了解析估计（窗口内峰值力矩）与 CNN-30、Transformer-10、MLP-30、MLP-1（§III-E，p.4；表 IV，p.6）。
- 严重度是在线估计还是给定？**给定（真值/手工）**；估计器是附带分析，只在少量替换实验里接入闭环。
- 表示：连续（逐关节严重度 α∈[0,1)）；另有 lock 标志（未用）。预测头还输出方差："12 lock logits (BCE) with 12 severity means and log-variances (-NLL)"（p.4）。
- 检测延迟：**没有"检测延迟"数字**（查了 "delay"，0 处）。估计器用 30 步窗口（p.4）。
- 有没有错误/噪声/延迟的故障估计实验（T17）？**部分有，但不是系统实验**（p.6，§V-D）：
  - 仿真：把解析估计的严重度替换真值，三轴调度下"costs the flown ceiling arm nothing until its hardest rear-right condition, where it keeps 80%, and the gain arm only its front-left level, at 70%"（p.6）。
  - 实机（一例）："Yet the estimate averages 0.363 and 0.385 against the true 0.85 and reads 0.10 on the eleven healthy joints, so the policy walked on a severity far milder than the one applied."（p.6），接着："The estimate is therefore usable in the loop without being accurate, though at gd = 0.25 the residual has little authority to misapply."（p.6）
  - 也就是说有一次"估值严重偏低+健康关节误报 0.10"的真机运行，策略仍然走起来，但作者自己解释是因为残差门只开到 0.25、权限小；**策略没有在错误估计上训练，也没有系统扫描估计误差、噪声或延迟**。
  - 估计器自身缺陷（原文）："On healthy joints, however, the analytic estimator fails by reading any lightly loaded joint as weak."（p.6）；表 IV 里解析估计在健康关节的 MAE≈0.62（ceiling 与 gain 两列）。
- 可观测性：作者专门指出 ceiling 故障在力矩未触顶时"看不见"（p.2、p.4、p.6），并说明缩短弱腿步幅会减少可用于估计的激励（p.2）——对"诊断需要探测动作"这一点有明确陈述。

## 5. 作者声称的贡献与主要结果（原文引用）
- 摘要："Our simulations on a Unitree Go2 show that SG-CPG maintains a trot gait with 100% survival across an omnidirectional command schedule under 95% joint strength loss while tracking commands within 8%."（p.1）（正文 p.5 的细节：同一 α=0.95 下"flown pair"为 100%，ZBLV 对为 87.5–91.7%；α=0.99 降到 37.5–54.2%/22.9–35.4%。）
- 摘要："On a real Go2, SG-CPG survives 28 of 29 forward and turning trials with up to 93% calf torque degradation."（p.1）
- 动机："The response should scale continuously with remaining actuator strength rather than switch between discrete fault modes"（p.2）
- 消融（p.6）："the weakened joint's median clip fraction rises from 4.4% for SG-CPG to 13.6% for A1 and 26.3% for A2"（ceiling、α=0.8；A1=无严重度观测，A2=无幅度门）。"Only the severity observation costs survival."（p.6）
- 评测提醒（作者自己）："so straight-line tests overstate what a weakened robot can do"（p.5）
- 命令/目标降级：**没有改指令**。速度指令一律 0.5 m/s（直线）或表中时间表（p.5），跟踪误差照常测量；幅度门缩短的是**弱腿的足端扫幅**（式 7，p.4），属于"降低对该执行器的需求"，不是降低任务指令。
- 奖励是否因故障改变：有。残差策略 π_d 的奖励"drops the height and tilt penalties used by ... and alone receives a stride-amplitude bonus"（§IV-A，p.5），即故障残差的奖励与健康基策略不同；故障触发时才启用残差。
- 方法分类（论文自己的章节）：§II 相关工作 A CPG 运动、B 容错运动、C 隐式适应与残差策略；§III 方法 A CPG 形式、B 严重度（两种机制）、C 门控残差组合、D 严重度→幅度门、E 严重度估计；§IV 实验设置；§V 结果 A-E；§VI 硬件。表 I（p.2）把 SG-CPG 与 Ren、FT-CPG、FT-Net、DreamFLEX 在"是否 CPG、是否分级、故障模型、故障输入"四项上对比。

## 6. 作者承认的局限与未来方向（原文引用）
- **没有专门的局限段或未来方向段**：查了 "limit"（只有力矩限幅等技术用法）、"future"（0 处）；结论（p.7-8）只有总结。下面是散见于正文的、作者自己写出的范围与限制：
  - 范围："a severity-gated CPG controller for quadruped locomotion with a single weakened joint over flat ground"（p.2）。
  - 严重度来源："SG-CPG is evaluated with the severity of a single weakened joint provided as true or hand-set information."（p.3）
  - 估计器局限（见第 4 节 p.6）："the analytic estimator fails by reading any lightly loaded joint as weak."
  - 硬件局限："so hardware severities are milder than simulated ones."（p.7）；"frequent falls leave only survival to report."（p.7，α>0.93）
  - 测试覆盖：表 III 的单项扰动测试没有覆盖硬件故障所在的小腿："The robot's fault sits on the front-right calf, which this grid does not test, so neither calf-specific failure should be read as a limit of the hardware runs."（p.6）
  - 抗扰脆弱点（表 III，p.5）：加载 +5 kg 时 "ceiling without base velocity falls in every front-left episode"；增益 ×0.65 时 RR 小腿只存活 8/40（ceiling），载荷 +7 kg 时 17/40。
- 未来方向：**未见**。
- 代码/权重：**未见任何发布声明**（查了 "code"、"github"、"release"、"weights"）。

## 6b. 专项检索（pdftotext 文本，含参考文献；p. = PDF 页）
| 关键词组 | 命中数 | 文本里怎么说 |
|---|---|---|
| redundan* / over-actuat* | 0 | 未提及 |
| control allocation / effectiveness matrix | 0（"effectiveness" 1 次） | 未提及分配层；"redistribut" 只在引言里描述狗跛行时把负载分到其余腿（p.1）；残差让其余三腿重新协调（p.2）是隐式的 |
| actuator fault / failure / lock / stuck | fault 59，fail* 12，lock 6，stuck 0 | 见第 2 节；锁死只在相关工作和 lock flag（恒 0）里出现 |
| wheel* / wheeled-legged / rover | 0 | 未提及 |
| legged / quadruped / walking / locomotion | 约 73（p.8 的参考文献占大头） | 全篇四足（并从动物行走借鉴） |
| diagnosab* / isolab* / detectab* / identifiab* | "observab*" 4 次；其余 0 | 可观测性有论述（死区，p.2、p.4、p.6）；没有"可诊断性/可隔离性"形式分析 |
| false alarm / misdiagnos* / delay | 0 | 未提及；但有"估值偏低、健康关节误报 0.10"的一次实机观察（p.6） |
| learning-based / RL FTC | RL/PPO 约 13 | PPO 训练残差；FT-Net、DreamFLEX、FT-CPG 等作为对比（p.2-3） |

## 7. 与"轮足机器人上利用轮-腿冗余的执行器故障容错"的重叠
| 项目 | 论文事实（页码） | 判断（主编者可改） |
|---|---|---|
| 平台是否轮足 | 否，Go2 四足（p.5）；"wheel" 0 次 | 同机型但没有轮 |
| 是否利用异类执行器冗余 | 否；残差让"其余三条腿"重新协调（p.2），幅度门减轻弱腿（p.4）；无异类执行器 | 思路有"弱腿减负+他腿补偿"，可类比，但不是轮-腿冗余 |
| 故障类型重叠 | ceiling（力矩上限降）与 gain（增益降），单关节，连续严重度 0–0.99（p.4-5）；不含锁死（lock flag 恒 0，p.4） | 与"力矩上限下降/增益下降"类型直接对应；是三篇里最接近"连续严重度"的 |
| 检测/表示方式 | 策略读逐关节连续严重度；仿真是真值、硬件是手工设定（p.3-4）；估计器是旁路分析（表 IV） | 闭环里没有真正的在线估计；估计器误差的影响只做了小范围替换测试（p.6） |
| 降级或命令改写 | 不改命令；幅度门缩短弱腿步幅（p.4） | 与 T6"主动放弃目标"不同：这里是降低对弱执行器的需求 |
| 评测指标 | 存活率、跟踪误差/指令、CoT、限幅比例、倾斜；每设置 1 个训练种子×3 重复；表 V 给硬件包络（p.5-7） | 种子数少；是三篇中唯一给"严重度—存活"曲线与硬件包络的 |
| 开源代码与权重 | 未见 | — |

## 8. 迁移核查表（`_neighbor_transfer_check.CN.md`）相关格子
- **T1 主动容错：显式 FDI + 重构/切换**：原表未列 SG-CPG。全文：闭环里**没有**在线 FDI；严重度是真值或手工值（p.3-4）；估计器单独评估（表 IV）。不属于"FDI+重构"的学习实例，而属于"故障信息给定、连续调制"。
- **T3 控制分配分层**：原表未列。全文：无分配层，无效率矩阵；有"单一残差让四条腿重新协调 + 幅度门减弱腿负担"（p.2、p.4），是隐式的负载转移。
- **T4 执行器效率的显式在线估计**：原表写"SG-CPG 2609.25687（预印本）：按严重度门控 CPG，Go2 实机，但摘要只说策略接收严重度观测，是否由估计得到未核"。**全文回答：不是在线估计得到的**——仿真用真值，硬件手工设定（p.2、p.3-4）；估计器是单独研究：解析估计在 ceiling 故障关节上 MAE 0.076（表 IV，p.6），但在健康关节 MAE≈0.62，且 gain 机制下两个时序网络略好（p.6）。严重度表示是连续的。
- **T6 降级与优先级**：原表写"SG-CPG 不改命令"。全文确认：速度/偏航指令不变（p.5）；变化的是弱腿足端幅度（式 7，p.4）；另有残差奖励改变（p.5）。
- **T8 多模型/控制器库切换**：原表未列。全文：明确不用切换："rather than a discrete switch to a fault- or limb-specific locomotion policy"（结论，p.7）；单一冻结基策略 + 单一残差（p.3）。
- **T17 对 FDI 延迟或误诊鲁棒**：原表只列 DreamFLEX、MoE、FT-WBC 为"未见"，未列 SG-CPG。全文：**有一个部分例外**——p.6 的替换实验和一次实机"估值 0.363/0.385 对真值 0.85、健康关节读 0.10"仍走起来；但没有训练时注入错误估计，也没有对噪声/延迟/误诊的系统扫描。建议把 T17 的 SG-CPG 单元记为"部分（偶然观察，非设计的鲁棒性实验）"。
- **T18 容错评测指标**：原表写"SG-CPG：95% 力量损失下的存活率和跟踪误差"。全文确认并补充：仿真摘要的"100% 存活"只针对 "flown pair"，ZBLV 对在 α=0.95 为 87.5–91.7%（p.5）；直线评测会高估（p.5）；硬件包络表 V（p.7）；种子数 1。
- 其它：L15 多故障未涉及（单关节，p.2-3）；L10a 有一次偶然观察。

## 9. 可信度标注
- 版本：arXiv v1（2026-09-22），8 页，pdftotext 原始阅读顺序文本逐页读过；公式与希腊字母在提取中丢失，引文避开这些位置（如 α、π），个别含 "gd" 的句子保留了提取文本原样。
- 数字取自正文、表 III–V 与摘要；摘要的"100% survival"与正文的 flown/ZBLV 数字之间需要读者留意（见第 5 节）。
- 未能核实：代码/权重（无声明）；Fig. 4-5 的图内数值；故障关节在表 V 的左右（FL 与 FR 前后不一）。
- 本卡没有读图像，只读了图注与正文。
