# 2024｜Robot Model Identification and Learning: A Modern Perspective
- 作者与单位：Taeyoon Lee, Jaewoon Kwon（Naver Labs）；Patrick M. Wensing（University of Notre Dame）；Frank C. Park（Seoul National University）。
- 出处与状态：**正式发表**。Annual Review of Control, Robotics, and Autonomous Systems, 2024, Vol. 7, pp. 1–26。DOI 10.1146/annurev-control-061523-102310（Crossref / dblp 条目由检索确认；PDF 首页写的是 "Annu. Rev. Control Robot. Auton. Syst. 2024. 7:1–26"，DOI 栏是占位符）。
- 链接：DOI https://doi.org/10.1146/annurev-control-061523-102310 ；本卡所读 PDF 为美国 NSF 公开存取库（作者接受稿）https://par.nsf.gov/servlets/purl/10530091 ；**未找到 arXiv 版**（WebSearch 与 arXiv 标题检索均无；arXiv API 本次返回空，已记入检索记录）。本地：`01_papers/survey_tree/2024_lee_robotmodelid.pdf`
- 全文获取：已读全文主体（作者接受稿，共 26 页；其中参考文献约 p22–26）。txt：`S_2024_lee_robotmodelid.txt`、`R_2024_lee_robotmodelid.txt`，位于 scratchpad/r13/txt/。
- 覆盖范围：机器人"系统辨识（SysID，根据真机数据确定模型参数）/ 模型学习"综述，从经典惯量辨识到物理信息神经网络。**不是 DR vs 适应的综述，也不是足式专题**（足式只在浮动基座辨识、接触辨识、对称等变网络处出现）。选它是因为它是**唯一权威（Annual Reviews）且讲清"可辨识性 / 激励 / 数据不完备 / 结构误差"的综述**，正好回答"辨识在什么条件下失效"。几乎不涉及 DR 与在线适应策略的优劣比较。
- 本卡读法：精读 §1–§3、§4.4–4.5、§5、§6（含 Sidebars）；§4.2–4.3（黎曼几何参数空间）与参考文献略读，数学细节不进卡。

> 白话背景：**结构可辨识性**=参数能不能被输入输出行为唯一确定；**激励（excitation）**=让机器人动起来的方式要足够"丰富"，数据里才含足够信息；**结构误差**=模型形式本身错了，数据再多也修不好。

## 1. 这篇综述怎么给方法分类
- §2 背景（PDF 3–7）：一般非线性系统辨识；§2.1 参数可辨识性；§2.2 误差准则（equation error 单步预测误差 vs simulation error 多步仿真误差）；§2.3 误差来源（结构误差 / 随机误差 / 数据不完备）。
- §3 机器人模型辨识（PDF 7–11）：§3.1.1 固定基座；§3.1.2 浮动基座（人形、四足）；§3.2 有接触且无接触力测量。
- §4 参数几何（PDF 11–16）：惯量参数的黎曼几何、几何信息度量（最优激励设计）、几何正则化。
- §5 降低结构偏差（PDF 16–20）：§5.1 运动学-动力学联合辨识；§5.2 差异建模（物理模型 + 神经网络残差，含执行器网络）；§5.3 把物理先验（能量守恒、耗散、接触、图拓扑、等变性）放进数据驱动模型。
- §6 结论与 Summary Points（PDF 20–21）。

对应我们的节点：M2（整篇，尤其 §5.2 的执行器网络与 sim-to-real 动机）；M6（显式参数估计，其中"在线辨识"一笔）；M14（§5.3 学习式动力学模型）；L1（仿真差距）、L14（仿真接触的局限，§5.3.3）。M1 域随机化、M4 隐式适应、M5 元学习：**全文未作为主题讨论**。

## 2. 方法族与代表论文
| 节点 | 综述里的说法 | 代表论文（[综述引用]） | 综述对它的评价 |
|---|---|---|---|
| M2 经典惯量辨识（线性最小二乘 + 激励） | §3.1.1：刚体逆动力学对"基参数"线性，可用线性回归；最优激励轨迹用 Fisher 信息矩阵设计（Sidebar "The Data Collection Problem"）。 | 综述引用编号 (5) Swevers et al. 1997 Optimal robot excitation（参考文献第 5 条）；(15) 线性回归奠基工作；(16) 几何版本（均未逐条核对标题，链接未核） | 评价：对固定基座机械臂很成熟；对浮动基座难（§3.1.2）。 |
| M2 差异建模 / 执行器网络 | §5.2：物理模型 + 数据驱动残差；(8) 学一个把低层执行器指令映射到力矩的 RNN，用于带非线性弹性的执行器。 | (8) Hwangbo et al., Learning agile and dynamic motor skills for legged robots, Science Robotics 2019（参考文献第 8 条；链接未核）；(7) Choi et al., hybrid dynamic model for the ambidex tendon-driven robot（参考文献第 7 条） | 优点：比纯黑箱更省数据、更好泛化；缺点："不必然保留原物理模型的许多系统特性，必须在宽分布测试样本上验证"（§5.2, PDF 18）。 |
| M2 可微仿真式辨识（接触） | §3.2：用可微物理引擎的梯度做 shooting 辨识，主要用 simulation error。 | (39–45) 可微仿真辨识系列（本卡未逐条核对标题） | 接触下基于梯度的优化"是开放问题"（§3.2, PDF 11）。 |
| M2 几何正则化 | §4.4–4.5：用名义参数（CAD）做正则（MAP），用黎曼距离度量；实用可辨识参数比例有限。 | (57)(59)(61) 本团队的几何辨识工作（参考文献，未逐条核对） | 评价：显著改善小数据、噪声下的泛化（§4.5, PDF 16）。 |
| M6 在线辨识 / 自适应控制 | Sidebar "Geometric regularization in adaptive control"：几何自适应律的渐近解隐式正则；PE（持续激励，persistently exciting）轨迹下收敛到离初值 Bregman 距离最小的解。 | (61)(62) 几何自适应控制（参考文献，未逐条核对） | 只有一个侧栏，没有评价在线适应对 RL 策略的作用。 |
| M14 / 物理先验的学习模型 | §5.3：Lagrangian/Hamiltonian 网络、接触感知网络、GNN、等变网络。 | (73)(75)(88) 等（未核对）；(88) 多足机器人等变动力学建模 | 缺点：GNN 方法"目前限于仿真实验"（§5.3.4, PDF 20）。 |
| M1 / M3 / M4 / M5 / M9 / M10 / M11 / M12 / M16 / M17 | 全文未作为主题出现。"sim-to-real paradigm" 仅出现在摘要与引言作为动机（PDF 1）。 | — | — |

## 3. 局限与开放问题（原文引用）
| 节点 | 原文（逐字） | 位置（§, PDF 页） | 白话解释 |
|---|---|---|---|
| L1（辨识失效：数据不完备/激励） | "when data is collected from static postures of a robot, it inherently lacks complete information concerning the robot's inertial properties, irrespective of their structural identifiability." | §2.3.2, p7 | 机器人只停在静止姿态时采到的数据，天生不含惯量信息；就算参数在理论上可辨识也没用。（"静止数据不够"的直接依据；与我们"站立不动"相关，但原文说的是离线惯量辨识，不是在线适应。） |
| L1 / L8（辨识的"鸡生蛋"） | "solving data collection problems for identifying unknown parameters is somewhat akin to a chicken-and-egg problem in general robotics applications." | Sidebar, p8 | 为了辨识要让机器人做充分激励的动作，但没有准确模型就很难安全地做这些动作。 |
| L5 / L9 | "designing and executing dynamic motions safely without an accurate dynamics model can be challenging." | Sidebar, p8 | 同上：缺准确模型时安全地执行激励动作本身就难。 |
| L1（浮动基座） | "collecting sufficiently rich, dynamic data is often unattainable compared to the case for, e.g., fixed-based robot manipulators." | §3.1.2, p10 | 人形/四足这类浮动基座，较难采到足够丰富的动态数据。 |
| L1 | "This can often lead to highly biased parameter estimates that are not physically consistent and less generalizable" | §3.1.2, p10 | 数据不够丰富时，估计容易有偏、物理上不自洽、泛化差。 |
| L1（有效辨识数量） | "the fraction of practically identifiable parameters, among the structurally identifiable ones, is considerably restricted in practice, especially for high-dimensional systems such as humanoid robots." | §4.4, p15 | 理论上可辨识的参数里，实际能被数据可靠估出的只占一小部分，维度越高越明显。（多个参数同时要估时尤其受限。） |
| L3 / L1（结构误差） | "Even when abundant and comprehensive data samples are available, uncorrectable biases in the model structure can corrupt parameter estimates in unpredictable ways." | §2.3.1, p6 | 模型形式本身错了（如复杂摩擦、执行器动力学），数据再多，参数估计也会以不可预测的方式被污染。 |
| L1（耦合偏差） | "poorly identified kinematic parameters can lead to an uncorrectable bias in the dynamic model" | §5.1 / Summary 2, p17 | 运动学参数估不准，会在动力学辨识里造成无法纠正的偏差——**一类参数错了会拖累另一类的估计**，是对"多参数相互耦合"最接近的论述（针对机械臂的 kinematic/dynamic，不是 DR 参数）。 |
| L14 | "reliable gradient-based optimization of state trajectories undergoing contacts is, in general, an open problem" | §3.2, p11 | 带接触的轨迹做基于梯度的辨识仍是开放问题。 |
| L1（接触无力测量） | "Incorrect specification of the contact states can bias the resulting parameter estimates" | §3.2, p11 | 接触状态判错会使参数估计有偏——足式没有足底力传感器时尤其相关。 |
| L10 | "it is essential to carefully validate the model on a wide distribution of test samples to ensure its reliability and accuracy." | §5.2, p18 | 带神经网络残差的模型必须在宽分布样本上验证，否则不知道可不可靠（没有给出在线检测手段）。 |
| 在线 vs 离线 | "they are usually highly computationally demanding" | §2.2, p6（指 simulation error 准则）；同段说其非凸，"may not be suitable for, e.g., online identification or adaptive control" | 更准的多步误差准则太费算力、非凸，不适合在线辨识或自适应控制。 |

## 4. 作者点名的未来方向（原文引用）
| 节点 | 原文（逐字） | 位置 | 白话解释 |
|---|---|---|---|
| M2 → 任务对齐 | "system identification should not be considered an ultimate goal in and of itself, but rather a valuable tool for a wide range of targeted robotics applications." | §6, p21 | 辨识不是目的，而是服务任务的工具；作者说控制与 RL 社区正在做"与控制/任务目标对齐的辨识"（引用 (26)(89)(90)），但本文未展开。 |
| L5 / L9 | "Considering safety in high-performance control under model uncertainty is itself an important and active area of research" | Sidebar, p8 | 在模型不确定下做高性能且安全的控制本身是活跃研究领域（引的是另一篇综述 (13)）。 |
| L1 | "full precise identification of robot models is often impractical" | §4.5, p15 | 完全精确的辨识往往不现实，所以要把名义模型当先验用（正则化）。属于作者的实践立场。 |

注：本综述没有单独的"未来方向"小节；上面第一条出现在结论段，是作者最接近的展望表述（"representing exciting prospects"）。

## 5. 与上一篇综述相比
- 与同批卡 2025_bao_sim2real_adapt（Bao et al.）相比：Bao 把 SysID 当作"训练前对齐"的一环，只用两页讲；Lee 把 SysID 本身作为对象，补足了 Bao 完全没有的**可辨识性、激励、数据不完备、结构偏差**四个概念。Bao 说"辨识费力、抓不住慢漂移"，Lee 提供了其机理（可辨识参数比例有限、静止数据缺信息、结构误差）。
- 与 2021_ibarz_howtotrain 等无直接可比之处。
- 两篇都没有回答"何时应当适应、何时应当保守"。

## 6. 对我们领域的空白说明
- **适应何时更差 / DR vs 适应的取舍**：**未提及**。全文没有比较 DR 与在线适应；"randomization" 一词在全文 txt 中检索不到。
- **辨识在训练分布外失效**：只有数据层面的"数据不完备 / 结构误差"表述（PDF 6–7），**没有讲 RL 策略的训练分布外**。可借用的是类比：结构误差下"数据再多也不行"。（判断：这是对适应模块的类比，作者没有这样说。）
- **激励/可观测性**：本综述的强项，见 §3 前两行和 Sidebar；但全部针对**离线**辨识（设计激励轨迹再辨识）；**在线、任务执行期间的持续激励**只在 Adaptive Control 侧栏出现一次（PE 条件，PDF 16）。
- **多参数同时变化**：只有"实际可辨识参数比例有限"（PDF 15）和运动学-动力学耦合偏差（PDF 17）；**没有讨论多个物理量（负载+摩擦+执行器）同时变化时的混淆与可分离性**（L15）。
- **执行器故障/损伤（M12）**：**未提及**。执行器只作为"模型难建"的例子：(8) 执行器网络、"cascaded actuator dynamics"（PDF 6）。
- **轮足（M16）、跌倒恢复（M11）、站立/转向姿态、门控切换**：**未提及**。足式出现仅在浮动基座辨识（PDF 10）与等变网络（PDF 20）。
- M10 不确定性：只有"置信区间 / 可辨识性阈值（PDF 4、15）"这类参数估计层面的不确定性，没有 RL 策略层面的 OOD 检测。
- M1 域随机化：**未提及**；与 DR 的关系只能由读者推断（判断：Lee 的"名义参数 + 置信区间"可以为 DR 范围提供依据，但作者没有这样写；Bao 在 §III-C 里写了这一点）。

## 7. 可信度标注
- 读的是 NSF PAR 提供的作者接受稿（含 "please add article doi" 占位），页码与期刊页码（1–26）一致；与正式版排版可能略有出入，引文以此 PDF 为准。
- 引文均从 txt 取得并做了去空白字符串比对来确认页码；§3 第 12 行中的第二半句（"may not be suitable for…"）取自同一段但未放进引号。
- 参考文献标题大多未逐条核对（表中"未逐条核对"）。(8) 与 Hwangbo 2019 的对应来自参考文献第 8 条前面的作者列表与标题片段 "Learning agile and dynamic motor skills for legged robots"，已在 txt 参考文献区看到。
- 拿不准：（1）§4.2–4.3 数学细节略读；（2）把 Lee 归入"sim-to-real 适应"只是话题相关，不是它的主题；（3）"静止数据不够"是对离线惯量辨识的论断，不能直接推广到在线适应。
