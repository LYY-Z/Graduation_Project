# 综述生长树：逐轮迭代

这份文件记录树是怎么一轮一轮长出来的。每一轮对应一篇综述：先画出到这一轮为止的整棵树，再用一张表说明这一轮的变化。最后一轮（R10）不是综述，而是用 2025–2026 年的一手论文核对"综述之后又发生了什么"。

## 0. 怎么读这棵树

**树的骨架（全程不变）**：根下面分 6 枝，按"这类方法想解决什么问题"来分，方便没有背景的人理解。

| 枝 | 想解决的问题 | 方法族 | 挂在这一枝上的局限 |
|---|---|---|---|
| A 让仿真更像真机 | 仿真和真机不一样 | M2 系统辨识/执行器建模；系统设计；可微仿真；SBI；域适应 | L1 sim2real 差距；L14 仿真本身局限 |
| B 让策略不怕差距 | 不追求仿真准确，而是让策略能扛住 | M1 域随机化；M3 鲁棒/对抗 RL；课程学习；策略平滑正则 | L2 域随机化保守、范围靠人定 |
| C 让策略会适应 | 先判断现在是什么情况，再调整 | M4 教师-学生；M5 元学习；M6 显式估计；M7 真机/持续学习；M14 世界模型 | L3 OOD；L8 部署中持续适应；L15 多因素同时变化；L4 样本贵 |
| D 出事时兜底 | 判断错了、摔了、坏了怎么办 | M9 安全/约束/回退；M10 不确定性；M11 跌倒恢复；M12 执行器故障容错 | L5 无安全保证；L9 真机试错风险；L10 不知估计是否可信；L11 多技能整合 |
| E 结构、先验与平台 | 用模型、先验、大模型，换平台 | M8 学习+模型基；M13 运动先验；M15 基础模型；M16 轮足；M17 感知；运动平台扰动 | L12 轮足研究少；L7 奖励靠人工；L13 黑箱 |
| X 横向问题 | 所有枝都有 | — | L6 评测不统一 |

**节点编号**：M1–M17 是方法族，L1–L15 是局限；有些局限后来被拆成更细的子节点（例如"四足盲走零样本上真机"是 L1 下被解决的那一部分）。词表外的内容用中文短名（如"可微仿真"）。

**标记（所有版本一致）**：

| 标记 | 意思 | 用在 |
|---|---|---|
| 🔴 | 仍开放：到这一轮为止，综述认为没解决 | 局限 |
| 🟡 | 部分解决：有工作解决了其中一部分，或只在某些平台/条件下解决 | 局限 |
| ✅ | 已解决：综述或一手论文显示主流做法已能做到 | 局限（多为拆出来的子节点） |
| ⭐ | 被作者点名为未来方向（图上累积显示：只要以前任何一轮点过名就保留） | 方法、局限 |
| 🆕 | 这一轮新出现 | 方法、局限 |
| 实线箭头 | 方法族（蓝色框） | |
| 虚线箭头 | 局限（红/黄/绿框） | |

**一个重要说明**：🔴/🟡/✅ 是**我们根据这一轮综述的原文做的判断**，不是综述作者自己打的分。判断依据写在每轮的变化表里，原文引用在对应的卡片里。

**链条**（详见 [综述清单](01_survey_list.CN.md)）：

| 轮 | 首次公开 | 综述 | 卡片 |
|---|---|---|---|
| R1 | 2020 | Zhao 等，sim-to-real 综述（SSCI 2020） | [卡片](cards/2020_zhao_sim2real.CN.md) |
| R2 | 2021 | Ibarz 等，真机深度 RL 经验（IJRR 2021） | [卡片](cards/2021_ibarz_howtotrain.CN.md) |
| R3 | 2022 | Moos 等，鲁棒 RL 综述（MAKE 2022） | [卡片](cards/2022_moos_robustRL.CN.md) |
| R4 | 2023 | Beck 等，元强化学习综述（FnT ML 2025） | [卡片](cards/2023_beck_metarl.CN.md) |
| R5 | 2024 | Ha 等，足式学习运动综述（IJRR 2025） | [卡片](cards/2024_ha_legged.CN.md) |
| R6 | 2024 | Tang 等，真机 DRL 成功案例（Annu. Rev. 2025） | [卡片](cards/2024_tang_realworld_drl.CN.md) |
| R7 | 2025 | Gu 等，人形运动与操作综述（T-Mech 2026，待核） | [卡片](cards/2025_gu_humanoid.CN.md) |
| R8 | 2025/2026 | Aljalbout 等，现实差距综述（Annu. Rev. 2026） | [卡片](cards/2026_aljalbout_realitygap.CN.md) |
| R9 | 2026 | Wu 等四足综述（Front. Neurorobot. 2026）+ Chang 等非惯性环境综述（预印本） | [卡片 1](cards/2026_frontiers_quadruped.CN.md)、[卡片 2](cards/2026_noninertial_legged.CN.md) |
| R10 | 2025–2026 | 综述之后：一手论文核查 | [核查记录](_post_survey_primary_papers.CN.md) |

---

## R1｜2020｜Zhao 等：第一版树

```mermaid
graph LR
    ROOT["学习型足式运动控制 适应 鲁棒 恢复"]
    A["A 让仿真更像真机"]
    ROOT --> A
    B["B 让策略不怕差距"]
    ROOT --> B
    C["C 让策略会适应"]
    ROOT --> C
    D["D 出事时兜底"]
    ROOT --> D
    E["E 结构 先验 平台"]
    ROOT --> E
    XB["X 横向问题"]
    ROOT --> XB
    M2["M2 系统辨识 执行器建模 🆕"]
    A --> M2
    DA["域适应 视觉特征对齐 ⭐ 🆕"]
    A --> DA
    L1["L1 sim2real 差距 🔴 🆕"]
    A -.-> L1
    L14["L14 仿真本身局限 接触 软地形 🔴 🆕"]
    A -.-> L14
    M1["M1 域随机化 ⭐ 🆕"]
    B --> M1
    M3["M3 鲁棒 对抗 RL 🆕"]
    B --> M3
    L2["L2 DR 保守 范围靠人定 🔴 ⭐ 🆕"]
    B -.-> L2
    M5["M5 元学习 上下文适应 🆕"]
    C --> M5
    M7["M7 真机训练 持续学习 ⭐ 🆕"]
    C --> M7
    L3["L3 OOD 外推差 🔴 🆕"]
    C -.-> L3
    L8["L8 部署中持续适应 突变 漂移 🔴 🆕"]
    C -.-> L8
    L4["L4 样本贵 真机数据贵 🔴 🆕"]
    C -.-> L4
    L5["L5 无安全 稳定保证 🔴 🆕"]
    D -.-> L5
    L9["L9 真机试错风险 复位 损耗 🔴 🆕"]
    D -.-> L9
    M13["M13 运动先验 模仿 🆕"]
    E --> M13
    M17["M17 感知运动 🆕"]
    E --> M17
    L6["L6 评测不统一 无鲁棒性指标 🔴 🆕"]
    XB -.-> L6
    classDef meth fill:#eef2ff,stroke:#6670aa,color:#222
    classDef open fill:#ffe1e1,stroke:#c62828,color:#222
    classDef part fill:#fff6cc,stroke:#b58900,color:#222
    classDef done fill:#dcf5dc,stroke:#2e7d32,color:#222
    classDef br fill:#f4f4f4,stroke:#555,color:#111,font-weight:bold
    class A br
    class B br
    class C br
    class D br
    class E br
    class XB br
    class M2 meth
    class DA meth
    class L1 open
    class L14 open
    class M1 meth
    class M3 meth
    class L2 open
    class M5 meth
    class M7 meth
    class L3 open
    class L8 open
    class L4 open
    class L5 open
    class L9 open
    class M13 meth
    class M17 meth
    class L6 open
```

**这一轮做了什么**：第一篇综述，没有"上一版"，所以这一轮的任务是把骨架搭起来。

| 新方法（🆕） | 已解决的局限 | 仍开放 | 作者点名的未来方向（⭐） |
|---|---|---|---|
| M1 域随机化（作者称最广泛采用）；M2 系统辨识；M3 鲁棒 RL（只一小节）；M5 元学习；M7 持续学习（策略蒸馏，弱对应）；M13 模仿学习（弱）；M17 视觉随机化；域适应（视觉特征对齐） | 无 | L1 sim2real 差距；L2 域随机化靠经验、"过度随机化有害"；L3 真机会遇到仿真没见过的情况；L4、L9 真机学习危险；L5 安全是在线训练的主要挑战（本文不覆盖）；L6 导航缺标准仿真环境；L8 参数随温度、磨损变化，辨识会过期；L14 仿真模拟不准 | 把域随机化和域适应结合；渐进式训练、持续学习、奖励塑形；需要理论与实验弄清这些技术为什么有效 |

**这一轮没有提到的**（沉默也是信息）：教师-学生（M4）、安全方法（M9）、不确定性（M10，只有一条引用）、跌倒恢复（M11）、执行器故障（M12，只有"磨损"一词）、轮足（M16）。足式只出现一次（六足机器人）。

---

## R2｜2021｜Ibarz 等：真机经验让树多了"兜底"一枝

```mermaid
graph LR
    ROOT["学习型足式运动控制 适应 鲁棒 恢复"]
    A["A 让仿真更像真机"]
    ROOT --> A
    B["B 让策略不怕差距"]
    ROOT --> B
    C["C 让策略会适应"]
    ROOT --> C
    D["D 出事时兜底"]
    ROOT --> D
    E["E 结构 先验 平台"]
    ROOT --> E
    XB["X 横向问题"]
    ROOT --> XB
    M2["M2 系统辨识 执行器建模"]
    A --> M2
    DA["域适应 视觉特征对齐 ⭐"]
    A --> DA
    L1["L1 sim2real 差距 🟡"]
    A -.-> L1
    L14["L14 仿真本身局限 接触 软地形 🔴"]
    A -.-> L14
    M1["M1 域随机化 ⭐"]
    B --> M1
    M3["M3 鲁棒 对抗 RL"]
    B --> M3
    L2["L2 DR 保守 范围靠人定 🔴 ⭐"]
    B -.-> L2
    M4["M4 教师-学生 隐式适应 🆕"]
    C --> M4
    M5["M5 元学习 上下文适应 ⭐"]
    C --> M5
    M6["M6 显式参数估计 🆕"]
    C --> M6
    M7["M7 真机训练 持续学习 ⭐"]
    C --> M7
    M14["M14 世界模型 🆕"]
    C --> M14
    L3["L3 OOD 外推差 🔴"]
    C -.-> L3
    L8["L8 部署中持续适应 突变 漂移 🔴"]
    C -.-> L8
    L4["L4 样本贵 真机数据贵 🔴"]
    C -.-> L4
    M9["M9 安全 约束 复位 回退 🆕"]
    D --> M9
    M10["M10 不确定性 OOD 检测 ⭐ 🆕"]
    D --> M10
    M11["M11 跌倒 推扰恢复 🆕"]
    D --> M11
    L5["L5 无安全 稳定保证 🔴"]
    D -.-> L5
    L9["L9 真机试错风险 复位 损耗 🔴"]
    D -.-> L9
    L10["L10 不知估计是否可信 🔴 🆕"]
    D -.-> L10
    M8["M8 学习+模型基控制 🆕"]
    E --> M8
    M13["M13 运动先验 模仿"]
    E --> M13
    M17["M17 感知运动"]
    E --> M17
    L7["L7 奖励 课程靠人工 🔴 🆕"]
    E -.-> L7
    L6["L6 评测不统一 无鲁棒性指标 🔴"]
    XB -.-> L6
    classDef meth fill:#eef2ff,stroke:#6670aa,color:#222
    classDef open fill:#ffe1e1,stroke:#c62828,color:#222
    classDef part fill:#fff6cc,stroke:#b58900,color:#222
    classDef done fill:#dcf5dc,stroke:#2e7d32,color:#222
    classDef br fill:#f4f4f4,stroke:#555,color:#111,font-weight:bold
    class A br
    class B br
    class C br
    class D br
    class E br
    class XB br
    class M2 meth
    class DA meth
    class L1 part
    class L14 open
    class M1 meth
    class M3 meth
    class L2 open
    class M4 meth
    class M5 meth
    class M6 meth
    class M7 meth
    class M14 meth
    class L3 open
    class L8 open
    class L4 open
    class M9 meth
    class M10 meth
    class M11 meth
    class L5 open
    class L9 open
    class L10 open
    class M8 meth
    class M13 meth
    class M17 meth
    class L7 open
    class L6 open
```

| 新方法（🆕） | 已解决的局限（由谁） | 仍开放 | 作者点名的未来方向（⭐） |
|---|---|---|---|
| M4 特权学习（learning by cheating、Lee 2020 本体历史）；M6 状态估计（一笔）；M8 残差 RL、轨迹生成器；M9 约束、规则急停、复位；M10 集成网络判断不安全；M11 "预测要摔→起身策略接管"（只为减少训练中摔倒）；M14 基于模型的 RL | **L1 🔴→🟡**：作者称"执行器和延迟的准确建模显著缩小了现实差距"（引 Tan 等 2018，Minitaur 四足）。只是缩小，不是消除 | L8：足式策略"几周后可能失效"；L9："task persistence"（自动复位、不把自己弄坏）基本没解决；🆕 L10：神经网络的不确定性估计"特别难"；🆕 L7：奖励设计的工作量只会增加；L4：真机学走路要数千万样本 | 在线调整、为快速适应而优化、终身学习（M5、M7）；可靠的不确定性估计（M10） |

**本轮小结**：树上第一次出现了"出事时兜底"（D 枝）。但 Ibarz 讲的恢复和不确定性都是**为了训练时少摔**，不是为了部署时应对故障。执行器故障只作为"动力学变化的来源"被提到一句。

---

## R3｜2022｜Moos 等：鲁棒 RL 的理论视角

```mermaid
graph LR
    ROOT["学习型足式运动控制 适应 鲁棒 恢复"]
    A["A 让仿真更像真机"]
    ROOT --> A
    B["B 让策略不怕差距"]
    ROOT --> B
    C["C 让策略会适应"]
    ROOT --> C
    D["D 出事时兜底"]
    ROOT --> D
    E["E 结构 先验 平台"]
    ROOT --> E
    XB["X 横向问题"]
    ROOT --> XB
    M2["M2 系统辨识 执行器建模"]
    A --> M2
    DA["域适应 视觉特征对齐 ⭐"]
    A --> DA
    L1["L1 sim2real 差距 🟡"]
    A -.-> L1
    L14["L14 仿真本身局限 接触 软地形 🔴"]
    A -.-> L14
    M1["M1 域随机化 ⭐"]
    B --> M1
    M3["M3 鲁棒 对抗 RL ⭐"]
    B --> M3
    L2["L2 DR 保守 范围靠人定 🔴 ⭐"]
    B -.-> L2
    M4["M4 教师-学生 隐式适应"]
    C --> M4
    M5["M5 元学习 上下文适应 ⭐"]
    C --> M5
    M6["M6 显式参数估计"]
    C --> M6
    M7["M7 真机训练 持续学习 ⭐"]
    C --> M7
    M14["M14 世界模型"]
    C --> M14
    L3["L3 OOD 外推差 🔴"]
    C -.-> L3
    L8["L8 部署中持续适应 突变 漂移 🔴"]
    C -.-> L8
    L15["L15 多因素同时变化 复合故障 🔴 🆕"]
    C -.-> L15
    L4["L4 样本贵 真机数据贵 🔴"]
    C -.-> L4
    M9["M9 安全 约束 复位 回退"]
    D --> M9
    M10["M10 不确定性 OOD 检测 ⭐"]
    D --> M10
    M11["M11 跌倒 推扰恢复"]
    D --> M11
    L5["L5 无安全 稳定保证 🔴"]
    D -.-> L5
    L9["L9 真机试错风险 复位 损耗 🔴"]
    D -.-> L9
    L10["L10 不知估计是否可信 🔴"]
    D -.-> L10
    M8["M8 学习+模型基控制"]
    E --> M8
    M13["M13 运动先验 模仿"]
    E --> M13
    M17["M17 感知运动"]
    E --> M17
    L7["L7 奖励 课程靠人工 🔴"]
    E -.-> L7
    L6["L6 评测不统一 无鲁棒性指标 🔴 ⭐"]
    XB -.-> L6
    classDef meth fill:#eef2ff,stroke:#6670aa,color:#222
    classDef open fill:#ffe1e1,stroke:#c62828,color:#222
    classDef part fill:#fff6cc,stroke:#b58900,color:#222
    classDef done fill:#dcf5dc,stroke:#2e7d32,color:#222
    classDef br fill:#f4f4f4,stroke:#555,color:#111,font-weight:bold
    class A br
    class B br
    class C br
    class D br
    class E br
    class XB br
    class M2 meth
    class DA meth
    class L1 part
    class L14 open
    class M1 meth
    class M3 meth
    class L2 open
    class M4 meth
    class M5 meth
    class M6 meth
    class M7 meth
    class M14 meth
    class L3 open
    class L8 open
    class L15 open
    class L4 open
    class M9 meth
    class M10 meth
    class M11 meth
    class L5 open
    class L9 open
    class L10 open
    class M8 meth
    class M13 meth
    class M17 meth
    class L7 open
    class L6 open
```

| 新方法（🆕） | 已解决的局限（由谁） | 仍开放 | 作者点名的未来方向（⭐） |
|---|---|---|---|
| 无新方法族；M3 被细分为四类：转移鲁棒、扰动鲁棒（RARL）、动作鲁棒、观测鲁棒 | 无 | L2 被加重：最坏情况分析"产生过于保守的策略"，不确定集合"从哪来通常不清楚"；L5：深度网络下理论保证"基本失效"；L6："没有统一的基线""缺少统一的鲁棒性度量"；🆕 **L15**：实验"大多只改一两个物理参数"，而真实问题"很少只有单个参数变化" | 建立统一基线与基准任务集；评估大量参数、扰动下适应能力的度量；把鲁棒方法推到真实复杂系统 |

**本轮小结**：这一轮第一次长出 **L15（多因素同时变化）**。这是一篇理论综述，全文没有一个真实足式机器人的例子，但它点出的"只测单一参数"的问题，到 2026 年的足式综述（R9）里又以"多重、复合故障"的形式被点名。

---

## R4｜2023｜Beck 等：元学习视角下的适应与 OOD

```mermaid
graph LR
    ROOT["学习型足式运动控制 适应 鲁棒 恢复"]
    A["A 让仿真更像真机"]
    ROOT --> A
    B["B 让策略不怕差距"]
    ROOT --> B
    C["C 让策略会适应"]
    ROOT --> C
    D["D 出事时兜底"]
    ROOT --> D
    E["E 结构 先验 平台"]
    ROOT --> E
    XB["X 横向问题"]
    ROOT --> XB
    M2["M2 系统辨识 执行器建模"]
    A --> M2
    DA["域适应 视觉特征对齐 ⭐"]
    A --> DA
    L1["L1 sim2real 差距 🟡"]
    A -.-> L1
    L14["L14 仿真本身局限 接触 软地形 🔴"]
    A -.-> L14
    M1["M1 域随机化 ⭐"]
    B --> M1
    M3["M3 鲁棒 对抗 RL ⭐"]
    B --> M3
    L2["L2 DR 保守 范围靠人定 🔴 ⭐"]
    B -.-> L2
    M4["M4 教师-学生 隐式适应"]
    C --> M4
    M5["M5 元学习 上下文适应 ⭐"]
    C --> M5
    M6["M6 显式参数估计"]
    C --> M6
    M7["M7 真机训练 持续学习 ⭐"]
    C --> M7
    M14["M14 世界模型"]
    C --> M14
    L3["L3 OOD 外推差 🔴 ⭐"]
    C -.-> L3
    L8["L8 部署中持续适应 突变 漂移 🔴"]
    C -.-> L8
    L15["L15 多因素同时变化 复合故障 🔴"]
    C -.-> L15
    L4["L4 样本贵 真机数据贵 🔴"]
    C -.-> L4
    M9["M9 安全 约束 复位 回退"]
    D --> M9
    M10["M10 不确定性 OOD 检测 ⭐"]
    D --> M10
    M11["M11 跌倒 推扰恢复"]
    D --> M11
    L5["L5 无安全 稳定保证 🔴"]
    D -.-> L5
    L9["L9 真机试错风险 复位 损耗 🔴"]
    D -.-> L9
    L10["L10 不知估计是否可信 🔴"]
    D -.-> L10
    M8["M8 学习+模型基控制"]
    E --> M8
    M13["M13 运动先验 模仿"]
    E --> M13
    M17["M17 感知运动"]
    E --> M17
    L7["L7 奖励 课程靠人工 🔴"]
    E -.-> L7
    L13["L13 黑箱 不可解释 🔴 🆕"]
    E -.-> L13
    L6["L6 评测不统一 无鲁棒性指标 🔴 ⭐"]
    XB -.-> L6
    classDef meth fill:#eef2ff,stroke:#6670aa,color:#222
    classDef open fill:#ffe1e1,stroke:#c62828,color:#222
    classDef part fill:#fff6cc,stroke:#b58900,color:#222
    classDef done fill:#dcf5dc,stroke:#2e7d32,color:#222
    classDef br fill:#f4f4f4,stroke:#555,color:#111,font-weight:bold
    class A br
    class B br
    class C br
    class D br
    class E br
    class XB br
    class M2 meth
    class DA meth
    class L1 part
    class L14 open
    class M1 meth
    class M3 meth
    class L2 open
    class M4 meth
    class M5 meth
    class M6 meth
    class M7 meth
    class M14 meth
    class L3 open
    class L8 open
    class L15 open
    class L4 open
    class M9 meth
    class M10 meth
    class M11 meth
    class L5 open
    class L9 open
    class L10 open
    class M8 meth
    class M13 meth
    class M17 meth
    class L7 open
    class L13 open
    class L6 open
```

> 注意：本轮读的是这篇综述 2025 年的期刊版（v4，改名为 *A Tutorial on Meta-Reinforcement Learning*），不是 2023 年的 v1。

| 新方法（🆕） | 已解决的局限（由谁） | 仍开放 | 作者点名的未来方向（⭐） |
|---|---|---|---|
| 无新方法族；M5 被细分为参数化策略梯度（MAML 类）、黑箱（循环网络）、任务推断三类；作者指出 RMA 与任务推断类"几乎相同" | 无 | **L3 被大幅加重**：任务推断类方法遇到训练时"表示不出来"的新任务"会失效"；训练与测试差得太远时"任何元学习都可能是灾难性的"；L8：非平稳问题"是开放领域"；L10：处理任务不确定性"很难"；🆕 L13：用计算换工程经验，代价是可解释性；L4：元训练样本昂贵 | **OOD 时应"优雅地失败"，退回人工设计的算法**（M10、M9）；在更宽的任务分布上训练；更多样的基准 |

**本轮小结**：Beck 等写下了整条链里最接近 GRAM 思路的一句话：理想的方法在能用先验时用先验，不能用时"优雅地失败"，退回人工设计的算法。但综述没有给出检测"不能用"的手段。另外，作者认为在机器人上，最大的障碍是 sim-to-real 差距，不是探索。

---

## R5｜2024｜Ha 等：第一篇足式专门的权威综述

```mermaid
graph LR
    ROOT["学习型足式运动控制 适应 鲁棒 恢复"]
    A["A 让仿真更像真机"]
    ROOT --> A
    B["B 让策略不怕差距"]
    ROOT --> B
    C["C 让策略会适应"]
    ROOT --> C
    D["D 出事时兜底"]
    ROOT --> D
    E["E 结构 先验 平台"]
    ROOT --> E
    XB["X 横向问题"]
    ROOT --> XB
    M2["M2 系统辨识 执行器建模"]
    A --> M2
    SD["系统设计 低增益 观测选择 🆕"]
    A --> SD
    DS["可微仿真 ⭐ 🆕"]
    A --> DS
    DA["域适应 视觉特征对齐 ⭐"]
    A --> DA
    L1["L1 sim2real 差距 🟡"]
    A -.-> L1
    L1a["四足盲走零样本上真机 ✅ 🆕"]
    A -.-> L1a
    L14["L14 仿真本身局限 接触 软地形 🔴"]
    A -.-> L14
    M1["M1 域随机化 ⭐"]
    B --> M1
    M3["M3 鲁棒 对抗 RL ⭐"]
    B --> M3
    CU["课程学习 逐步加扰动 🆕"]
    B --> CU
    L2["L2 DR 保守 范围靠人定 🔴 ⭐"]
    B -.-> L2
    M4["M4 教师-学生 隐式适应"]
    C --> M4
    M5["M5 元学习 上下文适应 ⭐"]
    C --> M5
    M6["M6 显式参数估计"]
    C --> M6
    M7["M7 真机训练 持续学习 ⭐"]
    C --> M7
    M14["M14 世界模型"]
    C --> M14
    L3["L3 OOD 外推差 🔴 ⭐"]
    C -.-> L3
    L8["L8 部署中持续适应 突变 漂移 🔴"]
    C -.-> L8
    L8a["训练范围内参数变化的在线适应 ✅ 🆕"]
    C -.-> L8a
    L15["L15 多因素同时变化 复合故障 🔴"]
    C -.-> L15
    L4["L4 样本贵 真机数据贵 🔴"]
    C -.-> L4
    M9["M9 安全 约束 复位 回退 ⭐"]
    D --> M9
    M10["M10 不确定性 OOD 检测 ⭐"]
    D --> M10
    M11["M11 跌倒 推扰恢复"]
    D --> M11
    L5["L5 无安全 稳定保证 🔴 ⭐"]
    D -.-> L5
    L9["L9 真机试错风险 复位 损耗 🔴"]
    D -.-> L9
    L10["L10 不知估计是否可信 🔴"]
    D -.-> L10
    L11["L11 多技能整合 恢复接回 🔴 🆕"]
    D -.-> L11
    M8["M8 学习+模型基控制"]
    E --> M8
    M13["M13 运动先验 模仿"]
    E --> M13
    M15["M15 基础模型 大模型 ⭐ 🆕"]
    E --> M15
    M16["M16 轮足混合运动 ⭐ 🆕"]
    E --> M16
    M17["M17 感知运动"]
    E --> M17
    L12["L12 轮足研究少 🔴 ⭐ 🆕"]
    E -.-> L12
    L7["L7 奖励 课程靠人工 🔴"]
    E -.-> L7
    L13["L13 黑箱 不可解释 🔴"]
    E -.-> L13
    L6["L6 评测不统一 无鲁棒性指标 🔴 ⭐"]
    XB -.-> L6
    classDef meth fill:#eef2ff,stroke:#6670aa,color:#222
    classDef open fill:#ffe1e1,stroke:#c62828,color:#222
    classDef part fill:#fff6cc,stroke:#b58900,color:#222
    classDef done fill:#dcf5dc,stroke:#2e7d32,color:#222
    classDef br fill:#f4f4f4,stroke:#555,color:#111,font-weight:bold
    class A br
    class B br
    class C br
    class D br
    class E br
    class XB br
    class M2 meth
    class SD meth
    class DS meth
    class DA meth
    class L1 part
    class L1a done
    class L14 open
    class M1 meth
    class M3 meth
    class CU meth
    class L2 open
    class M4 meth
    class M5 meth
    class M6 meth
    class M7 meth
    class M14 meth
    class L3 open
    class L8 open
    class L8a done
    class L15 open
    class L4 open
    class M9 meth
    class M10 meth
    class M11 meth
    class L5 open
    class L9 open
    class L10 open
    class L11 open
    class M8 meth
    class M13 meth
    class M15 meth
    class M16 meth
    class M17 meth
    class L12 open
    class L7 open
    class L13 open
    class L6 open
```

| 新方法（🆕） | 已解决的局限（由谁） | 仍开放 | 作者点名的未来方向（⭐） |
|---|---|---|---|
| M15 基础模型（SayTap、RT-2 类）；**M16 轮足混合运动（§8.5 专节）**；系统设计作为 sim-to-real 手段；课程学习；可微仿真。M4 被评为"近年最流行的方法类别之一"；M13 AMP 类运动先验 | **✅ 四足盲走零样本上真机**：执行器网络（Hwangbo 2019）+ 域随机化 + 教师-学生（Lee 2020、RMA 2021）。**✅ 训练范围内的参数变化在线适应**：教师-学生隐式适应；显式估计参数多了难以扩展，所以转向隐式 | L1 仍 🟡："建模误差的主要来源是执行器动态"，电机会发热；L3：域随机化只是"希望"真实世界落在训练范围内；L9：腿式机器人欠驱动、易摔，没有可靠复位；L5：在踏石、狭窄空间等安全关键场景表现不好；🆕 L11：每个技能都要重调奖励，技能间不能迁移；🆕 L12：轮足"还很年轻"；L14：软地形难仿真 | 安全约束与安全滤波器（"在运动上应用有限"，可帮助认证）；**轮足混合运动"需要更多研究"**；大模型做通才运动控制；可微仿真 |

**这一轮综述完全没提的**（对我们最重要的发现之一）：作者对正文检索了 fault、broken、malfunction、uncertain、OOD、ensemble、lifelong、continual、benchmark 等词：**执行器故障（M12）0 次，不确定性/OOD（M10）0 次，持续学习 0 次，基准 0 次，对抗鲁棒 RL（M3）0 次**。跌倒恢复只有两句。轮足一节只讲走-驶切换，不涉及轮足的鲁棒性、适应或故障。

---

## R6｜2024｜Tang 等：按"真机成熟度"给领域打分

```mermaid
graph LR
    ROOT["学习型足式运动控制 适应 鲁棒 恢复"]
    A["A 让仿真更像真机"]
    ROOT --> A
    B["B 让策略不怕差距"]
    ROOT --> B
    C["C 让策略会适应"]
    ROOT --> C
    D["D 出事时兜底"]
    ROOT --> D
    E["E 结构 先验 平台"]
    ROOT --> E
    XB["X 横向问题"]
    ROOT --> XB
    M2["M2 系统辨识 执行器建模"]
    A --> M2
    SD["系统设计 低增益 观测选择"]
    A --> SD
    DS["可微仿真 ⭐"]
    A --> DS
    DA["域适应 视觉特征对齐 ⭐"]
    A --> DA
    L1["L1 sim2real 差距 🟡"]
    A -.-> L1
    L1a["四足盲走零样本上真机 ✅"]
    A -.-> L1a
    L14["L14 仿真本身局限 接触 软地形 🔴"]
    A -.-> L14
    M1["M1 域随机化 ⭐"]
    B --> M1
    M3["M3 鲁棒 对抗 RL ⭐"]
    B --> M3
    CU["课程学习 逐步加扰动"]
    B --> CU
    L2["L2 DR 保守 范围靠人定 🟡 ⭐"]
    B -.-> L2
    M4["M4 教师-学生 隐式适应"]
    C --> M4
    M5["M5 元学习 上下文适应 ⭐"]
    C --> M5
    M6["M6 显式参数估计"]
    C --> M6
    M7["M7 真机训练 持续学习 ⭐"]
    C --> M7
    M14["M14 世界模型"]
    C --> M14
    L3["L3 OOD 外推差 🔴 ⭐"]
    C -.-> L3
    L8["L8 部署中持续适应 突变 漂移 🔴"]
    C -.-> L8
    L8a["训练范围内参数变化的在线适应 ✅"]
    C -.-> L8a
    L15["L15 多因素同时变化 复合故障 🔴"]
    C -.-> L15
    L4["L4 样本贵 真机数据贵 🔴"]
    C -.-> L4
    M9["M9 安全 约束 复位 回退 ⭐"]
    D --> M9
    M10["M10 不确定性 OOD 检测 ⭐"]
    D --> M10
    M11["M11 跌倒 推扰恢复 ⭐"]
    D --> M11
    L5["L5 无安全 稳定保证 🔴 ⭐"]
    D -.-> L5
    L9["L9 真机试错风险 复位 损耗 🔴 ⭐"]
    D -.-> L9
    L10["L10 不知估计是否可信 🔴"]
    D -.-> L10
    L11["L11 多技能整合 恢复接回 🔴"]
    D -.-> L11
    L17["四足跌倒后起身 🟡 🆕"]
    D -.-> L17
    M8["M8 学习+模型基控制"]
    E --> M8
    M13["M13 运动先验 模仿"]
    E --> M13
    M15["M15 基础模型 大模型 ⭐"]
    E --> M15
    M16["M16 轮足混合运动 ⭐"]
    E --> M16
    M17["M17 感知运动"]
    E --> M17
    L12["L12 轮足研究少 🔴 ⭐"]
    E -.-> L12
    L7["L7 奖励 课程靠人工 🔴"]
    E -.-> L7
    L13["L13 黑箱 不可解释 🔴"]
    E -.-> L13
    L6["L6 评测不统一 无鲁棒性指标 🔴 ⭐"]
    XB -.-> L6
    classDef meth fill:#eef2ff,stroke:#6670aa,color:#222
    classDef open fill:#ffe1e1,stroke:#c62828,color:#222
    classDef part fill:#fff6cc,stroke:#b58900,color:#222
    classDef done fill:#dcf5dc,stroke:#2e7d32,color:#222
    classDef br fill:#f4f4f4,stroke:#555,color:#111,font-weight:bold
    class A br
    class B br
    class C br
    class D br
    class E br
    class XB br
    class M2 meth
    class SD meth
    class DS meth
    class DA meth
    class L1 part
    class L1a done
    class L14 open
    class M1 meth
    class M3 meth
    class CU meth
    class L2 part
    class M4 meth
    class M5 meth
    class M6 meth
    class M7 meth
    class M14 meth
    class L3 open
    class L8 open
    class L8a done
    class L15 open
    class L4 open
    class M9 meth
    class M10 meth
    class M11 meth
    class L5 open
    class L9 open
    class L10 open
    class L11 open
    class L17 part
    class M8 meth
    class M13 meth
    class M15 meth
    class M16 meth
    class M17 meth
    class L12 open
    class L7 open
    class L13 open
    class L6 open
```

| 新方法（🆕） | 已解决的局限（由谁） | 仍开放 | 作者点名的未来方向（⭐） |
|---|---|---|---|
| 无新方法族；M15 新增用途：用大模型自动设计奖励和域随机化范围（DrEureka） | **L2 🔴→🟡**：DrEureka 用大模型自动配置域随机化，减少人工调参（部分）。四足运动被列为 DRL 最成熟的应用之一，印证上一轮的 ✅ | 🆕 **四足跌倒起身 🟡**："跳跃和跌倒恢复目前都只在平地上验证过"；L9：真机学习"人在旁边复位、保安全"是"目前唯一的办法"；L6：需要标准化的真机评测协议；L7：运动与导航的成功靠大量人工设计奖励；L8：真机微调大多只在受限的实验室环境验证 | 安全地大量收集真机经验；自动化真机学习（自动复位 + 安全探索）；跌倒恢复作为真机 RL 的"使能技能"；多技能联合训练提升鲁棒性；标准化评测 |

**本轮沉默**：M3、M5、M10、M12 全文未提；L10（估计是否可信）未提。轮足只有 Lee 2024 一篇导航工作。

---

## R7｜2025｜Gu 等：人形视角

```mermaid
graph LR
    ROOT["学习型足式运动控制 适应 鲁棒 恢复"]
    A["A 让仿真更像真机"]
    ROOT --> A
    B["B 让策略不怕差距"]
    ROOT --> B
    C["C 让策略会适应"]
    ROOT --> C
    D["D 出事时兜底"]
    ROOT --> D
    E["E 结构 先验 平台"]
    ROOT --> E
    XB["X 横向问题"]
    ROOT --> XB
    M2["M2 系统辨识 执行器建模"]
    A --> M2
    SD["系统设计 低增益 观测选择"]
    A --> SD
    DS["可微仿真 ⭐"]
    A --> DS
    DA["域适应 视觉特征对齐 ⭐"]
    A --> DA
    L1["L1 sim2real 差距 🟡"]
    A -.-> L1
    L1a["四足盲走零样本上真机 ✅"]
    A -.-> L1a
    L14["L14 仿真本身局限 接触 软地形 🔴"]
    A -.-> L14
    M1["M1 域随机化 ⭐"]
    B --> M1
    M3["M3 鲁棒 对抗 RL ⭐"]
    B --> M3
    CU["课程学习 逐步加扰动"]
    B --> CU
    L2["L2 DR 保守 范围靠人定 🟡 ⭐"]
    B -.-> L2
    M4["M4 教师-学生 隐式适应"]
    C --> M4
    M5["M5 元学习 上下文适应 ⭐"]
    C --> M5
    M6["M6 显式参数估计"]
    C --> M6
    M7["M7 真机训练 持续学习 ⭐"]
    C --> M7
    M14["M14 世界模型 ⭐"]
    C --> M14
    L3["L3 OOD 外推差 🔴 ⭐"]
    C -.-> L3
    L8["L8 部署中持续适应 突变 漂移 🔴"]
    C -.-> L8
    L8a["训练范围内参数变化的在线适应 ✅"]
    C -.-> L8a
    L15["L15 多因素同时变化 复合故障 🔴"]
    C -.-> L15
    L4["L4 样本贵 真机数据贵 🔴"]
    C -.-> L4
    M9["M9 安全 约束 复位 回退 ⭐"]
    D --> M9
    M10["M10 不确定性 OOD 检测 ⭐"]
    D --> M10
    M11["M11 跌倒 推扰恢复 ⭐"]
    D --> M11
    L5["L5 无安全 稳定保证 🔴 ⭐"]
    D -.-> L5
    L9["L9 真机试错风险 复位 损耗 🔴 ⭐"]
    D -.-> L9
    L10["L10 不知估计是否可信 🔴"]
    D -.-> L10
    L11["L11 多技能整合 恢复接回 🔴"]
    D -.-> L11
    L17["四足跌倒后起身 🟡"]
    D -.-> L17
    M8["M8 学习+模型基控制 ⭐"]
    E --> M8
    M13["M13 运动先验 模仿"]
    E --> M13
    M15["M15 基础模型 大模型 ⭐"]
    E --> M15
    M16["M16 轮足混合运动 ⭐"]
    E --> M16
    M17["M17 感知运动"]
    E --> M17
    L12["L12 轮足研究少 🔴 ⭐"]
    E -.-> L12
    L7["L7 奖励 课程靠人工 🔴"]
    E -.-> L7
    L13["L13 黑箱 不可解释 🔴"]
    E -.-> L13
    L6["L6 评测不统一 无鲁棒性指标 🔴 ⭐"]
    XB -.-> L6
    classDef meth fill:#eef2ff,stroke:#6670aa,color:#222
    classDef open fill:#ffe1e1,stroke:#c62828,color:#222
    classDef part fill:#fff6cc,stroke:#b58900,color:#222
    classDef done fill:#dcf5dc,stroke:#2e7d32,color:#222
    classDef br fill:#f4f4f4,stroke:#555,color:#111,font-weight:bold
    class A br
    class B br
    class C br
    class D br
    class E br
    class XB br
    class M2 meth
    class SD meth
    class DS meth
    class DA meth
    class L1 part
    class L1a done
    class L14 open
    class M1 meth
    class M3 meth
    class CU meth
    class L2 part
    class M4 meth
    class M5 meth
    class M6 meth
    class M7 meth
    class M14 meth
    class L3 open
    class L8 open
    class L8a done
    class L15 open
    class L4 open
    class M9 meth
    class M10 meth
    class M11 meth
    class L5 open
    class L9 open
    class L10 open
    class L11 open
    class L17 part
    class M8 meth
    class M13 meth
    class M15 meth
    class M16 meth
    class M17 meth
    class L12 open
    class L7 open
    class L13 open
    class L6 open
```

| 新方法（🆕） | 已解决的局限（由谁） | 仍开放 | 作者点名的未来方向（⭐） |
|---|---|---|---|
| 无新方法族（M14 世界模型、M15 VLA 篇幅大增） | 无新的 | L1：作者称 sim-to-real 差距是"RL 的阿喀琉斯之踵"，现有方法"多是一案一议"，"没有系统性解法"；L2：训练"对随机化范围敏感"；L5：从四足搬到人形需要更强的安全措施；L6：缺统一基准，仿真基准不能预测真机；L11：多专家混合有"专家不平衡"、分层 RL "难以扩展"；L14：物理引擎解不准接触 | 更好的物理引擎和 real-to-sim 工具；世界模型 + 少量真机数据微调；建立人形安全评测流程；"任意姿态跌倒恢复"是学习方法相对模型方法的优势场景；学习方法与模型方法互补 |

**综述之间的分歧（本轮出现）**：

| 问题 | Tang 等（R6） | Gu 等（R7） | 怎么理解 |
|---|---|---|---|
| sim-to-real 差距解决到什么程度 | 四足运动是最成熟的应用之一 | "阿喀琉斯之踵"，没有系统性解法 | 平台不同：四足本身稳定，人形一出错就摔。两者都对，所以 L1 在树上保持 🟡，并拆出"四足盲走 ✅" |
| 真机训练有没有用 | 真机学习只在受限实验室验证 | 真机 RL "几乎从不实用" | Ibarz（R2）曾主张真机终身学习很重要。三篇的趋势：真机学习越来越被看作补充，而不是主路线 |

---

## R8｜2026｜Aljalbout 等：现实差距的系统梳理（Annual Review 2026）

```mermaid
graph LR
    ROOT["学习型足式运动控制 适应 鲁棒 恢复"]
    A["A 让仿真更像真机"]
    ROOT --> A
    B["B 让策略不怕差距"]
    ROOT --> B
    C["C 让策略会适应"]
    ROOT --> C
    D["D 出事时兜底"]
    ROOT --> D
    E["E 结构 先验 平台"]
    ROOT --> E
    XB["X 横向问题"]
    ROOT --> XB
    M2["M2 系统辨识 执行器建模"]
    A --> M2
    SD["系统设计 低增益 观测选择"]
    A --> SD
    DS["可微仿真 ⭐"]
    A --> DS
    SBI["仿真参数后验推断 SBI ⭐ 🆕"]
    A --> SBI
    DA["域适应 视觉特征对齐 ⭐"]
    A --> DA
    L1["L1 sim2real 差距 🟡"]
    A -.-> L1
    L1a["四足盲走零样本上真机 ✅"]
    A -.-> L1a
    L14["L14 仿真本身局限 接触 软地形 🔴"]
    A -.-> L14
    M1["M1 域随机化 ⭐"]
    B --> M1
    M3["M3 鲁棒 对抗 RL ⭐"]
    B --> M3
    CU["课程学习 逐步加扰动"]
    B --> CU
    REG["策略平滑正则 🆕"]
    B --> REG
    L2["L2 DR 保守 范围靠人定 🟡 ⭐"]
    B -.-> L2
    M4["M4 教师-学生 隐式适应"]
    C --> M4
    M5["M5 元学习 上下文适应 ⭐"]
    C --> M5
    M6["M6 显式参数估计"]
    C --> M6
    M7["M7 真机训练 持续学习 ⭐"]
    C --> M7
    M14["M14 世界模型 ⭐"]
    C --> M14
    L3["L3 OOD 外推差 🔴 ⭐"]
    C -.-> L3
    L8["L8 部署中持续适应 突变 漂移 🔴"]
    C -.-> L8
    L8a["训练范围内参数变化的在线适应 ✅"]
    C -.-> L8a
    L15["L15 多因素同时变化 复合故障 🔴"]
    C -.-> L15
    L4["L4 样本贵 真机数据贵 🔴"]
    C -.-> L4
    M9["M9 安全 约束 复位 回退 ⭐"]
    D --> M9
    M10["M10 不确定性 OOD 检测 ⭐"]
    D --> M10
    M11["M11 跌倒 推扰恢复 ⭐"]
    D --> M11
    L5["L5 无安全 稳定保证 🔴 ⭐"]
    D -.-> L5
    L9["L9 真机试错风险 复位 损耗 🔴 ⭐"]
    D -.-> L9
    L10["L10 不知估计是否可信 🔴"]
    D -.-> L10
    L11["L11 多技能整合 恢复接回 🔴"]
    D -.-> L11
    L17["四足跌倒后起身 🟡"]
    D -.-> L17
    M8["M8 学习+模型基控制 ⭐"]
    E --> M8
    M13["M13 运动先验 模仿"]
    E --> M13
    M15["M15 基础模型 大模型 ⭐"]
    E --> M15
    M16["M16 轮足混合运动 ⭐"]
    E --> M16
    M17["M17 感知运动"]
    E --> M17
    L12["L12 轮足研究少 🔴 ⭐"]
    E -.-> L12
    L7["L7 奖励 课程靠人工 🔴"]
    E -.-> L7
    L13["L13 黑箱 不可解释 🔴"]
    E -.-> L13
    L6["L6 评测不统一 无鲁棒性指标 🔴 ⭐"]
    XB -.-> L6
    classDef meth fill:#eef2ff,stroke:#6670aa,color:#222
    classDef open fill:#ffe1e1,stroke:#c62828,color:#222
    classDef part fill:#fff6cc,stroke:#b58900,color:#222
    classDef done fill:#dcf5dc,stroke:#2e7d32,color:#222
    classDef br fill:#f4f4f4,stroke:#555,color:#111,font-weight:bold
    class A br
    class B br
    class C br
    class D br
    class E br
    class XB br
    class M2 meth
    class SD meth
    class DS meth
    class SBI meth
    class DA meth
    class L1 part
    class L1a done
    class L14 open
    class M1 meth
    class M3 meth
    class CU meth
    class REG meth
    class L2 part
    class M4 meth
    class M5 meth
    class M6 meth
    class M7 meth
    class M14 meth
    class L3 open
    class L8 open
    class L8a done
    class L15 open
    class L4 open
    class M9 meth
    class M10 meth
    class M11 meth
    class L5 open
    class L9 open
    class L10 open
    class L11 open
    class L17 part
    class M8 meth
    class M13 meth
    class M15 meth
    class M16 meth
    class M17 meth
    class L12 open
    class L7 open
    class L13 open
    class L6 open
```

| 新方法（🆕） | 已解决的局限（由谁） | 仍开放 | 作者点名的未来方向（⭐） |
|---|---|---|---|
| 仿真参数后验推断（SBI）；策略平滑正则（动作幅度惩罚、Lipschitz 损失）；作为缩小差距手段的系统设计（软件栈对齐、硬件设计） | 无新的 | L1：作者立场是"没有完美的仿真器，差距永远存在"，但"只要策略对差异足够鲁棒，仍能成功迁移"；新的差距来源：电机内部的底层控制器通常不在仿真里，且厂商相关；L6：成功率相同的两个策略"鲁棒性可能差很多"，仿真与真机排名相关性（SRCC）低时仿真就失去指导意义；L14：世界模型有累积误差、泛化差 | 错误参数的仿真器如何仍能学出可靠策略；仿真与世界模型合流；SBI；可微仿真 + 学习动力学；用仿真评测真实策略 |

**本轮沉默**：不确定性/OOD（M10、L10）、跌倒恢复（M11）、执行器故障（M12）、多技能整合（L11）未提及；安全只被当作"差距来源"（真机有仿真里没有的安全机制）。轮足只出现在一句"wheeled or legged"。

**到这一轮为止的一个规律**：每篇综述都在讲"怎样让策略在**训练范围内**适应、怎样缩小差距"，但**没有一篇专门讨论策略在出事（故障、自己估错）时怎么办**。D 枝（兜底）上的局限 L5、L9、L10 从 R1/R2 起一直是 🔴，只是被不同综述反复点名。

---

## R9｜2026｜2026 年足式补充：故障容错第一次进入综述

```mermaid
graph LR
    ROOT["学习型足式运动控制 适应 鲁棒 恢复"]
    A["A 让仿真更像真机"]
    ROOT --> A
    B["B 让策略不怕差距"]
    ROOT --> B
    C["C 让策略会适应"]
    ROOT --> C
    D["D 出事时兜底"]
    ROOT --> D
    E["E 结构 先验 平台"]
    ROOT --> E
    XB["X 横向问题"]
    ROOT --> XB
    M2["M2 系统辨识 执行器建模"]
    A --> M2
    SD["系统设计 低增益 观测选择"]
    A --> SD
    DS["可微仿真 ⭐"]
    A --> DS
    SBI["仿真参数后验推断 SBI ⭐"]
    A --> SBI
    DA["域适应 视觉特征对齐 ⭐"]
    A --> DA
    L1["L1 sim2real 差距 🟡"]
    A -.-> L1
    L1a["四足盲走零样本上真机 ✅"]
    A -.-> L1a
    L14["L14 仿真本身局限 接触 软地形 🔴"]
    A -.-> L14
    M1["M1 域随机化 ⭐"]
    B --> M1
    M3["M3 鲁棒 对抗 RL ⭐"]
    B --> M3
    CU["课程学习 逐步加扰动"]
    B --> CU
    REG["策略平滑正则"]
    B --> REG
    L2["L2 DR 保守 范围靠人定 🟡 ⭐"]
    B -.-> L2
    M4["M4 教师-学生 隐式适应"]
    C --> M4
    M5["M5 元学习 上下文适应 ⭐"]
    C --> M5
    M6["M6 显式参数估计"]
    C --> M6
    M7["M7 真机训练 持续学习 ⭐"]
    C --> M7
    M14["M14 世界模型 ⭐"]
    C --> M14
    L3["L3 OOD 外推差 🔴 ⭐"]
    C -.-> L3
    L8["L8 部署中持续适应 突变 漂移 🔴"]
    C -.-> L8
    L8a["训练范围内参数变化的在线适应 ✅"]
    C -.-> L8a
    L15["L15 多因素同时变化 复合故障 🔴 ⭐"]
    C -.-> L15
    L4["L4 样本贵 真机数据贵 🔴"]
    C -.-> L4
    M9["M9 安全 约束 复位 回退 ⭐"]
    D --> M9
    M10["M10 不确定性 OOD 检测 ⭐"]
    D --> M10
    M11["M11 跌倒 推扰恢复 ⭐"]
    D --> M11
    M12["M12 执行器故障容错 ⭐ 🆕"]
    D --> M12
    L5["L5 无安全 稳定保证 🔴 ⭐"]
    D -.-> L5
    L9["L9 真机试错风险 复位 损耗 🔴 ⭐"]
    D -.-> L9
    L10["L10 不知估计是否可信 🔴"]
    D -.-> L10
    L11["L11 多技能整合 恢复接回 🔴 ⭐"]
    D -.-> L11
    L16["足式单执行器故障后继续走 ✅ 🆕"]
    D -.-> L16
    L17["四足跌倒后起身 🟡"]
    D -.-> L17
    M8["M8 学习+模型基控制 ⭐"]
    E --> M8
    M13["M13 运动先验 模仿"]
    E --> M13
    M15["M15 基础模型 大模型 ⭐"]
    E --> M15
    M16["M16 轮足混合运动 ⭐"]
    E --> M16
    M17["M17 感知运动"]
    E --> M17
    NI["运动平台持续扰动 🆕"]
    E --> NI
    L12["L12 轮足研究少 🔴 ⭐"]
    E -.-> L12
    L7["L7 奖励 课程靠人工 🔴"]
    E -.-> L7
    L13["L13 黑箱 不可解释 🔴"]
    E -.-> L13
    L6["L6 评测不统一 无鲁棒性指标 🔴 ⭐"]
    XB -.-> L6
    classDef meth fill:#eef2ff,stroke:#6670aa,color:#222
    classDef open fill:#ffe1e1,stroke:#c62828,color:#222
    classDef part fill:#fff6cc,stroke:#b58900,color:#222
    classDef done fill:#dcf5dc,stroke:#2e7d32,color:#222
    classDef br fill:#f4f4f4,stroke:#555,color:#111,font-weight:bold
    class A br
    class B br
    class C br
    class D br
    class E br
    class XB br
    class M2 meth
    class SD meth
    class DS meth
    class SBI meth
    class DA meth
    class L1 part
    class L1a done
    class L14 open
    class M1 meth
    class M3 meth
    class CU meth
    class REG meth
    class L2 part
    class M4 meth
    class M5 meth
    class M6 meth
    class M7 meth
    class M14 meth
    class L3 open
    class L8 open
    class L8a done
    class L15 open
    class L4 open
    class M9 meth
    class M10 meth
    class M11 meth
    class M12 meth
    class L5 open
    class L9 open
    class L10 open
    class L11 open
    class L16 done
    class L17 part
    class M8 meth
    class M13 meth
    class M15 meth
    class M16 meth
    class M17 meth
    class NI meth
    class L12 open
    class L7 open
    class L13 open
    class L6 open
```

> 权重说明：Wu 等（Frontiers 2026）已正式发表但分量一般；Chang 等是知名组的预印本、主题偏窄。本轮只用来补证据，不推翻前面的判断。

| 新方法（🆕） | 已解决的局限（由谁） | 仍开放 | 作者点名的未来方向（⭐） |
|---|---|---|---|
| **M12 执行器故障容错**第一次在综述里出现（Wu 等 §5.2，篇幅约一栏，提到 DreamFLEX 等）；运动平台上的持续扰动（Chang 等） | 🆕 **✅ 足式单执行器故障后继续走**："当前系统能相当好地处理单点故障"（Wu 等） | **L15**："多个同时发生的故障或更细微的退化"仍是活跃研究；L11："今天的控制器大多是专用的：一个走、一个恢复、一个操作"；L9：反复摔倒的统计、电机温度、撞击后的退化"报告得不一致"；L8：复杂行为和变化环境下差距又变大；L5（Chang 等）：RL 缺形式化保证；L6（Chang 等）：测试运动由作者自定 | **从"已知单一故障下的平缓降级"走向"复合、不确定、部分故障下的生存"**；元 RL 学动力学先验；用真机数据流持续修正仿真或策略；按估计器置信度调整扰动集合（Chang 等，针对 MPC） |

**综述之间的分歧**：

| 问题 | 较早的说法 | 2026 的说法 | 怎么理解 |
|---|---|---|---|
| 跌倒恢复 | Tang 等（R6）：只在平地验证过 | Wu 等（R9）：跌倒恢复是覆盖最好的方向之一 | 时间差：2024–2025 出现了复杂地形起身的工作（见 R10 的 FR-Net） |
| 执行器故障 | Ha 等（R5）：全文 0 次 | Wu 等（R9）：单点故障已处理得相当好 | 不是矛盾而是时间差：2023–2026 足式容错论文大量出现，但 2024 年的权威综述没有收录 |

**轮足仍然只在表格里出现一两行**（L12 保持 🔴）。

---

## R10｜综述之后：用 2025–2026 一手论文核对

```mermaid
graph LR
    ROOT["学习型足式运动控制 适应 鲁棒 恢复"]
    A["A 让仿真更像真机"]
    ROOT --> A
    B["B 让策略不怕差距"]
    ROOT --> B
    C["C 让策略会适应"]
    ROOT --> C
    D["D 出事时兜底"]
    ROOT --> D
    E["E 结构 先验 平台"]
    ROOT --> E
    XB["X 横向问题"]
    ROOT --> XB
    M2["M2 系统辨识 执行器建模"]
    A --> M2
    SD["系统设计 低增益 观测选择"]
    A --> SD
    DS["可微仿真 ⭐"]
    A --> DS
    SBI["仿真参数后验推断 SBI ⭐"]
    A --> SBI
    DA["域适应 视觉特征对齐 ⭐"]
    A --> DA
    L1["L1 sim2real 差距 🟡"]
    A -.-> L1
    L1a["四足盲走零样本上真机 ✅"]
    A -.-> L1a
    L14["L14 仿真本身局限 接触 软地形 🔴"]
    A -.-> L14
    M1["M1 域随机化 ⭐"]
    B --> M1
    M3["M3 鲁棒 对抗 RL ⭐"]
    B --> M3
    CU["课程学习 逐步加扰动"]
    B --> CU
    REG["策略平滑正则"]
    B --> REG
    L2["L2 DR 保守 范围靠人定 🟡 ⭐"]
    B -.-> L2
    M4["M4 教师-学生 隐式适应"]
    C --> M4
    M5["M5 元学习 上下文适应 ⭐"]
    C --> M5
    M6["M6 显式参数估计"]
    C --> M6
    M7["M7 真机训练 持续学习 ⭐"]
    C --> M7
    M14["M14 世界模型 ⭐"]
    C --> M14
    L3["L3 OOD 外推差 🟡 ⭐"]
    C -.-> L3
    L8["L8 部署中持续适应 突变 漂移 🟡"]
    C -.-> L8
    L8a["训练范围内参数变化的在线适应 ✅"]
    C -.-> L8a
    L15["L15 多因素同时变化 复合故障 🔴 ⭐"]
    C -.-> L15
    L4["L4 样本贵 真机数据贵 🔴"]
    C -.-> L4
    M9["M9 安全 约束 复位 回退 ⭐"]
    D --> M9
    M10["M10 不确定性 OOD 检测 ⭐"]
    D --> M10
    M11["M11 跌倒 推扰恢复 ⭐"]
    D --> M11
    M12["M12 执行器故障容错 ⭐"]
    D --> M12
    L5["L5 无安全 稳定保证 🔴 ⭐"]
    D -.-> L5
    L9["L9 真机试错风险 复位 损耗 🔴 ⭐"]
    D -.-> L9
    L10["L10 不知估计是否可信 🟡"]
    D -.-> L10
    L11["L11 多技能整合 恢复接回 🟡 ⭐"]
    D -.-> L11
    L16["足式单执行器故障后继续走 ✅"]
    D -.-> L16
    L17["四足跌倒后起身 ✅"]
    D -.-> L17
    L10a["自信地估错 原因误判 🔴 🆕"]
    D -.-> L10a
    M11F["故障下恢复与容错统一 🔴 ⭐ 🆕"]
    D -.-> M11F
    M12W["轮足执行器故障容错 🔴 ⭐ 🆕"]
    D -.-> M12W
    M8["M8 学习+模型基控制 ⭐"]
    E --> M8
    M13["M13 运动先验 模仿"]
    E --> M13
    M15["M15 基础模型 大模型 ⭐"]
    E --> M15
    M16["M16 轮足混合运动 ⭐"]
    E --> M16
    M17["M17 感知运动"]
    E --> M17
    NI["运动平台持续扰动"]
    E --> NI
    L12["L12 轮足研究少 🟡 ⭐"]
    E -.-> L12
    L12a["轮足鲁棒性系统评测 🔴 🆕"]
    E -.-> L12a
    L7["L7 奖励 课程靠人工 🔴"]
    E -.-> L7
    L13["L13 黑箱 不可解释 🔴"]
    E -.-> L13
    L6["L6 评测不统一 无鲁棒性指标 🔴 ⭐"]
    XB -.-> L6
    classDef meth fill:#eef2ff,stroke:#6670aa,color:#222
    classDef open fill:#ffe1e1,stroke:#c62828,color:#222
    classDef part fill:#fff6cc,stroke:#b58900,color:#222
    classDef done fill:#dcf5dc,stroke:#2e7d32,color:#222
    classDef br fill:#f4f4f4,stroke:#555,color:#111,font-weight:bold
    class A br
    class B br
    class C br
    class D br
    class E br
    class XB br
    class M2 meth
    class SD meth
    class DS meth
    class SBI meth
    class DA meth
    class L1 part
    class L1a done
    class L14 open
    class M1 meth
    class M3 meth
    class CU meth
    class REG meth
    class L2 part
    class M4 meth
    class M5 meth
    class M6 meth
    class M7 meth
    class M14 meth
    class L3 part
    class L8 part
    class L8a done
    class L15 open
    class L4 open
    class M9 meth
    class M10 meth
    class M11 meth
    class M12 meth
    class L5 open
    class L9 open
    class L10 part
    class L11 part
    class L16 done
    class L17 done
    class L10a open
    class M11F open
    class M12W open
    class M8 meth
    class M13 meth
    class M15 meth
    class M16 meth
    class M17 meth
    class NI meth
    class L12 part
    class L12a open
    class L7 open
    class L13 open
    class L6 open
```

**做法**：综述落后 1–2 年。这一轮对 10 个仍为 🔴/⭐ 的节点逐一检索 2025–2026 年的顶会顶刊和重要预印本（详见 [核查记录](_post_survey_primary_papers.CN.md)；大部分条目核到 arXiv 记录，"做了什么"多来自摘要）。

| 节点 | 上一轮 | 这一轮 | 依据（代表论文，状态） |
|---|---|---|---|
| L1 sim2real 差距 | 🟡 | 🟡 | 腿部电机离线辨识已成熟：[PACE](https://arxiv.org/abs/2509.06342)（IJRR 2026，arXiv 自述）、[ASAP](https://arxiv.org/abs/2502.01143)（RSS 2025）。电机随温度老化漂移、接触、**轮电机**（2025–26 会议轮足 × sim2real 0 篇）仍开放 |
| L3 OOD 外推 | 🔴 | 🟡 | [GRAM](https://arxiv.org/abs/2412.04323)（RA-L 2026）在 OOD 时退回鲁棒；[PROOF](https://arxiv.org/abs/2611.18305)（CoRL 2026，arXiv comment）做视觉 OOD 退回 |
| L10 不知估计是否可信 | 🔴 | 🟡 | 同上。GRAM 的不确定性是单一标量、整体退回；本体动力学层面按来源分开判断未见 |
| 🆕 自信地估错、原因误判 | — | 🔴 | **综述均未提**。检索未见学习型运动工作测过"非故障变化被误读成故障"且不确定性不升高的情况（证据缺失型，置信度中等） |
| L8 部署中持续适应 | 🔴 | 🟡 | [LocoFormer](https://arxiv.org/abs/2509.23745)（CoRL 2025）长上下文适应；[SimDist](https://arxiv.org/abs/2603.15759)（RSS 2026）。运行中突变的评测、真机微调的安全仍弱。**拥挤** |
| L15 多因素同时变化 | 🔴⭐ | 🔴 | [DMCM](https://arxiv.org/abs/2509.01297)（CoRL 2025）、[REA](https://arxiv.org/abs/2608.01506)（预印本）按因素分开表示，但没测组合与误判；一篇 2026 负结果显示按因素监督得不到可分离的表示。需警惕：[2611.30784](https://arxiv.org/abs/2611.30784)（2026-11 预印本，负载与摩擦分别测试，摘要未见组合）、MULE（ICRA 2026，只见标题） |
| L5 安全保证 | 🔴 | 🔴 | 形式化认证仍开放；工程安全滤波器增多：[CBF-RL](https://arxiv.org/abs/2510.14959)（ICRA 2026，人形）；四足带稳定性证书的只见 [ContractionPPO](https://arxiv.org/abs/2603.19632)（RA-L，检索记录） |
| L11 多技能整合、恢复接回 | 🔴 | 🟡 | 人形已有一体化策略（[UniReLo](https://arxiv.org/abs/2606.08922)，预印本）；轮足 [MUJICA](https://arxiv.org/abs/2605.13058)（ICRA 2026，仓库记录）靠技能选择器集成；四足一体化只见仿真 |
| 四足跌倒后起身 | 🟡 | ✅ | [FR-Net](https://arxiv.org/abs/2509.11504)（RA-L 2025）在复杂地形起身 |
| 🆕 故障下恢复与容错统一 | — | 🔴⭐ | 综述未提；Gravina 等（[2608.07328](https://arxiv.org/abs/2608.07328)，IROS 2026 录用）结论把"统一的容错运动与跌倒恢复策略"列为未来工作 |
| M12 足式执行器故障容错 | ⭐ | 足式大部分解决 | FT-Net（RA-L 2023）、RJM（ICRA 2024）、[DreamFLEX](https://arxiv.org/abs/2502.05817)（ICRA 2025）、[Gravina 等](https://arxiv.org/abs/2608.07328)（IROS 2026）、TOLEBI（ICRA 2026，双足）、FT-WBC（CoRL 2026）；另有 CoRL 2026 "Damage-Aware Quadruped Locomotion"（**只见标题，未核**）。中等拥挤且在升温 |
| 🆕 轮足执行器故障容错 | — | 🔴⭐ | 截至 2026-12-05 未见正式发表的学习型工作（置信度约 75%）；同一篇 Gravina 等把"轮足混合系统的容错"列为未来工作 |
| L12 轮足研究少 | 🔴⭐ | 🟡 | 基本走-驶运动已有 [Lee 等](https://arxiv.org/abs/2405.01792)（Sci. Robot. 2024）、[FLORES](https://arxiv.org/abs/2507.22345)、[AWARE](https://arxiv.org/abs/2604.23761)、[RAIWAY](https://arxiv.org/abs/2610.33172)（均 RA-L 2026） |
| 🆕 轮足鲁棒性系统评测 | — | 🔴 | 负载、推扰、打滑、故障的系统评测几乎没有（仓库 venue 统计：2025–26 会议中轮足 × sim2real / 安全 / 学习型状态估计均 0 篇） |
| L6 评测不统一 | 🔴⭐ | 🔴 | 最接近的是 [RoboGauge](https://arxiv.org/abs/2602.00678)（RSS 2026），但它关注 sim-to-real 可预测性，不是扰动 / OOD 套件 |
| 跨形态大策略（M15） | ⭐ | 部分 | [Embodiment Scaling Laws](https://arxiv.org/abs/2505.05753)（CoRL 2025）、LocoFormer；鲁棒性多停在摘要里的说法，轮足占比小。**资源门槛高** |

**本轮的更正**：仓库旧文档把 PROOF 记为预印本，实际为 CoRL 2026 录用（arXiv comment）；arXiv 2611.27061 与 IJRR 的 PACE（2509.06342）重名，引用时注意区分。

---

## R9c｜2026｜Frey 等：顶级组的 2026 足式综述（2026-12-06 补入）

**为什么放在 R10 之后**：这一轮是第二次检索才找到的（第一次检索时第 9 轮写了"2026 年没有找到顶级组写的足式综述"）。按"不改已写各轮"的约定，把它作为补入轮追加在这里；按时间它属于 R9 与 R10 之间（2026-07 正式发表），树的数据里也按这个位置排序。

- 综述：Frey, Mattamala, Park, Mittal, Martius, Osborne, Sparrow, Hutter，"Advances, challenges, and opportunities for legged robots"，*Science Robotics* 11(116):eaee0787，2026-07-29（Crossref 与 arXiv journal-ref 已核）。读的是 arXiv 2607.28952 作者版。卡片：[2026_frey_legged_scirob](cards/2026_frey_legged_scirob.CN.md)。
- 分量：**高**。ETH RSL（Hutter）为核心作者组，*Science Robotics* 综述。比第 9 轮的两篇（Frontiers 2026、非惯性环境预印本）分量明显更高。
- 覆盖：宽口径（硬件、运动控制、自主、数据与仿真、应用、伦理、政策），不是专讲适应 / 鲁棒 / 故障的综述。

```mermaid
graph LR
    ROOT["学习型足式运动控制 适应 鲁棒 恢复"]
    A["A 让仿真更像真机"]
    ROOT --> A
    B["B 让策略不怕差距"]
    ROOT --> B
    C["C 让策略会适应"]
    ROOT --> C
    D["D 出事时兜底"]
    ROOT --> D
    E["E 结构 先验 平台"]
    ROOT --> E
    XB["X 横向问题"]
    ROOT --> XB
    M2["M2 系统辨识 执行器建模"]
    A --> M2
    SD["系统设计 低增益 观测选择"]
    A --> SD
    DS["可微仿真 ⭐"]
    A --> DS
    SBI["仿真参数后验推断 SBI ⭐"]
    A --> SBI
    DA["域适应 视觉特征对齐 ⭐"]
    A --> DA
    L1["L1 sim2real 差距 🟡 ⭐"]
    A -.-> L1
    L1a["四足盲走零样本上真机 ✅"]
    A -.-> L1a
    L14["L14 仿真本身局限 接触 软地形 🔴 ⭐"]
    A -.-> L14
    M1["M1 域随机化 ⭐"]
    B --> M1
    M3["M3 鲁棒 对抗 RL ⭐"]
    B --> M3
    CU["课程学习 逐步加扰动"]
    B --> CU
    REG["策略平滑正则"]
    B --> REG
    L2["L2 DR 保守 范围靠人定 🟡 ⭐"]
    B -.-> L2
    M4["M4 教师-学生 隐式适应"]
    C --> M4
    M5["M5 元学习 上下文适应 ⭐"]
    C --> M5
    M6["M6 显式参数估计"]
    C --> M6
    M7["M7 真机训练 持续学习 ⭐"]
    C --> M7
    M14["M14 世界模型 ⭐"]
    C --> M14
    L3["L3 OOD 外推差 🔴 ⭐"]
    C -.-> L3
    L8["L8 部署中持续适应 突变 漂移 🔴"]
    C -.-> L8
    L8a["训练范围内参数变化的在线适应 ✅"]
    C -.-> L8a
    L15["L15 多因素同时变化 复合故障 🔴 ⭐"]
    C -.-> L15
    L4["L4 样本贵 真机数据贵 🔴"]
    C -.-> L4
    M9["M9 安全 约束 复位 回退 ⭐"]
    D --> M9
    M10["M10 不确定性 OOD 检测 ⭐"]
    D --> M10
    M11["M11 跌倒 推扰恢复 ⭐"]
    D --> M11
    M12["M12 执行器故障容错 ⭐"]
    D --> M12
    L5["L5 无安全 稳定保证 🔴 ⭐"]
    D -.-> L5
    L9["L9 真机试错风险 复位 损耗 🔴 ⭐"]
    D -.-> L9
    L10["L10 不知估计是否可信 🔴"]
    D -.-> L10
    L11["L11 多技能整合 恢复接回 🔴 ⭐"]
    D -.-> L11
    L16["足式单执行器故障后继续走 ✅"]
    D -.-> L16
    L17["四足跌倒后起身 🟡"]
    D -.-> L17
    M8["M8 学习+模型基控制 ⭐"]
    E --> M8
    M13["M13 运动先验 模仿"]
    E --> M13
    M15["M15 基础模型 大模型 ⭐"]
    E --> M15
    M16["M16 轮足混合运动 ⭐"]
    E --> M16
    M17["M17 感知运动"]
    E --> M17
    NI["运动平台持续扰动"]
    E --> NI
    L12["L12 轮足研究少 🔴 ⭐"]
    E -.-> L12
    L7["L7 奖励 课程靠人工 🔴"]
    E -.-> L7
    L13["L13 黑箱 不可解释 🔴"]
    E -.-> L13
    L6["L6 评测不统一 无鲁棒性指标 🔴 ⭐"]
    XB -.-> L6
    classDef meth fill:#eef2ff,stroke:#6670aa,color:#222
    classDef open fill:#ffe1e1,stroke:#c62828,color:#222
    classDef part fill:#fff6cc,stroke:#b58900,color:#222
    classDef done fill:#dcf5dc,stroke:#2e7d32,color:#222
    classDef br fill:#f4f4f4,stroke:#555,color:#111,font-weight:bold
    class A br
    class B br
    class C br
    class D br
    class E br
    class XB br
    class M2 meth
    class SD meth
    class DS meth
    class SBI meth
    class DA meth
    class L1 part
    class L1a done
    class L14 open
    class M1 meth
    class M3 meth
    class CU meth
    class REG meth
    class L2 part
    class M4 meth
    class M5 meth
    class M6 meth
    class M7 meth
    class M14 meth
    class L3 open
    class L8 open
    class L8a done
    class L15 open
    class L4 open
    class M9 meth
    class M10 meth
    class M11 meth
    class M12 meth
    class L5 open
    class L9 open
    class L10 open
    class L11 open
    class L16 done
    class L17 part
    class M8 meth
    class M13 meth
    class M15 meth
    class M16 meth
    class M17 meth
    class NI meth
    class L12 open
    class L7 open
    class L13 open
    class L6 open
```

### 与 2024 IJRR 的 Ha 等（R5）相比，变了什么

| 方面 | Ha 等 2024（R5） | Frey 等 2026（R9c） | 对树的影响 |
|---|---|---|---|
| sim-to-real 的主干做法 | 执行器建模 + 域随机化 + 教师-学生，分节详细讲 | 一段话总结为同样三件事（"key enablers"），并点明域随机化给出的是"平均解"、牺牲最优性 | A、B、C 枝的主干没有新方法；L2 多了一条"平均解"的原文支持，状态不变（🟡） |
| 安全（L5、M9） | §8.4：安全滤波器用于足式"limited" | "verifying and certifying the safety of control policies for legged robots remains an open problem"；方向写"hybrid systems"和"statistical safety guarantees" | L5 仍 🔴，**又一篇顶级综述点名**（⭐）；"统计意义的安全保证"是新的提法 |
| 仿真覆盖（L14、L1） | §5.2：软地形、复杂形状难仿真 | 加了"脚被植被缠住、软地形、杂乱语义环境"；方向：神经增强物理引擎覆盖"long-tail failure modes"，以及"rethinking the sim-to-real paradigm" | L14、L1 增加 ⭐；状态不变 |
| 评测（L6） | 无专门讨论 | "lack of standardized, shared benchmarks and practices"；多数 sim-to-real 研究用定制硬件 | L6 第 8 篇综述点名，仍 🔴 |
| 新方向 | 大模型、轮足、可微仿真 | "dexterous semantic locomotion"（语义理解 + 灵巧落脚）、VLA 与导航基础模型、数据金字塔 / 数据飞轮 | 属于 M15、M17，与本课题（D 枝）无关 |
| 轮足（M16、L12） | §8.5 专节，称"very young"、"needs more research" | **正文未讨论**，只在导航引用串里出现一篇轮足论文 | 轮足在最新顶级综述里反而消失；L12 状态不变（🟡，依据是一手论文） |
| 故障、恢复、不确定性（D 枝） | 执行器故障 0 次；跌倒恢复简述 | 执行器故障 / 损伤 0 次；跌倒恢复一句（只引人形起身）；不确定性 / OOD 0 次 | **D 枝在 2026 年的顶级足式综述里仍然沉默**。这是本轮最重要的信息：把 D 枝的红框当作研究空白，现在有了 2026 年顶级综述"未覆盖"的佐证；但同时意味着审稿人不会从综述里看到这些问题的重要性，引言需要自己论证 |

**本轮结论**：没有新节点，没有颜色变化；新增 ⭐ 在 L1、L14、L5、M9、M14、M15。它纠正了第 9 轮"2026 年没有顶级组足式综述"的说法，但**不改变**"D 枝几乎只由一手论文支撑"的判断。

---

## R12｜全文补读｜学生下载的 22 个 PDF（2026-12-06 补入）

**这一轮是什么**：不是新的年份，而是一次"补全文"的旁支轮。学生用学校账号下载了 TODO 清单里的 22 个文件；阅读代理逐篇按全文写卡，主编者对每张卡至少抽查 3 条引文的页码（核对记录见 [`00_method_and_log.CN.md`](00_method_and_log.CN.md) 第 53 条起）。汇总见 [`06_fulltext_update_2026-12-06.CN.md`](06_fulltext_update_2026-12-06.CN.md)。

读了什么（按对树的作用分组）：

| 组 | 文献（卡片） | 对树的作用 |
|---|---|---|
| 轮足综述 | Bjelonic 等 2022 CLAWAR（[2022_bjelonic_wheeledlegged](cards/2022_bjelonic_wheeledlegged.CN.md)） | 按年份属于 R3 与 R4 之间；它补的是 M16 / L12 |
| 2026 足式与人形综述 | Gu 等 2026 Sci. Robot.（[卡](cards/2026_gu_humanoid_scirob.CN.md)）、Kurniawan 等 2026 RAM（[卡](cards/2026_kurniawan_perceptive.CN.md)）、Cao 等 2026 RAM（[卡](cards/2026_cao_humanoid_unstructured.CN.md)）、Frey 等 2026 正式版（[卡，已升级](cards/2026_frey_legged_scirob.CN.md)） | 检查 2026 年的主链综述是否开始讨论 D 枝 |
| 一手论文（最近的前人工作） | FT-WBC（[卡](cards/P_2026_ftwbc.CN.md)）、MoE-RL（[卡](cards/P_2026_moe_ftloco.CN.md)）、SG-CPG（[卡](cards/P_2026_sgcpg.CN.md)）、Yang 2002 四足锁死关节步态（[卡](cards/P_2002_yang_ftgaits.CN.md)） | 核对 M12W、T4、T6、T17、T18、T5 |
| 邻近领域经典与 2026 综述 | Blanke 教材、Johansen & Fossen 2013、Zhang & Jiang 2003（会议版）、Yu & Jiang 2015、Noun 2026 RL 容错、Pillai 2026（预印本）、Khalastchi 2018、French 2026、Liu 2026 轮毂电机、Wang 2026 轮力感知、Aner 2026 UAV、Manchester 2026、Robey 2026 | 更新 NB 枝与 [05](05_neighbor_fields.CN.md) |

**作者是谁要更正一处**：Gu 等 2026 *Science Robotics* 的第一作者是 Yan Gu（Purdue），**不是** R7 那篇 T-Mech 综述的 Zhaoyuan Gu；两篇只共享作者 Guanya Shi，2026 版把 2025 版当作别人的工作引用（卡片 p.1）。所以它不是"同一组人的更新版"，而是另一个组的独立综述。

下图是 R12 之后的完整树（含 NB 枝；节点上的 🆕 指本轮新出现的 L19）。

```mermaid
graph LR
    ROOT["学习型足式运动控制 适应 鲁棒 恢复"]
    A["A 让仿真更像真机"]
    ROOT --> A
    B["B 让策略不怕差距"]
    ROOT --> B
    C["C 让策略会适应"]
    ROOT --> C
    D["D 出事时兜底"]
    ROOT --> D
    E["E 结构 先验 平台"]
    ROOT --> E
    XB["X 横向问题"]
    ROOT --> XB
    NB["NB 邻近领域可借鉴"]
    ROOT --> NB
    M2["M2 系统辨识 执行器建模"]
    A --> M2
    SD["系统设计 低增益 观测选择"]
    A --> SD
    DS["可微仿真 ⭐"]
    A --> DS
    SBI["仿真参数后验推断 SBI ⭐"]
    A --> SBI
    DA["域适应 视觉特征对齐 ⭐"]
    A --> DA
    L1["L1 sim2real 差距 🟡 ⭐"]
    A -.-> L1
    L1a["四足盲走零样本上真机 ✅"]
    A -.-> L1a
    L14["L14 仿真本身局限 接触 软地形 🔴 ⭐"]
    A -.-> L14
    M1["M1 域随机化 ⭐"]
    B --> M1
    M3["M3 鲁棒 对抗 RL ⭐"]
    B --> M3
    CU["课程学习 逐步加扰动"]
    B --> CU
    REG["策略平滑正则"]
    B --> REG
    L2["L2 DR 保守 范围靠人定 🟡 ⭐"]
    B -.-> L2
    M4["M4 教师-学生 隐式适应"]
    C --> M4
    M5["M5 元学习 上下文适应 ⭐"]
    C --> M5
    M6["M6 显式参数估计"]
    C --> M6
    M7["M7 真机训练 持续学习 ⭐"]
    C --> M7
    M14["M14 世界模型 ⭐"]
    C --> M14
    L3["L3 OOD 外推差 🟡 ⭐"]
    C -.-> L3
    L8["L8 部署中持续适应 突变 漂移 🟡"]
    C -.-> L8
    L8a["训练范围内参数变化的在线适应 ✅"]
    C -.-> L8a
    L15["L15 多因素同时变化 复合故障 🔴 ⭐"]
    C -.-> L15
    L4["L4 样本贵 真机数据贵 🔴"]
    C -.-> L4
    M9["M9 安全 约束 复位 回退 ⭐"]
    D --> M9
    M10["M10 不确定性 OOD 检测 ⭐"]
    D --> M10
    M11["M11 跌倒 推扰恢复 ⭐"]
    D --> M11
    M12["M12 执行器故障容错 ⭐"]
    D --> M12
    L5["L5 无安全 稳定保证 🔴 ⭐"]
    D -.-> L5
    L9["L9 真机试错风险 复位 损耗 🔴 ⭐"]
    D -.-> L9
    L10["L10 不知估计是否可信 🟡"]
    D -.-> L10
    L11["L11 多技能整合 恢复接回 🟡 ⭐"]
    D -.-> L11
    L16["足式单执行器故障后继续走 ✅"]
    D -.-> L16
    L17["四足跌倒后起身 ✅"]
    D -.-> L17
    L10a["自信地估错 原因误判 🔴"]
    D -.-> L10a
    M11F["故障下恢复与容错统一 🔴 ⭐"]
    D -.-> M11F
    M12W["轮足执行器故障容错 🔴 ⭐"]
    D -.-> M12W
    L19["感知失效 本体感知回退 🟡 ⭐ 🆕"]
    D -.-> L19
    M8["M8 学习+模型基控制 ⭐"]
    E --> M8
    M13["M13 运动先验 模仿"]
    E --> M13
    M15["M15 基础模型 大模型 ⭐"]
    E --> M15
    M16["M16 轮足混合运动 ⭐"]
    E --> M16
    M17["M17 感知运动"]
    E --> M17
    NI["运动平台持续扰动"]
    E --> NI
    L12["L12 轮足研究少 🟡 ⭐"]
    E -.-> L12
    L12a["轮足鲁棒性系统评测 🔴"]
    E -.-> L12a
    L7["L7 奖励 课程靠人工 🔴"]
    E -.-> L7
    L13["L13 黑箱 不可解释 🔴"]
    E -.-> L13
    L6["L6 评测不统一 无鲁棒性指标 🔴 ⭐"]
    XB -.-> L6
    N1F["N1 容错控制 被动 主动 FDI"]
    NB --> N1F
    N2A["N2 控制分配 过驱动系统"]
    NB --> N2A
    N3R["N3 冗余与损伤恢复 试错 行为库"]
    NB --> N3R
    N4S["N4 安全 RL 安全滤波 Simplex"]
    NB --> N4S
    N5U["N5 不确定性 系统级 OOD"]
    NB --> N5U
    NT5["可达力集 事先判断哪些故障可补偿 🔴 ⭐"]
    NB -.-> NT5
    NT7["异类执行器互替 轮顶腿 功能冗余 🔴"]
    NB -.-> NT7
    NT3["分配层分离 故障只改分配层 🔴"]
    NB -.-> NT3
    NT17["对误诊和检测延迟鲁棒 被动转主动 🔴 ⭐"]
    NB -.-> NT17
    NT10["可诊断性 电机失效与低摩擦能否区分 🔴 ⭐"]
    NB -.-> NT10
    NT9["主动诊断 探测动作 🔴 ⭐"]
    NB -.-> NT9
    NT6["故障后降级 命令按剩余能力收缩 🟡"]
    NB -.-> NT6
    NT4["执行器效率连续估计 🟡"]
    NB -.-> NT4
    NT18["统一容错评测 降级曲线 功能范围 🟡 ⭐"]
    NB -.-> NT18
    NT15["看闭环后果的 OOD 监控 🟡 ⭐"]
    NB -.-> NT15
    NT16["认知与偶然不确定性分离 🔴"]
    NB -.-> NT16
    NT8["多模型概率加权切换 MMAE 🟡"]
    NB -.-> NT8
    NT11["行为库试错 QD IT&E 🟡"]
    NB -.-> NT11
    NT13["Simplex 备份控制器 ✅"]
    NB -.-> NT13
    NT14["CBF HJ 安全滤波 ✅"]
    NB -.-> NT14
    classDef meth fill:#eef2ff,stroke:#6670aa,color:#222
    classDef open fill:#ffe1e1,stroke:#c62828,color:#222
    classDef part fill:#fff6cc,stroke:#b58900,color:#222
    classDef done fill:#dcf5dc,stroke:#2e7d32,color:#222
    classDef br fill:#f4f4f4,stroke:#555,color:#111,font-weight:bold
    class A br
    class B br
    class C br
    class D br
    class E br
    class XB br
    class NB br
    class M2 meth
    class SD meth
    class DS meth
    class SBI meth
    class DA meth
    class L1 part
    class L1a done
    class L14 open
    class M1 meth
    class M3 meth
    class CU meth
    class REG meth
    class L2 part
    class M4 meth
    class M5 meth
    class M6 meth
    class M7 meth
    class M14 meth
    class L3 part
    class L8 part
    class L8a done
    class L15 open
    class L4 open
    class M9 meth
    class M10 meth
    class M11 meth
    class M12 meth
    class L5 open
    class L9 open
    class L10 part
    class L11 part
    class L16 done
    class L17 done
    class L10a open
    class M11F open
    class M12W open
    class L19 part
    class M8 meth
    class M13 meth
    class M15 meth
    class M16 meth
    class M17 meth
    class NI meth
    class L12 part
    class L12a open
    class L7 open
    class L13 open
    class L6 open
    class N1F meth
    class N2A meth
    class N3R meth
    class N4S meth
    class N5U meth
    class NT5 open
    class NT7 open
    class NT3 open
    class NT17 open
    class NT10 open
    class NT9 open
    class NT6 part
    class NT4 part
    class NT18 part
    class NT15 part
    class NT16 open
    class NT8 part
    class NT11 part
    class NT13 done
    class NT14 done
```

### 本轮新增了哪些节点

| 节点 | 状态 | 依据 | 说明 |
|---|---|---|---|
| L19 感知失效、本体感知回退 | 🟡⭐ | "Similarly, there is a scarcity of research addressing perception failures and adverse visual conditions."（Kurniawan 2026，p.14）；Miki 等 2022 已有感知失效容忍策略（同卡 p.4） | 属于"出事时兜底"的传感器侧，与执行器故障课题关系远，只为树的完整性加上 |

### 哪些局限被解决、哪些仍开放（逐条给依据）

**没有任何节点改变颜色。** 逐条理由：

| 节点 | 本轮之前 | 本轮之后 | 依据（全文、页码） |
|---|---|---|---|
| M12W 轮足执行器故障容错 | 🔴 | 🔴（证据加强） | FT-WBC、SG-CPG 全文 "wheel" 0 次，MoE 只在引言里与"wheeled systems"对比一句（p.1）；三篇都是普通 Go2，补偿来自腿间重分配，不是异类执行器冗余。Bjelonic 2022 轮足综述：故障、冗余、分配 0 次。Noun 2026 RL 容错综述、Pillai 2026 机器人维护综述：轮足 0 次 |
| L15 复合故障 | 🔴 | 🔴⭐ | FT-WBC 局限段原文："First, it currently targets single-actuator failures and does not yet address concurrent multi-joint failures, where the possible fault combinations become high-dimensional."（p.8）；MoE 只有"两条后腿同时失效"一种组合（p.5）；SG-CPG 只测单关节（p.2–3） |
| L10a 自信地估错 / NT17 误诊与延迟 | 🔴 / 🔴 | 🔴 / 🔴⭐ | FT-WBC：只报"约 0.05 s 锁定故障关节"（p.5），无准确率、误报率、误诊注入；MoE：诊断网络 one-hot 硬选专家（p.3），无误诊测试；SG-CPG：严重度由真值或手工给定（p.3），只有一次实机偶然观察（估计 0.363 / 0.385 对真值 0.85，策略仍能走，p.6）。邻近领域 2026：Aner "a controller that assumes exact fault information may overstate deployability unless it includes delay, false alarms, missed detections, or bounded estimation error"（p.18）；Liu 把"置信度不足就切回被动容错"列为未来方向（p.39） |
| NT10 可诊断性 | 🔴 | 🔴⭐ | SG-CPG 只有一句可观测性陈述（力矩上限型故障在需求低于上限时"proprioception cannot see"，p.4），没有"故障 vs 低摩擦"的区分分析；Blanke 教材把诊断歧义界定为系统性质（PDF 34）；Liu 2026 §6.4 把"区分环境扰动与真故障"列为未来方向（p.39） |
| NT4 执行器效率连续估计 | 🟡 | 🟡 | SG-CPG 的严重度不是在线估计（p.3）；但 Pillai 2026 转述 Liu 等 RA-L 2025 已用连续"力矩保留率"在线估计 + 自适应补偿（A1 四足，非 RL；原文未读）。部分迁移的判断不变，理由换了 |
| NT6 降级 | 🟡 | 🟡 | FT-WBC 只改机身俯仰 / 横滚指令（±0.3 / ±0.2 rad，p.5），速度指令固定；MoE 只改训练奖励（表 I）；SG-CPG 不改指令 |
| NT18 / L6 评测 | 🟡 / 🔴 | 🟡 / 🔴⭐ | FT-WBC 只有两档严重度、无种子数（表 2，p.6）；MoE 只报累计奖励；SG-CPG 每臂 1 个训练种子（p.5）。Gu 2026："Standardized tests for recovery, fall rate, and impact severity ... are needed"（p.12）；Cao 2026（p.11）、Frey 正式版（p.8）同样点名 |
| NT5 可达力集 | 🔴 | 🔴 | Yang 2002 全文：只有静步态的运动学判据（Theorem 1，p.511），检测假定已完成，属于模型基 (b) 栏 |
| NT3 分配层分离 | 🔴 | 🔴 | Johansen & Fossen 2013 早把足式写成"效率矩阵随接触周期变化"的分配问题（§4.4，p.13），并指出高层控制与分配不总能独立设计（p.2）：加强了"没被搬过来有原因"的判断 |
| M16 / L12 轮足 | ● / 🟡 | ●⭐ / 🟡⭐ | Bjelonic 2022："There is a research gap for wheeled-legged robots."（p.89）；方向："The most promising future directions are in navigation planning ..."（p.90） |
| M11 跌倒恢复 | ● | ●⭐ | Gu 2026："Falling remains the main barrier to humanoid deployment."（p.12），针对人形 |

### 以前哪些说法是错的（本轮更正）

1. **TODO #13**："一个 PDF 含两篇"不对：文件只有 Yu & Jiang 2015（12 页），Jiang & Yu 2012 仍缺。
2. **TODO #2**：下载的是 2003 年 IFAC SAFEPROCESS 会议版，不是 2008 年期刊版。
3. **TODO #7**：所谓 Bjelonic 综述文件其实是整本 CLAWAR 2022 论文集（633 页），综述在 PDF 第 109–116 页（正文）。
4. **迁移表 T4**："已发表的只有二值版本"只对学习型 RL 策略成立；模型基 / 混合足式已有连续力矩保留率估计（Liu 等 RA-L 2025，来自 Pillai 2026 的转述，原文未读）。SG-CPG 的严重度不是估计的，是给定的。
5. **迁移表 T18**："FT-WBC 按严重度扫描"不准确：只有 k=0.1、k=0.0 两档（加表 1 的 k=0.25）。
6. **仓库记录**"MoE 发布的 Go2 权重用真值故障标签"：论文正文核不到；论文只说诊断网络用仿真真值标签监督，评测时用哪个信号选专家没写明。
7. **R9c 对 Frey 的描述**"不确定性 / OOD 0 次"：正式版 "uncertain*" 实际有 3 次（p.4 两次、p.8 一次），都不是策略自身的不确定性估计；"wheel*" 有 3 次（旧卡漏了 p.10 一次）。结论（D 枝沉默）不变。
8. **05 第 6 节**"三篇锚点文献没有拿到全文"：Johansen & Fossen 2013、Blanke 教材已拿到并读完；Zhang & Jiang 只拿到 2003 会议版。
9. **"Pillai 2026 是唯一含足式的容错综述"**：Noun 2026 RL 容错综述也收了两篇四足 RL 容错（Okamoto & Kawamoto 2020；Chen 等 2023 电机锁死，p.7、p.10），Johansen 2013 §4.4 也有一段足式行走。

**本轮结论**：新增 1 个节点（L19，与课题关系远），没有颜色变化；⭐ 新增在 L15、L6、L12、M16、M11、L19、NT17、NT10。**D 枝"轮足执行器故障容错"和"误诊代价"两处空白在全文层面得到确认**：三篇最近的一手论文都走"检测 → 条件策略"路线，但都没测诊断出错时会怎样，也都不涉及轮子。

---

## R13｜补薄处｜五类综述 + 两条新线索的一手论文（2026-12-07 补入）

**这一轮是什么**：旁支轮，不是新的年份。前 12 轮的树对"故障"一枝看得细，对候选 gap #1（门控）、#3（组合扰动）、#5（整体变弱）以及学生新报的两条手测线索（边走边转笨拙、零指令站姿漂移）背后的分枝看得薄。本轮补 2023–2026 年的综述 / 基准各 1–2 篇，再把"解法地图"代理读到的一手论文挂上树。主编者用脚本把每张卡的英文引文对照 pdftotext 文本核过，并抽查页码（记录见 [00](00_method_and_log.CN.md) 第 59 条起）。汇总与排序见 [`../novelty/gap_solution_map_2026-12-07.CN.md`](../novelty/gap_solution_map_2026-12-07.CN.md)。

| 薄处 | 卡片（读法） | 对树的作用 |
|---|---|---|
| 仿真到真机：DR 对在线适应 / 辨识 | [Lee 等 2024 Annu. Rev. CRAS](cards/2024_lee_sim2real_adapt_sysid.CN.md)（已读全文）；[Bao 等 2025](cards/2025_bao_sim2real_adapt.CN.md)（预印本，已读全文） | Lee："静止姿态的数据天然缺惯性信息"（p.7）→ 新节点 **L21**；Bao："持续适应的策略本质上非平稳、难验证"（p.8）→ L10b；两篇都给 L2 加了"DR 范围靠人、会保守"的新原文 |
| 运行时保证 / Simplex | [Hobbs 等 2023 IEEE CSM](cards/N4_2023_hobbs_rta.CN.md)（已读全文）；[Zheng 等 2026](cards/N4_2026_zhengx_rta.CN.md)（预印本议程，已读全文） | NT13 / NT15 加 ⭐：监视器只看安全、不看性能；阈值只是经验校准，分布偏移会使之失效（Zheng p.25） |
| RL 的 OOD / 不确定性 | [Hodge 等 2025](cards/N5_2025_hodge_oodsafety.CN.md)（预印本综述）；[Nasvytis 等 AAMAS 2024](cards/N5_2024_nasvytis_oodrl.CN.md)（已读全文） | 区分"观测层"与"动力学（语义）层"偏移；一步检测器抓不到时间相关的异常 → 新节点 **L10c** |
| 元 RL / 上下文 RL | [Kirk 等 JAIR 2023](cards/2023_kirk_zsg.CN.md)（零样本泛化综述）；[Run & Ding 2026](cards/2026_run_icrl.CN.md)（非平稳上下文 RL 综述，预印本） | Kirk 给 L3 加原文；Run："过期历史 → 推断错误隐动力学并自信规划"（p.27），"可信度门 / 价值融合权重"（p.21）→ 新节点 **L10b** |
| 鲁棒 RL 基准（组合扰动） | [Gu 等 Robust Gymnasium，ICLR 2025](cards/2025_gu_robustgymnasium.CN.md)；[Schott 等鲁棒 DRL 综述](cards/2024_schott_robustdrl.CN.md)（预印本） | L15 加 ⭐："only a few works consider ... more than one disruptors"（p.19）；单模态对抗训练的策略对混合扰动仍脆弱（Schott p.57）。状态不变 🔴 |
| 轮足综述（2026） | [Petri & Lacey 2026 Front. Robot. AI](cards/2026_petri_wheellegged.CN.md)（已读全文；**只综述被动轮**，Go2-W 是主动轮） | M16 加原文（主动轮是主流、学习型控制在被动轮里刚起步，p.1、p.10）；L12a 加 ⭐："robustness to disturbances ... rarely quantified in a standardized manner"（p.10），呼吁统一基准（p.10–11）。2024–2026 的**主动轮足**开放获取综述检索未见（arXiv API、Crossref；OpenAlex / Semantic Scholar 429） |
| 学生线索：边走边转 | 一手论文：Go2-W 赛车 2606.26313（全文）；Margolis 2205.02824、2601.10723、2606.21387（相关章节） | 新节点 **L12b**（🔴）：没有论文在轮足上比较"前进 + 转弯组合 vs 单轴"跟踪 |
| 学生线索：站着姿态逐渐扭曲 | 一手论文：2404.19173（全文）、2401.16889（相关章节）、robot_lab 源码、IASA 2201.13331（全文） | 新节点 **L12c**（🟡）：腿的站立靠奖励 + 静止指令采样已是常规；轮子零指令蠕动、隐变量在静止时的行为没有带数字的研究 |

**新节点与颜色**：L10b 🟡（按价值 / 回报 / 共形分位数切换已有；"同一策略的自适应隐变量对自身鲁棒点、秒级、信号不靠隐变量方差"未见）；L10c 🟡；L21 🔴；L12b 🔴；L12c 🟡。**已有节点颜色都不变**。新增 ⭐：L10b、L10c、L15、L2、L3、L8、NT13、NT15、L12a。

**本轮结论（判断）**：
1. "何时信任适应"在 2026 年的综述里第一次成为显式问题（Run & Ding）。这让候选 #1 有了文献位置，但也说明"按后果切换"不是空白，空位窄。
2. 组合扰动（L15）连鲁棒 RL 基准都只做了单类扰动，仍是红框。
3. 两条新线索里，"站姿漂移"大半是训练配置，只有"静止时隐变量没有激励"一小块连到 L21；"边走边转"也更像训练配置加平台物理。

```mermaid
graph LR
    ROOT["学习型足式运动控制 适应 鲁棒 恢复"]
    A["A 让仿真更像真机"]
    ROOT --> A
    B["B 让策略不怕差距"]
    ROOT --> B
    C["C 让策略会适应"]
    ROOT --> C
    D["D 出事时兜底"]
    ROOT --> D
    E["E 结构 先验 平台"]
    ROOT --> E
    XB["X 横向问题"]
    ROOT --> XB
    NB["NB 邻近领域可借鉴"]
    ROOT --> NB
    M2["M2 系统辨识 执行器建模"]
    A --> M2
    SD["系统设计 低增益 观测选择"]
    A --> SD
    DS["可微仿真 ⭐"]
    A --> DS
    SBI["仿真参数后验推断 SBI ⭐"]
    A --> SBI
    DA["域适应 视觉特征对齐 ⭐"]
    A --> DA
    L1["L1 sim2real 差距 🟡 ⭐"]
    A -.-> L1
    L1a["四足盲走零样本上真机 ✅"]
    A -.-> L1a
    L14["L14 仿真本身局限 接触 软地形 🔴 ⭐"]
    A -.-> L14
    M1["M1 域随机化 ⭐"]
    B --> M1
    M3["M3 鲁棒 对抗 RL ⭐"]
    B --> M3
    CU["课程学习 逐步加扰动"]
    B --> CU
    REG["策略平滑正则"]
    B --> REG
    L2["L2 DR 保守 范围靠人定 🟡 ⭐"]
    B -.-> L2
    M4["M4 教师-学生 隐式适应"]
    C --> M4
    M5["M5 元学习 上下文适应 ⭐"]
    C --> M5
    M6["M6 显式参数估计"]
    C --> M6
    M7["M7 真机训练 持续学习 ⭐"]
    C --> M7
    M14["M14 世界模型 ⭐"]
    C --> M14
    L3["L3 OOD 外推差 🟡 ⭐"]
    C -.-> L3
    L8["L8 部署中持续适应 突变 漂移 🟡 ⭐"]
    C -.-> L8
    L8a["训练范围内参数变化的在线适应 ✅"]
    C -.-> L8a
    L15["L15 多因素同时变化 复合故障 🔴 ⭐"]
    C -.-> L15
    L21["无激励时辨识不出 静止时估计漂移 🔴 🆕"]
    C -.-> L21
    L4["L4 样本贵 真机数据贵 🔴"]
    C -.-> L4
    M9["M9 安全 约束 复位 回退 ⭐"]
    D --> M9
    M10["M10 不确定性 OOD 检测 ⭐"]
    D --> M10
    M11["M11 跌倒 推扰恢复 ⭐"]
    D --> M11
    M12["M12 执行器故障容错 ⭐"]
    D --> M12
    L5["L5 无安全 稳定保证 🔴 ⭐"]
    D -.-> L5
    L9["L9 真机试错风险 复位 损耗 🔴 ⭐"]
    D -.-> L9
    L10["L10 不知估计是否可信 🟡"]
    D -.-> L10
    L11["L11 多技能整合 恢复接回 🟡 ⭐"]
    D -.-> L11
    L16["足式单执行器故障后继续走 ✅"]
    D -.-> L16
    L17["四足跌倒后起身 ✅"]
    D -.-> L17
    L10a["自信地估错 原因误判 🔴"]
    D -.-> L10a
    M11F["故障下恢复与容错统一 🔴 ⭐"]
    D -.-> M11F
    M12W["轮足执行器故障容错 🔴 ⭐"]
    D -.-> M12W
    L19["感知失效 本体感知回退 🟡 ⭐"]
    D -.-> L19
    L10b["何时信任适应 何时退回鲁棒 适应可能比不适应差 🟡 ⭐ 🆕"]
    D -.-> L10b
    L10c["动力学层 OOD 与时序检测 关系变了 🟡 ⭐ 🆕"]
    D -.-> L10c
    M8["M8 学习+模型基控制 ⭐"]
    E --> M8
    M13["M13 运动先验 模仿"]
    E --> M13
    M15["M15 基础模型 大模型 ⭐"]
    E --> M15
    M16["M16 轮足混合运动 ⭐"]
    E --> M16
    M17["M17 感知运动"]
    E --> M17
    NI["运动平台持续扰动"]
    E --> NI
    L12["L12 轮足研究少 🟡 ⭐"]
    E -.-> L12
    L12a["轮足鲁棒性系统评测 🔴 ⭐"]
    E -.-> L12a
    L12b["轮足边走边转 偏航交付不足 组合指令少评测 🔴 🆕"]
    E -.-> L12b
    L12c["零指令站立 姿态保持 轮子蠕动 🟡 🆕"]
    E -.-> L12c
    L7["L7 奖励 课程靠人工 🔴"]
    E -.-> L7
    L13["L13 黑箱 不可解释 🔴"]
    E -.-> L13
    L6["L6 评测不统一 无鲁棒性指标 🔴 ⭐"]
    XB -.-> L6
    N1F["N1 容错控制 被动 主动 FDI"]
    NB --> N1F
    N2A["N2 控制分配 过驱动系统"]
    NB --> N2A
    N3R["N3 冗余与损伤恢复 试错 行为库"]
    NB --> N3R
    N4S["N4 安全 RL 安全滤波 Simplex"]
    NB --> N4S
    N5U["N5 不确定性 系统级 OOD"]
    NB --> N5U
    NT5["可达力集 事先判断哪些故障可补偿 🔴 ⭐"]
    NB -.-> NT5
    NT7["异类执行器互替 轮顶腿 功能冗余 🔴"]
    NB -.-> NT7
    NT3["分配层分离 故障只改分配层 🔴"]
    NB -.-> NT3
    NT17["对误诊和检测延迟鲁棒 被动转主动 🔴 ⭐"]
    NB -.-> NT17
    NT10["可诊断性 电机失效与低摩擦能否区分 🔴 ⭐"]
    NB -.-> NT10
    NT9["主动诊断 探测动作 🔴 ⭐"]
    NB -.-> NT9
    NT6["故障后降级 命令按剩余能力收缩 🟡"]
    NB -.-> NT6
    NT4["执行器效率连续估计 🟡"]
    NB -.-> NT4
    NT18["统一容错评测 降级曲线 功能范围 🟡 ⭐"]
    NB -.-> NT18
    NT15["看闭环后果的 OOD 监控 🟡 ⭐"]
    NB -.-> NT15
    NT16["认知与偶然不确定性分离 🔴"]
    NB -.-> NT16
    NT8["多模型概率加权切换 MMAE 🟡"]
    NB -.-> NT8
    NT11["行为库试错 QD IT&E 🟡"]
    NB -.-> NT11
    NT13["Simplex 备份控制器 ✅ ⭐"]
    NB -.-> NT13
    NT14["CBF HJ 安全滤波 ✅"]
    NB -.-> NT14
    classDef meth fill:#eef2ff,stroke:#6670aa,color:#222
    classDef open fill:#ffe1e1,stroke:#c62828,color:#222
    classDef part fill:#fff6cc,stroke:#b58900,color:#222
    classDef done fill:#dcf5dc,stroke:#2e7d32,color:#222
    classDef br fill:#f4f4f4,stroke:#555,color:#111,font-weight:bold
    class A br
    class B br
    class C br
    class D br
    class E br
    class XB br
    class NB br
    class M2 meth
    class SD meth
    class DS meth
    class SBI meth
    class DA meth
    class L1 part
    class L1a done
    class L14 open
    class M1 meth
    class M3 meth
    class CU meth
    class REG meth
    class L2 part
    class M4 meth
    class M5 meth
    class M6 meth
    class M7 meth
    class M14 meth
    class L3 part
    class L8 part
    class L8a done
    class L15 open
    class L21 open
    class L4 open
    class M9 meth
    class M10 meth
    class M11 meth
    class M12 meth
    class L5 open
    class L9 open
    class L10 part
    class L11 part
    class L16 done
    class L17 done
    class L10a open
    class M11F open
    class M12W open
    class L19 part
    class L10b part
    class L10c part
    class M8 meth
    class M13 meth
    class M15 meth
    class M16 meth
    class M17 meth
    class NI meth
    class L12 part
    class L12a open
    class L12b open
    class L12c part
    class L7 open
    class L13 open
    class L6 open
    class N1F meth
    class N2A meth
    class N3R meth
    class N4S meth
    class N5U meth
    class NT5 open
    class NT7 open
    class NT3 open
    class NT17 open
    class NT10 open
    class NT9 open
    class NT6 part
    class NT4 part
    class NT18 part
    class NT15 part
    class NT16 open
    class NT8 part
    class NT11 part
    class NT13 done
    class NT14 done
```

---

## 附：每个节点的逐轮状态（总表）

· = 还没出现；● = 方法族已出现；🆕 = 这一轮新出现；⭐ = 这一轮被点名为未来方向。

（2026-12-06 重新生成：加入 R9c 列、R11 列；当晚再加 R12 列（全文补读，旁支轮）；12-07 加 R13 列（补薄处，旁支轮）。R11 是邻近领域的旁支轮，NB 枝节点的 🔴🟡✅ 表示"迁移状态"，见 [05](05_neighbor_fields.CN.md)。）

| 节点 | R1 | R2 | R3 | R4 | R5 | R6 | R7 | R8 | R9 | R9c | R10 | R11 | R12 | R13 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| M2 系统辨识 执行器建模 | ●🆕 | ● | ● | ● | ● | ● | ● | ● | ● | ● | ● | ● | ● | ● |
| 系统设计 低增益 观测选择 | · | · | · | · | ●🆕 | ● | ● | ● | ● | ● | ● | ● | ● | ● |
| 可微仿真 | · | · | · | · | ●🆕⭐ | ● | ● | ●⭐ | ● | ● | ● | ● | ● | ● |
| 仿真参数后验推断 SBI | · | · | · | · | · | · | · | ●🆕⭐ | ● | ● | ● | ● | ● | ● |
| 域适应 视觉特征对齐 | ●🆕⭐ | ● | ● | ● | ● | ● | ● | ● | ● | ● | ● | ● | ● | ● |
| L1 sim2real 差距 | 🔴🆕 | 🟡 | 🟡 | 🟡 | 🟡 | 🟡 | 🟡 | 🟡 | 🟡 | 🟡⭐ | 🟡 | 🟡 | 🟡 | 🟡 |
| 四足盲走零样本上真机 | · | · | · | · | ✅🆕 | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| L14 仿真本身局限 接触 软地形 | 🔴🆕 | 🔴 | 🔴 | 🔴 | 🔴 | 🔴 | 🔴 | 🔴 | 🔴 | 🔴⭐ | 🔴 | 🔴 | 🔴 | 🔴 |
| M1 域随机化 | ●🆕⭐ | ● | ● | ● | ● | ● | ● | ● | ● | ● | ● | ● | ● | ● |
| M3 鲁棒 对抗 RL | ●🆕 | ● | ●⭐ | ● | ● | ● | ● | ● | ● | ● | ● | ● | ● | ● |
| 课程学习 逐步加扰动 | · | · | · | · | ●🆕 | ● | ● | ● | ● | ● | ● | ● | ● | ● |
| 策略平滑正则 | · | · | · | · | · | · | · | ●🆕 | ● | ● | ● | ● | ● | ● |
| L2 DR 保守 范围靠人定 | 🔴🆕⭐ | 🔴 | 🔴 | 🔴 | 🔴 | 🟡 | 🟡 | 🟡 | 🟡 | 🟡 | 🟡 | 🟡 | 🟡 | 🟡⭐ |
| M4 教师-学生 隐式适应 | · | ●🆕 | ● | ● | ● | ● | ● | ● | ● | ● | ● | ● | ● | ● |
| M5 元学习 上下文适应 | ●🆕 | ●⭐ | ● | ●⭐ | ● | ● | ● | ● | ●⭐ | ● | ● | ● | ● | ● |
| M6 显式参数估计 | · | ●🆕 | ● | ● | ● | ● | ● | ● | ● | ● | ● | ● | ● | ● |
| M7 真机训练 持续学习 | ●🆕⭐ | ●⭐ | ● | ● | ● | ●⭐ | ● | ● | ●⭐ | ● | ● | ● | ● | ● |
| M14 世界模型 | · | ●🆕 | ● | ● | ● | ● | ●⭐ | ●⭐ | ● | ●⭐ | ● | ● | ● | ● |
| L3 OOD 外推差 | 🔴🆕 | 🔴 | 🔴 | 🔴⭐ | 🔴 | 🔴 | 🔴 | 🔴 | 🔴 | 🔴 | 🟡 | 🟡 | 🟡 | 🟡⭐ |
| L8 部署中持续适应 突变 漂移 | 🔴🆕 | 🔴 | 🔴 | 🔴 | 🔴 | 🔴 | 🔴 | 🔴 | 🔴 | 🔴 | 🟡 | 🟡 | 🟡 | 🟡⭐ |
| 训练范围内参数变化的在线适应 | · | · | · | · | ✅🆕 | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| L15 多因素同时变化 复合故障 | · | · | 🔴🆕 | 🔴 | 🔴 | 🔴 | 🔴 | 🔴 | 🔴⭐ | 🔴 | 🔴 | 🔴 | 🔴⭐ | 🔴⭐ |
| 无激励时辨识不出 静止时估计漂移 | · | · | · | · | · | · | · | · | · | · | · | · | · | 🔴🆕 |
| L4 样本贵 真机数据贵 | 🔴🆕 | 🔴 | 🔴 | 🔴 | 🔴 | 🔴 | 🔴 | 🔴 | 🔴 | 🔴 | 🔴 | 🔴 | 🔴 | 🔴 |
| M9 安全 约束 复位 回退 | · | ●🆕 | ● | ● | ●⭐ | ●⭐ | ● | ● | ● | ●⭐ | ● | ● | ● | ● |
| M10 不确定性 OOD 检测 | · | ●🆕⭐ | ● | ●⭐ | ● | ● | ● | ● | ●⭐ | ● | ● | ● | ● | ● |
| M11 跌倒 推扰恢复 | · | ●🆕 | ● | ● | ● | ●⭐ | ●⭐ | ● | ● | ● | ● | ● | ●⭐ | ● |
| M12 执行器故障容错 | · | · | · | · | · | · | · | · | ●🆕⭐ | ● | ● | ● | ● | ● |
| L5 无安全 稳定保证 | 🔴🆕 | 🔴 | 🔴 | 🔴 | 🔴⭐ | 🔴 | 🔴⭐ | 🔴 | 🔴 | 🔴⭐ | 🔴 | 🔴 | 🔴 | 🔴 |
| L9 真机试错风险 复位 损耗 | 🔴🆕 | 🔴 | 🔴 | 🔴 | 🔴 | 🔴⭐ | 🔴 | 🔴 | 🔴 | 🔴 | 🔴 | 🔴 | 🔴 | 🔴 |
| L10 不知估计是否可信 | · | 🔴🆕 | 🔴 | 🔴 | 🔴 | 🔴 | 🔴 | 🔴 | 🔴 | 🔴 | 🟡 | 🟡 | 🟡 | 🟡 |
| L11 多技能整合 恢复接回 | · | · | · | · | 🔴🆕 | 🔴 | 🔴 | 🔴 | 🔴⭐ | 🔴 | 🟡 | 🟡 | 🟡 | 🟡 |
| 足式单执行器故障后继续走 | · | · | · | · | · | · | · | · | ✅🆕 | ✅ | ✅ | ✅ | ✅ | ✅ |
| 四足跌倒后起身 | · | · | · | · | · | 🟡🆕 | 🟡 | 🟡 | 🟡 | 🟡 | ✅ | ✅ | ✅ | ✅ |
| 自信地估错 原因误判 | · | · | · | · | · | · | · | · | · | · | 🔴🆕 | 🔴 | 🔴 | 🔴 |
| 故障下恢复与容错统一 | · | · | · | · | · | · | · | · | · | · | 🔴🆕⭐ | 🔴 | 🔴 | 🔴 |
| 轮足执行器故障容错 | · | · | · | · | · | · | · | · | · | · | 🔴🆕⭐ | 🔴 | 🔴 | 🔴 |
| 感知失效 本体感知回退 | · | · | · | · | · | · | · | · | · | · | · | · | 🟡🆕⭐ | 🟡 |
| 何时信任适应 何时退回鲁棒 适应可能比不适应差 | · | · | · | · | · | · | · | · | · | · | · | · | · | 🟡🆕⭐ |
| 动力学层 OOD 与时序检测 关系变了 | · | · | · | · | · | · | · | · | · | · | · | · | · | 🟡🆕⭐ |
| M8 学习+模型基控制 | · | ●🆕 | ● | ● | ● | ● | ●⭐ | ● | ● | ● | ● | ● | ● | ● |
| M13 运动先验 模仿 | ●🆕 | ● | ● | ● | ● | ● | ● | ● | ● | ● | ● | ● | ● | ● |
| M15 基础模型 大模型 | · | · | · | · | ●🆕⭐ | ●⭐ | ● | ● | ● | ●⭐ | ● | ● | ● | ● |
| M16 轮足混合运动 | · | · | · | · | ●🆕⭐ | ● | ● | ● | ● | ● | ● | ● | ●⭐ | ● |
| M17 感知运动 | ●🆕 | ● | ● | ● | ● | ● | ● | ● | ● | ● | ● | ● | ● | ● |
| 运动平台持续扰动 | · | · | · | · | · | · | · | · | ●🆕 | ● | ● | ● | ● | ● |
| L12 轮足研究少 | · | · | · | · | 🔴🆕⭐ | 🔴 | 🔴 | 🔴 | 🔴 | 🔴 | 🟡 | 🟡 | 🟡⭐ | 🟡 |
| 轮足鲁棒性系统评测 | · | · | · | · | · | · | · | · | · | · | 🔴🆕 | 🔴 | 🔴 | 🔴⭐ |
| 轮足边走边转 偏航交付不足 组合指令少评测 | · | · | · | · | · | · | · | · | · | · | · | · | · | 🔴🆕 |
| 零指令站立 姿态保持 轮子蠕动 | · | · | · | · | · | · | · | · | · | · | · | · | · | 🟡🆕 |
| L7 奖励 课程靠人工 | · | 🔴🆕 | 🔴 | 🔴 | 🔴 | 🔴 | 🔴 | 🔴 | 🔴 | 🔴 | 🔴 | 🔴 | 🔴 | 🔴 |
| L13 黑箱 不可解释 | · | · | · | 🔴🆕 | 🔴 | 🔴 | 🔴 | 🔴 | 🔴 | 🔴 | 🔴 | 🔴 | 🔴 | 🔴 |
| L6 评测不统一 无鲁棒性指标 | 🔴🆕 | 🔴 | 🔴⭐ | 🔴⭐ | 🔴 | 🔴⭐ | 🔴⭐ | 🔴⭐ | 🔴 | 🔴 | 🔴 | 🔴 | 🔴⭐ | 🔴 |
| N1 容错控制 被动 主动 FDI | · | · | · | · | · | · | · | · | · | · | · | ●🆕 | ● | ● |
| N2 控制分配 过驱动系统 | · | · | · | · | · | · | · | · | · | · | · | ●🆕 | ● | ● |
| N3 冗余与损伤恢复 试错 行为库 | · | · | · | · | · | · | · | · | · | · | · | ●🆕 | ● | ● |
| N4 安全 RL 安全滤波 Simplex | · | · | · | · | · | · | · | · | · | · | · | ●🆕 | ● | ● |
| N5 不确定性 系统级 OOD | · | · | · | · | · | · | · | · | · | · | · | ●🆕 | ● | ● |
| 可达力集 事先判断哪些故障可补偿 | · | · | · | · | · | · | · | · | · | · | · | 🔴🆕⭐ | 🔴 | 🔴 |
| 异类执行器互替 轮顶腿 功能冗余 | · | · | · | · | · | · | · | · | · | · | · | 🔴🆕 | 🔴 | 🔴 |
| 分配层分离 故障只改分配层 | · | · | · | · | · | · | · | · | · | · | · | 🔴🆕 | 🔴 | 🔴 |
| 对误诊和检测延迟鲁棒 被动转主动 | · | · | · | · | · | · | · | · | · | · | · | 🔴🆕 | 🔴⭐ | 🔴 |
| 可诊断性 电机失效与低摩擦能否区分 | · | · | · | · | · | · | · | · | · | · | · | 🔴🆕 | 🔴⭐ | 🔴 |
| 主动诊断 探测动作 | · | · | · | · | · | · | · | · | · | · | · | 🔴🆕⭐ | 🔴 | 🔴 |
| 故障后降级 命令按剩余能力收缩 | · | · | · | · | · | · | · | · | · | · | · | 🟡🆕 | 🟡 | 🟡 |
| 执行器效率连续估计 | · | · | · | · | · | · | · | · | · | · | · | 🟡🆕 | 🟡 | 🟡 |
| 统一容错评测 降级曲线 功能范围 | · | · | · | · | · | · | · | · | · | · | · | 🟡🆕⭐ | 🟡 | 🟡 |
| 看闭环后果的 OOD 监控 | · | · | · | · | · | · | · | · | · | · | · | 🟡🆕⭐ | 🟡 | 🟡⭐ |
| 认知与偶然不确定性分离 | · | · | · | · | · | · | · | · | · | · | · | 🔴🆕 | 🔴 | 🔴 |
| 多模型概率加权切换 MMAE | · | · | · | · | · | · | · | · | · | · | · | 🟡🆕 | 🟡 | 🟡 |
| 行为库试错 QD IT&E | · | · | · | · | · | · | · | · | · | · | · | 🟡🆕 | 🟡 | 🟡 |
| Simplex 备份控制器 | · | · | · | · | · | · | · | · | · | · | · | ✅🆕 | ✅ | ✅⭐ |
| CBF HJ 安全滤波 | · | · | · | · | · | · | · | · | · | · | · | ✅🆕 | ✅ | ✅ |

