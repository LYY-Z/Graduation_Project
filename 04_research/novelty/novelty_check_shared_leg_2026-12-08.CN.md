# 查新补充：跨腿共享权重 + 任意多执行器失效（2026-12-08）

只记事实，不给方向建议。检索词只用主题词，没有用任何个人或项目信息。

## 0. 要核对的主张（拆成 7 个要素）
A 任意 1–4 个执行器组合失去力矩；B 运动途中失效；C 四条腿共用一套网络权重（逐腿套用，左右镜像，加前/后标志）；
D 告诉策略哪些执行器坏了（健康向量）；E 与"每种故障单独训练的专家策略"对比；F 分析通用策略的差距来自组合覆盖不足，而不是网络大小、训练量或故障识别；G 轮腿平台。

## 1. 做法（可复查）
- 前向引用（"谁引用了它"）：Semantic Scholar Graph API `/paper/{arXiv:ID}/citations`。查了 UMC 2502.03035、MS-PPO 2512.00727、
  SGMA 2502.01521、Saving the Limping 2210.00474、Okamoto 2111.10005、MoE-FT 2606.25965、MASQ 2408.13759、URMA 2409.06366、
  AcL 2503.21401，另外补查了 Random Joint Masking 2403.00398 和 DreamFLEX 2502.05817。引用数依次为 4/4/5/13/17/4/10/91/9/12/12。
  URMA 的 91 篇只看了标题（都是跨形态/跨本体的工作，标题里没有故障相关词）。
- 关键词检索：arXiv API（abs/ti 字段，按提交时间排序）、OpenReview 全文检索 API（`api2.openreview.net/notes/search`）、
  OpenAlex（用来查 IEEE/Springer 期刊论文的摘要）、Web 搜索（中英文）。
- 阅读程度：凡是没有标"全文"的条目都只读了摘要。ReLimb 和 MoE-FT 读了 arXiv HTML 全文（由抓取工具摘要，关键数字已核对）。

## 2. 本次新发现、与主张最接近的论文

**[1] ReLimb: Recovering Locomotion After Limb Loss with One Policy on a Wheel-Legged Robot**
Zong Chen, Fei Pan, …, Yiqun Li。arXiv 2612.08960，2026-12-05，作者注明是"初步版本"，完整版后续发布。https://arxiv.org/abs/2612.08960 （读了全文 HTML）
- 机器人：四轮腿，每条腿有大腿、小腿、转向、轮 4 个电机，共 16 个。
- 故障：截断等级分 4 级（丢轮 / 丢转向+轮 / 丢小腿 / 整条腿）；"limp"指电机无力矩但编码器还在回传，"unpowered"指无力矩且不再发包。实机上拔掉一条腿的线缆，下游所有电机都会断电。
- 同时故障数：评测 1 条腿和 2 条腿的损伤，共 56 类（单腿 18 类，双腿 38 类），加上镜像、方向、发生时刻共 448 个条件。没有 3 条腿的类别。单腿损伤只在左侧训练。
- 发生时刻：开局（0 s）或行驶途中（5 s）。实机做了 8 次行驶中拔线。
- 是否告知策略：告知。输入是每个电机的"在线标志"（停止发包 0.2 s 后置为离线）。limp 电机的标志仍是在线，所以没有故障信号。另有两个线性头，分别估计每条腿的截断等级和每个电机的力矩损失。
- 架构：一个整体 MLP（读 0.1 s 历史）。把策略输出与"镜像输入下的输出"取平均，保证严格左右等变。**不是逐腿共享权重的网络。**训练中用特权教师逐渐退出的引导。
- 对比与消融：镜像平均 vs 不处理对称 vs 镜像数据增广；有/无教师引导；历史长度 0.2–2 s 以及 GRU。**没有与逐故障专家对比**（蒸馏对比写在未来工作里），也没有覆盖率或网络大小的分析。
- 结果：沿指令持续前进的比例为 95.8±1.4%（5 个种子）；22 次实机试验全部没有摔倒。代码：文中未提及。

**[2] Damage-Aware Quadruped Locomotion: Zero-Shot Adaptation to Motor Failures via Pain-Inspired RL**
Jiwei Sun, Jingyu Xu, Zhuang Zhang, Ronghua Hu, Xingxing Zhang, Hua Yang。CoRL 2026 Poster。https://openreview.net/forum?id=JwpvRd730L
- 已确认存在：OpenReview API 返回的 venue 为 "CoRL 2026 Poster"。arXiv 上按标题没有搜到。
- 摘要原意：做法是"疼痛启发"的奖励，约束策略去利用"本体感（ontology-sense）模块"给出的执行器健康线索；故障概率课程逐步提高训练中的故障概率；故障类型为电机变弱和关节锁死；在 Isaac Gym 仿真和真实四足上验证；速度跟踪误差低于 SOTA 参照方法。摘要强调"不需要显式故障检测"。
- 摘要中没有写明：机器人型号、同时失效几个、是否在运动途中失效、网络架构、是否跨腿共享权重、是否与专家对比、代码。
- **只读了摘要。**PDF 被 OpenReview 的人机验证拦住，没有拿到全文。

**[3] Mixture-of-Experts RL for Fault-Tolerant Legged Locomotion（MoE-FT）**
Turrisi, Pali, Oneto, Semini（IIT）。arXiv 2606.25965。代码：github.com/iit-DLSLab/fault-locomotion-isaaclab （读了全文 HTML）
- Go2。故障按腿定义，评测 4 种条件：无故障、LF、LH、LH+RH。另一个网络按 RMA 方式诊断故障，用诊断结果以 one-hot 选择专家。共享编码器后接 K 个专家。
- 对比的是同等大小的单体 PPO 策略，网络取 3 档：[128]³、[64]³、[32]³。结论是小号 MoE 约等于大号单体。作者把单体策略差的原因归为"表示干扰"，但没有做实验分离。
- **没有与"单独训练的逐故障专家"对比，没有报告训练预算，没有覆盖率分析。**与要素 F 部分相关（做了网络大小这一项）。

**[4] Higher-Order Morphology Priors for Quadruped RL Under Actuator Degradation**
You, Shamsi, Wang, Allen-Blanchette。IROS 2026 BLPC Workshop（Spotlight）。arXiv 2610.10934 （只读摘要）
- Go1 被表示为胞腔复形，做 Hodge 消息传递（属于图/形态先验类网络）；在执行器退化下训练，在没见过的退化上回报最高。
- 摘要没写同时失效数、是否告知、是否跨腿共享参数。

**[5] FT-CPG: Learning CPGs for Fault-Tolerant Quadruped Locomotion Under Multi-Joint Failures**
Pei Zhang, Zhaobo Hua, Qiyu Qiu, Jinliang Ding。IEEE RA-L 2025，DOI 10.1109/LRA.2025.3572772 （只读摘要，来自 OpenAlex）
- 单条腿上"任意数量的关节"失效，每个关节随机锁死或断电；由神经网络推断故障；用 CPG 生成步态；Go1 零样本迁移到实机。没有多条腿同时故障，不是轮腿。

## 3. 其他相关论文（2023–2026，只读摘要）
| 论文 | 出处 | 要点 |
|---|---|---|
| Contrastive Forward Prediction RL for Adaptive Fault-Tolerant Legged Robots（Fu 等） | CoRL 2025 Poster, OpenReview P0uqo7CpL8 | 前向模型 + 比较器的预测误差输入控制器；关节损伤；对没训练过的锁死关节零样本适应；四足和六足都做了 |
| FT-WBC（Zhong 等） | arXiv 2606.24466，CoRL 2026 Poster | 腿-臂机器人；故障估计器从本体历史预测哪些关节坏了；变弱或锁死 |
| SG-CPG（Kosta, Roy） | arXiv 2609.25687 | Go2；单关节连续退化（最高损失 95%）；输入严重程度；健康策略冻结后加门控 |
| Learning Fault-Tolerant Locomotion with Adaptive Gait Timing（Gravina 等） | IROS 2026, arXiv 2608.07328 | 68 kg 四足；执行器断电；不对故障腿预设策略；可学习的步频 |
| Multi-Task Learning of Active FT Controller（Hou 等） | ICRA 2024, arXiv 2402.08996 | SOLO8；健康、断电、锁死三个任务策略；单腿两关节同时故障；对称反射初始化 |
| Random Joint Masking（Kim 等） | ICRA 2024, arXiv 2403.00398 | Go1；单一网络；关节状态估计器；力矩为零或锁死 |
| DreamFLEX（Lee 等） | ICRA 2025, arXiv 2502.05817 | 显式估计关节故障向量并用于调制 |
| FT-Net（Luo 等） | RA-L 2023 | 部分或完全电机失效；隐式识别；从四足步行切换到三足步行 |
| Meta-RL with Motor Stuck（Chen 等） | IEEE T-ASE 2024 | 关节卡死；上下文 meta-RL |
| Towards FT Quadruped Locomotion with RL（Liu 等） | IEEE CAI 2024 | Saving the Limping 的后续；教师-学生框架 |
| Unified FT gait policy under single-joint sudden free-swinging failures（Matsuura, Sato） | Artificial Life and Robotics 2026, DOI 10.1007/s10015-025-01110-5 | 单关节突然自由摆动（相当于零力矩）；拿不到摘要，只有标题 |
| Mole cricket-inspired quadruped under single-leg loss（Guo 等） | Advanced Bionics 2026 | 单腿丧失；CPG 与 DDPG 对比 |
| TOLEBI | arXiv 2602.05596 | 双足人形机器人；在线估计关节状态 |
| CAPABLE / Residual Fault Adaptation / DEFT | arXiv 2610.11971 / 2609.17404 / 2602.02895 | 机械臂或灵巧手的关节故障。CAPABLE 用"跨关节共享的时序编码器"，DEFT 声称能处理"任意失效组合" |

## 4. 六足和多智能体方向（检查"逐腿共享控制器 + 失效"是否已是惯例）
- Cully 等 2015（Nature）：六足，基于行为库加贝叶斯优化在线恢复，不是逐腿 RL 策略（前次已知）。
  同一方向的后续有 Hierarchical QD Online Damage Recovery（arXiv 2204.05726、2210.09918）和 APROL（1907.07029），都是行为库方法。
- PMTRL-CPG（Huang, Zheng, Peng，IEEE ICIA 2025，DOI 10.1109/ICIA64617.2025.11277920）：六足"任意单腿失效"；多任务网络提取不同失效之间的共享特征；分层 RL 加 CPG。只有单腿。
- Schilling 等（IROS 2020, arXiv 2005.11164；Neural Networks 2021）：六足，每条腿一个局部 RL 控制器（去中心化）。检索结果显示他们报告的"鲁棒性"指训练过程稳定，没有找到腿失效实验。逐腿控制器之间是否共享权重，本次没有核实。
- Parker 等（ECTA 2025 / arXiv 2609.12400）：六足，每条腿独立演化控制器（演化算法，不是 RL）。摘要里没有失效实验。
- Findik 等（IEEE UR 2024 arXiv 2407.19128；IEEE CDC 2024 arXiv 2407.19144）：把腿或关节当作智能体的 MARL，处理"未预见的腿故障"，方法是在故障发生后再学习、加快恢复，不是预先训练好的零样本策略。具体机器人和环境本次没有核实。
- MASQ 的 10 篇引用（含 MASH 人形 2508.10423 和"低成本四足的多智能体框架"）：标题里都没有故障相关内容。
- 结论（只限检索范围内）：六足文献中"逐腿共享权重的控制器 + 腿或关节失效 + 学习方法"**没有检索到成体系的工作**。六足容错的主流是行为库/QD 和 CPG/多任务方法。

## 5. 要素覆盖表（Y=有，N=没有，P=部分，?=未核实）
| 论文 | A 任意多执行器 | B 运动中 | C 跨腿共享权重 | D 告知故障 | E 对比专家 | F 覆盖分析 | G 轮腿 |
|---|---|---|---|---|---|---|---|
| ReLimb 2612.08960 | P（1–2 条腿、按截断等级） | Y | N（整体网络 + 左右镜像平均） | Y（逐电机在线标志） | N | N | **Y** |
| UMC 2502.03035（前次） | Y（多关节） | Y | P（逐关节 token） | N | ? | N | N |
| AcL 2503.21401（前次） | P（最多 4 个关节，分布在 1–2 条腿） | Y | N | N | P（先训逐故障教师再蒸馏，教师是否作为对比基线未核实） | N | N |
| MoE-FT 2606.25965 | P（腿级 4 种条件） | ? | N | Y（经诊断网络） | N | P（只做了网络大小） | N |
| MS-PPO 2512.00727（前次） | N（单关节） | ? | P（关节图上的等变） | ? | N | N | N |
| Damage-Aware（CoRL26） | ? | P（"突发"） | ? | P（健康线索，但不做显式检测） | ? | ? | N |
| Higher-Order Priors 2610.10934 | ? | ? | P（图/胞腔消息传递） | ? | N | N | N |
| FT-CPG RA-L 2025 | P（单腿任意关节） | ? | N | N（推断） | N | N | N |
| Hou ICRA 2024 | P（单腿两关节） | Y | N | N | P（多任务策略） | N | N |
| PMTRL-CPG（六足） | P（任意单腿） | ? | N | ? | ? | N | N |

没有检索到同时满足 C+A、或 E+F、或 G+A+C 的论文。与 G（轮腿）重叠的只有 ReLimb。与 F 沾边的只有 MoE-FT 的网络大小对比。

## 6. 没查到或拿不到的部分（留给有校园账号的同学补完）
- 拿不到全文：Damage-Aware（OpenReview 人机验证拦截）、FT-CPG（IEEE 付费墙）、Matsuura 2026（Springer，连摘要都没有）、PMTRL-CPG（IEEE）、Higher-Order Priors（只读了摘要）。
  第 2 篇需要核实的问题：同时失效几个电机、是否运动途中失效、"ontology-sense 模块"的输入是什么、网络是否逐腿共享、对比了哪些基线。
- 没能检索：Google Scholar（没有 API）、IEEE Xplore 站内检索、CNKI 和万方（中文 Web 搜索没有命中专门讲轮腿电机失效的文章）、Scopus/WoS。
- Semantic Scholar 的引用列表对 2026 年 11–12 月的新论文可能还没收录。ReLimb 就是靠 arXiv 关键词检索才发现的。
- 建议每月重跑一次的 arXiv 查询：`abs:"wheel-legged" AND (abs:fault OR abs:failure OR abs:damage)`
- 可直接粘贴的检索式：
  - Google Scholar（限 2022–2026）：
    `"fault-tolerant" (quadruped OR "wheel-legged" OR "wheeled-legged") "reinforcement learning" ("multiple joint" OR "multi-joint" OR "actuator failures")`
    `("shared" OR "per-leg" OR "decentralized" OR "modular") policy legged "joint failure" OR "motor failure" OR "leg loss"`
    `"Damage-Aware Quadruped Locomotion"`，以及在 Google Scholar 中查看 ReLimb、MoE-FT、AcL、UMC 的"被引用"列表
  - IEEE Xplore（Command Search，限 2022–2026）：
    `("All Metadata":"fault-tolerant" OR "All Metadata":"actuator failure" OR "All Metadata":"joint failure") AND ("All Metadata":quadruped OR "All Metadata":"wheel-legged" OR "All Metadata":hexapod) AND ("All Metadata":"reinforcement learning")`
  - CNKI 专业检索：
    `SU=('轮腿'+'四足'+'足式'+'六足') AND SU=('故障'+'失效'+'容错'+'损伤') AND SU=('强化学习'+'深度强化学习')`，年份限 2022–2026，同时勾选学位论文
  - 万方：`主题:(轮腿 OR 四足) AND 主题:(电机故障 OR 关节失效 OR 容错) AND 主题:强化学习`
