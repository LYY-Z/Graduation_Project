# 参考文献核实表（2026-12-09）

输入：[state_of_the_art_2026-12-09.CN.md](state_of_the_art_2026-12-09.CN.md) 第 9 节参考文献表，以及第 7、8 节。另外加了几篇基础文献：PPO、Isaac Gym、Isaac Lab / Orbit、legged_gym、RMA、GRAM、Go2-W 轮足强化学习，还补充了期刊论文。

核实规则：每个字段只从一手题录来源取。来源包括 Crossref API、DOI 解析、OpenAlex、出版方页面（PMLR、NeurIPS、iclr.cc、Frontiers、期刊官网的 `citation_*` 元数据）、arXiv API（含 comment 和 journal_ref）。核不到的字段写"未核实"，不凭记忆填写。DBLP 和 OpenReview 被机器人验证页挡住，没有用上（见第 6 节）。

作者列表按出版物上的顺序全部列出。"核实页"一栏列的是确认字段的 URL：Crossref 记录统一写成 `api.crossref.org/works/<DOI>`。

---

## 表 A：期刊论文（已核实）

| # | 题目（以正式版为准） | 作者（全部） | 期刊，卷(期)，页/文章号，年 | DOI | 核实页 | 备注 |
|---|---|---|---|---|---|---|
| A1 | Learning quadrupedal locomotion over challenging terrain | Joonho Lee, Jemin Hwangbo, Lorenz Wellhausen, Vladlen Koltun, Marco Hutter | Science Robotics, 5(47), eabc5986, 2020 | 10.1126/scirobotics.abc5986 | Crossref | 师生蒸馏的经典来源；新增 |
| A2 | Learning agile and dynamic motor skills for legged robots | Jemin Hwangbo, Joonho Lee, Alexey Dosovitskiy, Dario Bellicoso, Vassilios Tsounis, Vladlen Koltun, Marco Hutter | Science Robotics, 4(26), eaau5872, 2019 | 10.1126/scirobotics.aau5872 | Crossref | 新增 |
| A3 | Learning robust perceptive locomotion for quadrupedal robots in the wild | Takahiro Miki, Joonho Lee, Jemin Hwangbo, Lorenz Wellhausen, Vladlen Koltun, Marco Hutter | Science Robotics, 7(62), eabk2822, 2022 | 10.1126/scirobotics.abk2822 | Crossref | 新增 |
| A4 | Learning robust autonomous navigation and locomotion for wheeled-legged robots | Joonho Lee, Marko Bjelonic, Alexander Reske, Lorenz Wellhausen, Takahiro Miki, Marco Hutter | Science Robotics, 9(89), eadi9641, 2024 | 10.1126/scirobotics.adi9641 | Crossref；arXiv 2405.01792 journal_ref 一致 | 轮足；新增 |
| A5 | Robots that can adapt like animals | Antoine Cully, Jeff Clune, Danesh Tarapore, Jean-Baptiste Mouret | Nature, 521(7553), 503-507, 2015 | 10.1038/nature14422 | Crossref；arXiv 1407.3501 的 DOI 字段 | 输入中的 IT&E |
| A6 | Extreme dynamic symmetry enables omnidirectional and multifunctional robots | Jiaxun Liu, Boxi Xia, Boyuan Chen | Science Robotics, 11(114), eaec1725, 2026 | 10.1126/scirobotics.aec1725 | Crossref；arXiv 2605.29254 journal_ref | 输入中的 Argus（N14） |
| A7 | Morphological symmetries in robotics | Daniel Ordoñez Apraez, Giulio Turrisi, Vladimir Kostic, Mario Martin, Antonio Agudo, Francesc Moreno-Noguer, Massimiliano Pontil, Claudio Semini, Carlos Mastalli | The International Journal of Robotics Research, 44(10-11), 1743-1766, 2025 | 10.1177/02783649241282422 | Crossref | 对称；新增 |
| A8 | Parkour in the wild: Learning a general and extensible agile locomotion policy using multi-expert distillation and RL fine-tuning | Nikita Rudin, Junzhe He, Joshua Aurand, Marco Hutter | The International Journal of Robotics Research, 卷期页**未分配**（网络首发 2026-06-03） | 10.1177/02783649261455067 | Crossref | 输入记为"预印本 2025"，实际已在 IJRR 网络首发；arXiv 题目大小写不同（"Parkour in the Wild: …"） |
| A9 | Not Only Rewards but Also Constraints: Applications on Legged Robot Locomotion | Yunho Kim, Hyunsik Oh, Jeonghyun Lee, Jinhyeok Choi, Gwanghyeon Ji, Moonkyu Jung, Donghoon Youm, Jemin Hwangbo | IEEE Transactions on Robotics, 40, 2984-3003, 2024 | 10.1109/TRO.2024.3400935 | Crossref；arXiv 2308.12517 comment | 输入"Kim 等 T-RO 2024"属实 |
| A10 | FT-Net: Learning Failure Recovery and Fault-Tolerant Locomotion for Quadruped Robots | Zeren Luo, Erdong Xiao, Peng Lu | IEEE Robotics and Automation Letters, 8(12), 8414-8421, 2023 | 10.1109/LRA.2023.3329766 | Crossref | |
| A11 | FT-CPG: Learning Central Pattern Generators for Fault-Tolerant Quadruped Locomotion Under Multi-Joint Failures | Pei Zhang, Zhaobo Hua, Qiyu Qiu, Jinliang Ding | IEEE Robotics and Automation Letters, 10(7), 6936-6943, 2025 | 10.1109/LRA.2025.3572772 | Crossref | DOI 是按题名检索得到的；它是否对应 Xplore 文档 11012730 未核实 |
| A12 | Fault Joint Detection and Adaptive Fault-Tolerant Control of Legged Robots Under Joint Partial Failures | Kaige Liu, Zhixiang Wang, Bolin Li, Lijun Zhu, Han Ding | IEEE Robotics and Automation Letters, 10(10), 10234-10241, 2025 | 10.1109/LRA.2025.3598620 | Crossref | 输入题目把"Fault-Tolerant Control"缩写成了"FTC" |
| A13 | Meta Reinforcement Learning of Locomotion Policy for Quadruped Robots With Motor Stuck | Ci Chen, Chao Li, Haojian Lu, Yue Wang, Rong Xiong | IEEE Transactions on Automation Science and Engineering, 22, 5551-5565, 2025（期号未分配） | 10.1109/TASE.2024.3424328 | Crossref | 输入 N6 写"2024"，那是在线优先年份，卷年为 2025 |
| A14 | Meta reinforcement learning for robust quadruped locomotion under joint failures | Likai Wu, Chee-Onn Chow, Wei Ru Wong, Joon Huang Chuah, Jeevan Kanesan, Meina Zhang | PLOS One, 21(10), e0361099, 2026 | 10.1371/journal.pone.0361099 | Crossref | 输入中的 ARER-MetaRL |
| A15 | Learning a unified fault-tolerant gait policy for quadruped robots under single-joint sudden free-swinging failures | Keisuke Matsuura, Noritaka Sato | Artificial Life and Robotics, 31(2), 405-417, 2026 | 10.1007/s10015-025-01110-5 | Crossref | **输入 N8 题目不全**（原写"Unified fault-tolerant gait policy under …"） |
| A16 | Fault-tolerant control of a mole cricket-inspired quadruped robot with functional arms under single-leg loss | Yuhe Guo, Hu Zhang, Yan Zhang, Chenxu Lu, Xinghua Lin, Hao Wang, Delei Fang | Advanced Bionics, 2(1), 33-46, 2026 | 10.1016/j.abs.2026.02.001 | Crossref | 输入中的 N13 |
| A17 | Decentralized Motor Skill Learning for Complex Robotic Systems | Yanjiang Guo, Zheyuan Jiang, Yen-Jen Wang, Jingyue Gao, Jianyu Chen | IEEE Robotics and Automation Letters, 8(9), 5791-5798, 2023 | 10.1109/LRA.2023.3301274 | Crossref；与 arXiv 2306.17411 题目、作者一致 | **输入把 DEMOS 记为预印本，实际已在 RA-L 发表** |
| A18 | Orbit: A Unified Simulation Framework for Interactive Robot Learning Environments | Mayank Mittal, Calvin Yu, Qinxi Yu, Jingzhou Liu, Nikita Rudin, David Hoeller, Jia Lin Yuan, Ritvik Singh, Yunrong Guo, Hammad Mazhar, Ajay Mandlekar, Buck Babich, Gavriel State, Marco Hutter, Animesh Garg | IEEE Robotics and Automation Letters, 8(6), 3740-3747, 2023 | 10.1109/LRA.2023.3270034 | Crossref；arXiv 2301.04195 journal_ref | Isaac Lab 的前身；Isaac Lab 本身见表 C |
| A19 | GRAM: Generalization in Deep RL With a Robust Adaptation Module | James Queeney, Xiaoyi Cai, Alexander Schperberg, Radu Corcodel, Mouhacine Benosman, Jonathan P. How | IEEE Robotics and Automation Letters, 11(2), 2218-2225, 2026 | 10.1109/LRA.2025.3641155 | Crossref；arXiv 2412.04323 comment | 基础文献 |
| A20 | Scaling Rough Terrain Locomotion With Automatic Curriculum Reinforcement Learning | Ziming Li, Chenhao Li, Marco Hutter | IEEE Robotics and Automation Letters, 11(8), 9295-9302, 2026 | 10.1109/LRA.2026.3703486 | Crossref；与 arXiv 2601.17428 作者一致 | **输入把 LP-ACRL 记为预印本，实际已在 RA-L 发表** |
| A21 | CTS: Concurrent Teacher-Student Reinforcement Learning for Legged Locomotion | Hongxi Wang, Haoxiang Luo, Wei Zhang, Hua Chen | IEEE Robotics and Automation Letters, 9(11), 9191-9198, 2024 | 10.1109/LRA.2024.3457379 | Crossref | 师生训练；新增 |
| A22 | Morphological symmetry-aware generalized policy network for deep reinforcement learning | Ryo Hakoda, Yubin Liu, Matthew Hwang, Yoshihiro Sato, Jun Takamatsu, Katsushi Ikeuchi, Takeshi Oishi | Frontiers in Robotics and AI, 13, 1816301, 2026 | 10.3389/frobt.2026.1816301 | Crossref；https://www.frontiersin.org/articles/10.3389/frobt.2026.1816301/full | **输入写"Frontiers 预印本"，实际已正式发表**。Frontiers 页面列有一条勘误（10.3389/frobt.2026.1904541），未打开 |
| A23 | Long-distance real-world navigation of the legged-wheeled robot Go2-W using deep reinforcement learning | Takaaki Matsuzawa, Kiyoshi Irie, Tomoaki Yoshida, Taro Suzuki, Yoshitaka Hara, Masahiro Tomono | ROBOMECH Journal, 13(1), 31, 2026 | 10.1186/s40648-026-00363-4 | Crossref；与 arXiv 2606.21387 作者一致 | Go2-W 轮足强化学习；新增 |
| A24 | 基于深度强化学习的双足机器人斜坡步态控制方法 | 吴晓光, 刘绍维, 杨磊, 邓文强, 贾哲恒 | 自动化学报, 47(8), 1976-1987, 2021 | 10.16383/j.aas.c190547 | https://www.aas.net.cn/cn/article/doi/10.16383/j.aas.c190547（页面 citation_* 元数据） | 中文；英文题名未核实。该 DOI 前缀不在 Crossref，解析走 chndoi.org |
| A25 | 基于预训练—微调框架的四足机器人结构—控制协同设计 | 陈词, 余纪宇, 李超, 陆豪健, 高洪波, 熊蓉, 王越 | 机器人, 47(5), 625-635, 2025 | 10.13973/j.cnki.robot.240239 | https://robot.sia.cn/article/cstr/32165.14.robot.240239（citation_* 元数据） | 中文；与主题只是间接相关（强化学习结构—控制协同设计） |
| A26 | 基于深度仲裁策略的四足机器人步态学习 | 朱晓庆, 陈江涛, 张思远, 刘鑫源, 阮晓钢 | 北京理工大学学报（页面元数据刊名为"北京理工大学学报自然版"）, 43(11), 1197-1204, 2023 | 10.15918/j.tbit1001-0645.2022.213 | https://journal.bit.edu.cn/zr/article/doi/10.15918/j.tbit1001-0645.2022.213（citation_* 元数据） | 中文 |

A1–A5、A7、A21、A23–A26 是这次新增的期刊论文。A24–A26 的元数据我在页面上逐条复核过。英文期刊记录用 Crossref 逐条复核过。

## 表 B：会议论文（已核实）

| # | 题目（正式版） | 作者（全部） | 会议论文集，页码，年 | DOI | 核实页 | 备注 |
|---|---|---|---|---|---|---|
| B1 | Learning to Walk in Minutes Using Massively Parallel Deep Reinforcement Learning | Nikita Rudin, David Hoeller, Philipp Reist, Marco Hutter | Conference on Robot Learning（CoRL 2021），PMLR 164，91-100；PMLR 出版于 2022-01-11 | 无（PMLR 不分配） | https://proceedings.mlr.press/v164/rudin22a.html | legged_gym |
| B2 | RMA: Rapid Motor Adaptation for Legged Robots | Ashish Kumar, Zipeng Fu, Deepak Pathak, Jitendra Malik | Robotics: Science and Systems XVII，2021，页码无 | 10.15607/RSS.2021.XVII.011 | Crossref | |
| B3 | Isaac Gym: High Performance GPU Based Physics Simulation For Robot Learning | Viktor Makoviychuk, Lukasz Wawrzyniak, Yunrong Guo, Michelle Lu, Kier Storey, Miles Macklin, David Hoeller, Nikita Rudin, Arthur Allshire, Ankur Handa, Gavriel State | Proceedings of the Neural Information Processing Systems Track on Datasets and Benchmarks, vol. 1, 2021，页码无 | 无 | https://datasets-benchmarks-proceedings.neurips.cc/paper_files/paper/2021/hash/28dd2c7955ce926456240b2ff0100bde-Abstract-round2.html | 正式版写"GPU Based"，arXiv 版写"GPU-Based" |
| B4 | LocoFormer: Generalist Locomotion via Long-context Adaptation | Min Liu, Deepak Pathak, Ananye Agarwal | Conference on Robot Learning（CoRL 2025），PMLR 305，532-546，2025 | 无 | https://proceedings.mlr.press/v305/liu25a.html | 解决了第 8 节第 7 条：确为 CoRL 2025 |
| B5 | Contrastive Forward Prediction Reinforcement Learning for Adaptive Fault-Tolerant Legged Robots | Yangqing Fu, Yang Zhang, Qiyue Yang, Liyun Yan, Zhanxiang Cao, Yue Gao | Conference on Robot Learning（CoRL 2025），PMLR 305，3285-3303，2025 | 无 | https://proceedings.mlr.press/v305/fu25b.html | CeIRL（N1） |
| B6 | Robot Parkour Learning | Ziwen Zhuang, Zipeng Fu, Jianren Wang, Christopher G. Atkeson, Sören Schwertfeger, Chelsea Finn, Hang Zhao | Conference on Robot Learning（CoRL 2023），PMLR 229，73-92，2023 | 无 | https://proceedings.mlr.press/v229/zhuang23a.html | arXiv 上写"Christopher Atkeson" |
| B7 | Towards Embodiment Scaling Laws in Robot Locomotion | Bo Ai, Liu Dai, Nico Bohlinger, Dichen Li, Tongzhou Mu, Zhanxin Wu, K. Fay, Henrik I Christensen, Jan Peters, Hao Su | Conference on Robot Learning（CoRL 2025），PMLR 305，3483-3515，2025 | 无 | https://proceedings.mlr.press/v305/ai25a.html | |
| B8 | Body Transformer: Leveraging Robot Embodiment for Policy Learning | Carmelo Sferrazza, Dun-Ming Huang, Fangchen Liu, Jongmin Lee, Pieter Abbeel | Conference on Robot Learning（CoRL 2024），PMLR 270，3407-3424，2025 年出版 | 无 | https://proceedings.mlr.press/v270/sferrazza25a.html | |
| B9 | One Policy to Run Them All: an End-to-end Learning Approach to Multi-Embodiment Locomotion | Nico Bohlinger, Grzegorz Czechmanowski, Maciej Piotr Krupka, Piotr Kicki, Krzysztof Walas, Jan Peters, Davide Tateo | Conference on Robot Learning（CoRL 2024），PMLR 270，3356-3378，2025 年出版 | 无 | https://proceedings.mlr.press/v270/bohlinger25a.html | URMA；**输入写"预印本 2024"，实际是 CoRL 2024** |
| B10 | TGRL: An Algorithm for Teacher Guided Reinforcement Learning | Idan Shenfeld, Zhang-Wei Hong, Aviv Tamar, Pulkit Agrawal | ICML 2023，PMLR 202，31077-31093，2023 | 无 | https://proceedings.mlr.press/v202/shenfeld23a.html | |
| B11 | One Policy to Control Them All: Shared Modular Policies for Agent-Agnostic Control | Wenlong Huang, Igor Mordatch, Deepak Pathak | ICML 2020，PMLR 119，4455-4464，2020 | 无 | https://proceedings.mlr.press/v119/huang20d.html | SMP |
| B12 | Morphological-Symmetry-Equivariant Heterogeneous Graph Neural Network for Robotic Dynamics Learning | Fengze Xie, Sizhe Wei, Yue Song, Yisong Yue, Lu Gan | L4DC 2025，PMLR 283，1392-1405，2025 | 无 | https://proceedings.mlr.press/v283/xie25a.html | MS-HGNN |
| B13 | Gradient Surgery for Multi-Task Learning | Tianhe Yu, Saurabh Kumar, Abhishek Gupta, Sergey Levine, Karol Hausman, Chelsea Finn | Advances in Neural Information Processing Systems 33（NeurIPS 2020），5824-5836 | 无 | https://proceedings.neurips.cc/paper_files/paper/2020/hash/3fe78a8acf5fda99de95303940a2420c-Abstract.html | PCGrad |
| B14 | Automatic Data Augmentation for Generalization in Reinforcement Learning | Roberta Raileanu, Maxwell Goldstein, Denis Yarats, Ilya Kostrikov, Rob Fergus | Advances in Neural Information Processing Systems 34（NeurIPS 2021），5402-5415 | 无 | https://proceedings.neurips.cc/paper_files/paper/2021/hash/2b38c2df6a49b97f706ec9148ce48d86-Abstract.html | DrAC。**输入写"预印本 2020"，实际是 NeurIPS 2021**；正式版题目去掉了"Deep" |
| B15 | In Defense of the Unitary Scalarization for Deep Multi-Task Learning | Vitaly Kurin, Alessandro De Palma, Ilya Kostrikov, Shimon Whiteson, Pawan K Mudigonda（arXiv 写作 M. Pawan Kumar） | Advances in Neural Information Processing Systems 35，12169-12183，2022 | 10.52202/068431-0884 | Crossref | |
| B16 | MetaMorph: Learning Universal Controllers with Transformers | Agrim Gupta, Linxi Fan（iclr.cc 写作 Jim Fan）, Surya Ganguli, Li Fei-Fei | ICLR 2022（无页码） | 无 | https://iclr.cc/virtual/2022/poster/6939 | OpenReview 被挡，只用 iclr.cc 核实 |
| B17 | My Body is a Cage: the Role of Morphology in Graph-Based Incompatible Control | Vitaly Kurin, Maximilian Igl, Tim Rocktäschel, Wendelin Boehmer, Shimon Whiteson | ICLR 2021（无页码） | 无 | https://iclr.cc/virtual/2021/poster/2942 | Amorpheus；子代理核实，我未复核 |
| B18 | Learning to Adapt in Dynamic, Real-World Environments through Meta-Reinforcement Learning | Anusha Nagabandi, Ignasi Clavera, Simin Liu, Ronald S. Fearing, Pieter Abbeel, Sergey Levine, Chelsea Finn | ICLR 2019（无页码） | 无 | https://iclr.cc/virtual/2019/poster/1073 | |
| B19 | Symmetry Considerations for Learning Task Symmetric Robot Policies | Mayank Mittal, Nikita Rudin, Victor Klemm, Arthur Allshire, Marco Hutter | 2024 IEEE International Conference on Robotics and Automation (ICRA)，7433-7439，2024 | 10.1109/ICRA57147.2024.10611493 | Crossref | |
| B20 | Leveraging Symmetry in RL-based Legged Locomotion Control | Zhi Su, Xiaoyu Huang, Daniel Ordoñez-Apraez, Yunfei Li, Zhongyu Li, Qiayuan Liao, Giulio Turrisi, Massimiliano Pontil, Claudio Semini, Yi Wu, Koushil Sreenath | 2024 IEEE/RSJ International Conference on Intelligent Robots and Systems (IROS)，6899-6906，2024 | 10.1109/IROS58592.2024.10802439 | Crossref；arXiv journal_ref | |
| B21 | On Learning Symmetric Locomotion | Farzad Abdolhosseini, Hung Yu Ling, Zhaoming Xie, Xue Bin Peng, Michiel van de Panne | MIG '19: Motion, Interaction and Games（ACM），1-10，2019 | 10.1145/3359566.3360070 | Crossref | |
| B22 | ESP: Exploiting Symmetry Prior for Multi-Agent Reinforcement Learning | Xin Yu, Rongye Shi, Pu Feng, Yongkai Tian, Jie Luo, Wenjun Wu | ECAI 2023（Frontiers in Artificial Intelligence and Applications，IOS Press），2023；**卷号、页码未核实** | 10.3233/FAIA230609 | Crossref | |
| B23 | Learning to Locomote: Understanding How Environment Design Matters for Deep Reinforcement Learning | Daniele Reda, Tianxin Tao, Michiel van de Panne | MIG '20: Motion, Interaction and Games（ACM），1-10，2020 | 10.1145/3424636.3426907 | Crossref | |
| B24 | CaT: Constraints as Terminations for Legged Locomotion Reinforcement Learning | Elliot Chane-Sane, Pierre-Alexandre Leziart, Thomas Flayols, Olivier Stasse, Philippe Souères, Nicolas Mansard | 2024 IEEE/RSJ IROS，13303-13310，2024 | 10.1109/IROS58592.2024.10802334 | Crossref | **输入写"IROS 未核"，现已核实** |
| B25 | Scalable Multi-Objective Robot Reinforcement Learning through Gradient Conflict Resolution | Humphrey Munn, Brendan Tidd, Peter Böhm, Marcus Gallagher, David Howard | 2026 IEEE ICRA，9154-9161，2026 | 10.1109/ICRA57385.2026.11695973 | Crossref | GCR-PPO；**输入写"预印本"** |
| B26 | MoE-Loco: Mixture of Experts for Multitask Locomotion | Runhan Huang, Shaoting Zhu, Yilun Du, Hang Zhao | 2025 IEEE/RSJ IROS，14218-14225，2025 | 10.1109/IROS60139.2025.11246585 | Crossref | **输入写"预印本"** |
| B27 | Adaptive Control Strategy for Quadruped Robots in Actuator Degradation Scenarios | Xinyuan Wu, Wentao Dong, Hang Lai, Yong Yu, Ying Wen | DAI '23: The Fifth International Conference on Distributed Artificial Intelligence（ACM），1-13，2023 | 10.1145/3627676.3627686 | Crossref；arXiv DOI 字段 | 输入题目里的"ADAPT:"前缀在正式版和 arXiv 版题目中都没有 |
| B28 | Multi-Task Learning of Active Fault-Tolerant Controller for Leg Failures in Quadruped robots | Taixian Hou, Jiaxin Tu, Xiaofei Gao, Zhiyan Dong, Peng Zhai, Lihua Zhang | 2024 IEEE ICRA，9758-9764，2024 | 10.1109/ICRA57147.2024.10610151 | Crossref；arXiv comment | 输入写"ICRA 2024"，属实 |
| B29 | Learning Quadrupedal Locomotion with Impaired Joints Using Random Joint Masking | Mincheol Kim, Ukcheol Shin, Jung-Yup Kim | 2024 IEEE ICRA，9751-9757，2024 | 10.1109/ICRA57147.2024.10610088 | Crossref | **输入写"ICRA 2024（未核）"，现已核实** |
| B30 | DreamFLEX: Learning Fault-Aware Quadrupedal Locomotion Controller for Anomaly Situation in Rough Terrains | Seunghyun Lee, I Made Aswin Nahrendra, Dongkyu Lee, Byeongho Yu, Minho Oh, Hyeonwoo Lee, Hyun Myung | 2025 IEEE ICRA，16001-16007，2025 | 10.1109/ICRA55743.2025.11127805 | Crossref | **正式版有 7 位作者，比 arXiv 版多一位 Hyeonwoo Lee** |
| B31 | TOLEBI: Learning Fault-Tolerant Bipedal Locomotion via Online Status Estimation and Fallibility Rewards | Hokyun Lee, Woo-Jeong Baek, Junhyeok Cha, Jaeheung Park | 2026 IEEE ICRA，15924-15931，2026 | 10.1109/ICRA57385.2026.11696600 | Crossref | |
| B32 | Learning Fault-Tolerant Locomotion with Adaptive Gait Timing | Giovanbattista Gravina, Luca Rossini, Carlo Rizzardo, Arturo Laurenzi, Nikos Tsagarakis | 2026 IEEE/RSJ IROS，1037-1044，2026 | 10.1109/IROS61738.2026.11777386 | Crossref | |
| B33 | Bio-Inspired Plastic Neural Networks for Zero-Shot Out-of-Distribution Generalization in Complex Animal-Inspired Robots | Binggwong Leung, Worasuchad Haomachai, Joachim Winther Pedersen, Sebastian Risi, Poramate Manoonpong | 2025 IEEE/RSJ IROS，13384-13391，2025 | 10.1109/IROS60139.2025.11247433 | Crossref | Plastic NN（N15）；**输入写"预印本"** |
| B34 | Fault-Aware Robust Control via Adversarial Reinforcement Learning | Fan Yang, Chao Yang, Di Guo, Huaping Liu, Fuchun Sun | 2021 IEEE 11th Annual International Conference on CYBER Technology in Automation, Control, and Intelligent Systems (CYBER)，109-115，2021 | 10.1109/CYBER53097.2021.9588329 | Crossref | **输入写"预印本 2020"** |
| B35 | Deep Reinforcement Learning for Single-Shot Diagnosis and Adaptation in Damaged Robots | Shresth Verma, Haritha S. Nair, Gaurav Agarwal, Joydip Dhar, Anupam Shukla | Proceedings of the 7th ACM IKDD CoDS and 25th COMAD（ACM），82-89，2020 | 10.1145/3371158.3371168 | Crossref | DA-PPO；**输入写"预印本 2019"** |
| B36 | Towards Fault-tolerant Quadruped Locomotion with Reinforcement Learning | Dikai Liu, Jianxiong Yin, Simon See | 2024 IEEE Conference on Artificial Intelligence (CAI)，1438-1441，2024 | 10.1109/CAI59869.2024.00257 | Crossref | N5。作者与"Saving the Limping"有重叠；两者是否为同一工作未核实 |
| B37 | A Residual Meta-Reinforcement Learning Method for Training Fault-Tolerant Policies for Quadruped Robots | Ci Chen, Chao Li, Rong Xiong, Hongbo Gao, Yue Wang | 2023 IEEE International Conference on Unmanned Systems (ICUS)，919-924，2023 | 10.1109/ICUS58632.2023.10318421 | Crossref | N12 |
| B38 | Meta-Reinforcement Learning of Hierarchical Fault-Tolerant Controller for Multiple Leg Failures in Hexapod robots | Tengye Xu, Zhe Yang, Qinyuan Ren | 2024 IEEE International Conference on Cybernetics and Intelligent Systems (CIS) and IEEE International Conference on Robotics, Automation and Mechatronics (RAM)，297-302，2024 | 10.1109/CIS-RAM61939.2024.10673134 | Crossref | 输入中"六足多腿元学习"（出处未核）现已核实；DOI 后缀与 Xplore 文档号 10673134 一致 |
| B39 | Efficient and Progressive Multi-Task Reinforcement Learning for Fault-Tolerant Hexapod Locomotion | Shichang Huang, Minhua Zheng, Zhe Peng | 2025 International Conference on Information and Automation (ICIA)，319-324，2025 | 10.1109/ICIA64617.2025.11277920 | Crossref | **N10 的题目与输入不符**（输入写"PMTRL-CPG: …"） |
| B40 | Learning Fault-Tolerant Quadruped Locomotion with Unknown Motor Failure Using Reliability Reward | Shuhan Wang, Chuanlin Zhao, Letian Qian, Xin Luo | Intelligent Robotics and Applications（ICIRA 2024），Lecture Notes in Computer Science（Springer Nature Singapore），129-143，2025；LNCS 卷号未核实 | 10.1007/978-981-96-0783-9_10 | Crossref | N7；出版年是 2025 |
| B41 | Learning Latent Prior for Rapid Adaptation of Legged Robots to Unexpected Amputation | Sunghyun Park, Yoonbyung Chai, Seungyup Ka, Hyeonseong Kim, Sangbeom Park, Kevin Gim, Joohyung Kim, Sungjoon Choi | Pattern Recognition and Computer Vision，LNCS（Springer Nature Singapore），78-92，2025（网络版 2025-11-09）；LNCS 卷号未核实 | 10.1007/978-981-95-4398-4_6 | Crossref | N9。**输入写 ACPR 2025，但 Crossref 的书名是"Pattern Recognition and Computer Vision"，这是 PRCV 论文集常用的书名；具体是哪个会议未核实** |

## 表 C：只有预印本（或已录用、论文集未出）

作者和题目取自 arXiv API；"有无正式版"的判断依据是 Crossref 题名检索、OpenAlex 和 arXiv comment 都没有找到正式版。

| 简称 | 题目（arXiv） | 作者（全部） | 编号 / 首次提交 | arXiv comment | 链接 |
|---|---|---|---|---|---|
| ReLimb | ReLimb: Recovering Locomotion After Limb Loss with One Policy on a Wheel-Legged Robot | Zong Chen, Fei Pan, Xuebin Li, Xiang Zou, Yifei Jiang, Zhifei Teng, Bo Feng, Min Li, Zhouping Yin, Yiqun Li | arXiv:2612.08960（2026-12-05） | 7 pages, 5 figures. Preliminary version; the complete paper will follow in a later revision | https://arxiv.org/abs/2612.08960 |
| AcL | AcL: Action Learner for Fault-Tolerant Quadruped Locomotion Control | Tianyu Xu, Yaoyu Cheng, Pinxi Shen, Lin Zhao | arXiv:2503.21401（2025-03-27） | 无 | https://arxiv.org/abs/2503.21401 |
| Saving the Limping | Saving the Limping: Fault-tolerant Quadruped Locomotion via Reinforcement Learning | Dikai Liu, Tianwei Zhang, Jianxiong Yin, Simon See | arXiv:2210.00474（2022-10-02） | submitted to IEEE RA-L（没有录用记录；Crossref 和 OpenAlex 都查不到 RA-L 版） | https://arxiv.org/abs/2210.00474 |
| UMC | UMC: Unified Resilient Controller for Legged Robots with Joint Malfunctions | Yu Qiu, Xin Lin, Jingbo Wang, Xiangtai Li, Lu Qi, Ming-Hsuan Yang | arXiv:2502.03035（2025-02-05） | 无 | https://arxiv.org/abs/2502.03035 |
| 关节健康感知 | Joint-Health-Aware Reinforcement Learning for Robust Robot Control Under Actuator Degradation | Haifa Zhang, Yijing Wang, Zhiqiang Zuo | arXiv:2610.41348（2026-10-30） | 无 | https://arxiv.org/abs/2610.41348 |
| 高阶结构 | Higher-Order Morphology Priors for Quadruped Reinforcement Learning Under Actuator Degradation | Derek You, Zafir Shamsi, Keqin Wang, Christine Allen-Blanchette | arXiv:2610.10934（2026-10-07） | Accepted to IROS Workshop BLPC 2026（研讨会，不算正式论文集） | https://arxiv.org/abs/2610.10934 |
| MS-PPO | Beyond Topology: A Morphological Symmetry Graph Representation for Locomotion Policy Learning | Sizhe Wei, Xulin Chen, Fengze Xie, Garrett Ethan Katz, Zhenyu Gan, Lu Gan | arXiv:2512.00727（2025-11-30） | 只有项目页 | https://arxiv.org/abs/2512.00727 |
| IIT MoE-FT | Mixture-of-Experts RL for Fault-Tolerant Legged Locomotion | Giulio Turrisi, Ozan Pali, Luca Oneto, Claudio Semini | arXiv:2606.25965（2026-06-24） | 无 | https://arxiv.org/abs/2606.25965 |
| FT-WBC | FT-WBC: Learning Fault-Tolerant Whole-Body Control for Legged Loco-Manipulation | Yudong Zhong, Pengfei Mai, Sikai Guo, Jiahang Cao, Zhihai Bi, Qiuyue Liu, Ziyan Feng, Jinni Zhou, Jun Ma | arXiv:2606.24466（2026-06-23） | 无 | https://arxiv.org/abs/2606.24466 |
| ACDR | Reinforcement Learning with Adaptive Curriculum Dynamics Randomization for Fault-Tolerant Robot Control | Wataru Okamoto, Hiroshi Kera, Kazuhiko Kawamoto | arXiv:2111.10005（2021-11-19） | submitted to the IEEE（没有找到正式版） | https://arxiv.org/abs/2111.10005 |
| SG-CPG | SG-CPG: Severity-Gated Central Pattern Generators for Adaptive Quadruped Locomotion under Continuous Actuator Degradation | Adarsh Kumar Kosta, Kaushik Roy | arXiv:2609.25687（2026-09-22） | 8 pages, 5 figures, 5 tables | https://arxiv.org/abs/2609.25687 |
| SGMA | Symmetry-Guided Memory Augmentation for Efficient Locomotion Learning | Kaixi Bao, Chenhao Li, Yarden As, Andreas Krause, Marco Hutter | arXiv:2502.01521（2025-02-03） | 无 | https://arxiv.org/abs/2502.01521 |
| Rapid Embodiment（N4） | Rapid Embodiment Adaptation for Quadrupedal Locomotion | Dichen Li, Bo Ai, Nico Bohlinger, Jan Peters, Hao Su, Henrik I. Christensen | arXiv:2608.01506（2026-08-02） | 无 | https://arxiv.org/abs/2608.01506 |
| Persistent Profile（N16） | Persistent Profile-Guided Reset-Free Recovery Improves Final Gait Selection after Irreversible Leg Damage | Minjoong Kim | arXiv:2610.20838（2026-10-14） | 7 pages, 4 figures, 3 tables | https://arxiv.org/abs/2610.20838 |
| N11 | Active Self-Diagnosis and Diagnosis-Gated Heterogeneous Recovery for Quadruped Locomotion under Actuator Faults | Yuxiang Tian | SSRN 预印本，2026，DOI 10.2139/ssrn.7345456（Crossref 类型为 posted-content） | — | https://api.crossref.org/works/10.2139/ssrn.7345456 |
| CAPABLE | CAPABLE: Capability-Aware Policy Adaptation via Behavioral Latent Encoding | Mohammad Khoshnazar, Mohammad Dehghani Tezerjani, Deyuan Qu, Zhiyuan Gao, Yanxiang Zhan, Jeroen Schafer, Andrew Melnik, Qing Yang, Michael Beetz | arXiv:2610.11971（2026-10-08） | 无 | https://arxiv.org/abs/2610.11971 |
| Residual Fault Adaptation | Residual Fault Adaptation for Dexterous In-Hand Manipulation Under Runtime Joint Faults | Linan Deng, Xing Liu, Lin Hong, Feng Hua, Guijun Ma, Zuogong Yue, Fumin Zhang | arXiv:2609.17404（2026-09-15） | 无 | https://arxiv.org/abs/2609.17404 |
| 超网络固定翼 | Learning Families of Fixed-Wing Aircraft Control Policies with Hypernetwork-Conditioned Reinforcement Learning | Dennis Marquis, Mazen Farhood | arXiv:2604.03392（2026-04-03） | 无 | https://arxiv.org/abs/2604.03392 |
| Kickstarting | Kickstarting Deep Reinforcement Learning | Simon Schmitt, Jonathan J. Hudson, Augustin Zidek, Simon Osindero, Carl Doersch, Wojciech M. Czarnecki, Joel Z. Leibo, Heinrich Kuttler, Andrew Zisserman, Karen Simonyan, S. M. Ali Eslami | arXiv:1803.03835（2018-03-10） | 无 | https://arxiv.org/abs/1803.03835 |
| Barkour | Barkour: Benchmarking Animal-level Agility with Quadruped Robots | Ken Caluwaerts 等 44 人（完整名单见 arXiv 页面；首位 Ken Caluwaerts，末位 Jie Tan） | arXiv:2305.14654（2023-05-24） | 17 pages, 19 figures | https://arxiv.org/abs/2305.14654 |
| TOPPO | TOPPO: Rethinking PPO for Multi-Task Reinforcement Learning with Critic Balancing | Yuanpeng Li, Gefei Lin, Annie Qu, Rui Miao | arXiv:2605.11473（2026-05-12） | 已录用 NeurIPS 2026；有海报页 https://neurips.cc/virtual/2026/poster/153864，但论文集尚未上线（2026 年论文集目录返回 404），页码未核实 | https://arxiv.org/abs/2605.11473 |
| HORIZON | HORIZON: Recoverability-Governed Curriculum for Physical-Domain Scaling | Chenhao Bai, Liqin Lu, Kaijun Wang, Hui Chen, Jin-Chuan Shi, Yuyang Liu, Hao Chen, Chunhua Shen | arXiv:2606.05143（2026-06-03） | 16 pages, 9 figures | https://arxiv.org/abs/2606.05143 |
| SHOES | SHOES: Sim-to-real Hardware-adaptation via On-policy Expansion of Skills for Legged Robots | Kota Tsuruhara, Tsung-Yuan Chen, Kento Kawaharazuka | arXiv:2610.16457（2026-10-12） | 作者自称已录用 CoRL 2026；论文集未找到 | https://arxiv.org/abs/2610.16457 |
| MASQ | MASQ: Multi-Agent Reinforcement Learning for Single Quadruped Robot Locomotion | Qi Liu, Jingxiang Guo, Sixu Lin, Shuaikang Ma, Jinxuan Zhu, Yanjie Li | arXiv:2408.13759（2024-08-25） | 无。ICML 2025 论文集（PMLR 267）目录中没有这篇 | https://arxiv.org/abs/2408.13759 |
| PPO | Proximal Policy Optimization Algorithms | John Schulman, Filip Wolski, Prafulla Dhariwal, Alec Radford, Oleg Klimov | arXiv:1707.06347（2017-07-20） | 无；没有正式发表版本 | https://arxiv.org/abs/1707.06347 |
| Isaac Lab | Isaac Lab: A GPU-Accelerated Simulation Framework for Multi-Modal Robot Learning | 团体作者"NVIDIA"，其后列 105 位个人作者（首位 Mayank Mittal，次位 Pascal Roth） | arXiv:2511.04831（2025-11-06） | 只有代码链接 | https://arxiv.org/abs/2511.04831 |

## 表 D：核不到或有问题的条目

| 条目 | 问题 | 处理建议 |
|---|---|---|
| Pain-inspired（N2）"Damage-Aware Quadruped Locomotion …"，OpenReview JwpvRd730L | OpenReview 网页和 API 都返回机器人验证（403）；Crossref、OpenAlex、arXiv 都查不到这个题目。题目、作者、"CoRL 2026 海报"的说法全部未核实 | 用浏览器手动打开 OpenReview 核实；核实前不引用 |
| HAFT（N3），OpenReview 0v4s00VQIr | 同上；ICLR 2027 正在投稿，本身也不是正式发表 | 不放进开题参考文献 |
| REACH | 输入里没有任何出处；arXiv 和 Crossref 检索都没有对得上的论文 | 删除，或先找到原始出处 |
| 《装备制造技术》2025 年第 3 期 TD3 四足关节故障步态 | cbpt.cnki 页面 302 跳转到验证码页，什么都没拿到 | 用学校账号在知网手动核实 |
| NerveNet（ICLR 2018） | 只有 OpenAlex 记录（Tingwu Wang, Renjie Liao, Jimmy Lei Ba, Sanja Fidler；ICLR 2018；openreview S1sqHMZCb）；OpenReview 和 DBLP 被挡，没有拿到一手页面 | 引用前在 iclr.cc 或 OpenReview 手动核实 |
| UMC 的题目 | 输入的题目"UMC: A Unified Approach for Resilient Control of Legged Robots Across Masked Malfunction Training"在 arXiv、Crossref、OpenAlex 都查不到；arXiv 当前题目是"UMC: Unified Resilient Controller for Legged Robots with Joint Malfunctions" | 按 arXiv 题目引用 |
| MASQ "ICML 2025" | PMLR 267 目录里没有，OpenAlex 只有预印本。第 8 节第 8 条的结论：是预印本，ICML 2025 的说法不成立 | 按预印本引用 |
| Saving the Limping "RA-L 投稿" | 没有找到 RA-L 版。同一批作者（少一人）在 IEEE CAI 2024 发表过一篇 4 页短文（B36）；两者关系未核实 | 不要写成 RA-L |
| N8、N10、FT-CPG、Liu RA-L 2025、N6、六足元学习、CeIRL | 输入题目被缩写或不全；N10 完全是另一个题目 | 一律以表 A/B 的正式题目为准 |
| N9 出处 | 输入写 ACPR 2025；Crossref 书名为"Pattern Recognition and Computer Vision"，会议名未核实 | 引用时写书名，不写会议缩写 |
| DreamFLEX 作者 | 正式版 7 人，arXiv 版 6 人 | 以 Crossref 为准 |
| FT-CPG 与 Xplore 11012730 | DOI 是按题名检索得到的；文档号和 DOI 的对应关系未核实 | 以 DOI 为准 |
| 输入里状态写错（实际已正式发表） | DEMOS（RA-L 2023）、LP-ACRL（RA-L 2026）、Parkour in the Wild（IJRR 2026）、Hakoda（Frontiers 2026）、DrAC（NeurIPS 2021）、URMA（CoRL 2024）、GCR-PPO（ICRA 2026）、MoE-Loco（IROS 2025）、Plastic NN（IROS 2025）、Fault-Aware 对抗（CYBER 2021）、DA-PPO（CoDS-COMAD 2020） | 回改 state_of_the_art 第 9 节 |
| 第 8 节第 7 条（LocoFormer 出处） | 已解决：CoRL 2025，PMLR 305: 532-546 | — |
| ESP 页码 | Crossref 没有给出 FAIA 卷号和页码 | 引用时写 DOI，页码留空 |
| 控制与决策 2024, 39(5)《基于环境反馈机制的四足机器人运动技能学习》 | 子代理只在检索摘要里看到；DOI 解析停在 chndoi 中转页，没有拿到元数据 | 未收入；需要时去期刊官网手动核实 |
| rsl_rl 对称扩展 | 是代码，不是文献 | 不进参考文献表；可以放脚注 |
| CAPABLE | 是机械臂（输入第 8 节第 13 条已注明） | 与主题无关，不引用 |

---

## 第 5 部分：GB/T 7714-2015 顺序编码格式（只含表 A、表 B）

格式说明：作者超过 3 人时，只写前 3 人加"et al."（中文写"等"）。外文作者姓全大写，名缩写为首字母、不加点。出版地都没有核实，按标准写"[S.l.]"。出版者只在一手来源给出时才写，否则写"[s.n.]"。没有页码的会议论文不写页码。

### 期刊论文 [J]

[1] LEE J, HWANGBO J, WELLHAUSEN L, et al. Learning quadrupedal locomotion over challenging terrain[J]. Science Robotics, 2020, 5(47): eabc5986. DOI: 10.1126/scirobotics.abc5986.

[2] HWANGBO J, LEE J, DOSOVITSKIY A, et al. Learning agile and dynamic motor skills for legged robots[J]. Science Robotics, 2019, 4(26): eaau5872. DOI: 10.1126/scirobotics.aau5872.

[3] MIKI T, LEE J, HWANGBO J, et al. Learning robust perceptive locomotion for quadrupedal robots in the wild[J]. Science Robotics, 2022, 7(62): eabk2822. DOI: 10.1126/scirobotics.abk2822.

[4] LEE J, BJELONIC M, RESKE A, et al. Learning robust autonomous navigation and locomotion for wheeled-legged robots[J]. Science Robotics, 2024, 9(89): eadi9641. DOI: 10.1126/scirobotics.adi9641.

[5] CULLY A, CLUNE J, TARAPORE D, et al. Robots that can adapt like animals[J]. Nature, 2015, 521(7553): 503-507. DOI: 10.1038/nature14422.

[6] LIU J, XIA B, CHEN B. Extreme dynamic symmetry enables omnidirectional and multifunctional robots[J]. Science Robotics, 2026, 11(114): eaec1725. DOI: 10.1126/scirobotics.aec1725.

[7] ORDOÑEZ APRAEZ D, TURRISI G, KOSTIC V, et al. Morphological symmetries in robotics[J]. The International Journal of Robotics Research, 2025, 44(10-11): 1743-1766. DOI: 10.1177/02783649241282422.

[8] RUDIN N, HE J, AURAND J, et al. Parkour in the wild: learning a general and extensible agile locomotion policy using multi-expert distillation and RL fine-tuning[J/OL]. The International Journal of Robotics Research, 2026[2026-12-09]. DOI: 10.1177/02783649261455067.（网络首发，卷期页码未分配）

[9] KIM Y, OH H, LEE J, et al. Not only rewards but also constraints: applications on legged robot locomotion[J]. IEEE Transactions on Robotics, 2024, 40: 2984-3003. DOI: 10.1109/TRO.2024.3400935.

[10] LUO Z, XIAO E, LU P. FT-Net: learning failure recovery and fault-tolerant locomotion for quadruped robots[J]. IEEE Robotics and Automation Letters, 2023, 8(12): 8414-8421. DOI: 10.1109/LRA.2023.3329766.

[11] ZHANG P, HUA Z, QIU Q, et al. FT-CPG: learning central pattern generators for fault-tolerant quadruped locomotion under multi-joint failures[J]. IEEE Robotics and Automation Letters, 2025, 10(7): 6936-6943. DOI: 10.1109/LRA.2025.3572772.

[12] LIU K, WANG Z, LI B, et al. Fault joint detection and adaptive fault-tolerant control of legged robots under joint partial failures[J]. IEEE Robotics and Automation Letters, 2025, 10(10): 10234-10241. DOI: 10.1109/LRA.2025.3598620.

[13] CHEN C, LI C, LU H, et al. Meta reinforcement learning of locomotion policy for quadruped robots with motor stuck[J]. IEEE Transactions on Automation Science and Engineering, 2025, 22: 5551-5565. DOI: 10.1109/TASE.2024.3424328.

[14] WU L, CHOW C O, WONG W R, et al. Meta reinforcement learning for robust quadruped locomotion under joint failures[J]. PLOS One, 2026, 21(10): e0361099. DOI: 10.1371/journal.pone.0361099.

[15] MATSUURA K, SATO N. Learning a unified fault-tolerant gait policy for quadruped robots under single-joint sudden free-swinging failures[J]. Artificial Life and Robotics, 2026, 31(2): 405-417. DOI: 10.1007/s10015-025-01110-5.

[16] GUO Y, ZHANG H, ZHANG Y, et al. Fault-tolerant control of a mole cricket-inspired quadruped robot with functional arms under single-leg loss[J]. Advanced Bionics, 2026, 2(1): 33-46. DOI: 10.1016/j.abs.2026.02.001.

[17] GUO Y, JIANG Z, WANG Y J, et al. Decentralized motor skill learning for complex robotic systems[J]. IEEE Robotics and Automation Letters, 2023, 8(9): 5791-5798. DOI: 10.1109/LRA.2023.3301274.

[18] MITTAL M, YU C, YU Q, et al. Orbit: a unified simulation framework for interactive robot learning environments[J]. IEEE Robotics and Automation Letters, 2023, 8(6): 3740-3747. DOI: 10.1109/LRA.2023.3270034.

[19] QUEENEY J, CAI X, SCHPERBERG A, et al. GRAM: generalization in deep RL with a robust adaptation module[J]. IEEE Robotics and Automation Letters, 2026, 11(2): 2218-2225. DOI: 10.1109/LRA.2025.3641155.

[20] LI Z, LI C, HUTTER M. Scaling rough terrain locomotion with automatic curriculum reinforcement learning[J]. IEEE Robotics and Automation Letters, 2026, 11(8): 9295-9302. DOI: 10.1109/LRA.2026.3703486.

[21] WANG H, LUO H, ZHANG W, et al. CTS: concurrent teacher-student reinforcement learning for legged locomotion[J]. IEEE Robotics and Automation Letters, 2024, 9(11): 9191-9198. DOI: 10.1109/LRA.2024.3457379.

[22] HAKODA R, LIU Y, HWANG M, et al. Morphological symmetry-aware generalized policy network for deep reinforcement learning[J]. Frontiers in Robotics and AI, 2026, 13: 1816301. DOI: 10.3389/frobt.2026.1816301.

[23] MATSUZAWA T, IRIE K, YOSHIDA T, et al. Long-distance real-world navigation of the legged-wheeled robot Go2-W using deep reinforcement learning[J]. ROBOMECH Journal, 2026, 13(1): 31. DOI: 10.1186/s40648-026-00363-4.

[24] 吴晓光, 刘绍维, 杨磊, 等. 基于深度强化学习的双足机器人斜坡步态控制方法[J]. 自动化学报, 2021, 47(8): 1976-1987. DOI: 10.16383/j.aas.c190547.

[25] 陈词, 余纪宇, 李超, 等. 基于预训练—微调框架的四足机器人结构—控制协同设计[J]. 机器人, 2025, 47(5): 625-635. DOI: 10.13973/j.cnki.robot.240239.

[26] 朱晓庆, 陈江涛, 张思远, 等. 基于深度仲裁策略的四足机器人步态学习[J]. 北京理工大学学报, 2023, 43(11): 1197-1204. DOI: 10.15918/j.tbit1001-0645.2022.213.

### 会议论文 [C]

[27] RUDIN N, HOELLER D, REIST P, et al. Learning to walk in minutes using massively parallel deep reinforcement learning[C]//Proceedings of Machine Learning Research: Vol 164 Conference on Robot Learning. [S.l.]: PMLR, 2022: 91-100.

[28] KUMAR A, FU Z, PATHAK D, et al. RMA: rapid motor adaptation for legged robots[C]//Robotics: Science and Systems XVII. [S.l.]: Robotics: Science and Systems Foundation, 2021. DOI: 10.15607/RSS.2021.XVII.011.

[29] MAKOVIYCHUK V, WAWRZYNIAK L, GUO Y, et al. Isaac Gym: high performance GPU based physics simulation for robot learning[C]//Proceedings of the Neural Information Processing Systems Track on Datasets and Benchmarks: Vol 1. [S.l.]: [s.n.], 2021.

[30] LIU M, PATHAK D, AGARWAL A. LocoFormer: generalist locomotion via long-context adaptation[C]//Proceedings of Machine Learning Research: Vol 305 Conference on Robot Learning. [S.l.]: PMLR, 2025: 532-546.

[31] FU Y, ZHANG Y, YANG Q, et al. Contrastive forward prediction reinforcement learning for adaptive fault-tolerant legged robots[C]//Proceedings of Machine Learning Research: Vol 305 Conference on Robot Learning. [S.l.]: PMLR, 2025: 3285-3303.

[32] ZHUANG Z, FU Z, WANG J, et al. Robot parkour learning[C]//Proceedings of Machine Learning Research: Vol 229 Conference on Robot Learning. [S.l.]: PMLR, 2023: 73-92.

[33] AI B, DAI L, BOHLINGER N, et al. Towards embodiment scaling laws in robot locomotion[C]//Proceedings of Machine Learning Research: Vol 305 Conference on Robot Learning. [S.l.]: PMLR, 2025: 3483-3515.

[34] SFERRAZZA C, HUANG D M, LIU F, et al. Body Transformer: leveraging robot embodiment for policy learning[C]//Proceedings of Machine Learning Research: Vol 270 Conference on Robot Learning. [S.l.]: PMLR, 2025: 3407-3424.

[35] BOHLINGER N, CZECHMANOWSKI G, KRUPKA M P, et al. One policy to run them all: an end-to-end learning approach to multi-embodiment locomotion[C]//Proceedings of Machine Learning Research: Vol 270 Conference on Robot Learning. [S.l.]: PMLR, 2025: 3356-3378.

[36] SHENFELD I, HONG Z W, TAMAR A, et al. TGRL: an algorithm for teacher guided reinforcement learning[C]//Proceedings of Machine Learning Research: Vol 202 International Conference on Machine Learning. [S.l.]: PMLR, 2023: 31077-31093.

[37] HUANG W, MORDATCH I, PATHAK D. One policy to control them all: shared modular policies for agent-agnostic control[C]//Proceedings of Machine Learning Research: Vol 119 International Conference on Machine Learning. [S.l.]: PMLR, 2020: 4455-4464.

[38] XIE F, WEI S, SONG Y, et al. Morphological-symmetry-equivariant heterogeneous graph neural network for robotic dynamics learning[C]//Proceedings of Machine Learning Research: Vol 283 Learning for Dynamics and Control Conference. [S.l.]: PMLR, 2025: 1392-1405.

[39] YU T, KUMAR S, GUPTA A, et al. Gradient surgery for multi-task learning[C]//Advances in Neural Information Processing Systems 33. [S.l.]: [s.n.], 2020: 5824-5836.

[40] RAILEANU R, GOLDSTEIN M, YARATS D, et al. Automatic data augmentation for generalization in reinforcement learning[C]//Advances in Neural Information Processing Systems 34. [S.l.]: [s.n.], 2021: 5402-5415.

[41] KURIN V, DE PALMA A, KOSTRIKOV I, et al. In defense of the unitary scalarization for deep multi-task learning[C]//Advances in Neural Information Processing Systems 35. [S.l.]: Neural Information Processing Systems Foundation, 2022: 12169-12183. DOI: 10.52202/068431-0884.

[42] GUPTA A, FAN L, GANGULI S, et al. MetaMorph: learning universal controllers with transformers[C]//International Conference on Learning Representations (ICLR 2022). [S.l.]: [s.n.], 2022.

[43] KURIN V, IGL M, ROCKTÄSCHEL T, et al. My body is a cage: the role of morphology in graph-based incompatible control[C]//International Conference on Learning Representations (ICLR 2021). [S.l.]: [s.n.], 2021.

[44] NAGABANDI A, CLAVERA I, LIU S, et al. Learning to adapt in dynamic, real-world environments through meta-reinforcement learning[C]//International Conference on Learning Representations (ICLR 2019). [S.l.]: [s.n.], 2019.

[45] MITTAL M, RUDIN N, KLEMM V, et al. Symmetry considerations for learning task symmetric robot policies[C]//2024 IEEE International Conference on Robotics and Automation (ICRA). [S.l.]: IEEE, 2024: 7433-7439. DOI: 10.1109/ICRA57147.2024.10611493.

[46] SU Z, HUANG X, ORDOÑEZ-APRAEZ D, et al. Leveraging symmetry in RL-based legged locomotion control[C]//2024 IEEE/RSJ International Conference on Intelligent Robots and Systems (IROS). [S.l.]: IEEE, 2024: 6899-6906. DOI: 10.1109/IROS58592.2024.10802439.

[47] ABDOLHOSSEINI F, LING H Y, XIE Z, et al. On learning symmetric locomotion[C]//MIG '19: Motion, Interaction and Games. [S.l.]: ACM, 2019: 1-10. DOI: 10.1145/3359566.3360070.

[48] YU X, SHI R, FENG P, et al. ESP: exploiting symmetry prior for multi-agent reinforcement learning[C]//ECAI 2023. Frontiers in Artificial Intelligence and Applications. [S.l.]: IOS Press, 2023. DOI: 10.3233/FAIA230609.

[49] REDA D, TAO T, VAN DE PANNE M. Learning to locomote: understanding how environment design matters for deep reinforcement learning[C]//MIG '20: Motion, Interaction and Games. [S.l.]: ACM, 2020: 1-10. DOI: 10.1145/3424636.3426907.

[50] CHANE-SANE E, LEZIART P A, FLAYOLS T, et al. CaT: constraints as terminations for legged locomotion reinforcement learning[C]//2024 IEEE/RSJ International Conference on Intelligent Robots and Systems (IROS). [S.l.]: IEEE, 2024: 13303-13310. DOI: 10.1109/IROS58592.2024.10802334.

[51] MUNN H, TIDD B, BÖHM P, et al. Scalable multi-objective robot reinforcement learning through gradient conflict resolution[C]//2026 IEEE International Conference on Robotics and Automation (ICRA). [S.l.]: IEEE, 2026: 9154-9161. DOI: 10.1109/ICRA57385.2026.11695973.

[52] HUANG R, ZHU S, DU Y, et al. MoE-Loco: mixture of experts for multitask locomotion[C]//2025 IEEE/RSJ International Conference on Intelligent Robots and Systems (IROS). [S.l.]: IEEE, 2025: 14218-14225. DOI: 10.1109/IROS60139.2025.11246585.

[53] WU X, DONG W, LAI H, et al. Adaptive control strategy for quadruped robots in actuator degradation scenarios[C]//DAI '23: The Fifth International Conference on Distributed Artificial Intelligence. [S.l.]: ACM, 2023: 1-13. DOI: 10.1145/3627676.3627686.

[54] HOU T, TU J, GAO X, et al. Multi-task learning of active fault-tolerant controller for leg failures in quadruped robots[C]//2024 IEEE International Conference on Robotics and Automation (ICRA). [S.l.]: IEEE, 2024: 9758-9764. DOI: 10.1109/ICRA57147.2024.10610151.

[55] KIM M, SHIN U, KIM J Y. Learning quadrupedal locomotion with impaired joints using random joint masking[C]//2024 IEEE International Conference on Robotics and Automation (ICRA). [S.l.]: IEEE, 2024: 9751-9757. DOI: 10.1109/ICRA57147.2024.10610088.

[56] LEE S, NAHRENDRA I M A, LEE D, et al. DreamFLEX: learning fault-aware quadrupedal locomotion controller for anomaly situation in rough terrains[C]//2025 IEEE International Conference on Robotics and Automation (ICRA). [S.l.]: IEEE, 2025: 16001-16007. DOI: 10.1109/ICRA55743.2025.11127805.

[57] LEE H, BAEK W J, CHA J, et al. TOLEBI: learning fault-tolerant bipedal locomotion via online status estimation and fallibility rewards[C]//2026 IEEE International Conference on Robotics and Automation (ICRA). [S.l.]: IEEE, 2026: 15924-15931. DOI: 10.1109/ICRA57385.2026.11696600.

[58] GRAVINA G, ROSSINI L, RIZZARDO C, et al. Learning fault-tolerant locomotion with adaptive gait timing[C]//2026 IEEE/RSJ International Conference on Intelligent Robots and Systems (IROS). [S.l.]: IEEE, 2026: 1037-1044. DOI: 10.1109/IROS61738.2026.11777386.

[59] LEUNG B, HAOMACHAI W, PEDERSEN J W, et al. Bio-inspired plastic neural networks for zero-shot out-of-distribution generalization in complex animal-inspired robots[C]//2025 IEEE/RSJ International Conference on Intelligent Robots and Systems (IROS). [S.l.]: IEEE, 2025: 13384-13391. DOI: 10.1109/IROS60139.2025.11247433.

[60] YANG F, YANG C, GUO D, et al. Fault-aware robust control via adversarial reinforcement learning[C]//2021 IEEE 11th Annual International Conference on CYBER Technology in Automation, Control, and Intelligent Systems (CYBER). [S.l.]: IEEE, 2021: 109-115. DOI: 10.1109/CYBER53097.2021.9588329.

[61] VERMA S, NAIR H S, AGARWAL G, et al. Deep reinforcement learning for single-shot diagnosis and adaptation in damaged robots[C]//Proceedings of the 7th ACM IKDD CoDS and 25th COMAD. [S.l.]: ACM, 2020: 82-89. DOI: 10.1145/3371158.3371168.

[62] LIU D, YIN J, SEE S. Towards fault-tolerant quadruped locomotion with reinforcement learning[C]//2024 IEEE Conference on Artificial Intelligence (CAI). [S.l.]: IEEE, 2024: 1438-1441. DOI: 10.1109/CAI59869.2024.00257.

[63] CHEN C, LI C, XIONG R, et al. A residual meta-reinforcement learning method for training fault-tolerant policies for quadruped robots[C]//2023 IEEE International Conference on Unmanned Systems (ICUS). [S.l.]: IEEE, 2023: 919-924. DOI: 10.1109/ICUS58632.2023.10318421.

[64] XU T, YANG Z, REN Q. Meta-reinforcement learning of hierarchical fault-tolerant controller for multiple leg failures in hexapod robots[C]//2024 IEEE International Conference on Cybernetics and Intelligent Systems (CIS) and IEEE International Conference on Robotics, Automation and Mechatronics (RAM). [S.l.]: IEEE, 2024: 297-302. DOI: 10.1109/CIS-RAM61939.2024.10673134.

[65] HUANG S, ZHENG M, PENG Z. Efficient and progressive multi-task reinforcement learning for fault-tolerant hexapod locomotion[C]//2025 International Conference on Information and Automation (ICIA). [S.l.]: IEEE, 2025: 319-324. DOI: 10.1109/ICIA64617.2025.11277920.

[66] WANG S, ZHAO C, QIAN L, et al. Learning fault-tolerant quadruped locomotion with unknown motor failure using reliability reward[C]//Intelligent Robotics and Applications. Lecture Notes in Computer Science. [S.l.]: Springer Nature Singapore, 2025: 129-143. DOI: 10.1007/978-981-96-0783-9_10.

[67] PARK S, CHAI Y, KA S, et al. Learning latent prior for rapid adaptation of legged robots to unexpected amputation[C]//Pattern Recognition and Computer Vision. Lecture Notes in Computer Science. [S.l.]: Springer Nature Singapore, 2025: 78-92. DOI: 10.1007/978-981-95-4398-4_6.

开题如果需要精简：期刊论文建议从 [1][4][5][6][7][10][11][12][13][15][19][21][23][24][25] 里选。英文期刊至少 2 篇、总数至少 10 篇的要求可以满足。

---

## 第 6 部分：方法说明

- **怎么做的**：
  - 写了一个脚本，对输入中全部带 arXiv 号的条目和补充的基础文献（共 67 条）批量调用 arXiv API，拿到题目、全部作者、comment、journal_ref 和 DOI。
  - 用每篇的 arXiv 题目调用 Crossref `query.bibliographic`，保留题目相似度大于 0.85 的非 arXiv 记录。
  - 对拿到的 DOI 再逐条调用 `api.crossref.org/works/<DOI>`，取卷、期、页、作者和会议名。
  - 没有 DOI 的会议论文（PMLR、NeurIPS、ICLR）、非 arXiv 条目和新增期刊，由 3 个 Sonnet 子代理分别去出版方页面核实。
  - 我按原始 API 或页面抽查了子代理的结果：
    - Crossref 记录复查了 6 篇非 arXiv 条目（N6、N8、FT-CPG、Hakoda、Abdolhosseini、各 LNCS 和 IEEE 会议章节）和全部 23 篇英文期刊；
    - PMLR 页面元数据复查了 4 页；
    - NeurIPS 数据集赛道复查了 1 页；
    - iclr.cc 复查了 2 页；
    - 3 个中文期刊页面的 `citation_*` 元数据全部复查。
  - 抽查没有发现子代理的错误。B17（Amorpheus）和 B6、B7、B8、B10–B14 没有逐条复查，依据是子代理抄录的页面元数据。
- **用到的来源**：
  - export.arxiv.org API
  - api.crossref.org
  - api.openalex.org（只由子代理用作辅助）
  - doi.org
  - proceedings.mlr.press
  - proceedings.neurips.cc、datasets-benchmarks-proceedings.neurips.cc、neurips.cc/virtual
  - iclr.cc/virtual
  - www.frontiersin.org
  - www.aas.net.cn、robot.sia.cn、journal.bit.edu.cn
- **被挡住的来源**：
  - DBLP：返回 Anubis 机器人验证页，67 条全部失败；
  - OpenReview：网页和 API 都返回 ChallengeRequiredError / 403；
  - cbpt.cnki.net：跳转到验证码页；
  - 知网、万方：没有尝试；
  - chndoi.org：中文 DOI 解析停在中转页，没有元数据；
  - Crossref：偶尔返回 429，重试后恢复；MASQ 的 Crossref 检索两次失败，改用 OpenAlex 和 PMLR 目录补查；
  - Semantic Scholar：返回 429，没有用上。
- **限制**：
  - 中文期刊只核实了 3 篇（来自期刊官网），知网没有检索，所以中文覆盖不全。
  - 轮足方向的中文强化学习论文没有找到可以核实的。
  - "只有预印本"的判断，依据是检索当天 Crossref、OpenAlex 和 arXiv 都查不到正式版，不能排除换了题目发表的情况。
  - 题录信息是按今天的状态查的；网络首发的条目（如 [8]）以后会分配卷期。
- **原始数据**（会话暂存，可能被清理）：`C:/Users/RJ903/AppData/Local/Temp/claude/3539a96fb9884e79/a7351bb3-f86f-4307-9419-d2aa11e393b2/scratchpad/refs/`，其中 `pulled.json` 为脚本结果，`agent_*.md` 为子代理记录。
