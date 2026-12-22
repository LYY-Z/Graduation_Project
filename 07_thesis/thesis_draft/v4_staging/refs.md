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
- [@rudin2022] Rudin N, Hoeller D, Reist P, et al. Learning to walk in minutes using massively parallel deep reinforcement learning[C]//Proceedings of the Conference on Robot Learning (CoRL 2021). PMLR, 2022, 164: 91-100.
  - 核验 B：PMLR 第 164 卷网页（首页 91，末页 100，2022-01-11 出版）。已去掉未核到的届次"5th"，按仓库核实表 B1 写作 CoRL 2021。
- [@kumar2021rma] Kumar A, Fu Z, Pathak D, et al. RMA: rapid motor adaptation for legged robots[C]//Robotics: Science and Systems XVII. 2021. DOI: 10.15607/RSS.2021.XVII.011.
  - 核验 B：Crossref。RSS 论文集无页码。
- [@lee2024] Lee J, Bjelonic M, Reske A, et al. Learning robust autonomous navigation and locomotion for wheeled-legged robots[J]. Science Robotics, 2024, 9(89): eadi9641.
  - 核验 A（开题 [2]）。
- [@matsuzawa2026] Matsuzawa T, Irie K, Yoshida T, et al. Long-distance real-world navigation of the legged-wheeled robot Go2-W using deep reinforcement learning[J]. ROBOMECH Journal, 2026, 13(1): 31.
  - 核验 A（开题 [3]）。
- [@li2026scaling] Li Z, Li C, Hutter M. Scaling rough terrain locomotion with automatic curriculum reinforcement learning[J]. IEEE Robotics and Automation Letters, 2026, 11(8): 9295-9302.
  - 核验 A（开题 [17]）。
- [@liu2025locoformer] Liu M, Pathak D, Agarwal A. LocoFormer: generalist locomotion via long-context adaptation[C]//Proceedings of the Conference on Robot Learning (CoRL 2025). PMLR, 2025, 305: 532-546.
  - 核验 A（开题 [13]；页码按 PMLR 第 305 卷网页）。
- [@wu2021biped] 吴晓光, 刘绍维, 杨磊, 等. 基于深度强化学习的双足机器人斜坡步态控制方法[J]. 自动化学报, 2021, 47(8): 1976-1987.
  - 核验 A（开题 [4]；中文题名未逐字比对，定稿前打开 PDF 看一眼）。
- [@zhu2023gait] 朱晓庆, 陈江涛, 张思远, 等. 基于深度仲裁策略的四足机器人步态学习[J]. 北京理工大学学报, 2023, 43(11): 1197-1204.
  - 核验 A（开题 [5]；中文题名未逐字比对）。
- [@chen2025codesign] 陈词, 余纪宇, 李超, 等. 基于预训练—微调框架的四足机器人结构—控制协同设计[J]. 机器人, 2025, 47(5): 625-635.
  - 核验 A（开题 [6]）。

## 二、强化学习算法、仿真框架与基础方法

- [@sutton2018] Sutton R S, Barto A G. Reinforcement learning: an introduction[M]. 2nd ed. Cambridge: MIT Press, 2018.
  - 核验 D。
- [@ppo] Schulman J, Wolski F, Dhariwal P, et al. Proximal policy optimization algorithms[EB/OL]. arXiv: 1707.06347, 2017. https://arxiv.org/abs/1707.06347.
  - 核验 C：预印本，无正式出版出处。
- [@schulman2016gae] Schulman J, Moritz P, Levine S, et al. High-dimensional continuous control using generalized advantage estimation[EB/OL]. arXiv: 1506.02438, 2015. https://arxiv.org/abs/1506.02438.
  - 核验 C：通常记为 ICLR 2016 论文，会议出处未核到，按 arXiv 著录。
- [@mittal2023orbit] Mittal M, Yu C, Yu Q, et al. Orbit: a unified simulation framework for interactive robot learning environments[J]. IEEE Robotics and Automation Letters, 2023, 8(6): 3740-3747.
  - 核验 B：DOI 10.1109/LRA.2023.3270034。Isaac Lab 的前身框架。
- [@isaaclab] NVIDIA, Mittal M, Roth P, et al. Isaac Lab: a GPU-accelerated simulation framework for multi-modal robot learning[EB/OL]. arXiv: 2511.04831, 2025. https://arxiv.org/abs/2511.04831.
  - 核验 C：DataCite 记录（arXiv DOI 10.48550/arXiv.2511.04831）核到题名、团体作者 NVIDIA 加 106 位个人作者（首位 Mittal）、2025-11；仓库核实表 C 同。预印本。
- [@rslrl] Schwarke C, Mittal M, Rudin N, et al. RSL-RL: a learning library for robotics research[EB/OL]. arXiv: 2509.10771, 2025. https://arxiv.org/abs/2509.10771.
  - 核验 C：DataCite 记录核到题名、5 位作者、2025-09。预印本；本文使用的库版本为 rsl_rl 2.0.0，与该文描述的版本关系未核对。
- [@pinto2018asymmetric] Pinto L, Andrychowicz M, Welinder P, et al. Asymmetric actor critic for image-based robot learning[C]//Robotics: Science and Systems XIV. 2018. DOI: 10.15607/RSS.2018.XIV.008.
  - 核验 B：Crossref。
- [@gram] Queeney J, Cai X, Schperberg A, et al. GRAM: generalization in deep RL with a robust adaptation module[J]. IEEE Robotics and Automation Letters, 2026, 11(2): 2218-2225.
  - 核验 B：DOI 10.1109/LRA.2025.3641155。作者为 Queeney、Cai、Schperberg、Corcodel、Benosman、How（仓库 `02_learning/course/07_gram.CN.md` 开头写的作者名单有误，以此为准）。
- [@osband2023epinet] Osband I, Wen Z, Asghari S M, et al. Epistemic neural networks[EB/OL]. arXiv: 2107.08924, 2021. https://arxiv.org/abs/2107.08924.
  - 核验 C：通常记为 NeurIPS 2023 论文，会议出处未核到，按 arXiv 著录。

## 三、故障容错运动控制

- [@cully2015] Cully A, Clune J, Tarapore D, et al. Robots that can adapt like animals[J]. Nature, 2015, 521(7553): 503-507.
  - 核验 B：Crossref 记录（DOI 10.1038/nature14422，2026-12-19 重核）；仓库核实表 A5。
- [@ceirl] Fu Y, Zhang Y, Yang Q, et al. Contrastive forward prediction reinforcement learning for adaptive fault-tolerant legged robots[C]//Proceedings of the Conference on Robot Learning (CoRL 2025). PMLR, 2025, 305: 3285-3303.
  - 核验 B：PMLR 第 305 卷页面元数据（题名、作者、起止页 3285-3303，2025-10-07 出版；2026-12-19 在线核对）。该文内容（故障个数、平台）只见于仓库 2026-12-09 调研记录，未经 12-18 重开原文，正文已标【待核对】。
- [@luo2023ftnet] Luo Z, Xiao E, Lu P. FT-Net: learning failure recovery and fault-tolerant locomotion for quadruped robots[J]. IEEE Robotics and Automation Letters, 2023, 8(12): 8414-8421.
  - 核验 B：DOI 10.1109/LRA.2023.3329766。
- [@wux2023degradation] Wu X, Dong W, Lai H, et al. Adaptive control strategy for quadruped robots in actuator degradation scenarios[C]//Proceedings of the Fifth International Conference on Distributed Artificial Intelligence. New York: ACM, 2023: 1-13.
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
- [@xu2025acl] Xu T, Cheng Y, Shen P, et al. AcL: action learner for fault-tolerant quadruped locomotion control[EB/OL]. arXiv: 2503.21401, 2025. https://arxiv.org/abs/2503.21401.
  - 核验 C：预印本。
- [@qiu2025umc] Qiu Y, Lin X, Wang J, et al. UMC: unified resilient controller for legged robots with joint malfunctions[EB/OL]. arXiv: 2502.03035, 2025. https://arxiv.org/abs/2502.03035.
  - 核验 C：预印本。
- [@yang2020faultaware] Yang F, Yang C, Guo D, et al. Fault-aware robust control via adversarial reinforcement learning[C]//2021 IEEE 11th Annual International Conference on CYBER Technology in Automation, Control, and Intelligent Systems (CYBER). Piscataway: IEEE, 2021: 109-115.
  - 核验 B：Crossref 记录（DOI 10.1109/CYBER53097.2021.9588329，2026-12-19 重核）；arXiv 2011.08728 为其预印本。原稿按预印本著录，已改为正式会议。
- [@liu2022limping] Liu D, Zhang T, Yin J, et al. Saving the limping: fault-tolerant quadruped locomotion via reinforcement learning[EB/OL]. arXiv: 2210.00474, 2022. https://arxiv.org/abs/2210.00474.
  - 核验 C：预印本（备注栏写已投 IEEE RA-L）。
- [@turrisi2026moeft] Turrisi G, Pali O, Oneto L, et al. Mixture-of-experts RL for fault-tolerant legged locomotion[EB/OL]. arXiv: 2606.25965, 2026. https://arxiv.org/abs/2606.25965.
  - 核验 C：预印本。
- [@chen2026relimb] Chen Z, Pan F, Li X, et al. ReLimb: recovering locomotion after limb loss with one policy on a wheel-legged robot[EB/OL]. arXiv: 2612.08960, 2026. https://arxiv.org/abs/2612.08960.
  - 核验 C：预印本 v1，2026-12-05；备注栏写"Preliminary version"。
- [@you2026higher] You D, Shamsi Z, Wang K, et al. Higher-order morphology priors for quadruped reinforcement learning under actuator degradation[EB/OL]. arXiv: 2610.10934, 2026. https://arxiv.org/abs/2610.10934.
  - 核验 C：预印本；arXiv 备注栏写"Accepted to IROS Workshop BLPC 2026"（研讨会稿，不是正式会议论文）。仓库资料库里这一项标的是"出处未核实"，本次核到了备注栏。
- [@zhang2024composer] Zhang Y, Niu Y, Liu X, et al. COMPOSER: scalable and robust modular policies for snake robots[C]//2024 IEEE International Conference on Robotics and Automation (ICRA). Piscataway: IEEE, 2024: 10800-10806.
  - 核验 B：DOI 10.1109/ICRA57147.2024.10611040。
- [@verhaegen2010] Verhaegen M, Kanev S, Hallouzi R, et al. Fault tolerant flight control: a survey[M]//Edwards C, Lombaerts T, Smaili H. Fault tolerant flight control: a benchmark challenge. Berlin: Springer, 2010: 47-90.
  - 核验：仓库文献资料库（06_reports/2026-12-18_literature_and_motivation_full.CN.md §5.2 E3）：书为 Lecture Notes in Control and Information Sciences 第 399 卷，ISBN 978-3-642-11689-6，DOI 10.1007/978-3-642-11690-2（全书）；本章页码 47–90；12-18 对原句和章节（§2.6.2.1，书内 p.68）已核。章的单独 DOI 未核到。
- [@sun2026damage] Sun J, Xu J, Zhang Z, et al. Damage-aware quadruped locomotion: zero-shot adaptation to motor failures via pain-inspired reinforcement learning[C/OL]//10th Conference on Robot Learning (CoRL 2026). OpenReview, 2026. https://openreview.net/forum?id=JwpvRd730L.
  - 核验：作者名（Jiwei Sun、Jingyu Xu、Zhuang Zhang、Ronghua Hu、Xingxing Zhang、Hua Yang）、题名和会议名取自仓库保存的全文 PDF 首页（01_papers/gap_multifault/user_found_2026-12/），OpenReview 标 Poster；**未在出版方核对**是否已正式出版，无页码、无 DOI。

## 四、对称性与参数共享

- [@ordonez2025symmetries] Ordoñez Apraez D, Turrisi G, Kostic V, et al. Morphological symmetries in robotics[J]. The International Journal of Robotics Research, 2025, 44(10-11): 1743-1766.
  - 核验 A（开题 [14]）。
- [@mittal2024symmetry] Mittal M, Rudin N, Klemm V, et al. Symmetry considerations for learning task symmetric robot policies[C]//2024 IEEE International Conference on Robotics and Automation (ICRA). Piscataway: IEEE, 2024: 7433-7439.
  - 核验 A（开题 [15]）。
- [@su2024symmetry] Su Z, Huang X, Ordoñez-Apraez D, et al. Leveraging symmetry in RL-based legged locomotion control[C]//2024 IEEE/RSJ International Conference on Intelligent Robots and Systems (IROS). Piscataway: IEEE, 2024: 6899-6906.
  - 核验 B：Crossref 记录（DOI 10.1109/IROS58592.2024.10802439）核到会议名与页码 6899-6906（2026-12-19 本次重核，同仓库核实表 B20）。
- [@abdolhosseini2019] Abdolhosseini F, Ling H Y, Xie Z, et al. On learning symmetric locomotion[C]//Proceedings of the 12th ACM SIGGRAPH Conference on Motion, Interaction and Games. New York: ACM, 2019: 1-10.
  - 核验 B：DOI 10.1145/3359566.3360070（Crossref 的会议名为"Motion, Interaction and Games"，"12th ACM SIGGRAPH Conference on"是惯用全称，定稿前确认）。
- [@hakoda2026symmetry] Hakoda R, Liu Y, Hwang M, et al. Morphological symmetry-aware generalized policy network for deep reinforcement learning[J]. Frontiers in Robotics and AI, 2026, 13: 1816301.
  - 核验 A（开题 [16]）。
- [@wei2025msppo] Wei S, Chen X, Xie F, et al. Beyond topology: a morphological symmetry graph representation for locomotion policy learning[EB/OL]. arXiv: 2512.00727, 2025. https://arxiv.org/abs/2512.00727.
  - 核验 C：预印本。
- [@sartoretti2019] Sartoretti G, Paivine W, Shi Y, et al. Distributed learning of decentralized control policies for articulated mobile robots[J]. IEEE Transactions on Robotics, 2019, 35(5): 1109-1122.
  - 核验 B：DOI 10.1109/TRO.2019.2922493。
- [@yan2024masa] Yan S, Zhang B, Zhang Y, et al. Learning continuous control with geometric regularity from robot intrinsic symmetry[C]//2024 IEEE International Conference on Robotics and Automation (ICRA). Piscataway: IEEE, 2024: 49-55.
  - 核验 B：DOI 10.1109/ICRA57147.2024.10610949。
- [@liu2024masq] Liu Q, Guo J, Lin S, et al. MASQ: multi-agent reinforcement learning for single quadruped robot locomotion[EB/OL]. arXiv: 2408.13759, 2024. https://arxiv.org/abs/2408.13759.
  - 核验 C：预印本。
- [@liu2025mash] Liu Q, Zhang X, Tan M, et al. MASH: cooperative-heterogeneous multi-agent reinforcement learning for single humanoid robot locomotion[EB/OL]. arXiv: 2508.10423, 2025. https://arxiv.org/abs/2508.10423.
  - 核验 C：预印本。
- [@guo2025rolt] Guo L, Gao Y. Generalized locomotion in out-of-distribution conditions with robust transformer[C]//2025 IEEE/RSJ International Conference on Intelligent Robots and Systems (IROS). Piscataway: IEEE, 2025: 12554-12560.
  - 核验 B：DOI 10.1109/IROS60139.2025.11247492。
- [@guo2023demos] Guo Y, Jiang Z, Wang Y J, et al. Decentralized motor skill learning for complex robotic systems[J]. IEEE Robotics and Automation Letters, 2023, 8(9): 5791-5798.
  - 核验 B：Crossref 记录（DOI 10.1109/LRA.2023.3301274，2026-12-19 重核）。原稿按预印本著录，已改为正式发表。

## 五、工具与训练技巧

- [@robotlab] Fan Z, Shi H, Wang Z, et al. Robot-Lab: a unified platform for robot learning[EB/OL]. https://github.com/fan-ziqi/robot_lab. 【待补：作者全名、年份与访问日期核实后完善】
  - 核验：引自代码注释 `go2w_assets.py:1-6`；仓库许可证 Apache-2.0。

- [@toppo] Tang Y, Nguyen D, Ha D. Task-oriented prioritized proximal policy optimization[EB/OL]. arXiv: 2605.11473, 2026. https://arxiv.org/abs/2605.11473. 【待补：作者列表与年份待核实】
  - 核验：arXiv 编号引自 `supp_existing_results.md:472`，未在线核对。

- [@jiang2021plr] Jiang M, Grefenstette E, Rocktäschel T. Prioritized level replay[C]//Proceedings of the 38th International Conference on Machine Learning (ICML 2021). PMLR, 2021, 139: 4940-4950.
  - 核验：PMLR 卷号与页码取自 `supp_existing_results.md` 1.2 节。【待补：页码以 PMLR 官网为准核实】

## 五b、想引但著录信息还不全的（没有放进上面，正文未引用）

- Damage-Aware 已在本版补入第三节（sun2026damage），出版状态（页码、DOI、是否正式出版）未核，见 OPEN_ISSUES_FOR_USER.md。
- Joint-Health-Aware RL（arXiv 2610.41348）、FT-WBC（arXiv 2606.24466）、SG-CPG（arXiv 2609.25687）、CAPABLE（arXiv 2610.11971）、DEFT（arXiv 2602.02895）：资料库里有记录，本稿第 1 章没有用到。

## 六、平台资料（网络资源）

- [@unitree2026go2w] Unitree Robotics. Go2-W[EB/OL]. https://www.unitree.com/go2-w/. 【待补：访问日期】
  - 核验：URL 取自仓库 02_learning/platform/go2w.CN.md 的参考资料栏；规格数值（外形、重量、标称速度、轮胎、最大力矩）取自该文件第 191–223 行的记录，记录注明为厂商公开信息。本稿没有上网重新打开页面。
- [@unitree2026urdf] Unitree Robotics. go2w_description.urdf[EB/OL]. https://github.com/unitreerobotics/unitree_ros/blob/master/robots/go2w_description/urdf/go2w_description.urdf. 【待补：访问日期】
  - 核验：URL 取自仓库 02_learning/platform/go2w.CN.md 参考资料栏；关节限位、力矩与速度上限取自该文件 4.2 节的记录。
