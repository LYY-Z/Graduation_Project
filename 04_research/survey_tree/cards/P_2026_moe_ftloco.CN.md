# 2026｜Mixture-of-Experts RL for Fault-Tolerant Legged Locomotion
- 作者与单位：Giulio Turrisi, Ozan Pali, Luca Oneto, Claudio Semini。前两位和 Semini 在意大利技术研究院 IIT 动态足式系统实验室；Oneto 在热那亚大学 DIBRIS（PDF p.1）。
- 出处与状态：arXiv 2606.25965v2 [cs.RO]，2026-06-30（p.1 页边戳）。PDF 没有会议行；摘要提到面向行星探索等"计算受限平台"。预印本。
- 链接：arXiv 2606.25965；代码地址在摘要里给出：github.com/iit-DLSLab/fault-locomotion-isaaclab（p.1，URL 在提取文本中被换行拆开，写法以 PDF 为准）。
- 全文获取：已读全文（arXiv PDF v2，共 7 页：正文 1-7，其中参考文献在 p.7；提取文本末尾的"第 8 页"为空）。注意：旧核查表说"PDF 无法解析、未读到正文"，本次文本可读，已逐页读完。
- 本卡读法：全部 7 页逐页精读（篇幅短）。

## 1. 一句话做了什么（白话）
给 Unitree Go2 做"按故障类型分专家"的 RL 行走策略：一个共享编码器后面接 K 个专家子网络，每个专家对应一种故障情形（没故障、一条腿坏、两条后腿坏…）；一个神经网络故障检测器（估计）输出"现在是哪种故障"，用它直接 one-hot 选一个专家出力，不用学习式路由。论文声称比同规模单体 PPO 策略好，网络缩小后也更能保持性能。

## 2. 故障模型
- 故障类型：**论文没有说明故障在仿真里怎么实现**（锁死？零力矩？力矩上限降低？）。全文出现的说法只有 "failure"、"fault"、"deactivated"（p.6）、"disabled"（p.5）。查了 "lock"、"zero torque"、"free"、"torque limit"、"gain"，没有相关定义。→ 故障类型"未说明"。
- 哪些关节/腿：腿级。"A leg li is considered failed whenever at least one of its actuated joints experiences a fault."（§III，p.5）；实际评测的是整条腿失效：
  - No Fail；LF Fail（左前腿）；LH Fail（左后腿）；LH+RH Fail（两条后腿同时）（p.5）。
  - 作者用左右对称来省略右侧：右前≈左前、右后≈左后（p.5，引用 [22]）。
- 单故障还是多故障：有一个"两条后腿同时失效"的情形；但只有四个预设情形，没有"一条前腿+一条后腿"等其他组合；没有逐关节的细分。
- 严重度范围：**没有严重度**，故障是二元的（健康/失效）。
- 注入时间：仿真里何时注入**未说明**；实机中途切换：先无故障 → 关闭两条后腿 → 恢复 → 再让左后腿失效（p.6），所以实机故障是在运行中途发生的；Fig. 2 说检测网络"queried with stacked proprioceptive information"（p.2）。
- 训练与测试是否一致：论文只测了训练时用的四类情形，**没有任何未见故障的测试**（查了 "unseen"、"generaliz"：0 处）。专家数 K 等于预设情形数（约 4：16,384 环境 / 约 4,096 个智能体每情形，p.7）。

## 3. 机器人与实验
- 平台：Unitree Go2（p.4）。仿真：IsaacLab，训练和评测都在其中（p.4）。带高度图的粗糙地形（Fig. 1、Fig. 3）。
- 实机：一次演示序列（p.6）：摇杆指令在岩石地形走（No Fail）→ 两条后腿关闭，只用前腿在平地走回起点 → 全部恢复 → 左后腿失效，三腿走同一岩石地形。读者被指向补充视频。**没有试验次数、没有成功率、没有统计**。
- 仿真统计：Fig. 4 是 8,192 台机器人的累计回合奖励小提琴图；Fig. 5 比较 Large/Medium/Small 三种 actor（[128]x3 / [64]x3 / [32]x3 的 MLP；critic 固定为 [128]x3，p.6）。**种子数未报告**；评测指标只有累计回合奖励，**没有存活率、跟踪误差、跌倒率**。
- 论文自身的小不一致：Fig. 3 的图注列 "No Fail, LF Fail, RH Fail, and LH+RH Fail"（p.5），而正文列表和实机段写的是 LH Fail（p.5、p.6）。

## 4. 故障如何被检测/表示
- 有没有估计器：有。故障检测网络 f_fault，输入与状态估计网络相同的"堆叠观测历史"，输出对故障条件的类别分布，用来选专家（§II-C，p.4）。训练参考了 RMA："Following the approach of RMA [20], we formulate the actuator fault identification process as a supervised learning problem."（p.4）
- 输入给策略/专家选择的是真值还是估计？部署时是**估计值**（分类器输出），论文的关键设定是：
  - "Unlike classical MoE approaches, which learn a routing function, our method leverages fault information provided by the diagnostic subsystem to perform explicit expert selection."（§II-A，p.3）
  - "In our setting, however, the diagnosed failure mode k is estimated by the fault-detection module, as described in Sec. II-C. Therefore, the corresponding expert can be directly activated through a simpler one-hot selection mechanism."（p.3）
  - 门控 = 诊断输出（一个硬 one-hot），**不是**学出来的路由，也不是软权重。
- 但论文同时承认："A key assumption of the proposed framework is the availability of information about the current actuator failure condition. While this information can be directly accessed in simulation, real robotic systems may require dedicated mechanisms to identify hardware degradations and actuator malfunctions during operation."（p.4）。训练时检测网络用仿真真值标签做交叉熵监督，"trained concurrently with the locomotion policy"（p.4）。
- 训练/评测时到底用真值标签还是检测网络输出来选专家：**论文没有写清**。方法段只写"diagnosed failure mode k is estimated by the fault-detection module"，没有说训练 rollout 与 Fig. 4-5 评测用哪个。实机上检测网络是否在运行也没明说（p.6 只说"deactivated"）。
- 类别形式：类别（情形标签），无连续严重度。损失写成逐类二元交叉熵（式 11），而文字称"categorical distribution"（p.4）；二者写法不一致，是论文自己的小瑕疵。
- 检测精度、检测延迟：**没有任何数字**（查了 "accuracy"、"delay"，0 处）。
- 误诊 / 估错 / 延迟注入实验（T17）：**没有**（p.1-7，查了 "misdiag"、"false"、"noise"、"delay"，均为 0 处）。没有测试"专家选错"会怎样。
- 能不能处理未见故障：不能，也没有测试。专家数随预设情形线性增长，作者承认扩大故障数需要更多环境或参数共享（p.7）。

## 5. 作者声称的贡献与主要结果（原文引用）
- 摘要："we propose a fault-aware modular control architecture that explicitly leverages fault-diagnosis information to activate specialized control experts associated with distinct actuator failure modes."（p.1）
- 贡献一："We propose a fault-aware Mixture-of-Experts policy for robust fault recovery in legged locomotion, leveraging explicit expert specialization conditioned on diagnosed actuator failures."（p.2；原文贡献项前有项目符号）
- 结果（p.5-6，用语均为定性）：无故障时 MoE 与单体策略相当；故障越严重优势越明显，两条后腿同时失效时优势最大；网络缩小后 MoE 的 Small 版性能约等于单体 Large 版（p.6）。
- 奖励是否随故障改变：有。奖励项按失效腿数 n_f 开关（表 I，p.4；§III，p.5）："body-height and orientation objectives are emphasized when sufficient support contacts are available, while they are disabled in the case of two-leg failures"。一条腿失效时加"CoM 支撑多边形"奖励，把质心移向健康腿的支撑区域（p.5）。速度跟踪与偏航跟踪奖励对所有 n_f 都开（表 I）。
- 命令降级：**没有**。速度指令 v_des、w_des 始终是策略输入（式 2，p.3），论文没有因故障降低指令的设计；奖励规格降级（上一条）是训练规格而非运行时改指令。
- 方法分类（论文自己的章节）：§II-A Fault-Aware Mixture of Experts；§II-B State Estimation（并行学习的速度估计，p.3-4）；§II-C Faults Detection（p.4）；§III Results（A 仿真，B 实机）；§IV Conclusions and Limitations。

## 6. 作者承认的局限与未来方向（原文引用）
- p.7（§IV）："Since the expert networks do not share all parameters, the resulting policy-gradient estimates are noisier than those of a monolithic baseline."
- p.7："While this was sufficient for the fault scenarios considered in this work, the sample efficiency of the proposed approach is expected to decrease as the number of experts increases. Consequently, scaling the architecture to a larger number of fault conditions may require either additional simulation environments or more sophisticated parameter-sharing strategies among experts."（→ L15、L3：故障情形多了怎么办）
- 作者没有写：诊断误差的影响、未见故障、实机统计、轮足/冗余。"future work" 字样：只出现在 "foundation for future research"（p.2 的代码发布句）和上面的扩展建议；没有独立的未来方向段。
- 代码：摘要给出 GitHub 地址，p.2 写 "Finally, we release the code associated with this work to provide the community with a reproducible baseline for comparison and a foundation for future research."；**权重是否发布论文未写**（查了 "weights"、"checkpoint"）。旧记录说"发布的 Go2 权重用真值故障标签"，本次无法从论文核实。

## 6b. 专项检索（pdftotext 文本，含参考文献；p. = PDF 页）
| 关键词组 | 命中数 | 文本里怎么说 |
|---|---|---|
| redundan* / over-actuat* | 1 | 仅 "avoiding redundant evaluations arising from the inherent symmetries"（p.5），不是技术用法 |
| control allocation / effectiveness matrix | 0（"effectiveness" 2 次，普通用语） | 未提及；p.3 仅有一句 "redistributing support forces" 作为动机，"a robot affected by a single-leg failure must redistribute the load among the remaining healthy limbs and adapt its gait accordingly"（p.3），没有显式机制 |
| actuator fault / failure / lock / stuck | fault 72，fail* 65，lock 0，stuck 0 | 见第 2 节：故障实现方式未写 |
| wheel* / wheeled-legged / rover | 1 | 仅 "particularly when compared with wheeled systems"（p.1，引言里与足式比较行星探索） |
| legged / quadruped / locomotion | 约 84 | 全篇四足 |
| diagnosab* / isolab* / detectab* / identifiab* | 0（"diagnos*" 9 次，"identif*" 5 次，指诊断模块本身） | 未做可诊断性分析 |
| false alarm / misdiagnos* / delay | 0 | 未提及 |
| RL / learning-based | PPO、RL 约 18 | 单体 PPO 为基线（p.2） |

## 7. 与"轮足机器人上利用轮-腿冗余的执行器故障容错"的重叠
| 项目 | 论文事实（页码） | 判断（主编者可改） |
|---|---|---|
| 平台是否轮足 | 否，Go2 四足；仅引言一次提到 "wheeled systems"（p.1） | 同厂家平台，但没有轮 |
| 是否利用异类执行器冗余 | 否；腿间重分配只作为动机一句话（p.3）；专家是通过 RL 隐式学出 | 与"轮顶腿/腿顶轮"无关 |
| 故障类型重叠 | 腿级失效，实现方式未写；无严重度（p.5） | 不能与轮足的力矩上限/锁死对比，信息不足 |
| 检测/表示方式 | 神经分类器输出类别 → one-hot 选专家（p.3-4）；无延迟/精度数字 | 与 T8 的"硬切换"一致；不能回答诊断出错时怎么办 |
| 降级或命令改写 | 无命令改写；奖励规格随 n_f 切换（p.4-5） | 训练期规格降级，运行时不改指令 |
| 评测指标 | 累计回合奖励（小提琴图，8,192 台）；无存活率（p.6）；实机只有演示（p.6） | 评测较弱，难作为定量对照 |
| 开源代码与权重 | 代码地址给出（p.1），权重未提 | 代码可用于复现基线 |

## 8. 迁移核查表（`_neighbor_transfer_check.CN.md`）相关格子
- **T1 主动容错：显式 FDI + 重构/切换**：原表写"MoE-RL：按诊断结果激活专家（预印本）"。全文确认：诊断网络 → one-hot 激活专家（p.3-4）；但诊断的精度、延迟均未报告，训练/评测用真值还是估计值也未写清（p.3-4）。
- **T3 控制分配分层**：原表未列 MoE。全文：无分配层；腿间力重分配只在 p.3 作为动机叙述，没有机制（"allocat" 0 处）。
- **T4 执行器效率/健康参数的显式在线估计**：原表未列 MoE。全文：故障是类别而非连续健康度（p.4）；无严重度估计。
- **T6 降级与优先级**：原表写"两腿故障时关闭机身高度和姿态奖励，是训练规格降级 [PDF 未读到]"。全文确认并补充：p.5 "body-height and orientation objectives ... are disabled in the case of two-leg failures"；表 I（p.4）里"base height"仅在 n_f<2 生效，速度和偏航跟踪奖励全程生效；因此速度指令没有降级。n_f=1 时增加 CoM 支撑多边形奖励（p.5）。（表 I 里"base pitch orientation"一行的比较符号在提取文本中丢失，未作断言。）
- **T8 多模型/控制器库切换**：原表写"MoE-RL：按诊断结果门控专家（预印本）"。全文确认：硬 one-hot（p.3），不是似然加权；专家与共享编码器同在一个网络内，运行时只计算选中专家（式 6，p.3）。因此属于"硬切换"，不是 MMAE/IMM。
- **T17 对 FDI 延迟或误诊鲁棒**：原表写"仓库记录：MoE 发布的 Go2 权重用真值故障标签"，并说 PDF 未读到。全文：论文本身未讨论权重；p.3-4 说专家由"estimated"故障信息激活，p.4 又承认真实系统需要专门机制；没有任何误诊/延迟/噪声实验（0 处命中）。T17 判定"检索未见"成立。
- **T18 容错评测指标**：原表写"MoE：按故障腿数分档"。全文：按四个预设情形分档，指标是累计奖励小提琴图；没有存活率或严重度曲线（p.6）。
- L15 多故障/故障种类扩展：作者自述 "scaling the architecture to a larger number of fault conditions may require ..."（p.7）。

## 9. 可信度标注
- 版本：arXiv v2（2026-06-30），7 页，全文逐页读过；公式、希腊字母在提取中丢失，引文避开了这些位置。
- 未能核实：故障在仿真中的具体实现；训练/评测中专家选择用真值还是检测网络输出；实机是否运行检测网络；表 I 里个别比较符号；权重是否发布；Fig. 3 的图内文字。
- 论文内部的不一致已在第 3-4 节标出（Fig. 3 的 RH/LH 标签；类别分布与二元交叉熵的写法）。
- 本卡没有读图像本身，只读了图注与正文。
