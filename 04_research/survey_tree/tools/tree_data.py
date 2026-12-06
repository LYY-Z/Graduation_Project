# -*- coding: utf-8 -*-
"""Single source of truth for the survey tree. Used by gen_tree.py."""

BRANCHES = {
    "A": "A 让仿真更像真机",
    "B": "B 让策略不怕差距",
    "C": "C 让策略会适应",
    "D": "D 出事时兜底",
    "E": "E 结构 先验 平台",
    "XB": "X 横向问题",
    "NB": "NB 邻近领域可借鉴",
}

# id: (short label, branch, kind)  kind: M = method family, L = limitation
NODES = {
    "M2": ("M2 系统辨识 执行器建模", "A", "M"),
    "SD": ("系统设计 低增益 观测选择", "A", "M"),
    "DS": ("可微仿真", "A", "M"),
    "SBI": ("仿真参数后验推断 SBI", "A", "M"),
    "DA": ("域适应 视觉特征对齐", "A", "M"),
    "L1": ("L1 sim2real 差距", "A", "L"),
    "L1a": ("四足盲走零样本上真机", "A", "L"),
    "L14": ("L14 仿真本身局限 接触 软地形", "A", "L"),

    "M1": ("M1 域随机化", "B", "M"),
    "M3": ("M3 鲁棒 对抗 RL", "B", "M"),
    "CU": ("课程学习 逐步加扰动", "B", "M"),
    "REG": ("策略平滑正则", "B", "M"),
    "L2": ("L2 DR 保守 范围靠人定", "B", "L"),

    "M4": ("M4 教师-学生 隐式适应", "C", "M"),
    "M5": ("M5 元学习 上下文适应", "C", "M"),
    "M6": ("M6 显式参数估计", "C", "M"),
    "M7": ("M7 真机训练 持续学习", "C", "M"),
    "M14": ("M14 世界模型", "C", "M"),
    "L3": ("L3 OOD 外推差", "C", "L"),
    "L8": ("L8 部署中持续适应 突变 漂移", "C", "L"),
    "L8a": ("训练范围内参数变化的在线适应", "C", "L"),
    "L15": ("L15 多因素同时变化 复合故障", "C", "L"),
    "L21": ("无激励时辨识不出 静止时估计漂移", "C", "L"),  # added R13
    "L4": ("L4 样本贵 真机数据贵", "C", "L"),

    "M9": ("M9 安全 约束 复位 回退", "D", "M"),
    "M10": ("M10 不确定性 OOD 检测", "D", "M"),
    "M11": ("M11 跌倒 推扰恢复", "D", "M"),
    "M12": ("M12 执行器故障容错", "D", "M"),
    "L5": ("L5 无安全 稳定保证", "D", "L"),
    "L9": ("L9 真机试错风险 复位 损耗", "D", "L"),
    "L10": ("L10 不知估计是否可信", "D", "L"),
    "L11": ("L11 多技能整合 恢复接回", "D", "L"),
    "L16": ("足式单执行器故障后继续走", "D", "L"),
    "L17": ("四足跌倒后起身", "D", "L"),
    "L10a": ("自信地估错 原因误判", "D", "L"),
    "M11F": ("故障下恢复与容错统一", "D", "L"),
    "M12W": ("轮足执行器故障容错", "D", "L"),
    "L19": ("感知失效 本体感知回退", "D", "L"),  # added R12 (2026-12-06, Kurniawan 2026)
    # added R13 (2026-12-07): thin-branch surveys + primary papers for the two new leads
    "L10b": ("何时信任适应 何时退回鲁棒 适应可能比不适应差", "D", "L"),
    "L10c": ("动力学层 OOD 与时序检测 关系变了", "D", "L"),

    "M8": ("M8 学习+模型基控制", "E", "M"),
    "M13": ("M13 运动先验 模仿", "E", "M"),
    "M15": ("M15 基础模型 大模型", "E", "M"),
    "M16": ("M16 轮足混合运动", "E", "M"),
    "M17": ("M17 感知运动", "E", "M"),
    "NI": ("运动平台持续扰动", "E", "M"),
    "L12": ("L12 轮足研究少", "E", "L"),
    "L12a": ("轮足鲁棒性系统评测", "E", "L"),
    "L12b": ("轮足边走边转 偏航交付不足 组合指令少评测", "E", "L"),  # added R13 (student lead 1)
    "L12c": ("零指令站立 姿态保持 轮子蠕动", "E", "L"),  # added R13 (student lead 4)
    "L7": ("L7 奖励 课程靠人工", "E", "L"),
    "L13": ("L13 黑箱 不可解释", "E", "L"),

    "L6": ("L6 评测不统一 无鲁棒性指标", "XB", "L"),

    # ---- NB: ideas from neighbouring fields (round R11). For NB idea nodes (kind L) the status means
    # TRANSFER status into learned legged / wheeled-legged locomotion, NOT whether the problem is solved:
    # open = 检索未见, part = 部分迁移, done = 已进入学习型足式（轮足仍未见）. Evidence: _neighbor_transfer_check.CN.md
    "N1F": ("N1 容错控制 被动 主动 FDI", "NB", "M"),
    "N2A": ("N2 控制分配 过驱动系统", "NB", "M"),
    "N3R": ("N3 冗余与损伤恢复 试错 行为库", "NB", "M"),
    "N4S": ("N4 安全 RL 安全滤波 Simplex", "NB", "M"),
    "N5U": ("N5 不确定性 系统级 OOD", "NB", "M"),
    "NT5": ("可达力集 事先判断哪些故障可补偿", "NB", "L"),
    "NT7": ("异类执行器互替 轮顶腿 功能冗余", "NB", "L"),
    "NT3": ("分配层分离 故障只改分配层", "NB", "L"),
    "NT17": ("对误诊和检测延迟鲁棒 被动转主动", "NB", "L"),
    "NT10": ("可诊断性 电机失效与低摩擦能否区分", "NB", "L"),
    "NT9": ("主动诊断 探测动作", "NB", "L"),
    "NT6": ("故障后降级 命令按剩余能力收缩", "NB", "L"),
    "NT4": ("执行器效率连续估计", "NB", "L"),
    "NT18": ("统一容错评测 降级曲线 功能范围", "NB", "L"),
    "NT15": ("看闭环后果的 OOD 监控", "NB", "L"),
    "NT16": ("认知与偶然不确定性分离", "NB", "L"),
    "NT8": ("多模型概率加权切换 MMAE", "NB", "L"),
    "NT11": ("行为库试错 QD IT&E", "NB", "L"),
    "NT13": ("Simplex 备份控制器", "NB", "L"),
    "NT14": ("CBF HJ 安全滤波", "NB", "L"),
}

# which open node of the main tree each NB idea could help close (used in details / 05 file)
NB_CLOSES = {
    "NT5": ["M12W", "L15", "L12a"], "NT7": ["M12W"], "NT3": ["M12W", "L15"], "NT17": ["L10a", "L10"],
    "NT10": ["L10a", "L15"], "NT9": ["L10a"], "NT6": ["M12W", "M11F", "L5"], "NT4": ["L8", "L10"],
    "NT18": ["L6", "L12a"], "NT15": ["L10", "L3"], "NT16": ["L10a"], "NT8": ["L15", "L10"],
    "NT11": ["L9", "L3"], "NT13": ["L5", "L9", "M11F"], "NT14": ["L5"],
}

# Each round: id, title, card, new (set of node ids first appearing), status (dict L-id -> 'open'|'part'|'done'),
# star (set of node ids named as future direction in this round), silent (node ids this survey does not discuss)
ROUNDS = [
    dict(id="R1", year="2020", title="Zhao 等 2020 sim-to-real 综述", card="cards/2020_zhao_sim2real.CN.md",
         new={"M1", "M2", "M3", "M5", "M7", "M13", "M17", "DA", "L1", "L2", "L3", "L4", "L5", "L6", "L8", "L9", "L14"},
         status={"L1": "open", "L2": "open", "L3": "open", "L4": "open", "L5": "open", "L6": "open", "L8": "open", "L9": "open", "L14": "open"},
         star={"M1", "DA", "M7", "L2"}),
    dict(id="R2", year="2021", title="Ibarz 等 2021 IJRR", card="cards/2021_ibarz_howtotrain.CN.md",
         new={"M4", "M6", "M8", "M9", "M10", "M11", "M14", "L7", "L10"},
         status={"L1": "part", "L7": "open", "L10": "open"},
         star={"M5", "M7", "M10"}),
    dict(id="R3", year="2022", title="Moos 等 2022 鲁棒 RL 综述", card="cards/2022_moos_robustRL.CN.md",
         new={"L15"}, status={"L15": "open"}, star={"L6", "M3"}),
    dict(id="R4", year="2023", title="Beck 等 2023 元强化学习综述", card="cards/2023_beck_metarl.CN.md",
         new={"L13"}, status={"L13": "open"}, star={"M5", "M10", "L3", "L6"}),
    dict(id="R5", year="2024", title="Ha 等 2024 IJRR 足式学习综述", card="cards/2024_ha_legged.CN.md",
         new={"M15", "M16", "SD", "CU", "DS", "L11", "L12", "L1a", "L8a"},
         status={"L11": "open", "L12": "open", "L1a": "done", "L8a": "done"}, star={"M9", "M16", "M15", "DS", "L5", "L12"}),
    dict(id="R6", year="2024", title="Tang 等 2024 Annual Review 真机 DRL", card="cards/2024_tang_realworld_drl.CN.md",
         new={"L17"}, status={"L2": "part", "L17": "part"}, star={"M9", "M11", "M7", "L6", "M15", "L9"}),
    dict(id="R7", year="2025", title="Gu 等 2025 人形综述", card="cards/2025_gu_humanoid.CN.md",
         new=set(), status={}, star={"M14", "M11", "M8", "L6", "L5"}),
    dict(id="R8", year="2026", title="Aljalbout 等 2026 Annual Review 现实差距", card="cards/2026_aljalbout_realitygap.CN.md",
         new={"SBI", "REG"}, status={}, star={"SBI", "M14", "DS", "L6"}),
    dict(id="R9", year="2026", title="2026 足式补充 Frontiers 四足综述 + 非惯性环境综述", card="cards/2026_frontiers_quadruped.CN.md",
         new={"M12", "NI", "L16"}, status={"L16": "done"}, star={"M12", "L15", "L11", "M5", "M7", "M10"}),
    # added 2026-12-06: the top-group 2026 legged review that R9 could not find (appended section in 02, after R10)
    dict(id="R9c", year="2026", title="Frey 等 2026 Science Robotics 足式综述（ETH）", card="cards/2026_frey_legged_scirob.CN.md",
         new=set(), status={}, star={"M9", "L5", "M14", "L14", "L1", "M15"}),
]

ROUNDS.append(dict(id="R10", year="2025-26", title="综述之后：2025–2026 一手论文核查", card="_post_survey_primary_papers.CN.md",
    new={"L10a", "M11F", "M12W", "L12a"},
    status={"L3": "part", "L10": "part", "L11": "part", "L12": "part", "L8": "part", "L17": "done",
            "L10a": "open", "M11F": "open", "M12W": "open", "L12a": "open"},
    star={"M11F", "M12W"}))

# R11 is not a year in the chain: it is a side round that reads neighbouring-field surveys (05_neighbor_fields.CN.md).
ROUNDS.append(dict(id="R11", year="邻近领域", title="邻近领域综述 19 篇：容错控制 控制分配 冗余恢复 安全 RL OOD 无人机与车辆",
    card="05_neighbor_fields.CN.md",
    new={"N1F", "N2A", "N3R", "N4S", "N5U", "NT5", "NT7", "NT3", "NT17", "NT10", "NT9", "NT6", "NT4", "NT18",
         "NT15", "NT16", "NT8", "NT11", "NT13", "NT14"},
    status={"NT5": "open", "NT7": "open", "NT3": "open", "NT17": "open", "NT10": "open", "NT9": "open",
            "NT6": "part", "NT4": "part", "NT18": "part", "NT15": "part", "NT16": "open", "NT8": "part",
            "NT11": "part", "NT13": "done", "NT14": "done"},
    star={"NT9", "NT18", "NT15", "NT5"}))

# R12 is also a side round: full texts downloaded by the student on 2026-12-06 (22 PDFs: Bjelonic 2022 wheeled-legged survey,
# 3 legged/humanoid 2026 surveys, Frey official version, 12 neighbouring-field surveys/book, 4 primary papers).
# No colour changes were justified by the full texts (see 02 R12 for the reasons); it adds one node (L19) and stars.
ROUNDS.append(dict(id="R12", year="全文补读", title="2026-12-06 全文补读 22 个 PDF：轮足综述 2026 足式与人形综述 容错与分配经典 三篇最近的一手论文",
    card="06_fulltext_update_2026-12-06.CN.md",
    new={"L19"},
    status={"L19": "part"},
    star={"L15", "L6", "L12", "M16", "M11", "L19", "NT17", "NT10"}))

# R13 is a side round (2026-12-07): surveys for the branches that were thin for the NON-fault candidate gaps
# (wheeled-legged, DR vs adaptation / SysID, runtime assurance, OOD for RL, meta/in-context RL, robust-RL benchmarks),
# plus primary papers found by the gap "solution map" agents for the two new leads (turning, standing still).
# Evidence: 02 R13 section and 04_research/novelty/gap_solution_map_2026-12-07.CN.md. No existing colour changes.
ROUNDS.append(dict(id="R13", year="补薄处", title="2026-12-07 补薄处：轮足 sim2real 与适应 运行时保证 RL 的 OOD 元 RL 鲁棒 RL 基准 + 两条新线索",
    card="../novelty/gap_solution_map_2026-12-07.CN.md",
    new={"L10b", "L10c", "L21", "L12b", "L12c"},
    status={"L10b": "part", "L10c": "part", "L21": "open", "L12b": "open", "L12c": "part"},
    star={"L10b", "L10c", "L15", "L2", "NT13", "NT15", "L3", "L8", "L12a"}))
