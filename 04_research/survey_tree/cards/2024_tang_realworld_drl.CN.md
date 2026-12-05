# 2024｜Deep Reinforcement Learning for Robotics: A Survey of Real-World Successes

- 作者与单位：Chen Tang, Ben Abbatematteo, Jiaheng Hu, Rohan Chandra, Roberto Martín-Martín, Peter Stone（德州大学奥斯汀分校；Chandra 为弗吉尼亚大学；Stone 同时在 Sony AI）
- 出处与状态：正式发表。Annual Review of Control, Robotics, and Autonomous Systems, vol 8, pp.153-188, 2025（2024-11-26 先在线发表）。DOI: 10.1146/annurev-control-030323-022510（经 WebSearch 核对出版社页面；Stone 个人主页写作 2024，以出版社 2025 为准）。arXiv v3 的版头 DOI 仍是占位符。
- 链接：arXiv https://arxiv.org/abs/2408.03539 ；正式版 https://doi.org/10.1146/annurev-control-030323-022510
- 全文获取：已读全文（arXiv PDF v3，正文约 28 页，加参考文献共 48 页）
- 覆盖范围：整个机器人领域的深度强化学习（DRL）真机成功案例：移动（运动 locomotion + 导航）、固定基座操作、移动操作、人机交互、多机器人。足式运动只占 §4.1 的一小节（四足、双足、四旋翼），不是专门的足式综述；不含轮足运动专节，只在导航里提到一篇轮足工作。
- 本卡读法：精读 §3.4（成熟度等级）、§4.1 全部（运动）、§4.2.2 与 §4.2.4（足式导航、与运动结合）、§5 全部（总趋势与开放问题）；§4.3 以后（操作、HRI、多机器人）只用关键词扫读，不作内容依据。

## 1. 这篇综述怎么给方法分类

它用四条轴给每篇论文打标签（§3，图 1）：
1. 机器人能力（§3.1）：单机器人（移动 = 运动 + 导航；操作；移动操作）与多主体（人机交互、多机器人）。
2. 问题表述（§3.2）：动作空间（底层关节 / 中层任务空间 / 高层技能）、观测空间（高维图像 / 低维状态）、奖励（稀疏 / 稠密）。
3. 解法（§3.3）：仿真器用法（零样本 sim-to-real [训练只在仿真，不经真机微调直接上机]、少样本、直接真机学习）、是否学模型、是否用专家数据、策略优化算法（规划 / 离线 / off-policy / on-policy）、网络结构。
4. 真机成功等级（§3.4，六级）：Level 0 只在仿真；1 有限实验室条件；2 多样实验室条件；3 受限的真实工况；4 多样的真实代表性工况；5 已部署在商品化产品上。作者承认这是按论文自述实验来估的，带主观性。

运动一节（§4.1）的内部分类按"系统动力学复杂度"：四足 → 双足 → 四旋翼。技术点用问题驱动方式讲（缩小 sim-to-real 差距 / 看不见的地形接触信息 / 多样化训练 / 外感知 / 高级技能 / 多技能整合 / RL 算法选择）。

对应我们的节点：M2、M1、M8、M4、M17、M11、M13、M7、M14、M16（仅导航部分）。该综述没有 "鲁棒 / 适应 / 恢复" 的专门分类，这些内容散在各技术点里。

## 2. 方法族与代表论文

| 节点 | 综述里的说法 | 代表论文（[综述引用]） | 综述对它的评价 |
|---|---|---|---|
| M2 执行器建模 | 缩小四足 sim-to-real 的第一招：用真机数据学执行器模型（解析式或神经网络）提升仿真保真度（§4.1.1，p6） | Sim-to-real: Learning agile locomotion for quadruped robots（Tan 等 2018，RSS，链接未核）；Learning agile and dynamic motor skills for legged robots（Hwangbo 等 2019，Sci. Robot. 4(26)，链接未核） | 作为零样本迁移的关键配料列出，没有单独评价优缺点 |
| M1 域随机化 | 第二招：随机化动力学参数，甚至随机化形态以泛化到没见过的四足（§4.1.1，p6）；四旋翼也用（§4.1.3，p9）；DrEureka 用 LLM 自动配置（§5，p28） | GenLoco: Generalized locomotion controllers for quadrupedal robots（Feng 等 2023，CoRL，链接未核）；Tan 2018、Hwangbo 2019 同上 | 把它当成成熟方案的一部分；只在 §5 提到"靠手工经验"的问题 |
| M8 学习+模型基控制 | 第三招：RL 策略下接模型基底层控制器，处理动力学偏差与外扰并提高学习效率；接口可在关节位置、腿姿态、步态参数、宏动作等层次（§4.1.1，p6）；稀疏落足点用 RL 跟踪轨迹优化给出的落脚点（p7）；双足也常用（§4.1.2，p9） | DTC: Deep tracking control（Jenelten 等 2024，Sci. Robot. 9(86)，链接未核）；RLOC: Terrain-aware legged locomotion using reinforcement learning and optimal control（Gangapurwala 等 2022，IEEE T-RO 38(5)，链接未核）；CAJun: Continuous adaptive jumping using a learned centroidal controller（Yang 等 2023，CoRL，链接未核） | 正面评价（鲁棒、省样本）；§5 说端到端与混合模块化"没有哪种普遍更好"（p28） |
| M4 隐式适应/特权学习 | 地形与接触信息看不见，常用特权学习：先训带特权地形信息的教师，再蒸馏到只用真实传感器的学生；或用状态估计+非对称 actor-critic，输入常带历史观测（§4.1.1，p7）；RMA 从四足移植到双足与四旋翼（§4.1.4，p9） | RMA: Rapid motor adaptation for legged robots（Kumar 等 2021，RSS，链接未核）；Learning quadrupedal locomotion over challenging terrain（Lee 等 2020，Sci. Robot. 5(47)，链接未核）；Learning robust perceptive locomotion for quadrupedal robots in the wild（Miki 等 2022，Sci. Robot. 7(62)，链接未核）；Adapting rapid motor adaptation for bipedal robots（Kumar 等 2022，IROS，链接未核） | 正面：称其为"通用技术"，跨形态通用 |
| M6 显式状态估计 | 作为特权学习的另一条路：状态估计网络+非对称 actor-critic（§4.1.1，p7） | DreamWaQ: Learning robust quadrupedal locomotion with implicit terrain imagination via deep reinforcement learning（Nahrendra 等 2023，ICRA，链接未核）；Learning quadrupedal locomotion on deformable terrain（Choi 等 2023，Sci. Robot. 8(74)，链接未核） | 只作并列方案，无比较评价 |
| M17 感知运动 | 外感知（高度图、深度图、RGB）对稳健上楼梯等重要；用仿真传感器噪声、深度图后处理、真实样本训练视觉编码器缩小感知 sim-to-real 差距（§4.1.1，p7） | Legged locomotion in challenging terrains using egocentric vision（Agarwal 等 2023，CoRL，链接未核）；Learning visual locomotion with cross-modal supervision（Loquercio 等 2023，ICRA，链接未核）；Neural volumetric memory for visual locomotion control（Yang 等 2023，CVPR，链接未核） | 正面 |
| M11 跌倒恢复 | 跌倒恢复是"尤其对真机 RL 自动复位"重要的技能，已有多篇训练（§4.1.1，p8）；双足缺乏恢复能力，限制了真机试错（§4.1.2，p9） | Robust recovery controller for a quadrupedal robot using deep reinforcement learning（Lee 等 2019，arXiv:1901.07517，来自参考文献）；Legged robots that keep on learning: Fine-tuning locomotion policies in the real world（Smith 等 2022，ICRA，链接未核）；Demonstrating a walk in the park: Learning to walk in 20 minutes with model-free reinforcement learning（Smith 等 2023，RSS，链接未核） | 指出局限：只在平地验证过 |
| M13 运动先验/模仿 | 动作模仿奖励是学自然多样运动技能"广泛使用的统一做法"；能量最小化也能自发出现步态转换（§4.1.1，p8） | Adversarial motion priors make good substitutes for complex reward functions（Escontrela 等 2022，链接未核）；Advanced skills through multiple adversarial motion priors in reinforcement learning（Vollenweider 等 2023，ICRA，链接未核）；Minimizing energy consumption leads to the emergence of gaits in legged robots（Fu 等 2022，CoRL，链接未核） | 作为解决"多技能需要统一奖励"的办法之一 |
| M7 真机训练/微调 | 少样本适应和真机 RL（模型无关或基于模型）存在，最佳成绩来自 off-policy RL 的真机微调与从头学习，但"大多只在有限实验室验证"（§4.1.1，p8）；§5 单列"真机学习" | Legged robots that keep on learning（Smith 2022）；Demonstrating a walk in the park（Smith 2023）；Grounded action transformation for sim-to-real reinforcement learning（Hanna 等 2021，Mach. Learn. 110(9)，正文称 GAT，NAO 双足，链接未核） | 明确定位为"尚未成熟"，是开放问题 |
| M14 世界模型 | 只作为真机 RL 的一例：基于模型的真机学习 | DayDreamer: World models for physical robot learning（Wu 等 2023，CoRL，链接未核） | 同上，提到而已 |
| M9 安全与约束（只在导航/§5） | §4.2.2 提到恢复策略与学到的 reach-avoid 价值网络协调（p12）；§5 谈安全探索与自动复位（p26） | Agile but safe: Learning collision-free high-speed legged locomotion（He 等 2024，RSS，链接未核） | 称这类机制"多数领域仍缺" |
| M16 轮足混合 | 仅一篇：轮足机器人城市千米级导航（§4.2.2，p12）；§5 把"轮足导航"作为技能组合的新可能（p27） | Learning robust autonomous navigation and locomotion for wheeled-legged robots（Lee 等 2024，Sci. Robot. 9(89)，链接未核） | 只作为"运动与导航结合"的成功例子，没有专节 |
| M15 基础模型 | §5：LLM 自动设计奖励与域随机化配置；VLM/LLM 带来语言条件策略（p28） | DrEureka: Language model guided sim-to-real transfer（Ma 等 2024，RSS，链接未核） | 展望性正面 |

## 3. 局限与开放问题（原文引用）

| 节点 | 原文（逐字） | 位置（§, PDF 页） | 白话解释 |
|---|---|---|---|
| L1 | "The main challenge lies in the sim-to-real gap in quadrupeds' intrinsic dynamics." | §4.1.1, p6 | 四足盲走的主要难点是机器人自身动力学的 sim-to-real 差距（执行器、延迟等），这正是 M2、M1 要解决的 |
| L9 / L11 | "However, both jumping and fall recovery have only been validated on flat surfaces so far." | §4.1.1, p8 | 跳跃和跌倒恢复只在平地验证过，换到复杂地形是否还行没证据 |
| L8 / L4 | "However, most works along this line have only been validated in limited lab settings." | §4.1.1, p8 | 真机微调与真机 RL 大多只在受限实验室里验证，在线适应还不成熟 |
| L9 | "The limited real-world learning examples are likely due to bipeds' limited recovery capabilities, which hinder their resilience in trials, particularly their ability to auto-reset." | §4.1.2, p9 | 双足摔倒后恢复不了、不能自动复位，所以很少敢在真机上学习（试错风险高） |
| L5 | "the quadruped dynamics are inherently more stable, whereas bipeds and quadrotors are more prone to catastrophic failures under control errors, imposing higher requirements on both robustness and precision of control (63)." | §4.1.4, p9 | 四足本身稳定，所以 DRL 成熟；双足、四旋翼一出错就灾难性失败，对鲁棒性要求更高 |
| L8 / L9 | "Even in the mature quadruped locomotion domain, open questions remain, such as 1) effectively integrating locomotion with downstream tasks via RL, and 2) enabling efficient and safe real-world learning." | §4.1.4 Key Takeaways, p10 | 即便四足已成熟，仍剩两件事：把运动接到下游任务；高效且安全地在真机上学习 |
| L5 / L9 | "Such mechanisms are still missing in most problem domains and present an opportunity for future development, especially for safety-critical applications (92, 102)." | §5 Real-World Learning, p26 | "自动复位 + 安全探索"在多数领域还没有，尤其是对安全关键应用 |
| L9 | "To date, human-in-the-loop learning (for resets and safety) is currently the only alternative (92), leaving automated real-world learning a desirable future capability." | §5, p26 | 目前真机学习靠人在旁边复位、保安全；自动化的真机学习还没有 |
| L7 | "designed with heavy engineering efforts, particularly in locomotion and navigation (Table 2)" | §5 Designing Principled Approaches, p27 | 运动与导航的成功大多靠花大量人工去设计稠密奖励 |
| L6 | "This highlights the need for standard evaluation protocols and benchmarks for real-world performance." | §5 Benchmarking, p28 | 各论文测试条件和指标不同，没法直接比较；需要标准化真机评测 |
| L3 / L5 | "Yet, involving locomotion complicates the training of long-horizon navigation policies, which requires future developments to stabilize learning." | §4.2.4, p13 | 把低层运动放进导航训练里，训练难、不稳定 |
| L4 | "However, the maturity of state-of-the-art DRL solutions varies significantly across different robotic applications." | §1, p2 | 不同应用成熟度差别大（作者分级的出发点） |

## 4. 作者点名的未来方向（原文引用）

| 节点 | 原文（逐字） | 位置 | 白话解释 |
|---|---|---|---|
| M7 / M9 | "The first issue is how to collect many useful experiences in a safe manner?" | §5 Real-World Learning, p26 | 真机学习的第一个问题：怎样安全地收集大量有用经验 |
| M9 / M7 | "To date, human-in-the-loop learning (for resets and safety) is currently the only alternative (92), leaving automated real-world learning a desirable future capability." | §5, p26 | 方向：自动化的真机学习（自动复位、安全探索，甚至靠硬件被动保安全） |
| M11 / M9 | "Fall recovery is another essential skill, especially for automatic reset in real-world RL (48, 53)." | §4.1.1, p8 | 跌倒恢复被看作真机 RL 的"使能技能"：先能自己爬起来，才谈得上真机学习 |
| L11 / M13 | "Learning multiple skills jointly has also been shown effective in fostering policy robustness (63)." | §4.1.1, p8 | 多技能联合训练可以提高鲁棒性（引用 (63)，双足工作） |
| M15 / M1 | "the recently introduced DrEureka (212) algorithm leverages large language models (LLMs) to automate reward design and domain randomization configuration for sim-to-real transfer without manual tuning." | §5 Leveraging Foundation Models, p28 | 用大模型自动设计奖励和域随机化范围，减少人工调参（直接对应 L2、L7） |
| M8 / L11 | "Neither approach is universally superior." | §5, p28（前文说 end-to-end 与 hybrid modular 的效果因问题而异） | 端到端与混合结构各有适用面，需要有原则的研究 |
| L6 | "This highlights the need for standard evaluation protocols and benchmarks for real-world performance." | §5, p28 | 方向：做标准化真机评测 |

（§5 的其它方向：提高稳定性与样本效率（off-policy / offline / 与基于模型方法结合，p26）、长时程任务与技能组合（p27）。这些不是足式专属，卡里不逐字引。）

## 5. 与上一篇综述相比

由主编者补（已在 [逐轮迭代](../02_tree_iterations.CN.md) 对应轮次的变化表中完成对比）。（上一篇应是 Ha 等 2024 "Learning-based legged locomotion: state of the art and future perspectives"，当前 cards 目录中未见其卡片。）仅记录本篇相对足式专论的差异：本篇是跨领域的"成熟度地图"，给足式运动一个明确分级（四足接近 Level 5，双足、四旋翼偏低），但对足式内部的适应与恢复细节讲得很浅。

## 6. 对我们领域的空白说明

- M3 鲁棒/对抗 RL：未提及（全文只在多机器人语境出现一次 "adversarial"，与鲁棒 RL 无关，p5）。
- M5 元学习/在线适应：未提及（无 meta-RL 相关词）。仅 RMA 以"隐式适应"形式出现。
- M10 不确定性与 OOD 检测：未提及。全文无 uncertainty、out-of-distribution 字样。
- M12 执行器故障/损伤容错：未提及（无 fault、damage 字样）。
- M14 世界模型：只一笔带过，仅作真机 RL 例子（DayDreamer，§4.1.1 p8 的引用列表）。
- M11 跌倒恢复：只提一句：训练过多篇但只在平地验证；双足缺恢复能力（§4.1.1 p8、§4.1.2 p9）。没有讨论"恢复技能如何接回正常运动"。
- M9 安全：只在 §4.2.2（p12 提到恢复策略）与 §5（p26）出现，并且是笼统讨论；无任何安全滤波、约束 RL 方法的评述。
- M16 轮足：只提一句，Lee 等 2024 的城市千米级导航（§4.2.2 p12），§5（p27）再提"wheel-legged navigation"；无轮足运动控制专节。（L12 的证据：空白本身。）
- L10 估计/适应是否可信：未提及。
- L13 可解释性：只对导航与自动驾驶一笔带过（§4.2.4，p13），未用于运动。
- L14 仿真局限：只一句"地形接触动力学复杂 / 可变形地形需更高级地形模型"（§4.1.1，p7）。
- L2 域随机化过于保守：未专门评价；只在 §5 说设计选择靠专家经验与启发式（p27）。
- 综述自己的"成熟度等级（Level 0-5）"可用来给每个节点标注"真机成熟度"：四足被列为已有商业部署（ANYbotics、Swiss-Mile、Boston Dynamics；§4.1.1 p6，§1 p2）；双足相对有限；四旋翼多数测试停在受控室内（§4.1.4，p9）。

## 7. 可信度标注

- 全部引文均来自 arXiv v3 全文，并按 PDF 页码核对过。部分引文含引用编号（如 (63)）按原样保留。
- 方法表中"代表论文"取自综述正文引用与参考文献（编号 28-54、63、95-100、212 等）；标题、年份、期刊均取自参考文献列表，arXiv/DOI 链接除 Lee 2019 的 arXiv:1901.07517 和本综述自身外一律"链接未核"。
- 方法表（§2）中少数"评价"列（如"正面评价"）是我对作者语气的判断，原文没有明确评分。
- 成熟度等级的具体分数表（Figure 2 右图的颜色标签）在 pdftotext 中是图形，未抽取，所以每篇论文具体被评了哪一级这里没有逐篇列出，需要看原图。
- "Level 5 : deployed on commercialized products"（p6）和"工作示例"之外的 §4.3-§4.5 没精读，本卡不引用其内容。
