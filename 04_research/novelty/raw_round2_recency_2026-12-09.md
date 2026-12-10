# Round 2 literature sweep: recency, citation chains, Chinese-language sources, theses and workshops (2026-12-09)

Topic: learned locomotion policies (legged, wheel-legged or humanoid) under actuator or joint failure, damage, degradation or limb loss.

This file reports facts only. Papers already in the first pass are excluded (ReLimb, FT-WBC, MoE-FT, Adaptive Gait Timing, AcL, ARER-MetaRL, Saving the Limping, UMC, ADAPT, Multi-task active FTC, RJM, ACDR, TOLEBI, DreamFLEX, Joint-Health-Aware RL, Higher-Order Morphology Priors, SG-CPG, MS-PPO, SGMA, LocoFormer, Fault-Aware adversarial RL, modular metamachines, FT-Net, FT-CPG, ROLT, DEMOS, MASQ, GrBAL, FAMLE).

Method: six Sonnet sub-agents did the searching and page reading: arXiv sweeps A and B, citation chains sets 1 and 2, Chinese-language sources, and theses/workshops. The lead merged their results and spot-checked them (see section 3).

"Read" column: Full = full text (HTML or PDF); Partial = part of the full text; Abs = abstract; Title = title only. "n.s." = not stated on the pages read.

## 1. New papers: learned locomotion policy under failure, damage or degradation

| # | Title | Year | Venue | URL | Robot (wheel-legged?) | Failure type | Max simultaneous failed actuators; arbitrary or per-leg | Unseen failure combinations tested? | Body structure / symmetry in policy? | Specialists / teachers? | Success metric | Real / sim | Code | Read | Found via |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| N1 | Contrastive Forward Prediction Reinforcement Learning for Adaptive Fault-Tolerant Legged Robots (CeIRL) | 2025 | CoRL 2025 (PMLR v305, fu25b) | https://proceedings.mlr.press/v305/fu25b.html ; https://openreview.net/forum?id=P0uqo7CpL8 ; lab page https://gaoyue.sjtu.edu.cn/paperlist/CeIRL.html | Quadruped and hexapod (no) | Zero-torque joints and locked joints; leg/joint damage mask given as input | Hexapod: 2 thigh joints on hardware, 3 joints in sim. Arbitrary joint masks (random joint masking in training). Quadruped max n.s. | Zero-shot from zero-torque training to locked joints, plus "OOD joint damage" | Joint-damage mask input; no symmetry | n.s. (DreamWaq-style VAE; no teacher or specialist mentioned) | Velocity-tracking error, reported reduced 41.7% and 61.5% | Both (real hexapod; Isaac Gym and MuJoCo) | none on PMLR page; OpenReview supplement | Full (citation sub-agent 1, PMLR PDF) | Cites UMC, ADAPT, RJM, MTL |
| N2 | Damage-Aware Quadruped Locomotion: Zero-Shot Adaptation to Motor Failures via Pain-Inspired Reinforcement Learning | 2026 | CoRL 2026 poster | https://openreview.net/forum?id=JwpvRd730L | Quadruped (no) | Weakened motors and locked joints, sudden onset | n.s. | Zero-shot to sudden failures; combinations n.s. | Actuator-health signals from an "ontology-sense" module; symmetry n.s. | n.s.; uses a failure-probability curriculum and a pain-inspired reward | Velocity-tracking error vs an unnamed SOTA baseline | Isaac Gym and hardware | n.s. (supplement zip) | Abs (OpenReview API) | Theses/workshops sub-agent |
| N3 | HAFT: History-Aware Flow Policy for Torque-Degraded Quadrupedal Locomotion | 2026 (ICLR 2027 submission) | ICLR 2027 submission, under review | https://openreview.net/forum?id=0v4s00VQIr | Quadruped (no) | Degraded actuator effectiveness (torque); the rebuttal adds gradual, varying and intermittent degradation | n.s. ("varied degradation patterns and severities") | n.s. | n.s.; infers latent actuator effectiveness from history, then conditions a flow-matching policy | n.s. | n.s. | n.s. | https://anonymous.4open.science/r/HAFT--1B35 | Abs | Theses/workshops sub-agent |
| N4 | Rapid Embodiment Adaptation for Quadrupedal Locomotion | 2026 (v1 2 Aug) | arXiv preprint | https://arxiv.org/abs/2608.01506 ; https://embodiment-adaptation.github.io/ | Unitree Go2 (no) | Joint-range restriction up to "fully locked leg"; trunk-mass offset. Motor strength (50-150%) randomized in training only. | Real: the 3 joints of the front-right leg, per-leg. Sim max n.s. | Payload interpolation and mild extrapolation; joint-lock plus payload combinations n.s. | Per-joint tokens (LSTM, then a joint-level Transformer, URMA-based); no symmetry | Generalist PPO base with oracle embodiment info, frozen, plus a supervised adaptation module; no distillation | Sim: normalized score (no-adapt 0%, oracle 100%). Real: success rate, time to failure, distance, heading over 10 trials | Both (IsaacLab; Go2) | none found | Full HTML (sweep B); project page (theses sub-agent) | arXiv sweep B. The abstract says "fully locked leg"; the project page reportedly says limits were scaled to 0.3 (from the theses sub-agent, not checked by lead) |
| N5 | Towards Fault-tolerant Quadruped Locomotion with Reinforcement Learning | 2024 | IEEE CAI 2024, pp. 1438-1441 | https://doi.org/10.1109/cai59869.2024.00257 | Quadruped (no) | Joint failures during locomotion | n.s. | Abstract: "generalizes to unseen situations" | n.s. | Teacher-student | n.s. (stability) | Real (zero-shot, no fine-tuning) and sim | n.s. | Abs | Cites ACDR |
| N6 | Meta Reinforcement Learning of Locomotion Policy for Quadruped Robots With Motor Stuck | 2024 | IEEE T-ASE 22:5551-5565 | https://doi.org/10.1109/TASE.2024.3424328 | Quadruped (no) | Motor/joint stuck (locked) | n.s. | n.s. | n.s. | No; contextual meta-RL plus a reference action generator | Trajectory following | Sim and physical | n.s. | Abs | Cites ACDR, ADAPT, Saving, MTL. Not the same paper as ARER-MetaRL (PLoS One 2026, doi 10.1371/journal.pone.0361099). |
| N7 | Learning Fault-Tolerant Quadruped Locomotion with Unknown Motor Failure Using Reliability Reward | 2024 | ICIRA 2024 (Springer LNCS) | https://doi.org/10.1007/978-981-96-0783-9_10 | Quadruped (no) | Single unknown motor failure | 1 | n.s. | n.s. | Teacher-student (teacher has privileged failure info) | n.s. | Sim | n.s. | Abs | Cites ADAPT, RJM, MTL |
| N8 | Learning a unified fault-tolerant gait policy for quadruped robots under single-joint sudden free-swinging failures | 2026 | Artificial Life and Robotics | https://doi.org/10.1007/s10015-025-01110-5 | Quadruped (no) | Free-swinging joint (torque lost), random onset mid-walk | 1 (any of 12 joints, one model) | n.s. | Failure state as input; no symmetry stated | Single unified model | "High success rate" without falling | Sim | n.s. | Abs | Cites RJM, MTL, Saving |
| N9 | Learning Latent Prior for Rapid Adaptation of Legged Robots to Unexpected Amputation | 2025 | ACPR 2025 (Springer LNCS) | https://doi.org/10.1007/978-981-95-4398-4_6 | Modular legged robot, 6 legs down to 3 (no) | Leg amputation / configuration change | Up to 3 legs lost (6 to 3) | Previously learned strategies reused on new configurations | Latent space over joint-position trajectories | n.s. | Adaptation speed vs baselines | Sim and real | n.s. | Abs | Cites ACDR, Saving, RJM |
| N10 | Efficient and Progressive Multi-Task Reinforcement Learning for Fault-Tolerant Hexapod Locomotion (PMTRL-CPG) | 2025 | IEEE ICIA 2025 | https://doi.org/10.1109/ICIA64617.2025.11277920 | Hexapod (no) | Single-leg failure on uneven terrain | 1 leg, arbitrary | n.s. | CPG plus a multi-task shared-feature network | Multi-task shared extractor; no teacher | 95-100% success over obstacles up to 10 cm | Sim and real | video only | Abs | Cites ACDR, MTL |
| N11 | Active Self-Diagnosis and Diagnosis-Gated Heterogeneous Recovery for Quadruped Locomotion under Actuator Faults | 2026 | SSRN preprint | https://doi.org/10.2139/ssrn.7345456 | Quadruped (no) | Actuator faults | n.s. | n.s. | n.s. | Title suggests several recovery modules; not confirmed | n.s. | n.s. | n.s. | Title (SSRN blocked) | Cites ACDR, ADAPT, RJM, MTL |
| N12 | A Residual Meta-RL Method for Training Fault-Tolerant Policies for Quadruped Robots | 2023 | IEEE ICUS 2023 | https://doi.org/10.1109/ICUS58632.2023.10318421 | Quadruped (no) | Motor locking | n.s. | n.s. | n.s. | Trajectory generator plus meta-RL residual | Trajectory following | Sim | n.s. | Abs | Cites Saving, MTL |
| N13 | Fault-tolerant control of a mole cricket-inspired quadruped robot with functional arms under single-leg loss | 2026 | Advanced Bionics | https://doi.org/10.1016/j.abs.2026.02.001 | Sprawled quadruped with 2 arms (no) | Single-leg loss (fore or hind) | 1 leg | n.s. | Morphology (arms used for compensation); CPG plus DDPG | No | Yaw fluctuation; >85% of normal walking performance | Sim and real | n.s. | Abs | Cites DreamFLEX |
| N14 | Extreme dynamic symmetry enables omnidirectional and multifunctional robots (Argus) | 2026 | Science Robotics 11, eaec1725; arXiv 2605.29254 | https://arxiv.org/abs/2605.29254 | Spherical robot with 20 radial linear-actuator legs (no) | Whole legs disabled; each disabled with probability 10% in training | Sim: 2 and 4 legs; real: 1-3 legs; random legs | n.s. | Symmetry is a hardware property; policy is plain PPO | None for the failure part | Sim retained velocity 95% (2 legs) and 85% (4 legs) | Both | project page only | Partial (~100k of 158k chars) | arXiv sweep A |
| N15 | Bio-Inspired Plastic Neural Networks for Zero-Shot OOD Generalization in Complex Animal-Inspired Robots | 2025 | arXiv preprint | https://arxiv.org/abs/2503.12406 | 16-DoF gecko-like and 18-DoF beetle-like legged robots (no) | Legs locked at default pose | 2 legs (8 joints); 3 cases tested | All 3 damage cases unseen (trained without damage) | None (Hebbian network) | None (evolution strategies) | Speed about 4-5 vs 12 cm/s intact | Sim/real n.s. | n.s. | Full | arXiv sweep A |
| N16 | Persistent Profile-Guided Reset-Free Recovery Improves Final Gait Selection after Irreversible Leg Damage | 2026 (Oct) | arXiv preprint | https://arxiv.org/abs/2610.20838 | Hexapod, 2 DoF per leg (no) | Amputation, distal fracture, joint lock | 1 leg (2 actuators), per-leg | Held-out legs 3-5, friction and onset; multi-leg n.s. | Damage-centered encoding (damaged leg mapped to a canonical index, mirrored phase) | Not RL: a pool of 24 gaits with GP predictors (IT&E-like) | Recovery quality score; failure rate | Sim (MuJoCo, 108 tasks) | n.s. | Full HTML | arXiv sweep B. Not a learned policy; recorded as gait selection. |

## 2. Borderline items: degradation-only, generic benchmarks, planning, or non-learned

| Title | Year | URL | Why borderline | Read |
|---|---|---|---|---|
| Stability-Aligned Residual Adaptation for Rapid Recovery from Dynamics Shifts | 2026 | https://arxiv.org/abs/2603.07775 | Uniform actuator-strength shift (0.76x) on Go1, Cassie and H1 in sim; frozen SAC plus online residual; recovery time reduced up to 87% (Go1) | Partial |
| Cerebellar-Inspired Residual Control for Fault Recovery | 2026 | https://arxiv.org/abs/2602.07227 | MuJoCo HalfCheetah, Ant and Humanoid; gain, bias and mass faults at evaluation only | Partial |
| What Must a Model Tell a Planner? Outcome Interfaces for Risk-Aware Planning After Robot Damage | 2026 | https://arxiv.org/abs/2611.27939 | Planning interface; Go2 and H1 in sim; weakened motors | Abs |
| PACE: Policy Augmentation and Compensation With Explicit Disturbance Estimation | 2026 (Nov) | https://arxiv.org/abs/2611.27061 | Actuator wear is one of several lumped disturbances; real tests were payload and terrain only | Abs |
| Adversarial Fine-tuning in Offline-to-Online RL for Robust Robot Control | 2025 | https://arxiv.org/abs/2510.13358 | Generic action perturbations | Abs |
| Robustness Evaluation of Offline RL Against Action Perturbations | 2024/2025 | https://arxiv.org/abs/2412.18781 | Gym benchmarks; multiplicative torque perturbation | Full |
| Fault Joint Detection and Adaptive FTC of Legged Robots Under Joint Partial Failures (Liu et al.) | 2025 | https://doi.org/10.1109/LRA.2025.3598620 ; https://researchr.org/publication/LiuWLZD25 | RA-L 10(10):10234-10241. Per citation sub-agent 1, the detector is learned and the controller is MPC/WBC. | Abs (sub-agent); lead saw the bibliographic record only |
| Learning-Based Fault Identification and FTC for Quadruped Robots With Small Samples | 2025 | https://doi.org/10.1109/TIE.2025.3618921 | Fault identification; no learned locomotion policy stated | Abs |
| Residual-gated generative joint-bias identification (Sci. Reports) | 2026 | https://doi.org/10.1038/s41598-026-74779-8 | Joint-bias identification | Title |
| Incremental Evolution of Fault-Tolerant Gaits in Octopod Robots | 2025/26 | https://doi.org/10.1007/978-3-032-15635-8_22 | Genetic algorithm in sim; up to 2 disabled legs | Title / meta |
| Functional arm compensation, hexapod with ipsilateral two-leg failure (Robotica) | 2026 | https://doi.org/10.1017/s0263574726103488 | Optimization, not learned | Abs |
| Carleton thesis, "Damage Identification and Mitigation in Multi-Legged Robotic Systems" (Farghdani) | 2025 | https://doi.org/10.22215/etd/2025-16796 | Hexapod; GA identification plus DE gait optimization; 7 damage scenarios on hardware; not RL | Abs (via OpenAlex) |
| 装备制造技术 2025(03): TD3 fault-tolerant gait for quadruped joint failure ("Spiderbot") | 2025 | https://gxjx.cbpt.cnki.net/WKI/WebPublication/wkTextContent.aspx?colType=4&yt=2025&st=03 | Unverified lead from a search snippet; the page hit a captcha | Not read |

Excluded as out of scope (manipulation or arm): 2409.14435, 2602.02895, 2610.11971, 2609.17404, 2609.36182, and Health-Conditioned VLA (ICRA 2026 workshop, OpenReview k63Vehh2LR).

## 3. What was checked, per category

### (1) arXiv recency sweep (sub-agents A and B)
- Search URL pattern: `https://arxiv.org/search/?query=<terms>&searchtype=all&order=-announced_date_first&size=50`.
- Queries, with result counts where reported:
  - fault tolerant locomotion (13)
  - actuator failure legged (13)
  - joint failure quadruped (9)
  - motor failure humanoid (10)
  - damage locomotion policy (12)
  - limb loss robot
  - actuator degradation reinforcement learning (33)
  - wheel-legged fault
  - malfunction legged
  - joint damage legged robot
  - motor fault quadruped reinforcement learning (0)
  - extra queries: fault tolerant locomotion reinforcement learning; locked joint legged; humanoid joint failure
- Every query fit on one page (≤50 results), so no further pages were needed.
- The theses sub-agent also queried the export.arxiv.org API with broader OR queries. One returned 269 results, but only the first ~100 KB was read.
- Sept-Dec 2026 new items: 2610.20838 (N16), 2611.27939 and 2611.27061 (borderline). Other Sept-Dec hits were either already on the known list (2612.08960, 2610.41348, 2610.10934, 2609.25687) or irrelevant.
- Limitation: arXiv search ANDs all terms, so papers phrased differently can be missed.

### (2) Citation chains (sub-agents 1 and 2)
- Semantic Scholar `/citations` and OpenAlex `filter=cites:` were queried for each seed.

| Seed | Semantic Scholar | OpenAlex |
|---|---|---|
| ReLimb | 0 | 0 |
| UMC | 4 | 5 |
| ADAPT | 11 | 15 |
| Saving the Limping | 14 | 19 |
| RJM | 12 | 22 |
| MTL | 19 | 28 |
| DreamFLEX | 13 | 13 |
| AcL | 9 | 10 |
| MS-PPO | 5 | 7 |
| Higher-Order Morphology Priors | 0 | 0 |
| Joint-Health-Aware RL | 0 | 0 |
| ACDR (extra seed) | 17 | 22 |
| SGMA (extra seed) | 6 | 6 |

- ReLimb (Dec 2026) and the two Oct-2026 seeds are too new to have indexed citations. Their forward chains are therefore still open.
- Google Scholar "cited by" was not used.
- This category produced N1 and N5-N13.

### (3) Chinese-language sources
- 百度学术: HTTP 403.
- 万方: page shell only, no results.
- CNKI (kns.cnki.net): TLS error. cnki.net redirected to oversea.cnki.net, which stayed on "Loading".
- baidu.com: captcha.
- Eleven WebSearch queries in Chinese, including 四足机器人 容错 强化学习, 足式机器人 关节故障, 轮足机器人 故障 容错, 电机失效 运动控制 强化学习, 腿足机器人 损伤 自适应, 人形机器人 关节失效 and 四足机器人 断腿.
- Result: no Chinese-language learned-policy paper could be verified. There is one unverified lead (the 装备制造技术 2025 TD3 item, captcha-blocked).
- The other Chinese results were non-learning work (for example the SJTU 2016 hexapod fault-tolerance PhD thesis), fall recovery, general reviews, or Chinese summaries of known papers (ReLimb on arxivdaily, and alphaxiv translations of AcL, Saving the Limping and FT-WBC).
- A real search of CNKI and Wanfang still needs institutional browser access.

### (4) Theses and workshops
- OpenReview: about 14 term searches through the api2 notes/search endpoint. The web search page and forum pages are blocked by JavaScript or browser verification.
- OpenAlex `type:dissertation` for 2025-2026: 3 queries.
- ETH Research Collection, EPFL Infoscience and TU Delft: shells only, not searchable.
- CMU KiltHub, KAIST, Tsinghua and ZJU repositories: not checked individually.
- No 2025-2026 workshop paper or thesis on learned fault-tolerant locomotion was found.
- Conference items found by this route: N1 (CoRL 2025), N2 (CoRL 2026) and N3 (ICLR 2027 submission).
- Thesis found: Carleton 2025, which is not learning-based.
- Related theses that are not about failure: Oslo 2026 MoE hexapod (not the MoE-FT paper), Bordeaux 2025 humanoid fall resilience, TU Dortmund 2026 NAO fault diagnosis.

## 4. Spot-checks by the lead (pages opened)
- Sweep A, N14 Argus: arxiv.org/abs/2605.29254. Science Robotics ref and date confirmed. The abstract states "resilience to partial actuator failures"; the leg counts come from the sub-agent's HTML reading, not checked by the lead.
- Sweep B, N4: arxiv.org/abs/2608.01506. Title, dates (2 Aug and 5 Aug 2026), "fully locked leg and a 5 kg payload" and Go2 all confirmed.
- Chinese sub-agent leads:
  - CeIRL lab page: confirmed (quadruped and hexapod; zero-torque on two thigh joints).
  - 2409.14435: confirmed to be a Franka arm, so excluded.
  - Liu et al. RA-L 2025: bibliographic record confirmed (WebSearch). The abstract was not seen by the lead.
- Citation set 2, N5 (CAI 2024) and N6 (T-ASE 2024): OpenAlex records and abstracts confirmed (teacher-student and zero-shot real; contextual meta-RL with RAG, sim and physical).
- Citation set 1, N1: PMLR page confirmed (CoRL 2025, authors Fu, Zhang, Yang, Yan, Cao and Gao; zero-shot to locked joints; hexapod).
- Theses sub-agent, N2 and N3: OpenReview API records confirmed (CoRL 2026 poster; ICLR 2027 submission; abstract content as stated).
- Not spot-checked by the lead: N7-N13 details, which are from sub-agent abstract reads only.

## 5. Could not access
- SSRN (N11 abstract)
- Springer and IEEE full texts (N5-N13 are abstract-only)
- OpenReview forum pages
- CNKI, 百度学术, 万方 and the cbpt.cnki captcha page
- ETH, EPFL, TU Delft and Carleton repositories
- Google Scholar
- The remaining ~58k characters of the Argus HTML
- Semantic Scholar rate limits caused retries but no data loss
