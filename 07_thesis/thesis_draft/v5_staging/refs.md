# 参考文献库（refs.md）

用法：正文写 `[@key]`。构建脚本按正文首次引用的顺序编号，只输出被引用的条目。
格式：GB/T 7714—2015 顺序编码制，写法按学校范例（姓在前、名缩写、姓不全大写；作者超过 3 位写 et al. 或"等"）。
每条下面的"核验"一行是给主笔看的，脚本不读。键名 `gram`、`ppo`、`isaaclab` 与 ch3、ch4 一致（原 `queeney2026gram`、`schulman2017ppo` 已改名）。逐条核验来源见 `refs_status.md`。第 3–5 章新增文献请写到 `refs_extra.md`，不要改本文件。

核验状态的含义：
- **A**：开题报告 17 篇之一，2026-12-12 已用出版社 PDF 的首页、末页核对过刊名、年、卷、期、页（见仓库 `07_thesis/references/README.md`）。
- **B**：2026-12-19 由本稿主笔在线核对了 Crossref 记录（DOI 元数据：题名、作者、刊名或会议名、卷期页）。
- **C**：2026-12-19 由本稿主笔在线核对了 arXiv 记录（题名、作者、首次提交日期、备注栏）；是预印本，或正式出处未能核到卷期页。
- **B+**：2026-12-19 第二次重核：用 Crossref / DataCite / PMLR 元数据再核对过（见 refs_status.md）。
- **D**：通用教材，著录信息凭通行版本写出，未在线核对。

## 一、足式与轮足机器人运动控制的强化学习方法

- [@hwangbo2019] Hwangbo J, Lee J, Dosovitskiy A, et al. Learning agile and dynamic motor skills for legged robots[J]. Science Robotics, 2019, 4(26): eaau5872.
  - 核验 B：DOI 10.1126/scirobotics.aau5872。
- [@lee2020] Lee J, Hwangbo J, Wellhausen L, et al. Learning quadrupedal locomotion over challenging terrain[J]. Science Robotics, 2020, 5(47): eabc5986.
  - 核验 A（开题 [1]）。
- [@rudin2022] Rudin N, Hoeller D, Reist P, et al. Learning to walk in minutes using massively parallel deep reinforcement learning[C]//Proceedings of the Conference on Robot Learning (CoRL 2021). [S.l.]: PMLR, 2022, 164: 91-100.
  - 核验 B：PMLR 第 164 卷网页（首页 91，末页 100，2022-01-11 出版）。已去掉未核到的届次"5th"，按仓库核实表 B1 写作 CoRL 2021。
- [@kumar2021rma] Kumar A, Fu Z, Pathak D, et al. RMA: rapid motor adaptation for legged robots[C/OL]//Robotics: Science and Systems XVII. [S.l.]: Robotics: Science and Systems Foundation, 2021[2026-12-22]. https://doi.org/10.15607/RSS.2021.XVII.011.
  - 核验 B：Crossref。RSS 论文集无页码。
- [@lee2024] Lee J, Bjelonic M, Reske A, et al. Learning robust autonomous navigation and locomotion for wheeled-legged robots[J]. Science Robotics, 2024, 9(89): eadi9641.
  - 核验 A（开题 [2]）。
- [@matsuzawa2026] Matsuzawa T, Irie K, Yoshida T, et al. Long-distance real-world navigation of the legged-wheeled robot Go2-W using deep reinforcement learning[J]. ROBOMECH Journal, 2026, 13(1): 31.
  - 核验 A（开题 [3]）。
- [@liu2025locoformer] Liu M, Pathak D, Agarwal A. LocoFormer: generalist locomotion via long-context adaptation[C]//Proceedings of the Conference on Robot Learning (CoRL 2025). [S.l.]: PMLR, 2025, 305: 532-546.
  - 核验 A（开题 [13]；页码按 PMLR 第 305 卷网页）。
- [@wu2021biped] 吴晓光, 刘绍维, 杨磊, 等. 基于深度强化学习的双足机器人斜坡步态控制方法[J]. 自动化学报, 2021, 47(8): 1976-1987.
  - 核验 A（开题 [4]；2026-12-24 已与期刊官网元数据核对）。
- [@zhu2023gait] 朱晓庆, 陈江涛, 张思远, 等. 基于深度仲裁策略的四足机器人步态学习[J]. 北京理工大学学报, 2023, 43(11): 1197-1204.
  - 核验 A（开题 [5]；2026-12-24 已与期刊官网元数据核对）。
- [@chen2025codesign] 陈词, 余纪宇, 李超, 等. 基于预训练—微调框架的四足机器人结构—控制协同设计[J]. 机器人, 2025, 47(5): 625-635.
  - 核验 A（开题 [6]；2026-12-24 已与期刊官网元数据核对）。
- [@you2021hexapod] 尤波, 李鲲鹏, 李佳钰, 等. 单腿失效的六足机器人失稳调整与容错步态设计[J]. 机械工程学报, 2021, 57(1): 100-109.
  - 核验：2026-12-24 期刊官网核对（见 `_night_review/R9_domestic_refs.md` N1）；概括只依据摘要。
- [@guo2022wheelleg] 郭非, 汪首坤, 王军政. 轮足复合移动机器人运动规划发展现状及关键技术分析[J]. 控制与决策, 2022, 37(6): 1433-1444.
  - 核验：同上 N2。
- [@xin2023jump] 辛亚先, 李贻斌, 柴汇, 等. 基于全身力矩控制的双腿轮机器人跳跃方法研究[J]. 自动化学报, 2023, 49(8): 1635-1644.
  - 核验：同上 N4。
- [@zhang2025rough] 张楠杰, 陈玉全, 季茂沁, 等. 面向不同粗糙程度地面的四足机器人自适应控制方法[J]. 自动化学报, 2025, 51(7): 1585-1598.
  - 核验：同上 N5；摘要只报告仿真，不用于支持仿真到实物。

## 二、强化学习算法、仿真框架与基础方法

- [@sutton2018] Sutton R S, Barto A G. Reinforcement learning: an introduction[M]. 2nd ed. Cambridge: MIT Press, 2018.
  - 核验 D。
- [@ppo] Schulman J, Wolski F, Dhariwal P, et al. Proximal policy optimization algorithms[EB/OL]. (2017-08-28)[2026-12-24]. https://arxiv.org/abs/1707.06347.
  - 核验 C：预印本，无正式出版出处。
- [@schulman2016gae] Schulman J, Moritz P, Levine S, et al. High-dimensional continuous control using generalized advantage estimation[C/OL]//Proceedings of the 4th International Conference on Learning Representations (ICLR 2016). [S.l.]: [s.n.], 2016[2026-12-22]. https://arxiv.org/abs/1506.02438.
  - 核验 D：公知事实，ICLR 2016 论文。
- [@isaaclab] Mittal M, Roth P, Tigue J, et al. Isaac Lab: a GPU-accelerated simulation framework for multi-modal robot learning[EB/OL]. (2025-11-06)[2026-12-22]. https://arxiv.org/abs/2511.04831.
  - 核验 C：DataCite 记录（arXiv DOI 10.48550/arXiv.2511.04831）核到题名、团体作者 NVIDIA 加 106 位个人作者（首位 Mittal）、2025-11；仓库核实表 C 同。预印本。
- [@rslrl] Schwarke C, Mittal M, Rudin N, et al. RSL-RL: a learning library for robotics research[EB/OL]. (2025-09-13)[2026-12-22]. https://arxiv.org/abs/2509.10771.
  - 核验 C：DataCite 记录核到题名、5 位作者、2025-09。预印本；本文使用的库版本为 rsl_rl 2.0.0，与该文描述的版本关系未核对。
- [@pinto2018asymmetric] Pinto L, Andrychowicz M, Welinder P, et al. Asymmetric actor critic for image-based robot learning[C/OL]//Robotics: Science and Systems XIV. [S.l.]: Robotics: Science and Systems Foundation, 2018[2026-12-22]. https://doi.org/10.15607/RSS.2018.XIV.008.
  - 核验 B：Crossref。
- [@gram] Queeney J, Cai X, Schperberg A, et al. GRAM: generalization in deep RL with a robust adaptation module[J]. IEEE Robotics and Automation Letters, 2026, 11(2): 2218-2225.
  - 核验 B：DOI 10.1109/LRA.2025.3641155。作者为 Queeney、Cai、Schperberg、Corcodel、Benosman、How（仓库 `02_learning/course/07_gram.CN.md` 开头写的作者名单有误，以此为准）。

## 三、故障容错运动控制

- [@cully2015] Cully A, Clune J, Tarapore D, et al. Robots that can adapt like animals[J]. Nature, 2015, 521(7553): 503-507.
  - 核验 B：Crossref 记录（DOI 10.1038/nature14422，2026-12-19 重核）；仓库核实表 A5。
- [@ceirl] Fu Y, Zhang Y, Yang Q, et al. Contrastive forward prediction reinforcement learning for adaptive fault-tolerant legged robots[C]//Proceedings of the Conference on Robot Learning (CoRL 2025). [S.l.]: PMLR, 2025, 305: 3285-3303.
  - 核验 B：PMLR 第 305 卷页面元数据（题名、作者、起止页 3285-3303，2025-10-07 出版；2026-12-19 在线核对）。正文描述已于 2026-12-24 对照原文核对；四足实机只有演示照片，无定量结果。
- [@zhang2026jha] Zhang H, Wang Y, Zuo Z. Joint-health-aware reinforcement learning for robust robot control under actuator degradation[EB/OL]. (2026-10-30)[2026-12-24]. https://arxiv.org/abs/2610.41348.
  - 核验 C：2026-12-24 在线核对，仅 v1，预印本；实验部分已读原文。
- [@luo2023ftnet] Luo Z, Xiao E, Lu P. FT-Net: learning failure recovery and fault-tolerant locomotion for quadruped robots[J]. IEEE Robotics and Automation Letters, 2023, 8(12): 8414-8421.
  - 核验 B：DOI 10.1109/LRA.2023.3329766。
- [@wux2023degradation] Wu X, Dong W, Lai H, et al. Adaptive control strategy for quadruped robots in actuator degradation scenarios[C]//Proceedings of the Fifth International Conference on Distributed Artificial Intelligence (DAI). New York: ACM, 2023: 1-13.
  - 核验 A（开题 [8]）。
- [@kim2024masking] Kim M, Shin U, Kim J Y. Learning quadrupedal locomotion with impaired joints using random joint masking[C]//2024 IEEE International Conference on Robotics and Automation (ICRA). Piscataway: IEEE, 2024: 9751-9757.
  - 核验 A（开题 [9]）。
- [@matsuura2026] Matsuura K, Sato N. Learning a unified fault-tolerant gait policy for quadruped robots under single-joint sudden free-swinging failures[J]. Artificial Life and Robotics, 2026, 31(2): 405-417.
  - 核验 A（开题 [7]）。
- [@liuk2025fault] Liu K, Wang Z, Li B, et al. Fault joint detection and adaptive fault-tolerant control of legged robots under joint partial failures[J]. IEEE Robotics and Automation Letters, 2025, 10(10): 10234-10241.
  - 核验 A（开题 [12]）。
- [@zhang2025ftcpg] Zhang P, Hua Z, Qiu Q, et al. FT-CPG: learning central pattern generators for fault-tolerant quadruped locomotion under multi-joint failures[J]. IEEE Robotics and Automation Letters, 2025, 10(7): 6936-6943.
  - 核验 A（开题 [11]）。
- [@wul2026meta] Wu L, Chow C O, Wong W R, et al. Meta reinforcement learning for robust quadruped locomotion under joint failures[J]. PLOS ONE, 2026, 21(10): e0361099.
  - 核验 A（开题 [10]）。
- [@li2026jat] Li J, Yang Y, Zhou W, et al. JAT: reinforcement learning with joint-aware transformer for hexapod damage locomotion[C]//2026 International Joint Conference on Neural Networks (IJCNN). Piscataway: IEEE, 2026: 1-6.
  - 核验 B：DOI 10.1109/IJCNN69854.2026.11729603。
- [@xu2025acl] Xu T, Cheng Y, Shen P, et al. AcL: action learner for fault-tolerant quadruped locomotion control[EB/OL]. (2025-03-28)[2026-12-24]. https://arxiv.org/abs/2503.21401.
  - 核验 C：预印本。
- [@qiu2025umc] Qiu Y, Lin X, Wang J, et al. UMC: unified resilient controller for legged robots with joint malfunctions[EB/OL]. (2025-02-05)[2026-12-22]. https://arxiv.org/abs/2502.03035.
  - 核验 C：预印本。
- [@yang2020faultaware] Yang F, Yang C, Guo D, et al. Fault-aware robust control via adversarial reinforcement learning[C]//2021 IEEE 11th Annual International Conference on CYBER Technology in Automation, Control, and Intelligent Systems (CYBER). Piscataway: IEEE, 2021: 109-115.
  - 核验 B：Crossref 记录（DOI 10.1109/CYBER53097.2021.9588329，2026-12-19 重核）；arXiv 2011.08728 为其预印本。原稿按预印本著录，已改为正式会议。
- [@chen2026relimb] Chen Z, Pan F, Li X, et al. ReLimb: recovering locomotion after limb loss with one policy on a wheel-legged robot[EB/OL]. (2026-12-20)[2026-12-24]. https://arxiv.org/abs/2612.08960.
  - 核验 C：预印本 v2，2026-12-20（v1 为 2026-12-05）；备注栏写"Preliminary version"。
- [@you2026higher] You D, Shamsi Z, Wang K, et al. Higher-order morphology priors for quadruped reinforcement learning under actuator degradation[EB/OL]. (2026-10-07)[2026-12-22]. https://arxiv.org/abs/2610.10934.
  - 核验 C：预印本；arXiv 备注栏写"Accepted to IROS Workshop BLPC 2026"（研讨会稿，不是正式会议论文）。仓库资料库里这一项标的是"出处未核实"，本次核到了备注栏。
- [@zhang2024composer] Zhang Y, Niu Y, Liu X, et al. COMPOSER: scalable and robust modular policies for snake robots[C]//2024 IEEE International Conference on Robotics and Automation (ICRA). Piscataway: IEEE, 2024: 10800-10806.
  - 核验 B：DOI 10.1109/ICRA57147.2024.10611040。
- [@verhaegen2010] Verhaegen M, Kanev S, Hallouzi R, et al. Fault tolerant flight control: a survey[M]//Edwards C, Lombaerts T, Smaili H. Fault tolerant flight control: a benchmark challenge. Berlin: Springer, 2010: 47-89.
  - 核验：仓库文献资料库（06_reports/2026-12-18_literature_and_motivation_full.CN.md §5.2 E3）：书为 Lecture Notes in Control and Information Sciences 第 399 卷，ISBN 978-3-642-11689-6，DOI 10.1007/978-3-642-11690-2（全书）；本章页码 47–89（2026-12-24 按章首页版权行改）；12-18 对原句和章节（§2.6.2.1，书内 p.68）已核。章的单独 DOI 未核到。
- [@sun2026damage] Sun J, Xu J, Zhang Z, et al. Damage-aware quadruped locomotion: zero-shot adaptation to motor failures via pain-inspired reinforcement learning[C/OL]//Proceedings of the Conference on Robot Learning (CoRL 2026). [S.l.]: [s.n.], 2026[2026-12-22]. https://openreview.net/forum?id=JwpvRd730L.
  - 核验：作者名（Jiwei Sun、Jingyu Xu、Zhuang Zhang、Ronghua Hu、Xingxing Zhang、Hua Yang）、题名和会议名取自仓库保存的全文 PDF 首页（01_papers/gap_multifault/user_found_2026-12/），OpenReview 标 Poster；**未在出版方核对**是否已正式出版，无页码、无 DOI。

## 四、对称性与参数共享

- [@ordonez2025symmetries] Ordoñez Apraez D, Turrisi G, Kostic V, et al. Morphological symmetries in robotics[J]. The International Journal of Robotics Research, 2025, 44(10/11): 1743-1766.
  - 核验 A（开题 [14]）。
- [@mittal2024symmetry] Mittal M, Rudin N, Klemm V, et al. Symmetry considerations for learning task symmetric robot policies[C]//2024 IEEE International Conference on Robotics and Automation (ICRA). Piscataway: IEEE, 2024: 7433-7439.
  - 核验 A（开题 [15]）。
- [@abdolhosseini2019] Abdolhosseini F, Ling H Y, Xie Z, et al. On learning symmetric locomotion[C]//Proceedings of the 12th ACM SIGGRAPH Conference on Motion, Interaction and Games (MIG). New York: ACM, 2019: 1-10.
  - 核验 B：DOI 10.1145/3359566.3360070（Crossref 的会议名为"Motion, Interaction and Games"，"12th ACM SIGGRAPH Conference on"是惯用全称，定稿前确认）。
- [@wei2025msppo] Wei S, Chen X, Xie F, et al. Beyond topology: a morphological symmetry graph representation for locomotion policy learning[EB/OL]. (2026-11-09)[2026-12-22]. https://arxiv.org/abs/2512.00727.
  - 核验 C：预印本。
- [@sartoretti2019] Sartoretti G, Paivine W, Shi Y, et al. Distributed learning of decentralized control policies for articulated mobile robots[J]. IEEE Transactions on Robotics, 2019, 35(5): 1109-1122.
  - 核验 B：DOI 10.1109/TRO.2019.2922493。
- [@yan2024masa] Yan S, Zhang B, Zhang Y, et al. Learning continuous control with geometric regularity from robot intrinsic symmetry[C]//2024 IEEE International Conference on Robotics and Automation (ICRA). Piscataway: IEEE, 2024: 49-55.
  - 核验 B：DOI 10.1109/ICRA57147.2024.10610949。
- [@liu2024masq] Liu Q, Guo J, Lin S, et al. MASQ: multi-agent reinforcement learning for single quadruped robot locomotion[EB/OL]. (2024-10-17)[2026-12-22]. https://arxiv.org/abs/2408.13759.
  - 核验 C：预印本。
- [@guo2025rolt] Guo L, Gao Y. Generalized locomotion in out-of-distribution conditions with robust transformer[C]//2025 IEEE/RSJ International Conference on Intelligent Robots and Systems (IROS). Piscataway: IEEE, 2025: 12554-12560.
  - 核验 B：DOI 10.1109/IROS60139.2025.11247492。

## 五、工具与训练技巧

- [@robotlab] Fan Z. robot_lab: RL extension library for robots, based on IsaacLab: v2.3.2[CP/OL]. (2026-02-03)[2026-12-24]. https://github.com/fan-ziqi/robot_lab.
  - 核验：2026-12-24 对照官方 README 引用块（单一作者）与 v2.3.2 发布日期；仓库许可证 Apache-2.0。

- [@toppo] Li Y, Lin G, Qu A, et al. TOPPO: rethinking PPO for multi-task reinforcement learning with critic balancing[EB/OL]. (2026-11-07)[2026-12-24]. https://arxiv.org/abs/2605.11473.
  - 核验 C：2026-12-24 在线核对，v3；arXiv 备注为已录用 NeurIPS 2026，论文集卷页未核到，按预印本著录。按任务优势归一化是该文基线本有的做法，不是其提出的组件。



## 五b、想引但著录信息还不全的（没有放进上面，正文未引用）

- Damage-Aware 已在本版补入第三节（sun2026damage），出版状态（页码、DOI、是否正式出版）未核，见 OPEN_ISSUES_FOR_USER.md。
- FT-WBC（arXiv 2606.24466）、SG-CPG（arXiv 2609.25687）、CAPABLE（arXiv 2610.11971）、DEFT（arXiv 2602.02895）：资料库里有记录，本稿第 1 章没有用到。

## 五c、检测与仿真的经典文献（第 4 轮审稿后补充）

- [@page1954cusum] Page E S. Continuous inspection schemes[J]. Biometrika, 1954, 41(1/2): 100-115.
  - 核验 B：2026-12-24 已核对 Crossref 记录。

- [@todorov2012mujoco] Todorov E, Erez T, Tassa Y. MuJoCo: a physics engine for model-based control[C]//2012 IEEE/RSJ International Conference on Intelligent Robots and Systems (IROS). Piscataway: IEEE, 2012: 5026-5033.
  - 核验 B：2026-12-24 已核对 Crossref 记录。

## 六、平台资料（网络资源）

- [@unitree2026urdf] Unitree Robotics. go2w_description.urdf[CP/OL]. (2025-06-19)[2026-12-24]. https://github.com/unitreerobotics/unitree_ros/blob/master/robots/go2w_description/urdf/go2w_description.urdf.
  - 核验：URL 取自仓库 02_learning/platform/go2w.CN.md 参考资料栏；关节限位、力矩与速度上限取自该文件 4.2 节的记录。
