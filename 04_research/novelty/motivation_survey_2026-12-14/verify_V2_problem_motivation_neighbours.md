# Verification V2: papers closest in problem or motivation (set B, 16 items)

Verifier: independent re-read, 2026-12-14. Facts only. No novelty judgement, no advice.
Cards checked: raw_S1 .. raw_S5 and the summary lines in 00_main.CN.md section 3.

## 0. How the check was done and what was not possible

- Identifier fields: arXiv abstract page of each paper (title, authors, dates, Comments, Journal-ref fields) fetched with curl. DOIs of COMPOSER, Allard 2022, Abdolhosseini 2019, Cully 2015 and ARER-MetaRL checked against the Crossref record.
- Full text: arXiv PDF of the stated version downloaded with curl and converted with pdftotext (not the arXiv HTML). ARER-MetaRL: PLOS ONE JATS XML full text (journals.plos.org, manuscript file) converted to text. Abdolhosseini: authors' UBC PDF. Zhao: both v4 (2025-07-31) and v1 (2023-09-26) PDFs.
- Reading depth. Read in full or nearly in full (abstract to conclusion, plus tables): SGMA, ReLimb, MoE-FT, CAPABLE, Higher-Order Priors, Zhao v4, COMPOSER, MS-PPO, Joint-Health-Aware, Abdolhosseini. Read abstract, introduction, setup, experiments, limitation/conclusion, plus keyword searches over the rest: UMC (250k characters, mostly appendix), DEFT, FT-WBC, Li et al. (240k characters), ARER-MetaRL.
- pdftotext garbles some mathematical symbols and two-column abstracts; verbatim matches below were made on the extracted text. Where a card quote contained an ellipsis I checked both halves.
- Not opened: OpenReview items, any code repository other than the README of the MoE-FT repository, supplementary videos. Statements about "code" in cards were not checked except MoE-FT.
- Keyword search (g) was run on the extracted text including the reference lists; counts therefore include reference titles.

## 1. Card errors found (summary)

| # | Card / location | Problem | Real wording or fact |
|---|---|---|---|
| E1 | raw_S1 card 1.5 (COMPOSER), heading | Author list wrong: "Ji, ..." | Authors are Yuyou Zhang, Yaru Niu, Xingyu Liu, Ding Zhao (arXiv page, Crossref). ICRA 2024 and the DOI 10.1109/ICRA57147.2024.10611040 are correct. The card also says "arXiv HTML v2"; the arXiv page lists only v1 (2 Oct 2023). |
| E2 | raw_S2 B7 (UMC), identifier line | "the keywords line says ICML" | NOT FOUND. The PDF has no venue string and no keywords line; the arXiv page has no Comments or Journal-ref. The only "ICML" in the text is a reference title. |
| E3 | raw_S2 B7 (UMC), method line | "Weights are shared across joints only inside the attention encoder" | Not stated in the paper. The text says the tokenizer projection is "a set of linear layers, each of which maps an element in O into a higher-dimensional embedding space" and the detokenizer is "a set of linear layers, each corresponding to a specific joint". The paper never says whether tokenizer weights are shared across joints (the only "shar" hit in the whole PDF is "The critic model in UMC shares the same architecture as the actor model", unrelated to joints). The S3 card (2.6) states the same point correctly as unverified. |
| E4 | raw_S3 card 2.9 (ReLimb), faults line | "3 条腿以上未评测" (more than 2 legs not evaluated) | Contradicted. Table I "stepping set" = "all four legs at truncation level 1, 2, or 3, both directions, damaged while moving, and level 3 from reset"; the "hard set" includes "backing up on four thigh stumps"; hardware has "four without two or four wheels". The 448-condition headline covers only 1- and 2-leg classes, but four-leg damage is evaluated elsewhere in the paper. |
| E5 | raw_S3 card 2.12 (FT-WBC), faults line | "训练用力矩弱化；零样本测锁死；单执行器" | Partly wrong. Appendix C: "During training, a faulty episode impairs all three joints of one leg (FL, FR, RL, or RR) with probability 0.95". Evaluation injects one joint at a time (weakening k = 0.1 or 0.0) and locked joints zero-shot; the paper's own limitation says "it currently targets single-actuator failures". Training is leg-level (3 joints), evaluation is single-joint. |
| E6 | raw_S3 card 2.12 (FT-WBC), identifier line | "CoRL 2026（作者自述）" | NOT confirmed: no venue in the PDF text or on the arXiv page (no Comments). |
| E7 | raw_S4 card 2.2 (Zhao), domain line | "移动机械臂；MA-MuJoCo 等基准" | The experiments are simple-spread, pursuit (benchmarks) and the Husky + Panda robot. Multi-agent MuJoCo appears only in Related Work (v4 and v1), not as an experiment. |
| E8 | 00_main section 3 line 66 and raw_S4 summary | Zhao described as "全局观测下关节级多智能体等价于单智能体" | Zhao's agents are the mobile base and the manipulator (two agents), not joints. Proposition 1 assumes full observation, factorized policy, shared reward, and per-agent policies pi^i_theta^i (each with its own parameters); parameter sharing across agents is not part of the proposition and the paper contains no parameter-sharing experiment. |
| E9 | raw_S1 card 1.12 (Zhao) | Quotes about "a single MLP with separate output heads", "two separate MLPs", "equivalent returns during training", "diverges in all experiments ... unable to disassociate" are given as if from the current paper | They exist only in v1 (2023). v4 (2025) rewrites the passage: "MARL (global) diverges in all three trials, whereas SARL maintains relatively better stability. We hypothesize that this divergence arises because MARL (global) involves two policy networks operating over full state dimensions, likely requiring more training data to achieve comparable robustness." This contradicts v1's "single MLP" for global MARL. The card reads v1 for these and v4 for the abstract without flagging the conflict. |
| E10 | 00_main section 3 line 68 ("MS-PPO v3（把四条腿当作可互换、不做取反会变差）") | Attribution | The paper says the baseline MI-PPO "treats the four legs as interchangeable under unsigned S4 permutations, overlooking their distinct spatial roles and the coordinate sign changes required by physical reflection". MS-PPO itself uses C2 (sagittal reflection) with signed permutations. The "worse" result is MI-PPO vs MS-PPO. |
| E11 | raw_S3 summary row for Joint-Health-Aware ("枚举评测全部退化组合") | Overstated for Go2 | Only Walker (d = 0..3) and Panda (d = 1..4) are exhaustively enumerated. Go2 and Cassie use "a fixed sampling grid: 48 one-joint degradation conditions and 256 conditions for each d = 2, ..., 8". (Card 2.17 states this correctly.) |
| E12 | raw_S3 card 2.8 (MoE-FT), platform line | "代码里还有 PD 置零注入等" | Not verified (code not opened). What I did read: the repository README lists as features "Mixture-of-Experts", "Morphological Symmetries" (linked to arXiv 2403.17320), "Rapid Motor Adaptation", "Concurrent State Estimator". The paper itself says nothing about symmetry in training. |
| E13 | raw_S3 card 2.8 (MoE-FT), faults line | Four conditions listed as "No Fail / LF Fail / LH Fail / LH+RH Fail" | Matches the text list, but the paper's Fig. 3 caption reads "No Fail, LF Fail, RH Fail, and LH+RH Fail". The paper is internally inconsistent (LH vs RH); the card did not flag it. |
| E14 | raw_S5 line ~201 table row CAPABLE ("只读摘要（S2）") | Stale | raw_S4 3.2 read full text; consistent with my reading. Not an error in facts, only in reading-level label. |

No error found in: SGMA, CAPABLE (quotes and numbers), Higher-Order Priors, MS-PPO quotes and Table I numbers, DEFT, Li et al., Abdolhosseini, Cully/Allard quotes, ARER-MetaRL (the card's "未逐字复核" quotes all verified).

Verified-correct items in the summary lines of 00_main section 3 worth stating: SGMA single joint and augmentation; CAPABLE single-joint lock; Higher-Order 22 of 66 pairs held out; COMPOSER at most 2 corrupted agents, test-time only; FT-WBC limitation sentence; Allard "intractable exponential growth of the number of required solutions" (but see section 15: it refers to skills/behaviours, not fault cases).

---

## 2. SGMA, arXiv 2502.01521

(a) Identifier. "Symmetry-Guided Memory Augmentation for Efficient Locomotion Learning". Kaixi Bao, Chenhao Li, Yarden As, Andreas Krause, Marco Hutter (ETH Zurich). v1 3 Feb 2025, v4 24 Mar 2026 (the text read is v4). cs.LG. Venue: none on arXiv page, none in PDF. Confirmed.

(b) Card quotes (S2 C6, S3 2.x, S4): FOUND, all of them.
- "prevailing approaches still rely on exposing the agent to a wide range of explicitly randomized task variations--such as altered payloads, terrain properties, or joint failures--so that it can learn robust behaviors [8]. This strategy is inherently sample-inefficient: the agent wastes interactions collecting data for variations whose outcomes could have been obtained by exploiting the inherent symmetries ..." FOUND, Sec. I.
- "a quadruped robot with a failed left-front knee joint has a symmetric counterpart where the right-front knee fails, and the corresponding locomotion strategy can be obtained by reflecting the trajectory across the sagittal plane [9]" FOUND, Sec. III-B.
- "SGMA demonstrates markedly faster convergence ... accelerates learning by eliminating redundant interactions that randomization would otherwise expend on equivalent task variations." FOUND, Sec. V-B.
- "applying augmentation leads to a performance drop on direct tasks, with SGA-MLP performing worse than NoAug-MLP" FOUND, Sec. V-B.
- Table I "Failure of a left front leg joint (HAA, HFE, or KFE)" / "Failures in other leg joints" FOUND.

(c) Own extraction.
- Abstract: "Training reinforcement learning (RL) policies for legged locomotion often requires extensive environment interactions, which are costly and time-consuming." / "improves training efficiency by combining structured experience augmentation with memory-based context inference." / "leverages robot and task symmetries to generate additional, physically consistent training experiences without requiring extra interactions." / "Across diverse locomotion tasks involving joint failures and payload variations, our method achieves efficient policy training while maintaining robust performance, demonstrating a practical route toward data-efficient RL for legged robots."
- Intro: "achieving such performance typically requires millions of interactions with the environment [6], [7]." / "By not leveraging these inductive biases, much of the learning effort is spent on redundant experiences that could instead be simulated without additional environment interaction [9]." / "To address this challenge, we introduce ..." Contribution list: "We demonstrate that SGMA improves training efficiency by avoiding redundant interactions while preserving adaptability in partially observable settings."
- Sec. IV-A: "We exploit the symmetric structure of tasks (Sec. III-B) to improve sample efficiency by dividing each family of tasks into a set of direct tasks and their corresponding augmented tasks. During training, the agent interacts only with the direct tasks, while experiences for the augmented tasks are generated in parallel by applying symmetry transformations to the collected trajectories." / "quadruped robots are approximately symmetric under left-right and front-hind reflections as well as a 180 degree rotation (K4 subgroup), while humanoid robots typically exhibit left-right reflection symmetry (C2 subgroup)".
- Coverage / number of cases: Sec. VII: "This directly addresses the high interaction costs and sample inefficiency of traditional randomization-based methods, which rely on collecting costly data for every possible scenario." No count of fault cases anywhere in the text.
- Sec. V-D: hardware "RH HAA joint failure that was never explicitly encountered during training but was simulated solely through symmetry-guided augmentation"; "enabling robust adaptation even under previously unseen joint failures".
- Sec. V-B (latent space): "the embeddings reveal an emergent symmetry across different legs."
- Sec. VI limitation: "The main limitation of our work lies in the reliance on prior knowledge of the task structure ..."

(d) Fault facts.
- Fault type: "joint failure"; the mechanism (zero torque, lock, etc.) is not described in the text.
- Simultaneous: one failed joint per task (Table I lists single joints). Not more than one anywhere in the text.
- Training: ANYmal D three direct tasks (LF HAA, HFE, KFE); G1 three left-hip joints (pitch, roll, yaw). Augmented tasks: other leg joints (ANYmal; Fig. 7 groups LF vs "RF, LH, RH"), right hip joints (G1). The text gives no number for augmented tasks; with the K4 group the implied count for ANYmal is 3 direct + 9 augmented = 12 (my inference, not stated).
- Held-out combinations: none (single joints). The "unseen" failure on hardware is RH HAA, produced by augmentation in training, so it is seen by the augmented policy.
- Mid-motion: not stated. Sec. III-A: the latent context "remain[s] fixed throughout each episode".
- Told which joint failed: no. A recurrent network infers context from history ("RNN acts as an implicit task encoder").
- Seeds: "Each approach is trained over five random seeds."

(e) Method. Whole-body policy (MLP or RNN), PPO; symmetry used as data augmentation of trajectories and of RNN hidden states. No per-limb or per-joint shared module.

(f) Comparison. Rand-Memory/Rand-MLP (all variants, direct and augmented, exposed during training) and NoAug-Memory/NoAug-MLP (direct only), five seeds. Result in curves (Fig. 4, 0..4000/5000 iterations): SGMA reaches stable performance earlier than Rand-Memory; "SGMA achieves performance comparable to Rand-Memory on both direct and augmented tasks". No table of numbers; no equal-budget scalar given in text.

(g) Keywords (counts in text incl. refs): combinat 1 (the word "combination" in "this combination enables"), exponential 0, explosion 0, enumerat 0, sample-efficien 3, data-efficien 4, symmetr 50, mirror 1, shar 0, transfer 3 (sim-to-real), unseen 2. Hit sentences: "every possible scenario" (Sec. VII, above).

(h) Corrections: none.

---

## 3. ReLimb, arXiv 2612.08960

(a) Identifier. "ReLimb: Recovering Locomotion After Limb Loss with One Policy on a Wheel-Legged Robot". Zong Chen, Fei Pan, Xuebin Li, Xiang Zou, Yifei Jiang, Zhifei Teng, Bo Feng, Min Li, Zhouping Yin, Yiqun Li (HUST; HIT). Submitted 5 Dec 2026, v1 only. cs.RO. Comments: "7 pages, 5 figures. Preliminary version; the complete paper will follow in a later revision". No venue. Confirmed.

(b) Card quotes: FOUND, all of them.
- "The symmetry hypothesis. A robot that has lost a left leg is no longer mirror-symmetric, but every left-leg loss has a right-side twin. ReLimb makes the policy exactly left-right equivariant by averaging it with its mirror image and trains single-leg damage on the left side alone." FOUND, Sec. I.
- "In both, every faulted leg appears in training, directly or through augmented data; ReLimb never trains the right-side twin of a single-leg damage." FOUND, Sec. II (about MS-PPO [22] and SGMA [2]).
- "Losing a wheel, a calf, or a whole leg shifts the body's mass and inertia and changes its ground contacts completely. ... Motor feedback misleads as well." FOUND, Sec. I.
- "training one side succeeds as often as mirror augmentation or training both sides" FOUND, Sec. I.
- "Every permanent single-leg damage class is trained on the left side only (FL or RL), and no mirror class is trained." FOUND, Sec. IV.
- "Mirror classes, never trained, succeed as often as their trained twins, on asymmetric bodies as well; without symmetry handling the held-out side falls 20.0 points behind." FOUND, Sec. V heading.
- "448 simulated conditions covering 56 one- and two-leg damage classes and their mirrors" FOUND, abstract.
- Card "no statement about combination count or training cost as motivation": confirmed by keyword search (section g).

(c) Own extraction (motivation/challenge, quoted).
- Abstract: "When a wheel-legged robot loses a wheel, a calf, or an entire leg, its dynamics, ground contacts, and motor feedback change abruptly. We test the hypothesis that when the motor bus flags the motors that have gone silent, recovery needs no long-context adaptation: a single policy observing only the last 0.1 s of proprioception keeps the robot moving on command through such damage ..." / "we enforce exact left-right equivariance by averaging the policy output with its reflection under mirrored inputs, which transfers single-leg recovery trained only on the left directly to the unseen right side."
- Sec. I: "Learned controllers keep legged robots moving after a joint locks or a motor fails [5, 10], and symmetry-based fault-tolerant policies handle joint faults [2, 22], but none of these faults changes the body itself."
- Sec. I (symmetry hypothesis, continued): "We hypothesize that the match survives real asymmetry, where hard equivariance has been argued to be fragile [12, 18]: ... A class-averaged gap above 1 point, or an alternative that succeeds more often by more than 2 points, would refute this (Sec. V)."
- Number of fault cases / coverage / enumeration: no sentence. The only counts are test counts (56 classes, 448 conditions, "Each combination of damage class, command direction, and damage onset is a test condition, evaluated over 192 episodes").
- Sample efficiency / training cost: no sentence. Training facts only: "23,000 updates"; controlled arms "for 8000 updates, three seeds per arm".
- Symmetry/mirroring/transfer: Sec. V title "ONE SIDE TRAINED, BOTH SIDES COVERED"; Sec. V: "Eq. (2) guarantees an untrained mirror class the expected success of its trained twin only on an exactly mirror-symmetric body"; Conclusion item (ii) lists planned symmetry tests ("locates where hard equivariance breaks").
- Sharing across legs: only "mirrored joint pairs share the standard deviation". No per-leg shared network.

(d) Fault facts.
- Types: truncation level 1 = wheel; 2 = steering module and wheel; 3 = calf as well (thigh stump); 4 = whole leg; plus per-motor "limp" (no torque, encoder still reports) and "unpowered" (no torque, no packets).
- Simultaneous: one motor up to whole legs. Four motors of a leg chained on one cable. Two-leg classes: up to 8 motors. Four-leg cases exist (stepping set, hard set): all four legs at level 1, 2 or 3 = up to 12 motors; hardware "four wheels". So the paper does not use "1 to 4 motors" as a unit.
- Total cases: 56 trained classes with distinct mirror (18 single-leg, 38 two-leg) x mirrors x two command directions x two onsets = 448 test conditions. Training additionally "mix[es] intact bodies, damage at reset or while moving, truncations on several legs, and sensor outages". Hard set: 960 episodes; stepping set 1536 episodes (Table I). No total count of possible combinations is given.
- Held-out: all right-side twins of single-leg damage (never trained). Numbers: "97.3% for the deployed policy, 97.2% on the trained side and 97.3% on the held-out side; the five training seeds average 95.8 +/- 1.4%". Six altered bodies: gap within 0.3 points.
- Mid-motion: yes. "damage strikes at reset (0 s) or while moving (5 s)"; hardware: eight mid-drive cable pulls.
- Told which actuator failed: yes, partly. "sixteen online flags" in the observation; flag goes offline 0.2 s after loss; a limp motor's flag stays online. The policy also has two linear heads estimating truncation level and torque loss (supervised in simulation).

(e) Method. One whole-body MLP (history of five frames, 0.1 s) trained with PPO from random initialisation; output = (1/2)[g(o) + R_a g(R_o o)] (frame averaging over the left-right group). Privileged teacher shares control in hard cases. "The rear legs are translated copies of the front legs, so left-right reflection is the body's only symmetry." No per-leg modules.

(f) Comparison. Three controlled arms, all single whole-body networks, "same damage and reward, without guidance, for 8000 updates, three seeds per arm": mirror averaging 72.9% on each side (gap 0.0), no symmetry handling gap +20.0 points, mirror augmentation gap +1.7 points, "highest success of the three arms (72.9% on each side, against at most 69.6%)". With guidance and 23,000 updates, a network "trained and guided on both sides ... comes within 0.4 points of ReLimb's mean J on each of two seeds". No comparison with a per-leg shared network.

(g) Keywords: combinat 1 (test-condition definition), exponential 0, explosion 0, enumerat 0, sample-efficien 0, symmetr 35, mirror 28, shar 7 (mirrored joint pairs share sigma; "remaining joints must share its load"), transfer 1 (abstract), unseen 1 (abstract), held-out 10.

(h) Corrections: E4 above. Also note ReLimb is a "preliminary version" and promises later revisions; all numbers are v1.

---

## 4. MoE-FT, arXiv 2606.25965

(a) Identifier. "Mixture-of-Experts RL for Fault-Tolerant Legged Locomotion". Giulio Turrisi, Ozan Pali, Luca Oneto, Claudio Semini (IIT; Univ. Genova). v1 24 Jun 2026, v2 30 Jun 2026 (text read is v2). cs.RO. No venue, no Comments. Confirmed. Code URL in abstract: github.com/iit-DLSLab/fault-locomotion-isaaclab (exists; README opened).

(b) Card quotes: FOUND.
- Abstract "monolithic policies can struggle to efficiently represent the diverse control strategies required to compensate for different fault conditions" FOUND.
- Sec. II-A "A conventional policy must encode all these behaviors within a single set of parameters. As the number of fault conditions increases, this can lead to representational interference and reduced learning efficiency." FOUND verbatim (the card's ellipsis only elides "this can lead to").
- Sec. I "As task complexity increases, these competing objectives may require the policy to represent heterogeneous behaviors associated with distinct failure conditions, potentially reducing control performances." FOUND.
- Sec. III symmetry paragraph (card 2.8): FOUND verbatim, including "providing a representative subset of the full fault space while significantly reducing the experimental burden."
- Sec. IV limitation (card 2.8): FOUND verbatim: "Since the expert networks do not share all parameters, the resulting policy-gradient estimates are noisier than those of a monolithic baseline. ... the sample efficiency of the proposed approach is expected to decrease as the number of experts increases. Consequently, scaling the architecture to a larger number of fault conditions may require either additional simulation environments or more sophisticated parameter-sharing strategies among experts."

(c) Own extraction.
- Abstract: "Legged robots deployed in planetary exploration ... must maintain reliable locomotion despite actuator failures and challenging terrain conditions." Experimental results: "explicit fault-conditioned modular policies consistently outperform monolithic policies of comparable size"; "retains competitive performance even under significantly reduced network capacity".
- Intro: "most existing methods rely on monolithic neural policies that must simultaneously encode terrain perception, locomotion control, and fault adaptation within a single network [11]." Design aim: "conditional computation, where only one expert is activated for each fault condition, thereby reducing active inference cost".
- Sec. II-A: "Different failure conditions often require distinct compensation strategies, such as redistributing support forces, modifying foot placement, or adopting alternative gait patterns." and the "number of fault conditions increases" sentence above. "Assuming K experts, the total number of parameters grows linearly with K."
- Sec. III: "avoiding redundant evaluations arising from the inherent symmetries of quadrupedal locomotion. Under standard bilateral symmetry, failures affecting the right-front leg are expected to exhibit behaviors analogous to left-front failures, while right-hind failures are symmetric to left-hind failures [22]." The symmetry is used to choose the evaluation set. The text does not say training uses symmetry.
- Sec. IV: "all experiments were conducted using more than 16,384 parallel simulation environments, resulting in approximately 4,096 agents per fault condition." (16,384 / 4,096 = 4 conditions, my inference.)

(d) Fault facts. Whole-leg failure ("A leg li is considered failed whenever at least one of its actuated joints experiences a fault"); four conditions: No Fail, LF, LH (Fig. 3: RH), LH+RH (two legs simultaneously). The failure mechanism (zero torque, lock) is not described. Number of conditions trained = 4 by inference (above); tested = 4. No held-out or unseen combinations. Mid-motion: simulation not stated; on hardware "both hind legs were deactivated" in a continuous sequence with the robot commanded. Told: yes, estimated: "A key assumption of the proposed framework is the availability of information about the current actuator failure condition"; a fault-detection network (cross-entropy over fault classes) selects the expert one-hot.

(e) Method. Shared encoder plus K experts (one per fault class), actor and critic both; whole-body (12-joint) output per expert. No per-limb sharing; the limitation sentence suggests parameter sharing "among experts" as future work.

(f) Comparison. "monolithic PPO baseline", "comparable size"; reward violin plots over "8, 192 robots" per condition (Fig. 4); network-size study Large/Medium/Small ([128]x3, [64]x3, [32]x3 actor). Seeds: not stated (no "seed" in text). Training iterations not stated.

(g) Keywords: combinat 0, exponential 0, explosion 0, enumerat 0, sample-efficien 1 (limitation), symmetr 5, mirror 0, shar 5 (shared encoder; critic shares structure; limitation), transfer 0, unseen 0.

(h) Corrections: E12, E13. Otherwise the card is accurate.

---

## 5. CAPABLE, arXiv 2610.11971

(a) Identifier. "CAPABLE: Capability-Aware Policy Adaptation via Behavioral Latent Encoding". Mohammad Khoshnazar, Mohammad Dehghani Tezerjani, Deyuan Qu, Zhiyuan Gao, Yanxiang Zhan, Jeroen Schafer, Andrew Melnik, Qing Yang, Michael Beetz (Bremen; North Texas; Toyota InfoTech). v1 8 Oct 2026. cs.RO, cs.LG, eess.SY. No venue. Confirmed.

(b) Card quotes: FOUND, all.
- "Moreover, the fault space--spanning the affected joint, failure type, and severity--is too large to cover during training, requiring recovery to generalize to previously unseen actuator failures." FOUND, Sec. I.
- "Because capability is represented consistently across all joints, an estimator learned from failures of one joint can transfer to another." FOUND, Sec. I.
- "The shared map recognizes common command-response signatures across actuators rather than learning a separate encoder per joint" FOUND, Sec. I.
- "We share a module across actuators of one body to generalize over which actuator has failed" FOUND, Sec. II-D.
- "Because the encoder weights are shared, a command-response pattern learned on one joint can be recognized on any other joint, including one whose failure was never observed during training." FOUND, Sec. IV-B.
- Sec. II-D "Sharing one module across the parts of a body is a well-established route to morphology-agnostic control. NerveNet ... shared modular policies apply a single policy to every limb [42], and transformer variants attend over limb tokens [43], [44]. That literature shares modules across morphologies to generalize over bodies." FOUND.
- "using an off-policy actor-critic for sample-efficient residual policy learning [21]" FOUND (algorithm choice, Sec. I).
- Ablation 45.8% for unshared per-joint encoders vs 59.3% full: FOUND (Table VI row "Unshared per-joint encoders", U = 45.8, Delta -13.5). Not mentioned in the card: that row has 1.23 M parameters vs 0.82 M ("The unshared variant also performs worse with 50% more parameters").
- "one persistent lock" per hardware trial FOUND, Sec. VI-E.

(c) Own extraction.
- Abstract: "VLA policies assume the embodiment on which they were trained and can fail when a joint fault changes how commanded actions are physically executed." / "CAPABLE infers capability ... using a temporal encoder shared across joints" / "raises success on an actuator excluded from fault training from 24.8% to 59.3%, outperforming a parameter-matched global-history baseline by 17.4 points" / "Leave-one-actuator-out experiments across six joints show that this transfer is not specific to one actuator".
- Intro challenge: "The fault itself is not directly observable." and the "fault space" sentence above. "Prior work evaluates held-out joints, but does not establish systematic transfer for a frozen multitask VLA without fault labels, affected-joint supervision, or healthy reference trajectories."
- Number of cases: no sentence with "combinat", "exponential", "enumerat" (0 hits). The only coverage sentence is "too large to cover during training".
- Sample efficiency / training cost: only the SAC sentence above. Budget: "Every method is trained for 1.4M environment steps per seed".
- Sharing/transfer: Sec. II-D, IV-B (above); Sec. VII: "A global recurrent encoder can represent fault history, but nothing requires 'j0 locked' and 'j6 locked' to occupy related latent regions, and nothing constrains what it does on a joint it has never seen fail. CAPABLE constrains that freedom by construction: one temporal function processes every actuator".

(d) Fault facts. Platform: Franka Panda 7-DoF arm in LIBERO with a frozen OpenVLA-OFT. Fault: persistent joint lock (MuJoCo equality constraint). Simultaneous: one joint. Training: locks on j0, j4, j5, j6 only; test: unseen j2 (28 tasks), leave-one-actuator-out j0..j5 on 8 tasks; five unseen fault families on j2 (damping, friction, partial effectiveness, range restriction, late-onset lock at control step 32/64/96). So one "late-onset lock" family is mid-episode; the headline persistent lock is present from the start. Told which joint: no ("No fault label, faulty-joint identifier, or fault-specific demonstration enters any network"). Total distinct fault cases trained: 4 joints x persistent lock (plus healthy); tested: 1 (j2) or 6 (leave-one-out). Limitations: "Training uses persistent locks only, and CAPABLE does not outperform global-history SAC under partial effectiveness or range restriction."

(e) Method. One temporal encoder (GRU) with identical weights applied to each of the 7 joints' command-response tokens, joint Jacobian column as identity, cross-joint 2-layer Transformer, FiLM-conditioned SAC residual actor. Per-joint shared encoder; whole-arm residual policy. Not a per-limb policy.

(f) Comparison. "Global-history SAC": same VLA, residual space, window, latent, FiLM actor, critics, optimizer, replay, budget, evaluation states; parameter count within 1% of CAPABLE. Three seeds. Table II unseen-j2: 59.3 +/- 3.0 vs 41.9 +/- 3.2 (+17.4); seen 86.7 vs 73.8; healthy 90.8 vs 88.1. Leave-one-out mean over six joints 67.0 vs 42.4. Hardware 30 trials per method: 24/30 vs 13/30. This is a transfer-to-unseen-joint result, not a learning-curve (sample-efficiency) comparison.

(g) Keywords: combinat 0, exponential 0, explosion 0, enumerat 0, sample-efficien 1, symmetr 0, mirror 0, shar 33, transfer 26, unseen 24, held-out 20.

(h) Corrections: E14 only (stale reading label). Card statement "本文实验只有 1 个关节同时失效" confirmed.

---

## 6. Higher-Order Morphology Priors, arXiv 2610.10934

(a) Identifier. "Higher-Order Morphology Priors for Quadruped Reinforcement Learning Under Actuator Degradation". Derek You, Zafir Shamsi, Keqin Wang, Christine Allen-Blanchette (affiliations: two high schools, Princeton; "Work done during the Princeton Laboratory Learning Program"). v1 7 Oct 2026. cs.RO, cs.LG. Comments: "Accepted to IROS Workshop BLPC 2026" (confirms the 12-08 file). Confirmed.

(b) Card quotes: FOUND, all.
- Sec. I "Existing fault-tolerant approaches address this challenge through explicit mechanisms for adapting to the fault [3-7]. This motivates the question: rather than adding dedicated fault-handling mechanisms, can robustness emerge simply from how the quadruped is represented in the policy?" FOUND.
- "We degrade two actuators at a time, giving 66 unordered pairs, split into 44 training and 22 held-out pairs. During training, the pair is fixed per episode and sampled as 30% healthy (i=j=1), 50% weak (i,j LogUniform(0.05, 0.20)), or 20% dead (i=j=0)." FOUND, Sec. V-B (binomial rendered as "12 2").
- Sec. V-A "All actor variants share the same critic, reward, domain randomization, optimization setup, and training budget. Each policy is trained for 400M environment steps with seeds {11, 12, 13}." and "five parameter-matched actor architectures" FOUND.
- Table I D->D: MLP-C 19.98 +/- 0.50 return, 0.88 survival; MLP-D 18.15 / 0.83; Hodge-F 22.40 / 0.94. H->H MLP-C 33.88. FOUND.
- "MLP-C improves rapidly early in training under both curricula" FOUND; "MLP-D achieves a lower return and a higher velocity error, indicating that factorization alone does not explain the gain." FOUND; H->D "morphology-aware structure alone is insufficient to guarantee robustness to unseen actuator failures when the policy is trained only under nominal conditions." FOUND.
- "the same two-layer decoder f_dec is applied independently to each final joint embedding"; per-joint input "the shared base quantities and velocity command ... the position, velocity, and previous action corresponding to joint i, and additional static indicators of limb and joint type" FOUND, Sec. IV-B/IV-D.

(c) Own extraction.
- Abstract: "Actuator degradation turns quadruped locomotion into a coordination problem requiring joints to compensate for lost actuation. Prior work suggests that morphology-aware graph policies improve learning and generalization under body perturbations." / "Under degradation training, the node-edge-face Hodge actor achieves the highest return on unseen actuator degradations".
- Sec. III-A: "each leg acts as a mechanical unit: foot placement depends jointly on all three joints, so lost actuation at one must be compensated for by the others."
- Related work: "NerveNet [8] and Shared Modular Policies [9] showed that morphology-structured communication improves transfer across embodiments and disabilities, and DMAP [10] found these benefits become more pronounced under larger body perturbations. Body Transformer [11], however, showed that purely local morphological communication can bottleneck information propagation on harder tasks."
- Number of cases / enumeration / sample efficiency / symmetry / mirror: no sentences (keyword counts 0 for combinat, exponential, explosion, enumerat, sample-efficien, symmetr, mirror).
- Results sentence on learning speed: "MLP-C improves rapidly early in training under both curricula and retains its lead under healthy regime training. Under the degraded regime, however, Hodge-F eventually surpasses the other methods".

(d) Fault facts. Torque-limit scaling rho in [0,1]; rho = 0 is complete loss; exactly two actuators at a time (Go1, 12 joints). Train: 44 pairs; test: 22 held-out pairs (plus evaluation grid i,j in {0, 0.025, 0.05, 0.075, 0.10, 0.15, 0.20, 0.25, 0.50}). Pair fixed per episode (not mid-motion). Told which actuator: not as input (48-D observation has base quantities, command, joint positions, velocities, previous actions; static limb/joint-type indicators identify the joint, not the fault). Flat terrain, simulation only.

(e) Method. Node-edge-face Hodge actor over a cell complex (12 nodes, 16 edges, 5 faces); the same decoder applied independently to each joint embedding ("shared actor head"). Baseline MLP-D = "factorized per-joint MLP with shared weights and no inter-joint message passing". So per-joint shared MLP exists only as a baseline.

(f) Comparison with plain single network (MLP-C), parameter-matched, same budget 400M steps, seeds 11/12/13 (Table I +/- are across seeds). D->D held-out pairs: MLP-C 19.98 / 0.88; MLP-D 18.15 / 0.83; Hodge-F 22.40 / 0.94. H->H: MLP-C 33.88 vs MLP-D 31.17. H->D: MLP-C 16.89 vs MLP-D 13.87. D->H: MLP-C 24.85 vs MLP-D 24.74.

(g) Keywords: combinat 0, exponential 0, explosion 0, enumerat 0, sample-efficien 0, symmetr 0, mirror 0, shar 9, transfer 3, unseen 2, held-out 3.

(h) Corrections: none in facts. Added fact not in cards: the per-joint input contains "static indicators of limb and joint type"; authors are school students plus one faculty member (affiliation lines).

---

## 7. Zhao et al., arXiv 2309.14792

(a) Identifier. v4 title "Exploiting Local Observations for Robust Robot Learning"; v1 title "Less Is More: Robust Robot Learning via Partially Observable Multi-Agent Reinforcement Learning". v4 authors: Wenshuai Zhao, Eetu-Aleksi Rantala, Sahar Salimpour, Zhiyuan Li, Joni Pajarinen, Jorge Pena-Queralta (Aalto; Turku; ETH). v1 26 Sep 2023, v4 31 Jul 2025. cs.RO. Comments: "8 pages, 8 figures". No venue. v1 author list is shorter (four authors). Confirmed.

(b) Card quotes.
- v4 abstract "By analytically demonstrating the equivalence of single-agent reinforcement learning (SARL) and MARL under full observability, we identify observability as the critical factor distinguishing the two paradigms." FOUND.
- v4 abstract "we show that in certain tasks, decentralized MARL can achieve performance comparable to centralized methods while exhibiting greater resilience to perturbations and agent failures." FOUND. Intro "modeling a complex robot system as a collection of multiple agents ... but also enhance the robustness of the system against perturbations and agent failures." FOUND.
- Remark 1 "This proposition establishes that under full observability, factorized policies, and shared rewards, SARL and MARL are mathematically equivalent in terms of their policy gradient updates. Therefore, the fundamental distinction ..." FOUND (Sec. IV-A).
- Fig. 6 caption "if one of the agents fails to move, as the manipulator in (b), the decentralized MARL approach that uses global observations for all agents fails." FOUND.
- v1 Intro "However, it is unclear which approach we should take when facing a new robot task. Although many works and algorithms exist in both the SARL and MARL realms [6], the trade-offs when both are available are still underexplored." FOUND v1. v1 "Finally, the increased robustness allows the separate agents to optimize their actions when their cooperating counterparts act suboptimally, e.g., in the case of a hardware or software fault." FOUND v1.
- v1 equivalence sentence "in MAA2C we could use different function approximators for each action dimension while in A2C we use a shared function to output all the action dimensions. As such, we can conclude that the policy gradient between A2C and MAA2C are mathematically equivalent under the two common assumptions" FOUND v1 (not v4).
- v1 "For SARL and global MARL we use a single multi-layer perceptron (MLP) with separate output heads for policies and value functions. For partial MARL, we use two separate MLPs instead." FOUND v1 only. "All three policies are trained with the same simulation setup." and "all three policies achieve satisfactory results and equivalent returns during training" FOUND v1 only.
- v1 "In the second set of experiments, we disable the manipulation agent entirely. The MARL approach with global observations diverges in all experiments, which may be the result of the policy being unable to disassociate between the set of observations and the set of actions." FOUND v1; v4 differs (E9).
- Card S1: the single-robot example "joints can be divided among different agents" FOUND in Intro of both versions ("in a classic legged-robot locomotion task, typically controlled by a centralized controller managing all joints, joints can be divided among different agents, allowing MARL algorithms to learn decentralized controllers").
- Card S5: "没有腿式机器人实验（局限段 ... multiple-legged robots）" FOUND, Sec. VII.

(c) Own extraction (v4).
- Abstract: "While many robotic tasks can be addressed using either centralized single-agent control with full state observation or decentralized multi-agent control, clear criteria for choosing between these approaches remain underexplored."
- Contribution (iv): "In real-world experiments with a mobile manipulator, our decentralized MARL controllers with local observations show markedly greater robustness to agent failures and environmental disturbances".
- Real robot: "We hypothesize that this divergence arises because MARL (global) involves two policy networks operating over full state dimensions, likely requiring more training data to achieve comparable robustness." (the only sentence on data amount).
- Conclusion limitation: "our real-world experiments are limited in scope and could be extended to more complex tasks with critical robustness requirements, such as multiple-legged robots."
- Number of fault cases / combinatorial: none (v4 "combinat" 1 = "a combination of forward and backward translations" in target selection). Sample efficiency: none in v4; v1 "sample.efficien" 1 = a reference title. Symmetry/mirror/sharing across legs: none ("mirror" = "the results mirror the real-world results"). "shar" hits are "shared reward", "information sharing among agents".

(d) Fault facts. Robot: Husky base + 6-DoF Franka Panda arm, two agents (base agent, manipulator agent). Fault: "the manipulator agent is disabled" (whole arm). One of two agents; test only; zero-shot sim-to-real; trained healthy. Three conditions: nominal; manipulator disabled; manipulator disabled plus perturbed initial pose. Three target points p1, p2, p3 (real: three trials per condition per method; Gazebo 10 repetitions). Mid-motion: not stated. Told: no.

(e) Method. Three configurations (Fig. 2): (a) centralized, (b) decentralized with full observations, (c) decentralized with local observations. PPO in RL-Games. No parameter sharing between base agent and arm agent, no legs. Benchmarks (simple-spread, pursuit) use MAPPO with local observation range k.

(f) Comparison. SARL vs MARL(global) vs MARL(partial), same simulator setup. Nominal: all succeed; arm disabled: "MARL (global) diverges in all three trials, whereas SARL maintains relatively better stability", MARL (partial) best; perturbed start: "SARL failing to converge in some trials". No seeds stated for the robot experiments; benchmark curves "average return over five random seeds".

(g) Keywords v4: combinat 1, exponential 6 (exponential decay property), explosion 0, enumerat 0, sample-efficien 0, symmetr 0, mirror 1, shar 7, transfer 1, unseen 0. v1: exponential 3, sample-efficien 1 (reference).

(h) Corrections: E7, E8, E9.

---

## 8. COMPOSER, arXiv 2310.00871

(a) Identifier. "COMPOSER: Scalable and Robust Modular Policies for Snake Robots". Yuyou Zhang, Yaru Niu, Xingyu Liu, Ding Zhao (CMU). arXiv v1 2 Oct 2023 (only version). Comments "7 pages, 5 figures". ICRA 2024, DOI 10.1109/ICRA57147.2024.10611040 (Crossref: same title, same four authors, published 13 May 2024). Card authors wrong (E1).

(b) Card quotes: FOUND.
- Abstract (arXiv abstract page; the PDF abstract text is garbled by an overlay): "we consider the snake robot as a modular robot and formulate the control of the snake robot as a cooperative Multi-Agent Reinforcement Learning (MARL) problem. Each segment of the snake robot functions as an individual agent." FOUND. (Sec. III-A says "Each actuator of the snake robot is considered an individual agent".)
- Sec. III-A "each agent shares an identical observation space and action space. Local observation for agent i ... policy parameterized by theta and shared by all agents." and "optimized with the experiences of all agents simultaneously" FOUND.
- Sec. I "learning an optimal policy in the presence of a high-dimensional space in snake robots can be costly [10]. Training a centralized policy, which requires exploring a high-dimensional space that grows exponentially with the snake robot DOF, can be highly inefficient." FOUND.
- Sec. I "Modularity also gives snake robots hardware redundancy ... However, the presence of hardware redundancy becomes futile without an effective control policy to achieve policy-level robustness in snake robots." FOUND.
- Sec. IV hypotheses "First, compared to centralized policies, the modular policy employed by COMPOSER can improve learning efficiency. Second, ... robustness against individual actuator malfunction. Third, ... generalizes better to snake robots with different numbers of joints." FOUND.
- Sec. IV-B "Monolithic trained PPO shows clear defects indicating the difficulties inherent in exploring a high-dimensional action space for snake robots. This observation validates the effectiveness of modular policy to tackle this high-dimensional challenge with decentralized control." FOUND.
- Fault protocol "faulty agents are assigned actions with a value of zero"; "At the beginning of each episode, faulty agents are randomly selected based on the specified faulty probability" FOUND; "trained on a normally functioning snake robot" FOUND; Table II rows "0 fault / 1 fault action / 2 fault action / 1 fault observation" FOUND.
- Learning curves "averaged over three seeds" FOUND.

(c) Own extraction. Abstract: "learning ... high dimensionality"; Sec. I: "This high-dimensional DOF complicates the system's kinematics and dynamics, posing a significant challenge to robot control." / "Structural scalability and flexibility empower snake robots to adapt". Contribution: "We propose the first communication-enhanced decentralized modular control policy for snake robots". Number of fault cases: none (combinat 0). Sample efficiency: "MAPPO is a strong multi-agent reinforcement learning baseline with competitive sample-efficiency [27]"; "in terms of lower success rates and sample efficiency" (baseline MAT). Sharing/transfer: "zero-shot generalization to previously unseen robots" = trained with 8 agents, applied to 9, 10, 11.

(d) Fault facts. Types: action zeroed for 1 or 2 of 8 agents (corrupted at episode start, random selection), or one agent's observation zeroed. Training: no faults. Test: 0, 1, 2 action corruptions, 1 observation corruption (8-agent snake, goal reaching only). Mid-motion: no (selected at beginning of each episode). Told: no. Success rate Table II: PPO 0.51 / 0.28 / 0.17 (0 / 1 / 2 faults); MAPPO 0.76 / 0.52 / 0.28; COMPOSER 0.90 / 0.55 / 0.33. For one corrupted observation MAPPO is slightly higher than COMPOSER (the paper says so).

(e) Method. One policy network shared by all agents (each snake joint/segment = agent), local observation plus self-attention communication, MAPPO framework, plus an "imagination policy". Joint-level agents on a homogeneous chain, no view transformation or left-right flip, no front/rear flag.

(f) Comparison. COMPOSER vs "monolithic trained zero-padding PPO" and MAPPO, MAT, MAT dec, SMP; three seeds; no statement of equal environment steps in the text.

(g) Keywords: combinat 0, exponential 1 (the sentence above), explosion 0, enumerat 0, sample-efficien 2, symmetr 0, mirror 1 (abstract "mirroring the traits of their natural counterparts"), shar 18, transfer 1, unseen 4.

(h) Corrections: E1.

---

## 9. UMC, arXiv 2502.03035

(a) Identifier. The arXiv listing title is "UMC: Unified Resilient Controller for Legged Robots with Joint Malfunctions" (also the PDF running header); the first-page title in the PDF is "UMC: A Unified Approach for Resilient Control of Legged Robots Across Masked Malfunction Training" (the form the S2 card used). Yu Qiu, Xin Lin, Jingbo Wang, Xiangtai Li, Lu Qi, Ming-Hsuan Yang. arXiv v1 5 Feb 2025 (only version). cs.RO. No Comments, no venue. The two titles differ; the card did not note this. Venue: E2.

(b) Card quotes: FOUND (abstract "Adaptation to unpredictable damages is crucial ... complex maintenance"; intro "these methods raise concerns about their complex maintenance, generalization to various damaged conditions ..."; "Most current research focuses on the network design based on observational signals and self-states. However, they ignore robustness, particularly when their joints or limbs malfunction."; "different joint combinations are randomly selected using various seeds to introduce damage, thereby preventing the model from relying on prior knowledge learned from the training set" (Sec. 4 "Damage Settings During Inference"); "improves the task completion capability by an average of 36% for the transformer and 39% for the MLP"). "keywords line says ICML": NOT FOUND (E2).

(c) Own extraction. Number/coverage: no sentence about the number of cases. Closest: "we first analyze and summarize eight different types of damage scenarios"; "generalization to various damaged conditions". Sample efficiency / sharing / symmetry: nothing (sample-efficien 0, symmetr 0, mirror 0, shar 1).

(d) Fault facts. Eight categories: sensor-only; detectable joint damage (ROM limit, motor strength limit, velocity limit); undetectable joint damage (same). "Motor failure" = motor strength capped (A1 inference "Motor Limit 10%", training 30%; random). Number of joints damaged per environment (Tables 10-13, "Random Damage Range"): A1: train [2,4], inference [4,5]; H1: train [2,4]; G1: train [2,4], inference [2,4]; Solo8: train [1,3]. "Malfunction Timing" N/A in training; at inference specific episode steps (e.g., [100, 25, 75], [1, 800, 50], [75, 100, 125]) with episode length 750; i.e., onset during the episode at inference. Told: in "detectable" scenarios a damage detection module gives a mask; "undetectable" no mask. Total distinct combinations trained: not given (random selection).

(e) Method. One policy network (Transformer or MLP) with per-joint tokens, two-stage training (normal, then masked). Tokenizer/detokenizer: sets of linear layers; sharing not stated (E3). Whole-body network.

(f) Comparison. "NM" baseline (normal training) vs UMC, both Transformer and MLP; also BodyTransformer and a Hou et al. 2024 comparison on Solo8. Table 9: Stage-One epochs 2500, Stage-Two epochs 2500. Seeds and equal budget not stated in the parts read.

(g) Keywords: combinat 2 ("different joint combinations are randomly selected"; "different combinations of joint damage"), exponential 0, explosion 0, enumerat 0, sample-efficien 0, symmetr 0, mirror 0, shar 1, transfer 0, unseen 0.

(h) Corrections: E2, E3. The 12-08 file's "2-4 joints in training, 4-5 at test for A1" is confirmed.

---

## 10. DEFT, arXiv 2602.02895

(a) Identifier. "Moving On, Even When You're Broken: Fail-Active Trajectory Generation via Diffusion Policies Conditioned on Embodiment and Task". Gilberto G. Briscoe-Martinez, Yaashia Gautam, Rahul Shetty, Anuj Pasricha, Marco M. Nicotra, Alessandro Roncone (Univ. Colorado Boulder). v1 2 Feb 2026, v2 11 Mar 2026. cs.RO, cs.AI. Comments: "To be published in the 2026 IEEE International Conference on Robotics & Automation". Confirmed.

(b) Card quotes: FOUND.
- Sec. I "since degradation can evolve over time [9] and the failure state is not known a priori, the space of failure modes is effectively unbounded. Moreover, each joint can fail independently in multiple ways, and this complexity scales combinatorially with the robot's degrees of freedom, making reliable performance across failures hard to engineer." FOUND.
- Sec. II "Other works adapt control laws to handle specific joint failures [18], [19], [20], but are often limited in generality, scale poorly with the combinatorial space of failure types, and rely heavily on manual modeling." FOUND.
- "we posit that each failure mode can be interpreted as a new embodiment" FOUND. "Near-parity between ID and OOD success indicates DEFT extrapolates over joint space rather than memorizing seen cases." FOUND ("Near-parity" capitalised in card).

(c) Own extraction. Abstract: "DEFT outperforms its baselines over thousands of failure conditions"; "DEFT generalizes across failure types ... enables task completion under arbitrary failure"; "robust zero-shot generalization by maintaining performance on failure conditions unseen during training". Intro: "Existing approaches fall short in three key gaps: 1) they do not generalize to arbitrary failure configurations; 2) ... multiple manipulation primitives; 3) they do not address multi-joint failures". Sample efficiency / sharing / symmetry: none (shar 0, symmetr 0, sample-efficien 0). Coverage: "The study covers 4.7k failure conditions; of which 2.9k includes joint angle constraints (reduced and locked) and the rest are joint velocity constraints." "Of these conditions, 22% are in-domain (ID) and 78% are out-of-domain (OOD)."

(d) Fault facts. 7-DoF Franka Panda, fixed base. Fault = per-joint locked, range-limited or velocity-restricted. "For each condition, we randomly select 1-7 joints to be locked, range-limited, or velocity-restricted." 4.7k conditions, each tested 100 times with 100 start-goal pairs (4.7M trajectories). ID/OOD split by Mahalanobis/k-NN distance in joint space (95th percentile). Not mid-motion (trajectory generation conditioned on a failure vector). Told: yes, "the current actuator-availability vector" (embodiment vector in R^{4N}). Success: unconstrained 99.58% vs RRT 42.4%; constrained 46.42% vs differential IK 30.93%; ID vs OOD 78.33 vs 73.61 (Table I).

(e) Method. Diffusion trajectory generator, one network conditioned on the embodiment vector; no per-joint sharing, no modules.

(f) Comparison with classical planners (RRT, differential IK) and with an unconditioned diffusion ablation ("within 1-2 percentage points overall"); not a plain-policy-at-equal-budget comparison. Seeds not stated.

(g) Keywords: combinat 3, exponential 1, explosion 0, enumerat 0, sample-efficien 0, symmetr 0, mirror 0, shar 0, transfer 1 (future cross-embodiment transfer), unseen 9.

(h) Corrections: none.

---

## 11. ARER-MetaRL, PLOS ONE 2026

(a) Identifier. "Meta reinforcement learning for robust quadruped locomotion under joint failures". Likai Wu, Chee-Onn Chow, Wei Ru Wong, Joon Huang Chuah, Jeevan Kanesan, Meina Zhang. PLOS ONE, published 16 Oct 2026, DOI 10.1371/journal.pone.0361099 (Crossref and PLOS XML agree). Confirmed (title, six authors, year, venue). Volume/page/e-number not read.

(b) Card quotes: FOUND.
- Sec. 1 "Designing a separate recovery controller for every configuration is impractical. Conversely, training a single policy across all configurations can introduce conflicting task gradients and limit specialization." FOUND.
- Abstract "Experiments in NVIDIA Isaac Sim cover all 12 actuated joints, with 0-3 stuck joints during meta-training and severity tests involving up to 6 simultaneously stuck joints" FOUND; "MELV/MERP values of 0.86/0.84 with one stuck joint and 0.55/0.54 with six stuck joints, compared with 0.21/0.18 and 0.05/0.03, respectively, for the single-task baseline" FOUND.
- "each hidden layer of the policy network is divided into M parallel submodules" FOUND (Sec. 3.4); gating by task, not by leg.

(c) Own extraction. Sec. 1: "Adaptation to joint locking faults is challenging because the resulting dynamics depend on the faulty joint's location and locking angle, the number of simultaneous faults, the commanded motion, and the terrain. A controller trained for a hip fault in a front leg may therefore perform poorly when a knee in a rear leg locks or when two joints fail simultaneously." / "Two issues motivate the present study. First, gradients from tasks involving different legs, joint types, or combinations of locked joints can interfere with one another. Second, a small adaptation dataset can lead to unstable inner-loop updates and poor generalization to combinations of faults and terrain outside the meta-training distribution." Related work: "extending their analytical models and designs tailored to particular tasks to new combinations of faults remains challenging". Sample efficiency: "adjust the policy with limited additional data" (intro); REDQ baseline "to improve sample efficiency". Symmetry/mirror: none (0 hits). Sharing across legs: none.

(d) Fault facts. Locked joints at sampled angles (HAA +/-0.25 rad, HFE +/-0.60, KFE 0.30-1.20); 12 candidate joints; meta-training N_f in {0,1,2,3}; out-of-distribution severity tests N_f in {1..6} (4-6 only in severity study); heatmaps for pairs of stuck joints. Simulation only (Isaac Sim, 12-DoF quadruped model). Adaptation: K = 5 inner-loop gradient updates at deployment after a probing rollout (not zero-shot). Context buffer of 200 steps. "after fault onset" is used in a figure discussion; the onset timing protocol was not located. Told: no; inferred by a context encoder.

(e) Method. MLP policy with task-gated parallel submodules (mixture-style) plus gradient regularisation; PPO in an inner loop. No per-leg sharing.

(f) Comparison with single-task RL baseline: MELV/MERP 0.86/0.84 vs 0.21/0.18 (one stuck joint), 0.55/0.54 vs 0.05/0.03 (six). Equal budget not stated in the parts read; the paper compares against ablated variants and other learning/adaptation baselines (e.g. a Decision-Transformer baseline and REDQ are named in Related Work).

(g) Keywords: combinat 11, exponential 1, explosion 0, enumerat 0, sample-efficien 1, symmetr 0, mirror 0, shar 2, transfer 5, unseen 4.

(h) Corrections: none; the card's "未逐字复核" quotes are verified.

---

## 12. MS-PPO, arXiv 2512.00727

(a) Identifier. v3 title "Beyond Topology: A Morphological Symmetry Graph Representation for Locomotion Policy Learning" (v1 title "MS-PPO: Morphological-Symmetry-Equivariant Policy..." per card; v1 title not re-opened). Sizhe Wei, Xulin Chen, Fengze Xie, Garrett Ethan Katz, Zhenyu Gan, Lu Gan (Georgia Tech; Syracuse; Caltech). v1 30 Nov 2025, v3 9 Nov 2026. cs.RO. Comments: "Project page". Confirmed (v1 dated 2025, v3 in 2026).

(b) Card quotes: FOUND.
- Abstract "Generic networks ignore kinematic structure, while graph-based policies encode connectivity without specifying how physical quantities transform across symmetric body parts." FOUND. "Parameter sharing based on topology therefore does not guarantee that mirrored observations result in correspondingly transformed actions." FOUND.
- "Topology-informed policies ... improving sample efficiency [10], control stability and adaptability [20], and cross-embodiment generalization [11]. ... parameter sharing across structurally similar body parts." FOUND.
- "Reflection maps a unilateral fault to its counterpart on the opposite side. Uniform sampling of these mirrored faults preserves the symmetry of the fault family ..." FOUND (Sec. IV-B).
- "The joint zero-torque experiment evaluates compensation for an unobserved localized actuator failure. ... evaluate all 12 single-joint failures for up to 1000 steps" FOUND.
- "MI-PPO treats the four legs as interchangeable under unsigned S4 permutations, overlooking their distinct spatial roles and the coordinate sign changes required by physical reflection ..." FOUND. "On Go2 with joint-failure exposure, MS-PPO reaches higher rewards earlier and maintains the highest reward toward the end of training." FOUND. "These results support topology and structured sharing as useful inductive biases for learning efficient fault compensation." FOUND.
- Limitations "Fault experiments focus on single-joint zero-torque failures and do not establish robustness to simultaneous faults or other failure modes." FOUND.
- Table I: PPO hip/thigh/calf 4.797 / 10.244 / 2.217; MS-PPO 9.418 / 12.719 / 4.023 (five seeds, seed-leg pairs); PPO-Aug 7.913 / 11.869 / 2.907. Parameters 2,113,945 (PPO) vs 732,046 (MS-PPO) ("34.6%"). Projected 5000-iteration training time 6.010 h (MS-PPO) vs 3.005 h (PPO). FOUND.

(c) Own extraction. Abstract: "On Go2, MS-PPO uses only 34.6% of the parameters of the PPO baseline." Intro: "Graph-based policies use this structure to share parameters across repeated limbs and improve generalization across embodiments [7]-[12]." Sec. IV: "Training environment builds on Walk-These-Ways with zero-torque actuator failures. At each episode reset, we sample nominal operation with probability 0.7 or a single-joint failure with probability 0.3. In a faulted episode, one of the 12 joints is selected uniformly and its commanded torque is set to zero throughout the episode." and "The actor does not receive the fault identity". Number of cases: none (combinat hits are "their combinations" of rotations/reflections and "proposed combination of kinematic connectivity and symmetry").

(d) Fault facts. Zero torque on exactly one of 12 joints, from reset (not mid-motion), 30% of episodes; evaluation all 12 single-joint failures, hardware rear-right calf (two trials per method, longer-surviving selected). Not told. No held-out faults (all 12 trained). Unseen mirrored commands (not faults) tested separately.

(e) Method. Graph neural network with C2 (sagittal) equivariant actor, invariant critic; node-type projections and layers "share parameters consistently across symmetry orbits". Not a per-leg full-observation module.

(f) Comparison. Seven methods on Go2, "five common seeds (1, 4, 23, 42, 123)"; ER (eligibility) 5/5 for PPO, 2/5 PPO-EMLP, 4/5 MI-PPO-Aug; training curves Fig. 6 (Go2) with MS-PPO earlier and highest.

(g) Keywords: combinat 2, exponential 0, explosion 0, enumerat 0, sample-efficien 2 (both in related-work/background sentences), symmetr 82, mirror 12, shar 9, transfer 3, unseen 4 (mirrored commands).

(h) Corrections: E10.

---

## 13. Li et al., arXiv 2510.11824

(a) Identifier. "Empirical Study on Robustness and Resilience in Cooperative Multi-Agent Reinforcement Learning". Simin Li, Zihao Mao, Hanxiao Li, Zonglei Jing, Zhuohang Bian, Jun Guo, Li Wang, Zhuoran Han, Ruixiao Xu, Xin Yu, Chengdong Ma, Yuqing Ma, Bo An, Yaodong Yang, Weifeng Lv, Xianglong Liu. v1 13 Oct 2025, v2 23 Oct 2025. cs.MA. Comments "44 pages, 16 figures, NeurIPS 2025"; PDF footer "39th Conference on Neural Information Processing Systems (NeurIPS 2025)". Confirmed (the S4 card's "正文中未核实" is now resolved).

(b) Card quotes: FOUND.
- Finding 5: "Parameter sharing does not improve overall performance. Although parameter sharing is highlighted by MAPPO as a key technique for its success [3], our findings show that it often reduces cooperation, robustness, and resilience (t(161) = 7.01, p < .001, paired t-test). Further evaluation on MPE, SMAC and Multi-Agent Mujoco reveals that improvements from parameter sharing are limited to SMAC tasks (see Appendix B.5 for details). While parameter sharing improves sample efficiency, it hinders the learning of agent-specific features, particularly in environments like Voltage and Traffic, where heterogeneous nodes require distinct strategies. Additionally, parameter sharing assumes that all agents follow the same policy, making the shared policy more vulnerable to attacks when other agents are impacted by uncertainties." FOUND.
- "Results show it is beneficial to use parameter sharing for homogeneous agents (p < .05)" FOUND.
- Abstract "over 82,620 experiments ... 4 real-world environments, 13 uncertainty types, and 15 hyperparameters" FOUND; abstract "standard practices like parameter sharing, GAE, and PopArt can hurt robustness" FOUND.

(c) Own extraction. The four main environments (Table 2) are DexHand (multi-robot manipulation), Quad swarm control ("Precise Control Quads", multi-robot navigation), Traffic network control and Voltage network control; MPE, SMAC and Multi-Agent MuJoCo appear only in the extra check (Appendix B.5, Table 6). Uncertainties are observation, action and environment perturbations at "agent scopes" (single or all agents). No legged robot, no actuator fault, no leg sharing. Combinat 3, exponential 1 ("HATRPO [4] ... shows parameter sharing brings exponentially worse performance"). The sample-efficiency statement above is the only one on parameter sharing; "MAPPO and HAPPO leverage a centralized critic, which improves sample efficiency and robustness against noisy observations".

(d) Fault facts: none (perturbation types, not actuator failures). (e) Method: none (empirical study). (f) Not applicable. (g) Keywords: combinat 3, exponential 1, explosion 0, enumerat 0, sample-efficien 3, symmetr 4, mirror 0, shar 41, transfer 3, unseen 2.

(h) Corrections: none in quotes. Context for the main-doc line: its "robustness" means MARL uncertainty types, not hardware faults.

---

## 14. Abdolhosseini et al. 2019, "On Learning Symmetric Locomotion"

(a) Identifier. Farzad Abdolhosseini, Hung Yu Ling, Zhaoming Xie, Xue Bin Peng, Michiel van de Panne. ACM Motion, Interaction and Games (MIG '19), 28-30 Oct 2019, DOI 10.1145/3359566.3360070 (Crossref and the PDF agree). Confirmed.

(b) Card quotes: FOUND (Intro and Sec. 7).
- "there remains a compelling need to improve learning efficiency and motion quality for DRL to become a widely-adopted animation tool. One obvious path towards faster-and-better learning relies on exploiting the motion symmetry ..." FOUND.
- "Naively, exploiting symmetry might be expected to yield a 2x learning speedup, and may help to avoid some of the undesired asymmetric local minima that DRL is prone to exploit. On the other hand, it could also be the case that asymmetric policies and motions serve a useful role as an intermediate path towards finding eventual optimal symmetric motions" FOUND.
- Sec. 7.1 "Regarding learning speed, the symmetry enforcement methods have no consistent and predictable impact, positive or negative. While this contradicts our initial expectation ..." and "we suggest symmetry methods be used for producing higher quality symmetric motions ..., but not necessarily for faster learning." FOUND.
- Sec. 7.2 "One of our initial hypotheses was that the learning speed can be improved by enforcing symmetry. ... However, our experiments indicated that enforcing symmetry has no consistent impact on the learning speed." FOUND.
- App. A.2 "The NET method effectively uses the same policy module twice with flipped inputs for s and M(s)." FOUND.
- "For each environment, we run each method 5 times" FOUND; PyBullet for Walker2D/3D/Stepper, MuJoCo for Cassie FOUND; "BASE ... ultimately achieves a higher return than all mirroring methods" (Walker3D) and "BASE fails to learn the Stepper task in all five runs" FOUND.

(c) Additional sentence: conclusion "We find that enforcing symmetry constraints can in fact sometimes be harmful to learning efficiency, but that in general it produces higher quality motions." Abstract: "By encouraging symmetric motion, the learning may be faster, converge to more efficient solutions, and be more aesthetically pleasing."

(d) Faults: none. (e) NET = same policy module applied to the state and to the mirrored state; left/right only. (f) BASE vs NET/DUP/LOSS/PHASE, 5 runs, mixed. (g) Keywords: combinat 3 (unrelated), sample-efficien 1, symmetr 205, mirror 42, shar 3, exponential 0, explosion 0, transfer 0, unseen 0.

(h) Corrections: none.

---

## 15. Allard et al. 2022 and Cully et al. 2015 (motivation sentences only)

Identifiers. Cully, Clune, Tarapore, Mouret, "Robots that can adapt like animals", Nature 521, 503-507, 27 May 2015 (Crossref; arXiv 1407.3501 dated 13 Jul 2014). Allard, Smith, Chatzilygeroudis, Cully, "Hierarchical Quality-Diversity for Online Damage Recovery", GECCO 2022, 8 Jul 2022, DOI 10.1145/3512290.3528751 (Crossref); arXiv 2204.05726 dated 12 Apr 2022; the journal extension arXiv 2210.09918 adds author Bryan Lim (not read beyond the abstract page). Confirmed.

Cully (arXiv PDF text, abstract and Sec. 1), all FOUND: "current robots cannot 'think outside the box' to find a compensatory behavior when damaged: they are limited to their pre-specified self-sensing abilities, can diagnose only anticipated failure modes, and require a pre-programmed contingency plan for every type of potential damage, an impracticality for complex robots"; "such self-diagnosing robots are expensive ... because robot engineers cannot foresee every possible situation: this approach often fails either because the diagnosis is incorrect or because an appropriate contingency plan is not provided"; "our robot does not have a predefined strategy for how to cope with every possible damage condition". Also FOUND: "approximately 13,000 different gaits" in the behaviour-performance map.

Allard (arXiv 2204.05726), FOUND: abstract "Finding a large behavioural diversity for these multiple skills often leads to an intractable exponential growth of the number of required solutions." and "the hierarchical decomposition of skills enables the robot to learn more complex behaviours while keeping the learning of the repertoire tractable"; related work "Usually, real-world scenarios define intractable state and solution spaces. It is impossible for a robot to have a pre-defined solution for each possible situation."; method "A solution in that repertoire is an open-loop controller for one single leg" (bottom layer); "lower layers in hierarchical repertoires can store fewer and simpler solutions to cover an equivalent behavioural space than a traditional single-layered, or 'flat', repertoire"; seven maze tasks "each time the robot has a different leg that is damaged (i.e. a leg is blocked in the air) ... the 7th task consists of damaging both middle legs at the same time". The sentence about "exponential growth of the number of required solutions" refers to skills/behaviours, not fault cases (the card says this correctly). Whether one single-leg repertoire is reused by all six legs: no explicit sentence found in the text read (Fig. 1: "fetches each leg controller for the robot individually").

Corrections: none.

---

## 16. Joint-Health-Aware RL, arXiv 2610.41348

(a) Identifier. "Joint-Health-Aware Reinforcement Learning for Robust Robot Control Under Actuator Degradation". Haifa Zhang, Yijing Wang, Zhiqiang Zuo (Tianjin University). v1 30 Oct 2026. cs.RO, cs.CV. No venue. Confirmed.

(b) Card quotes: FOUND.
- Sec. I "When a joint degrades, the command issued by the policy may no longer be faithfully realized by the corresponding actuator ... This joint-level action-response mismatch is especially harmful for locomotion and manipulation, where successful behavior depends on coordinated multi-joint control." FOUND. "few explicitly represent how much actuation capability remains at each individual joint" FOUND.
- "Degradation masks with d = 1-8 degraded joints are evaluated using a fixed sampling grid: 48 one-joint degradation conditions and 256 conditions for each d = 2, ..., 8, giving 1,840 health conditions per Go2 task." FOUND. "All degradation combinations with d from 0 to 3 degraded joints are evaluated, yielding 1,545 health conditions per task." FOUND. "for each d, all joint masks are enumerated and assigned a shared degraded-joint health value from {0.7, 0.5, 0.3, 0.0}, yielding 392 health conditions per manipulation task" FOUND.
- "the degradation-trained no-health controller uses the same degradation distribution, action degradation mechanism, optimizer, network size, reinforcement learning algorithm, and training budget as the proposed method" FOUND. "encoded by a shared multilayer perceptron" FOUND (HealthNet).

(c) Own extraction. Abstract: "Existing robustness approaches rely on discrete fault labels, broad domain randomization, or global latent variables, often without explicitly modeling continuous per-joint residual actuation capability." No sentence on number of cases as a problem, sample efficiency, symmetry or leg sharing (sample-efficien 0, symmetr 0, mirror 0, shar 4: HealthNet shared MLP). Counting: Walker 6 joints x health values {0.7,0.5,0.3,0.0}: 1 + 24 + 240 + 1280 = 1,545 (arithmetic check of the paper's number). Total benchmark "14,716 unique health conditions".

(d) Fault facts. Action attenuation by health h in [0,1]^J (0.0 = no authority), per joint; Go2 d = 1..8 simultaneous (sampled grid, not exhaustive), Cassie d = 1..8, Walker d = 0..3 (exhaustive), Panda d = 1..4 (exhaustive). Training distribution of d not located in the text read. Simulation only; the paper says time-varying degradation is future work, so health is fixed within an episode. Told: no true health; HealthNet predicts it from a 10-step history and the policy conditions on the prediction. Three seeds.

(e) Method: whole-body policy conditioned on estimated per-joint health vector; HealthNet = shared MLP over action-response history. (f) Equal budget comparison with a degradation-trained no-health baseline (same budget): yes (Table I), three seeds, returns not copied here. (g) combinat 1, enumerat 1, others as listed. (h) E11.

---

## 17. FT-WBC, arXiv 2606.24466

(a) Identifier. "FT-WBC: Learning Fault-Tolerant Whole-Body Control for Legged Loco-Manipulation". Yudong Zhong, Pengfei Mai, Sikai Guo, Jiahang Cao, Zhihai Bi, Qiuyue Liu, Ziyan Feng, Jinni Zhou, Jun Ma (HKUST-GZ; HKU). v1 23 Jun 2026, v2 27 Jun 2026. cs.RO. No Comments; no venue string in the PDF text or abstract page (E6). Identifier otherwise confirmed.

(b) Card quotes: FOUND.
- Sec. 6 "First, it currently targets single-actuator failures and does not yet address concurrent multi-joint failures, where the possible fault combinations become high-dimensional." FOUND (Limitations).
- Sec. 2 "Yet, these methods often consider a limited set of fault conditions. To improve coverage, subsequent studies consider different faulty joints, fault severities, and failure modes, allowing robots to maintain locomotion under a broader range of predefined fault settings [27, 28, 6, 29, 30]. Since predefined robustness does not fully address failures outside the training distribution, more recent methods improve adaptation to unseen failures and reduce reliance on training-specific fault patterns [4, 31]" FOUND verbatim.
- Intro "they also introduce greater risks of actuator failures during real-world deployment" and "must be able to continue executing tasks safely under actuator failures" FOUND. "Fault-tolerant loco-manipulation introduces a more demanding stability problem: the mounted arm raises the Center-of-Mass (CoM) ..." FOUND.

(c) Own extraction. Keyword "combinat" 1 (limitation sentence only); sample-efficien 0; symmetr 0; mirror 0; shar 0; unseen 2 ("locked faults that are not seen during training"). "Merely injecting faults during training falls far short of achieving the requisite robustness. In real-world physical interactions, actuator faults are quintessentially hidden states." (Sec. 3.2).

(d) Fault facts. Types: weakening (k = 0.1 partial, 0.0 complete) and locked joint (clip to +/-0.05 rad around the lock angle); training "primarily uses torque weakening" (Appendix C); "the policy is exclusively trained on torque-weakening faults" (Sec. 4.3). Training: "a faulty episode impairs all three joints of one leg (FL, FR, RL, or RR) with probability 0.95" (Appendix C). Evaluation: "individually inject partial (k = 0.1) and complete (k = 0.0) weakening faults into the 12 lower-limb joints"; six representative joints in Table 2; hardware: 20 trials per height under partial weakening, complete weakening and an unmodeled locked fault. Mid-motion: yes in Fig. 1 ("rear right calf joint loses actuation during walking"; "1. Add fault" step in Fig. 5). Told: estimated by the Fault Estimator from lower-body history. Total distinct cases: 12 joints x severities in evaluation; training combos not counted.

(e) Method. Decoupled upper/lower body policies, Fault Estimator + Posture Adaptation Module; one whole-body leg policy; no sharing/symmetry.

(f) Comparison with Robo-Duet (primary baseline) and ablations w/o FE, w/o PAM; seeds not stated in the parts read. (g) as above. (h) E5, E6.

---

## 18. Cross-paper fact table (the precise facts requested)

| Paper | Simultaneous failures | Train / test cases | Held-out | Mid-motion | Told which actuator | Network | Sharing / symmetry device | Plain single-network comparison |
|---|---|---|---|---|---|---|---|---|
| SGMA | 1 joint | train: 3 joints of left-front leg (ANYmal); augmentation supplies other legs' joints | none beyond single joints | not stated (context fixed per episode) | no (RNN infers) | whole-body MLP/RNN | trajectory augmentation with K4 (quadruped) / C2 (humanoid); no shared module | vs Rand (all variants) and NoAug, 5 seeds; curves |
| ReLimb | 1 to 4 legs of truncation (1 to 12 motors), limp/unpowered motors | 56 classes (18 single-leg, 38 two-leg) + mirrors = 448 test conditions; right twin of single-leg damage never trained | right-side mirrors | yes (0 s or 5 s; hardware cable pulls) | yes (16 online flags + estimation heads) | one whole-body MLP | frame averaging over left-right group | three single-network arms (averaging / augmentation / none), 3 seeds; full model 5 seeds |
| CAPABLE | 1 joint lock | train: j0, j4, j5, j6; test: j2 (and leave-one-out j0..j5) | whole joints, plus 5 unseen fault families on j2 | persistent lock from start; one "late-onset" family | no | frozen VLA + residual SAC; encoder shared over 7 joints | one shared temporal encoder across joints | parameter-matched global-history SAC, 3 seeds, 1.4M steps |
| Zhao | 1 of 2 agents (arm disabled) | none trained; test 1 condition (+ perturbed start) | n/a | not stated | no | per-agent MLPs (v4: "two policy networks"); v1: global MARL = single MLP | none | SARL vs MARL(global) vs MARL(partial); global MARL diverged under arm failure |
| Higher-Order Priors | exactly 2 | train 44 pairs, held-out 22 of 66; levels weak/dead | 22 pairs | no (fixed per episode) | no | Hodge actor, shared decoder per joint | message passing; per-joint shared MLP only as baseline | MLP-C parameter-matched, 400M steps, 3 seeds |

---

## 19. Items that remain unverified by me

- Whether SGMA's failure is zero torque or lock (text silent).
- ARER-MetaRL fault onset timing within an episode; training joint-count distribution of Joint-Health-Aware; UMC and DEFT seeds; MoE-FT seeds and iterations; FT-WBC venue.
- Repository contents other than the MoE-FT README (no code opened).
- ReLimb is a preliminary version; statements may change in later revisions.
