# Raw material, searcher S2: structure sharing and symmetry/equivariance (2026-12-14)

Facts only. This file gives no direction advice and makes no novelty judgement.
Scope: policies that exploit robot structure by sharing parameters across limbs/joints, or by symmetry/equivariance.

## How the material was gathered (applies to every card)

- **Full text**: the arXiv HTML page was downloaded with curl and converted to plain text by a local script. Quotes were copied **verbatim** from that text, by locating them with keyword search and reading the abstract and introduction whole, plus the method, results and limitation sections. Not every paragraph of every paper was read. "No statement found" therefore means "not found in the sections read / by keyword search", not "absent from the paper".
- Hakoda 2026 was read from the Frontiers open-access HTML page. Abdolhosseini 2019 was read from the authors' PDF (UBC), converted with pdftotext.
- NerveNet: the OpenReview PDF was blocked by a bot check, so **only the authors' project page** was read.
- Math in the quotes is kept as the LaTeX alt-text found in the HTML.
- Tag scale: method overlap yes / partial / no. M1 = "fault combinations explode; a plain network treats each as unrelated and cannot practise each enough". M2 = "better performance at equal training budget because what one leg learns is reused by the others". P2 = wheeled-legged robot, any 1–4 of 16 actuators lose torque while driving.
- Recap of our method P1: one leg network is called 4 times per step. Each call sees the full observation, re-expressed in that leg's frame (permutation plus left/right sign flips), plus a front/rear bit. Parameters are shared by the four legs. Training is single-agent PPO.

---

## A. Closest in method: shared per-part policy fed the full observation transformed into that part's frame

### A1. Yan et al., "Learning Continuous Control with Geometric Regularity from Robot Intrinsic Symmetry" (MASA)
- **Identifier**: arXiv 2306.16316; DOI 10.1109/ICRA57147.2024.10610949; ICRA 2024. https://arxiv.org/abs/2306.16316
- **Platform**: Isaac Gym. Humanoid (Tightrope, Dribbling), Unitree A1 (Beam), TriFinger, Ant (Acrobatic). Offline RL on real TriFinger datasets.
- **Method**: the robot is split into symmetric parts. Each part is an "agent". Agent i receives the **whole robot's observation transformed into its own local frame**, o_i = T_i(o): limb quantities are circularly shifted, and vector quantities are rotated or reflected. Quote: "Agent i gets a transformed observation T_{i}(o) as the input of the policy network … The policy network parameters are shared among agents." The critic averages shared features over the agents (invariant). Algorithm: multi-agent PPO (also BC/IQL offline). Groups: reflection for Humanoid/Cheetah ("split into left and right parts"); rotation for TriFinger (3 parts) and Ant (4 parts) (Fig. 2 caption). The text read did not state explicitly how A1 was partitioned.
- **Stated motivation** (Introduction): "controlling robots with a large number of degrees of freedom becomes increasingly difficult as the observation and action space grows exponentially." … "Instead of learning policy and critic functions in the joint action space composed of all actuators in a robot, we divide the robot into several symmetric components and learn a policy for each of them." … "we establish a connection between our proposed geometric prior and the important concept of “Parameter Sharing” in MARL, which drastically reduces the optimization space and speeds up the learning process."
- **Stated problem/challenge** (Sec. III-C): "Parameter Sharing has been considered as a crucial element in MARL for efficient training … However, it is revealed that indiscriminately applying parameter sharing could hurt the learning process [22]. Successful parameter sharing relies on the presence of homogeneous agents as a vital requirement. In other words, agents should execute the same action if they are given the same observation. For our method, this is realized by the symmetry transformation."
- **Faults**: none found.
- **Sample efficiency / transfer / number of tasks** (Sec. IV-A2): "Utilizing symmetry data structure alone (SASA) can gradually learn to solve a few tasks but with apparently lower data efficiency. Because the optimization space is not reduced and thus larger than that of MASA method. The multi-agent structure itself (MA) cannot guarantee meaningful results at all, which follows the criticism of naively sharing parameters among non-homogeneous agents [22]." Also: "the advantages over other baselines rise with the increasing difficulties of the task".
- **Comparison with a monolithic policy at equal budget**: yes. The SA baseline is single-agent PPO with "The state space is kept the same as MASA’s for a fair comparison". All methods share the hyperparameter table and the x-axis in environment steps. Result: "The proposed method MASA significantly outperforms other baselines across all 5 tasks" (learning curves only, 5 seeds). The MA baseline (shared parameters plus one-hot agent id, **no frame transform**) failed.
- **Code**: no link found in the text.
- **Reading level**: FULL TEXT.
- **Tags**
  - Method overlap: **yes.** Shared per-part policy, full observation re-expressed in each part's frame, single robot, PPO-family. Differences: MARL-PPO formulation instead of single-agent PPO; no front/rear bit; Ant uses 4-fold rotation, not reflection plus front/rear flag.
  - M1: no statement found (no faults or combinations).
  - M2: **yes, in general form**. Quote: "Parameter Sharing … drastically reduces the optimization space and speeds up the learning process". The authors attribute the gain to a smaller optimization space, not to experience from one part being reused by another.
  - P2: no.

### A2. Hakoda et al., "Morphological symmetry-aware generalized policy network for deep reinforcement learning"
- **Identifier**: DOI 10.3389/frobt.2026.1816301; Frontiers in Robotics and AI, 13 May 2026 (a correction notice exists). https://www.frontiersin.org/journals/robotics-and-ai/articles/10.3389/frobt.2026.1816301/full
- **Platform**: IsaacGymEnvs/rl_games. Humanoid (CG humanoid, OP3, HIRO), A1, Bi-DexHands. Real humanoid and quadruped.
- **Method**: "we decompose the robot’s configuration and action spaces into left and right components and train a single base policy that produces actions for one side of the robot, in line with MARL-based formulations (Abdolhosseini et al., 2019; Yan et al., 2024). Full-body actions are obtained by applying the symmetry operators to the base policy actions produced from mirrored observations." This is two calls of one network (left/right, C2). The authors add a symmetric PPO objective with a coupled importance-sampling ratio.
- **Stated motivation** (Abstract / Introduction): "However, DRL training is inherently unstable, as the data distribution strongly depends on exploration … To address this issue, we propose a symmetry-assisted, general-purpose DRL framework for morphologically symmetric robots that enables stable and robust learning." Also: "high actuation redundancy amplifies gradient variance, allowing exploration-induced asymmetries to accumulate and often resulting in biased behaviors."
- **Stated problem/challenge**: "This stands in contrast to MARL formulations that share parameters across sides but perform per-side clipping, which can lead to partially inconsistent updates when the collected experience is asymmetric." On prior work: "prior studies have leveraged such symmetry to improve learning efficiency through data augmentation, equivariant multilayer perceptrons (EMLPs), and multi-agent reinforcement learning (MARL) formulations."
- **Faults**: none found.
- **Efficiency statements**: they use a metric "Steps-to-Threshold: The number of training iterations required for the agent to achieve a given reward threshold". Results: "Ours achieves a higher reward in 9 out of 10 symmetric tasks … and a smaller steps-to-threshold at 100% in 9 out of 10 symmetric tasks". Also "MARL generally learns faster than PPO but falls short of Ours on most tasks." Asymmetric tasks: "Although it is not as significant compared to the symmetric tasks, our method shows relatively fast reward acquisition".
- **Comparison with monolithic PPO at equal budget**: yes, as normalised highest reward and steps-to-threshold, 5 seeds. Example from Table 3: CG humanoid locomotion, PPO 1 vs MARL 1.268 vs Aug 1.27 (highest reward, normalised).
- **Code**: none found (rl_games and IsaacGymEnvs links only).
- **Reading level**: FULL TEXT (journal HTML).
- **Tags**
  - Method overlap: **partial to yes.** Shared network called per symmetric part on the mirrored full observation. But only 2 parts (left/right), with no front/rear parts.
  - M1: no.
  - M2: **partial.** Efficiency is a measured outcome, but the headline motivation is training **stability**.
  - P2: no.

### A3. Abdolhosseini, Ling, Xie, Peng, van de Panne, "On Learning Symmetric Locomotion" (NET, DUP, LOSS, PHASE)
- **Identifier**: DOI 10.1145/3359566.3360070; ACM MIG 2019. PDF: https://www.cs.ubc.ca/~van/papers/2019-MIG-symmetry/2019-MIG-symmetry.pdf
- **Platform**: Walker2D/3D and Stepper (PyBullet), Cassie (MuJoCo), DeepMimic. Simulated characters.
- **Method**: four ways to impose left/right symmetry. NET: "The NET method effectively uses the same policy module twice with flipped inputs for s and M(s)" (Appendix A.2). That is, one module is called on the observation and on the mirrored observation.
- **Stated motivation** (Introduction): "there remains a compelling need to improve learning efficiency and motion quality … One obvious path towards faster-and-better learning relies on exploiting the motion symmetry … Naively, exploiting symmetry might be expected to yield a 2× learning speedup, and may help to avoid some of the undesired asymmetric local minima".
- **Stated problem/challenge**: "it could also be the case that asymmetric policies and motions serve a useful role as an intermediate path towards finding eventual optimal symmetric motions, and therefore hard symmetry constraints may be problematic."
- **Faults**: none.
- **Efficiency finding** (Sec. 7.2), which runs against the efficiency hypothesis: "One of our initial hypotheses was that the learning speed can be improved by enforcing symmetry. … However, our experiments indicated that enforcing symmetry has no consistent impact on the learning speed." Also: "we suggest symmetry methods be used for producing higher quality symmetric motions … but not necessarily for faster learning."
- **Comparison with monolithic at equal budget**: yes (BASE vs NET/DUP/LOSS/PHASE, learning curves, 5 runs). Mixed result. BASE did best on Walker3D in the end, and failed on Stepper.
- **Code**: the project page lists github.com/UBCMOCCA/SymmetricRL (seen in a search result, not opened).
- **Reading level**: FULL TEXT (PDF).
- **Tags**
  - Method overlap: **partial.** One module called twice on the mirrored observation; left/right only.
  - M1: no.
  - M2: **yes as a hypothesis** ("2× learning speedup"), but **reported as not confirmed**.
  - P2: no.

### A4. Sartoretti, Paivine, Shi, Wu, Choset, "Distributed Learning of Decentralized Control Policies for Articulated Mobile Robots"
- **Identifier**: arXiv 1901.08537; DOI 10.1109/TRO.2019.2922493; IEEE T-RO 2019. https://arxiv.org/abs/1901.08537
- **Platform**: snake robot (offline) and a real hexapod (online, on hardware). The policy outputs CPG parameters.
- **Method**: each leg (or snake window) is an A3C worker agent implementing **one common shared policy**. Each leg agent observes **local** information: "The state for each agent (i.e., leg) contains raw information from the sensors of each module of the associated leg, plus a higher-level kinematic information about the overall vertical position error of the same leg."
- **Stated motivation**: "Our primary contribution shows individual agents in the A3C algorithm can be defined by independently controlled portions of the robot’s body, thus enabling distributed learning on a single robot for efficient hardware implementation." The abstract ends: "the decentralized policy can be trained with high sample efficiency."
- **Stated problem/challenge** (Discussion): "Since a single agent has no control over the other portions of the robot, and cannot instruct other agents to do any specific action, the difficulties are amplified by the agents’ need to collaborate without communication."
- **Faults**: leg removal, qualitative. "Once trained, the distributed policy is not limited to a specific number of limbs, and can scale/generalize to a different robot morphology, such as a quadruped or a hexapod where a leg has failed." Discussion: "more scalable and robust to failures (i.e. removing legs from the hexapod robot)". The removal is a static-stabilisation demo only, with no numbers.
- **Efficiency vs centralized**: "standard approaches using a centralized controller simply cannot train the agent fast enough. This is shown in Figure 8, where even after 500 episodes–corresponding to more than three hours of real world training–the centralized policy had not shown any signs of improvement). By breaking the state-action space into small regions in which each single agent of the shared environment can learn, we leverage the task homogeneity to distribute the learning, decreasing the total training time and increasing performance."
- **Comparison with monolithic at equal budget**: yes, on the hexapod (centralized policy, same number of episodes; Fig. 8).
- **Code**: github.com/gsartoretti/TRO2018-hexapodLearning (link in the paper; not opened).
- **Reading level**: FULL TEXT.
- **Tags**
  - Method overlap: **partial.** Per-leg shared policy, but local observation only, no frame re-expression, no front/rear bit, and A3C rather than PPO.
  - M1: no (no fault combinations; leg loss is a side demonstration).
  - M2: **yes.** Quote: "leverage the task homogeneity to distribute the learning, decreasing the total training time and increasing performance". Equal-episode comparison against a centralized policy is included.
  - P2: no. The qualitative "leg has failed" demo exists.

### A5. Whitman, Travers, Choset, "Learning Modular Robot Control Policies"
- **Identifier**: arXiv 2105.10049; DOI 10.1109/TRO.2023.3284362; IEEE T-RO 2023. https://arxiv.org/abs/2105.10049
- **Platform**: modular legged and leg-wheel hybrid designs, simulated and real. Model-based RL with a GNN policy.
- **Method**: "a policy graph with the same structure, where each node contains a deep neural network, and modules of the same type share knowledge via shared parameters (e.g., all legs on a hexapod share the same network parameters)". Message passing between modules.
- **Stated motivation** (Abstract / Introduction): "One could craft a policy from scratch for each new design, but such an approach is not scalable, especially given the large number of designs that can be generated from even a small set of modules." Also: "Even with a small set of modules, there is a combinatorial exponential explosion in the number of specialized robot designs that can be generated from that set … Each of these many designs needs a control policy".
- **Stated problem/challenge**: "Each module needs to behave differently depending on its context, i.e. its functional role in the system. … even within any one robot, the location of the module impacts its desired behavior, e.g. a leg should function differently when used as a front or rear limb."
- **Faults**: none in the sections read. Related-work note (on Sartoretti 2019): "when that part of the robot is removed or an additional part added, the policy can transfer to the altered design."
- **Sample efficiency / number of designs**: zero-shot transfer to designs not seen in training (Sec. 6.3). Related work: "sharing policy information among the legs enabled accelerated training compared to a centralized policy for the full robot" (said of Sartoretti 2019).
- **Comparison with monolithic**: against a "hardware-conditioned MLP" with weight sharing (Sec. 6.4): "the GNN policy had both a higher mean performance and narrower range of performance". The text read did not confirm that the training budgets were equal.
- **Code**: none found.
- **Reading level**: FULL TEXT (abstract, introduction, related work, Sec. 6.4 read; method only skimmed).
- **Tags**
  - Method overlap: **partial.** Per-module shared network with neighbour messages, not full observation per leg.
  - M1: **partial (analogous).** The combinatorial explosion is in the number of **designs**, not fault combinations. Quote: "combinatorial exponential explosion in the number of specialized robot designs".
  - M2: no direct statement about their own method. The efficiency statement is attributed to Sartoretti.
  - P2: no. Leg-wheel hybrid designs exist, but there are no faults.

---

## B. Graph / modular / morphology-token policies with per-limb or per-joint shared weights

### B1. Huang, Mordatch, Pathak, "One Policy to Control Them All: Shared Modular Policies for Agent-Agnostic Control" (SMP)
- **Identifier**: arXiv 2007.04976; ICML 2020. https://arxiv.org/abs/2007.04976
- **Platform**: planar MuJoCo agents (walker++, humanoid++, hopper++, cheetah++), TD3.
- **Method**: "a collection of identical modular neural networks … that correspond to each of the agent’s actuators. Every module is only responsible for controlling its corresponding actuator and receives information from only its local sensors." Bottom-up and top-down message passing.
- **Stated motivation** (Introduction): "if we are to ever create general, pre-trainable priors for robot control … it is imperative for policies to be applicable to agents with differing morphologies." Also: "A centralized and holistic artificial neural network policy misses an opportunity to exploit modularity and reuse advantages both at training and execution. Can we build artificial policies that simultaneously generalize to a wide variety of agents and exploit modularity and reuse?"
- **Stated problem/challenge**: "each agent may have different number of limbs, sensory inputs, motor commands, morphology, and control behaviors".
- **Faults**: none found.
- **Single-morphology comparison** (Appendix A.4): "a modular policy is certainly at a disadvantage when only trained and tested on a single morphology against a monolithic policy, since the latter is a much easier optimization problem and does not need to learn to generate messages just to coordinate limbs. … Despite the challenges, we observe that, as shown in Figure 8, the Shared Modular Policies with both-way message-passing can achieve comparable performance to a monolithic baseline in all experiments." Multi-task monolithic baseline: "fails to perform well in any environment".
- **Code**: project page huangwl18.github.io/modular-rl (in the paper).
- **Reading level**: FULL TEXT.
- **Tags**
  - Method overlap: **partial.** Per-actuator shared module, local observations plus messages.
  - M1: no.
  - M2: **partial.** "exploit modularity and reuse advantages both at training and execution" is a motivation, but on a single morphology they report parity, not a gain.
  - P2: no.

### B2. Wang, Liao, Ba, Fidler, "NerveNet: Learning Structured Policy with Graph Neural Networks"
- **Identifier**: ICLR 2018, OpenReview S1sqHMZCb. Project page: https://www.cs.toronto.edu/~tingwuwang/nervenet.html
- **Platform**: MuJoCo (standard tasks plus custom centipede/snake), PPO.
- **Method**: a GNN over the body graph, which "first propagates information over the structure of the agent and then predict actions for different parts of the agent" (project page).
- **Stated motivation** (project page): "In traditional reinforcement learning, policies of agents are learned by MLPs which take the concatenation of all observations from the environment as input … we propose NerveNet to explicitly model the structure of an agent".
- **Faults**: "disability transfer" (crippled legs), zero-shot and fine-tuning. Quote: "we notice that NerveNet is the only model able to walk in the zero-shot evaluations of centipedes."
- **Efficiency**: "NerveNet basically matches the performance of MLP in terms of sample efficiency as well as the performance after it converges" (standard MuJoCo). Fine-tuning: "by using the pre-trained model, NerveNet significantly decreases the number of episodes required".
- **Code**: github.com/WilsonWangTHU/NerveNet (linked on the project page).
- **Reading level**: **PROJECT PAGE ONLY.** The PDF is blocked by OpenReview's bot check.
- **Tags**
  - Method overlap: partial (GNN with shared node functions).
  - M1: no statement found.
  - M2: no; parity with MLP is reported.
  - P2: no. Leg disability is a pre-set body change, not mid-episode actuator loss.

### B3. Kurin, Igl, Rocktäschel, Böhmer, Whiteson, "My Body is a Cage: the Role of Morphology in Graph-Based Incompatible Control" (Amorpheus)
- **Identifier**: arXiv 2010.01856; ICLR 2021. https://arxiv.org/abs/2010.01856
- **Platform**: SMP benchmarks and Walkers (MuJoCo), TD3.
- **Method**: one token per limb, a Transformer instead of a GNN, with shared encoder and decoder across limbs.
- **Stated motivation**: "Multitask Reinforcement Learning is a promising way to obtain models with better performance, generalisation, data efficiency, and robustness. Most existing work is limited to compatible settings". Also: "the assumption that it is beneficial to restrict the model’s computation graph in this way has to our knowledge not been validated."
- **Stated problem**: "In a sparsely connected graph, crucial state information must be communicated across multiple hops, which we hypothesise is difficult in practice to learn."
- **Finding**: "morphological information encoded in the graph does not improve their performance."
- **Faults**: none found. **Single-morphology vs MLP**: not found.
- **Code**: github.com/yobibyte/amorpheus (in the paper).
- **Reading level**: FULL TEXT (abstract, introduction, keyword search).
- **Tags**: Method partial. M1 no. M2 no (multi-task data efficiency only). P2 no.

### B4. Gupta, Fan, Ganguli, Fei-Fei, "MetaMorph: Learning Universal Controllers with Transformers"
- **Identifier**: arXiv 2203.11931; ICLR 2022. https://arxiv.org/abs/2203.11931
- **Platform**: UNIMAL design space (MuJoCo), PPO, 100 training morphologies.
- **Method**: one token per module (proprioception plus morphology features), a Transformer with shared weights over tokens.
- **Stated motivation** (Abstract): "given the exponentially large number of possible robot morphologies, training a controller for each new design is impractical." Introduction: "the sample inefficiency of tabula rasa deep reinforcement learning and the challenge of designing a single robot which can perform a wide variety of tasks has led to the current dominant paradigm of ‘one robot one task’."
- **Stated challenge**: "Learning a single universal controller for a huge variety of robot morphologies is difficult due to: (1) differences in action space, sensory input, morphology, dynamics, etc. (2) … some robots might inherently be less sample-efficient".
- **Faults**: none. Zero-shot variation of dynamics and kinematics only (damping, armature, gear, and similar).
- **Efficiency vs per-robot MLPs**: "MetaMorph is significantly more sample-efficient (5×) than training independent MLPs (5×10^{6} iterations per robot)". The per-morphology MLP is called "an approximate upper bound of performance". Fine-tuning: "2-3× savings in training iterations".
- **Code**: github.com/agrimgupta92/metamorph (in the paper).
- **Reading level**: FULL TEXT.
- **Tags**
  - Method partial.
  - M1: **partial (analogous).** Exponentially many **morphologies**, not fault combinations.
  - M2: **partial (analogous).** Sharing across morphologies is more sample-efficient than one MLP per robot.
  - P2: no.

### B5. Sferrazza, Huang, Liu, Lee, Abbeel, "Body Transformer: Leveraging Robot Embodiment for Policy Learning" (BoT)
- **Identifier**: arXiv 2408.06316; CoRL 2024. https://arxiv.org/abs/2408.06316
- **Platform**: Isaac Gym (A1-Walk, Humanoid variants), PPO; imitation-learning tasks.
- **Method**: a graph of sensors and actuators as nodes, with masked attention to neighbours. **Per-node (not shared) tokenizers.**
- **Stated motivation**: "we claim that vanilla transformers do not fully exploit the structure of the robot learning problem." Also: "robot policies have mostly been exploiting the same architectures developed for natural language or computer vision, without effectively leveraging the structure of the robot body."
- **Faults**: none.
- **Efficiency**: "BoT-Mix consistently outperforms both the MLP and vanilla transformer baselines in terms of sample efficiency and asymptotic performance".
- **Shared vs per-limb tokenizer** (Appendix F.2), which runs against cross-limb weight sharing: "Transformer/BoT with per-node (de)tokenizers significantly outperform their shared (de)tokenizer counterparts … This shows that the use of tokenizers shared across different limbs for Transformer-based policies hinders efficient learning."
- **Code**: project page sferrazza.cc/bot_site (in the paper).
- **Reading level**: FULL TEXT.
- **Tags**: Method partial (structure prior, but no cross-limb sharing). M1 no. M2 **no**: their evidence is that cross-limb sharing hurts. P2 no. (MS-PPO v3 Table I reports BoT as the worst method under single-joint zero-torque faults on Go2.)

### B6. Bohlinger et al., "One Policy to Run Them All: an End-to-end Learning Approach to Multi-Embodiment Locomotion" (URMA)
- **Identifier**: arXiv 2409.06366 (v4); CoRL 2024. https://arxiv.org/abs/2409.06366
- **Platform**: 16 robots (quadrupeds, bipeds, humanoids, hexapod), MuJoCo, PPO, JAX.
- **Method**: per-joint observation plus a joint-description vector, encoded by **shared** MLPs and pooled by attention into one latent. A core MLP follows, then a "universal morphology decoder" that produces each joint's action from the shared latent and that joint's description.
- **Stated motivation**: "the field is still missing a single learning framework that can control all these different embodiments easily and effectively and possibly transfer, zero or few-shot, to unseen robot embodiments." Also: "MTRL algorithms share knowledge between tasks and learn a common representation space".
- **Efficiency**: "Figure 3 confirms the advantage in learning efficiency of MTRL over single-task learning, as URMA and the multi-head baseline learn significantly faster than the average over training only on a single robot at a time." Also: "The policy trained only on the A1 … performs distinctly worse during the 100M training steps as it needs more samples per robot to learn the task. It eventually catches up … while training for 1.6B steps directly on the A1."
- **Faults**: no joint faults found. Only observation dropout: "zero-shot performance in the setting where observations are dropped out, which can easily happen in real-world scenarios due to sensor failures."
- **Comparison at equal budget**: yes, "All policies are trained on 100 million steps per robot".
- **Code**: project page nico-bohlinger.github.io/one_policy_to_run_them_all_website/ (in the paper).
- **Reading level**: FULL TEXT.
- **Tags**: Method partial. M1 no. M2 **partial (analogous)**: cross-robot sharing gives faster learning per robot. P2 no.

### B7. Qiu, Lin, Wang, Li, Qi, Yang, "UMC: A Unified Approach for Resilient Control of Legged Robots Across Masked Malfunction Training"
- **Identifier**: arXiv 2502.03035. https://arxiv.org/abs/2502.03035 (the keywords line says "ICML"; venue status not verified).
- **Platform**: A1, Solo8, H1, G1 (Isaac Gym / Legged Gym), two-stage PPO.
- **Method**: one token per joint plus a damage-detection token; a Transformer or MLP "mask encoder". The tokenizer and detokenizer are **per-joint linear layers** ("a set of linear layers, each corresponding to a specific joint"). Weights are shared across joints only inside the attention encoder.
- **Stated motivation**: "Adaptation to unpredictable damages is crucial for autonomous legged robots, yet existing methods based on multi-policy or meta-learning frameworks face challenges like limited generalization and complex maintenance." Introduction: "these methods raise concerns about their complex maintenance, generalization to various damaged conditions, and adaptability as well as performance in situations where conditions differ from the training environment."
- **Stated problem**: "Most current research focuses on the network design based on observational signals and self-states. However, they ignore robustness, particularly when their joints or limbs malfunction."
- **Faults**: 8 categories (sensor-only; detectable and undetectable joint damage: range of motion, motor strength, velocity limits). Randomly selected joints. Inference: "different joint combinations are randomly selected using various seeds to introduce damage, thereby preventing the model from relying on prior knowledge learned from the training set". Malfunctions are introduced at different times. (The earlier 12-08 file records 2–4 joints in training and 4–5 at test for A1; not re-checked this time.)
- **Comparison**: MLP vs Transformer, each with and without UMC. Results: "improves the task completion capability by an average of 36% for the transformer and 39% for the MLP".
- **Code**: "will be made available"; no link found.
- **Reading level**: FULL TEXT.
- **Tags**
  - Method partial (shared attention across joint tokens).
  - M1: **partial.** Generalisation "to various damaged conditions" and unseen combinations, but no explicit combination-count argument.
  - M2: no statement found.
  - P2: **partial.** Multi-joint, mid-run damage on legged robots, but not wheel-legged and no explicit zero-torque category.

### B8. You, Shamsi, Wang, Allen-Blanchette, "Higher-Order Morphology Priors for Quadruped Reinforcement Learning Under Actuator Degradation"
- **Identifier**: arXiv 2610.10934 (v1, 7 Oct 2026). https://arxiv.org/abs/2610.10934 (the 12-08 file records "IROS 2026 BLPC Workshop"; not re-checked).
- **Platform**: Unitree Go1, MuJoCo Playground Go1JoystickFlatTerrain, PPO, 400M steps, seeds {11,12,13}.
- **Method**: a cell complex (12 joint nodes, 16 edges, 5 faces: 4 limbs plus a body cell) with Hodge message passing. Per-joint input = "the shared base quantities and velocity command … the position, velocity, and previous action corresponding to joint i, and additional static indicators of limb and joint type". "the same two-layer decoder f_{dec} is applied independently to each final joint embedding". Baseline **MLP-D**: "factorized per-joint MLP with shared weights and no inter-joint message passing."
- **Stated motivation** (Introduction): "Existing fault-tolerant approaches address this challenge through explicit mechanisms for adapting to the fault … This motivates the question: rather than adding dedicated fault-handling mechanisms, can robustness emerge simply from how the quadruped is represented in the policy?" Also: "we ask whether enriching the graph with mechanically meaningful higher-order structure provides a useful inductive bias for coordinated compensation under actuator degradation."
- **Stated problem**: "Actuator degradation instead directly reduces the control authority available at specific joints, requiring the remaining body to compensate." Also: "each leg acts as a mechanical unit: foot placement depends jointly on all three joints, so lost actuation at one must be compensated for by the others."
- **Faults**: torque-limit scaling ρ∈[0,1] (ρ=0 is complete loss). "We degrade two actuators at a time, giving \binom{12}{2}=66 unordered pairs, split into 44 training and 22 held-out pairs." Training mix: 30% healthy, 50% weak, 20% dead. Fixed per episode (no mid-episode onset found).
- **Equal-budget comparison with monolithic**: yes. "All actor variants share the same critic, reward, domain randomization, optimization setup, and training budget" and the actors are "parameter-matched". D→D on held-out pairs: return / survival, MLP-C 19.98/0.88, MLP-D 18.15/0.83, Hodge-F 22.40/0.94. Healthy (H→H): MLP-C best (33.88). "MLP-C improves rapidly early in training under both curricula". "MLP-D achieves a lower return and a higher velocity error, indicating that factorization alone does not explain the gain." H→D: "morphology-aware structure alone is insufficient to guarantee robustness to unseen actuator failures when the policy is trained only under nominal conditions."
- **Code**: none found.
- **Reading level**: FULL TEXT (the 12-08/12-09 files had the abstract only).
- **Tags**
  - Method partial. A per-joint shared decoder over a structured representation; the per-joint shared MLP is a baseline, and it was **worse** than the centralized MLP.
  - M1: no explicit statement. A held-out combination test exists.
  - M2: no; the centralized MLP learns faster early.
  - P2: **partial.** Exactly 2 simultaneous degraded actuators, 66 pairs, Go1, not wheel-legged, not mid-drive.

### B9. Chiappa, Marin Vargas, Mathis, "DMAP: a Distributed Morphological Attention Policy for Learning to Locomote with a Changing Body"
- **Identifier**: arXiv 2209.14218; NeurIPS 2022. https://arxiv.org/abs/2209.14218
- **Platform**: Ant, Half Cheetah, Walker, Hopper (Gym) with per-episode random lengths and thicknesses of body parts.
- **Method**: "Each component of the state history is processed independently by a temporal convolutional network (with shared weights)"; then attention; then "Independent fully-connected networks control a single joint". The per-joint controllers are **not shared**.
- **Stated motivation**: "We hypothesize that principles of the sensorimotor system provide a strong inductive bias to robustly learn such a policy" (independent low-level processing, gated connectivity, distributed control).
- **Stated problem**: "Learning to locomote when the length and the thickness of different body parts vary is challenging, as the control policy is required to adapt to the morphology".
- **Faults**: morphological perturbations, not actuator faults.
- **Reading level**: FULL TEXT (abstract and introduction).
- **Tags**: Method partial (shared encoder only). M1 no. M2 no. P2 no.

### B10. Pathak, Lu, Darrell, Isola, Efros, "Learning to Control Self-Assembling Morphologies: A Study of Generalization via Modularity"
- **Identifier**: arXiv 1902.05546; NeurIPS 2019. https://arxiv.org/abs/1902.05546
- **Method**: a dynamic graph network "with shared parameters (modular) across each limb" (Fig. 1 caption).
- **Stated motivation**: "we are primarily focused on modularity as a way of improving adaptability and generalization to novel test-time scenarios."
- **Faults / structure change**: test-time "changing the number of available limbs". Compared against "static and monolithic baselines".
- **Code**: pathak22.github.io/modular-assemblies (in the paper).
- **Reading level**: FULL TEXT (abstract, introduction, baselines).
- **Tags**: Method partial. M1 no. M2 no. P2 no.

### B11. Guo, Jiang, Wang, Gao, Chen, "Decentralized Motor Skill Learning for Complex Robotic Systems" (DEMOS). Included as a contrast: decentralized, **not** shared.
- **Identifier**: arXiv 2306.17411; DOI 10.1109/LRA.2023.3301274; RA-L 2023.
- **Method**: per-branch sub-policies with separate parameters θ_1…θ_n, plus a decoupling objective. It states that parameter sharing cannot be used: "since different modules are not homogeneous agents (i.e. agents have different observation spaces), some important technical designs such as policy parameter sharing [22, 23] can not be adopted."
- **Stated motivation**: "Since all motors are controlled in a centralized way, out-of-distribution local observations can impact global motors through the single coupled neural network policy."
- **Faults**: motor noise and motor stuck, **one motor** (left-front leg of the quadruped; left arm of the humanoid). "The decentralized policy is more robust against local motor malfunctions … compared to the centralized policy."
- **Reading level**: FULL TEXT (abstract, introduction, Sec. V-C).
- **Tags**: Method no (no sharing). M1 no. M2 no. P2 partial (single stuck motor).

### B12. Liu, Liu, Mao, Qu, "A Trainable CPG Framework for Quadruped Locomotion" (CPG–ENN)
- **Identifier**: arXiv 2610.36537 (Oct 2026). Go2.
- **Method**: "A single MLP is shared across all four legs … Each leg’s 17-D input combines six global features (5-D gait encoding and body height) with eleven per-leg features." This ENN is **pretrained by supervision from offline IK** and frozen. The RL policy itself is a single 6-D modulation actor.
- **Motivation for sharing**: no statement found. The stated motivation is gait transitions and speed tracking.
- **Faults**: none.
- **Reading level**: FULL TEXT (keyword search).
- **Tags**: Method partial (leg-shared network, not an RL policy). M1 no. M2 no. P2 no.

---

## C. Symmetry / equivariance (mirror losses, augmentation, equivariant networks)

### C1. Yu, Turk, Liu, "Learning Symmetric and Low-Energy Locomotion"
- **Identifier**: arXiv 1801.08093; DOI 10.1145/3197517.3201397; ACM TOG (SIGGRAPH) 2018.
- **Method**: a mirror-symmetry loss term (in the loss, not the reward) plus a curriculum of physical assistance. Characters: biped, humanoid, quadruped, hexapod.
- **Stated motivation**: "Although several different DRL algorithms can successfully create a running controller, the resulting motions usually look nothing like a real runner." Also: "we introduce a new term to the loss function (not the reward function) that encourages symmetric actions."
- **Faults**: none. No efficiency claim in the abstract.
- **Reading level**: FULL TEXT available (abstract and introduction read).
- **Tags**: Method no (loss only, no sharing). M1 no. M2 no. P2 no.

### C2. Mittal, Rudin, Klemm, Allshire, Hutter, "Symmetry Considerations for Learning Task Symmetric Robot Policies"
- **Identifier**: arXiv 2403.04359; DOI 10.1109/ICRA57147.2024.10611493; ICRA 2024.
- **Method**: data augmentation (with an on-policy correction) vs mirror loss. Both are implemented in rsl_rl.
- **Stated motivation**: "current deep reinforcement learning (DRL) approaches can seldom harness and exploit symmetry effectively. Often, the learned behaviors fail to achieve the desired transformation invariances and suffer from motion artifacts." Also: "During the learning process, once an asymmetry in a behavior arises, it tends to get magnified with further training."
- **Stated problem**: "Past methods on encouraging symmetry for robotic tasks have studied this topic mainly in a single-task setting … we revisit this topic for goal-conditioned tasks in robotics, where symmetry lies mainly in task execution".
- **Efficiency**: "the corresponding approach achieves faster convergence". Conclusion: "data augmentation leads to faster convergence with virtually symmetric and more optimal policies."
- **Faults**: none. The hardware is not perfectly symmetric: "uneven payload and wear-and-tear of the actuators".
- **Lead cited by the paper, not opened**: "based on the robot’s morphology, the policy can control only half of the robot, with the other half simply repeating the selected actions [14]" ([14] = Rudin et al., cat-like jumping, T-RO 2021).
- **Reading level**: FULL TEXT.
- **Tags**: Method no to partial (augmentation, no network sharing). M1 no. M2 partial ("faster convergence"). P2 no.

### C3. Su, Huang, Ordoñez-Apraez, et al., "Leveraging Symmetry in RL-based Legged Locomotion Control"
- **Identifier**: arXiv 2403.17320; DOI 10.1109/IROS58592.2024.10802439; IROS 2024.
- **Method**: PPOaug vs PPOeqic (strictly equivariant/invariant MLP built with MorphoSymm/ESCNN). Tasks: door pushing, dribbling, stand turning, slope walking (CyberDog2/Go1).
- **Stated motivation**: "Model-free reinforcement learning … faces exploration difficulty without information about the robot’s morphology. The under-exploration of multiple modalities with symmetric states leads to behaviors that are often unnatural and sub-optimal."
- **Efficiency**: "the strictly equivariant policy consistently outperforms other methods in sample efficiency and task performance in simulation." Also: "PPOaug achieves higher training returns but similar sample efficiency across three out of four tasks compared to vanilla PPO baseline. Unlike PPOeqic, PPOaug needs to learn two aproximately equivariant action distributions".
- **Transfer to the mirrored side**: door pushing "trained on 1 side": PPO 43.40, PPOaug 54.39, PPOeqic 65.65 (mean SR %); PPO trained on 2 sides 61.18. "the policy trained only with one side scenario consistently outperforms the one trained on both sides."
- **Faults**: none.
- **Reading level**: FULL TEXT.
- **Tags**: Method partial (equivariant network, no per-leg module). M1 no. M2 **yes** (sample efficiency of equivariance; one-side training transfers to the other side). P2 no.

### C4. Ordoñez-Apraez et al., "Morphological Symmetries in Robotics" (MorphoSymm)
- **Identifier**: arXiv 2402.15552; IJRR 44(10-11) 2025, DOI 10.1177/02783649241282422.
- **Method**: theory plus a library (augmentation, equivariant networks via escnn). Code: github.com/Danfoa/MorphoSymm (in the paper).
- **Stated motivation**: "we demonstrate that morphological symmetries can enhance the sample efficiency and generalization of machine learning models through data augmentation, or by applying equivariant/invariant constraints". Also: "this approach significantly mitigates the challenges of data collection in robotics." And: "This symmetry allows individuals to easily mimic a mirrored body pose by simply permuting the roles of their arms and legs."
- **Faults / RL experiments**: no RL experiments in this paper (estimation tasks only).
- **Reading level**: FULL TEXT (abstract, introduction, Sec. 6).
- **Tags**: Method partial (framework). M1 no. M2 partial (sample efficiency as a general claim). P2 no.

### C5. Wei, Chen, Xie, Katz, Gan, Gan, "Beyond Topology: A Morphological Symmetry Graph Representation for Locomotion Policy Learning" (MS-PPO; v1 title "MS-PPO: Morphological-Symmetry-Equivariant Policy…")
- **Identifier**: arXiv 2512.00727 (v3, 9 Nov 2026). https://arxiv.org/abs/2512.00727
- **Platform**: Go2 (PPO) and G1 29-DoF (FastSAC); hardware.
- **Method**: a GNN over the kinematic graph with C2 (sagittal) equivariance, built from permutations plus sign masks. "Node-type projections and L sum-aggregation graph layers share parameters consistently across symmetry orbits". 30-frame proprioceptive history.
- **Stated motivation**: "Generic networks ignore kinematic structure, while graph-based policies encode connectivity without specifying how physical quantities transform across symmetric body parts." Also: "Parameter sharing based on topology therefore does not guarantee that mirrored observations result in correspondingly transformed actions." Related work: "Topology-informed policies … improving sample efficiency [10] … parameter sharing across structurally similar body parts".
- **Faults**: "evaluate all 12 single-joint failures", zero torque, unobserved. "Fault experiments focus on single-joint zero-torque failures and do not establish robustness to simultaneous faults or other failure modes" (Limitations). Mirroring argument: "Reflection maps a unilateral fault to its counterpart on the opposite side. Uniform sampling of these mirrored faults preserves the symmetry of the fault family".
- **Relevant baseline**: MI-PPO (morphology-informed GNN with **unsigned S4 leg permutation**). "MI-PPO treats the four legs as interchangeable under unsigned S_4 permutations, overlooking their distinct spatial roles and the coordinate sign changes required by physical reflection. This constraint extends beyond the robot’s morphological symmetry and can restrict position-dependent compensation for a single-joint failure."
- **Efficiency**: "On Go2 with joint-failure exposure, MS-PPO reaches higher rewards earlier and maintains the highest reward toward the end of training." Also: "These results support topology and structured sharing as useful inductive biases for learning efficient fault compensation." Training time is 6.0 h vs PPO 3.0 h (projected, 5000 iterations).
- **Comparison with monolithic PPO**: yes, same training (Table I, joint zero-torque returns hip/thigh/calf). PPO 4.80/10.24/2.22 (seed-leg means; values from the 12-08 file, consistent with Table I as viewed); MS-PPO highest.
- **Code**: none found in the text (the 12-08 file: project page says "Coming Soon").
- **Reading level**: FULL TEXT (v3).
- **Tags**
  - Method partial: structured sharing plus signed reflection, but a GNN rather than a per-leg full-observation module.
  - M1: no.
  - M2: partial ("structured sharing as useful inductive biases for learning efficient fault compensation"; faster early reward).
  - P2: partial (zero-torque, but single joint, Go2).

### C6. Bao, Li, As, Krause, Hutter, "Symmetry-Guided Memory Augmentation for Efficient Locomotion Learning" (SGMA)
- **Identifier**: arXiv 2502.01521 (v4). Venue not stated in the text read.
- **Platform**: ANYmal D and G1, Isaac Lab, PPO; real quadruped.
- **Method**: K4/C2 symmetry data augmentation, extended to RNN hidden states. Direct tasks: "Failure of a left front leg joint (HAA, HFE, or KFE)". Augmented tasks: "Failures in other leg joints".
- **Stated motivation** (Introduction): "prevailing approaches still rely on exposing the agent to a wide range of explicitly randomized task variations—such as altered payloads, terrain properties, or joint failures—so that it can learn robust behaviors [8]. This strategy is inherently sample-inefficient: the agent wastes interactions collecting data for variations whose outcomes could have been obtained by exploiting the inherent symmetries and other structures of the robot and task. By not leveraging these inductive biases, much of the learning effort is spent on redundant experiences".
- **Example given**: "a quadruped robot with a failed left-front knee joint has a symmetric counterpart where the right-front knee fails, and the corresponding locomotion strategy can be obtained by reflecting the trajectory across the sagittal plane".
- **Efficiency**: "SGMA demonstrates markedly faster convergence … symmetry-guided augmentation accelerates learning by eliminating redundant interactions that randomization would otherwise expend on equivalent task variations." Caveat: "applying augmentation leads to a performance drop on direct tasks, with SGA-MLP performing worse than NoAug-MLP".
- **Faults**: a single joint failure per episode (left-front leg in training, the others by augmentation). The failure mechanism was not found in the sections read.
- **Comparison**: vs Rand-Memory/Rand-MLP (randomisation over all variants) and NoAug. Results in figures only.
- **Code**: project page sites.google.com/view/eth-sgma.
- **Reading level**: FULL TEXT.
- **Tags**
  - Method **partial**: symmetry reuse across legs by augmentation, not a shared leg network.
  - M1: **partial.** Many variations (joint failures among them) make randomisation sample-inefficient; symmetric variants are "redundant". There is no combination-explosion count.
  - M2: **yes.** "the agent wastes interactions collecting data for variations whose outcomes could have been obtained by exploiting the inherent symmetries".
  - P2: partial (single joint failure, ANYmal).

### C7. Chen, Pan, et al., "ReLimb: Recovering Locomotion After Limb Loss with One Policy on a Wheel-Legged Robot"
- **Identifier**: arXiv 2612.08960 (v1, 5 Dec 2026; "preliminary version").
- **Platform**: a four-leg wheel-legged robot with thigh, calf, steering and wheel per leg (16 motors); simulation plus hardware.
- **Method**: one MLP (0.1 s history), made exactly left/right equivariant by frame averaging: "\tfrac{1}{2}\bigl[g(o)+R_{a}\,g(R_{o}\,o)\bigr]". **Not a per-leg shared network.** "The rear legs are translated copies of the front legs, so left–right reflection is the body’s only" symmetry. Per-motor online flags; privileged guidance.
- **Stated motivation / hypothesis** (Introduction): "The symmetry hypothesis. A robot that has lost a left leg is no longer mirror-symmetric, but every left-leg loss has a right-side twin. ReLimb makes the policy exactly left–right equivariant by averaging it with its mirror image and trains single-leg damage on the left side alone." Related work: "In both [MS-PPO, SGMA], every faulted leg appears in training, directly or through augmented data; ReLimb never trains the right-side twin of a single-leg damage."
- **Stated problem**: "Losing a wheel, a calf, or a whole leg shifts the body’s mass and inertia and changes its ground contacts completely. … Motor feedback misleads as well."
- **Faults**: truncation levels 1–4, limp/unpowered motors, 1- and 2-leg damage. "448 simulated conditions covering 56 one- and two-leg damage classes and their mirrors". Onset at 0 s or 5 s (mid-drive). Hardware: cable pulls mid-drive.
- **Efficiency / number of conditions**: training only one side vs mirror augmentation vs training both sides. Hypothesis: "training one side succeeds as often as mirror augmentation or training both sides." No statement found about combination count as a motivation.
- **Comparison with monolithic**: their policy is itself monolithic. Mirror-averaging is compared with augmentation and with no symmetry handling.
- **Code**: none found.
- **Reading level**: FULL TEXT (introduction, related work, Sec. III–V partially).
- **Tags**: Method partial (symmetry by frame averaging, no per-leg sharing). M1 no statement found. M2 partial (one-side training covers both sides). P2 **closest problem** (wheel-legged, 16 motors, mid-drive loss), but faults are leg-truncation classes, not arbitrary 1–4 actuators.

### C8. Nie et al., "Coordinated Humanoid Robot Locomotion with Symmetry Equivariant Reinforcement Learning Policy" (SE-Policy)
- **Identifier**: arXiv 2508.01247; DOI 10.1609/aaai.v40i22.38918; AAAI 2026.
- **Stated motivation**: "existing DRL policies are typically black-box in nature, failing to leverage the inherent skill sharing offered by the symmetric morphology property of the humanoid robot". Also: "Such policies exhibit inconsistent reactions to symmetrically equivalent observations".
- **Faults**: none found. **Reading level**: FULL TEXT (abstract and introduction only).
- **Tags**: Method partial (equivariant actor). M1 no. M2 partial ("skill sharing offered by the symmetric morphology"). P2 no.

---

## D. Cross-cutting observations (facts collected; not judgements)

1. **The only paper found where a per-part shared policy receives the full observation re-expressed in its own frame on a single robot is MASA (Yan, ICRA 2024).** The left/right two-copy versions are Abdolhosseini 2019 (NET) and Hakoda 2026. All three motivate the design by efficiency, optimisation space or stability. **None involves faults.**
2. **Papers whose stated motivation is close to M2 ("what one part learns is reused"):**
   - Sartoretti 2019: "leverage the task homogeneity … decreasing the total training time".
   - MASA: "drastically reduces the optimization space and speeds up the learning process".
   - SGMA: experience for symmetric failure variants is "redundant".
   - Su 2024: sample efficiency.
   - Abdolhosseini 2019: hypothesised a "2× learning speedup".
3. **Counter-evidence to M2 found in full texts:**
   - Abdolhosseini 2019: "no consistent impact on the learning speed".
   - BoT F.2: shared tokenizers across limbs "hinders efficient learning".
   - SMP A.4: modular is "at a disadvantage" on a single morphology and reaches parity.
   - Higher-Order Priors: the per-joint shared MLP-D was below the centralized MLP-C, both healthy and degraded.
   - NerveNet (project page): parity with MLP in sample efficiency.
   - Yan 2024: naive sharing without the frame transform (MA) failed.
4. **Papers whose stated motivation uses a combinatorial-explosion argument (M1-like):**
   - Whitman 2023 ("combinatorial exponential explosion in the number of specialized robot designs").
   - MetaMorph 2022 ("exponentially large number of possible robot morphologies").
   - Both are about **designs/morphologies, not fault combinations**.
   - Among fault papers read here, no one states a fault-combination-explosion argument verbatim. UMC speaks of "generalization to various damaged conditions". SGMA speaks of randomised variations being sample-inefficient. Higher-Order tests held-out pairs without the argument.
5. **Front/rear distinction:**
   - Whitman: "a leg should function differently when used as a front or rear limb".
   - MS-PPO: the unsigned S4 leg-permutation baseline (MI-PPO) is criticised for "overlooking their distinct spatial roles and the coordinate sign changes".
   - ReLimb: rear legs are translated copies of the front legs.

---

## E. Searches run

| Where | Exact query |
|---|---|
| arXiv HTML (direct fetch by id) | 2007.04976, 2010.01856, 2203.11931, 2408.06316, 2409.06366, 2502.03035, 2512.00727, 2403.17320, 2403.04359, 2610.10934, 2612.08960, 2402.15552, 2502.01521, 1801.08093, 2306.16316, 2209.14218, 2212.09078, 2306.17411, 2508.01247, 2607.11624, 2105.10049, 1901.08537, 1902.05546, 2610.36537 |
| arXiv API | `ti:"geometric regularity" AND ti:symmetry` and others → **HTTP 429 (rate-limited), no results** |
| Semantic Scholar API | 4 title queries → **HTTP 429, no results** |
| OpenAlex | "geometric regularity robot intrinsic symmetry continuous control"; "distributed morphological attention policies"; "multi-embodiment legged robot control sequence modeling"; "decentralized motor skill learning complex robotic systems"; "shared leg policy quadruped parameter sharing legs reinforcement learning"; "leg-centric observation frame shared policy legged robot"; "graph neural network policy quadruped locomotion reinforcement learning"; "equivariant policy quadruped locomotion reinforcement learning"; "learning modular robot control policies"; "Distributed learning of decentralized control policies for articulated mobile robots" |
| WebSearch | `"On Learning Symmetric Locomotion" Abdolhosseini pdf`; `quadruped locomotion policy shared network for each leg observation transformed into leg frame reinforcement learning` (extended); `morphology-aware or equivariant policy legged robot joint failure parameter sharing across legs 2025 2026 arXiv` (extended); `wheel-legged robot reinforcement learning symmetry equivariant or shared leg network policy` |
| Publisher / author pages | Frontiers (Hakoda 2026) HTML; UBC PDF (Abdolhosseini 2019); NerveNet project page |
| Reference-list following | MS-PPO v3 refs [7–25]; Hakoda refs (Yan 2024, Sonmez 2024, Li 2025); Mittal refs [8,14,17–19]; Higher-Order refs (DMAP); Whitman related work (Sartoretti 2019) |

## F. Could not open / limits

- **NerveNet full text**: the OpenReview PDF is blocked by a bot check (both curl and WebFetch). Only the project page was read.
- **Rudin et al. 2021, "Cat-like jumping…"** (half-robot policy mirrored to the other half): known only through Mittal's sentence; not opened.
- **EAT** (2212.09078, Yu et al., ICRA 2023): abstract and introduction read; the text read shows no per-limb sharing, so no card was made.
- **SKooP** (2607.11624): downloaded, only the title and author block seen; no card.
- **PolyMorph** (2610.19615) and **SWAP** (2606.19928): known only from search snippets; not opened.
- **Not covered**:
  - GET-Zero (Patel & Song, ICRA 2025).
  - Structure-aware transformer (Hong et al., ICLR 2022).
  - MI-HGNN and MS-HGNN (perception and dynamics, not policies).
  - Li et al. 2025, bimanual symmetric RL (2505.05287).
  - Sonmez et al. 2024 (model-based, cited by Hakoda as MARL-style symmetric).
  - Ding et al. 2024 (symmetry-guided gait hierarchy).
  - HyperDistill / ModuMorph and similar cross-morphology works.
  - Snowflake / Feudal Graph RL.
  - Forward-citation tracking (Semantic Scholar was rate-limited). This belongs to S5.
- **Values carried over from the 12-08 file and not re-verified this time**:
  - MS-PPO Table I per-method numbers other than those quoted.
  - UMC's exact count of simultaneous faults in training and test.
- **Not checked**: Chinese databases; IEEE Xplore; Google Scholar.
