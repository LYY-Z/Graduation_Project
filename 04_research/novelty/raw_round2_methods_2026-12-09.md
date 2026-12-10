# Raw round 2: methods for one policy across many conditions (2026-12-09)

Scope: methods that make one RL control policy perform well across many conditions where naive joint training underperforms per-condition specialists. Robotics first, then general multi-task RL, 2017 to Dec 2026. Facts and URLs only.

How this was produced:
- 8 Sonnet sub-agents searched in parallel: one per family 1-7, plus one on symmetry and PPO stability. Each opened arXiv abstract pages; most also opened HTML or full text for key papers.
- The lead merged the results and re-opened sources to spot-check claims (Section 9).

Evidence tags:
- **[read]**: number seen in full text or HTML, by a WebFetch summariser.
- **[abstract]**: from the abstract page only.
- **[snippet]**: from a search result only, page not opened.
- **[lead-checked]**: the lead re-opened the source and confirmed it.

Caveat: WebFetch returns a small-model summary of the page. Re-check every [read] number against the PDF before citing it in a thesis.

"Fault loco?" means: applied to actuator-failure locomotion?

---

## 1. Specialist-to-generalist distillation and teacher guidance

| Paper | Year | Venue | URL | What it does | Demonstrated | Gain vs naive joint / direct RL | Code | Fault loco? |
|---|---|---|---|---|---|---|---|---|
| DAgger (Ross, Gordon, Bagnell) | 2011 | AISTATS | https://arxiv.org/abs/1011.0686 | Iterative imitation on the states the learner itself visits. | IL benchmarks | not reported [abstract] | none found | no |
| Policy Distillation (Rusu et al.) | 2016 | ICLR | https://arxiv.org/abs/1511.06295 | Merges several single-task policies into one network. | Atari | Abstract says the multi-task distilled agent beats a jointly trained DQN; no numbers [abstract] | none found | no |
| Actor-Mimic (Parisotto et al.) | 2016 | ICLR | https://arxiv.org/abs/1511.06342 | One network learns from multiple expert teachers. | Atari | not reported [abstract] | none found | no |
| Distral (Teh et al.) | 2017 | arXiv page lists no venue (NeurIPS 2017 by common citation, unverified here) | https://arxiv.org/abs/1707.04175 | Task policies are KL-regularised toward a shared distilled policy. The abstract argues that gradient interference hurts shared-parameter multi-task training. | 3D environments | qualitative [abstract] | none found | no |
| Kickstarting (Schmitt et al.) | 2018 | arXiv | https://arxiv.org/abs/1803.03835 | Adds a teacher-distillation auxiliary loss to RL, with multiple teachers. | DMLab-30 | Reaches the from-scratch agent's performance in about 10x fewer steps and ends 42% higher [abstract] | none found | no |
| TGRL (Shenfeld et al.) | 2023 | ICML | https://arxiv.org/abs/2307.03186 | Weights reward against teacher imitation adaptively, using a reward-only counterfactual policy. | Sim: Shadow Hand, Light-Dark Ant | Shadow Hand success: TGRL 73%, RL 47%, teacher-student learning 54%, teacher 78% [read] | https://sites.google.com/view/tgrl-paper/ | no |
| Barkour (Caluwaerts et al.) | 2023 | arXiv | https://arxiv.org/abs/2305.14654 | Distils specialist skills into a Transformer generalist. | Real quadruped agility course | Generalist 0.73±0.062 vs specialists 0.77±0.064. A single direct-RL policy "could not climb the A-frame and could not perform the broad jump" [read] | none (site only) | no |
| Robot Parkour Learning (Zhuang et al.) | 2023 | CoRL | https://arxiv.org/abs/2309.05665 | Distils 5 specialist skills into one vision policy with DAgger. | Sim, A1 | Success climb/leap/crawl/tilt/run: distilled 86/80/100/73/100 vs "No Distill" 0/0/73/0/100 [read]. The no-distill baseline is vision-based (confounded). | https://github.com/ZiwenZhuang/parkour | no |
| ANYmal Parkour (Hoeller et al.) | 2023 | arXiv (Science Robotics 2024 per a listing, unverified) | https://arxiv.org/abs/2306.14874 | Hierarchical skill selection, not distillation. | ANYmal | not reported | unknown | no |
| Extreme Parkour (Cheng et al.) | 2023 | arXiv | https://arxiv.org/abs/2309.14341 | Single end-to-end policy; the abstract mentions no distillation. | Low-cost quadruped | not reported | none found | no |
| Parkour in the Wild (Rudin et al.) | 2025 | arXiv | https://arxiv.org/abs/2505.11164 | Distils 9 terrain experts with DAgger, then RL fine-tunes on 24 terrains. | Sim, ANYmal D | Distillation alone: about -10.4% success vs the experts. After fine-tuning: +3.1% vs the experts on average. Unseen terrain: 11.3% to 54.4% to 92.4%. RL from scratch "failed to solve all terrains" (figure) [read] | none found | no |
| X-Loco | 2026 | arXiv (RSS 2026 per a snippet) | https://arxiv.org/abs/2603.03733 | Distils 3 privileged specialists into a vision MoE student. | Isaac Lab, G1 | Locomotion success 0.939 vs PPO(depth) 0.799. Same framework with an MLP student: 0.692 locomotion and 0.561 whole-body [read] | none found | no |
| UniLegs | 2025 | arXiv | https://arxiv.org/abs/2507.22653 | One teacher per morphology, distilled into one Transformer or MLP student. | A1, Aliengo, ANYmal, 6- and 8-leg robots; real Go2 | Transformer 94.47% and MLP 90.45% of teacher performance; Go2 unseen 72.64% [read] | none found | no |
| **ADAPT** (Wu et al.) | 2023 | DAI'23 | https://arxiv.org/abs/2312.17606 | 12 per-joint teachers, each conditioned on a degradation rate d∈[0,1]. Transformer student trained by offline BC (MSE). | Sim, real A1 | "both Single Policy and MLP suffer a severe performance deterioration" above degradation about 0.9. The student "closely matches the Teacher Policy's performance across most scenarios" (heat maps, no table) [read, lead-checked] | https://github.com/WentDong/Adapt | **yes** |
| **AcL** (Action Learner) | 2025 | arXiv | https://arxiv.org/abs/2503.21401 | Per-fault teachers whose actions act as style-reward references for one encoder-decoder student with a fault label. Not output-copy distillation. | Go2 sim and real, 11 fault cases | no numbers; no single-policy baseline [read] | https://github.com/ACT-legmotion/ACL-ActionLearner ("after acceptance"; not opened) | **yes** |
| Saving the Limping (Liu et al.) | 2022 | RA-L submission | https://arxiv.org/abs/2210.00474 | Privileged teacher to student, with joint-locking faults. | Isaac Gym, A1 | Real-robot 20 s survival: hip 20%→100%, thigh 5%→100%, calf 35%→100%, comparing training without and with faults [read] | none (project page) | **yes** |

BC-regularised PPO / "PPO + teacher action auxiliary loss" for multi-condition legged control: no dedicated paper was found. Kickstarting and TGRL are the closest. IFM (2311.02304: DAgger from MPC, then PPO fine-tuning) and APEX (2505.10022: decaying action priors) were seen in snippets only.

## 2. Architectures

| Paper | Year | Venue | URL | What it does | Demonstrated | Gain vs naive / single MLP | Code | Fault loco? |
|---|---|---|---|---|---|---|---|---|
| **MoE RL for Fault-Tolerant Legged Locomotion** (Turrisi, Pali, Oneto, Semini; IIT DLS) | 2026 | arXiv | https://arxiv.org/abs/2606.25965 | Shared encoder plus one expert head per fault class. A concurrently trained fault classifier selects the expert one-hot (no learned gate). Uses bilateral symmetry to reduce fault classes. | Go2 in Isaac Lab (No Fail, LF, LH, LH+RH); real robot qualitative | "consistently outperform monolithic policies of comparable size"; Small MoE is comparable to Large MLP. Plots only, no numbers [read, lead-checked abstract] | https://github.com/iit-DLSLab/fault-locomotion-isaaclab | **yes** |
| MoE-Loco (Huang et al.) | 2025 | arXiv | https://arxiv.org/abs/2503.08564 | MoE actor, critic and gate for multi-terrain, multi-gait locomotion. | Sim, real Go2 | Mixed benchmark success: MoE 0.879, param-matched MLP 0.571, RMA 0.000. The MLP wins on quadruped slope (0.988 vs 0.956). Gradient cosine (Bar q vs Slope-up b): 0.278 with MoE vs -0.132 standard [read, lead-checked] | none (moe-loco.github.io) | no |
| CMoE (Ma et al.) | 2026 | arXiv | https://arxiv.org/abs/2603.03067 | MoE plus contrastive loss on expert activations per terrain. Humanoid, not quadruped. | G1 sim and real | Success (base / vanilla MoE / CMoE): gap 0.221/0.818/0.974; Mix1 0.276/0.605/0.767 [read; the agent flagged an ambiguity in the table's column mapping] | project page only | no |
| CoRe-MoE | 2026 | arXiv | https://arxiv.org/abs/2606.04718 | Two-stage contrastive reweighted MoE; gait/terrain decoupling. | G1 | not reported [abstract] | none | no |
| MELA (Yang et al.) | 2020 | Science Robotics | https://arxiv.org/abs/2012.05810 | Gating network blends pretrained experts. | Real quadruped | not read | not checked | no |
| MCP (Peng et al.) | 2019 | NeurIPS (unverified) | https://arxiv.org/abs/1905.09808 | Multiplicative composition of Gaussian primitives. | Sim characters | not read | none on page | no |
| Soft Modularization (Yang et al.) | 2020 | NeurIPS (unverified) | https://arxiv.org/abs/2003.13661 | Per-task soft routing over a modular network. | Meta-World | qualitative [abstract] | https://rchalyang.github.io/SoftModule | no |
| CARE (Sodhani et al.) | 2021 | ICML | https://arxiv.org/abs/2102.06177 | Context-attention over a set of encoders. | Meta-World | SOTA claim [abstract] | none on page | no |
| PaCo (Sun et al.) | 2022 | NeurIPS | https://arxiv.org/abs/2210.11653 | Shared parameter subspace with a per-task composition vector. | Meta-World | 93.3±5.8 vs MT-SAC 84.5±12.4 vs CARE 86.6±9.8 [snippet] | none on page | no |
| MOORE | 2024 | ICLR | https://arxiv.org/abs/2311.11385 | Orthogonalised mixture of experts. | MiniGrid, Meta-World | SOTA claim [abstract] | none on page | no |
| HyperZero (Rezaei-Shoshtari et al.) | 2023 | AAAI | https://arxiv.org/abs/2211.15457 | Hypernetwork maps MDP parameters to policy weights. | DMC | qualitative [abstract] | https://github.com/SAIC-MONTREAL/hyperzero [snippet] | no |
| Hypernetwork-conditioned fixed-wing (Marquis, Farhood) | 2026 | arXiv | https://arxiv.org/abs/2604.03392 | FiLM/LoRA hypernetwork conditioned on an actuator-fault vector, vs an MLP with the fault input appended. | 6-DoF aircraft sim | Rudder flutter max position error avg/worst: MLP 79.41/159.91 m vs FiLM+HC 18.70/26.73 m [read] | none | actuator faults, aircraft (not legged) |
| Hou et al., Multi-Task Active FT Controller | 2024 | ICRA 2024 (arXiv comment) | https://arxiv.org/abs/2402.08996 | Three task policies (healthy, power loss, locking) trained in parallel, with symmetric reflection initialisation. | SOLO8, zero-shot real | Locked-leg contact time (lower is better): Mix 6.99 vs Ours 4.87 at high speed [read] | none | **yes** [lead-checked abstract] |
| DreamFLEX | 2025 | ICRA 2025 | https://arxiv.org/abs/2502.05817 | Estimated joint-fault vector modulates the policy latent (FiLM-like). | Go1 rough terrain | not read | project page | **yes** |

## 3. Optimisation-level fixes

| Paper | Year | Venue | URL | What it does | Demonstrated | Gain | Code | Fault loco? |
|---|---|---|---|---|---|---|---|---|
| PCGrad | 2020 | NeurIPS | https://arxiv.org/abs/2001.06782 | Projects away conflicting task gradients. | MTL, Meta-World | qualitative [abstract] | https://github.com/tianheyu927/PCGrad | no |
| CAGrad | 2021 | NeurIPS | https://arxiv.org/abs/2110.14048 | Average-loss descent regularised by the worst-task improvement. | MTL, RL | qualitative [abstract] | none on page | no |
| GradNorm | 2018 | ICML | https://arxiv.org/abs/1711.02257 | Balances gradient magnitudes across tasks. | Vision | no RL | none | no |
| PopArt multi-task | 2019 | AAAI | https://arxiv.org/abs/1809.04474 | Per-task value-target normalisation. | Atari-57, DMLab-30 | above median human on Atari with one set of weights [abstract] | none | no |
| Nash-MTL | 2022 | ICML | https://arxiv.org/abs/2202.01017 | Nash-bargaining gradient combination. | MTL | not reported | none on page | no |
| FAMO | 2023 | arXiv | https://arxiv.org/abs/2306.03792 | O(1) adaptive task weighting. | MTL, RL | not reported | https://github.com/Cranial-XIX/FAMO | no |
| Multi-Critic Actor Learning (Mysore et al.) | 2022 | ICLR | https://iclr.cc/virtual/2022/poster/6568 | One critic per task, shared actor. | Multi-style tasks | "up to 56%" over single critic [snippet] | none | no |
| GCR-PPO (Munn et al.) | 2025 | arXiv | https://arxiv.org/abs/2509.14816 | Multi-head critic with priority-based conflict resolution (built on PCGrad). | 13 Isaac Lab tasks | +4.6% average over PPO. On Go2 rough terrain: -1.37% [read] | https://github.com/humphreymunn/GCR-PPO | no |
| TOPPO | 2026 | NeurIPS 2026 | https://arxiv.org/abs/2605.11473 | Per-task PopArt, critic LayerNorm, FairGrad and PCGrad in PPO. | Meta-World MT50 | 90.9±1.6% vs vanilla MT-PPO 78.5±3.3%. Worst-10 tasks: 56.5% vs 6.6%. Critic gradient norms span 497x across tasks [read] | https://github.com/NAIVlab/TOPPO | no |
| PEGrad | 2025 | CoRL | https://arxiv.org/abs/2509.01765 | Projects gradients between task and energy objectives. | DMC, Go2 | 64% less energy [abstract] | none | no |
| Multi-critic locomanipulation | 2025 | arXiv | https://arxiv.org/abs/2507.08656 | Separate critics per reward group. | Quadruped with arm | not reported | site only | no |
| In Defense of Unitary Scalarization (Kurin et al.) | 2022 | NeurIPS | https://arxiv.org/abs/2201.04122 | Shows a plain summed loss matches specialised MTO methods. | MTL plus Meta-World | MT10 on par; MT50 PCGrad "slightly above", not significant [read] | https://github.com/yobibyte/unitary-scalarization-dmtl | no |
| Do Current MTO Methods Even Help? (Xin et al.) | 2022 | arXiv (NeurIPS 2022 by common citation, unverified here) | https://arxiv.org/abs/2209.11379 | "no performance gains" in language and vision. | Supervised | none | none | no |

Multi-critic used in locomotion (snippets only): BeamDojo 2502.10363, 2503.01842, APEX 2511.09091, 2608.28140.

## 4. Sampling and curriculum

| Paper | Year | Venue | URL | What it does | Demonstrated | Gain vs uniform / naive | Code | Fault loco? |
|---|---|---|---|---|---|---|---|---|
| PLR (Jiang et al.) | 2021 | ICML (unverified) | https://arxiv.org/abs/2010.03934 | Replays levels by learning potential (TD error). | Procgen | Combined with UCB-DrAC: >76% test-return improvement over standard RL baselines [abstract] | facebookresearch/level-replay (unopened) | no |
| PAIRED | 2020 | NeurIPS (unverified) | https://arxiv.org/abs/2012.02096 | Regret-maximising environment adversary. | Mazes | qualitative | none on page | no |
| Robust PLR | 2021 | NeurIPS | https://arxiv.org/abs/2110.02439 | Dual curriculum design; trains only on curated levels. | Mazes, car racing | qualitative | dcd repo | no |
| ACCEL | 2022 | ICML | https://arxiv.org/abs/2203.01302 | Mutates and edits high-regret levels. | BipedalWalker, mazes | qualitative | https://github.com/facebookresearch/dcd [snippet] | no |
| ALP-GMM (Portelas et al.) | 2019 | CoRL | https://arxiv.org/abs/1910.07224 | Absolute learning progress with a GMM over environment parameters. | Parametric BipedalWalker | not reported [abstract] | https://github.com/flowersteam/teachDeepRL | no |
| TSCL (Matiisen et al.) | 2017 | arXiv | https://arxiv.org/abs/1707.00183 | Learning-progress task selection. | Addition, Minecraft | "an order of magnitude faster than uniform sampling" [abstract] | none | no |
| LP-ACRL (Li, Li, Hutter) | 2026 | arXiv | https://arxiv.org/abs/2601.17428 | Online learning-progress task sampling over terrain and command space. | ANYmal D real, 2.5 m/s | 80% success on 600 tasks within 1500 iterations, a level "most baselines do not achieve even after 3000 iterations" (baselines: Uniform, ALP, PLR, hand-designed) [read] | none (site only) | no |
| ADR (OpenAI) | 2019 | arXiv | https://arxiv.org/abs/1910.07113 | Expands randomisation ranges automatically. | Shadow Hand | qualitative | none | no |
| Active DR (Mehta et al.) | 2019 | CoRL (unverified) | https://arxiv.org/abs/1904.04762 | Learns which environment parameters to sample. | Sim and real | qualitative | https://github.com/montrealrobotics/active-domainrand | no |
| **ACDR** (Okamoto, Kera, Kawamoto) | 2021 | arXiv | https://arxiv.org/abs/2111.10005 | Curriculum over the actuator-failure coefficient k. hard2easy starts at k=0 (dead joint) and widens. | Ant-v2, PPO | Uniform DR "performed worse than the baseline". ACDR_h2e is best in all cases (figures only) [read] | none | **yes** |
| **Random Joint Masking** (Kim et al.) | 2024 | ICRA 2024 per agent (arXiv page shows no venue) | https://arxiv.org/abs/2403.00398 | Joint masking, joint-status estimator, and progressive curriculum (normal, then single joints, then all). | Go1 real | Total RMSE: baseline 0.5787, +mask 0.3662, +status 0.2529, full 0.1951. Normal: 0.1469 baseline vs 0.1699 full [read, lead-checked] | none | **yes** |
| **Fault-Aware Robust Control via Adversarial RL** (Yang et al.) | 2020 | arXiv | https://arxiv.org/abs/2011.08728 | Trains alternately on the joint-damage cases where the policy is worst. | D'Claw, D'Kitty | Real D'Claw noise test: 76.67% vs SAC 10.00%. No uniform-damage control [read] | none | **yes** |
| legged_gym terrain curriculum (Rudin et al.) | 2021 | CoRL | https://arxiv.org/abs/2109.11978 | Game-inspired promote/demote terrain curriculum. | ANYmal | minutes-scale training [abstract] | https://github.com/leggedrobotics/legged_gym | no |
| Adversarial fine-tuning offline-to-online (Ayabe et al.) | 2025 | arXiv | https://arxiv.org/abs/2510.13358 | Adaptive curriculum for injecting actuator-fault perturbations. | Sim locomotion | qualitative | none | **yes** (sim) |
| HORIZON (Bai et al.) | 2026 | arXiv | https://arxiv.org/abs/2606.05143 | Expands domains only within the recoverable boundary. | Quadruped | Abstract: adding domains beyond a compact core "can reduce robustness"; offline expert distillation cannot replace on-policy joint training [abstract] | none | not stated |
| TOLEBI | 2026 | ICRA 2026 | https://arxiv.org/abs/2602.05596 | Joint-status module, failure curriculum and fallibility reward. | TOCABI humanoid | Joint-locking success: baseline 0.0832, masking+status 0.5060, full 0.8127. Healthy: 0.9893 vs 0.9624 [read] | none | **yes** |

## 5. Exploiting structure

| Paper | Year | Venue | URL | What it does | Demonstrated | Gain | Code | Fault loco? |
|---|---|---|---|---|---|---|---|---|
| Yu, Turk, Liu: symmetric low-energy locomotion | 2018 | SIGGRAPH/TOG | https://arxiv.org/abs/1801.08093 | Mirror-symmetry loss term plus assistance curriculum. | Sim, multiple morphologies | qualitative | none found | no |
| Abdolhosseini et al. | 2019 | MIG | https://www.cs.ubc.ca/~van/papers/2019-MIG-symmetry/2019-MIG-symmetry.pdf | Compares duplicated mirrored data (DUP), mirror loss (LOSS), symmetric network (NET) and phase constraint (PHASE). | Sim locomotion | See Section 8(c) | https://github.com/UBCMOCCA/SymmetricRL [snippet] | no |
| Mittal et al. | 2024 | ICRA | https://arxiv.org/abs/2403.04359 | Augmentation vs mirror loss for task-symmetric policies. | ANYmal climb/push, Trifinger, CartPole | Return, vanilla PPO vs PPO+aug: ANYmal-Climb 15.544 vs 17.462; Trifinger 2153 vs 2285 [read via HTML summary] | Isaac Lab `RslRlSymmetryCfg`; rsl_rl `extensions/symmetry.py` | no |
| Su et al. | 2024 | IROS | https://arxiv.org/abs/2403.17320 | Hard equivariant networks (PPOeqic) vs augmentation (PPOaug). | Quadruped loco-manipulation, biped | Door push SR: 43.40±1.73 (PPO), 54.39±32.56 (aug), 65.65±23.16 (eqic) [read via HTML summary] | none found | no |
| Morphological Symmetries (Ordoñez-Apraez et al.) | 2025 | IJRR | https://arxiv.org/abs/2402.15552 | Symmetry as augmentation or as equivariant constraints. | Biped, quadruped | not read | MorphoSymm [snippet] | no |
| MS-HGNN (Xie et al.) | 2025 | L4DC | https://arxiv.org/abs/2412.01297 | Morphology-symmetric heterogeneous GNN. | A1 GRF estimation (supervised) | small RMSE gain [snippet] | https://github.com/lunarlab-gatech/MorphSym-HGNN | no |
| **MS-PPO** "Beyond Topology" (Wei et al.) | 2025-26 | preprint | https://arxiv.org/abs/2512.00727 | Equivariant graph actor and invariant critic from morphological symmetry. | Go2 incl. single-joint zero-torque faults; G1 | See Section 8(a) table [read, lead-checked] | project page, "will be made publicly available" | **yes** |
| NerveNet | 2018 | ICLR | https://iclr.cc/virtual/2018/poster/66 | GNN policy over the body graph. | MuJoCo | not read | not checked | no |
| SMP (Huang et al.) | 2020 | ICML | https://arxiv.org/abs/2007.04976 | One shared module per actuator, with message passing. | 20+ planar agents | not read | https://github.com/huangwl18/modular-rl | no |
| Amorpheus (Kurin et al.) | 2021 | ICLR | https://arxiv.org/abs/2010.01856 | Transformer over limbs. | MuJoCo | not read | not checked | no |
| MetaMorph | 2022 | ICLR | https://arxiv.org/abs/2203.11931 | Morphology-conditioned transformer. | Modular robots | not read | none found | no |
| Body Transformer | 2024 | CoRL | https://arxiv.org/abs/2408.06316 | Masked attention over the body graph. | IL, RL | Beats MLP and vanilla transformer [abstract]; lowest on MS-PPO's fault benchmark | site | no |
| URMA | 2024 | preprint | https://arxiv.org/abs/2409.06366 | Morphology-agnostic encoder and decoder across 16 robots. | Sim, 3 real robots | not read | none found | no |
| ManyQuadrupeds | 2024 | ICRA | https://arxiv.org/abs/2310.10486 | One CPG-inspired policy across 16 quadrupeds. | Go1, A1 | [snippet] | not checked | no |
| GenLoco | 2022 | CoRL | https://arxiv.org/abs/2209.05309 | Morphology randomisation. | A1, Mini Cheetah, Sirius | not reported | https://github.com/HybridRobotics/GenLoco | no |
| PolyMorph | 2026 | RA-L | https://arxiv.org/abs/2610.19615 | Per-joint decoder plus graph transformer. | Multi-morphology | not reported | none | no |
| DEMOS (Guo et al.) | 2023 | preprint | https://arxiv.org/abs/2306.17411 | Decentralised policy over motor groups. | Quadruped, humanoid | Claims robustness to local motor malfunction [abstract] | none | partly |
| MASQ | 2024 | preprint | https://arxiv.org/abs/2408.13759 | Per-leg agents (MAPPO) with a shared critic. | Real quadruped | qualitative | none | no |
| Higher-order morphology priors (Hodge; You et al.) | 2026 | preprint | https://arxiv.org/abs/2610.10934 | Hodge message passing on a cell complex. | Go1 sim, degraded joints | Held-out pairs, return: Hodge-F 22.40±0.63 vs MLP-C 19.98±0.50 vs GCN 15.35. Zero-shot from healthy training, MLP-C wins (16.89 vs 15.59) [read] | none | **yes** |
| Symmetry-Guided Memory Augmentation | 2025 | arXiv | https://arxiv.org/abs/2502.01521 | Memory-augmented locomotion learning; abstract mentions symmetry and joint failures. | Quadruped, humanoid | not reported | none | yes (abstract) |

## 6. Adaptation instead of one fixed policy

| Paper | Year | Venue | URL | What it does | Demonstrated | Gain | Code | Fault loco? |
|---|---|---|---|---|---|---|---|---|
| MAML | 2017 | ICML | https://arxiv.org/abs/1703.03400 | Meta-learned initialisation. | Few-shot tasks, RL | not reported | not checked | no |
| RL² | 2016 | arXiv | https://arxiv.org/abs/1611.02779 | RNN as the learner across episodes. | Bandits, MDPs | not reported | not checked | no |
| Nagabandi et al., Learning to Adapt | 2019 | ICLR | https://arxiv.org/abs/1803.11347 | Meta-learned dynamics prior with online adaptation (model-based). | Sim crippled legs; real millirobot missing a leg | not reported [abstract] | site | **yes** |
| PEARL | 2019 | ICML (unverified) | https://arxiv.org/abs/1903.08254 | Probabilistic latent context, off-policy meta-RL. | Meta-RL suites | 20-100x sample efficiency vs prior meta-RL [abstract] | not checked | no |
| RMA | 2021 | RSS | https://arxiv.org/abs/2107.04034 | Base policy plus history-based extrinsics estimator. | A1 | not reported | not checked | no |
| Hardware Conditioned Policies | 2018 | arXiv | https://arxiv.org/abs/1811.09864 | Policy conditioned on a hardware vector. | Sim robots | not reported | not checked | no |
| IT&E (Cully et al.) | 2015 | Nature | https://arxiv.org/abs/1407.3501 | Behaviour map plus Bayesian-optimisation trials after damage. | Hexapod, arm | recovers "in under two minutes" [abstract] | https://github.com/resibots/ITE [snippet] | **yes** |
| LocoFormer (Liu, Pathak, Agarwal) | 2025 | CoRL 2025 per agent (arXiv page shows none) | https://arxiv.org/abs/2509.23745 | Long-context Transformer-XL across episodes, trained on many procedurally generated robots. | 10 unseen sim robots; real Go2 knee lock and cut legs | Normalised displacement on unseen robots: 0.96±0.19 zero-shot vs Conditioning 0.78±0.37 vs GRU 0.37±0.41 vs expert 0.99. Go2 knee lock: "walk after 2-3s of adaptation". About 500x the compute of one specialist [read, lead-checked] | no official code | **yes** |
| Meta Strategy Optimization (Yu et al.) | 2019 | arXiv | https://arxiv.org/abs/1909.12995 | Latent-variable policy with a few-trial latent search. | Real quadruped, weakened motor | not reported | none | **yes** |
| Meta-RL for adaptive motor control (Li et al.) | 2021 | arXiv | https://arxiv.org/abs/2101.07599 | Model-based meta-RL. | SpotMicro sim, blocked motor | Snippet says it failed to transfer from one blocked leg to another (unverified) | none | **yes** |
| Single-shot diagnosis and adaptation | 2019 | arXiv | https://arxiv.org/abs/1910.01240 | LSTM diagnoses damage, then selects a gait. | Hexapod | not reported | none | **yes** |
| Adaptive gait timing (fault-tolerant) | 2026 | IROS 2026 | https://arxiv.org/abs/2608.07328 | Asymmetric actor-critic plus learnable gait frequency, for power loss. | 68 kg quadruped | not reported | none | **yes** |

Residual policies per fault, and deployment-time fine-tuning after real joint failure: the agent found no clear legged example. UMC (2502.03035) was seen as a snippet only.

## 7. Termination, reward and constraint design

| Paper | Year | Venue | URL | What it does | Demonstrated | Gain vs reward-only PPO | Code | Fault loco? |
|---|---|---|---|---|---|---|---|---|
| CaT (Chane-Sane et al.) | 2024 | arXiv | https://arxiv.org/abs/2403.18765 | Constraint violation becomes a stochastic termination; a minimal change to PPO. | Solo-12 real | not reported [abstract] | https://constraints-as-terminations.github.io | no |
| SoloParkour | 2024 | CoRL | https://arxiv.org/abs/2409.13678 | Privileged policy warm-starts constrained off-policy visual RL. | Solo-12 | not reported | project page | no |
| Not Only Rewards But Also Constraints (Kim et al.) | 2024 | T-RO | https://arxiv.org/abs/2308.12517 | Constraint types plus a constrained policy optimiser (the probable N-P3O referent; name not confirmed). | 7 robots, sim and real | Single reward coefficient to tune [abstract] | none found | no |
| Evaluation / Exploring Constrained RL for Legged Locomotion (Lee et al.) | 2023/IROS 2024 | arXiv / IROS | https://arxiv.org/abs/2309.15430 | Compares first-order constrained RL algorithms. | 3 robots | fewer violations [abstract] | none | no |
| P3O (Zhang et al.) | 2022 | IJCAI | https://arxiv.org/abs/2205.11814 | Penalised PPO, single unconstrained objective. | Safety Gym | vs safe-RL baselines only | unconfirmed | no |
| ROGER | 2025 | RSS | https://arxiv.org/abs/2510.10759 | Online adaptation of reward vs penalty gains near constraint thresholds. | 60 kg quadruped | up to 50% more primary reward vs constrained SOTA [snippet] | https://github.com/Arthicha/ROGER_public [snippet] | no |
| Environment Design Matters (Reda et al.) | 2020 | MIG | https://arxiv.org/abs/2010.04304 | Ablates rewards, termination, curriculum and torque limits. | Sim | survival-bonus finding not verified as this paper's | none | no |
| CaT on Bolt biped | 2025 | arXiv | https://arxiv.org/abs/2508.02194 | CaT plus domain randomisation. | Bolt | not reported | not checked | no |
| Humanoid CaT (Leziart et al.) | 2026 | SII | https://humanoid-cat.github.io/ | CaT for humanoid loco-manipulation. | Humanoid | not reported | not checked | no |
| Reward curricula: CHRL / HACL / TransCurriculum | 2023-26 | arXiv | https://arxiv.org/abs/2310.15583 ; https://arxiv.org/abs/2505.18429 ; https://arxiv.org/abs/2603.14156 | Staged reward, command and difficulty curricula. | Legged | TransCurriculum: 18% vs 27% transfer loss [snippet] | not checked | no |

CaT combined with actuator failure: none found (one query, 58 citing titles screened via the Semantic Scholar API). TOLEBI's "fallibility rewards" (Section 4) are the only failure-specific reward design found.

---

## 8. Answers

### (a) Head-to-head comparisons of families on the same multi-condition locomotion benchmark

No paper was found that compares all families on one actuator-failure locomotion benchmark: distillation, MoE, gradient surgery, curriculum, symmetry and adaptation. The pairwise comparisons that do exist:

1. **MS-PPO (2512.00727 v3), Go2 single-joint zero-torque faults.** One run covers symmetry and equivariance, augmentation, graph prior and transformer. Failures are sampled with p=0.3 (nominal 0.7); 5 seeds; return reported [read, lead-checked]:

   | Method | Hip | Thigh | Calf |
   |---|---|---|---|
   | PPO | 4.797±2.158 | 10.244±1.634 | 2.217±1.884 |
   | PPO-Aug | 7.913±2.150 | 11.869±1.741 | 2.907±2.428 |
   | MI-PPO (graph) | 5.93±2.82 | 10.80±2.09 | 2.29±1.98 |
   | BoT (transformer) | 0.74 | 1.83 | 1.05 |
   | **MS-PPO** | **9.418±1.606** | **12.719±1.456** | 4.023±3.045 |

   - Winner: MS-PPO, with 34.6% of PPO's parameters.
   - The calf gain over PPO-Aug is within one standard deviation.
   - MI-PPO-Aug collapsed in some seeds (4/5 eligible; 2.58±4.31 on hip) [read, agent].
2. **MoE-Loco (2503.08564), multi-terrain and multi-gait, MoE vs MLP vs RMA.** Mixed-task success: MoE 0.879, MLP 0.571, RMA 0.000. Winner: MoE [lead-checked].
3. **MoE fault paper (2606.25965), MoE vs monolithic PPO** on No Fail, LF, LH and LH+RH. MoE wins on faults; the two are "comparable" with no fault. Plots only, no numbers.
4. **ADAPT (2312.17606), distilled student vs single multi-condition RL policy vs MLP**, on 12 joint-degradation conditions. Single Policy and MLP "suffer a severe performance deterioration" above degradation 0.9; the student "closely matches the Teacher". Winner: distillation. Heat maps only [lead-checked].
5. **Robot Parkour Learning, distillation vs direct RL.** Distilled 86/80/100/73/100 vs 0/0/73/0/100. **Barkour:** a direct single policy failed the A-frame and broad jump; generalist 0.73 vs specialists 0.77.
6. **Hodge priors (2610.10934), graph/topology prior vs MLP** on Go1 degradation. With degraded training Hodge-F wins (22.40 vs 19.98). Zero-shot from healthy training the MLP wins. GCN is worse than MLP in both.
7. **LocoFormer, in-context adaptation vs conditioning vs GRU** on unseen morphologies: 0.96 vs 0.78 vs 0.37.
8. **ACDR, curriculum vs uniform DR** on Ant failures. Uniform DR is worse than no DR; hard-to-easy is best (figures only).
9. **Random Joint Masking, ablation stack.** Total RMSE 0.5787 → 0.3662 → 0.2529 → 0.1951. Normal-condition performance worsens: 0.1469 → 0.1699.
10. **Multi-task RL, outside locomotion.**
    - TOPPO on MT50: per-task normalisation plus PCGrad 90.9% vs vanilla 78.5%.
    - Kurin et al.: unitary scalarisation ≈ PCGrad on MT10/MT50.
    - GCR-PPO: -1.37% on Go2 rough terrain.

### (b) Specialist distillation or guidance combined with a weight-shared, symmetric or per-limb policy for failures

**None found** by any of the 4 agents that searched for it (families 1, 2, 5, 6). The closest work:
- **ADAPT** and **AcL**: distillation or teacher guidance into a single unstructured student (Transformer, encoder-decoder). The AcL page mentions symmetry only as future work [read, agent].
- **IIT MoE (2606.25965)**: a shared encoder plus per-fault heads, using bilateral symmetry only to merge fault classes. No distillation.
- **MS-PPO**: symmetric graph policy with faults, no teacher or distillation [lead-checked: "The page doesn't mention either"].
- **Hou et al. 2024**: three task policies with "symmetric reflection initialization". No distillation.
- **CAPABLE (2610.11971)**: a module shared across actuators for failure generalisation [snippet only, unverified].

### (c) Symmetry augmentation destabilising on-policy PPO, and proposed fixes

**Mittal et al. 2024**, https://arxiv.org/pdf/2403.04359 (full text via pdftotext, quoted by the agent):
- Sec. III-B: "πθk(Kg[at]|Lg[st]) can be arbitrarily small for not perfectly symmetric policies, leading to instabilities in the training, as shown in Fig. 2."
- Fig. 2 (CartPole): "The baseline method leads to training instabilities caused by low action probabilities. Meanwhile, our approach maintains stable convergence for all runs."
- On log-prob: "Eq. 6 keeps the action probability of the original samples. In contrast, we would need to compute the action probability for augmented samples for the other case." The ratio for a mirrored sample is π_θ(Kg[a]|Lg[s]) / π_θk(a|s), so the old log-prob is that of the original sample and is not recomputed.
- Sec. IV-D: "symmetry augmentation assumes that the rolled-out policy is sufficiently symmetric … when training commences from an arbitrary policy, there is no guarantee that it will converge to exhibit symmetric behaviors."
- Fig. 5: "Symmetry augmentation (aug.) struggles when initialized weights are high. Adding a small symmetry loss helps mitigate the issue but does not improve the performance."
- "the ratio is important when policies are initialized non-symmetrically."
- Fix proposed: the Eq. 6 denominator, small-weight initialisation, and optionally a small mirror loss.
- Actor vs critic: no separate critic-only augmentation statement. The value function is fitted on augmented samples.

**Abdolhosseini et al. 2019**, MIG PDF:
- On DUP: "the mirrored tuples are not strictly on-policy … could be problematic when used with methods such as PPO … the probability of sampling action Ma(at) from π(Ms(st)) could be low … However, our results show that this is not necessarily a critical issue in practice."
- "DUP is the least effective in enforcing symmetry, while LOSS is the most consistent."
- "enforcing symmetry constraints can in fact sometimes be harmful to learning efficiency."
- On Yu's mirror loss without curriculum: "no significant improvement over a vanilla-PPO baseline, and in one case (the humanoid) using the symmetric loss proved to be detrimental."
- No log-prob handling statement. The proposed fix is to prefer LOSS or PHASE.

**Su et al. 2024**, https://arxiv.org/pdf/2403.17320:
- "the augmented sample does not strictly come from the action distribution of the current policy creates an off-policy scenario. To minimize the effects of off-policy samples, we need to ensure that policy π is approximately symmetric … we initialize the policy network with zero mean μ = 0 and a small variance."
- Augmentation is applied per mini-batch, not stored in the rollout buffer.
- Both actor and critic are augmented: "Data augmentation in learning the critic biases the learned value function to be an approximately G-invariant function."
- PPOeqic "demonstrates more stable training performance than PPOaug." Door SR std: aug ±32.56 vs eqic ±23.16 vs PPO ±1.73.
- No log-prob statement. The proposed fix is hard-equivariant networks.

**rsl_rl `extensions/symmetry.py`** (lead-checked):
- "The remaining rollout tensors (old log probabilities, values, advantages, returns) are repeated to match."
- Code: `batch.old_actions_log_prob = batch.old_actions_log_prob.repeat(num_aug, 1)`.
- This implements Mittal's Eq. 6: the old log-prob of the original sample is reused for the mirrored sample. Values, advantages and returns are copied, so the critic is also trained on mirrored states.
- The code has no stability safeguard and no recomputation.

**Other sources:**
- **DrAC** (Raileanu et al. 2020, https://arxiv.org/abs/2006.12862):
  - "a naive application of data augmentation can lead to … unprincipled objective estimates and poor performance."
  - Both π(a|f(s))/π_old(a|f(s)) and π(a|f(s))/π_old(a|s) are "incorrect."
  - Not regularising "can lead to drastically worse performance than vanilla RL methods".
  - Fix: keep PPO on real samples only; use augmented samples only in policy and value regulariser losses. This is image augmentation, not symmetry.
- **ESP** (Yu et al., ECAI 2023, https://arxiv.org/abs/2307.16186; lead-checked title and venue):
  - The ratio π(Kg[a]|Lg[s])/π_old(a|s) "can result in an arbitrarily large ratio"; augmentation makes "the training severely unstable."
  - Fix: a symmetry consistency loss on policy and value instead of augmentation (multi-agent setting).
- **Hakoda et al.** (Frontiers preprint, https://www.cvl.iis.u-tokyo.ac.jp/data/uploads/papers/Frontiers_Symmetry_Hakoda.pdf):
  - Augmentation "suffer[s] from substantial performance drops on specific tasks".
  - Augmentation "do[es] not guarantee stable policy updates against asymmetric samples".
  - Fix: shared base policy for both sides plus a "coupled importance-sampling ratio based on the full symmetric policy".
- **Conflict among sources:** Mittal and rsl_rl use π_old(a|s) as the denominator. ESP and DrAC call that ratio unbounded or incorrect. No source compares the two choices head-to-head.

---

## 9. Spot-checks by the lead (source re-opened)

| Agent | Claim checked | Result |
|---|---|---|
| F1 | ADAPT: 12 per-joint teachers, offline BC student, "severe performance deterioration" quote, code repo | confirmed |
| F2 | Hou et al. 2402.08996: three task policies, ICRA 2024, SOLO8 | confirmed |
| F2/F3 | MoE-Loco 0.879 / 0.571 / 0.000; cosine 0.278 / -0.132 | confirmed. No venue or code on the page. |
| F4 | Random Joint Masking Table II RMSE values; "resolved the imbalanced performance issue" | confirmed. The arXiv HTML shows no venue, so ICRA 2024 is unverified. |
| F5 | MS-PPO Table I PPO / PPO-Aug / MS-PPO values, 0.7/0.3 sampling, no distillation | confirmed |
| F6 | LocoFormer 0.96 / 0.78 / 0.37; 2-3 s knee-lock adaptation; about 500x compute | confirmed. The HTML shows no venue, so CoRL 2025 is unverified. |
| F7 | IIT MoE 2606.25965: title, authors, "consistently outperform monolithic…", code repo | confirmed |
| Sym | rsl_rl repeats old_actions_log_prob, values, advantages and returns for augmented samples | confirmed verbatim |
| Sym | ESP is ECAI 2023, Xin Yu et al. | confirmed |

Not re-checked by the lead: the verbatim quotes from the Mittal, Su and Abdolhosseini PDFs (pdftotext by the agent, with some garbled lines flagged), and the Mittal and Su table numbers (from an HTML summary).

## 10. Queries run (all agents, condensed)

- **F1:** TGRL; Barkour distilled generalist; ADAPT quadruped 12 teachers; Robot Parkour Learning; ANYmal Parkour / Parkour in the Wild / Extreme Parkour; X-Loco / UniLegs; quadruped joint-failure distillation; PPO+BC auxiliary loss; PPO BC-regularisation quadruped.
- **F2:** MoE-Loco; MoE fault-tolerant IIT; CMoE; hypernetwork joint failure; PaCo; HyperZero; MELA; DreamFLEX; distillation vs MoE vs gradient surgery comparison; per-limb shared-weight failure distillation.
- **F3:** Multi-Critic Actor Learning; multi-critic PPO legged; PCGrad PPO multi-terrain; joint-failure plus multi-critic / gradient surgery / PopArt; gradient manipulation vs MoE vs unitary scalarisation on Meta-World; Martinez-Piazuelo multi-critic; PopArt for legged.
- **F4:** LP-ACRL; ACCEL; ACDR hard-to-easy; curriculum joint-failure quadruped; adversarial motor failure; curriculum vs DR vs adaptation benchmark; adversarial curriculum actuator failure.
- **F5:** Mittal; Su; symmetry fault-tolerant quadruped; decentralised leg policy motor failure GNN; Abdolhosseini; MS-HGNN; Beyond Topology; BoT; URMA; GenLoco; Ordoñez-Apraez; Amorpheus / MetaMorph / SMP; ManyQuadrupeds; per-leg MARL; teacher-student shared-weights failure; Isaac Lab symmetry.
- **F6:** LocoFormer; meta-RL motor failure quadruped; joint-locking adaptation module; Ha et al.; hexapod RL damage; meta vs DR vs MoE under failure; Bongard 2006; IT&E code; online fine-tuning after joint failure; residual policy fault compensation.
- **F7:** CaT; Kim et al.; Lee et al.; SoloParkour; N-P3O; CaT plus actuator failure; ROGER; alive-bonus standing; reward curriculum; CaT citing papers (Semantic Scholar API); P3O.
- **Sym:** Abdolhosseini PDF; "symmetry data augmentation PPO unstable mirrored samples importance ratio old policy log probability"; ASL symmetry-learning actor-critic. Not run: "data augmentation policy gradient off-policy correction" and "equivariant vs augmentation PPO legged".

## 11. Sources not accessible or not verified

- PDFs returned binary or unreadable via WebFetch: ADAPT, IIT MoE, 2111.10005, 2011.08728, 2203.01302 and 2512.00727. HTML or ar5iv versions were used instead.
- OpenReview was blocked, so the Mysore multi-critic numbers are secondary.
- Nature and Science full texts (IT&E, Bongard) were not read.
- Venues marked "unverified" in the tables were not confirmed on the paper page.
- Many code links come from snippets and were not opened.
- Seen only as snippets: CAPABLE 2610.11971; UMC 2502.03035; DreamFLEX body; ANYmal Parkour body; IFM 2311.02304; APEX 2505.10022 and 2511.09091; HACL; TransCurriculum; Kuzhamuratov 2107.03741; ASL 2309.02711.
- Not separately searched: hypernetworks for morphology; IPO/Lagrangian PPO for locomotion; Meta-World multi-head SAC.
