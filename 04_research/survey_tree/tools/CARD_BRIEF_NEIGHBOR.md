# Reading-card brief for NEIGHBOURING-FIELD surveys (extension of CARD_BRIEF.md)

Read `tools/CARD_BRIEF.md` first: the template, HARD RULES (verbatim quotes with § + PDF page, <= 60 words, never invent, plain Chinese for a first-year student, English titles kept, no edits outside your cards, nothing about the student's own project) all apply unchanged.

## What is different here
The main tree is about learned legged / wheeled-legged locomotion. These surveys come from NEIGHBOURING fields that studied the same PROBLEM (adapt / stay robust / recover when dynamics change or actuators fail) for much longer: fault-tolerant control (FTC), control allocation for over-actuated systems, redundancy & damage recovery in robotics, safe RL & runtime assurance, uncertainty/OOD for learned policies, UAV/vehicle FTC. We read them to find MATURE ideas there that could be carried into learned legged / wheeled-legged locomotion.

Full text .txt files (pdftotext; `S_` = -layout, `R_` = raw reading order — for two-column PDFs prefer `R_` when lines look interleaved) are in
C:/Users/RJ903/AppData/Local/Temp/claude/3539a96fb9884e79/0bbc2a4c-0f01-4670-a802-983c2a0caf69/scratchpad/survey_txt/
Page breaks are form-feed characters (\f); count them to get the PDF page number. Do NOT replace reading with web search (you may WebFetch an arXiv/DOI page only to confirm one bibliographic detail).

## Card file name
`cards/N<field>_<year>_<shortname>.CN.md` (e.g. `cards/N1_2020_abbaspour_aftc.CN.md`).

## Template changes (keep all 7 sections of CARD_BRIEF.md, with these changes)
- Section 1: the survey's own taxonomy (section numbers), then map each category to the FIELD family ids below (and, where it clearly corresponds, to main-tree ids M1–M17 / L1–L17).
- Section 2 table columns: | 领域方法族 id | 综述里的说法 | 代表论文（2–4，[综述引用]） | 在原领域的成熟度（综述怎么说：理论完备/工业应用/仍在研究） | 前提假设（需要精确模型？线性？执行器可测？） |
  The "前提假设" column is important: many ideas are untransferred because they need an accurate model, linearity, or a known actuator effectiveness matrix. Say so when the survey says so (quote if possible).
- Section 3 and 4 (limitations / future directions): verbatim quotes, map to field ids AND main-tree ids where they match (e.g. L5 safety guarantees, L10 trust in estimates, L15 compound faults, L6 evaluation).
- Section 5 "与上一篇相比": write "由主编者补".
- Section 6 becomes "对学习型足式 / 轮足运动的可借鉴点（候选，仅限本综述内容）": 2–5 bullet ideas, each: 原领域的做法 → 它解决什么 → 搬到学习型足式需要什么前提 → 可能对应主树哪个开放节点（L5, L9, L10, L10a 自信地估错, L15 复合故障, M11F 故障下恢复, M12W 轮足故障容错, L12a 轮足鲁棒评测, L6 评测）. Do NOT claim whether legged work already did it (that is checked separately); just state the idea and its preconditions. Also say whether the survey itself mentions legged robots at all (search the txt for "legged", "quadruped", "walking", "hexapod", "locomotion" and report counts / locations).
- Section 7 as before.

## Field family ids (use these; add `<field>-NEW-xxx` if needed and explain)
N1 容错控制 FTC / FDI:
  F1 被动容错 PFTC（对预设故障集鲁棒设计）; F2 主动容错 AFTC 总体（FDI + 重构）; F3 模型基 FDI（观测器、残差、奇偶空间）; F4 数据驱动 / 学习型 FDI; F5 重构控制律（多模型切换、增益调度、自适应、MPC 重构、滑模）; F6 学习型 / RL 容错控制; F7 可诊断性 / 可重构性分析（哪些故障能被区分、能被补偿）; F8 FDI 与控制的集成设计、FDI 延迟与误诊对闭环的影响; F9 主动故障诊断（设计激励输入使故障可区分）; F10 故障估计 / 退化与预测性维护
N2 控制分配 CA:
  A1 线性 / 伪逆分配; A2 约束优化分配（QP/LP，饱和、速率约束）; A3 非线性 / 动态分配; A4 容错控制分配（更新执行器效率矩阵、重新分配，不改上层控制器）; A5 可达集 / 可行性分析（attainable moment set, 判断还能产生哪些力 / 力矩）; A6 自适应 / 在线估计执行器效率; A7 降级与优先级（放弃次要自由度，如多旋翼丢桨后放弃偏航）; A8 学习型分配; A9 功能冗余（不同类型执行器互相顶替，如驱动 / 制动 / 转向）
N3 冗余与损伤恢复:
  R1 运动学冗余与容错工作空间（锁死关节 vs 自由摆动关节）; R2 故障下重规划（容错步态、轨迹重规划）; R3 试错学习 + 行为库（IT&E、质量-多样性 QD、贝叶斯优化）; R4 自建模 / 自诊断; R5 少样本策略搜索 / 元学习 / 模型基 RL; R6 硬件层面的冗余、模块化、可重构、软体; R7 机械臂 FDI / FTC（含 AI、数字孪生）; R8 韧性的定义与度量
N4 安全 RL 与运行时保证:
  S1 约束 MDP / 拉格朗日; S2 安全探索 / 风险敏感准则; S3 安全滤波器（CBF、HJ 可达性、预测安全滤波器）; S4 Simplex / 备份策略 / 运行时保证（监控器 + 已验证的回退控制器）; S5 学习不确定动力学 + 鲁棒 / 自适应控制（GP-MPC 等）; S6 认证、验证与基准
N5 不确定性 / OOD / 失败预测:
  U1 认知 vs 偶然不确定性的区分; U2 集成、贝叶斯、dropout 等估计方法; U3 输入层 OOD 检测; U4 系统级 / 任务相关 OOD（看对闭环后果的影响）; U5 运行时监控 + 回退; U6 OOD 数据回收与再训练（数据闭环）; U7 不确定性用于探索
N6 无人机 / 车辆容错（与 N1、N2 共用 id，只在这两类平台上出现的写 N6-NEW-xxx）

## Reply when finished
Card path(s); for each card a compact list: every field id + main-tree id used with one-line evidence; the 2–5 transferable ideas (one line each, with preconditions); the survey's legged-robot mention count; anything you could not verify.
