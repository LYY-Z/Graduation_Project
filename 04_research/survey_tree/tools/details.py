# -*- coding: utf-8 -*-
# Node details for the HTML tree. Quotes are copied from the reading cards, all of which passed the verbatim check
# against the survey full text (verify_quotes.py). Primary-paper facts come from _post_survey_primary_papers.CN.md
# and earlier repo checks; marks: 已核 = arXiv/venue page opened in this or an earlier repo check, 未核 = abstract/snippet only.

ZHAO = "Zhao 等 2020（SSCI）"; IBARZ = "Ibarz 等 2021（IJRR）"; MOOS = "Moos 等 2022（MAKE）"; BECK = "Beck 等 2023/2025（FnT ML）"
HA = "Ha 等 2024/2025（IJRR）"; TANG = "Tang 等 2024/2025（Annu. Rev.）"; GU = "Gu 等 2025（人形综述）"
ALJ = "Aljalbout 等 2025/2026（Annu. Rev.）"; FRO = "Wu 等 2026（Front. Neurorobot.）"; NONI = "Chang 等 2026（arXiv 预印本）"

FREY = "Frey 等 2026（Sci. Robot.）"
# neighbouring-field surveys (R11); quotes copied from cards/N*.CN.md, all passed verify_quotes.py
ABB = "Abbaspour 等 2020（Electronics）"; SHE = "Sheikhi 等 2026（Annu. Rev. CRAS）"; KHAN = "Khan 等 2025（AI Review）"
BLA = "Blaha 等 2023（Actuators）"; STO = "Stolte 2021（arXiv 预印本）"; FOU = "Fourlas & Karras 2021（Machines）"
MILZ = "Milz & Looye 2026（arXiv，受邀 Prog. Aerosp. Sci.）"; CHA = "Chatzilygeroudis 等 2020（T-RO）"; ZHA = "Zhang 等 2017（Robotics）"
BRU = "Brunke 等 2022（Annu. Rev. CRAS）"; HSU = "Hsu 等 2024（Annu. Rev. CRAS）"; GAR = "García & Fernández 2015（JMLR）"
WANG = "Wang 等 2026（arXiv 预印本）"; SIN = "Sinha 等 2022（arXiv 预印本）"; LOC = "Lockwood & Si 2022（AIIDE）"
NFC = "Wan 等 2026 No Free Checker（arXiv 预印本）"; PAI = "Gao 等 2026 Physical AI（arXiv 预印本）"; ZHE = "Zheng 等 2026（Annu. Rev. Control）"

def q(text, src): return {"q": text, "src": src}
def p(title, venue, link, mark): return {"t": title, "v": venue, "l": link, "m": mark}

DETAILS = {
 # ---------- methods (short)
 "M1": {"what": "训练时随机改仿真参数（质量、摩擦、电机强度、延迟），让策略见过足够多的情况。",
        "papers": [p("Sim-to-real: Learning agile locomotion for quadruped robots", "RSS 2018", "https://arxiv.org/abs/1804.10332", "综述引用")]},
 "M2": {"what": "把仿真校准得更像真机，尤其是执行器（电机）模型和延迟。",
        "papers": [p("Learning agile and dynamic motor skills for legged robots", "Sci. Robot. 2019", "https://doi.org/10.1126/scirobotics.aau5872", "综述引用"),
                   p("PACE（执行器辨识）", "IJRR 2026（arXiv 自述）", "https://arxiv.org/abs/2509.06342", "已核 arXiv 记录"),
                   p("ASAP", "RSS 2025", "https://arxiv.org/abs/2502.01143", "已核 arXiv 记录")]},
 "M3": {"what": "按最坏情况训练，或让一个对手专门施加干扰（min-max）。", "papers": []},
 "M4": {"what": "教师看真实参数，学生从运动历史猜一个隐变量；部署时用学生。足式最主流的适应方法。",
        "papers": [p("Learning quadrupedal locomotion over challenging terrain", "Sci. Robot. 2020", "https://doi.org/10.1126/scirobotics.abc5986", "综述引用"),
                   p("RMA: Rapid motor adaptation for legged robots", "RSS 2021", "https://arxiv.org/abs/2107.04034", "综述引用")]},
 "M5": {"what": "学会快速适应：元学习、循环网络、长上下文。",
        "papers": [p("LocoFormer", "CoRL 2025", "https://arxiv.org/abs/2509.23745", "已核 arXiv 页")]},
 "M6": {"what": "直接估计摩擦、质量、速度等物理量，再喂给策略。", "papers": []},
 "M7": {"what": "在真机上训练或微调，长期持续学习。", "papers": [p("SimDist", "RSS 2026", "https://arxiv.org/abs/2603.15759", "已核 arXiv 记录")]},
 "M8": {"what": "学习与 MPC、WBC 等模型基控制结合，或学残差。", "papers": []},
 "M9": {"what": "约束 RL、安全滤波器、自动复位、出事时回退到保守策略。",
        "papers": [p("CBF-RL", "ICRA 2026（arXiv 自述）", "https://arxiv.org/abs/2510.14959", "已核 arXiv 记录")]},
 "M10": {"what": "估计我对自己的判断有多大把握；没见过的情况要能发现。",
        "papers": [p("GRAM", "RA-L 2026", "https://arxiv.org/abs/2412.04323", "已核"),
                   p("PROOF", "CoRL 2026（arXiv comment）", "https://arxiv.org/abs/2611.18305", "已核 arXiv 页")]},
 "M11": {"what": "被推后站稳、摔倒后起身。", "papers": [p("FR-Net", "RA-L 2025", "https://arxiv.org/abs/2509.11504", "已核 arXiv 记录")]},
 "M12": {"what": "电机坏了、锁死、变弱时继续运动。",
        "papers": [p("DreamFLEX", "ICRA 2025", "https://arxiv.org/abs/2502.05817", "已核 arXiv 记录"),
                   p("Learning Fault-Tolerant Locomotion with Adaptive Gait Timing", "IROS 2026（arXiv comment）", "https://arxiv.org/abs/2608.07328", "已核 PDF 全文")]},
 "M13": {"what": "用动物或参考动作做先验，减少奖励设计。", "papers": []},
 "M14": {"what": "学一个动力学模型，用来规划、训练或适应。", "papers": []},
 "M15": {"what": "大模型、跨形态大策略、VLA。", "papers": [p("Towards Embodiment Scaling Laws in Robot Locomotion", "CoRL 2025", "https://arxiv.org/abs/2505.05753", "已核 arXiv 记录")]},
 "M16": {"what": "腿端带轮，可走可滚。", "papers": [p("Learning robust autonomous navigation and locomotion for wheeled-legged robots", "Sci. Robot. 2024", "https://arxiv.org/abs/2405.01792", "已核 arXiv 记录")]},
 "M17": {"what": "用高程图、深度、RGB 看地形。", "papers": []},
 "SD": {"what": "Ha 等 §5.1：奖励正则、低 PD 增益、观测选择这类设计本身就能帮助上真机。", "papers": []},
 "CU": {"what": "Ha 等 §4.2：逐步加大扰动和随机性。", "papers": []},
 "DS": {"what": "可微仿真：样本效率高，但接触导致局部最优。", "papers": []},
 "SBI": {"what": "Aljalbout 等 §6.4：推断仿真参数的后验分布。", "papers": []},
 "DA": {"what": "Zhao 等 §III-D：把仿真和真实的图像特征对齐，主要用于视觉。", "papers": []},
 "REG": {"what": "Aljalbout 等 §4.2.3：动作平滑、Lipschitz 正则。", "papers": []},
 "NI": {"what": "船、车等运动平台上的持续扰动（不同于一次性推力）。",
        "quotes": [q("Unlike impulsive disturbances such as external pushes, non-inertial effects are persistent and continuously challenge balance.", NONI + " §I-B p2")]},

 # ---------- limitations
 "L1": {"what": "仿真和真机总有差距，最大来源是执行器（电机）。",
   "quotes": [q("A dominant source of modeling errors comes from the actuator dynamics.", HA + " §5.2 p12"),
              q("This makes the sim-to-real gap the Achilles' heel of RL, significantly dampening its initial promise.", GU + " §VII-A p21"),
              q("there are no perfect simulators, and therefore there is always a difference from the real world, which we call reality gap.", ALJ + " §1 p2")],
   "solved": "腿部电机的离线辨识已成熟（PACE、ASAP、Hwangbo 2019）；电机随温度老化漂移、接触、轮电机仍开放。",
   "papers": [p("PACE", "IJRR 2026（arXiv 自述）", "https://arxiv.org/abs/2509.06342", "已核 arXiv 记录")],
   "disagree": "Tang 等认为四足运动是 DRL 最成熟的领域；Gu 等称差距是 RL 的阿喀琉斯之踵；Aljalbout 等认为差距永远存在，但策略足够鲁棒就能迁移。三者说的平台不同（四足 / 人形 / 全机器人）。"},
 "L1a": {"what": "仿真训练的四足盲走策略不加真机训练直接上真机。",
   "quotes": [q("The main challenge lies in the sim-to-real gap in quadrupeds' intrinsic dynamics.", TANG + " §4.1.1 p6")],
   "solved": "已解决：执行器网络 + 域随机化 + 教师-学生（Hwangbo 2019、Lee 2020、RMA 2021，均为 Ha 等引用）。Tang 等把四足运动列为最成熟的应用。"},
 "L2": {"what": "域随机化 / 鲁棒方法：范围靠人定，范围大了策略保守。",
   "quotes": [q("The worst-case analysis is prone to produce overly conservative policies that achieve only mediocre performance across all possible model parameters in exchange for increasing the worst-case performance", MOOS + " §3.1 p18"),
              q("While DR is straightforward to set up, policy training is sensitive to the parameter randomization range", GU + " §VII-A3 p20")],
   "solved": "部分：自动域随机化、用大模型自动配置随机化（DrEureka，Tang 等引用）。GRAM 一类方法用适应 + 回退缓解保守。"},
 "L3": {"what": "遇到训练没见过的情况（OOD）会失败，而且自适应方法会很自信地估错。",
   "quotes": [q("the real world will hopefully fall into one of these environments, hence the policy will work in the real world.", HA + " §5.3 p13"),
              q("In the case where a novel task cannot be represented using the task representations learned during meta-training, task inference methods fail", BECK + " §3.3 p56"),
              q("if the meta-testing task distribution is sufficiently dissimilar to the meta-training task distribution, then any sort of meta-learning can be catastrophic", BECK + " §6.1 p114")],
   "solved": "部分：GRAM（RA-L 2026）用认知不确定性在 OOD 时退回鲁棒；PROOF（CoRL 2026）做视觉 OOD 退回。",
   "papers": [p("GRAM", "RA-L 2026", "https://arxiv.org/abs/2412.04323", "已核"), p("PROOF", "CoRL 2026", "https://arxiv.org/abs/2611.18305", "已核 arXiv 页")]},
 "L4": {"what": "仿真要海量样本，真机数据又贵又慢。",
   "quotes": [q("Deep RL often needs tens of millions of data samples to learn meaningful locomotion gaits, which can take months of data collection on the robot.", IBARZ + " §3.3 p6"),
              q("training sophisticated behaviors in simulation can still take billions of steps, and fine-tuning on real hardware is extremely limited by time and wear.", FRO + " §6.4 p23")]},
 "L5": {"what": "学到的神经网络策略没有形式化的安全或稳定性证明。",
   "quotes": [q("With the extension to high dimensional problems with non-linear function approximation, these guarantees are mostly invalid.", MOOS + " §4.2 p35"),
              q("However, their application to locomotion has been limited Kim et al. (2023b); He et al. (2024).", HA + " §8.4 p16"),
              q("Still, RL lacks formal guarantees and explicit treatment of robot-platform coupling.", NONI + " §III-C5 p10"),
              q("In general, verifying and certifying the safety of control policies for legged robots remains an open problem.", FREY + " Locomotion p5（作者版页码）")],
   "solved": "形式化认证仍开放；工程上的安全滤波器在增加（CBF-RL，ICRA 2026；ContractionPPO，RA-L，四足里唯一见到带稳定性证书的）。",
   "papers": [p("ContractionPPO", "RA-L（检索记录）", "https://arxiv.org/abs/2603.19632", "已核 arXiv 记录")]},
 "L6": {"what": "没有统一的鲁棒性评测：各论文扰动、指标、协议都不同。",
   "quotes": [q("First, no coherent baseline exists for comparing different robust RL methods. Most research is benchmarked against non-robust methods.", MOOS + " §4.2 p35"),
              q("This highlights the need for standard evaluation protocols and benchmarks for real-world performance.", TANG + " §5 p28"),
              q("two policies with the same success rate might differ significantly in robustness, and some of the failure modes can be critical in real-world deployment.", ALJ + " §5.2 p20"),
              q("a major bottleneck for researchers is the lack of standardized, shared benchmarks and practices. Most sim-to-real studies rely on customized hardware, making systematic comparison difficult", FREY + " Data and Simulations p8（作者版页码）")],
   "solved": "仍开放。最接近的是 RoboGauge（RSS 2026，sim-to-real 可预测性，不是扰动 / OOD 套件）。",
   "papers": [p("RoboGauge", "RSS 2026（arXiv comment）", "https://arxiv.org/abs/2602.00678", "已核 arXiv 记录")]},
 "L7": {"what": "奖励和课程要人工反复调。",
   "quotes": [q("One major issue of current DRL algorithms is their need for heavy reward shaping for each skill and the lack of transfer of knowledge between skills.", HA + " §8 p15"),
              q("designed with heavy engineering efforts, particularly in locomotion and navigation (Table 2)", TANG + " §5 p27")]},
 "L8": {"what": "部署后环境或机器人本身会变（突变、老化、漂移），策略要跟着变。",
   "quotes": [q("In extreme cases of locomotion, a learned policy can stop working after merely a few weeks due to significant robot dynamic changes.", IBARZ + " §4.7.3 p13"),
              q("Learning in a non-stationary problem is an open area of research extending beyond online meta-RL.", BECK + " §6.2 p116"),
              q("While domain randomization and related techniques have enabled zero-shot sim-to-real transfers for basic locomotion, the gap widens when it comes to more complex behaviors and changing environments.", FRO + " §6.1 p22")],
   "solved": "部分：长上下文在线适应（LocoFormer，CoRL 2025）、真机适应（SimDist，RSS 2026）。运行中突变的评测和真机微调的安全仍弱。"},
 "L8a": {"what": "负载、摩擦等在训练范围内变化时，策略在线自动调整。",
   "quotes": [q("accurately measuring or estimating factors like payload weight or friction coefficient is nearly impossible, but crucial for the policy to be robust or adaptive.", HA + " §4.4 p11")],
   "solved": "已解决（训练范围内）：教师-学生隐式适应（RMA、Lee 2020），Ha 等称其为近年最流行的方法类别之一。"},
 "L9": {"what": "真机试错会摔、会坏，要人复位；反复摔倒的硬件损耗很少被报告。",
   "quotes": [q("safety becomes a more important issue, especially for legged robots, because their underactuated base makes them vulnerable to falls and reliable mechanisms do not exist for resetting to a known initial state to begin every new episode.", HA + " §3.1.2 p7"),
              q("To date, human-in-the-loop learning (for resets and safety) is currently the only alternative (92), leaving automated real-world learning a desirable future capability.", TANG + " §5 p26"),
              q("repeated-fall statistics, actuator temperature, motor-current history, and post-impact degradation are still reported less consistently than recovery success rate or recovery time", FRO + " §4.2.3 p17")]},
 "L10": {"what": "策略不知道自己的估计可不可信。",
   "quotes": [q("Acquiring accurate uncertainty estimates when using neural network models is particularly challenging, though there has been some success on physical robots", IBARZ + " §4.6 p12"),
              q("Ideally, OOD methods make use of their inductive bias where possible, and fail gracefully (e.g., defaulting to an engineered learning algorithm), where it is not possible.", BECK + " §6.1 p114")],
   "solved": "部分：GRAM（单一标量的认知不确定性，整体退回）；PROOF（视觉）。按物理来源分开判断、以及不确定性不升高的自信误判，检索未见。"},
 "L10a": {"what": "模型对没见过的变化给出看似合理、其实错误的解释（例如把重负载解释成电机变弱），不确定性也不升高。",
   "quotes": [], "solved": "综述均未提及。一手论文检索（截至 2026-12-05）未见学习型运动工作测过这种误判。属于证据缺失型空白，置信度中等。"},
 "L11": {"what": "走、跑、起身、操作各练各的，恢复技能难以自然接回正常运动。",
   "quotes": [q("Many of today's controllers are specialized, one for walking, one for recovery, one for manipulation, etc.", FRO + " §6.3 p23"),
              q("However, hierarchical RL has scalability issues", GU + " §VII-F p25")],
   "solved": "部分：人形已有一体化策略（UniReLo，预印本）；轮足 MUJICA（ICRA 2026）靠技能选择器；四足一体化只见仿真。",
   "papers": [p("MUJICA", "ICRA 2026（仓库记录）", "https://arxiv.org/abs/2605.13058", "已核 arXiv 记录")]},
 "L12": {"what": "轮足（腿端带轮）的学习控制研究起步晚。",
   "quotes": [q("While this research field is still very young, recent studies have explored training locomotion policies in an end-to-end manner using DRL.", HA + " §8.5 p16"),
              q("Exploring hybrid locomotion modalities is another interesting aspect that needs more research (Sec. 8.5).", HA + " §8 p15")],
   "solved": "部分：基本走-驶运动已有 Sci. Robot. 2024、多篇 RA-L 2026（FLORES、AWARE、RAIWAY）。",
   "papers": [p("FLORES", "RA-L 2026", "https://arxiv.org/abs/2507.22345", "已核 arXiv 记录")]},
 "L12a": {"what": "轮足在负载、推扰、打滑、故障下的系统评测。", "quotes": [],
   "solved": "综述未提。一手论文：2025–26 会议中轮足 × sim2real / 安全 / 学习型状态估计均为 0 篇（仓库 venue 统计）；负载、推扰、打滑、故障评测几乎没有。"},
 "L13": {"what": "策略是黑箱，难解释、难认证。",
   "quotes": [q("Meta-RL replaces engineering effort and domain expertise with computation, and in doing so, trades-off interpretability for performance.", BECK + " §6.4 p120")]},
 "L14": {"what": "仿真器本身算不准接触、软地形。",
   "quotes": [q("it is quite challenging to simulate deformable terrains or those with complicated shapes, which often involves prohibitively expensive finite-element methods.", HA + " §5.2 p12"),
              q("physics engines are constrained by real-time requirements and continue to face challenges in accurately solving contact dynamics.", GU + " §VII-A3 p20"),
              q("Many situations are still beyond the reach of current simulators, for instance, entanglement of feet in vegetation, locomotion on deformable terrain, or the presence of semantically rich, cluttered environments.", FREY + " Data and Simulations p7（作者版页码）")]},
 "L15": {"what": "现实中常是多种变化同时出现（负载 + 摩擦 + 故障），而研究几乎都一次只测一种。",
   "quotes": [q("Recent experiments mainly center around variations of a few physical parameters of the environments. However, realistic problems are rarely restricted to variations of single parameters.", MOOS + " §4.2 p35"),
              q("While current systems can handle single-point failures quite well, handling multiple simultaneous faults or more subtle degradations remains an area of active research.", FRO + " §5.2 p21")],
   "solved": "仍开放。DMCM（CoRL 2025）、REA（预印本）按因素分开表示，但没测组合和误判；一篇 2026 负结果显示按因素监督不能得到可分离表示。",
   "papers": [p("DMCM", "CoRL 2025", "https://arxiv.org/abs/2509.01297", "已核 arXiv 记录"), p("REA", "预印本", "https://arxiv.org/abs/2608.01506", "已核 arXiv 记录")]},
 "L16": {"what": "四足单个电机失效、锁死后仍能走。",
   "quotes": [q("While current systems can handle single-point failures quite well, handling multiple simultaneous faults or more subtle degradations remains an area of active research.", FRO + " §5.2 p21")],
   "solved": "已解决（足式）：FT-Net（RA-L 2023）、RJM（ICRA 2024）、DreamFLEX（ICRA 2025）、Kyon（IROS 2026）等。",
   "papers": [p("DreamFLEX", "ICRA 2025", "https://arxiv.org/abs/2502.05817", "已核 arXiv 记录")]},
 "L17": {"what": "四足摔倒后自己站起来。",
   "quotes": [q("However, both jumping and fall recovery have only been validated on flat surfaces so far.", TANG + " §4.1.1 p8")],
   "solved": "已解决（能起身，含复杂地形）：FR-Net（RA-L 2025）。起身后接回运动见 L11。",
   "disagree": "Tang 等（2024）说只在平地验证；Wu 等（2026）把跌倒恢复列为覆盖最好的方向。差别来自时间：中间出现了复杂地形起身的工作。"},
 "M11F": {"what": "电机坏了的情况下摔倒后起身，并和容错行走统一成一个策略。",
   "quotes": [q("Future work includes integrating onboard perception for terrain reconstruction, learning unified fault-tolerant locomotion and fall-recovery policies, and exploring fault tolerance in hybrid wheeled-legged systems.", "Gravina 等 2026（IROS 2026，一手论文结论，仓库已核 PDF）")],
   "solved": "仍开放：综述均未提及；一手论文中被 Kyon 论文点名为未来工作。"},
 "M12W": {"what": "轮足机器人（如 Go2-W）的执行器故障容错。",
   "quotes": [q("Future work includes integrating onboard perception for terrain reconstruction, learning unified fault-tolerant locomotion and fall-recovery policies, and exploring fault tolerance in hybrid wheeled-legged systems.", "Gravina 等 2026（IROS 2026，一手论文结论，仓库已核 PDF）")],
   "solved": "仍开放：截至 2026-12-05 未见正式发表的轮足学习型执行器容错（置信度约 75%）。LocoFormer 在 Go2-W 上演示过锁轮，但属通用适应、无统计。注意抢发风险：IIT 已点名，CoRL 2026 有一篇只见标题的四足损伤感知论文。"},

 # ---------- NB: neighbouring fields (R11). status = transfer status, evidence in _neighbor_transfer_check.CN.md
 "N1F": {"what": "容错控制：被动容错（对预设故障集鲁棒）与主动容错（故障检测 / 隔离 FDI + 重构）。控制圈研究了 30 多年，理论成熟，多依赖准确模型。",
   "quotes": [q("passive FTC systems focus on the robustness of the system considering all the scenarios rather than the optimal performance for each scenario", ABB + " §3.1 p5")]},
 "N2A": {"what": "控制分配：上层算出想要的力 / 力矩，下层分给多个执行器；执行器坏了只改分配。航空、船舶、车辆中工业级成熟，前提是执行器作用近似线性、已知。",
   "quotes": [q("in road vehicle control, linear(ized) control allocation seems widely rejected [44,47] and most research focuses on nonlinear optimization using nonlinear tire models.", BLA + " §3.5 p9")]},
 "N3R": {"what": "冗余与损伤恢复：冗余机械臂的锁死 / 自由摆动关节、六足损伤后试错学习（IT&E、QD 行为库）、自建模。",
   "quotes": [q("IT&E [15] focused on a repertoire of forward walking gaits for a hexapod robot on flat ground, rather than on various surfaces (e.g., incline surface or stairs) or various directions [80]", CHA + " §VII-C p15")]},
 "N4S": {"what": "安全 RL 与运行时保证：约束 RL、CBF / HJ 安全滤波器、Simplex（监控器 + 已验证的备份控制器）。",
   "quotes": [q("The computation complexity and memory requirement of numerically solving Equation 9 for general nonlinear dynamics is exponential in the state dimension, which limits its applicability to systems with no more than six continuous state variables.", HSU + " §3.1 p10")]},
 "N5U": {"what": "不确定性与 OOD：认知 / 偶然不确定性、集成与 dropout、输入层 OOD 检测、看闭环后果的系统级 OOD 与失败预测。",
   "quotes": [q("However, such methods generally only apply to covariate shifts.", SIN + " §V.A p5")]},
 "NT5": {"what": "事先算出故障后执行器还能产生哪些力 / 力矩（可达集），据此判断哪些故障在物理上可补偿、哪些不可能。可解释轮足能力地图里'没练到'和'做不到'的区别。",
   "quotes": [q("any static inversion-based control allocation scheme is unable to exploit the full capabilities (the AMS) of a set of actuators due to not considering their limits.", BLA + " §4 p10"),
              q("investigating the limits would allow a statement under which conditions a fault-tolerant control approach fails.", STO + " §VII p11")],
   "solved": "学习型足式 / 轮足：检索未见。只有模型基足式：锁死关节容错步态（Yang & Kim 系列，未核）、健康状态下的可行力旋量多面体。前提：接触力要满足摩擦锥、准静态近似；动态步态允许短暂'不可行'，所以只能作为必要条件。可帮助关闭 M12W、L15、L12a。"},
 "NT7": {"what": "不同类型执行器互相顶替（车辆用驱动力差代替转向）；轮足中即'轮子顶替失效的腿关节'。",
   "quotes": [q("Of course, using wheel torques as backup steering mechanism influences the overall vehicle dynamics as these are strongly coupled with the dynamics of the steering system.", STO + " §V-D p10")],
   "solved": "学习型轮足：检索未见（非学习的轮腿车有：SherpaTT 抬起坏轮腿，未核）。概念在车辆领域成熟，所以新意不在概念，而在'学习型轮足策略自发出现并可被验证'。可帮助关闭 M12W。"},
 "NT3": {"what": "策略只出身体层面的指令（期望力 / 速度），由显式分配层分给 16 个执行器；故障后只改分配层。",
   "quotes": [q("Without detection of a fault, NDI has no means to compensate for either consequence.", MILZ + " §6.3.4 p33")],
   "solved": "学习型足式：检索未见（FT-WBC 只改姿态指令；Joint-Health-Aware RL 隐式分配）。前提很重：线性分配在依赖摩擦接触的系统里基本被放弃（Blaha §3.5），约束优化分配在 15 个以上执行器时难实时（Blaha 表 1），且仍需先检测到故障（Milz）。属于'没迁移有原因'。"},
 "NT17": {"what": "主动容错的老问题：诊断慢了或错了，补偿就会出错甚至失稳；混合方案先用被动鲁棒控制器兜底，等诊断可靠再切换。",
   "quotes": [q("False fault alarm and inaccurate fault measurement have a direct impact on the performance of the active FTC system. This inaccuracy will lead to a negative reaction to the fault and would even endanger the system stability.", ABB + " §3.2 p6"),
              q("the passive controller is used as a safe controller until a reliable controller based on the information received from the FDI unit is achieved.", ABB + " §3.2.5 p8")],
   "solved": "学习型足式：检索未见（DreamFLEX 用真值故障向量训练，未测误诊；FT-WBC、MoE 未见误诊实验）。在仿真里注入错误 / 延迟故障估计即可测，成本低。可帮助关闭 L10a、L10。"},
 "NT10": {"what": "仅凭本体感知，哪些故障之间、故障与环境变化之间在原理上能被区分（例如电机变弱 vs 低摩擦）。如果原理上分不开，'估错'就不是网络的错。",
   "quotes": [q("it is not possible to separate the individual contributions from the additive and multiplicative components", SHE + " §5.3 p23"),
              q("Calibration and condition inference are limited by observability: physical parameters cannot be reliably identified when they produce indistinguishable trajectories.", PAI + " §5.5.4 p37")],
   "solved": "学习型足式：检索未见。控制圈的形式化工具要线性模型；学习型可做经验版本（用特权信息训练的最强分类器能否分开）。可帮助关闭 L10a、L15。"},
 "NT9": {"what": "主动故障诊断：主动做一个小探测动作，让原本难以区分的故障变得可区分。",
   "quotes": [q("While most existing work has focused on passive fault diagnosis, where the system is monitored without intervention, a promising yet underexplored direction is active fault diagnosis.", SHE + " §1.2 p4"),
              q("A formidable challenge in active design is the inherent nonconvexity of the resulting optimization problems.", SHE + " Future Issues 1 p28")],
   "solved": "RL 时代足式：检索未见；只有 Bongard 2006 自建模四足（主动选动作细节未核）。探测动作本身必须不破坏平衡，先要做 NT10 才知道值不值得。"},
 "NT6": {"what": "故障后主动放弃次要目标（多旋翼丢桨后不管偏航、车辆降速），即按剩余能力收缩指令。",
   "quotes": [q("higher layers such as trajectory planning and decision making must adapt to the degradation as well.", STO + " §I 脚注 2 p1")],
   "solved": "部分：FT-WBC（CoRL 2026）把故障下不稳定的姿态请求改成可执行的；显式降低速度 / 放弃偏航跟踪的分级策略检索未见。需要先知道剩余能力（与 NT5 相连）。"},
 "NT4": {"what": "在线估计每个执行器还剩多少效率（0–1 连续值），而不只是'坏 / 没坏'。",
   "quotes": [q("Overall, researchers expect that there are more or less defined ways of how actuators degrade.", STO + " §III p6")],
   "solved": "部分：已发表的只有二值故障向量（DreamFLEX、RJM）；连续健康度估计只见 2026-10 仿真预印本（Joint-Health-Aware RL）。"},
 "NT18": {"what": "统一的容错评测：降级曲线、'方法能保证的功能范围 vs 应用需要的功能范围'、识别时间 + 恢复时间。",
   "quotes": [q("This would enable a comparison of the functional range that an approach can ensure with the functional range required by a specific application.", STO + " §VII p11"),
              q("Determining resilience measurement for different robots affected by different failures. A resilience measure approach would include failure identification and function recovery in terms of time and cost.", ZHA + " §5 p11")],
   "solved": "部分：各论文各报'存活率 vs 严重度'，没有统一指标或基准。可帮助关闭 L6、L12a。"},
 "NT15": {"what": "不只看输入是否少见，而看对闭环后果（会不会摔、会不会偏离任务）的影响来判断 OOD。",
   "quotes": [q("Assessing the functional uncertainty on the model's inputs is an important first step towards this goal, but is not sufficient to monitor the performance of the overall robotics stack.", SIN + " §V.A p5")],
   "solved": "部分：Agile But Safe 的可达-规避价值、CMP（CoRL 2026，足式移动操作）、人形可停性监控（预印本）；四足动力学 / 故障层面的闭环后果监控检索未见。"},
 "NT16": {"what": "把'没见过'（认知）和'本来就随机'（偶然）的不确定性分开，用不同方式处理。",
   "quotes": [q("It is important to acknowledge that the division of these uncertainties are not absolute but represent helpful context dependent heuristics", LOC + " p2")],
   "solved": "学习型足式适应中：检索未见（GRAM 只有认知不确定性单一标量）。综述本身提醒两者的划分不绝对，且 MC-dropout 等估计可能该报警时不报警。"},
 "NT8": {"what": "准备一组故障假设模型，按各自对数据的解释程度（似然）加权或切换控制器（MMAE / IMM）。",
   "quotes": [q("While priors can bootstrap policy search, they can also be misleading when a new task is encountered.", CHA + " §VII-B p15")],
   "solved": "部分：足式已有按诊断结果硬切换（Multi-Task AFTC，ICRA 2024）和 MoE；按似然加权的多模型控制检索未见（IMM 只用于状态估计）。"},
 "NT11": {"what": "离线生成大量行为（QD 行为库），损伤后在真机上试十来次、用贝叶斯优化挑最好的，不需要诊断。",
   "quotes": [q("BO scales badly with respect to the dimensionality of the policy space because modeling the objective function (i.e., the expected return) becomes exponentially harder when the dimension increases [71].", CHA + " §IV-A p7")],
   "solved": "部分：六足（Cully 2015）、A1 实机（URSA，CoRL 2025）；与 GPU 并行 RL 四足 / 轮足结合检索未见。需要真机试错与复位（L9）。"},
 "NT13": {"what": "监控器 + 已验证的备份控制器：学习策略要出事时切到备份。",
   "quotes": [q("If poorly constructed, the fallback policy will need to be used often", HSU + " §3.3.1 p12")],
   "solved": "已进入学习型足式：SeC-Learning（真机四足）、Agile But Safe（RSS 2024，学习型备份）。轮足未见。难点：故障发生后备份控制器自己的模型也失效。"},
 "NT14": {"what": "CBF / HJ 可达性安全滤波器修正 RL 策略的动作。",
   "quotes": [q("existing CBF synthesis approaches tend to only work for restricted dynamical system classes and suffer from scalability issues, especially faced with complex high-dimensional robotic systems in multi-agent environments.", HSU + " §3.2 p12")],
   "solved": "已进入学习型足式：Agile But Safe、One Filter to Deploy Them All（Go1）、CBF-RL（人形）。轮足只见按摩擦调速。故障下的滤波器检索未见。"},
}

# ---------- 2026-12-06 full-text batch (round R12). Quotes copied from cards written from the student's PDFs
# (cards/P_*, N*_2026_*, N1_2016_blanke, N2_2013_johansen ...); every quote passed verify_quotes.py against the
# ft1206 text and the editor spot-checked its PDF page.
FTWBC = "FT-WBC（arXiv 2606.24466v2；仓库记为 CoRL 2026 录用）"; MOE = "MoE-RL（arXiv 2606.25965v2，IIT）"
SGCPG = "SG-CPG（arXiv 2609.25687v1）"; ANER = "Aner 等 2026（Aerosp. Sci. Technol.）"; LIUW = "Liu 等 2026（Meas. Sci. Technol. 轮毂电机综述）"
BLK = "Blanke 等 2016（教材第 3 版）"; JOH = "Johansen & Fossen 2013（Automatica）"; NOUN = "Noun 等 2026（Annu. Rev. Control）"
YUJ = "Yu & Jiang 2015（Annu. Rev. Control）"; BJE = "Bjelonic 等 2022（CLAWAR，ETH）"; KUR = "Kurniawan 等 2026（IEEE RAM）"
GU26 = "Gu 等 2026（Sci. Robot. 人形）"; KHA = "Khalastchi & Kalech 2018（ACM CSUR）"

def _add(k, quotes=(), solved_append=None, papers=()):
    d = DETAILS.setdefault(k, {"what": "", "quotes": [], "papers": []})
    d.setdefault("quotes", []).extend(quotes)
    d.setdefault("papers", []).extend(papers)
    if solved_append:
        d["solved"] = (d.get("solved", "") + " ｜12-06 全文补读：" + solved_append).strip(" ｜")

_add("M12W", [q("First, it currently targets single-actuator failures and does not yet address concurrent multi-joint failures, where the possible fault combinations become high-dimensional.", FTWBC + " §6 p8"),
              q("There is a research gap for wheeled-legged robots. Most of the robots using actuated wheels do not consider the whole-body's dynamic model, including the wheels.", BJE + " p89（PDF 115）")],
     "三篇最近的学习型足式容错全文（FT-WBC、MoE、SG-CPG）都是普通 Go2，'wheel' 在 FT-WBC、SG-CPG 中 0 次，MoE 只在引言对比一句；都不利用异类执行器冗余。轮足综述（Bjelonic 2022）、RL 容错综述（Noun 2026）、机器人维护综述（Pillai 2026）都没有轮足故障内容。结论不变：仍开放。CoRL 2026 'Damage-Aware Quadruped Locomotion' 拿不到全文，仅按标题是普通四足，低权重风险。",
     [p("FT-WBC: Learning Fault-Tolerant Whole-Body Control for Legged Loco-Manipulation", "arXiv 2606.24466（仓库记 CoRL 2026）", "https://arxiv.org/abs/2606.24466", "全文已核"),
      p("Mixture-of-Experts RL for Fault-Tolerant Legged Locomotion", "arXiv 2606.25965（预印本）", "https://arxiv.org/abs/2606.25965", "全文已核"),
      p("SG-CPG: Severity-Gated Central Pattern Generators", "arXiv 2609.25687（预印本）", "https://arxiv.org/abs/2609.25687", "全文已核")])
_add("L15", [q("First, it currently targets single-actuator failures and does not yet address concurrent multi-joint failures, where the possible fault combinations become high-dimensional.", FTWBC + " §6 p8")],
     "FT-WBC 作者自认未处理多关节同时故障；MoE 只有'两条后腿同时失效'一种组合；SG-CPG 只测单关节。仍开放，且被最近的一手论文作者点名。")
_add("NT17", [q("a controller that assumes exact fault information may overstate deployability unless it includes delay, false alarms, missed detections, or bounded estimation error in the proof and validation.", ANER + " §7.2 p18"),
              q("Once a misjudgment occurs, it may trigger unpredictable system behavior.", LIUW + " §6.3 p39"),
              q("uncertainty quantification methods should be introduced to enable the diagnostic model to provide confidence levels alongside fault judgments. When the confidence level is insufficient, the system can automatically switch to a conservative passive fault-tolerant strategy", LIUW + " §6.3 p39"),
              q("It is found that even a short detection delay may significantly affect the stability.", YUJ + " §3.2.1 p7")],
     "FT-WBC、MoE 全文确认没有误诊 / 延迟注入实验；SG-CPG 只有一次实机偶然观察（估计 0.36 对真值 0.85，策略仍能走），策略没有在错误估计上训练。两篇 2026 邻近综述把'报告延迟、误报、漏检'列为必须（Aner）或未来方向（Liu）。状态不变（🔴），⭐ 新增。")
_add("NT10", [q("Hence, the ambiguity of the diagnostic result is caused by the system and not by the diagnoser, because the system generates the same information for both faults.", BLK + " PDF 34（书 15）"),
              q("While the PD demand stays within the lowered limit the joint moves exactly as a healthy one would, so the fault sits in a dead band that proprioception cannot see, which is why ceiling carries our main results.", SGCPG + " p4"),
              q("At the diagnosis level, constructing a multimodal perception and joint diagnosis framework by fusing multiple sources of information, such as current, vibration, and temperature, will help distinguish environmental disturbances from actual faults.", LIUW + " §6.4 p39")],
     "SG-CPG 给出一条可观测性陈述（力矩上限型故障在需求低于上限时看不见），但没有做'故障 vs 低摩擦'的区分分析；Blanke 教材给了形式化依据（歧义是系统性质）。状态不变（🔴），⭐ 新增（Liu 2026 §6.4 列为未来方向）。")
_add("NT4", [q("SG-CPG is evaluated with the severity of a single weakened joint provided as true or hand-set information.", SGCPG + " p3")],
     "SG-CPG 的严重度不是在线估计（仿真真值、实机手工设定）。Pillai 2026 综述（p15、表 11）转述 Liu 等 RA-L 2025 用连续'力矩保留率'在线估计并自适应补偿（A1 四足，非 RL；原文未读），所以'已发表只有二值'只对学习型 RL 策略成立。状态不变（🟡）。")
_add("NT5", [], "Yang 2002（T-SMC-C）全文：第一关节锁死时静步态容错步态存在且唯一，第二、三关节锁死且着地时无解；只是运动学判据、稳定裕度为边界值，检测假定已完成。属模型基 (b) 栏，学习型仍未见。")
_add("NT3", [q("The control effectiveness matrix B is time-varying due to the cyclic contact patter of the walk.", JOH + " §4.4 p13（原文拼写 patter）")],
     "控制分配的权威综述早在 2013 年就把足式行走写成'效率矩阵随接触周期变化'的分配问题，并指出高层控制与分配不总能独立设计（p2）。这加强了'没被搬过来是有原因的'的判断；状态不变。")
_add("NT18", [q("Standardized tests for recovery, fall rate, and impact severity (257), beyond average performance, are needed to evaluate robustness, especially in rare failure cases (258).", GU26 + " p12")],
     "FT-WBC 只有两档严重度、无种子数；MoE 只报累计奖励；SG-CPG 每臂 1 个训练种子。2026 人形综述（Gu 等）与 UAV 综述（Aner 等）都点名需要标准化评测。状态不变（🟡）。")
_add("L6", [q("Standardized tests for recovery, fall rate, and impact severity (257), beyond average performance, are needed to evaluate robustness, especially in rare failure cases (258).", GU26 + " p12")])
_add("L12", [q("There is a research gap for wheeled-legged robots. Most of the robots using actuated wheels do not consider the whole-body's dynamic model, including the wheels.", BJE + " p89（PDF 115）")],
     "Bjelonic 等 2022 轮足综述全文：故障、冗余、分配均 0 次。")
DETAILS["L19"] = {"what": "感知（相机 / 激光）失效或恶劣视觉条件下的运动：本体感知作为回退。属于'出事时兜底'的另一类（传感器侧，不是执行器侧）。",
    "quotes": [q("Proprioception is essential for locomotion and can provide a fallback in case of exteroception failures [20].", KUR + " p9"),
               q("Similarly, there is a scarcity of research addressing perception failures and adverse visual conditions.", KUR + " p14")],
    "papers": [p("Learning robust perceptive locomotion for quadrupedal robots in the wild", "Sci. Robot. 2022", "https://doi.org/10.1126/scirobotics.abk2822", "综述引用")],
    "solved": "部分：Miki 等 2022 有感知失效容忍策略（综述引用）；系统研究稀少（Kurniawan 2026 点名）。与本课题（执行器故障）关系较远，只作完整性记录。"}

# ---------- R13 (2026-12-07): thin-branch surveys + primary papers for the two new leads.
# Survey quotes: cards 2025_bao_sim2real_adapt, 2024_lee_sim2real_adapt_sysid, 2023_kirk_zsg, 2026_run_icrl, N4_2023_hobbs_rta,
# N4_2026_zhengx_rta, N5_2025_hodge_oodsafety, N5_2024_nasvytis_oodrl, 2024_schott_robustdrl, 2025_gu_robustgymnasium
# (all checked by script against pdftotext; pages spot-checked by the editor). Primary-paper quotes: solution-map drafts,
# checked the same way (scratchpad/sol1207/txt). Summary: ../novelty/gap_solution_map_2026-12-07.CN.md
BAO = "Bao 等 2025（arXiv 预印本，双足 sim2real 书章）"; LEE24 = "Lee 等 2024（Annu. Rev. CRAS 7）"; KIRK = "Kirk 等 2023（JAIR 76）"
RUN = "Run & Ding 2026（arXiv 预印本，非平稳 ICRL 综述）"; HOB = "Hobbs 等 2023（IEEE Control Systems 43(2)）"; ZHX = "Zheng 等 2026（arXiv 预印本，学习型 CPS 保证议程）"
HOD = "Hodge 等 2025（arXiv 预印本，OOD 与安全保证综述）"; NAS = "Nasvytis 等 2024（AAMAS）"; SCH = "Schott 等 2024/2026（arXiv 预印本，鲁棒 DRL 综述）"
RGY = "Gu 等 2025 Robust Gymnasium（ICLR 2025）"

def _add13(k, quotes=(), solved_append=None, papers=()):
    d = DETAILS.setdefault(k, {"what": "", "quotes": [], "papers": []})
    d.setdefault("quotes", []).extend(quotes)
    d.setdefault("papers", []).extend(papers)
    if solved_append:
        d["solved"] = (d.get("solved", "") + " ｜12-07 R13：" + solved_append).strip(" ｜")

DETAILS["L10b"] = {"what": "自适应策略（RMA / GRAM 一类）在训练外情况下可能比'不适应'的鲁棒策略更差；问题是部署时何时信任适应、何时退回鲁棒。与 L10a 的区别：L10a 问'估计会不会自信地错'，本节点问'门控决策对不对、用什么信号'。",
    "quotes": [q("A model-based in-context planner may infer the wrong latent dynamics from stale history and then plan confidently under that wrong model.", RUN + " §6.8 p27"),
               q("In an explicit system, trust may be implemented by a reliability score, uncertainty gate, value-fusion weight, safety filter, or regime posterior.", RUN + " §5.3 p21"),
               q("A strong policy with a weak context manager can fail, while a modest policy with a good validity filter can recover quickly.", RUN + " §10.3 p47"),
               q("a continually adapting policy is inherently non-stationary and difficult to verify.", BAO + " §IV-A p8")],
    "papers": [p("Risk-Aware RL with Bandit-Based Adaptation for Quadrupedal Locomotion（'neither the most conservative policy nor nominal PPO is uniformly optimal'，p5）", "arXiv 预印本", "https://arxiv.org/abs/2510.14338", "已读全文"),
               p("SAC-Loco（学到的安全价值切换策略，价值切换 90.77% 对规则切换 68.38%，p7）", "arXiv 预印本", "https://arxiv.org/abs/2509.23223", "已读全文"),
               p("Conformal Policy Learning（学到的仲裁在 OOD 不如手写阈值开关，p2、表 I p5）", "arXiv 预印本", "https://arxiv.org/abs/2311.01457", "已读全文"),
               p("GRAM（§IX 承认极端 OOD 可能失败）", "RA-L 2026", "https://arxiv.org/abs/2412.04323", "已读全文")],
    "solved": "部分：'按回报 / 价值 / 共形分位数切换'在足式与其他领域已有；'同一策略的自适应隐变量 vs 自身鲁棒点、秒级、信号不依赖隐变量方差'的门控与系统记录未见（解法地图 G1）。Run 2026 把'上下文有效性过滤'列为未来方向（⭐）。"}
DETAILS["L10c"] = {"what": "检测'关系变了'（动力学 / 语义层）的 OOD，而不只是'输入看起来没见过'（观测层）；以及跨多步累积的时序检测。输入层不确定性对前者原理上不敏感。",
    "quotes": [q("semantic shifts which change the environment dynamics (such as changing the coefficient of friction on the tyres) and represent a knowledge gap (epistemic uncertainty).", HOD + " §3.7 p9"),
               q("A semantic shift can be detected at run-time by OOD detection using a safety wrapper that analyses the consistency of the observed behaviour against the learned behaviour.", HOD + " §3.7 p9"),
               q("Such prediction models are unlikely to detect temporally-correlated anomalies which may only have a minor effect on the transition dynamics.", NAS + " §2.0.2 p2"),
               q("First, our evaluations are limited to simulated environments. Future work should test on sim-to-real settings.", NAS + " §8 p8")],
    "papers": [p("Rethinking Out-of-Distribution Detection for Reinforcement Learning（DEXTER，时序检测）", "AAMAS 2024", "https://arxiv.org/abs/2404.07099", "已读全文")],
    "solved": "部分：RL 里已有区分观测层 / 动力学层异常的定义与时序检测器（Nasvytis），但只在小型仿真环境；足式 / 轮足未见；两篇都没检验'输入层认知不确定性能否发现动力学变化'。"}
DETAILS["L21"] = {"what": "在线辨识 / 隐式适应需要'激励'（数据里要有足够的动态信息）。机器人静止或只做单调运动时，很多参数原理上辨不出，历史编码器的估计可能漂移。与新线索'零指令站姿漂移'和'持续激励'（自适应控制）相关。",
    "quotes": [q("when data is collected from static postures of a robot, it inherently lacks complete information concerning the robot's inertial properties, irrespective of their structural identifiability.", LEE24 + " p7"),
               q("collecting sufficiently rich, dynamic data is often unattainable compared to the case for, e.g., fixed-based robot manipulators.", LEE24 + " p10")],
    "papers": [p("Reinforcement Learning for Versatile, Dynamic, and Robust Bipedal Locomotion Control（RMA 风格策略零速度指令下仍向前走，p15）", "IJRR（arXiv 2401.16889，卷期未核）", "https://arxiv.org/abs/2401.16889", "已读相关章节")],
    "solved": "未见：Lee 2024 讨论的是离线辨识；RL 历史编码器在无激励时的行为没有找到专门分析（解法地图 G7 §5 检索记录）。"}
DETAILS["L12b"] = {"what": "轮足机器人（轮子不能转向，如 Go2-W）同时前进和转弯：偏航只能靠左右轮差速和抬脚，载荷转移大；学习型策略多只练窄偏航范围、单轴测试。来自学生手测线索（斜着走灵活、边走边转笨拙）与能力地图偏航轴。",
    "quotes": [],
    "papers": [p("Racing a Wheeled Quadruped（Go2-W，低层 RL 策略只交付 0.76 的偏航力矩，p5）", "arXiv 预印本（AVEC'26 录用，未核）", "https://arxiv.org/abs/2606.26313", "已读全文"),
               p("Rapid Locomotion via RL（'simultaneous running and turning are much more demanding'，p4；网格自适应指令课程）", "RSS 2022", "https://arxiv.org/abs/2205.02824", "已读相关章节"),
               p("全向轮式四足（'each command is tested in isolation'，p5）", "arXiv 预印本", "https://arxiv.org/abs/2601.10723", "已读相关章节"),
               p("Go2-W 长距离导航（平地策略偏航指令只练 ±0.5 rad/s，表 7）", "arXiv 预印本", "https://arxiv.org/abs/2606.21387", "已读相关章节")],
    "solved": "未见：没有找到在轮足上比较'前进 + 转弯组合跟踪 vs 单轴跟踪'、或比较鲁棒 / 自适应与普通 DR 转向能力的论文。很可能主要是训练配置问题（指令分布、角速度奖励权重），待固定指令网格实验区分。"}
DETAILS["L12c"] = {"what": "零速度指令时站稳不动：腿保持默认姿态、轮子不蠕动。常见做法是零指令静止奖励、关节偏离惩罚、训练中采样静止指令，或单独的站立策略 / 模式切换。来自学生手测线索（站着时姿态逐渐扭曲）。",
    "quotes": [],
    "papers": [p("Revisiting Reward Design and Evaluation for Robust Humanoid Standing and Walking（'do not have a native standing mode and instead walk in place'，p2；漂移评测协议）", "arXiv 预印本", "https://arxiv.org/abs/2404.19173", "已读全文"),
               p("robot_lab Go2-W 配置（stand_still 只作用于腿，第 170–171 行；轮速惩罚权重 0，第 157、174 行）", "GitHub main 分支", "https://github.com/fan-ziqi/robot_lab", "主编者已核源码"),
               p("Go2-W 长距离导航（单独训练 Stance 站立策略，指令范围 0，表 7）", "arXiv 预印本", "https://arxiv.org/abs/2606.21387", "已读相关章节"),
               p("Integral action for RL controllers（IASA，稳态误差改善 > 50%，电网 / 电机，非足式）", "arXiv 2201.13331", "https://arxiv.org/abs/2201.13331", "已读全文")],
    "solved": "部分：腿的站立靠奖励与静止指令采样已是社区常规（工程问题）；轮足零指令下轮子蠕动 / 制动、以及隐变量在静止时的行为未见带数字的研究。"}
_add13("L15", [q("only a few works consider more complex scenarios that more than one disruptors are involved", RGY + " p19"),
               q("They show that agents trained against single-modality adversaries remain vulnerable to such mixed perturbations", SCH + " §6.2 p57")],
       "2025 年的鲁棒 RL 基准（Robust Gymnasium）支持组合扰动但正文实验一次只开一类；鲁棒 DRL 综述只有一段讲混合扰动，没有量化交互。状态不变（🔴），⭐ 新增。")
_add13("L2", [q("selecting effective randomization ranges remains a poorly scaled, heuristic-driven process.", BAO + " §IV-A p8"),
              q("This initial alignment allows for narrower and more targeted randomization, mitigating the policy conservatism often associated with DR.", BAO + " §IV-B p8")])
_add13("L3", [q("In more difficult protocols which involve extrapolation of some form, zero-shot generalisation is unlikely to occur at all with standard RL methods, as there is no reason to expect a policy to generalise correctly to entirely unseen values.", KIRK + " §4.3 p25")])
_add13("NT13", [q("real-world systems generally deviate from their models. When this deviation is significant, safety guarantees derived from the models are invalid.", HOB + " p6"),
                q("Determining the appropriate way to include RTA in the training process is still an area of active research.", HOB + " p56")],
       "Hobbs 2023（运行时保证教程）的监视器只看安全（越界、轨迹预测、可达管），不看性能；切换抖振靠滞回或插值缓解。")
_add13("NT15", [q("Increasing uncertainty may tighten admissible operating conditions, cause individual actions to be shielded, or ultimately trigger transfer to the safe controller.", ZHX + " p21"),
                q("A distribution shift may not immediately imply unsafe operation, for example, but it may invalidate the empirical calibration supporting a runtime threshold.", ZHX + " p25")],
       "2026 议程论文把'不确定性升高 → 切到安全控制器'写进 Simplex 层，但承认阈值只是经验校准。")


PET = "Petri & Lacey 2026（Front. Robot. AI 13，被动轮足综述）"
_add13("L12a", [q("Moreover, key aspects such as robustness to disturbances, terrain variability, braking performance, manoeuvrability, and long-term reliability are rarely quantified in a standardized manner.", PET + " §4 p10")],
       "2026 被动轮足综述点名'抗扰鲁棒性、制动、机动性很少被标准化量化'并呼吁统一基准（p10–11）；范围是被动轮，Go2-W 是主动轮，只能作旁证。")
_add13("M16", [q("Most of the literature focuses on the actuated or active-wheel variant because it is simpler to control.", PET + " 摘要 p1"),
               q("The adoption of learned controllers in skating robotics remains in its early stages compared to their widespread implementation in conventional legged systems.", PET + " §3 p10")])

# closes-links for NB idea nodes (which main-tree open node they could help close)
import importlib.util as _ilu, os as _os
_spec = _ilu.spec_from_file_location("tree_data", _os.path.join(_os.path.dirname(_os.path.abspath(__file__)), "tree_data.py"))
_td = _ilu.module_from_spec(_spec); _spec.loader.exec_module(_td)
for _k, _v in _td.NB_CLOSES.items():
    DETAILS[_k]["what"] += "（可能帮助关闭主树节点：" + "、".join(_td.NODES[x][0] for x in _v) + "）"
