# 结构共享 / 对称性方法事实汇总（2026-12-08）

用途：只收集事实，供协调者判断。不排序，也不推荐方向。
核查方式：用 WebSearch 按主题检索；用 WebFetch 读 arXiv 摘要页或 HTML 全文；用 git clone 和 GitHub API 读代码（rsl_rl、IIT fault-locomotion-isaaclab、IsaacLab 配置）。
阅读程度标注：**[摘要]** 只读了摘要或项目页；**[全文]** 读了 arXiv HTML 全文（工具抽取，未逐字通读）；**[代码]** 亲自打开过源码。
"未说明"表示读到的部分没有这项信息，不代表论文里一定没有。

术语：
- **数据增广（data augmentation）**：把每条经验做左右镜像，再作为额外样本喂给 PPO。
- **镜像损失（mirror loss）**：在 PPO 损失上加一项 ‖π(镜像s) − 镜像(π(s))‖²。
- **等变网络（equivariant network）**：网络结构本身保证"输入镜像，输出也镜像"，不需要训练去学。
- **C2**：只有左右镜像这一种对称。**S4/K4**：更大的对称群，需要前后也对称。本机器人前后不对称，只适用 C2。

---

## A. 强化学习运动控制中的对称性

| 论文 | 方法 | 相对普通基线的报告结果（原文数字） | 代码 | 故障 / 轮腿 | 阅读程度 |
|---|---|---|---|---|---|
| Mittal, Rudin, Klemm, Allshire, Hutter, ICRA 2024, "Symmetry Considerations for Learning Task Symmetric Robot Policies" [arXiv 2403.04359](https://arxiv.org/abs/2403.04359) | 对比数据增广和镜像损失，结论是数据增广最有效。对增广样本的 PPO 比率做了修正（原文 Eq.6） | Table I 回报 / 等价目标间差异：ANYmal-Climb 普通 PPO 15.544/1.022，PPO+aug 17.462/0.124；ANYmal-Push 16.331/2.255 → 18.373/0.424；CartPole −2.507/0.353 → −1.928/0.003；Trifinger 2153.3/75.75 → 2285.1/7.88 | 论文未给代码链接。方法已并入 rsl_rl（见下方 rsl_rl 一栏） | 无故障注入实验。硬件上提到能应对"不均匀载荷、磨损"。无轮腿 | [全文] |
| Su et al., IROS 2024, "Leveraging Symmetry in RL-based Legged Locomotion Control" [arXiv 2403.17320](https://arxiv.org/abs/2403.17320) | PPOaug（数据增广）和 PPOeqic（用 MorphoSymm/ESCNN 构造的严格等变 / 不变 MLP）；Isaac Gym；机器人为 CyberDog2 和 Go1 | 推门成功率：PPO（两侧都训）61.18±7.56；PPOaug（只训一侧）54.39±32.56；PPOeqic（只训一侧）65.65±23.16。对称指数：PPO 199.96，aug 3.02，eqic 0.98。原文说 PPOeqic 在双足行走中"更易受分布偏移影响"；aug 的 CoT 高于 PPO（2378 vs 2223） | 论文未给链接。IIT 后续发布 [morphosymm-rsl-rl](https://github.com/iit-DLSLab/morphosymm-rsl-rl)（BSD-3，基于 rsl_rl v5.5.1 和 Isaac Lab v3.0.0，含增广与等变网络） | 无故障。无轮腿 | [全文] |
| MS-PPO，Wei, Chen, Xie, Katz, Gan, Gan（Georgia Tech）。v1 标题 "MS-PPO: Morphological-Symmetry-Equivariant Policy…"（2025-11）；v3（2026-11-09）改名 "Beyond Topology: A Morphological Symmetry Graph Representation for Locomotion Policy Learning" [arXiv 2512.00727](https://arxiv.org/abs/2512.00727) | GNN 策略：2 个基座节点加 12 个关节节点；actor 对 C2 等变，critic 对 C2 不变 | **v3 Table I，Go2 单关节零力矩故障**的首回合回报（髋 / 大腿 / 小腿）：PPO 4.80/10.24/2.22；PPO-Aug 7.91/11.87/2.91；PPO-EMLP 4.60/10.76/2.33；**BoT 0.74/1.83/1.05**；MI-PPO 5.93/10.80/2.29；**MS-PPO 9.42/12.72/4.02**。参数量：MS-PPO 73 万，PPO 211 万 | 项目页写"Code (Coming Soon)"。[github.com/lunarlab-gatech/MS-PPO](https://lunarlab-gatech.github.io/MS-PPO/) 经 API 查询为 404，**代码未公开** | **测过零力矩故障**：每回合以 0.3 概率选 12 个关节之一，**在 reset 时注入、整回合保持**；**策略不被告知**故障身份（输入 30 帧本体感知历史）；镜像故障均匀采样；**只有单关节**，原文说同时多故障"未建立"。硬件上测了右后小腿失效。无轮腿 | [全文 v3]，v1 中没有故障实验 |
| SGMA：Bao, Li, As, Krause, Hutter（ETH），"Symmetry-Guided Memory Augmentation for Efficient Locomotion Learning" [arXiv 2502.01521](https://arxiv.org/abs/2502.01521)（v4，2026-03；发表期刊或会议未说明） | 对称数据增广，加 LSTM 记忆，并对 RNN 隐状态也做增广。Isaac Lab，PPO，4096 个环境。机器人为 ANYmal D 和 G1 | 正文中没有数值，结果都在图里。原文定性结论：SGMA 与 Rand-Memory 表现相当、收敛更快；"SGA-MLP 和 Rand-MLP 在直接任务上的表现一致低于 NoAug-MLP"，即**前馈 MLP 加增广在原任务上反而变差** | 无代码。项目页 [sites.google.com/view/eth-sgma](https://sites.google.com/view/eth-sgma) | **用对称性处理关节故障**：训练"左前腿某一关节失效"，镜像得到右侧故障。故障是零力矩还是锁死、何时注入、是否告知策略，读到的部分**均未说明**。只有单关节。无轮腿 | [全文]（图中数值未读到） |
| MorphoSymm：Ordoñez-Apraez et al., IJRR 2025, "Morphological Symmetries in Robotics" [arXiv 2402.15552](https://arxiv.org/abs/2402.15552) | 理论框架和工具库：给出机器人的对称群表示，支持数据增广或等变 / 不变模型约束 | 摘要中没有 RL 数值 | [github.com/Danfoa/MorphoSymm](https://github.com/Danfoa/MorphoSymm)，MIT 许可，2026-12 仍有更新 | 摘要中无 RL 或故障内容 | [摘要] |
| Hakoda et al., Frontiers Robot. AI 2026, "Morphological symmetry-aware generalized policy network…" [doi 10.3389/frobt.2026.1816301](https://www.frontiersin.org/journals/robotics-and-ai/articles/10.3389/frobt.2026.1816301/full) | 只训练单侧的基策略，通过对称算子拼成全身策略，即左右共享参数。另提出对称 PPO 目标 | 以 PPO=1 归一化：CG humanoid 1.331（MARL 为 1.268）。真机搬箱 8/10，PPO 为 4/10 | 无代码 | 无故障 | [全文，工具抽取] |
| Turrisi, Pali, Oneto, Semini（IIT），"Mixture-of-Experts RL for Fault-Tolerant Legged Locomotion" [arXiv 2606.25965](https://arxiv.org/abs/2606.25965) | 按故障类别分专家的 MoE，由故障分类器做 one-hot 选择，编码器共享。对称性在论文中只用来缩减故障集合 | 正文中无数值，只有小提琴图 | [iit-DLSLab/fault-locomotion-isaaclab](https://github.com/iit-DLSLab/fault-locomotion-isaaclab)，BSD-3，Isaac Lab v3.0.0 + rsl_rl v5.5.1，Go2 和 Pegasus | 详见 C 节，代码实际做了左右对称增广 | [全文] + [代码] |

**rsl_rl 与 Isaac Lab 已经内置的对称支持** [代码]
- rsl_rl 的提交 `3d02fd9`（2025-02-11，"Adds symmetry augmentation and RND"）引入了对称支持。tag v2.1.0 中没有，**v2.2.0 起才有**。当前最新为 v6.1.0，实现在 `rsl_rl/extensions/symmetry.py`，许可为 BSD-3-Clause。[repo](https://github.com/leggedrobotics/rsl_rl)
- 配置项是 `symmetry_cfg = {use_data_augmentation, use_mirror_loss, mirror_loss_coeff, data_augmentation_func}`。用户需要提供函数 `f(env, obs: TensorDict|None, actions: Tensor|None) -> (obs_aug, actions_aug)`，返回原样本和镜像样本拼接后的批次（大小为原来的整数倍）。代码注释直接引用了 Mittal 2024。
- 两项限制：①**actor 或 critic 是循环网络（RNN）时直接报错**（`ppo.py`："Symmetry augmentation is not supported for recurrent policies."）；②KL 和熵项只在原始样本上计算。
- Isaac Lab 提供 `isaaclab_rl/rsl_rl/symmetry_cfg.py: RslRlSymmetryCfg`，示例镜像函数在 `isaaclab_tasks/core/velocity/mdp/symmetry/anymal.py` 和 `g1.py`（main 分支路径；旧版本路径可能不同，未核对）。[symmetry_cfg.py](https://github.com/isaac-sim/IsaacLab/blob/main/source/isaaclab_rl/isaaclab_rl/rsl_rl/symmetry_cfg.py)
- 对本项目而言：内置功能只要求写一个镜像函数，把 16 维动作、观测中各项和故障掩码做左右置换并改符号。是否需要改符号取决于各关节转轴方向，需要按 URDF 核对。IIT 仓库对 Go2 和 Pegasus 的髋关节就分别处理了符号。

---

## B. 跨腿 / 跨关节的权重共享（形态感知策略）

| 方法 | 输入 / 输出结构（token 或节点是什么，共享了什么） | 算法 / 仿真器 | 在单一固定机器人上与普通 MLP 比较 | 是否测过故障 / 缺肢，怎么测的 | 代码 / 许可 / 框架 | 阅读程度 |
|---|---|---|---|---|---|---|
| SMP，Huang, Mordatch, Pathak, ICML 2020 [arXiv 2007.04976](https://arxiv.org/abs/2007.04976) | 每个执行器对应一个相同的模块（**所有模块共享权重**），只看本地传感器，模块之间沿肢体树传递消息 | TD3，MuJoCo，2D 平面体 | 摘要未比较单形态下与 MLP 的差别 | 摘要只提到泛化到未见形态，没有故障或去肢实验 | [huangwl18/modular-rl](https://github.com/huangwl18/modular-rl)，许可 NOASSERTION，PyTorch 1.1 | [摘要]+README |
| NerveNet，Wang et al., ICLR 2018 [项目页](https://www.cs.toronto.edu/~tingwuwang/nervenet.html) | 每个身体部件是一个节点，GNN 消息传递，节点之间共享权重 | PPO，MuJoCo | 作者幻灯片和项目页：在标准 MuJoCo 任务上与 MLP **大致持平** | 有"缺腿迁移"：CrippleCentipede，即后两条腿失效、零样本测试，作者称只有 NerveNet 能走。属于**测试前就已失效**，不是回合中途失效 | [WilsonWangTHU/NerveNet](https://github.com/WilsonWangTHU/NerveNet)，无许可文件 | [摘要/项目页]，数值未读到 |
| Amorpheus，Kurin et al., ICLR 2021 "My Body is a Cage" [arXiv 2010.01856](https://arxiv.org/abs/2010.01856) | 每个肢体一个 token，用 Transformer 取代 GNN | TD3（基于 SMP），MuJoCo | 摘要的结论："图中编码的形态信息**并不提升**性能"。单形态下与 MLP 的对比未读到 | 未读到 | [yobibyte/amorpheus](https://github.com/yobibyte/amorpheus)，NOASSERTION | [摘要] |
| MetaMorph，Gupta et al., ICLR 2022 [arXiv 2203.11931](https://arxiv.org/abs/2203.11931) | 每个肢体一个 token，用 Transformer，形态作为条件输入 | PPO，MuJoCo，UNIMAL | 摘要未比较单形态 | 摘要提到动力学和运动学变体，但没有回合中途故障 | [agrimgupta92/metamorph](https://github.com/agrimgupta92/metamorph)，无许可文件 | [摘要]+README |
| BoT，Sferrazza et al., CoRL 2024 [arXiv 2408.06316](https://arxiv.org/abs/2408.06316) | 每个肢体或部件一个节点，注意力掩码 M=I+A（只看邻居）。**每个节点有独立的 tokenizer，不跨肢体共享**（原文 4 节、附录 F.2） | PPO，Isaac Gym（A1-Walk、Humanoid 任务） | RL 结果只在图中；原文称 BoT-Mix 在所有任务上优于 MLP。另一方面，**MS-PPO v3 的 Go2 故障表中 BoT 最差**（0.74/1.83/1.05） | 原论文无故障实验 | [carlosferrazza/BodyTransformer](https://github.com/carlosferrazza/BodyTransformer)，NOASSERTION，RL 部分基于 IsaacGymEnvs 和 rl_games | [全文] |
| URMA，Bohlinger et al., CoRL 2024 "One Policy to Run Them All" [arXiv 2409.06366](https://arxiv.org/abs/2409.06366) | 每个关节的观测加关节描述向量，经注意力编码汇总为潜变量；共享核心 MLP；"通用形态解码器"为每个关节输出动作，所有机器人共享 | PPO，CPU MuJoCo，JAX（RL-X），16 种机器人 | 正文无数值。原文：单独训练的 A1 策略在 100M 步时"明显更差"，到 1.6B 步才追上（这是**样本效率**比较，不是最终性能） | 测过缺观测（去掉足端观测、训练时随机置零观测）；**原文说没有直接测试关节失效** | [nico-bohlinger/one_policy_to_run_them_all](https://github.com/nico-bohlinger/one_policy_to_run_them_all)，MIT，JAX | [全文] |
| UMC，Qiu, Lin, Wang, Li, Qi, Yang, arXiv 2025-02，标题 "UMC: Unified Resilient Controller for Legged Robots with Joint Malfunctions"（HTML 版标题为 "…Across Masked Malfunction Training"）[arXiv 2502.03035](https://arxiv.org/abs/2502.03035) | **每个关节一个 token**（位置、速度、动作），外加一个"损伤检测 token"；注意力编码器在关节间共享，解码器每个关节一个线性层；可检测的故障通过掩码告知策略 | 两阶段 PPO，Isaac Gym / Legged Gym；A1、Solo8、H1、G1 | A1 在 8 类故障上的平均到达 1 单位距离比例：MLP-NM 67%，Trf-NM 81%，BodyTrf 84%，MLP-UMC 93%，Trf-UMC 97%；失败率分别为 23/7/10/4/2%。H1 上 MLP-UMC 97%，Trf-UMC 95%，即**MLP 加掩码训练与 Transformer 相近**。原文总结：Transformer 平均提升 36%，MLP 平均提升 39% | **测过多关节故障**：训练时 A1 同时 2–4 个关节，测试时 4–5 个；推理时在第 75/100/125 回合注入。故障类型包括传感器置零、限位、降力矩、限速，**没有明确的"零力矩"类别**；可检测故障告知策略，不可检测故障不告知 | 摘要说"将公开"，**未找到链接** | [全文] |
| ROLT，Guo & Gao（SJTU），arXiv 2507.04039 "Generalized Locomotion in OOD Conditions with Robust Transformer" [link](https://arxiv.org/abs/2507.04039) | **每条腿一个 token**（该腿 10 步历史），另有动作 token 和高程图 token。原文说每个 token"分别"投影，是否共享权重未明确 | PPO，Isaac Gym / legged_gym；A1、六足、Go1 实机 | 正文中没有 MLP 的数值 | 六足：训练时只让 3 个指定关节之一零力矩，测试其余关节零力矩，距离 12.6–16.1 m，RMA 为 1.8–13.8 m。时机和是否告知未说明。单关节 | 无代码 | [全文] |
| MS-PPO（见 A 节） | 关节为节点的 GNN，加 C2 等变 | PPO，Isaac Gym 类环境 | 见 A 节表格；figure-8 回报 MS-PPO 14.68，PPO 13.30 | reset 时单关节零力矩，不告知策略 | 未公开 | [全文] |
| "Higher-Order Morphology Priors…Under Actuator Degradation"，You et al., arXiv 2610.10934（IROS 2026 workshop）[link](https://arxiv.org/abs/2610.10934) | 胞腔复形（节点、边、面）上的 Hodge 消息传递 actor；Go1 | 未说明 | 摘要称在未见过的执行器退化上回报、存活率最高，跟踪误差最低；无数值 | "执行器退化"，具体形式未说明 | 未找到 | [摘要] |
| Schilling et al., IROS 2020 / Neural Networks 2021 [arXiv 2005.11164](https://arxiv.org/abs/2005.11164) | 六足机器人，**每条腿一个独立的局部控制器**，可以不共享权重 | 深度 RL，仿真 | 摘要：分布式控制器学得更快，并"达到与集中式相同的高性能"（2021） | 摘要中未见故障实验 | 未核对 | [摘要] |
| MASQ，Liu et al.（HIT 深圳），arXiv 2408.13759 [link](https://arxiv.org/abs/2408.13759) | 每条腿是一个智能体，观测 35 维（本腿 3 个电机加共享信号加 agent ID）；**4 条腿共享同一个 actor**；全局 critic | MAPPO，Isaac Gym，Go2 | 只有曲线，称收敛更快、效果更好，无数值 | **没有腿或关节故障测试**，只测了外力扰动 | 无 | [全文] |
| Wang, Sagawa, Yoshiyasu, Robotics (MDPI) 2024 [link](https://www.mdpi.com/2218-6581/13/6/86) | 每条腿一个智能体，结合 Riemannian motion policy | MARL | 未读到 | 摘要：能用 3 条、2 条甚至 1 条腿稳定行走。目的是把空出的腿用于操作，不是容错 | 未核对 | [摘要，经搜索摘录] |

旁证：独立工作中"GNN 与 MLP 在单一形态上持平"的说法来自 Snowflake 和 Feudal Graph RL 的摘要或附录（[2103.01009](https://arxiv.org/abs/2103.01009)、[2304.05099](https://arxiv.org/abs/2304.05099)），**只读到搜索摘录，未亲自核对表格**。

**接入 rsl_rl PPO（Isaac Lab）的工作量估计**（根据代码结构判断，未实际动手）
- 左右对称数据增广：只需写镜像函数。可参考 IIT 的 `rsl_rl_symmetry.py`，它已经处理了故障状态左右交换。不能与 RNN 同时使用。
- 镜像损失：在同一配置中把 `use_mirror_loss` 设为 True 即可。
- 严格 C2 等变网络：可以用 morphosymm-rsl-rl。但它锁定在 rsl_rl v5.5.1 和 Isaac Lab v3.0.0，若当前环境版本不同，需要移植。
- 每腿或每关节共享的 token / GNN actor（UMC、MASQ 这类）：没有可以直接用的 rsl_rl 实现。需要自己写一个 actor 模型类：把观测重排成 4 条腿 × 每腿特征，加腿 ID 嵌入（本机器人前后不对称，前腿和后腿不等价），共享编码器后输出 16 维动作；critic 可以保留 MLP。URMA 是 JAX 实现，BoT 基于 rl_games，UMC 和 MS-PPO 没有公开代码，**都不能直接接入**。

---

## C. 是否已有工作把"结构共享 / 对称"与"任意多执行器零力矩故障"结合，并与按故障训练的专用策略比较

截至 2026-12-08，我查到的范围内**没有找到**完整做了这件事的论文。最接近的工作各缺一块：
- **MS-PPO v3**：有对称和图结构，有零力矩故障，也有 PPO-Aug、BoT 等对比。但只有单关节故障，在 reset 时注入，没有与专用策略比较。
- **UMC**：每关节一个 token，测了多关节、回合中途注入的故障。但没有对称性，故障类型中没有明确的零力矩，没有与专用策略比较，代码未公开。
- **SGMA**：用对称性处理关节故障，但只有单关节，正文无数值，故障机制未说明。
- **AcL**（Xu et al., [arXiv 2503.21401](https://arxiv.org/abs/2503.21401)，[摘要]）：为每类故障训练一个教师策略，再蒸馏成一个学生策略，最多支持 1–2 条腿上 4 个故障关节，Go2 实机。没有对称或结构共享，摘要中未见学生与教师（即专用策略）的性能对比。
- **IIT fault-locomotion-isaaclab 仓库** [代码]：故障实现为把 PD 的 stiffness 和 damping 置 0，实质上接近零力矩，有 34 类故障（单关节、同一条腿内的组合、整腿、两条后腿、同侧两腿、对角两腿）。故障既可在 reset 时注入，也可在**回合中途的固定一步**（`max_episode_length − 100`）注入。关节状态作为观测输入，或由 RMA 估计。**默认开启 rsl_rl 左右对称增广**，另有 MorphoSymm 等变网络变体。**这是目前与本项目设定最接近的公开代码**。但对应论文（MoE）正文没有给出对称与不对称的数值对比，也没有与专用策略对比，结果只有图；故障集合是预先列举的类别，不是任意组合。
- **轮腿机器人**：没有找到任何结合对称或结构共享与执行器故障的轮腿工作。

检索记录：WebSearch 普通模式和 extended 模式，关键词包括 symmetry / morphological symmetry / equivariant + fault / joint failure / zero torque、GNN policy fault tolerant legged、per-joint token malfunction、multi-agent leg fault tolerance、wheeled-legged actuator failure、"single policy multiple joint failures vs specialist"；arXiv abs 和 HTML 页；GitHub API 和源码。
**没有检查的数据库**：IEEE Xplore、ScienceDirect、Google Scholar 全文检索、Semantic Scholar 引用链（例如引用 Mittal 2024 或 MS-PPO 的论文）、OpenReview。
**未能核实的内容**：SGMA 和 MoE 图中的数值；Su 2024 PDF 中故障相关段落（HTML 版未见）；SMP、Amorpheus、MetaMorph 在单形态下与 MLP 的对比表；NerveNet 的 CrippleCentipede 数值；Higher-Order Priors 全文；Schilling 2021 和 Wang 2024 全文；AcL 全文中是否有与教师策略的对比。
