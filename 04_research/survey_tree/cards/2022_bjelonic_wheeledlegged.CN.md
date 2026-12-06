# 2022｜A Survey of Wheeled-Legged Robots
- 作者与单位：Marko Bjelonic（通讯作者）、Victor Klemm、Joonho Lee、Marco Hutter，Robotic Systems Lab, ETH Zürich（首页所印）。
- 出处与状态：正式发表（会议论文集章节）。CLAWAR 2022（J. M. Cascalho et al. 编），Lecture Notes in Networks and Systems (LNNS) 530, pp. 83–94, Springer Nature Switzerland AG 2023；DOI 10.1007/978-3-031-15226-9_11（首页所印）。
- 链接：DOI https://doi.org/10.1007/978-3-031-15226-9_11（来自首页）；arXiv 版：本卡未查。
- 全文获取：已读全文，但 PDF 是**整本论文集**（633 页），综述只占 PDF 第 109–119 页（印刷页 83–93），外加第 120 页（印刷页 94，只有参考文献 69–70）。印刷页码 = PDF 页码 − 26。本卡的页码一律写"PDF 页（印刷页）"，例如"PDF 115（p.89）"。正文只有 PDF 109–116（约 7 页半，其中 PDF 112 大半是图 2），PDF 116 下半起到 120 全是参考文献。
- 覆盖范围：轮足机器人（wheeled-legged robots：腿末端装有轮子、既能走又能滚的机器人）的入门级简短综述：分类（主动轮、漫游车式、被动轮溜冰式）、控制方法（优化类 + 一小节 RL）、结论与展望。**不是**专讲故障、鲁棒性或适应的综述；不涉及故障、冗余。作者团队（ETH RSL）自己的工作占相当比重（Swiss-Mile、Ascento 等）。
- 本卡读法：PDF 109–116 全部精读（篇幅很短）；参考文献只用于取代表论文题录。同一本书中另有 Lee、Bjelonic、Hutter 的 RL 控制论文（PDF 145–153），在第 7 节附一段略读说明。

## 1. 这篇综述怎么给方法分类
- §1 Introduction（PDF 109–111）：动机——腿稳于复杂地形但平地不如轮子高效；加轮子是为了"overcome the trade-off between mobility and efficiency"。
- §2 Design and Control of Wheeled-Legged Robots（PDF 111–116）：
  - §2.1 Overview of Wheeled-Legged Robots（PDF 113–114）：按硬件/用法分成三类：（a）主动驱动轮的轮足机器人（Handle、Ascento、Momaro、Centauro、DRC-HUBO、Justin）；（b）漫游车式（rovers：腿主要当悬架，行进时不同时走与滚，如 Sherpa、MAMMOTH、RoboSimian 带动力轮版、Hylos、步行挖掘机）；（c）被动轮（溜冰式：RoboSimian 溜冰、Roller-Walker、溜冰人形、Skaterbots）。
  - §2.2 Optimization-Based Methods（PDF 114–115）：Motion Control（逆动力学/全身控制 WBC）、Trajectory Optimization（TO，离线 <1 Hz）、Model Predictive Control（MPC，在线 10–100 Hz）。
  - §2.3 Reinforcement Learning（PDF 115–116）：只有一小段（约 6 行），说明 RL 让腿足运动性能与鲁棒性大增，并"相信"它能解决混合运动的许多问题。
- §3 Conclusions and Outlook（PDF 116）。
- 对应主树：全篇属于 M16 轮足混合运动；§2.2 的 WBC/MPC/TO → M8（学习+模型基的"模型基"一侧，本文里没有学习成分）；§2.3 → M16 + 通用学习运动（M4 隐式适应在本文未出现，只在 Lee 论文里用到，见第 7 节）；M10、M11、M12、M12W 未出现。

## 2. 方法族与代表论文
（[综述引用] 表示论文取自该综述正文或参考文献表；括号里的 [n] 是综述自己的参考文献编号；链接均未核。）

| 节点 | 综述里的说法 | 代表论文（2–4 篇，[综述引用]） | 综述对它的评价（优点/缺点） |
|---|---|---|---|
| M16 主动轮 + 全身控制 WBC / 运动学方法 | 多数轮足机器人用运动学方法给轮子生成速度指令；少数把全身动力学（含轮子）并进控制，输出各关节力矩（PDF 114–115，§2.2 Motion Control） | Bjelonic et al., "Keep Rollin' - whole-body motion control and planning for wheeled quadrupedal robots", IEEE RA-L 4(2):2116–2123, 2019 [23]；Klemm et al., "LQR-assisted whole-body control of a wheeled bipedal robot with kinematic loops", IEEE RA-L 5(2):3745–3752, 2020 [35]；Klamt & Behnke, "Anytime hybrid driving-stepping locomotion planning", IROS 2017 [36] | 优点：考虑轮子动力学才能做动态行走和与环境交互；缺点：大多数带主动轮的机器人没有这样做，被称为 "research gap"（见第 3 节） |
| M16 + M8 轨迹优化 TO / MPC | TO 是离线慢优化；MPC 在线、需做任务简化；"gait adaptation, i.e., switching between driving and walking, remains difficult to achieve in a holistic fashion"（PDF 115，§2.2 MPC） | Bjelonic et al., "Rolling in the deep - hybrid locomotion for wheeled-legged robots using online trajectory optimization", IEEE RA-L 5(2):3626–3633, 2020 [66]；Bjelonic et al., "Whole-body MPC and online gait sequence generation for wheeled-legged robots", IROS 2021 [21]；Medeiros et al., "Trajectory optimization for wheeled-legged quadrupedal robots driving in challenging terrain", IEEE RA-L 5(3):4172–4179, 2020 [64] | 优点：能生成高维混合运动；缺点：求解时间、需要启发式连接足端与躯干规划、走与滚切换难（见第 3 节） |
| M16 设计与规划（含溜冰式） | Skaterbots 把轮足运动写成通用优化；被动轮方案多是离线轨迹加 PID（PDF 114，§2.1 末） | Geilinger et al., "Skaterbots: optimization-based design and motion synthesis for robotic creatures with legs and wheels", ACM TOG 37(4):160, 2018 [29]；Geilinger et al., "A computational framework for designing skilled legged-wheeled robots", IEEE RA-L 5(2):3674–3681, 2020 [61] | 优点：设计与运动一起优化；缺点：被动轮方案"do not explicitly deal with contact interactions and force control" |
| M16 + 通用 RL（轮足上的学习式运动） | "The introduction of RL to traditional legged locomotion has enabled a massive increase in performance ..." 作者"believe"许多混合运动问题可被解决；并称"our preliminary results"表明端到端学习不需要启发式（PDF 115–116，§2.3） | Miki et al., "Learning robust perceptive locomotion for quadrupedal robots in the wild", Sci. Robot. 7(62), 2022 [69]；Lee et al., "Learning quadrupedal locomotion over challenging terrain", Sci. Robot. 5(47), eabc5986, 2020 [70]；Vollenweider et al., "Advanced skills through multiple adversarial motion priors in reinforcement learning", IROS 2022（综述写 "under review"）[24] | 只有预告性质，没有对比、没有数据；所述 "preliminary results" 在本文中无展开 |

## 3. 局限与开放问题（原文引用）
本综述没有专门的"局限"小节；下列是正文和结论中作者对现状的负面陈述。

| 节点 | 原文（逐字） | 位置（§, PDF 页（印刷页）） | 白话解释 |
|---|---|---|---|
| L12 | "Their hybrid locomotion capabilities are less understood due to the additional complexity and the missing natural counterparts." | §1, PDF 111（p.85） | 轮足的混合运动目前研究得少、理解不深：多了自由度，自然界又没有"带轮子的动物"可参照。 |
| L12 | "There is a research gap for wheeled-legged robots. Most of the robots using actuated wheels do not consider the whole-body's dynamic model, including the wheels." | §2.2, PDF 115（p.89） | 作者明说这是个研究空白：大多数带动力轮的机器人没把"含轮子的全身动力学"算进去。 |
| L5 | "Without force or torque control, the friction constraints related to the no-slip condition cannot be fulfilled, and locomotion is not robust against unknown terrain irregularities." | §2.2, PDF 115（p.89） | 没有力/力矩控制就保证不了不打滑约束，遇到没见过的不平地面就不鲁棒。（这里的"鲁棒"指地形，不是故障。） |
| L5 | "Without force control, there is no guarantee that contact constraints are satisfied, resulting in less robust locomotion against unknown terrain irregularities." | §2.1, PDF 114（p.88） | 对被动轮溜冰式方案同样的批评：没有力控制，就没有接触约束被满足的保证。 |
| L8 | "However, gait adaptation, i.e., switching between driving and walking, remains difficult to achieve in a holistic fashion." | §2.2 MPC, PDF 115（p.89） | "走与滚之间的切换（步态自适应）"仍难做成一个整体方案。 |
| L4（弱） | "Switching between walking and driving requires time-consuming computational resources due to mixed-integer optimizations." | §2.3, PDF 116（p.90） | 模型基方法里走/滚切换要解混合整数优化，计算量大；这是作者转向 RL 的理由。 |
| 成本（无节点） | "Augmenting the robot's end-effector with wheels, however, comes with a drawback since an additional hardware component is added, and thus, the price of such a robotic creature increases." | §3, PDF 116（p.90） | 加轮子是额外硬件，价格上升。 |

## 4. 作者点名的未来方向（原文引用）

| 节点 | 原文（逐字） | 位置 | 白话解释 |
|---|---|---|---|
| M16, L8 | "With this advancement, we believe that many of the underlying problems of hybrid locomotion can be solved [20,24]." | §2.3, PDF 116（p.90） | 作者相信 RL 能解决混合运动的许多底层问题（引用的是自己团队的 Swiss-Mile 与 Vollenweider 等）。 |
| M16 | "Optimizing the morphology of a wheeled-legged robot is a fascinating avenue for future work that could, for example, enable higher payloads for logistics tasks." | §3, PDF 116（p.90） | 未来方向之一：优化轮足机器人的形态。 |
| M17（导航） | "The most promising future directions are in navigation planning, incorporating a wheeled-legged robot model since the optimal navigation route of traditional legged robots or wheeled platforms will most likely not be the optimal solution for a wheeled-legged robot." | §3, PDF 116（p.90） | 作者认为最有前途的方向是针对轮足的导航规划（路径要考虑"又能走又能滚"）。 |
| M17 | "Autonomous navigation in an urban environment, however, requires further development of perception and navigation tools." | §3, PDF 116（p.90） | 城市自主导航还需要发展感知与导航工具。 |

## 5. 与上一篇综述相比
由主编者补。

## 6. 对我们领域的空白说明
- M12 执行器故障/损伤容错、M12W 轮足执行器故障容错、L16：**未提及**。综述正文（PDF 109–116）中 fault / failure / damage / malfunction / broken / lock / stuck 命中均为 0，连参考文献（PDF 116–120）也是 0。
- 轮-腿冗余（一类执行器顶替另一类）：**未提及**。redundan* / over-actuat* / allocation / effectiveness 均 0。最接近的陈述有三处，都不是冗余：(1) 漫游车式机器人 "the legs typically act as a suspension system while driving"（PDF 113，§2.1），腿在滚行时只当悬架；(2) DRC-HUBO 驱动时 "the robot is in a crouched position, and as such, the legs are not used for locomotion or balancing"（PDF 113，§2.1），腿在驱动模式里闲置；(3) 引言/结论的"combination of legs and wheels overcomes the trade-off between mobility and efficiency"（PDF 111、116），指的是功能互补（走得稳 + 滚得快），不是故障后互相顶替。
- M10 不确定性/OOD：**未提及**（uncertain*、OOD 均 0）。L10/L10a：未提及；诊断、隔离、误诊、检测延迟相关词均 0。
- M11 跌倒恢复：未提及（"recover/fall" 只命中 PDF 110 的一处 "walking robots fall behind their wheeled counterparts"，是"落后于"的意思，不是跌倒恢复）；M9 安全（"safe" 0 次）：未提及。
- 鲁棒性：只出现 5 次 robust*，全部指"对未知地形不平的鲁棒"或"RL 带来的鲁棒"（PDF 110、112、114、115×2），没有对故障、执行器变化或负载变化的鲁棒性讨论。"reliability" 仅 1 次，为 DRC-HUBO 夺冠原因的描述（PDF 113："due to its speed, adaptability, and reliability"）。
- L12a 轮足鲁棒性系统评测：未提及（没有任何评测、基准、指标的章节；全文没有定量对比表）。
- L12 轮足研究不足：**有**，且是作者原话（"research gap"，见第 3 节）；但这是"没把全身动力学算进去"的空白，不是"没人研究故障/鲁棒评测"的空白。
- 学习：RL 命中仅 4 次，全部在 §2.2–2.3 与 PDF 112 的引言句（PDF 112 说 RL "showcasing robust policies that can handle any terrain in the real world"）。没有"学习型容错"。
- 评价：对我们领域的价值是一份"轮足机器人谱系 + 控制方法史"的背景材料（2022 年的状态：模型基为主，RL 刚起步，故障与鲁棒评测完全空白）。它是"该领域起点很早期"的证据，而不是方法来源。

### 6b. 专项检索（PDF 109–116 正文；参考文献 PDF 116–120 另计）
| 关键词组 | 命中数与页码（PDF 页） | 原文说了什么 |
|---|---|---|
| redundan*、over-actuat*、functional redundancy | 0 | 未提及（见第 6 节三处近似陈述） |
| control allocation / reallocation / effectiveness matrix | 0（allocat*、effectiveness 均 0） | 未提及 |
| actuator fault / failure / loss of effectiveness / lock / stuck | fault、failure、damage、malfunction、broken 均 0；lock/stuck/free-swing 0 | 未提及 |
| wheel*、wheeled-legged、in-wheel、rover | wheel* 约 73（PDF 109–116，每页都有）；wheeled-legged 25；in-wheel 0；rover 3（PDF 113，指漫游车一类） | 综述主题本身，见第 1 节 |
| legged / quadruped / hexapod / walking / locomotion | 约 86（正文各页）；hexapod 0 | 综述主题本身 |
| diagnosab* / isolab* / detectab* / identifiab* | 0；diagnos* 0 | 未提及 |
| false alarm / misdiagnos* / missed detection / detection delay / FDI | 0；delay 0 | 误诊代价：未提及 |
| learning-based / reinforcement learning FTC | RL / reinforcement 4（PDF 112×2、115×2）；"learn" 系共 3 处在正文；RL 容错 0 | RL 只作为"提升鲁棒性与性能"的背景介绍；没有 RL + 故障 |
| uncertain* / OOD | 0 | 未提及 |

## 7. 可信度标注
- 版本：正式出版的会议论文集章节（Springer LNNS 530），读的是整本书 PDF 中对应页（PDF 109–120）。`R_P01.txt` 为 pdftotext 阅读顺序版；章节页的单栏排版提取质量良好；人名中的变音字母（Zürich 等）提取成乱码，不影响引文。引文已逐条与文本核对。
- 精读 vs 略读：综述 PDF 109–116 精读；参考文献 PDF 116–120 只用于取代表论文题录；综述第二节关于具体机器人（Handle、Centauro 等）的细节只读到分类层次，没有核对原始论文。
- 综述篇幅短、描述性强，多数评价是作者的定性判断，无实验数据；"believe" "preliminary results" 这类表述的证据不在本文内。
- 代表论文的题录来自综述参考文献表，未联网核对；作者团队自己的工作占比高，选择可能偏向 ETH RSL 路线。
- 综述列出的参考文献 [22]、[24] 在写作时是 "under review"，正式发表状态本卡未查。
- 页码说明：用户给的"综述在 PDF 109–119（印刷页 83–93）"与实际略有出入：论文集目录标注该章为 pp. 83–94（首页脚注），第 94 页（PDF 120）只有 2 条参考文献，不是正文。

### 同书另一篇：Lee, Bjelonic, Hutter, "Control of Wheeled-Legged Quadrupeds Using Deep Reinforcement Learning"（PDF 145–153，印刷页 119–127，DOI 10.1007/978-3-031-15226-9_14）
略读，约 8 页。做了什么：用无模型 RL 给一台轮足四足机器人（图 1 为 Swiss-Mile 机器人上楼梯）训练运动控制器。策略是 RNN，沿用 Miki 等人的感知运动控制器，输出 21 维动作：步态参数偏移 5 个、关节位置偏移 12 个、轮速指令 4 个（PDF 148–149，§2.1–2.2）；步态由 CPG（中枢模式发生器：周期性生成足端轨迹的模块）给出，训练时随机化步态参数；训练用"特权信息教师 → 学生"两阶段，仿真器 Raisim，关节用 actuator network，轮子当理想力矩源，随机化轮径与阻尼（PDF 149–150，§2.2–2.3）。结果是定性的（视频与图：策略学会在"驱动"与"小跑"之间切换；仿真中碰到障碍时侧向迈步避障，PDF 150–151，§3），论文自称 "preliminary results"。未来工作：用分层 RL 学出步态参数，减少手工设计（PDF 151，§4："handcrafted gait switching and gait randomization is still required ..."）。
**是否提到故障/冗余：没有。** 在 PDF 145–153 内 fault / failure / damage / redundan* / allocation 等关键词命中均为 0；与"扰动"最接近的是摘要里的 "random external disturbances"（PDF 145）和相关工作里对模型基方法的批评 "cannot accurately model wheel slippage or uncertainty in the observation"（PDF 146，§1.1）。训练中途终止条件只有机身触地、关节力矩/速度超限（PDF 149），不涉及执行器退化。
逐字引文：
- "Like recent state-of-the-arts in legged locomotion using RL, our preliminary results show that RL is a promising framework for wheeled-legged robots."（摘要，PDF 145，p.119）
- "However, handcrafted gait switching and gait randomization is still required to encourage the policy to explore different gait patterns during the training."（§4 Future Work，PDF 151，p.125）
- "The reduced models that model-based approaches rely on cannot accurately model wheel slippage or uncertainty in the observation, and the behavior is largely biased by handcrafted templates [13]."（§1.1，PDF 146，p.120）
