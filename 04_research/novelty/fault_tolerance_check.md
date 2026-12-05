# 可行性核查：轮—腿冗余容错运动（Go2-W）

核查日期 2026-11-25。工具：本地文献表 + WebSearch/WebFetch 约 8 轮；未用 Google Scholar/IEEE Xplore 原生检索。"未找到"只对此范围成立。

## 1. 基础论文（正式发表，足式容错 RL）
| 论文 | 出处 | 代码 |
|---|---|---|
| FT-Net | RA-L 2023，10.1109/LRA.2023.3329766 | 仅图与补充材料，无训练器 |
| Random Joint Masking | ICRA 2024（arXiv 2403.00398） | 无 |
| Multi-Task Active FT Controller（SOLO8） | ICRA 2024 | 未找到 |
| DreamFLEX | ICRA 2025 | 无 |
| FT-CPG（Go1，多关节） | RA-L 10(7) 2025 | 未找到 |
| Contrastive Forward Prediction | CoRL 2025（PMLR 305） | 未找到 |
| FT-WBC（Go2+臂） | CoRL 2026 作者声明录用 | "coming soon" |

- ADAPT（arXiv 2312.17606，执行器退化，Isaac Gym）有代码 github.com/WentDong/Adapt，README 称投 DAI 2023，**正式 venue 未确认**，不可当"顶会基础论文"。
- 最可用的代码底座：IIT `fault-locomotion-isaaclab`（Isaac Lab，Go2，含训练/部署），对应 MoE 容错论文，**仅 arXiv 2606.25965，未录用**。发布的 Go2 权重用真值故障标签（oracle），12 腿动作，需自行移植到 16 自由度。
- 腿故障=PD 刚度阻尼置零（free-swing），源码已有，可借鉴。
- 本地 venue 表中"容错"条目 ICRA26/RA-L 另有 RENet（视觉失效，不相关）、TOLEBI（双足，ICRA26）。

## 2. 查重（轮足 × 容错）
未找到任何"轮足/轮式四足 + 执行器失效 RL 容错"的直接工作。最近 5 项：
1. IIT Kyon "Adaptive Gait Timing"（arXiv 2608.07328，2026-08，预印本）：纯腿，**把 "fault tolerance in hybrid wheeled-legged systems" 明列为未来工作**。差别：无轮。同时是抢发风险信号。
2. MoE 容错（arXiv 2606.25965）：纯腿，Go2。
3. FT-WBC（CoRL26）：腿故障下的腿臂操作，无轮。
4. 轮式移动机器人容错（Mecanum arXiv 2512.06444；重载轮式 arXiv 2502.03278）：经典/分层控制、无腿，无轮—腿切换。
5. 双足轮足跌倒恢复 FTSR（RA-L 11(8) 2026）：是摔倒恢复，不是电机失效。
判定：**未覆盖**（置信度中等；中文库、IEEE 原生检索未查）。

## 3. 价值
- IJRR 2025 综述（Ha 等，Learning-based legged locomotion，10.1177/02783649241312698）目录含 §8.5 "Hybrid Wheeled-legged Locomotion" 与 §8.4 "Safety"——**轮足混合明确是开放问题**；正文未能抓取，"容错"是否被点名**未核实**。
- 容错被点名：Kyon 论文（见上）。
- 现实投稿：RA-L、ICRA/IROS 工作坊或 IROS 短文；顶会（CoRL/RSS）需要强实机结果，本科周期偏难。毕设论文+一篇 RA-L/IROS 投稿为合理上限。

## 4. 可行性
- 仿真：Isaac Lab 里屏蔽轮/腿电机很容易——事件中把对应关节 stiffness/damping 置零（free）或把 target 钉住并设大阻尼/锁定（lock），或乘以效力 mask；IIT 仓已有范例。难点不在故障注入，而在：(a) Go2-W 轮足混合基础策略要先训出来（robot_lab 有 Go2-W 环境，需确认其 wheel 速度控制与走/滚两种模态都可用）；(b) "改走/改滚"模态要靠奖励设计涌现，易出现不理想的拖行；(c) 故障 onset 随机、估计器（历史/特权蒸馏）需自己做；(d) 轮坏时"改走"，轮是脚端的圆柱，行走模态本身非标准步态。
- 实机（下述凭 Unitree 通用 lowcmd 经验，**本次未查官方文档核实 Go2-W 具体接口**）：lowcmd 下对目标电机 kp=kd=tau=0 理论上可模拟无力；轮电机 kd=0 即自由转。风险：腿关节置零后机身失支撑，必须吊架/保护；锁死用高 kd/位置钉死，易过流发热；须先关闭 sport service。软件屏蔽无法模拟真实电机的热/摩擦行为，只能叫"模拟故障"。
- 工期：3–4 个月本科——仿真验证+一类故障（轮失效）实机演示可完成；多故障+实机全覆盖偏紧。

## 5. 致命风险与结论
1. 基础轮足策略训不稳/实机 sim2real 失败（吞掉一半工期）。
2. 被抢发：Kyon 论文已点名该方向，窗口可能只有数月。
3. "无力轮子"被动滚动对行走的影响小、"腿坏改轮"需要腿仍能撑身，实验场景若太容易则创新性被审稿人质疑。
4. 对照"只用腿的容错方法"需自行移植 IIT/AcL 类方法，无现成 Go2-W 版本。

**结论：有条件可行。** 条件：先在 2–3 周内确认 robot_lab Go2-W 能稳定训出走/滚策略；故障范围收窄到"单轮失效+单腿关节失效"。
评分：创新性 7/10，论文价值 6/10，可行性 6/10。

## 复查 2026-12-05

范围：WebSearch 约 14 轮 + arXiv API（export.arxiv.org，按提交日期降序，查到 2026-11-26 为止的条目；12 月条目未见，可能有延迟）+ 全文核对 Kyon 论文。未查：IEEE Xplore 原生检索、Google Scholar、OpenReview 投稿区、YouTube、中文库（知网/万方，仅用 WebSearch 搜中文关键词）。未碰服务器。标注：【页面】=打开页面/PDF 核实，【摘要】=仅搜索摘要。

### 1. 新查结果
轮足/轮腿 × 容错/执行器故障/关节失效/锁死/损伤：**仍未发现直接工作**。
- arXiv API：`wheel+legged` AND 故障类词，仅命中 LocoFormer（见下）与 SWheg（2022 设计，非容错）；轮足/轮式四足全部条目（至 2026-11-26，30 条）无一是执行器故障容错。含"故障"字样的只有 Go2-W 长距离导航 2606.21387（关节过热导致停机，是现象不是方法）【摘要】、Actuator reality shaping 2607.02205（动力学失配）【摘要】。
- 足式容错 2026 新近：Kyon 2608.07328、MoE 2606.25965、FT-WBC 2606.24466、TOLEBI 2602.05596、UMC 2502.03035、Meta-RL 关节锁死（PMC13674748）【摘要】——均无轮。
- 中文关键词（轮足/轮腿 容错/电机故障/关节失效 强化学习）：无轮足相关结果，只回出上述四足/双足工作【摘要】。
- OpenReview/ICRA 2027/项目页/YouTube：搜索未见相关条目，**未能直接检索，不能排除**。

### 2. Kyon 论文 arXiv 2608.07328【页面，已用 PDF 全文核对】
- 标题 Learning Fault-Tolerant Locomotion with Adaptive Gait Timing（Gravina, Rossini, Rizzardo, Laurenzi, Tsagarakis），2026-08-07 提交。
- 章节 **V. CONCLUSIONS** 原文："Future work includes integrating onboard perception for terrain reconstruction, learning unified fault-tolerant locomotion and fall-recovery policies, and exploring fault tolerance in hybrid wheeled-legged systems."
- venue：arXiv 摘要页标注 Accepted at IROS 2026（页面取得，非仅搜索摘要）。实验为纯腿 68 kg 四足，电源丢失型故障。其参考文献 [5] 为 Kyon 轮腿四足设计论文 arXiv 2606.30243。

### 3. 近邻工作（审稿人可能引用）
1. LocoFormer（Liu, Pathak, Agarwal；CoRL 2025；arXiv 2509.23745）【摘要页】：通用长上下文 RL 策略，控制"足式与轮式机器人"，对电机失效鲁棒。差别：摘要未说明有轮足混合体、未说明轮替代失效关节；是通用适应，非针对轮足的故障机制。**需读全文核对是否含轮足/电机失效细节（未做）**，是最需警惕的一条。
2. Cordie 等 Enabling robustness to failure with modular field robots（Frontiers Robot. AI 2024）【页面】：模块化轮式机器人执行器失效后改变瞬心（Ackermann 式）或抛弃故障模块；无学习（规则决策树+PID）；无腿、无"轮顶替关节"。
3. Cully 等 Robots that can adapt like animals（Nature 521, 2015）及 Reset-free Trial-and-Error（arXiv 1610.04213，含轮式与六足仿真损伤）【摘要】：形态无关的试错式损伤恢复；差别：离线行为图+在线贝叶斯优化，对象为六足/机械臂/简单轮式，不涉及轮足混合体或"轮替关节"。
4. Tripedal Dynamic Gaits（arXiv 2303.02280）【摘要】：四足缺一肢改用三腿跳跃步态；用剩余腿重分配，但无轮。
5. SherpaTT（DFKI，Cordes/Kirchner，iSAIRAS14/IROS17）【摘要】：轮腿式行星车，丢失一轮时抬起该腿、其余三腿继续，且有关节失效风险讨论；经典控制/冗余重分配，非学习，是"丢弃故障腿"而非"轮顶替关节"。ATHLETE（JPL，J. Field Robotics 2007）【摘要】：轮在腿端可走可滚，未见执行器失效专门结果。
6. Bonn Mini Cheetah 加轮混合驱动-步行（Hosseini，IRC 2022，硕士论文 2021）【摘要】：按腿效用值切换驱动/静步/小跑，非故障场景。
7. Mecanum 容错控制（arXiv 2512.06444）、重载轮式（arXiv 2502.03278）（上轮已记）：纯轮式经典容错分配，无腿。
8. 足式用剩余肢体代偿：Manipulator as a Tail（arXiv 2305.01648）【摘要】：机械臂作尾巴稳定，非故障代偿；FT-WBC 为腿故障下腿臂协调，无轮。未找到"用机械臂/轮顶替失效腿关节"的工作。

### 4. 结论
"轮足四足 + 执行器故障 + RL + 轮经地面牵引顶替大腿/膝关节"的机制，截至 2026-12-05 **仍未发现被覆盖**。置信度：中偏高（约 75%）。降低置信度的因素：(a) LocoFormer 全文未读；(b) 12 月 arXiv、OpenReview 在审稿件、IEEE Xplore、知网/万方、YouTube 未能检索；(c) Kyon 论文已公开点名该方向（IROS 2026 录用），IIT 组有后续抢发可能；(d) 经典轮腿车（SherpaTT 等）的故障论文只看了摘要。建议：读 LocoFormer 全文；投稿前再扫一次 arXiv cs.RO 并追踪 IIT Kyon 组。
