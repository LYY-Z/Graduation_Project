# 2026｜Evolution of humanoid locomotion control
- 作者与单位：Yan Gu、Guanya Shi、Fan Shi、I-Chia Chang、Yen-Jen Wang、Qilong Cheng、Zachary Olkin、Ivan Lopez-Sanchez、Yunchu Feng、Jian Zhang、Aaron D. Ames、Hao Su*、Koushil Sreenath*（*通讯；共 13 人）。PDF 首页列出的单位：Purdue 机械工程、CMU 机器人所、新加坡国立大学电子与计算机系、UC Berkeley 机械工程、NYU Tandon、Caltech、Meta Platforms。作者与单位的上标在文本里丢失，只能确认 Su 的邮箱是 NYU、Sreenath 的邮箱是 Berkeley；其余对应关系未核。
- **提醒：一作不是 2025 年那篇的一作。** 本篇一作是 **Yan Gu**（Purdue），2025 T-Mech 综述（已有卡 `2025_gu_humanoid.CN.md`）的一作是 **Zhaoyuan Gu**（Georgia Tech）。两篇只有姓相同；对照 2025 卡的作者名单，两篇只有 Guanya Shi 一人重合。本篇把 2025 篇当作"别人的综述"引用（参考文献 15，§Introduction p1："Gu et al. (15) surveyed whole-body loco-manipulation emphasizing system integration rather than the evolution of control frameworks."）。所以任务说明里写的"同一一作"不成立，请主编者改。
- 出处与状态：**正式发表**，Science Robotics 11(117), eaed3973，DOI 10.1126/scirobotics.aed3973；文章类型 Review（页眉 "Science Robotics | Review"，专题 "HUMANOID ROBOTS"）。PDF 末页显示：Submitted 6 November 2025；Accepted 22 July 2026；Published 19 August 2026。版权为作者所有、AAAS 独占许可。
- 链接：https://www.science.org/doi/10.1126/scirobotics.aed3973（取自 PDF 末页）；无 arXiv 版（未查）。
- 全文获取：已读全文（期刊版 PDF，共 20 页；正文 + 图表约 13 页，参考文献约 p13–19，p19–20 为致谢/利益声明/引用页）。
- 覆盖范围：双足人形的**运动控制**演化：经典控制（反馈、轨迹优化、MPC）→ 基于学习（仿真 RL、真机数据、模型引导 RL）→ 新兴生成式（扩散、世界模型、VLA/基础模型），再加"下一代"挑战与入门指南。感知、任务规划、状态估计"只在与控制设计直接相关时才讨论"（§Introduction p1）。不是专讲足式适应/故障；四足只当作 RL 的先行者出现。
- 本卡读法：全文精读（正文每页都读了），参考文献只查被正文引用的几条（111、130、135、157、173、175–176、190–191、198、257–258）。关键词检索只在正文（p1–13）里做，不含参考文献。页码均为 PDF 页码（与页眉 "N of 19" 一致）。

## 1. 这篇综述怎么给方法分类
它按"范式的时间演化"分三大段，再用三条"共同原理"把它们串起来：
- **经典控制**（§Modeling and classical control，p2–6）：物理模型（解析/全阶/降阶/仿真器，p3–4）→ 实时反馈（线性：ZMP、Raibert、捕获点；非线性：CLF-QP、WBC，p5）→ 预测控制（离线轨迹优化 HZD；在线 MPC，p5）→ "经典控制的性能边界"小结（p5–6）。
- **基于学习的控制**（§Learning-based control，p6–10）：纯仿真 RL（GPU 并行仿真、PPO、域随机化、课程、师生/非对称 actor-critic、隐式感知，p7–8）；真机/人类数据（动作模仿、系统辨识与执行器网络、学习真机动力学/残差，p8）；"与经典控制的内在联系"（p8–9）；"合并经典控制与 RL 以兼顾性能、鲁棒性与安全"（模型引导 RL，p9）；"学习控制的性能边界"小结（p9–10）。
- **新兴前沿**（§Emerging frontiers，p10–12）：五个转变——判别→生成、单模态→多模态、单任务→多任务、运动→移动操作、离线训练→**测试时适应**（图 5，p10）；再讲"下一代人形"：更安全可靠、可负担平台、感知与认知、具身智能生态（p12）；§Getting started（硬件/软件/RL 流程，p12–13）；§Conclusion（p13）。
- 三条共同原理（p1、p13）："physics-based modeling, constrained decision-making, and adaptation to uncertainty"（p13 结论写作 "uncertainties"）；表 2（p7）把"稳定不稳定动力学/高维/混合接触/约束/鲁棒/适应"六个难题在三类范式里各自怎么解列成表。
对应我们的节点：M1、M2、M4/M6（师生、隐式估计）、M5（只在表 2 与"测试时适应"里出现）、M8（§合并经典与 RL）、M9（一句话）、M13、M14、M15、M17；M11、M12 各只有一两句；M3、M7（真机 RL）、M10、M16 基本无对应段落。

## 2. 方法族与代表论文
| 节点 | 综述里的说法 | 代表论文（[综述引用]；链接均未核） | 综述对它的评价 |
|---|---|---|---|
| M1 域随机化 | §Learning from pure simulation（p7）："Domain randomization (130) improves sim-to-real transfer and robustness to real-world uncertainties by training policies under randomized conditions"（随机化对象含传感噪声、执行器延迟、外力、模型参数）；p9 把它类比成鲁棒控制 | Domain randomization for transferring deep neural networks from simulation to the real world, Tobin et al., IROS 2017（[130]）；Dynamics randomization revisited: A case study for quadrupedal locomotion, Xie et al., ICRA 2021（[131]） | 优点：提升迁移成功率；缺点：p9 小结说"cannot fully eliminate"（见 §3） |
| M2 系统辨识/执行器建模/real-to-sim | §System identification and actuator model learning from real-world data（p8）：惯量难辨识、执行器和传动难建模；用硬件数据训练神经网络预测实际力矩，ANYmal 上提升仿真精度；"residual learning"学残差动作模型 | Learning agile and dynamic motor skills for legged robots, Hwangbo et al., Sci. Robot. 2019（[111]）；ASAP: Aligning simulation and real-world physics for learning agile humanoid whole-body skills, He et al., RSS（[157]） | 缺点（p8）："System identification and actuator modeling remain limited by predefined structures." |
| M4 特权学习/师生 | p8：师生框架与非对称 actor-critic，学生可加重构损失去推断不可观测量；p9 类比"自适应控制" | Learning robust perceptive locomotion for quadrupedal robots in the wild, Miki et al., Sci. Robot. 2022（[135]）；Adapting rapid motor adaptation for bipedal robots, Kumar et al., IROS 2022（[175]）；RMA: Rapid motor adaptation for legged robots, Kumar et al., RSS 2021（[176]） | 优点：策略"隐式"感知/估计状态，免显式状态估计（p8–9）；没有单独评价其失效情形 |
| M5 元学习/在线适应 | 只在表 2（p7）"Adaptation"一行：自适应控制 / "Adaptation modules (175)" / "In-context learning (198); diffusion test-time adaptation (119)"；p12 把"测试时适应"列为可靠性路径 | Prompt a robot to walk with large language models, Wang et al., CDC 2024（[198]）；BeyondMimic: From motion tracking to versatile humanoid control via guided diffusion, Truong et al., arXiv 2025（[119]） | 无专门评价；MAML/meta-RL 未提 |
| M6 显式估计 | 综述把"显式状态估计"归为经典控制的负担（p5、p8–9）；学习方法"绕过"它 | （无单列代表作） | §Optimal control viewpoint（p8）："In general, the resulting behavior is often suboptimal because of model inaccuracies and the need for explicit state estimation."（说的是经典预测控制） |
| M8 学习+模型基 | §Merging classical control and RL（p9）：降阶/全阶模型生成参考轨迹供 RL 跟踪；控制理论（CLF）奖励；LIP 规划器给落脚点；训练与部署都跑 MPC | RL for versatile, dynamic, and robust bipedal locomotion control, Li et al., IJRR 2025（[36]） | 优点：减少人工启发式、提高精度/鲁棒/安全；p9 结论性一句："leveraging both offline and online computation often leads to the best results"；未给失效分析 |
| M9 安全与约束 | p9："integrating control-theoretic safety notions with RL provides formal safety guarantees"；表 2 "Constraints" 一行；§Safer and more reliable humanoids（p12） | Agile but safe: Learning collision-free high-speed legged locomotion, He et al., RSS 2024（[190]）；CBFRL: Safety filtering RL in training with control barrier functions, Yang et al., arXiv 2025（[191]） | 只一句，无比较 |
| M13 运动先验/模仿 | §Learning from real-world human and robot data（p8）：AMP/GAIL（间接）与 DeepMimic 类跟踪（直接），需要重定向 | BeyondMimic（[119]）；OmniRetarget, Yang et al., arXiv 2025（[153]） | 优点：更自然、减少奖励设计；缺点：形态差异需重定向（p8） |
| M14 世界模型 | 表 1/图 2/§生成式：潜在动力学、"world models for dynamics, planning, and control"（p7）；"world models extend this idea by performing control through latent imagination"（p11） | Dream to control, Hafner et al., ICLR 2020（[214]）；Mastering diverse control tasks through world models, Hafner et al., Nature 2025（[215]） | 未评价其真机可靠性 |
| M15 基础模型 | §Modality shift（p11）：VLA（RT-2、Gemini Robotics、Helix、GR00T N1 等）；p12 人形多采用"解耦分层"，端到端统一是"competing frontier" | Helix（[218]）；GR00T N1（[219]） | 缺点见 §3（p12）：端到端统一"validating robustness and safety"很难 |
| M17 感知运动 | §Modality shift（p11）：多数人形控制器是"blind"（只用本体感觉）；视觉策略成功率可翻倍；融合架构 | LocoTransformer（[225]）等 | 缺点：多为系统工程障碍（延迟、标定、算力）而非算法限制（p11） |
| M11 跌倒恢复 | 只在 §Safer and more reliable humanoids（p12）一段，见 §3/§4 | Towards standardized disturbance rejection testing of legged robot locomotion with linear impactor, Weng et al., ICRA 2024（[257]） | 未讲方法 |
| M12 执行器故障/损伤 | 只一句（p12）"capable of recovering from minor damage without expert repair"，纯硬件/可维护性语境 | （无） | 无方法讨论 |

## 3. 局限与开放问题（原文引用）
| 节点 | 原文（逐字） | 位置（§, PDF 页） | 白话解释 |
|---|---|---|---|
| L1/L14 | "sim-to-real fidelity remains limited because existing physics-based simulators cannot fully capture all relevant real-world dynamics, such as compliance, structural vibration, contact uncertainty, and actuator effects." | §Summary of performance boundaries of learning-based control，p9 | 仿真器学不全真实动力学（柔顺、振动、接触不确定、执行器），所以 sim-to-real 差距仍在（原句开头是 "Third,"） |
| L2/L1 | "Domain randomization mitigates physics mismatches but cannot fully eliminate them, especially for locomanipulation and interaction tasks." | 同上，p9 | 域随机化只能缓解、不能消除差距，对移动操作和交互任务更明显 |
| L1 | "Existing correction methods are often task-specific or complicate the pipeline" | 同上，p9 | 现有的"修正仿真"办法（执行器网络、残差等）往往一案一议，让流程更复杂 |
| L7 | "these methods remain algorithmically fragile: Without motion references or carefully designed curricula, they often converge to unnatural gaits" | 同上，p9 | 没有动作参考或精心课程，学出来的步态不自然——对奖励/课程设计依赖大 |
| L3/L8 | "making multimodal choices (for example, stepping left or right) and adaptation to data shifts difficult without retraining" | §Learning paradigm shift，p10 | 判别式策略遇到数据分布变化，不重训就很难适应（这里"data shifts"没展开成 OOD 检测） |
| L5/L13 | "RL achieves agility and robustness but remains task-specific and opaque; and generative methods offer versatility yet lack real-world reliability." | §Contributions，p1 | RL 灵活鲁棒但"任务专用且不透明"；生成式方法缺真机可靠性 |
| L5 | "it introduces severe challenges in validating robustness and safety in unpredictable environments." | §Functionality shift，p12 | 把平衡与操作塞进同一个端到端模型，鲁棒与安全就更难验证 |
| L4/L9 | "contact-rich dynamics, costly failure, slow or inaccurate simulators, expensive and risky real-world data collection" | §Learning-based control，p6 | 把 DRL 用到人形上的老难点：失败代价高、真机采数据贵且有风险 |
| L11 | "multitask learning introduces reward conflicts, gradient interference, and catastrophic forgetting" | §Task scope shift，p11 | 多任务训练会奖励冲突、梯度干扰、遗忘旧技能（与"把恢复技能接回正常运动"相关，但原文没提恢复） |
| L1（经典侧） | "they typically assume that the estimated state is accurate and reliable, and their performance can degrade substantially when state estimation is corrupted by sensor noise, delays, or partial observability" | §Summary of performance boundaries of classical control，p5 | 经典控制假定状态估计可靠；估计被噪声/延迟破坏就掉性能（说的是经典方法，不是学习方法） |
| L14 | "most humanoid implementations are limited to simulation, and achieving computational tractability in real-world deployment remains an open challenge." | §Online MPC，p5 | 接触隐式 MPC 等多数只在仿真里 |
| L6/L11 | "Key barriers include data scarcity, safety, high-frequency inference at control rates above hundreds of hertz" | §Emerging frontiers，p10 | 生成/基础模型进人形控制的障碍 |

## 4. 作者点名的未来方向（原文引用）
| 节点 | 原文（逐字） | 位置 | 白话解释 |
|---|---|---|---|
| M11/L6 | "Falling remains the main barrier to humanoid deployment." | §Safer and more reliable humanoids，p12 | 作者把"摔倒"当作人形落地的头号障碍 |
| L6/M3 | "Standardized tests for recovery, fall rate, and impact severity (257), beyond average performance, are needed to evaluate robustness, especially in rare failure cases (258)." | 同上，p12 | 呼吁标准化测试：恢复能力、摔倒率、冲击严重度，且要看"罕见失败"而非平均成绩；[257] 是直线冲击器扰动测试，[258] 是对四足控制器的对抗攻击式鲁棒评测 |
| M5/L8 | "Achieving reliability will rely on compliant actuation, energy-dissipating design, and test-time adaptation (Fig. 5) that adjusts control online to unforeseen disturbances during deployment." | 同上，p12 | 可靠性靠柔顺驱动、耗能设计、**测试时适应**（部署中在线调整以应对没预料到的扰动）；没说具体怎么做 |
| L9/M12 | "Practical systems must also be durable, maintainable, and capable of recovering from minor damage without expert repair." | §Scalable and accessible platforms，p12 | 实用系统要耐用、好维护、轻微损伤能自己恢复——这是整篇对"损伤"唯一的一句，且只在硬件语境 |
| L3/L4/M11 | "A key bottleneck is the source and quality of data needed for real-world generalization: Teleoperation data and simulation data are both valuable, but neither are sufficient on their own to cover rare failures, contact-rich interactions, recovery behaviors, morphology variation, and human-centered deployment conditions." | §Conclusion，p13 | 作者认为"数据"是瓶颈：遥操作和仿真数据都盖不住罕见失败、接触丰富的交互、恢复行为、形态变化 |
| L13 | "Even with learning-based methods, understanding dynamics, feedback control, and optimization remains indispensable. These principles explain gait stability, controller failure, and hardware safety, making learned policies more interpretable and reliable." | §Getting started，p12 | 作者建议：即使用学习方法，也要懂动力学与反馈控制，这样学出的策略才更可解释、更可靠（对"黑箱"的回应是教育建议，不是新方法） |

## 5. 与上一篇综述相比

### 与上一篇（主链）
主链上一篇是 2025 Gu T-Mech（见下节），Ha 等 2024 IJRR 综述（卡 `2024_ha_legged.CN.md`）被本篇点名为"surveyed RL for legged robotics without connection to classical approaches"（p1）。

### 与 2025 Gu T-Mech 综述的差别
说明：两篇**不是同一批作者**（见上方提醒）；本篇把 2025 篇列作"强调系统集成而非控制框架演化"的前作。下列差别我对照的是已有卡 `2025_gu_humanoid.CN.md` 与本 PDF 的目录/关键词检索。

**新增的主题（本篇有，2025 卡里没有或只一笔）**
- **"演化"叙事 + 三条共同原理**（物理建模 / 约束决策 / 对不确定性的适应，p1、p7 表 2、p13）。
- **生成式范式**：扩散策略与运动先验、世界模型/潜在动力学、"判别→生成"的转变（p10–11，扩散在正文出现 19 次、世界模型 10 次）；2025 卡里世界模型只在 §VII-E3 一节。
- **测试时适应（test-time adaptation）**作为新方向，图 5 的第五个转变（p10、p12）。
- **模型引导 RL 的"控制理论视角"**：把 RL 看作"离线求解大量优化问题再编码进神经网络"（Eq.3，p8），把 DR、师生、潜空间、分层都对应到鲁棒/自适应/降维控制（p9）。
- **实操入门章节**（§Getting started，p12–13：开源/商用硬件、Isaac Lab/MuJoCo Playground、RL 流程）。
- **"下一代人形"的可靠性/可负担/认知/生态**（p12），含摔倒指标与"轻微损伤自恢复"的两句话。
- 新引用的 2025 年后工作：BeyondMimic、OmniRetarget、SoftMimic、GentleHumanoid、Helix、GR00T N1/N1.5、SONIC 等（p7、p9、p12）。

**删掉或大幅压缩的主题**
- 2025 篇的 **触觉感知**（§III）、**接触规划**（§IV）、独立的 **MPC/WBC 章节**（§V、§VI）在本篇都变成"经典控制"一节里的小段；正文里 whole-body control 与 WBC 字样均为 0 次，触觉只在 p10–11 出现 3 次。
- 2025 篇的 **移动操作（loco-manipulation）、人形灵巧操作、触觉手、硬件限制、社会应用** 这些，本篇只剩"从运动到移动操作"的一个转变（p11–12）。
- 2025 篇的 **§VII-G 基准** 和 **§VII-H 数据稀缺** 独立小节：本篇没有"benchmark"这个词（正文 0 次），只有 p12 的"标准化测试"和 p13 的数据瓶颈一段。
- 2025 篇的 **安全过滤器、约束 RL（Kim T-RO 2024）** 具体点名：本篇只有 p9 一句"formal safety guarantees (190, 191)"。

**变了的论断**
- 2025 卡引的"sim-to-real 差距是 RL 的阿喀琉斯之踵（原文 Achilles' heel）"与"真机 RL 几乎不实用"：本篇无 "Achilles" 字样（正文 0 次）；本篇说"learning-based control now exceeds classical approaches in locomotion agility and robustness"（p7），并称差距"remains limited"、DR"cannot fully eliminate"（p9）。语气从"阿喀琉斯之踵"变为"仍受限但已超越经典"。
- 2025 卡列的"学习方法对跌倒恢复更鲁棒"（§VII-F，一句话）→ 本篇把"Falling remains the main barrier"提到最显眼的"下一代"小节，并要求标准化跌倒测试（p12）；态度从"学习的优势场景"转为"尚未解决的头号障碍"。
- 2025 卡"基础模型不安全"（§VIII-C）→ 本篇变为"端到端统一的鲁棒/安全难验证"（p12）。
- 2025 卡"方法分类=基于模型 vs 学习"二分 → 本篇变为"经典 / 学习 / 新兴"三分且强调融合。
**没变的**：两篇对 M10（不确定性/OOD）、M12（执行器故障）、M16（轮足）仍基本沉默；M11 都只有寥寥数句。

## 6. 对我们领域的空白说明
- **M10 不确定性与 OOD 检测：基本未提及。** 只有一处相关："generative policies ... enabling uncertainty awareness and explicit conditioning at inference time"（§Learning paradigm shift，p10）——这里指生成式策略可以表示动作分布，不是认知不确定性、集成或 OOD 检测。"uncertainty" 正文 10 次，其余均指"对不确定性的适应"这一原理或环境/模型不确定（p1、p5、p7、p8、p9、p13）。
- **M11 跌倒恢复：只一小段，没有方法。** §Safer and more reliable humanoids（p12）三句：摔倒是主要障碍、要标准化测试、靠测试时适应等；没有跌倒检测、安全着地、起身技能，也没有"恢复后接回行走"。正文 "fall" 仅 2 处（均 p12）。p13 结论里 "recovery behaviors" 作为数据缺口提了一次。
- **M12 执行器故障/损伤容错：未提及。** 无 actuator fault/failure/lock/stuck/loss of effectiveness；仅 p12 "recovering from minor damage without expert repair"（硬件与维护语境，不是控制）。
- **M16 轮足混合运动：未提及。** "wheel" 全文一处：§Introduction p1 "Unlike wheeled machines, humanoids can climb stairs..."，只是反衬。L12 未讨论。
- **L9 真机试错风险：只一笔带过。** p6 "expensive and risky real-world data collection"、"costly failure"；p12 "hardware safety"；没有硬件损坏、人工复位的讨论。
- **L10 不知道估计/适应是否可信：未提及。** 无不确定性量化、置信度、适应失败判别。
- **L15 多因素同时变化/复合故障：未提及。**（"multitask"是任务多样，不是扰动叠加。）
- 其余我们新增的节点：L10a 自信地估错、M11F 故障下恢复与容错统一、M12W 轮足执行器故障容错、L12a 轮足鲁棒性评测、L16 单执行器故障后继续走：**全部未提及**。
- M3 鲁棒/对抗 RL：未作为 RL 方法讨论；仅表 2（p7）把 "Robust control (173, 291)" 列为经典侧的鲁棒手段，DR 为学习侧对应物；p12 的 [258] 是"对抗攻击式鲁棒评测"的引用，但正文没展开。M7 真机 RL/持续学习：未讨论（只讲真机数据用于辨识和残差）。M5：只在表 2 与"测试时适应"点到。
- NEW 节点：无需新增。

## 6b. 专项检索
范围：正文 p1–13，不含参考文献；命中数用大小写不敏感的正则统计，"0"= 全文未出现。
| 关键词组 | 命中 | 文中怎么说 |
|---|---|---|
| redundan* / over-actuat* / functional redundancy | 0 | 未提及。 |
| control allocation / reallocation / effectiveness matrix | 0 | 未提及。 |
| actuator fault / failure / loss of effectiveness / lock / stuck | 0（fault 0，stuck 0） | 未提及执行器故障。相关的"failure"4 次但都不是执行器故障：p6 "costly failure"（DRL 训练难点）；p12 "rare failure cases (258)"（评测应覆盖罕见失败）与 "controller failure"（"These principles explain gait stability, controller failure, and hardware safety"）；p13 "rare failures"（数据缺口）。"damage"/"degrade"2 次：p5 状态估计被破坏→性能下降；p12 "recovering from minor damage without expert repair"。 |
| wheel* / wheeled-legged / in-wheel / rover | 1 | 仅 p1 "Unlike wheeled machines, humanoids can climb stairs, step over obstacles"（反衬）。 |
| legged / quadruped / hexapod / walking / locomotion | legged 5、quadruped 3、hexapod 0、biped 10、walking 10、locomotion 63、humanoid 79 | 双足人形为主；四足只作 RL 先行者：p2 "Subsequent advances in online predictive control for quadrupeds (27)"；p7 "RL for quadrupeds (111–113) and bipeds (114–117) paved the way for humanoids"；p8 ANYmal 执行器网络。 |
| diagnosab* / isolab* / detectab* / identifiab* | 0 | 未提及。 |
| false alarm / misdiagnosis / missed detection / detection delay / FDI | 0 | 未提及（无任何"检测/诊断出错的代价"讨论）。 |
| fault-tolerant / FTC | 0（"resilient"1 次，p1 摘要 "resilient locomotion"） | 未提及。 |
| learning-based / RL FTC | RL/DRL/reinforcement learning 共约 62 次 | 全是运动控制 RL；没有任何 RL 容错控制。 |
| 补充：uncertainty / OOD / epistemic / ensemble | uncertainty 10；OOD 类 1（"data shifts"，p10） | 见 §6 M10。 |
| 补充：fall / recover | fall 2（p12）；recover* 4（p5 "balance recovery"、p12 两处、p13 "recovery behaviors"） | 见 §6 M11。 |
| 补充：safe / safety | 19 | 主要是"安全可靠的人形"（p12）、"formal safety guarantees"（p9）、"safety"作为生成模型障碍（p10）；无故障语境。 |
| 补充：benchmark | 0（正文） | 没有基准一节；仅"Standardized tests ..."（p12）。 |

## 7. 可信度标注
- 版本：Science Robotics 期刊版 PDF（正式发表，Published 19 Aug 2026；Received 6 Nov 2025、Accepted 22 Jul 2026，均取自 PDF 末页）。未对照任何 arXiv/预印本。
- 全文精读（p1–13 正文，每页都读）；参考文献只抽查被正文用到的条目，题目/年份取自参考文献列表，标"链接未核"。
- 页码：全部由对照脚本在 R_P10.txt 上逐字查得（按换页符计页）。所有 §3/§4 引文均通过脚本逐字匹配；为避免页眉插入跨页，没有引用跨页句子。
- 两处因版面丢失的内容：作者—单位上标；公式符号（Eq.1–4 只保留文字部分）。
- "与 2025 篇的差别"一节的 2025 侧信息全部来自已有卡 `2025_gu_humanoid.CN.md`（我没有重读 2025 PDF）；"本篇删掉的主题"用本篇关键词检索验证（tactile 3 次、benchmark 0、WBC 0、Achilles 0）。2025 篇是否在那些章节里有其他细节，以那张卡为准。
- 已知的更正：任务说明称两篇"一作相同"，PDF 显示是 Yan Gu（本篇）与 Zhaoyuan Gu（2025 篇，据已有卡），应为不同的人。
- 综述本身多是叙述性断言，没有定量对比表；"learning-based control now exceeds classical approaches"（p7）是作者判断，不是数据。
