# 2025｜Humanoid Locomotion and Manipulation: Current Progress and Challenges in Control, Planning, and Learning
- 作者与单位：Zhaoyuan Gu、Junheng Li、Wenlan Shen、Wenhao Yu、Zhaoming Xie、Stephen McCrory、Xianyi Cheng、Abdulaziz Shamsah、Robert Griffin、C. Karen Liu、Abderrahmane Kheddar、Xue Bin Peng、Yuke Zhu、Guanya Shi、Quan Nguyen、Gordon Cheng、Huijun Gao*、Ye Zhao*（*通讯；共 18 人）。单位取自 PDF 首页：Georgia Tech（一作 Gu、通讯 Ye Zhao 所在）、USC（Quan Nguyen 组）、慕尼黑工大 TUM（Gordon Cheng）、Google DeepMind、The AI Institute、IHMC、Duke、Kuwait University、Stanford（C. Karen Liu）、CNRS-LIRMM/CNRS-AIST JRL（Kheddar）、Simon Fraser University（Xue Bin Peng）、UT Austin 与 NVIDIA（Yuke Zhu）、CMU（Guanya Shi）、哈尔滨工业大学（Huijun Gao）。注意：这是一个“大联合作者”综述，覆盖基于模型控制、触觉、学习、基础模型四拨人。
- 出处与状态：arXiv 预印本 v1（2025-01-03）、v2（2025-04-19，本卡所读版本）。arXiv 摘要页的 journal-ref / comments 栏为空。另经一次网页搜索：作者组页面与哈工大学者页面（https://rpl.cs.utexas.edu/publications/2026/03/26/gu-tmech26-humanoid/ 、https://scholar.hit.edu.cn/en/publications/humanoid-locomotion-and-manipulation-current-progress-and-challen/ ）显示已在 IEEE/ASME Transactions on Mechatronics 发表，Vol. 31, No. 2, pp. 2300–2330，2026 年 4 月；搜索结果中未见 DOI，故 DOI 链接未核。（该“已发表”信息来自第三方页面摘要，不是我亲眼核对期刊官网，主编者可再核。）
- 链接：arXiv https://arxiv.org/abs/2501.02116（DOI 10.48550/arXiv.2501.02116）；正式版：IEEE/ASME TMECH 2026（DOI 未核）
- 全文获取：已读全文相关部分（arXiv PDF v2，共 39 页，含参考文献约 9 页；正文约 30 页）
- 覆盖范围：覆盖人形机器人（双足）的运动+操作（loco-manipulation）：基于模型的规划/MPC/WBC、触觉、RL/IL 学习、基础模型。不是专门讲足式运动学习，也几乎不涉及四足/轮足的适应与恢复；“只把四足当作对照”。
- 本卡读法：精读 §I 引言、§II-A/B（双足运动与不确定性）、§VII 全部（A RL 含 sim-to-real，B/C IL，D 混合，E 技能组合与世界模型，F 人形 loco-manipulation，G 基准，H 数据）、§VIII 基础模型的安全段、§IX 讨论、§X 结论；略读 §III 触觉（只看足底触觉与地形段）、§IV 接触规划、§V MPC、§VI WBC（只看 “不确定性/鲁棒” 相关段与 §VI-E 数值优化挑战）；跳过纯操作（手、灵巧操作、触觉手）部分。

## 1. 这篇综述怎么给方法分类
它的分类是“先基于模型、后学习”的二分法：
- §III 触觉感知（含足底触觉、全身触觉）；§IV 接触规划（含 C 学习式接触规划）；§V 模型预测控制 MPC（简化模型/全身模型/混合保真度）；§VI 全身控制 WBC。（都属“基于模型”，对应我们的 M8 的“模型”一侧）
- §VII 学习技能：A 从零开始的强化学习（含 sim-to-real 三个子问题：学习效率、sim-to-real 差距）；B 从机器人经验模仿（遥操作、策略执行数据）；C 从人类数据模仿（动捕、视频，GAIL/AMP）；D 混合方法（RL+IL 师生、跟踪参考轨迹、增广参考轨迹）；E 表征与组合（专家混合 MOE、运动/目标/状态转移表征=世界模型）；F 人形 loco-manipulation；G 缺基准；H 数据稀缺。
- §VIII 基础模型（分层 VLM+低层策略 vs 端到端 VLA）；§IX 基模对比表（Table VI）、硬件限制、社会应用。
对应我们节点：M1、M2、M4（师生）、M7（域适应/真机微调）、M8（混合方法 §VII-D）、M9（安全滤波、约束 RL，一笔带过）、M11（只在一句话里出现）、M13（§VII-C）、M14（§VII-E3 世界模型）、M15（§VIII）、M17（只有足底触觉地形感知一小段）。M3、M5、M6、M10、M12、M16 基本没有对应章节。

## 2. 方法族与代表论文
| 节点 | 综述里的说法 | 代表论文（[综述引用]） | 综述对它的评价 |
|---|---|---|---|
| M1 域随机化 | §VII-A3：DR 是最常用的 sim-to-real 手段，随机化质量、摩擦、执行器动力学；人形多数靠它迁移 | Real-World Humanoid Locomotion with Reinforcement Learning, Radosavovic et al., Science Robotics 2024（综述[42]）；Learning Agile Soccer Skills for a Bipedal Robot with Deep RL, Haarnoja et al., Science Robotics 2024（[282]）。链接未核 | 优点：好搭；缺点：对随机化范围敏感，范围大学不会、范围小迁不过去，调参累（L2） |
| M2 系统辨识 / real-to-sim | §VII-A3：用优化或搜索让仿真参数去解释真机轨迹；也有“对齐仿真与真机 rollout”的方法 | Simulation-based design of dynamic controllers for humanoid balancing, Tan, Xie, Boots, Liu（[294]）；ASAP: Aligning Simulation and Real-World Physics for Learning Agile Humanoid Whole-Body Skills, He et al., arXiv:2502.01143（[296]） | 缺点：真机数据很难覆盖整个状态-动作空间，尤其安全关键任务（L1/L9） |
| M4 师生/特权学习 | §VII-D1：“两阶段 teacher-student”被广泛采用：教师用仿真特权观测做 RL，学生只用部分观测去克隆 | Humanoid Parkour Learning, Zhuang et al., CoRL 2024（[40]）；Real-world humanoid locomotion with RL（[42]）；Learn to teach: Improve sample efficiency in teacher-student learning for sim-to-real transfer, Wu et al., arXiv（[332]） | 优点：学生可直接上真机；综述没有把它和“隐式适应/在线辨识”展开讨论，只当 sim-to-real 工具 |
| M7 真机微调/域适应 | §VII-A3：Domain Adaptation 用真机数据微调仿真训练的策略，两阶段（仿真预训练+真机微调）；§VII-A1 预期未来 off-policy/真机 RL | Sim-to-Lab-to-Real: Safe reinforcement learning with shielding and generalization guarantees, Hsu et al., Artificial Intelligence 2022（[297]） | 缺点：只需少量硬件数据，但安全仍是主要顾虑；§VII-A 要点称真机 RL “几乎不实用” |
| M8 学习+模型基 | §VII-D：模仿并微调 MPC、用 MPC/TO 轨迹做参考让 RL 跟踪、在参考上加残差；§I 强调“模型方法与 sim-to-real RL 不冲突、互补” | Imitating and finetuning model predictive control for robust and symmetric quadrupedal locomotion, Youm et al., RA-L 2023（[333]）；RL + model-based control: Using on-demand optimal control to learn versatile legged locomotion, Kang et al., RA-L 2023（[336]） | 优点：效率、通用性、性能优于单一方法；缺点：依赖预设轨迹，难出“涌现行为” |
| M9 安全与约束 | 只零星：真机采集时用 safety filter；约束 RL 用约束替代奖励项以简化调参；分层 RL 管理“摔倒恢复”等技能 | Safe learning in robotics: From learning-based control to safe reinforcement learning, Brunke et al., Annu. Rev. Control Robot. Auton. Syst. 2022（[298]）；Not only rewards but also constraints, Kim et al., T-RO 2024（[292]） | 只有一两句话，没有系统比较；整体强调“缺乏安全评测流程”（见 §3） |
| M11 跌倒恢复 | §VII-F：一句话说学习方法可以处理“任意姿态下跌倒恢复”；分层 RL 做“fall recovery 与踢球” | Learning complex motor skills for legged robot fall recovery, Yang et al., RA-L 2023（[363]）；Learning agile soccer skills（[282]） | 只当“学习比模型更鲁棒”的例子，不展开方法 |
| M13 运动先验/模仿 | §VII-C：GAIL、AMP、RL 动作模仿；人形多数停留在“保守的 loco-manipulation”，DeepMimic 级敏捷动作只在仿真 | Learning human behaviors from motion capture by adversarial imitation, Merel et al.（[303]）；Humanmimic: Learning natural locomotion and transitions for humanoid robot via motion priors, Tang et al.（[304]，AMP 类）；Whole-body humanoid robot locomotion with human reference, Zhang et al.（[305]）。链接未核 | 优点：能做出多样自然动作；缺点：形态差距、缺触觉/力数据、很多结果没上真机 |
| M14 世界模型 | §VII-E3：状态转移表征=世界模型，MBRL 数据效率高；TD-MPC2 在世界模型上做 MPC；世界模型可以用少量真机数据微调来缓解 sim-to-real | Advancing Humanoid Locomotion: Mastering Challenging Terrains with Denoising World Model Learning, Gu et al., RSS 2024（[357]）；Hierarchical world models as visual whole-body humanoid controllers, Hansen et al.（[358]）；An efficient model-based approach on learning agile motor skills without reinforcement, Shi et al., ICRA 2024（[359]） | 优点：数据效率；缺点：很多方法仍局限于计算机图形学、未上人形真机 |
| M15 基础模型 | §VIII：分层（LLM/VLM 选技能+低层策略）与端到端 VLA；人形 loco-manipulation 的 VLA 只在仿真 | OmniH2O, He et al.（[267]）；HYPERmotion: Learning hybrid behavior planning for autonomous loco-manipulation, Wang et al.（[398]）；GR00T N1（[377]） | 缺点：推理成本高、人形输入输出表示未定、安全约束堪忧（见 §3） |
| M16 轮足混合 | 仅 §I 提到“有的人形用轮足”[8]；§VIII 提到 HYPERmotion 用 LLM 为轮足机器人构建任务图 | HYPERmotion（[398]）；Compliant motion control of wheel-legged humanoid robot on rough terrains, Zhao et al., T-Mech 2024（[8]） | 无专门评价 |
| M17 感知运动 | 仅 §III 足底触觉：识别地形、重规划落脚点；视觉型 bipedal locomotion 只在参考文献里 | Enhancing biped locomotion on unknown terrain using tactile feedback, Guadarrama-Olvera et al., Humanoids 2018（[120]）；Learning vision-based bipedal locomotion for challenging terrain, Duan et al., ICRA 2024（[54]） | 触觉足底传感器要耐冲击与耐地形，仍难 |

## 3. 局限与开放问题（原文引用）
| 节点 | 原文（逐字） | 位置（§, PDF 页） | 白话解释 |
|---|---|---|---|
| L1 | "This makes the sim-to-real gap the Achilles' heel of RL, significantly dampening its initial promise." | §VII-A Key Takeaways，p21 | 作者认为真机训练基本不实用，所以 RL 几乎全在仿真里练，sim-to-real 差距就是它的“阿喀琉斯之踵” |
| L1 | "Despite these efforts to address the sim-to-real gap, a systematic solution remains elusive, as the aforementioned approaches are often case-specific." | §VII-A3，p20 | DR、系统辨识、域适应这些手段都是“一案一议”，没有统一解法 |
| L2 | "While DR is straightforward to set up, policy training is sensitive to the parameter randomization range" | §VII-A3，p20 | 域随机化好搭，但范围怎么设很敏感：太大学不会，太小迁不过去（原文后半句因排版被图打断，未引） |
| L1/L14 | "physics engines are constrained by real-time requirements and continue to face challenges in accurately solving contact dynamics." | §VII-A3，p20 | 仿真引擎本身解不准接触，是差距的来源之一（MuJoCo 软接触、PhysX 摩擦锥近似） |
| L9 | "Although only limited hardware data is needed for fine-tuning, safety is still a major concern. Safety filters are often deployed to prevent dangerous movements when collecting real-world data" | §VII-A3，p20 | 真机微调所需数据不多，但仍有危险，要加“安全过滤器” |
| L1/L9 | "However, it is challenging to collect real-world data covering the full space of states and actions, particularly for versatile, safety-critical tasks." | §VII-A3，p20 | 系统辨识需要真机数据，而安全关键动作的数据最难采，所以辨识不全 |
| L5 | "transferring these algorithms from quadruped to humanoid is challenging because of the more complex dynamics of humanoids, which require enhanced safety measures and precise balance control." | §VII-F，p25 | 四足上的做法搬到人形，需要更强的安全措施 |
| L5 | "Safety constraints are particularly concerning, as models trained on internet data may generate unsafe actions when controlling physical robots that are inherently unstable." | §VIII-C，p29 | 基础模型输出可能不安全，而人形本身不稳定 |
| L3 | "model uncertainty arises from discrepancies in the mathematical representation of the robot model and the physical system." | §II-B，p4 | 模型与真实系统不一致就是“模型不确定性”（这里讲的是导航，不是 RL 适应） |
| L10 | "a comprehensive navigation stack capable of handling the full spectrum of real-world uncertainties is still essential." | §II-B，p4 | 还没有能处理全部真实不确定性的完整框架 |
| L10/L5 | "optimization approaches are almost always deterministic in nature, failing to capture the stochasticity in the state estimates and future contact events." | §VI-E，p18 | 基于模型的优化通常是确定性的，不考虑状态估计与接触的随机性，导致迁移到真机时鲁棒性有限（说的是基于模型方法，不是学习方法） |
| L11 | "However, MOE encounters expert imbalance issues favoring certain experts while degrading others, which could diminish the diversity provided by the experts." | §VII-E，p24 | 多专家混合在技能切换/组合时有“专家不平衡” |
| L11 | "However, hierarchical RL has scalability issues" | §VII-F，p25 | 分层 RL（可接恢复技能的结构）难以扩展到很多技能 |
| L6 | "there is a pressing need for large-scale, systematic benchmarks specifically designed for humanoid loco-manipulation, encompassing both simulation and real-world environments." | §VII-G，p26 | 缺统一基准 |
| L6/L1 | "continues to limit the practical value and reliability of these simulation benchmarks: it remains uncertain how well performance in simulation translates to real-world deployment" | §VII-G，p26 | 仿真基准的分数不一定能反映真机表现 |

## 4. 作者点名的未来方向（原文引用）
| 节点 | 原文（逐字） | 位置 | 白话解释 |
|---|---|---|---|
| L1/L14 | "developing physics engines that facilitate real-to-sim construction and sim-to-real transfer is crucial." | §VII-A3，p20 | 作者期待更好的物理引擎和 real-to-sim 工具（M2 方向） |
| M14 | "Beyond data efficiency, the world model can mitigate the sim-to-real gap by fine-tuning a small batch of real-world data" | §VII-E3，p25 | 世界模型 + 少量真机数据微调，是作者提到的一条缓解路径（引用[359]） |
| L5 | "Establishing a thorough evaluation procedure to assess the safety level of humanoid robots will be essential." | §VIII-C，p29 | 作者呼吁建立人形安全评测流程（对应 L5/L6） |
| L10 | "inclusion of the uncertainty into the optimization problem, whether through sampling [275], smoothing [276], or the introduction of stochasticity [277], is a promising approach for mitigating some of these challenges." | §VI-E，p18 | 把不确定性纳入优化是有前景的方向（基于模型一侧） |
| M8 | "learning-based methods exhibit superior robustness via RL and versatility via IL, while model-based approaches offer advantages in motion accuracy." | §IX-A，p29 | 作者的比较结论：学习方法更鲁棒，模型方法更精确，二者应互补（Table VI） |
| M11 | "Learning-based methods are potentially more robust, as they can adapt to unstructured scenarios that model-based methods struggle to explicitly address, such as recovering from a fall in an arbitrary configuration" | §VII-F Key Takeaways，p25 | 作者把“任意姿态下跌倒恢复”当作学习方法的优势场景，但本文没有展开方法 |

（注：作者的未来方向主要集中在数据规模、基础模型、触觉与硬件上；与适应/鲁棒/故障恢复直接相关的未来方向很少。）

## 5. 与上一篇综述相比
上一篇：Tang et al. 2024 《Deep Reinforcement Learning for Robotics: A Survey of Real-World Successes》——卡片 .../cards/2024_tang_realworld_drl.CN.md 目前不存在，由主编者补（已在 [逐轮迭代](../02_tree_iterations.CN.md) 对应轮次的变化表中完成对比）。
我只能给出这篇本身的特点：它不是 RL 综述，而是人形“基于模型 vs 学习”的全景综述，所以对 sim-to-real 的处理只有 §VII-A3 一小节；与以 RL 真实世界成功案例为主线的综述相比，它更强调“人形比四足难”（自由度高、不稳定，原文 §VII-A3）以及模型方法与 RL 的互补。

## 6. 对我们领域的空白说明
- M10 不确定性与 OOD 检测：未提及。只有两处泛谈“不确定性”：§II-B（p4）导航中的环境/模型不确定性；§VI-E（p18）基于模型优化是确定性的。没有任何学习策略的认知不确定性、集成、OOD 检测内容。
- M12 执行器故障/损伤容错：未提及（全文无 actuator failure/damage 相关论述）。
- M11 跌倒恢复：只一笔带过：§VII-F（p25）两处，一处“分层 RL 做 falling recovery 与踢球[282]”，一处 Key Takeaways 里"recovering from a fall in an arbitrary configuration [363]"。没有跌倒检测、安全着地、恢复后接回行走的讨论。
- M16 轮足混合：只一笔带过：§I（p1）"simple hands or wheeled legs [8]"；§VIII（p27）HYPERmotion 为轮足做 LLM 任务图。L12 未专门讨论。
- M3 鲁棒/对抗 RL、M5 元学习/在线适应、M6 显式参数估计：未提及（没有单独讨论；§VII-A 里 DR 是唯一的鲁棒性手段）。
- M9 安全 RL：只一两句：safety filter（p20）、约束 RL（p20）、“强化安全措施”（p25）。
- L9 真机试错风险：只提“安全顾虑/真机采集危险”（p20、p21、p22），没有谈硬件损坏、人工复位。
- L8 在线适应/持续学习：未提及（“adapt”仅用于技能泛化和 DR 层面）。
- L10 估计/适应可信度：未提及（仅上述基于模型的“确定性优化”一句）。
- NEW 节点：无需新增。

## 7. 可信度标注
- 全文来自 txt（pdftotext 两栏排版，部分页面如 p20 的 Fig. 10 文字与正文交错，我只选了能在单栏内连续匹配的引文；p20 DR 段落的后半句因被图打断没引）。
- 出处状态中“TMECH 2026 Vol.31 No.2 pp.2300–2330”来自第三方页面摘要（作者组与哈工大页面经一次网页搜索得到），未核对期刊官网/DOI，请主编者复核。
- 参考文献的年份/刊物取自综述参考列表；标“链接未核”的我没有核对 arXiv ID。Haarnoja 与 Radosavovic 的 Science Robotics 卷期取自综述参考文献（均 vol. 9, no. 89, 2024）。
- M13 行中 [304]/[305] 的题目是我从两栏参考列表里拼读出来的，标题措辞（如 HumanMimic 的副标题）可能不完整，仅作“AMP/GAIL 类”理解。
- 综述的“基模对比表 Table VI”中的评分（very high/low 等）作者自己注明多为 anecdotal（轶事性），不要当作定量数据。
