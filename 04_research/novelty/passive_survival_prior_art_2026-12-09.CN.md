# 查新：容错通用策略在难故障下"被动存活"（停车/趴靠不走）是否已有人描述

日期：2026-12-08 检索，文件名按 12-09 归档。只列事实，不给建议。

## 怎么查的

- 检索范围：2018–2026，arXiv 为主；用通用网页搜索（约 20 次查询，英文关键词：fault-tolerant / joint failure / actuator power loss / stand still / conservative policy / termination / survival rate 等）。
- 核对方式：18 篇用 arXiv PDF 下载后 `pdftotext` 转文本，全文检索关键词（stand still、stationary、conservative、freez、crawl、drag、kneel、terminat、survival、tracking error、fall 等），再读命中处上下文。这类标"已核对（全文）"。只看了搜索摘要的标"仅摘要片段"。
- 名词：
  - 生存率（survival rate）：回合内没有摔倒或没有触发终止的比例。
  - 终止条件（termination）：训练时哪些情况会让回合提前结束，例如机身触地。
  - 通用策略（generalist）：一个网络覆盖多种故障；专家策略（specialist/teacher）：一个网络只练一种故障。

## 1. 容错/损伤恢复类论文（2022–2026，18 篇）

| # | 标题 | 年份/出处 | arXiv | 一句话 | 报告的指标 | 训练终止条件（原文是否写明） | 是否提到原地不动/冻结/趴下/拖身体等保守行为 | 核对 |
|---|---|---|---|---|---|---|---|---|
| 1 | Saving the Limping: Fault-tolerant Quadruped Locomotion via RL | 2022，arXiv | 2210.00474 | A1，关节锁死，师生框架 | 前向速度（故障前后）、存活时间（%，实机 20 s 上限） | 未写明；奖励里惩罚碰撞 | 有："the robot stalls or falls directly to the ground"（大腿/小腿锁死时）；并写明存活时间均值会被"存活下来就一直活到结束"的个体拉高 | 已核对（全文） |
| 2 | ADAPT: Adaptive Control Strategy for Quadruped Robots in Actuator Degradation Scenarios | 2023，DAI '23 | 2312.17606 | 12 个单故障 teacher 蒸馏成一个 transformer；对比"Single Policy"（一个网络直接练全部故障） | 平均回报、存活时间步 | 只写了按阈值重置退化状态，未写接触终止 | **有，最接近**："when the actuator degradation rate increases to a certain level, the robot gives up its movement ability and prioritizes maintaining its standing state"（用来解释存活时间的波动）；另有故障腿"被拖着走" | 已核对（全文） |
| 3 | Multi-Task Learning of Active Fault-Tolerant Controller for Leg Failures in Quadruped Robots（MT-FTC） | 2024，arXiv | 2402.08996 | Solo8，同腿双关节故障，多任务 | 生存率（摔倒=死亡，撑到最后一步=存活）；速度曲线图；锁死腿触地时长 | 只写"摔倒"判死，接触体未写 | 提到普通/Mix 策略在仿真里"有一定生存率"但锁死腿频繁触地滑动，实机不可用（生存率看不出步态问题） | 已核对（全文） |
| 4 | Learning Quadrupedal Locomotion with Impaired Joints Using Random Joint Masking | 2024 | 2403.00398 | Go1，随机关节屏蔽 + 关节状态估计器 | 前向速度跟踪 RMSE | 未写明 | 基线在关节失效后"loses the locomotion capability and doesn't follow the command at all"；基线翻倒 | 已核对（全文） |
| 5 | UMC: A Unified Approach for Resilient Control of Legged Robots Across Masked Malfunction Training | 2025，arXiv | 2502.03035 | 一个控制器覆盖 8 类损伤 | **离初始位置超过 1–5 个半径单位且未摔的比例** + 单列"failed" | 未写明 | 有："Unlike A1, which can easily remain upright and stable despite finding it difficult to move forward due to damage, humanoid robots …"（四足受损后站得住但走不动） | 已核对（全文） |
| 6 | DreamFLEX: Learning Fault-Aware Quadrupedal Locomotion Controller for Anomaly Situation in Rough Terrains | 2025（检索结果称 ICRA 2025，未亲核） | 2502.05817 | Go1，故障估计与调制网络 | 线速度绝对跟踪误差（ATE），1.0 m/s 命令 10 s | 未写明 | 未提 | 已核对（全文） |
| 7 | AcL: Action Learner for Fault-Tolerant Quadruped Locomotion Control | 2025，arXiv | 2503.21401 | Go2，多个故障 teacher → 单个 student；称"单阶段直接练多故障单网络极难" | 主要是步态展示与实机演示 | 未写明 | 未提原地不动；提到每种故障需不同奖励尺度和奖励类型 | 已核对（全文） |
| 8 | Contrastive Forward Prediction RL for Adaptive Fault-Tolerant Legged Robots | CoRL 2025（PMLR 305） | 无（PMLR） | 前向预测 + 比较器产生预测误差 | 未能查看 | 未能查看 | 未能查看 | 仅摘要片段 |
| 9 | LocoFormer: Generalist Locomotion via Long-context Adaptation | CoRL 2025（PMLR 305） | 2509.23745 | 跨本体通用模型，零样本应对肢体损伤、电机失效 | 未核对 | 未核对 | 摘要称极端情况下会从前几回合的摔倒中学习 | 仅摘要片段 |
| 10 | Beyond Topology: A Morphological Symmetry Graph Representation for Locomotion Policy Learning | 2025/2026，arXiv | 2512.00727 | Go2 不对称关节失效 + G1 | 跟踪误差 | **写明：异常机身接触（abnormal base contact）触发提前终止**；若某种子 16 个环境都在首回合就终止则该种子被剔除 | 未提 | 已核对（全文，部分段落） |
| 11 | TOLEBI: Learning Fault-Tolerant Bipedal Locomotion via Online Status Estimation and Fallibility Rewards | 2026，arXiv | 2602.05596 | 人形 TOCABI，关节锁死/失电，课程 + "易摔"奖励 | **成功率 = 回合持续 ≥20 s**（纯存活定义）；消融里另报速度 RMSE/MBE | 写明：摔倒或自碰撞终止，故障阶段终止惩罚 −100 | 未提原地不动 | 已核对（全文） |
| 12 | FT-WBC: Learning Fault-Tolerant Whole-Body Control for Legged Loco-Manipulation | 2026，arXiv | 2606.24466 | 带臂四足，力矩减弱/锁死 | 生存率 + 工作空间；附录表 11 加前向速度跟踪误差；速度曲线 | 未写明（奖励中有碰撞惩罚） | 有：基线 Robo-Duet"severe tracking collapse and a complete inability to maintain forward progress"；作者称已有容错方法主要针对"fall prevention and velocity-command tracking" | 已核对（全文） |
| 13 | Mixture-of-Experts RL for Fault-Tolerant Legged Locomotion | 2026，arXiv | 2606.25965 | Go2，故障诊断模块选专家 vs 单体 PPO | **只报累计回合奖励分布**（及网络容量消融） | 未写明（奖励有 undesired contact 项） | 有：双腿失效"often forcing the robot to rely on dragging motions while its body remains in contact with the ground"；双腿失效时关闭机身高度/姿态奖励；称单体策略存在"representational interference" | 已核对（全文） |
| 14 | Learning Fault-Tolerant Locomotion with Adaptive Gait Timing | 2026，arXiv | 2608.07328 | 68 kg 四足，失电故障，可学步频 | 线/角速度跟踪误差 + 存活时间（上限 20 s） | **写明：机身/地形碰撞终止**；小腿触地为 undesired contact 惩罚 | 未提；课程规则：速度跟踪奖励达阈值且未终止才加大故障强度 | 已核对（全文） |
| 15 | Evolutionary Gait Reconfiguration in Damaged Legged Robots | 2025，RA-L | 2506.19968 | 非 RL，免训练损伤恢复 | 成功率 | 不适用 | 未提 | 已核对（全文） |
| 16 | X-Loco（人形通用 vs 专家蒸馏，非故障） | 2026，arXiv | 2603.03733 | 3 个专家蒸馏成通用策略 | 成功率（走完 8 m 未摔）、行进距离 | 写明：终止条件与所选专家一致 | 未提原地不动；称多技能单策略受梯度干扰 | 已核对（全文） |
| 17 | Reinforcement Learning with Adaptive Curriculum Dynamics Randomization for Fault-Tolerant Robot Control（ACDR） | 2021，arXiv（早于 2022，列作参考） | 2111.10005 | 随机执行器失效单策略，难→易课程更好 | 平均回报、**行走距离** | 未写明 | **有**：原奖励含常数 +1，"yields a reward of 1 even when the robot falls or remains stationary without walking … likely to lead to a conservative policy"，因此改了奖励 | 已核对（全文） |
| 18 | 轮腿机器人 + 执行器故障 + RL | — | — | 未找到专门论文 | — | — | — | 检索无结果 |

## 2. 速度跟踪 RL 里"站着不动/保守局部最优"及修法

| 标题 | 年份/出处 | arXiv | 内容 | 修法 | 核对 |
|---|---|---|---|---|---|
| Learning to Locomote: Understanding How Environment Design Matters for Deep RL（Reda et al.） | 2020，MIG | 2010.04304 | 存活奖励太大时"a character that balances but never steps forward" | 调存活奖励大小；时间截断按非终止自举 | 已核对（全文） |
| ACDR（同上表 17） | 2021 | 2111.10005 | 常数存活奖励导致原地不动的保守策略 | 改奖励函数 | 已核对（全文） |
| SHOES: Sim-to-real Hardware-adaptation via On-policy Expansion of Skills | 2026，arXiv | 2610.16457 | 在线适配阶段保留塑形奖励会"collapses the policy into a 'stand-still / walk conservatively' local optimum" | 第二阶段塑形项全清零；线速度奖励用自适应标准差 σ=max(0.05, 0.3·|v_cmd|)；stand_still 项只在命令 <0.1 时生效 | 已核对（全文） |
| Learning to Walk in Minutes Using Massively Parallel Deep RL（Rudin et al.） | 2021/2022，CoRL 2021 | 2109.11978 | 机身触地=崩溃并重置；膝/小腿触地只算碰撞惩罚；加 feet air time 鼓励迈大步 | 地形课程、时间截断自举 | 已核对（全文） |
| Revisiting Reward Design and Evaluation for Robust Humanoid Standing and Walking（van Marum et al.） | 2024，IROS | 2404.19173 | 只用跟踪项会学成双脚跳；无 air time 项步频落到局部最小 | 单脚接触奖励、feet air time；评测含命令跟踪精度 | 已核对（全文） |
| Concurrent Training of a Control Policy and a State Estimator（Ji et al.） | 2022，RA-L | 2202.05481 | 约 10% 轨迹给零速命令以学站立；命令范围按 sigmoid 扩大 | 命令课程 | 仅摘要片段 |
| BeamDojo；四足 pedipulation（2606.07506） | 2025/2026 | 2502.10363 / 2606.07506 | air time 只在命令超过站立阈值时生效；stand_still 项在命令 <0.1 时生效 | 按命令门控 | 仅摘要片段 |

## 3. 终止条件漏洞、接触体选择、终止导致难样本缺失

| 标题 | 年份/出处 | arXiv | 内容 | 核对 |
|---|---|---|---|---|
| CaT: Constraints as Terminations for Legged Locomotion RL | 2024，IROS（检索称） | 2403.18765 | 指出常见做法是机身或膝触地即终止；**硬终止"might be overly conservative"、信号稀疏，在高维约束问题上一开始就违约导致"terminates and the agent does not learn anything"**；改为随违约量增大的随机终止 | 已核对（全文） |
| Not Only Rewards But Also Constraints（Kim et al.） | 2023/2024 | 2308.12517 | 把"undesirable body contact"等作为约束；讲奖励工程多局部最优 | 已核对（全文，未见"躺/跪"漏洞描述） |
| Embrace Collisions: Humanoid Shadowing | 2025 | 2502.01465 | 认为一刀切的机身高度/姿态终止不适合需要贴地的动作 | 仅摘要片段 |
| DeepMimic | 2018，SIGGRAPH | 1804.02717 | 提前终止把数据偏向有用状态 | 仅摘要片段 |
| Self-Imitation Learning … Termination Curriculum | 2019 | 1907.11842 | 终止阈值随训练放宽/收紧的课程 | 仅摘要片段 |
| Safe Exploration by Solving Early Terminated MDP | 2021 | 2107.04200 | 提前终止对学会运动是必要的 | 仅摘要片段 |
| Beyond Topology（表 1 #10） | 2025/2026 | 2512.00727 | 机身异常接触终止；全部环境首回合就终止的种子被剔除（终止过严导致无样本的一个实例） | 已核对 |
| 专门论述"把躺/靠/跪当漏洞并据此选终止接触体"的论文 | — | — | 未找到 | — |
| 除 MetaMorph 外专门论述"终止使难任务样本被饿死"的论文 | — | — | 未找到专门论述；CaT 的"硬终止下学不到东西"是最接近的 | — |

## 4. 指标：是否有人提出"活着且跟上命令"的合并成功判据或反对只看存活

| 论文 | 做法 | 是否明确反对只看存活 |
|---|---|---|
| UMC（2502.03035） | 合并判据：未摔 **且** 离起点超过 1–5 个半径单位；摔倒的单列"failed"。并写明 A1 受损后能站稳但走不动 | 未明确论证，但判据本身同时要求存活和位移 |
| X-Loco（2603.03733，非故障） | 成功 = 走完 8 m 且未摔 | 否 |
| FT-WBC（2606.24466） | 生存率与工作空间、速度误差并列报告，并展示基线"活着但前进能力崩溃" | 否 |
| Gravina et al.（2608.07328） | 存活时间与跟踪误差并列；课程用"跟踪奖励达标且未终止" | 否 |
| TOLEBI（2602.05596） | 成功 = 撑过 20 s（纯存活） | 否（反例） |
| MT-FTC（2402.08996） | 生存率为主；文中承认仿真生存率看不出锁死腿拖地滑动的问题 | 否，但给出一个"生存率掩盖步态问题"的实例 |
| From Temperature-Limited to Battery-Limited Legged Locomotion（2611.22231，非故障） | 跟踪误差只在 5 s 幸存者上统计 | 否 |
| 专门论证"容错评测只看存活会掩盖丢失机动性"的论文 | — | **未找到** |

## 结论（只陈述事实）

- 与观察最接近的已有描述：
  1. ADAPT（2312.17606，DAI '23）：执行器退化到一定程度后"robot gives up its movement ability and prioritizes maintaining its standing state"，作者只用它解释存活时间波动，未作为问题研究，也未与指标偏差联系。
  2. UMC（2502.03035）：A1 受损后"remain upright and stable despite finding it difficult to move forward"，并用"未摔且离开起点距离"作判据。
  3. ACDR（2111.10005）与 Reda et al.（2010.04304）：常数存活奖励导致原地不动的保守策略（非多故障通用策略场景）。
  4. MoE（2606.25965）：双腿失效时需要机身贴地拖行，且该情况下关掉高度/姿态奖励；只用累计奖励评测。
- 未找到：同时包含"通用策略在难故障下停车/趴靠以求不终止、专家不这样、存活类指标因此看起来可接受、对齐终止后难故障样本被饿死"这一完整链条的论文。

## 未能检索/核对的部分

- IEEE Xplore、ScienceDirect、Science Robotics、T-RO 全文未直接检索（无订阅）；只通过网页搜索间接覆盖。
- Google Scholar、Semantic Scholar 引用链未做（未沿 Saving the Limping / ADAPT 的被引列表逐篇查）。
- NeurIPS/ICML/ICLR 只做了关键词搜索，未逐届浏览论文列表。
- CFP-RL（CoRL 2025）、LocoFormer、Ji et al. 2022、BeamDojo、Embrace Collisions、DeepMimic 等未打开全文。
- 中文文献（知网、万方）未检索。
- 轮腿机器人执行器故障方向检索无结果，可能存在用其他术语（wheel-biped、wheeled quadruped）发表的工作。
- 多篇论文的正式会议/期刊出处未逐一核对，表中出处以 PDF 首页或检索结果为准。
- arXiv 2606–2611 号段论文发表时间很近，可能还有同期未被搜索引擎收录的工作。
