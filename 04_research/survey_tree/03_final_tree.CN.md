# 最终的树：学习型足式 / 轮足运动控制的适应、鲁棒与失败恢复（截至 2026-12-07）

由 8 篇主链综述（2020–2026）+ 3 篇 2026 补充综述逐年长成，最后用 2025–2026 一手论文核对。**2026-12-06 更新**：(1) 补入 Frey 等 2026 *Science Robotics*（ETH，R9c），填上"2026 年没有顶级组足式综述"的缺口；(2) 新增一枝"NB 邻近领域可借鉴"（R11，19 篇邻近领域综述，见 [`05_neighbor_fields.CN.md`](05_neighbor_fields.CN.md)）。**2026-12-06 晚再更新（R12 全文补读）**：学生用学校账号下载的 22 个 PDF 全部读完、写卡、抽查（总结见 [`06_fulltext_update_2026-12-06.CN.md`](06_fulltext_update_2026-12-06.CN.md)）。全文**没有改变任何节点的颜色**；新增 1 个节点（L19 感知失效，与本课题关系远），给 L15、L6、L12、M16、M11、L19 和 NB 枝的 NT17、NT10 加了 ⭐；轮足执行器故障容错（M12W）在三篇最近的一手论文全文里确认仍空白。**2026-12-07 凌晨再更新（R13 补薄处）**：补了五类此前薄弱的综述 / 基准（DR 对在线适应与辨识、运行时保证、RL 的 OOD、元 / 上下文 RL、鲁棒 RL 基准，以及一篇只讲被动轮的 2026 轮足综述），并把两条学生手测新线索的一手论文挂上树。新增 5 个节点：L10b 何时信任适应（🟡）、L10c 动力学层 OOD（🟡）、L21 无激励时辨识不出（🔴）、L12b 轮足边走边转（🔴）、L12c 零指令站立与轮子蠕动（🟡）；**已有节点颜色都不变**，L15、L2、L3、L8、NT13、NT15、L12a 加 ⭐。各候选 gap"已知方法用上之后还剩多少"见 [`../novelty/gap_solution_map_2026-12-07.CN.md`](../novelty/gap_solution_map_2026-12-07.CN.md)。生长过程见 [逐轮迭代](02_tree_iterations.CN.md)，每个节点的原文引用见 [卡片](cards/)。可交互版本（点节点看原文引用、出处和逐轮状态）：[final_tree.html](final_tree.html)（单文件，下载后用浏览器直接打开）。

## 图例

| 标记 | 意思 |
|---|---|
| 蓝框、实线 | 方法族 |
| 🔴 红框、虚线 | 仍开放 |
| 🟡 黄框、虚线 | 部分解决（某些平台或条件下解决） |
| ✅ 绿框、虚线 | 已解决 |
| ⭐ | 至少被一篇综述（或 R10 中的一手论文）点名为未来方向 |
| 🆕 | R10（综述之后）或 R13（2026-12-07 补薄处）才长出来的节点：综述没写或刚写，主要由一手论文检索得出 |
| NB 枝 | 颜色表示"迁移状态"：🔴 学习型足式 / 轮足中检索未见；🟡 部分迁移；✅ 已进入学习型足式（轮足未见） |

## 一页读图指南

**(a) 方法版图：看蓝框。** 六枝对应六类思路：A 把仿真做像（系统辨识、执行器建模）；B 让策略扛住差距（域随机化、鲁棒 RL）；C 让策略会适应（教师-学生、元学习、世界模型）；D 出事时兜底（安全、不确定性、恢复、容错）；E 借助结构、先验与平台（学习+MPC、运动先验、大模型、轮足）；X 横跨所有枝的评测问题。到 2026 年，**A、B、C 三枝的主干已经成熟**：四足盲走零样本上真机、训练范围内的负载与摩擦变化在线适应，都已是标准做法（两个绿框）。

**(b) 今天仍开放的局限：看红框，尤其是"被反复点名却一直红"的。** 按"被多少篇综述点名、持续多少年"排序：

| 局限 | 第一次出现 | 被哪些综述点名 | 2026-12 状态 |
|---|---|---|---|
| L6 评测不统一、无鲁棒性指标 | R1 2020 | Zhao、Moos、Beck、Tang、Gu、Aljalbout、Chang（7 篇）；R12 又加 Gu 等 2026 Sci. Robot.、Cao 等 2026 RAM、Frey 2026（正式版） | 🔴 |
| L5 无安全 / 稳定保证 | R1 2020 | Zhao、Ibarz、Moos、Ha、Tang、Gu、Chang | 🔴 |
| L9 真机试错风险、复位、硬件损耗 | R1 2020 | Zhao、Ibarz、Ha、Tang、Gu、Aljalbout、Wu | 🔴 |
| L15 多因素同时变化、复合故障 | R3 2022 | Moos、Wu（相隔 4 年）；R12：FT-WBC 作者在局限段自认未处理（p.8） | 🔴 |
| L10 不知估计是否可信 → 自信地估错 | R2 2021 | Ibarz、Beck、Chang；R10 只部分解决 | 🟡，其中"自信地估错、原因误判"🔴 |
| L12 轮足 → 轮足鲁棒性评测、轮足故障容错 | R5 2024 | Ha；一手论文 Gravina 等 2026 | 基本运动 🟡；鲁棒性与故障 🔴 |
| L11 多技能整合、恢复接回 → 故障下恢复 | R5 2024 | Ha、Gu、Wu；Gravina 等 2026 | 🟡；故障下恢复 🔴 |
| L1 sim2real（执行器漂移、轮电机） | R1 2020 | 全部 | 🟡 |

**(c) 研究切入点：看红框和 D、E 枝的交汇处。** 树上看得出两个规律：
1. **A、B、C 枝拥挤且大多已解决**，再在"历史编码 + 条件策略"上改结构很难算新（与仓库此前的结论一致）。
2. **D 枝（出事时兜底）在 8 篇主链综述里几乎一直是红的，而且大多数综述对它沉默**：执行器故障在 2024 年的足式权威综述里出现 0 次，到 2026 年才进入一篇综述；不确定性 / OOD 只被一句话点名过。一手论文显示，D 枝的单一故障已被解决，但**复合变化、自信地估错、轮足上的故障、故障下的恢复**都还是红的。这些红框就是候选切入点，排序与适配度判断见 [`04_gaps_and_fit.CN.md`](04_gaps_and_fit.CN.md)。

**读图时要记住的三点**：
- 🔴/🟡/✅ 是我们根据综述原文和一手论文做的判断，不是综述作者打的分；每个判断的依据在 [逐轮迭代](02_tree_iterations.CN.md) 的变化表里。
- 🆕 的四个节点没有任何综述提到，是"检索没找到"得出的空白，置信度低于综述原文支持的节点。
- 第 9 轮（2026）原有的两篇综述分量较低；2026-12-06 补入的 Frey 等 2026 *Science Robotics*（R9c，ETH）分量高，但它**对 D 枝同样沉默**（执行器故障、不确定性、轮足均未讨论），只新增了对 L1、L14（仿真覆盖）和 L5（安全认证）的点名，没有改变任何节点的颜色。

## 总图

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
    L10a["自信地估错 原因误判 🔴 🆕"]
    D -.-> L10a
    M11F["故障下恢复与容错统一 🔴 ⭐ 🆕"]
    D -.-> M11F
    M12W["轮足执行器故障容错 🔴 ⭐ 🆕"]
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
    L12a["轮足鲁棒性系统评测 🔴 ⭐ 🆕"]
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
```

## 分枝图（总图太大时看这里）

### A 让仿真更像真机

```mermaid
graph LR
    A["A 让仿真更像真机"]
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
    classDef meth fill:#eef2ff,stroke:#6670aa,color:#222
    classDef open fill:#ffe1e1,stroke:#c62828,color:#222
    classDef part fill:#fff6cc,stroke:#b58900,color:#222
    classDef done fill:#dcf5dc,stroke:#2e7d32,color:#222
    classDef br fill:#f4f4f4,stroke:#555,color:#111,font-weight:bold
    class A br
    class M2 meth
    class SD meth
    class DS meth
    class SBI meth
    class DA meth
    class L1 part
    class L1a done
    class L14 open
```

### B 让策略不怕差距

```mermaid
graph LR
    B["B 让策略不怕差距"]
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
    classDef meth fill:#eef2ff,stroke:#6670aa,color:#222
    classDef open fill:#ffe1e1,stroke:#c62828,color:#222
    classDef part fill:#fff6cc,stroke:#b58900,color:#222
    classDef done fill:#dcf5dc,stroke:#2e7d32,color:#222
    classDef br fill:#f4f4f4,stroke:#555,color:#111,font-weight:bold
    class B br
    class M1 meth
    class M3 meth
    class CU meth
    class REG meth
    class L2 part
```

### C 让策略会适应

```mermaid
graph LR
    C["C 让策略会适应"]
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
    classDef meth fill:#eef2ff,stroke:#6670aa,color:#222
    classDef open fill:#ffe1e1,stroke:#c62828,color:#222
    classDef part fill:#fff6cc,stroke:#b58900,color:#222
    classDef done fill:#dcf5dc,stroke:#2e7d32,color:#222
    classDef br fill:#f4f4f4,stroke:#555,color:#111,font-weight:bold
    class C br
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
```

### D 出事时兜底

```mermaid
graph LR
    D["D 出事时兜底"]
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
    L19["感知失效 本体感知回退 🟡 ⭐"]
    D -.-> L19
    L10b["何时信任适应 何时退回鲁棒 适应可能比不适应差 🟡 ⭐ 🆕"]
    D -.-> L10b
    L10c["动力学层 OOD 与时序检测 关系变了 🟡 ⭐ 🆕"]
    D -.-> L10c
    classDef meth fill:#eef2ff,stroke:#6670aa,color:#222
    classDef open fill:#ffe1e1,stroke:#c62828,color:#222
    classDef part fill:#fff6cc,stroke:#b58900,color:#222
    classDef done fill:#dcf5dc,stroke:#2e7d32,color:#222
    classDef br fill:#f4f4f4,stroke:#555,color:#111,font-weight:bold
    class D br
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
```

### E 结构、先验与平台

```mermaid
graph LR
    E["E 结构 先验 平台"]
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
    L12a["轮足鲁棒性系统评测 🔴 ⭐ 🆕"]
    E -.-> L12a
    L12b["轮足边走边转 偏航交付不足 组合指令少评测 🔴 🆕"]
    E -.-> L12b
    L12c["零指令站立 姿态保持 轮子蠕动 🟡 🆕"]
    E -.-> L12c
    L7["L7 奖励 课程靠人工 🔴"]
    E -.-> L7
    L13["L13 黑箱 不可解释 🔴"]
    E -.-> L13
    classDef meth fill:#eef2ff,stroke:#6670aa,color:#222
    classDef open fill:#ffe1e1,stroke:#c62828,color:#222
    classDef part fill:#fff6cc,stroke:#b58900,color:#222
    classDef done fill:#dcf5dc,stroke:#2e7d32,color:#222
    classDef br fill:#f4f4f4,stroke:#555,color:#111,font-weight:bold
    class E br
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
```

### X 横向问题

```mermaid
graph LR
    XB["X 横向问题"]
    L6["L6 评测不统一 无鲁棒性指标 🔴 ⭐"]
    XB -.-> L6
    classDef meth fill:#eef2ff,stroke:#6670aa,color:#222
    classDef open fill:#ffe1e1,stroke:#c62828,color:#222
    classDef part fill:#fff6cc,stroke:#b58900,color:#222
    classDef done fill:#dcf5dc,stroke:#2e7d32,color:#222
    classDef br fill:#f4f4f4,stroke:#555,color:#111,font-weight:bold
    class XB br
    class L6 open
```

### NB 邻近领域可借鉴（2026-12-06 新增）

这一枝不是从足式综述长出来的，而是读了 19 篇邻近领域综述（容错控制、控制分配、冗余与损伤恢复、安全 RL、不确定性 / OOD、无人机与车辆容错）后，把其中**可能搬到学习型足式 / 轮足**的想法挂上来。详细的方法树、迁移表和理由见 [`05_neighbor_fields.CN.md`](05_neighbor_fields.CN.md)，检索证据见 [`_neighbor_transfer_check.CN.md`](_neighbor_transfer_check.CN.md)。

**这一枝的颜色含义与其他枝不同**：🔴 = 这个想法在学习型足式 / 轮足里**检索未见**（还没人搬过来）；🟡 = 部分搬过来；✅ = 已进入学习型足式（但轮足仍未见）。蓝框是五个邻近领域本身。🔴 不等于"值得做"：有的想法没被搬过来是有原因的（需要准确模型、线性假设等），见 05 的迁移表。

```mermaid
graph LR
    NB["NB 邻近领域可借鉴"]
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
    class NB br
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

<details><summary>含 NB 枝的完整总图（很大，点开看）</summary>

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
    L10a["自信地估错 原因误判 🔴 🆕"]
    D -.-> L10a
    M11F["故障下恢复与容错统一 🔴 ⭐ 🆕"]
    D -.-> M11F
    M12W["轮足执行器故障容错 🔴 ⭐ 🆕"]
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
    L12a["轮足鲁棒性系统评测 🔴 ⭐ 🆕"]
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

</details>

## 节点依据速查

| 节点 | 状态 | 关键原文（综述） | 解决到哪一步（一手论文） |
|---|---|---|---|
| L1 sim2real 差距 | 🟡 | "A dominant source of modeling errors comes from the actuator dynamics."（Ha 等 §5.2）；"there are no perfect simulators, and therefore there is always a difference from the real world, which we call reality gap."（Aljalbout 等 §1） | 腿电机离线辨识成熟（PACE、ASAP）；漂移、接触、轮电机开放 |
| 四足盲走零样本上真机 | ✅ | "The main challenge lies in the sim-to-real gap in quadrupeds' intrinsic dynamics."（Tang 等 §4.1.1） | Hwangbo 2019、Lee 2020、RMA 2021（综述引用） |
| L2 DR 保守、范围靠人 | 🟡 | "The worst-case analysis is prone to produce overly conservative policies ..."（Moos 等 §3.1） | DrEureka 自动配置（Tang 等引用）；GRAM 用适应 + 回退缓解 |
| L3 OOD 外推差 | 🟡 | "In the case where a novel task cannot be represented using the task representations learned during meta-training, task inference methods fail"（Beck 等 §3.3） | GRAM（RA-L 2026）、PROOF（CoRL 2026） |
| L8 部署中持续适应 | 🟡 | "In extreme cases of locomotion, a learned policy can stop working after merely a few weeks due to significant robot dynamic changes."（Ibarz 等 §4.7.3） | LocoFormer（CoRL 2025）、SimDist（RSS 2026）；突变评测弱 |
| 训练范围内参数变化适应 | ✅ | "accurately measuring or estimating factors like payload weight or friction coefficient is nearly impossible, but crucial for the policy to be robust or adaptive."（Ha 等 §4.4，作为动机） | 教师-学生隐式适应（RMA 等） |
| L15 多因素同时变化 | 🔴 | "However, realistic problems are rarely restricted to variations of single parameters."（Moos 等 §4.2）；"handling multiple simultaneous faults or more subtle degradations remains an area of active research."（Wu 等 §5.2）；R13："only a few works consider more complex scenarios that more than one disruptors are involved"（Robust Gymnasium，ICLR 2025，p.19） | DMCM、REA 未测组合；Robust Gymnasium 支持组合扰动但实验一次只开一类 |
| 何时信任适应、何时退回鲁棒（L10b，R13 新增） | 🟡⭐ | "A model-based in-context planner may infer the wrong latent dynamics from stale history and then plan confidently under that wrong model."（Run & Ding 2026 §6.8 p.27）；"a continually adapting policy is inherently non-stationary and difficult to verify."（Bao 等 2025 §IV-A p.8） | 按价值 / 回报 / 共形分位数切换：SAC-Loco、Zeng & Dixit、Conformal Policy Learning；同一策略隐变量对自身鲁棒点的秒级门控未见 |
| 动力学层 OOD 与时序检测（L10c，R13 新增） | 🟡⭐ | "Such prediction models are unlikely to detect temporally-correlated anomalies which may only have a minor effect on the transition dynamics."（Nasvytis 等 AAMAS 2024 §2.0.2 p.2） | DEXTER 等只在小型仿真环境；足式 / 轮足未见 |
| 无激励时辨识不出（L21，R13 新增） | 🔴 | "when data is collected from static postures of a robot, it inherently lacks complete information concerning the robot's inertial properties, irrespective of their structural identifiability."（Lee 等 2024 Annu. Rev. CRAS p.7） | 只有旁证：RMA 类策略零速度指令下仍向前走（2401.16889 p.15）；历史编码器静止时的行为未见分析 |
| 轮足边走边转（L12b，R13 新增） | 🔴 | 综述未提 | Go2-W 低层 RL 只交付 0.76 的偏航力矩（2606.26313 p.5）；没有论文比较组合指令与单轴跟踪 |
| 零指令站立、轮子蠕动（L12c，R13 新增） | 🟡 | 综述未提 | 腿：站立奖励 + 静止指令采样已是常规（robot_lab、2404.19173）；轮子蠕动无带数字的研究 |
| L5 无安全保证 | 🔴 | "With the extension to high dimensional problems with non-linear function approximation, these guarantees are mostly invalid."（Moos 等 §4.2） | 安全滤波器增多，认证仍缺 |
| L9 真机试错风险 | 🔴 | "To date, human-in-the-loop learning (for resets and safety) is currently the only alternative ..."（Tang 等 §5） | 反复摔倒的损耗很少报告（Wu 等 §4.2.3） |
| L10 不知估计是否可信 | 🟡 | "Ideally, OOD methods make use of their inductive bias where possible, and fail gracefully ..."（Beck 等 §6.1） | GRAM 单一标量；本体动力学按来源分开未见 |
| 自信地估错、原因误判 | 🔴🆕 | 综述均未提 | 检索未见 |
| L11 多技能整合 | 🟡 | "Many of today's controllers are specialized, one for walking, one for recovery, one for manipulation, etc."（Wu 等 §6.3） | 人形已一体化；四足、轮足靠选择器或只在仿真 |
| 四足跌倒后起身 | ✅ | "However, both jumping and fall recovery have only been validated on flat surfaces so far."（Tang 等 §4.1.1，2024 时） | FR-Net（RA-L 2025）复杂地形 |
| 足式单执行器故障 | ✅ | "While current systems can handle single-point failures quite well ..."（Wu 等 §5.2） | FT-Net、RJM、DreamFLEX、Gravina 等 |
| 故障下恢复与容错统一 | 🔴⭐🆕 | 综述未提 | Gravina 等（IROS 2026）列为未来工作 |
| 轮足执行器故障容错 | 🔴⭐🆕 | 综述未提（R12 全文复核：Bjelonic 2022 轮足综述、Noun 2026 RL 容错综述、Pillai 2026 机器人维护综述均 0 次） | Gravina 等列为未来工作；未见正式发表；FT-WBC、MoE、SG-CPG 全文确认都是普通 Go2、无轮、不利用异类冗余 |
| 感知失效、本体感知回退（R12 新增） | 🟡⭐ | "Similarly, there is a scarcity of research addressing perception failures and adverse visual conditions."（Kurniawan 等 2026 RAM，p.14） | Miki 等 2022 已有感知失效容忍策略；与执行器故障课题关系远 |
| L12 轮足研究少 | 🟡 | "While this research field is still very young ..."（Ha 等 §8.5） | Sci. Robot. 2024 + 多篇 RA-L 2026 |
| 轮足鲁棒性系统评测 | 🔴🆕 | 综述未提 | 2025–26 会议轮足 × sim2real / 安全 0 篇 |
| L6 评测不统一 | 🔴 | "First, no coherent baseline exists for comparing different robust RL methods."（Moos 等 §4.2）；"two policies with the same success rate might differ significantly in robustness ..."（Aljalbout 等 §5.2） | RoboGauge（RSS 2026）只部分相关 |
| L7 奖励靠人工 | 🔴 | "One major issue of current DRL algorithms is their need for heavy reward shaping for each skill ..."（Ha 等 §8） | 运动先验、LLM 设计奖励缓解，未解决 |
| L13 黑箱 | 🔴 | "... trades-off interpretability for performance."（Beck 等 §6.4） | — |
| L14 仿真本身局限 | 🔴 | "it is quite challenging to simulate deformable terrains or those with complicated shapes ..."（Ha 等 §5.2） | — |
| L4 样本、真机数据贵 | 🔴 | "Deep RL often needs tens of millions of data samples to learn meaningful locomotion gaits ..."（Ibarz 等 §3.3） | 仿真并行缓解了仿真侧；真机侧仍贵 |
