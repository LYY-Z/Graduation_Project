# 2024｜Rethinking Out-of-Distribution Detection for Reinforcement Learning: Advancing Methods for Evaluation and Detection
- 作者与单位：Linas Nasvytis（Harvard）、Kai Sandbrink、Jakob Foerster、Tim Franzmeyer、Christian Schroeder de Witt（均 University of Oxford）。来自首页。
- 出处与状态：**正式发表（会议论文，非综述）**：Proc. of the 23rd AAMAS 2024, Auckland, pp.1445 起（页码以 ACM DOI 10.1145/3605098.3635931 为准，页码未核）；arXiv 注释 "Accepted as a full paper to AAMAS 2024"。
- 链接：https://arxiv.org/abs/2404.07099
- 本地 PDF：`D:/LYY/Graduation_Project/01_papers/survey_tree/2024_nasvytis_ood_rl.pdf`（约 1.5 MB，共 11 页含附录）。
- 全文获取：已读全文（arXiv PDF v1）。txt：`S_N5_2024_nasvytis_oodrl.txt`（layout，双栏会错行，不适合核引文）、`R_N5_2024_nasvytis_oodrl.txt`（raw，按它核引文；引文中行尾连字符已去掉）。
- 覆盖范围：**这不是综述**，是方法 + 基准论文。入选理由：1) 它给出了 RL 里"观测型（sensory）vs 动力学型（semantic）"异常的最清晰定义，被后来的综述（卡 N5_2025_hodge_oodsafety §3.7）直接采用；2) 它是现有 RL-OOD 文献的"小综述"（§2 相关工作 + 附录 A.2 术语梳理）；3) 本领域找不到专讲 RL-OOD 的 2023–2026 正式综述（见回复中的检索记录）。
- 本卡读法：精读 §1、§2、§4、§5、§6、§7.4、§8、附录 A.2；略读表格数值。

## 1. 这篇论文怎么给方法分类
- §2.0.1 把已有 RL-OOD 检测分为：**不确定性法**（Sedlmeier 2019：用动作的认知不确定性给状态打异常分）；**基准类**（Mohammed & Valdenegro-Toro 2021；Danesh & Fern 2021，提出 RIQN）；**动力学预测误差法**（Haider et al. 2023 的 PEDM：概率集成学一步前向动力学，预测与实际比较，打异常分）。
- §4 术语：sensory anomaly（改观测、不改动力学，对应 covariate shift）/ semantic anomaly（改转移函数 P(s'|s,a)，对应 semantic shift）/ generalized OOD detection（两者皆检）。
- §5–6 方法：DEXTER（对状态窗口提时间序列特征 + 孤立森林集成）和 DEXTER+C（对累积异常分用 CUSUM 做序贯判决）；对照：PEDM / PEDM+C、统计学里的高维变点检测（OCD、Chan）。
- 映射：整体 → **M10**；PEDM 的前向动力学模型 → **M14**（相邻）；检测后"停止执行/触发应急动作" → **M9**。

## 2. 方法族与代表论文
| 节点 | 论文里的说法 | 代表论文（[论文引用]） | 论文对它的评价 |
|---|---|---|---|
| M10（输入/动作不确定性） | 用智能体动作的认知不确定性给状态异常打分，理由是数据稀疏处认知不确定性更高（§2.0.1） | Sedlmeier et al., "Uncertainty-based out-of-distribution classification in deep reinforcement learning", 2019（arXiv:2001.00496） | 称"to our knowledge ... the first practical method"；基准主要是观测噪声 |
| M10, M14（动力学预测误差） | 1 步前向动力学模型（概率集成）预测下一状态，与实际比较（§2.0.1） | Haider et al., "Out-of-Distribution Detection for Reinforcement Learning Agents with Probabilistic Dynamics Models", AAMAS 2023（链接未核） | 在 i.i.d.、时间独立异常上 SOTA；作者指出它对**时间相关的小异常基本失效**（§2.0.2, §7.3） |
| M10（RL 基准） | Cartpole/Pendulum 改重力、Pong 加观测噪声；7 个经典环境加各类观测噪声；Cartpole/HalfCheetah/Pusher/Reacher 改重力或速度倍数（§2.0.1） | Mohammed & Valdenegro-Toro 2021（arXiv:2112.02694）；Danesh & Fern 2021（arXiv:2107.04982） | 评价全部是经典控制/MuJoCo 小环境；无足式、无执行器故障 |
| M10（时序/序贯检测） | 时间序列特征 + 孤立森林；CUSUM 累积异常分（§6） | DEXTER / DEXTER+C（本文） | 小异常检出更好，大异常（severe）PEDM 更快（§7.4） |

## 3. 局限与开放问题（原文引用）
| 节点 | 原文（逐字） | 位置（§, PDF 页） | 白话解释 |
|---|---|---|---|
| M10, **观测型 vs 动力学型** | "sensory anomalies change the observation that the agent receives (e.g. adding observational noise), while leaving the underlying environment dynamics unchanged." | §4, p.3 | 观测型异常：看到的东西变，物理不变。 |
| M10, NEW-dynood | "semantic anomalies change the underlying environment dynamics (e.g. changing the gravity in the environment)." | §4, p.3 | 动力学型（语义）异常：环境转移函数本身变了。 |
| L10, M10 | "Such prediction models are unlikely to detect temporally-correlated anomalies which may only have a minor effect on the transition dynamics." | §2.0.2, p.2 | 一步预测误差法对"每步只偏一点、但持续相关"的异常基本看不出来。 |
| L6, M10 | "We argue that these scenarios fail to capture the temporally dependent nature of many real-world anomalies." | §1, p.1 | 现有基准多是 i.i.d. 噪声或时间无关异常，不像真实的持续性故障。 |
| L10, NEW-temporal | "the decision rules for online out-of-distribution detection rely only on the individual anomaly scores observed at each time step, instead of taking into account the full history of anomaly scores." | §2.0.2, p.2（原文 "the decision rules ... rely only on" 一句，中间有换行断句；本卡把 "the decision rules for online ..." 前的 "Third," 去掉） | 现有检测器逐步判决，不利用异常分的历史累积。 |
| M10 | "performs no better than random guessing" | §7.3, p.7（原句 "PEDM detector performs no better than random guessing in ARTS setting"） | 当前 SOTA（PEDM）在时间相关噪声基准上接近随机猜测。 |
| L1, L9 | "First, our evaluations are limited to simulated environments. Future work should test on sim-to-real settings." | §8, p.8 | 作者承认只在仿真验证，未上真机。 |
| M10 | "Second, we do not test on scenarios with noise that is correlated across dimensions." | §8, p.8 | 没有测多维相关异常（多个关节同时异常之类）。 |

## 4. 作者点名的未来方向（原文引用）
| 节点 | 原文（逐字） | 位置 | 白话解释 |
|---|---|---|---|
| M10, L9, L12(间接) | "This noise could come from physical disturbances such as a malfunctioning robot joint or a partially broken camera lens." | §8, p.8 | 作者认为"关节故障"这类持续、时间相关的扰动正是他们的基准想模拟的现实场景，但全文没有做任何关节/执行器实验。 |
| M10 | "Third, DEXTER uses a fixed window length to detect anomalies, which is fixed before interacting with the test-time environment." | §8, p.8 | 窗口长度固定；未来要做滑动/多尺度窗口。 |
| M10 | "a combination of both DEXTER" | §7.4, p.8（原句 "These results suggest that a combination of both DEXTER (DEXTER+C) and PEDM (PEDM+C) approaches might result in optimal outcomes."） | 小异常用时序法、大异常用一步法，两者合用最好。 |
| M10 | "the opposite holds true for severe anomalies" | §7.4, p.8（原句 "DEXTER (DEXTER+C) generally outperforms PEDM (PEDM+C) for minor anomaly scenarios, while the opposite holds true for severe anomalies."） | 严重异常时一步法更快。 |

## 5. 与上一篇综述相比
不适用（非综述）。与卡 N5_2022_lockwood_uncertaintyrl / N5_2022_sinha_systemood 的关系由主编者补；本文的术语被卡 N5_2025_hodge_oodsafety 采用。

## 6. 对我们领域的空白说明
- 实验环境全部是 Cartpole、Acrobot、Reacher、HalfCheetah、Pusher 等小环境（§7，表 2–4）；**无足式、无轮足、无接触丰富系统**。
- 动力学异常的注入方式是"改重力/动作倍数/给状态加噪声"，**没有执行器故障、没有摩擦/负载变化的结构化实验**（§2.0.1, §5）。"malfunctioning robot joint"只在 §8 的动机段出现一次。
- **输入层面的认知不确定性能否检测动力学变化**：论文只说 Sedlmeier 的认知不确定性法是用于观测型异常（§2.0.2 末、附录 A.2 说"focus of many previous works"是观测异常），没有实验检验"策略输入不确定性对动力学变化的灵敏度"。**判断：** 论文的发现（PEDM 的一步预测误差对小而持续的动力学变化近似随机，表 1–3）提示，仅靠一步或输入层面的分数可能漏检缓慢/微弱的动力学变化；但这是在小环境上的结果，不能直接搬到足式。
- 复合异常：附录 A.2 举例"冰雹同时改变观测和路面湿滑度"，并说好检测器应能同时检出两类；论文自己**没有**做同时叠加两类异常的实验。
- 站立 / 转向 / 恢复：未提及。M9 只在引言里提"自动靠边停车"类应急动作，未讨论。
- 闭环：检测在回路外观测状态，**没有讨论策略自身适应会让异常"被补偿掉"而变得不可见**。

## 7. 可信度标注
- 引文均核自 raw 版 txt，页码按 raw 版换页符计数；行尾连字符（如 under-lying）已去掉。双栏 layout 版会交叉，不用于核引文。
- §2.0.2 "the decision rules ..." 一条在原文是 "Third, the decision rules for online out-of-distribution detection rely only on the individual anomaly scores ..."，本卡截掉了前缀，并已在表中说明。
- 表 1–4 的数字是论文自己的仿真结果；"PEDM 接近随机"来自作者的 ARTS/ARNO/ARNS 基准，不能外推到真实机器人。
- 会议页码、DOI 的页码未核。
