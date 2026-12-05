# -*- coding: utf-8 -*-
"""Single source of truth for the survey tree. Used by gen_tree.py."""

BRANCHES = {
    "A": "A 让仿真更像真机",
    "B": "B 让策略不怕差距",
    "C": "C 让策略会适应",
    "D": "D 出事时兜底",
    "E": "E 结构 先验 平台",
    "XB": "X 横向问题",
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

    "M8": ("M8 学习+模型基控制", "E", "M"),
    "M13": ("M13 运动先验 模仿", "E", "M"),
    "M15": ("M15 基础模型 大模型", "E", "M"),
    "M16": ("M16 轮足混合运动", "E", "M"),
    "M17": ("M17 感知运动", "E", "M"),
    "NI": ("运动平台持续扰动", "E", "M"),
    "L12": ("L12 轮足研究少", "E", "L"),
    "L12a": ("轮足鲁棒性系统评测", "E", "L"),
    "L7": ("L7 奖励 课程靠人工", "E", "L"),
    "L13": ("L13 黑箱 不可解释", "E", "L"),

    "L6": ("L6 评测不统一 无鲁棒性指标", "XB", "L"),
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
]

ROUNDS.append(dict(id="R10", year="2025-26", title="综述之后：2025–2026 一手论文核查", card="_post_survey_primary_papers.CN.md",
    new={"L10a", "M11F", "M12W", "L12a"},
    status={"L3": "part", "L10": "part", "L11": "part", "L12": "part", "L8": "part", "L17": "done",
            "L10a": "open", "M11F": "open", "M12W": "open", "L12a": "open"},
    star={"M11F", "M12W"}))
