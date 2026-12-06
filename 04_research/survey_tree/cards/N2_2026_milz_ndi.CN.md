# 2026｜Dynamic Inversion: An Incrementally Evolving Methodology for Flight Control Design
- 作者与单位：Daniel Milz（DLR 飞行系统研究所 + 慕尼黑工大 TUM）、Gertjan Looye（DLR 飞行系统研究所 / 气动弹性研究所）。首页写明本文是向 Enns 等人 1994 年同名主旨论文 "Dynamic inversion: an evolving methodology for flight control design" 致敬。
- 出处与状态：预印本。arXiv 2608.23229，v1 2026-08-24，v2 2026-08-26（本卡所读版本）。arXiv 摘要页 Comments 栏写："82 pages, 31 figures, invited to be published in "Progress in Aerospace Sciences""（2026-12 查看）；journal-ref 栏为空。即：受邀投稿，尚未见正式刊出信息，按预印本处理。PDF 页脚是 "Preprint submitted to Elsevier"。
- 链接：arXiv https://arxiv.org/abs/2608.23229 ；正式版：未见。
- 全文获取：已读部分章节（arXiv PDF v2，共 82 页，其中正文约 66 页、其余为参考文献与附录）。
- 覆盖范围：飞行控制里"非线性动态逆（NDI，用模型把非线性系统"抵消"成线性解耦系统）"及其增量式（INDI）、传感式、混合式变体的概念、历史、数学、方法、设计、应用（Cessna Citation 试飞）。是飞机/无人机控制综述，不是机器人综述，不讲足式。
- 本卡读法：按要求精读 §6.1（广义控制与控制分配）、§7.3（设计要求，含 §7.3.9 鲁棒性、§7.3.10 控制限幅、§7.3.11 故障）、§9 结论；另读 §4.3–4.4（增量式历史）与 §6.3.5–6.3.6（传感式 / 增量式的推导与"控制故障处理"小节）、§7.3.2–7.3.3。其余（§2、§3、§5、§6.2、§8、附录）只看目录，未读。部分公式页的数学符号在 pdftotext 里丢失，已避开引用这些行。

## 1. 这篇综述怎么给方法分类
- 本综述的"六个视角"：§2 概念、§3 架构（逆前馈、轨迹参考、内模控制、模型跟随、动态逆）、§4 历史、§5 数学（几何控制、相对阶、零动态）、§6 方法（§6.1 广义控制选取；§6.3.4 NDI；§6.3.5 Sensory NDI 传感式；§6.3.6 Incremental NDI 增量式；§6.3.7 Hybrid NDI 混合式）、§7 设计（§7.3 各项设计要求，含故障）、§8 应用。
- 映射到领域方法族 id：§6.1 与 §6.3.x 的"Controls Failure Handling" → **A4**（容错控制分配）、**A1/A2**（伪逆 / 约束分配）、**A5**（attainable moment set，§7.3.10 点到）、**A9**（daisy chaining，用推力矢量等互补执行器顶替，§7.3.10）；§6.3.5–6.3.7 → **F5**（重构控制律里"以传感器代替模型"的一族；增量式本身不显式做故障诊断）；§7.3.11 "在线估计 + 更新逆模型" → **A6**（在线估计）/ **F2**；§7.3.2 包线收缩 → **A7** 相关（降级后可达范围变小）。§7.3.9 鲁棒性 → **F1** 相邻。§4.3 提到的 1-自适应 / 神经网络扩展 → **F6**（只一笔）。
- 对应主树 id：增量 / 传感式 → M8（学习+模型基控制中"少依赖模型"的一侧，对应关系是类比，非原文）；故障 → M12；控制分配 → M12W（轮足故障容错，类比）；"学习型控制的稳定性与认证" → L5。

## 2. 方法族与代表论文
| 领域方法族 id | 综述里的说法 | 代表论文（[综述引用]） | 在原领域的成熟度 | 前提假设 |
|---|---|---|---|---|
| A1/A2/A4 控制分配（冗余执行器） | 控制冗余是降低失控概率的通用办法；"控制分配"把广义控制（力和力矩）分配到实际执行器，可随飞行状态与故障改变；离线或在线优化皆可 | Matamoros & de Visser, "Incremental Nonlinear Control Allocation for a Tailless Aircraft with Innovative Control Effectors", AIAA GNC 2018（INCA）；Chen & Zhang, "Robust dynamic inversion flight control law design", 2008（加权伪逆分配到三个舵面+二维推力矢量）[综述引用] | 工业应用（如 F-35 采用类似增量式控制思想，§4.3） | 需要已知（或可估计）的控制效能矩阵；检测到故障后才能更新分配 |
| 传感式 / 增量式 NDI（sensor-based，F5） | 用角加速度测量替换部分逆模型，只需要"控制效能"信息（"requires only information on the control effectiveness"） | Smith, "A simplified approach to nonlinear dynamic inversion based flight control", AIAA AFM 1998；Sieberling, Chu, Mulder, "Robust Flight Control Using Incremental Nonlinear Dynamic Inversion and Angular Acceleration Prediction", J. Guid. Control Dyn. 33, 2010；Smeur, Chu, de Croon, "Adaptive Incremental Nonlinear Dynamic Inversion for Attitude Control of Micro Air Vehicles", J. Guid. Control Dyn. 39, 2016 [综述引用] | 已飞行验证（VAAC Harrier、无人机、Cessna Citation PH-LAB 客机试飞；§4.3、§4.5） | 需要高采样率、角加速度与舵面测量**同步**、低噪声；时间尺度分离（执行器比被控量快） |
| F5 重构控制（早期） | 1991 年起"测量反馈取代详细飞机模型"；Bacon 与 Ostroff 做在线重构飞控 | Bacon & Ostroff, "Reconfigurable flight control using nonlinear dynamic inversion with a special accelerometer implementation", AIAA GNC 2000 [综述引用] | 研究 / 试飞 | 同上，且需要线性化的控制效能矩阵 |
| 混合式 NDI（F5，模型 + 传感互补滤波） | 用互补滤波把"模型的高频平滑估计"与"传感器的低频成分"融合，缓解噪声与延迟；空速传感器失效时可关掉依赖空速的模型、只用惯性测量降级运行 | Milz, May, Looye, "Flight Testing Air Data Sensor Failure Handling with Hybrid Nonlinear Dynamic Inversion", EuroGNC 2024；Pollack（混合结构分类）[综述引用，只在正文中出现] | 试飞验证 | 需同时有机载模型与加速度传感器；多个滤波 / 增益需调 |
| 增量式的"学习 / 自适应"扩展（F6，只一笔） | "data-driven adaptation is a logical extension"；与 L1 自适应、神经网络结合；X-36 项目用"自适应元件 + 逆核心" | Smeur et al. 2016（自适应 INDI）；神经网络 / L1 自适应类工作只给了综述编号（[144, 350, 303, 187, 54] 等），题目未核 [综述引用] | 研究为主 | 仍需要对控制效能有一定先验 |

## 3. 局限与开放问题（原文引用）
| 节点 | 原文（逐字） | 位置（§, PDF 页） | 白话解释 |
|---|---|---|---|
| F8 / L10（故障必须先被知道） | "Without detection of a fault, NDI has no means to compensate for either consequence." | §6.3.4 NDI 的 Controls Failure Handling，p.33 | 模型式 NDI 在没有检测到故障时无法补偿故障的两种后果（效能下降、故障件本身乱动带来的干扰）。 |
| F8（增量式也要知道故障） | "However, it is necessary to know that the control device is inoperable." | §6.3.5, p.35 | 传感式 NDI 的测量虽能"看到"故障件带来的扰动，但要把它正确处理，仍需知道该执行器已失效。这是诊断（FDI）没被省掉的地方。 |
| F8（未检测的执行器卡死/漂移） | "In the case of an undetected failure of the ... control device, combined with an uncommanded deflection" | §6.3.5, p.35 | 综述专门推导了"故障件未被发现且自己乱偏"这种最坏情形下传感式 NDI 的表现（"actuator run-away"）。原句中间一个下标符号在文本中丢失，已用省略号标出。 |
| 增量式的脆弱点（同步） | "In sensory NDI controllers, synchronization is especially critical due to the direct connection between sensor measurements and control commands." | §6.3.5, p.34 | 测量和指令必须对齐在同一时刻，否则控制律会出问题。 |
| 增量式的脆弱点（失配） | "If this is not the case, the estimate is not valid and closed loop behavior may quickly become unpredictable." | §6.3.5, p.34 | 如果测得的加速度不是由所记录的执行器指令造成的（例如故障件的额外作用），"扣除控制作用后得到的干扰估计"就不成立，闭环可能很快变得不可预测。 |
| 噪声与延迟 | "Measuring, filtering, and estimating the angular accelerations presupposes a trade-off between noise reduction and phase delay" | §6.3.6, p.38 | 降噪的滤波会引入相位延迟，二者要折中。 |
| 延迟敏感 | "It has been found that incremental NDI is particularly sensitive to delays between acceleration and control measurements" | §7.3.9, p.55 | 增量式对加速度测量与控制测量之间的延迟特别敏感。 |
| 干扰全部透传 | "While this may be very attractive in case fast and accurate trajectory tracking is required, it may pose serious problems on larger aircraft" | §6.3.5, p.35 | 传感式把所有外部扰动都"原样"送入控制，小型灵活飞行器受益，大飞机会产生过大载荷；这是用"少依赖模型"换来的代价。 |
| 限幅与故障 | "If no control power via other means can be allocated, tracking performance will degrade, and integrator windup and potential stability loss may result." | §7.3.10, p.55 | 执行器饱和后若无法由其他执行器补，跟踪变差、积分饱和甚至失稳。 |
| 包线收缩 | "In the case of system failures or airframe damage, these bounds shrink to an unknown level, unless anticipated in the AOM." | §7.3.2, p.49 | 故障或损伤后"安全边界"缩小到未知程度，除非预先写进运行手册。 |
| L10 / 包线 | "One of the findings of these studies has been that the changed envelope bounds may be considerably more critical, requiring these to determined as well" | §7.3.11, p.56 | 在线辨识的研究发现：故障后"变小了的包线"可能更关键，也要被估出来（原文 "to determined" 为原样拼写）。 |

## 4. 作者点名的未来方向（原文引用）
| 节点 | 原文（逐字） | 位置 | 白话解释 |
|---|---|---|---|
| F6 / L5 | "Learning-based control is developing rapidly, but raises questions regarding stability guarantees and certification that are still open." | §9, p.66 | 学习型控制发展很快，但稳定性保证和认证问题仍未解决。 |
| A3 / A2 | "Increasingly complex, over-actuated, and non-affine configurations, as exemplified by the eVTOL application in Section 8, stretch the classical affine formulations and tie the inversion ever closer to (online) optimization." | §9, p.66 | 执行器越来越多、模型越来越非仿射，使求逆越来越依赖在线优化。 |
| F6 | "Since dynamic inversion is a model-based control method that - also in incremental NDI - requires accurate knowledge of certain model components, data-driven adaptation is a logical extension." | §4.3, p.15 | 增量式仍需要若干模型成分的准确知识，所以自然的下一步是数据驱动适应。 |
| A4 | "Control system failures are best handled by control allocation." | §7.3.11, p.56 | 综述的设计立场：控制系统故障最好交给"控制分配"层处理，上层控制律不变。 |

## 5. 与上一篇相比
由主编者补。

## 6. 对学习型足式 / 轮足运动的可借鉴点（候选，仅限本综述内容）
- 足式相关词计数（-layout 全文）：legged 0、quadruped 0、walking 0、hexapod 0、locomotion 0。"robot" 仅出现在 p.14（"parallel developments in robotics that led to a method called Time Delay Control (TDC) ... applicable to nonlinear plants with unknown dynamics and unexpected disturbances"，与增量式 NDI 类似）、p.16（水下 / 空中机器人应用）及参考文献中。综述没有任何足式内容。
- 可借鉴点 1（"传感器替代模型"的增量式思想）：原领域做法 = 用加速度测量估计"当前不可建模的漂移项"，只保留控制效能这一项模型 → 解决"模型不准也能保持解耦与线性化" → 搬到学习型足式需要：能同步测得被控量的变化率（如关节加速度、机身角加速度）、执行器比被控量快（时间尺度分离）、低噪声高采样率；综述自己指出对延迟极敏感（§7.3.9, p.55） → 对应 L1、M8、M12。
- 可借鉴点 2（故障在"分配层"处理，上层不动）：原领域做法 = 检测到故障后只改控制分配（排除失效执行器、更新效能），上层控制律与逆模型核心保持不变 → 解决"换一个故障就要重新设计控制器" → 前提：有"广义控制"这一中间接口（力和力矩）、有可更新的效能矩阵、故障要先被检测（§6.3.4–6.3.5 明说检测是前提） → 对应 M12W、L15、M11F。
- 可借鉴点 3（增量式"测量扣除"天然补偿未检出的故障件扰动，但要求知道故障）：§6.3.6 "Controls Failure Handling" 说增量式把失效件当作已测得的干扰，"handled more robustly"；§6.3.5 又说传感式在未检测的卡死 / 漂移下仍需知道故障 → 解决"故障扰动是否被自动吸收"的区分 → 前提：失效件的位置可测、其作用确实进入了被测加速度 → 对应 L10a（自信地估错：没发现故障时控制器自以为一切正常）、L9。
- 可借鉴点 4（降级后先重新估计"可行范围"）：原领域做法 = 故障后包线 / 可达控制范围缩小，需在线估计新的边界（§7.3.2、§7.3.11），可达矩集合方法（attainable moment set）也被点名（§7.3.10） → 解决"故障后还要不要追原指令" → 前提：能计算 / 估计剩余执行器能产生的力和力矩集合 → 对应 L5、L15、M11F。
- 本综述没有的内容：没有学习型诊断、没有多故障叠加（复合故障）专门讨论、没有故障与外部扰动如何区分的统计方法。

## 7. 可信度标注
- 所有引文来自 arXiv v2 PDF 的 pdftotext -layout 输出，页码按换页符计数（p.1 为首页）。p.36–37 的公式页文字错乱，未引用。
- 出版状态来自 arXiv 摘要页 Comments 栏；"invited" 表示受邀，不代表已录用刊出；Progress in Aerospace Sciences 的卷期未见。
- 代表论文的题目、年份、刊物取自综述参考文献页；Smeur 2016 的刊物取自参考文献 [293]；自适应 / 神经网络类工作只写综述编号，未逐条核对；文中 1-adaptive 一词前面的符号在文本里丢失（可能是 L1，未核），上文写作"L1"属推测。链接一律未核，未给 arXiv/DOI。
- §5、§6.2、§8、附录、§3 与 §2 只看目录。§8 的 Citation 试飞结论只用了 §9 中的一句概括（未引用）。
