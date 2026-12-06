# 2026｜Humanoid Robot Locomotion in Unstructured Environments: A Survey and Perspectives
- 作者与单位：Yifeng Cao、Junpeng He、Bingxian Li、Songchen Xu、Xiaowen Tao、Lili Fan、Weisong Wen、Dongpu Cao。PDF 作者栏：Cao/Li/Wen——香港理工大学航空及航空工程系；He——Waterloo 大学电气与计算机工程；Xu/D. Cao——清华大学智能绿色车辆与出行全国重点实验室；Tao——都柏林圣三一学院计算机系；Fan——北京理工大学。
- 出处与状态：**录用，期刊页码未定**。IEEE Robotics & Automation Magazine，2026；DOI 10.1109/MRA.2026.3703697（首页）。每页页脚："This article has been accepted for inclusion in a future issue of this journal. Content is final as presented, with the exception of pagination."——即录用后的 early-access 版本，卷期页未显示；版权行 "1070-9932 © 2026 IEEE"。
- 链接：https://doi.org/10.1109/MRA.2026.3703697（由 DOI 推出，未点开核）；arXiv 版未查。
- 全文获取：已读全文（IEEE Xplore 下载版 PDF，共 14 页：正文 p1–11，参考文献 p11–14；杂志页码 = PDF 页 + 1，下文一律写 PDF 页；页脚显示由 Shenzhen Technology University 授权下载）。
- 覆盖范围：只讲**人形**（双足）在**非结构化环境**（不平/可变形地面、斜坡、台阶、外部扰动）里的**规划与控制**，加端到端方法；感知与状态估计只"简要介绍"其与规划/控制的接口（§Introduction p2）。正文里 "legged / quadruped / hexapod / biped" 全部 0 次——这篇不涉及四足/轮足。学习方法只占约 2 页（§Learning-based control p8–9）。
- 本卡读法：全文精读（p1–11）；参考文献只查被正文引用到的学习类几条（[16][25][101]–[110][116][118]）。关键词检索只在正文里做。

## 1. 这篇综述怎么给方法分类
- **感知与状态估计**（p2–3，简要）：地形理解（高度图、平面分割、语义地图）、状态估计（IMU+关节、外感知抗漂移）；结论是"感知与估计的可靠性仍限制整体性能"。
- **规划**（§Humanoid Robot Locomotion Planning，p3–6；表 1 在 p6）：
  - 落脚点规划（p4–5）：基于搜索的全局规划 / 地形感知实时规划 / 可行性感知反应式规划 / 学习引导规划；
  - 轨迹规划（p5）：简化动力学模型规划 / 学习增强规划 / 轨迹优化；
  - 全身运动规划（p5–6）：分层模块化 / 实时自适应 / 多接触多步态。
- **控制**（§Humanoid Robot Locomotion Control，p6–9；表 2 在 p9）：
  - 基础运动控制（p7）：质心动力学控制 / 自适应踝阻抗 / 分层；
  - 全身控制 WBC（p8）：与质心动力学（MPC）结合 / 与摆动腿控制结合；
  - **学习式控制**（p8–9）：速度跟踪（DRL 直接输出力矩）/ 落脚点跟踪 / 多任务分层框架。
- **端到端方法**（§End-to-End，p9–10）：统一规划与控制（模仿优化轨迹）/ 感知驱动架构 / 完全端到端；"Reflections"（p10）。
- **未来视角**（p10–11）：实时统一规划；更通用的控制器（接触丰富、柔顺、统一行走/攀爬/恢复）；完全端到端；机械设计；VLA 接口；公共基准。
对应我们的节点：M17（感知段 + 感知驱动架构）、M8（学习+模型基，规划/控制两处）、M1（一句）、M2/M5/M14（"在线系统辨识与世界模型"一句）、M11（只有**基于模型**的推扰恢复与未来方向一句）、M15（VLA 未来）、M13（模仿优化轨迹一处）；M3、M4、M6、M7、M10、M12、M16 基本无对应段落。

## 2. 方法族与代表论文
| 节点 | 综述里的说法 | 代表论文（[综述引用]；链接均未核） | 综述对它的评价 |
|---|---|---|---|
| M1 域随机化 | §Velocity tracking control（p8）："With appropriate reward design and domain randomization, these policies can implicitly learn balance and recovery behaviors without explicit stability models." | Blind bipedal stair traversal via sim-to-real reinforcement learning, Siekmann et al., arXiv 2021（[102]）；Robust humanoid walking on compliant and uneven terrain with deep reinforcement learning, Singh et al., Humanoids 2024（[103]） | 只当作迁移手段一句话；表 2：学习式速度跟踪的限制是 "Requires large-scale data, sim-to-real gap" |
| M2/M5/M14 在线适应与世界模型 | §Multitask control with hierarchical frameworks（p9）："Techniques such as online system identification and learned world models enable locomotion control policies to adjust to changing dynamics and sensing uncertainty"（仅此一句） | Adapting rapid motor adaptation for bipedal robots, Kumar et al., IROS 2022（[109]）；Advancing humanoid locomotion: Mastering challenging terrains with denoising world model learning, Gu X. et al., arXiv 2024（[110]） | 无单独评价；综述没有讲 RMA 类（适应模块、师生、隐式编码）怎么工作 |
| M8 学习+模型基 | p5：RL 策略在模型规划器之上给残差 CoM/落脚点修正；p9：学习做高层决策、低层控制器保动力学可行；p8：学习式高层 + MPC + WBC | Fusing dynamics and RL for control strategy: Achieving precise gait and high robustness in humanoid robot locomotion, Zhao et al., Humanoids 2024（[49]）；Learning generic and dynamic locomotion of humanoids across discrete terrains, Yu et al., Humanoids 2024（[50]）；RL for versatile, dynamic, and robust bipedal locomotion control, Li et al., IJRR（[108]） | 优点：p5 "learning can complement classical models by compensating for modeling errors"；缺点（表 2）："Tradeoff among modules" |
| M13 模仿 | §Unifying motion planning and locomotion control（p9）：Da et al. "trained a controller to imitate optimization-based trajectories"（模仿优化轨迹，不是动捕） | Da et al. [112]（题目未在参考文献里列全，未核） | 优点：embedding planning behavior 进策略；但"perception is not explicitly included" |
| M17 感知运动 | §Perception-driven learning architectures（p9）："Architectures combining proprioception and exteroception through latent representations or attention mechanisms enable terrain-aware locomotion under noisy observations" | Learning humanoid locomotion with perceptive internal model, Long et al., ICRA 2025（[16]）；Learning perceptive bipedal locomotion over irregular terrain, van Marum et al., arXiv 2023（[114]）；Learning vision-based bipedal locomotion for challenging terrain, Duan et al., ICRA 2024（[115]）；Humanoid parkour learning, Zhuang et al., arXiv 2024（[25]） | "While still partially modular, these methods reflect a shift toward jointly learned perception-control pipelines." |
| M14 世界模型（端到端） | p10："Learned terrain representations or world models can improve generalization and enable implicit environment inference from sensory data" | Learning humanoid locomotion with world model reconstruction, Sun et al., arXiv 2025（[118]）；[16]、[110] | 一句，偏正面 |
| M15 基础模型 | 仅未来视角（p11）：VLA 把人类指令翻成运动行为 | （无） | 展望性 |
| M11 跌倒/恢复技能 | 见 §6：全是**基于模型**的推扰/绊倒恢复（DCM 轨迹自适应、步时调整、ZMP 自适应摆动腿），学习侧只有"能隐式学出 recovery behaviors"一句 | Online DCM trajectory adaptation for push and stumble recovery during humanoid locomotion, Mesesan et al., ICRA 2021（[45]）；On the emergence of whole-body strategies from humanoid robot push-recovery learning, Ferigo et al., RA-L 2021（[101]） | 无跌倒（fall）内容；是"站着被推"的恢复 |
| M10 不确定性 | 只在**规划**侧：概率地形表示（高斯过程）、不确定性感知启发式、部分可观测分层规划；见 §6 | Bipedal safe navigation over uncertain rough terrain: Unifying terrain mapping and locomotion stability, Muenprasitivej et al., IROS 2024（[38]）；Integrated task and motion planning for safe legged navigation in partially observable environments, Shamsah et al., T-RO 2023（[36]） | 不是策略层面的不确定性 |

## 3. 局限与开放问题（原文引用）
| 节点 | 原文（逐字） | 位置（§, PDF 页） | 白话解释 |
|---|---|---|---|
| L1 | "identify open challenges in real-time reactivity, contact handling, and sim-to-real transfer" | 摘要，p1 | 作者在摘要里点出三个开放挑战：实时反应性、接触处理、sim-to-real |
| L10/L14 | "Despite these advances, the reliability of perception and estimation continues to limit overall system performance." | §Perception and state estimation，p3 | 感知与状态估计的可靠性是整个系统的瓶颈 |
| L10 | "Errors in terrain reconstruction, delayed state updates, or misalignment between sensing and control can lead to infeasible plans or instability." | 同上，p3 | 地形重建出错、状态更新延迟、感知与控制错位会导致不可行或失稳（说的是感知/估计误差，不是执行器） |
| L3/L8 | "but their reliance on simplified models limits their adaptability under significant uncertainty." | §Trajectory planning，p5 | 简化模型的规划在明显不确定性下适应性差（基于模型一侧） |
| L1/L4 | "Requires large-scale data, sim-to-real gap" | 表 2（学习式速度跟踪的"主要局限"），p9 | 学习式控制：需要大量数据、有 sim-to-real 差距 |
| L3 | "Training cost, generalization issues" | 表 1（学习引导规划的"主要局限"），p6 | 学习引导规划：训练成本高、泛化问题 |
| L11/L13 | "Tradeoff among modules" | 表 2（多任务分层框架的"主要局限"），p9 | 分层框架：模块间需权衡 |
| L5/L1 | "End-to-end learning shows strong potential but still faces challenges in safety, generalization, and sim-to-real transfer." | §Emergence of fully end-to-end learning，p11 | 端到端的安全、泛化、sim-to-real 挑战 |
| L5/L13/L3 | "offering increased autonomy while introducing challenges in safety, interpretability, and generalization." | §Summary，p11 | 同上，加了"可解释性" |
| L8 | "Despite progress in planning, control, and end-to-end frameworks, current systems still struggle to achieve robust, autonomous, and versatile mobility in dynamic real-world settings." | §Future perspectives，p10 | 总体判断：现有系统在动态真实环境里仍难做到鲁棒、自主、多能 |
| L11 | "Existing layered architectures often decouple global navigation and local motion, leading to inefficiencies in coordination." | 同上，p10 | 分层架构把导航和局部运动拆开，协调低效 |
| 提示 | "Learning-based methods provide strong adaptability and generalization, particularly under uncertainty and sim-to-real transfer." | §Reflections，p9 | **作者对学习方法的正面断言**；没给任何失效条件（对照 §3 前几行仍有 sim-to-real gap 的说法，综述内部并不一致，请主编者留意） |

## 4. 作者点名的未来方向（原文引用）
| 节点 | 原文（逐字） | 位置 | 白话解释 |
|---|---|---|---|
| L11/M11 | "Future controllers are expected to unify multiple behaviors, including walking, climbing, and recovery, within a single framework." | §Toward generalized controllers，p11 | 未来控制器要把行走、攀爬、**恢复**统一进一个框架（作者唯一把"恢复"列入未来的一句） |
| M8 | "Hybrid approaches combining model-based structure with learning-based adaptation will remain important" | 同上，p11 | 模型结构 + 学习适应的混合仍重要 |
| L6 | "Unified evaluation platforms, including simulation environments, hardware testbeds, datasets, and open source baselines, will improve reproducibility and comparability across methods." | §Public benchmarks and community resources，p11 | 呼吁统一的评测平台：仿真、硬件试验台、数据集、开源基线 |
| L6 | "Standardized benchmark scenarios spanning diverse terrains, along with multimodal datasets and community-driven platforms, will further support systematic evaluation and collaborative development" | 同上，p11 | 标准化的地形基准场景（只提"diverse terrains"，没提扰动/故障场景） |
| L13/L4 | "Future work will emphasize more interpretable architectures and improved training efficiency, including curriculum learning, domain adaptation, and data reuse, to reduce reliance on large-scale training." | §Emergence of fully end-to-end learning，p11 | 更可解释的架构、更高效的训练（课程学习、域适应、数据复用） |
| L8 | "Data-driven planning is also expected to play a key role" | §Toward real-time unified planning frameworks，p10 | 数据驱动规划，弥合高层推理与低层可行性 |
| M15 | "Future systems may leverage vision-language-action models to translate high-level human instructions into executable locomotion behaviors" | §HRI via VLA interfaces，p11 | VLA 接口 |
| L9（硬件侧） | "Advances in locomotion algorithms must be matched by improvements in hardware design." | §Innovations in mechanical design，p11 | 硬件要变得更柔顺（可变刚度关节、人工肌肉）；没有提故障/冗余 |

## 5. 与上一篇综述相比
- 作者自己的定位（§Introduction，p2）：已有综述分别讲 loco-manipulation（[6] 即 Gu 2025 T-Mech，对应卡 `2025_gu_humanoid.CN.md`）、DRL（[7] Ha 2024，对应卡 `2024_ha_legged.CN.md`）、MPC（[8]）、优化方法（[9][10]）、感知/机械设计（[11]）和只重规划的不规则地形综述（[12]）；本篇自称"focuses on locomotion in unstructured environments, including uneven and deformable terrains as well as external disturbances"。
- 相对 2025 Gu T-Mech：2025 篇覆盖运动+操作、触觉、基础模型；本篇只收**运动**，把重心放在**规划（约占 1/3）**与基于模型的控制上，学习内容很少（学习式控制 p8–9 仅约一页，引用 [101]–[111] 十来篇）。与同批的 2026 Gu SciRob 综述、Kurniawan 感知综述的关系由主编者补（本篇未引用它们）。
- 本篇在"适应/鲁棒"方向上的信息量：**低**——"robust/adapt"出现多，但多数是对基于模型方法的泛称（"robust disturbance recovery" 等），没有具体的适应机制。

## 6. 对我们领域的空白说明
- **M10 不确定性与 OOD 检测：只一笔带过，且只在规划侧。** 正文 "uncertainty" 25 次，几乎都是"在不确定性下规划/控制"的泛称；具体内容只有：p5 "using probabilistic terrain representations, such as Gaussian processes"（高斯过程地形表示，[38]）、p5–6 "uncertainty-aware modeling, and hierarchical planning under partial observability"、p9 "tighter sensor fusion and uncertainty modeling"（感知端）。**没有**策略层面的认知不确定性、集成、OOD 检测。
- **M11 跌倒恢复：未提及"跌倒"；只有"推扰恢复"。** "fall"正文 0 次。出现的 "recovery"（正文 12 次）都是站立/行走时的**平衡恢复**：p5（步调整、DCM、步时调整、"value-based methods can estimate dynamic capture regions for rapid recovery"）、p7–8（"disturbance recovery"、"push or stumble recovery strategies"）、p8 学习侧一句"implicitly learn balance and recovery behaviors"；未来方向 p11 一句"walking, climbing, and recovery"。没有跌倒检测、安全着地、起身、恢复后接回行走。
- **M12 执行器故障/损伤容错：未提及。** 全文无 actuator/fault/failure/damage 相关论述。
- **M16 轮足混合运动：未提及。** "wheel"仅 p1 一处："inaccessible to wheeled or tracked systems"（反衬）。L12 未讨论。
- **L9 真机试错风险：未提及。** 无硬件损坏、人工复位讨论；p11 只在端到端的"challenges in safety"一句里提到安全。
- **L10 不知道估计/适应是否可信：只一笔带过**，仅 p3 的"感知与估计可靠性限制整体性能"，没有对策略自身估计的可信度量化。
- **L15 多因素同时变化/复合故障：未提及。**
- L10a、M11F、M12W、L12a、L16：全部未提及。
- M3 鲁棒/对抗 RL、M4 特权/师生（"teacher"/"privileged" 0 次）、M7 真机训练：未提及；M5/M2 只有 p9 一句"online system identification"。
- 对"冗余"的唯一命中是 p8 "Swing leg integration is particularly important for systems with redundancy or underactuation"——指人形的**运动学冗余/欠驱动**（上身运动与摆动腿协调、被动踝），不是执行器冗余用于容错，也不是轮足的异类执行器冗余。
- NEW 节点：无需新增。

## 6b. 专项检索
范围：正文 p1–11，不含参考文献；"0"= 未出现。
| 关键词组 | 命中 | 文中怎么说 |
|---|---|---|
| redundan* / over-actuat* | 1（redundan*）；over-actuat* 0 | p8 "Swing leg integration is particularly important for systems with redundancy or underactuation. Relevant approaches coordinate upper-body motion with swing leg tasks or leverage passive ankle dynamics..."：运动学冗余，非执行器容错。（参考文献 [100] 题目含 "Exploiting the redundancy for humanoid robots to dynamically step over a large obstacle"，正文未展开。） |
| control allocation / reallocation / effectiveness matrix | 0 | 未提及。 |
| actuator fault / failure / loss of effectiveness / lock / stuck | 0（fault 0、failure 0、damage 0） | 未提及。 |
| wheel* / wheeled-legged / in-wheel / rover | 1 | 仅 p1："inaccessible to wheeled or tracked systems"。 |
| legged / quadruped / hexapod / walking / locomotion | legged 0、quadruped 0、hexapod 0、biped 0；walking 7、locomotion 77、humanoid 40 | 全文只讲人形双足；不含四足、轮足。 |
| diagnosab* / isolab* / detectab* / identifiab* | 0 | 未提及。 |
| false alarm / misdiagnosis / missed detection / detection delay / FDI | 0 | 未提及（无"诊断/估计出错的代价"；最接近的是 p3 感知错误与状态更新延迟会导致不可行计划或失稳）。 |
| fault-tolerant / FTC | 0 | 未提及。 |
| learning-based / RL FTC | RL/DRL/reinforcement learning 共 9 次（p2、p5、p8） | 都是运动 RL；无 RL 容错。 |
| 补充：fall / recover / push | fall 0；recover 12；push 2 | 见 §6 M11。 |
| 补充：safe / safety | 3（p4、p11 ×2） | p4 "safe and feasible locomotion"（落脚点）；p11 端到端的安全挑战；无故障语境。 |
| 补充：benchmark | 3（p11） | 仅"公共基准"一节的呼吁。 |
| 补充：uncertainty | 25 | 见 §6 M10。 |
| 补充：sim-to-real / DR | sim-to-real 7；domain randomization 1 | 见 §2 M1、§3。 |

## 7. 可信度标注
- 版本：IEEE RAM 录用后的 early-access 版本（页脚声明"Content is final as presented, with the exception of pagination"），卷期页未知；没有预印本对照。
- 全文精读；所有 §3/§4 引文由脚本在 R_P16.txt 上逐字匹配并取得页码（PDF 页 = 杂志页 − 1）。表格引文（"Requires large-scale data, sim-to-real gap"、"Training cost, generalization issues"、"Tradeoff among modules"）来自表 1/表 2 的"主要局限"列，pdftotext 对表格的列顺序有错位风险，页码可信、列归属我按相邻条目推定，主编者抽查时建议看原图。
- 综述风格：几乎没有批评性分析（例如把学习方法写成"strong adaptability and generalization"，p9），"局限"多为一两个词的表格项；因此 §3 的信息量远小于 Ha 2024 或 Frey 2026。
- 参考文献题目/年份取自文末列表；个别条目（如 Da et al. [112]）的完整题目未在列表中核到。
- 学习类引用的数量少（[101]–[111]），不能代表人形 RL 近两年的主流；是否应作为"人形鲁棒/适应"主线证据由主编者判断（我的判断：不应）。
