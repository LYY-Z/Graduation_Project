# 2025｜Robust Gymnasium: A Unified Modular Benchmark for Robust Reinforcement Learning
- 卡片类型：**基准论文（benchmark paper），不是综述**。配套综述卡见 `2024_schott_robustdrl.CN.md`。
- 作者与单位：Shangding Gu*, Laixi Shi*, Muning Wen, Ming Jin, Eric Mazumdar, Yuejie Chi, Adam Wierman, Costas Spanos；UC Berkeley、Caltech、上海交大、Virginia Tech、CMU（*同等贡献）。
- 出处与状态：**正式发表（ICLR 2025）**。依据：PDF 首页页眉 "Published as a conference paper at ICLR 2025"；arXiv 摘要页的 Comments/Journal 栏为空。arXiv 只有 v1（2025-02-27）。
- 链接：arXiv https://arxiv.org/abs/2502.19652 ；代码与站点 https://robust-gym.github.io/ 。
- 全文获取：已读全文（arXiv PDF v1，共 29 页：正文 11 页 + 参考文献 + 附录 A–E）。PDF 保存：`01_papers/survey_tree/2025_gu_robustgymnasium.pdf`（16 MB）。txt：`S_2025_gu_robustgymnasium.txt`、`R_2025_gu_robustgymnasium.txt`。
- 覆盖范围：60+ 个机器人与控制任务（MuJoCo、Fetch、Robosuite、HumanoidBench 等，含四足 Ant 与双足/人形），统一的"带扰动的 MDP"框架；评估标准 RL、鲁棒 RL、安全 RL、多智能体 RL 的基线。**不含 Isaac 一类的大规模足式仿真，不含执行器故障专项。**
- 本卡读法：精读 摘要、§1、§2、§3、§4、§5、附录 A、附录 C、附录 E；附录 B 的补充实验只略读。

> 白话背景："基准（benchmark）"= 一套统一的测试题。这篇把"鲁棒 RL"要考的干扰种类统一成几个"扰动器（disruptor）"，让不同算法可以在同一套题上比较。

## 1. 这篇论文怎么给不确定性来源分类
- §2.1（PDF 4）：把 MDP 加上三个扰动器，得到 Disrupted-MDP：**观测扰动器**（扰动智能体看到的状态 s 和奖励 r）、**动作扰动器**（扰动实际执行的动作 a）、**环境扰动器**（改变真实的转移 P 和奖励函数 r）。作者称这是"types of uncertainty addressed in prior robust RL studies"的分类汇总。
- §3.2（PDF 6–7）：扰动**模式**四种：随机扰动（高斯/均匀）、对抗扰动（含 LLM 当对手）、内部动力学偏移（环境扰动器，如躯干长度 0.3→0.5）、外部干扰（风、摩擦、人为介入）；另有频率（逐步、逐回合、间隔）。
- §3.3（PDF 7–8）：任务构造三步（选任务基 → 选扰动器与模式 → 定频率）；"高级模式"允许**多个扰动器组合**。
- 对应：M3（鲁棒/对抗 RL 的评测）；M1（"random disturbance" 对环境参数加噪≈域随机化的评测形式，判断：作者没有用 "domain randomization" 这个词做分类）；L6 评测与基准不统一（本文的动机）；L15 多因素同时变化（只在框架层支持）。

## 2. 组合扰动如何构造与报告（本任务重点）
**事实**
- 框架允许组合：§3.3 "A combination of disruptors allows users to select multiple disruptors, such as an observation-disruptor and an environment-disruptor"（PDF 7–8，句子跨换页，中间隔着 Fig. 4）。附录 C 中的 Robust Non-Stationary Tasks 同时扰动重力与风速（Ant）或躯干与脚长度（Hopper）（PDF 22，实验 Fig. 6a-b，PDF 9）。
- **但实验设计里，每个实验只开一类扰动器**：§4.1 观测和动作分开做 HalfCheetah（Fig. 5，PDF 8–9）；§4.2 环境扰动单独做；§4.3 安全 RL 的动作扰动与代价信号扰动分开做；§4.4 多智能体的状态/动作/奖励攻击分图（Fig. 8，PDF 10）。**没有任何一张图是"观测+动作+环境"同时开、再与单项对比的**（我逐节核对 §4.1–4.5 与图 5–10；附录 B 只略读，未发现这类实验，但没有逐图核实）。
- Fig. 6a 里"重力+风"是同一个环境扰动器内的**两个参数同时变**，但没有拆分"只变重力/只变风"的对照；因此**两个因素的交互没有被量化**（判断：基于正文与附录 C 描述，未见拆分对照）。

**评测协议**
- 两种评测过程（§4, PDF 8）："In-training: the disruptor simultaneously affects the agent and environment during both training and testing at each time step" 与 "Post-training: the disruptor only impacts the agent and environment during testing"。
- 指标（§4, PDF 8）："we usually use the performance in the original (deployment) environment as the robust metric for evaluations." 并说明存在 CVaR（风险敏感指标）、最坏/平均性能等其他指标，但没有使用。
- 种子与统计（附录 E, PDF 25）："typically using 3–5 seeds"；单智能体 3 个种子，多智能体 5 个种子，所有基线用同一批种子。图为训练曲线，**正文未报告置信区间或显著性检验**（判断：基于正文图与 §4 文字，未见报告）。

## 3. 局限与开放问题（原文引用）
| 节点 | 原文（逐字） | 位置（§, PDF 页） | 白话解释 |
|---|---|---|---|
| L6 | "Current robust RL policies often focus on a specific type of uncertainty and are evaluated in distinct, one-off environments." | 摘要, p1 | 现有鲁棒 RL 通常只针对一种不确定性，且各用各的测试环境，难以互相比较。 |
| L15 | "only a few works consider more complex scenarios that more than one disruptors are involved" | 附录 A, p19 | 作者承认：同时涉及多种扰动器的工作"只有少数"。（原文语法如此。） |
| L6 / L3 | "Our findings reveal that current algorithms often fall short of expectations in challenging tasks, even under single-stage disruptions" | §1, p3 | 连**单一阶段**的扰动下，现有算法在难任务上都不达标；多扰动叠加更无从谈起。 |
| L6（统计） | "we aim to balance computational costs and experimental rigor by typically using 3–5 seeds in our experiments." | 附录 E, p25 | 只用 3–5 个随机种子，作者承认是成本与严谨之间的折中。 |
| L12 / M12（弱相关） | "This set of tasks are vulnerable to disturbance like one leg of a quadruped robot is malfunctioning" | §3.1, p6 | 在多智能体 MAMuJoCo 的介绍里提到"四足一条腿故障"的可能，但**没有对应的故障实验**（实验只加高斯噪声，§4.4）。 |

## 4. 作者点名的未来方向（原文引用）
| 节点 | 原文（逐字） | 位置 | 白话解释 |
|---|---|---|---|
| L6 | "We recognize the importance of robust experimental evaluation and intend to include additional seeds in future studies to further examine RL robustness." | 附录 E, p25 | 以后会加种子数。 |
| L6 / M3 | "The results highlight the deficiencies of current algorithms and motivate the development of new ones." | §5, p11 | 结论只说"现有算法不足，需要新算法"，没有给出具体的未来研究清单，也没有单独的局限小节（判断：全文未见 Limitations 小节）。 |

## 5. 与综述的关系
- 综述 `2024_schott_robustdrl.CN.md` §7（PDF 64–65）把 Robust-Gymnasium 与 RRLS 并列为"RL 专用鲁棒性库"，评价为 "relatively young and less mature"。
- 与 RRLS（Zouitine et al. 2024，本文附录 A 称它是此前唯一专门的鲁棒基准）对比：本文自述 RRLS 只含 6 个 MuJoCo 控制任务、针对环境偏移，而本文扩展到观测/动作/奖励/环境多阶段（附录 A, PDF 18）。
- 与 Dulac-Arnold et al. 2021（"Challenges of real-world RL"）：本文没有引用它的 9 个挑战框架（判断：我在本文参考文献中未检索到，未逐条核验）。

## 6. 对我们领域的空白说明
- **组合扰动**：框架支持，实验没做；没有"联合 vs 单独"的交互分析，也没有给出组合扰动的推荐配置或叠加规则。
- **执行器故障 M12**：动作扰动器只有噪声/对抗模式（§3.2），故障（某电机增益下降、卡死）不是内置模式；唯一相关的是 §3.1 里一句"一条腿故障"的叙述（PDF 6）。
- **足式/轮足 M16、L12**：任务里有 Ant（四足）、HumanoidBench；**没有 Go1/Go2 类真实四足模型，没有轮足**。
- **适应与鲁棒后备**：被测基线是 PPO/SAC 与鲁棒 RL（OMPO、RSC、ATLA、DBC）；没有 RMA/历史编码类自适应方法，也没有"按不确定性切换"的方法。
- **站立不动/姿态/转向**：未提（任务以前进、操作为主）。
- **M10 不确定性**：未提。
- **评测报告**：训练曲线 + 3–5 种子，没有统一的"最坏情形/平均/分位"汇报规范。

## 7. 可信度标注
- 全部引文来自 arXiv v1 txt，页码 = 换页符数 + 1；页眉写明 ICLR 2025。
- 文中"逐图核对实验是否开多类扰动"覆盖了正文图 5–10 与附录 C，附录 B 的补充图只略读。
- 对 Dulac-Arnold 2021 的关系是判断，不是读到的事实。
- 备选（未制卡）：RRLS = Zouitine et al. 2024, arXiv:2406.08406（只环境偏移，被 Robust-Gymnasium 覆盖）；Dulac-Arnold et al. 2021, "Challenges of real-world reinforcement learning: definitions, benchmarks and analysis", Machine Learning 110, arXiv:2003.11881（经典，但同时多因素组合的评测不是它的重点，也不是 2023–2026）。这两篇本轮**仅题录/记忆，未下载未读**。
