# raw_G1: gap-filling searches (run 2026-12-14)

Scope: holes left by S1-S5 (arXiv 429, Semantic Scholar 429, OpenReview blocked, Chinese databases, forward citations, classical FTC, other literatures).
All dates below are 2026-12-14. "Screened" = titles read; abstracts opened only where stated. "Relevant" = new to this survey AND touches {shared/symmetric/multi-agent structure of one robot} x {actuator/joint/leg fault}, or states the combinatorics/transfer motivation. Papers already carded in S1-S5 are counted as "known".
No paper below was written from memory; each was opened via the access route named in its card.

Result in one line: nothing found that combines per-limb shared parameters with actuator/joint/leg faults beyond the already known closest set. Newly seen items are all peripheral (section 6). One authoritative classical statement of the enumeration/exponential problem was found (section 2, card G-C1).

---

## 1. Search log

### 1.1 arXiv API (export.arxiv.org, sortBy submittedDate desc, max_results=100, 4 s pause between queries, first 100 hits only, filtered to published >= 2024-01-01 for screening)
All 'total' numbers are the API's totalResults for the exact string. When total <= 100 the whole result set was seen.

| # | Query (exact) | hits | screened (>=2024) | new relevant |
|---|---|---|---|---|
| A1 | (abs:"wheel-legged" OR abs:"wheeled-legged" OR abs:"wheel-leg" OR abs:"legged-wheeled") AND (abs:fault OR abs:failure OR abs:damage OR abs:malfunction) | 8 | 7 | 0 (ReLimb known; 2606.01332 S2M-Trek is Deep Sets on wheel-legged but about sphere transport, abstract read) |
| A2 | (abs:quadruped OR abs:legged OR abs:hexapod) AND (abs:"fault-tolerant" OR abs:"joint failure" OR abs:"actuator failure" OR abs:damage) AND (abs:shared OR abs:modular OR abs:symmetry OR abs:equivariant OR abs:"multi-agent" OR abs:decentralized OR abs:transformer OR abs:token) | 15 | 14 | 0 (known: ReLimb, MoE-FT 2606.25965, UMC 2502.03035, SGMA, 2402.08996, 2505.00784; rest are quantum-error-correction false hits) |
| A3 | abs:limb AND abs:transfer AND abs:fault | 0 | 0 | 0 |
| A4 | abs:unseen AND abs:"fault combinations" | 1 | 1 | 0 (2603.00199, axial piston pump calibration) |
| A5 | (all:"wheel-legged" OR all:"wheeled-legged" OR all:"wheeled quadruped") AND (all:fault OR all:failure OR all:damage OR all:malfunction OR all:"motor failure") | 9 | 8 | 0 (adds 2611.34246, 2510.23902: navigation/recovery, no actuator fault; titles+snippets only) |
| A6 | (quadruped/legged/hexapod/biped/humanoid) AND ("joint failure" OR "joint failures" OR "actuator failure" OR "actuator failures" OR "motor failure" OR "leg failure" OR "limb loss" OR "joint malfunction" OR "joint locking") [all abs:] | 17 | 13 | 1 peripheral (2612.18220 Kin-Pi, card G-P3); 2602.05596 TOLEBI, 2606.24466 FT-WBC, 2509.23745 LocoFormer, 2610.20838 known |
| A7 | (abs:quadruped OR abs:legged OR abs:hexapod) AND abs:"fault-tolerant" | 21 | 12 | 0 (2608.07328, 2503.21401, 2402.08996 known; 2508.13531 known non-match; rest quantum) |
| A8 | (abs:legged OR abs:quadruped OR abs:hexapod OR abs:robot) AND abs:"multi-agent" AND (abs:fault OR abs:failure OR abs:malfunction OR abs:damage) | 96 | 64 (all titles) | 0 new (2407.19128, 2407.19144 known; 2409.16460 MBC and 2411.19639 RMIO abstracts read: no per-limb structure) |
| A9 | (abs:legged OR abs:quadruped OR abs:hexapod) AND (abs:equivariant OR abs:symmetric OR abs:symmetry) AND (abs:fault OR abs:failure OR abs:damage OR abs:malfunction) | 8 | 7 | 0 (2605.29254 abstract read: dynamic-symmetry spherical robot design; 2612.03677 C-PHAST abstract read: world model) |
| A10 | (abs:legged OR abs:quadruped OR abs:hexapod OR abs:robot) AND ("parameter sharing" OR "shared policy" OR "weight sharing" OR "shared weights") AND (fault OR failure OR damage OR malfunction) | 12 | 11 | 0 (none about legs/joints; titles) |
| A11 | (legged/quadruped/hexapod/robot) AND abs:transformer AND ("joint failure" OR "actuator failure" OR "motor failure" OR "joint malfunction" OR "fault-tolerant" OR "limb loss") | 18 | 14 | 0 new close (2505.08223 quadrotor transformer FTC card G-P8; 2509.14025 TransforMARS card G-P9; 2512.00727 known) |
| A12 | abs:"fault combinations" AND (robot OR legged OR locomotion OR actuator) | 0 | 0 | 0 |
| A13 | abs:"failure combinations" AND (robot OR legged OR locomotion OR actuator) | 0 | 0 | 0 |
| A14 | (abs:"unseen" AND abs:"failure") AND (legged OR quadruped OR locomotion) AND abs:reinforcement | 5 | 5 | 0 |
| A15 | (abs:limb OR abs:leg) AND abs:transfer AND (fault OR failure OR damage) AND (robot OR legged OR locomotion) | 15 | 13 | 0 (2609.37070 Predictive Safety Curricula abstract read: not about actuator faults) |
| A16 | abs:"graph neural network" AND ("joint failure" OR "actuator failure" OR "limb damage" OR "joint damage") AND abs:robot | 0 | 0 | 0 |
| A17 | abs:"morphology" AND ("joint failure" OR "actuator failure" OR "joint malfunction" OR "limb loss" OR "damaged") AND abs:reinforcement | 7 | 4 | 0 |
| A18 | (modular OR "self-reconfigurable" OR reconfigurable) AND robot AND (fault OR failure OR malfunction) AND ("reinforcement learning" OR policy) AND (shared OR decentralized OR "module") | 11 | 10 | 0 (titles; 2602.10289 human-in-loop failure recovery for modular policies = task-level, not actuator) |
| A19 | ("permutation invariant" OR "permutation-invariant" OR "sensory substitution") AND ("reinforcement learning" OR policy) AND (failure OR missing OR broken OR "failed") | 6 | 3 | 0 |
| A20 | abs:"multi-agent" AND (mujoco OR MaMuJoCo) AND (malfunction OR failure OR fault OR robustness) | 11 | 9 | 0 (titles; 2411.19639 RMIO = observation loss in some agents, abstract read) |
| A21 | (multirotor OR quadrotor OR drone OR hexacopter OR octorotor) AND ("rotor failure" OR "motor failure" OR "actuator failure" OR "propeller failure") AND "reinforcement learning" AND (symmetry OR symmetric OR shared OR equivariant OR "any rotor" OR arbitrary) | 1 | 1 | 1 peripheral (2503.02649, card G-P7) |
| A22 | (decentralized OR decentralised OR distributed) AND (leg OR legged OR limb) AND "reinforcement learning" AND (controller OR policy) | 30 | 21 | 0 new (2510.20347 known; 2406.17279 multi-biped payload transport, 2402.18345 permutation-invariant multi-entity: abstracts read, no limb structure/faults) |
| A23 | ("joint failure" OR "actuator failure" OR "joint malfunction" OR "locked joint") AND ("morphology-agnostic" OR "morphology agnostic" OR "universal controller" OR "cross-embodiment" OR "embodiment-agnostic" OR "modular policy") | 1 | 1 | 0 (MoE-FT known) |
| A24 | ("joint failure" OR "joint failures" OR "actuator failure" OR "locked joint" OR "joint malfunction") AND (manipulator OR arm OR humanoid OR hand) AND "reinforcement learning" AND ("unseen" OR "combinations" OR "multiple") | 2 | 2 | 0 (2409.14435 known S4) |
| A25 | (fault OR failure OR damage) AND (mirror OR mirrored OR left-right) AND (legged OR quadruped OR hexapod OR humanoid) AND abs:policy | 1 | 1 | 0 (ReLimb) |
| A26 | (hexapod OR "six-legged" OR multi-legged) AND (damage OR "leg loss" OR "leg failure" OR "limb loss" OR "missing leg") AND (learning OR reinforcement) | 8 | 2 (6 pre-2024) | 0 |
| A27 | abs:"exponentially many" AND (fault OR failure OR damage) AND (robot OR legged OR locomotion) | 0 | 0 | 0 |
| A28 | abs:"combinatorial" AND (fault OR failure) AND (legged OR quadruped OR hexapod OR locomotion) AND abs:learning | 0 | 0 | 0 |
| A29 | ("actuator failure" OR "actuator faults" OR "joint faults" OR "joint failures") AND (generalize OR generalization) AND "unseen" AND (locomotion OR legged OR robot) AND "reinforcement" | 0 | 0 | 0 |
| A30 | (Go2-W OR "wheeled quadruped" OR wheeled-legged OR legged-wheeled OR wheel-legged) AND "reinforcement learning" AND (locked OR failure OR failures OR damaged OR limb OR "fault-tolerant" OR resilient OR recovery) | 5 | 5 | 0 |
| A31 | (each leg OR per-leg OR leg-wise OR limb-wise OR per-limb OR each limb) AND (failure OR fault OR damage OR "fault-tolerant" OR malfunction OR broken) | 2 | 2 | 1 peripheral (2609.27580 DI-Walker, card G-P6) |
| A32 | ("weight sharing" OR "parameter sharing" OR "shared across legs/limbs/joints" OR "shared network") AND (legged OR quadruped OR hexapod OR locomotion) AND (failure OR fault OR damage OR malfunction OR degradation) | 0 | 0 | 0 |
| A33 | ("morphological symmetry" OR "morphology symmetry" OR "leg symmetry" OR "mirror symmetry") AND (failure OR fault OR damage OR malfunction OR degradation OR impaired) | 13 | 9 | 0 (only 2512.00727 on topic; rest physics/medical) |
| A34 | (quadruped/legged/hexapod/humanoid) AND ("multiple simultaneous" OR "simultaneous failures" OR "multi-joint failure" OR "multiple joint failures" OR "multiple joints fail" OR "arbitrary joint" OR "any joint") AND (failure OR fault OR malfunction) | 0 | 0 | 0 |
| A35 | ("fault-tolerant" OR "fault tolerance") AND "multi-agent reinforcement learning" AND (locomotion OR legged OR joint OR limb OR manipulator) | 1 | 1 | 0 (Kubernetes scheduling) |
| A36 | (legged/quadruped/hexapod/humanoid) AND ("leg damage" OR "limb damage" OR "damaged leg" OR "leg loss" OR "missing leg" OR "amputat" OR "limb loss") AND abs:learning | 7 | 3 | 0 (2604.03397 single-limb fault detection, abstract read; not RL policy) |
| A37 | (legged/quadruped/hexapod) AND (fault OR failure) AND ("graph neural network" OR GNN OR "message passing" OR "modular network" OR "morphology-aware") | 1 | 1 | 0 (quantum) |
| A38 | (actuator OR joint) AND (fault OR failure) AND (unseen OR held-out OR zero-shot) AND (combination OR combinations) AND (legged OR quadruped OR robot) | 7 | 6 | 0 |

Caveat on A-series: arXiv phrase search is exact-string; paraphrases (e.g. "damaged limbs", "broken motors") are not matched. Zero-hit queries therefore only mean "no abstract containing that string", not "no such paper".
arXiv listing HTML pages (arxiv.org/list) were not used; the API worked this session (no 429 on 38 queries at 4 s spacing).

### 1.2 Citation tracking (task 1)

Tools: OpenAlex `filter=cites:` and `referenced_works` (cursor paging); Semantic Scholar Graph API `/citations` and `/references` (limit 500, 4 s spacing; no 429 this session). Two sources per seed, compared by title prefix.

| Seed | OpenAlex id | OA cited_by (reported / retrieved) | S2 citations | OA refs / S2 refs | citer records screened (union) | new relevant citers |
|---|---|---|---|---|---|---|
| ROLT 2507.04039 | W4416749422 | 2 / 2 | 1 | 29 / 29 | 2 | 0 (JAT is the one real citer; the other is a hexapod review) |
| JAT (IJCNN 2026, DOI 10.1109/IJCNN69854.2026.11729603) | W7222987238 | 0 / 0 | 0 | 24 / 0 (S2 does not index it) | 0 | n/a |
| MASA 2306.16316 | W4401413957 | 9 / 9 | 10 | 28 / 33 | 12 | 0 close (see 1.2a) |
| MASQ 2408.13759 | W4402701619 | 12 / 11 | 10 | 49 / 55 | 13 | 0 (all known or off-topic) |
| MASH 2508.10423 | W6948429019 | 7 / 7 | 5 | 46 / 47 | 7 | 0 |
| SGMA 2502.01521 | W4407176190 | 8 / 6 | 6 | 36 / 28 | 7 | 1 peripheral (2609.17404 RFA, card G-P4) |
| CAPABLE 2610.11971 | W7221106443 | 2 / 2 | 2 | 43 / 50 | 2 | 0 (2612.08624 System 0.5: abstract read, VLA low-level changes, not joint faults) |
| Sartoretti 2019 1901.08537 | W2912971983 | 72 / 72 | 69 | 52 / 53 | 77 | 0 close (see 1.2a) |

Note: the MASA seed was resolved through `doi:10.48550/arxiv.2306.16316`; OpenAlex returns it under the title "Learning Continuous Control with Geometric Regularity from Robot Intrinsic Symmetry" (28 refs).
Total citing records screened ~120 (not de-duplicated across seeds; Role-Based Reward Decomposition and the 2024 "Logarithmic Function Matters" paper appear under both MASQ and MASH).
Reference lists screened: 29 + 24 + 33 + 55 + 47 + 28 + 50 + 53 (S2 or OA, the larger of each) = about 320 entries, by title.

1.2a Citers whose abstract was opened (others screened by title only):
- MASA citers: Morphological symmetry-aware generalized policy network (Frontiers Robot AI 2026, W7160997141): abstract: symmetric MDP, single-sided base policy lifted by symmetry operators, symmetric PPO objective; no faults (known as Hakoda 2026). Keep On Going (AAAI 2026): adversarial training for humanoid; no faults. Latent Mixture of Symmetries (NeurIPS 2025): dynamics learning; no.
- MASQ/MASH citers: 2611.25385 (drifting models for high-dim action coordination): abstract only; no legs, no faults. 2603.03768 (human-humanoid transport MARL): no. Role-Based Reward Decomposition (IROS 2026) known S1.
- SGMA citers: ReLimb, 2512.00727, LocoFormer (S2-only), Frontiers 2026 (above), 2505.05287 (bimanual symmetric; not faults), SWAP 2606.19928 (title only), RFA 2609.17404 (card G-P4).
- Sartoretti citers (title screen, 77): the relevant-looking ones are all known (Whitman T-RO 2023; COMPOSER; Multi-Modal Dec-RL lunar; WRC-SARA QPLEX hexapod; Schilling-line). Others: snake/fish/soft robots, MARL communication, unrelated. Abstracts opened for Adaptive Locomotion Control of a Hexapod (Frontiers Neurorobotics 2021, CPG + RL, "Owing to symmetrical structure of the robot, only two parameters need to be learned"; no faults), A general locomotion control framework for multi-legged locomotors (2022; no faults), Soft Actor-Critic blind hexapod (2023; no faults).
- CAPABLE reference list (43/50) items opened as abstracts: Adaptive Compensation for Robotic Joint Failures (2409.14435; known S4), Uncovering Vulnerability of VLA under Joint-Level Physical Faults (2606.10501; known S5), DEFT/"Moving On, Even When You're Broken" (ICRA 2026), Maximizing the Probability of Task Completion for Redundant Robots Experiencing Locked Joint Failures (T-RO 2021; classical planning), Learning estimator-based FTC for manipulators (2025), Towards Fault-tolerant Quadruped Locomotion with RL (IEEE CAI 2024; teacher-student, "generalized to unseen situations"; no sharing).
- JAT reference list (24): includes Shared Modular Policies, MetaMorph, HyperDistill, HeteroMorpheus, ModuMorph (Universal Morphology Control via Contextual Modulation), ROLT, "Meta-RL of Hierarchical Fault-Tolerant Controller for Multiple Leg Failures in Hexapod", "Gait planning ... hexapod with one leg failure", "Hexapod gait adaptation based on CPG in case of limb damage", QPLEX hexapod. All by title.
- Sartoretti reference list (52): includes the ICRA 2018 precursor "Distributed Learning for the Decentralized Control of Articulated Mobile Robots" (W2891052160), "A distributed and morphology-independent strategy for adaptive locomotion in self-reconfigurable modular robots" (2013), "Automated Deep RL Environment for Hardware of a Modular Legged Robot" (2018), "HyperNEAT for locomotion control in modular robots" (2010). Not opened.

### 1.3 OpenAlex topical searches (api.openalex.org/works?search=..., per-page 25, top 25 titles screened)

| # | search string | filter | count | relevant new |
|---|---|---|---|---|
| O1 | modular robot module failure decentralized learning locomotion fault tolerance | from 2005 | 252 | 0 new close; Robust and fault tolerant control of modular and reconfigurable robots (2021 thesis, joint-by-joint distributed control, abstract read; classical, not learning); Enhancing Hardware Fault Tolerance ... RL policy gradient (2407.15283, card G-P5) |
| O2 | self-reconfigurable modular robot reinforcement learning shared module policy failed module | from 2015 | 907 | 0 (Whitman, Huang SMP, COMPOSER, Sartoretti known; Enabling robustness to failure with modular field robots 2024: card G-P10) |
| O3 | permutation invariant policy reinforcement learning robot actuator failure missing inputs robustness | from 2018 | 166 | 0 |
| O4 | sensory substitution attention policy shuffled inputs robustness reinforcement learning | from 2018 | 233 | 0 (Tang & Ha 2021 card G-P11) |
| O5 | multi-agent MuJoCo agent malfunction robustness faulty agent zero-shot | from 2020 | 4 | 0 |
| O6 | multi-agent reinforcement learning robust to agent failure joint failure benchmark continuous control | from 2020 | 32519 | 0 (Robustness of cooperative MARL (2020) etc. are adversarial-attack papers; titles only) |
| O7 | multirotor rotor failure reinforcement learning single policy any rotor symmetric | from 2018 | 118 | 0 |
| O8 | hexacopter octocopter propeller failure deep reinforcement learning policy generalizes failed rotor | from 2018 | 17 | 0 |
| O9 | decentralized leg controllers reinforcement learning legged robot local leg policy | 2015-2020 | 41 | 1 peripheral (Miguel-Blanco & Manoonpong 2020, card G-C2); Schilling IROS 2020 (known) |
| O10 | hexapod decentralized learning leg controller shared weights walking | 2015-2020 | 26 | 0 |
| O11-O17 (Chinese, language:zh) | 四足机器人 关节故障 强化学习; 四足机器人 容错 强化学习; 多智能体强化学习 机器人 腿 智能体; 轮腿机器人 强化学习 故障; 六足机器人 损伤 恢复 强化学习; 足式机器人 对称性 强化学习 参数共享; 足式机器人 电机故障 容错 运动控制 | language:zh | 5258 / 4449 / 371 / 129 / 530 / 3469 / 7020 | 0 of 175 titles: results are unrelated (education, medicine, power-grid fault diagnosis); OpenAlex does not index the CNKI/Wanfang robotics corpus usefully |

### 1.4 OpenReview (api2.openreview.net/notes/search?term=..., no key; source=all; top 25 notes screened per query; response "count" is capped at 10000 so it is not a hit count)

Access result: the search endpoint works without login and returns title, venue, abstract, pdf path for public notes (DBLP-mirrored items included). `notes?forum=...` and `/pdf?id=...` return HTTP 403 ChallengeRequiredError / 403 HTML. Damage-Aware (forum JwpvRd730L): metadata and abstract retrievable through search; PDF `/pdf/4089118d...pdf` 403; attachment 404; full text still NOT obtained.

Queries run (25 notes each): Damage-Aware Quadruped Locomotion pain-inspired; fault-tolerant quadruped locomotion reinforcement learning; legged robot joint failure reinforcement learning; actuator failure legged locomotion policy; motor failure quadruped zero-shot adaptation; wheel-legged robot fault; shared policy across legs quadruped; multi-agent reinforcement learning single quadruped robot legs; morphological symmetry locomotion policy reinforcement learning; equivariant policy legged locomotion; unseen fault combinations robot; limb loss locomotion reinforcement learning; damage recovery legged robot policy; modular policy joint failure morphology universal controller; each leg as an agent multi-agent reinforcement learning locomotion; decentralized per-leg policy legged robot fault; agent malfunction multi-agent robustness MaMuJoCo; robot joint malfunction multi-agent recovery; locked joint failure policy unseen combinations; rotor failure reinforcement learning quadrotor; hexapod damage reinforcement learning leg; joint failure humanoid reinforcement learning; morphology-agnostic policy actuator failure; equivariant policy joint failure; quadruped actuator degradation reinforcement learning; number of fault combinations grows exponentially legged; faulty joints policy transformer legged; joint torque loss legged locomotion reinforcement learning; resilient locomotion hardware faults policy; limb failure quadruped policy single network; motor degradation legged robot robust policy; multi-agent leg coordination quadruped parameter sharing; symmetry data augmentation legged locomotion fault; graph neural network quadruped locomotion joint failure; transformer joint tokens locomotion robot failure; hexapod fault tolerant reinforcement learning; wheeled quadruped locomotion reinforcement learning leg failure.
(37 queries, about 925 note slots; many slots repeat; roughly 40 unique relevant-looking titles.)

Fault/legged items surfaced (venue as shown by OpenReview): Damage-Aware (CoRL 2026 Poster), Contrastive Forward Prediction (CoRL 2025 Poster), FT-WBC (CoRL 2026 Poster + CoRR), MoE-FT (CoRR 2026), UMC (CoRR 2025), TOLEBI (CoRR 2026), Adaptive Gait Timing, Higher-Order Morphology Priors (IROS 2026 BLPC Workshop Spotlight), MASQ (CoRR 2024), Leveraging Symmetry (IROS 2024), Saving the Limping, Towards Fault-tolerant Quadruped (CAI 2024); new to the survey: HAFT (ICLR 2027 submission, card G-P1), Fault-Aware Policy Reuse via Skill Libraries (ICLR 2027 submission, card G-P2), Health-Conditioned VLA (CoRR 2026 / ICRA 2026 workshop, card G-P12), Shared Modular Recurrence in Contextual MDPs (NeurIPS 2026 poster; abstract: universal morphology control, zero-shot on unseen dynamics/kinematics/topologies; no faults in abstract), Hybrid-MASAC hexapod (CoRL 2024; known S1).
No hit for ICML or RSS main-track papers on the topic.
"Untitled" hits were ICLR 2025/2026 reviews; the two inspected (UMC review: "The paper usefully enumerates eight realistic malfunction cases", rating 2) belong to a different paper (UMC), not Damage-Aware.

### 1.5 Web search / fetch (WebSearch tool is US-only; WebFetch; curl)

| # | Query / URL | Engine | result | relevant |
|---|---|---|---|---|
| W1 | "Damage-Aware Quadruped Locomotion" Zero-Shot Adaptation ... Pain-Inspired ... arXiv | web (standard) | paper not indexed outside OpenReview; returned only known arXiv FT papers | 0 |
| W2 | site:openreview.net quadruped joint failure shared policy across legs fault combinations | web | no openreview.net hits; arXiv known set | 0 |
| W3 | fault-tolerant control survey number of possible fault combinations actuator failures combinatorial explosion redundant actuators control allocation | web | led to Verhaegen et al. survey (EPFL copy), Stolte 2103.13671, Blaha 2023 | card G-C1 |
| W4 | Zhang Jiang "Bibliographical review on reconfigurable fault-tolerant control systems" full text pdf | web | bibliographic records only (Annu. Rev. Control 32(2):229-252, 2008; DOI 10.1016/j.arcontrol.2008.03.008); no legal full text | not opened |
| W5-W9 | 多智能体强化学习 四足机器人 容错 腿部故障 参数共享; 对称性 四足机器人 关节故障 强化学习 容错 运动控制; 轮腿机器人 电机失效 强化学习 容错控制; 六足机器人 腿部损伤 强化学习 泛化 容错步态; 腿 参数共享 强化学习 故障 机器人 每条腿 一个智能体 | web (US-only; results all English arXiv/PMC) | 0 Chinese-language documents returned; only known arXiv papers plus 2604.03397 (single-limb fault detection) | 0 |
| W10 | xueshu.baidu.com search (WebFetch and curl) | direct | HTTP 403 | not reachable |
| W11 | www.baidu.com search (curl) | direct | redirect to "安全验证码" captcha page | not reachable |
| W12 | oversea.cnki.net/kns/search (WebFetch) | direct | page content is only "安全验证" | needs verification / likely login |
| W13 | kns.cnki.net search (curl) | direct | connection timeout (000) | not reachable |
| W14 | s.wanfangdata.com.cn/paper (WebFetch) | direct | only site shell/login prompts; results are JS-rendered and not delivered | needs login / browser |
| W15 | bing.com search of Chinese strings (curl, 10 queries incl. site:cnki.net / wanfangdata / xueshu.baidu) | direct | anti-bot degraded output: results unrelated (dictionary, Gmail, e-commerce); 2 queries returned 0 parsed results | no usable result |
| W16 | google.com search (WebFetch) | direct | blocked page | not reachable |

---

## 2. Cards: closest-relevant items found in this pass

No new paper reaches "method overlap + fault" or "M1/M2 + fault". Items are ordered by how close they are.

### G-C2. Miguel-Blanco and Manoonpong, "General Distributed Neural Control and Sensory Adaptation for Self-Organized Locomotion and Fast Adaptation to Damage of Walking Robots"
- Identifier: DOI 10.3389/fncir.2020.00046; URL https://www.frontiersin.org/articles/10.3389/fncir.2020.00046/pdf (opened). Venue: Frontiers in Neural Circuits 14:46, 2020 (published 17 Aug 2020). Platform: simulated 4-, 6-, 8-, 20-legged robots. Reading level: FULL TEXT (pdf converted to text; read the methods, results and keyword-scanned the rest).
- Method (2 lines): each leg is driven by its own identical CPG-based control circuit + forward model + dual-rate online learning of sensory-feedback strength; legs are coupled only through body/foot-load sensing. Not RL, not a trained shared-weight policy; the feedback strengths are adapted separately per leg online.
- Stated motivation (abstract, verbatim): "Walking animals such as invertebrates can effectively perform self-organized and robust locomotion. They can also quickly adapt their gait to deal with injury or damage. Such a complex achievement is mainly performed via coordination between the legs, commonly known as interlimb coordination."
- Faults: leg amputation ("simply performed by lifting it above the ground or keeping it fixed in a certain position"); number simultaneous: randomized number of amputations of arbitrary legs, maximum set to half of the legs ("two for the four-legged robot, three for the six-legged robot, four for the eight-legged robot, and 10 for the 20-legged robot"); 500 tests per robot; no training/test split of fault sets (online adaptation, no offline training on faults); motor-level faults not covered.
- Sharing/symmetry device (Section 2, Fig. 1 caption): "In this setup, each leg is driven by one control system (i.e., one neural CPG-based control circuit, one forward model, and one dual rate learning mechanism)." and "This is a distributed and decoupled control structure where each leg is driven by one control system and there is no coupling between the control systems."
- Number-of-configurations sentence (Results, second scenario): "The variance of the results is higher than in the first experiment due to the large number of configurations formed by the amputations." (used to explain variance, not as motivation)
- Tags: method overlap = partial (replicated identical per-leg controller; no shared learned weights across legs, no leg-frame observation transform; each leg's learned feedback strengths adapt separately). M1 = no (the quoted sentence is an explanation of variance). M2 = no. problem overlap = partial (multi-leg loss, up to 2 of 4 on the quadruped; leg-level not motor-level; no wheels).

### G-C1. Verhaegen, Kanev, Hallouzi, Jones, Maciejowski, Smail, "Fault Tolerant Flight Control - A Survey" (chapter 2 of a Springer volume, 2010)
- Identifier: copy at https://infoscience.epfl.ch/record/169771/files/2010_Garteur.pdf (file name "2010_Garteur.pdf"; the DOI/book title are not printed in the text I extracted, so volume/ISBN not confirmed). Reading level: FULL TEXT (pdf to text; searched the whole text, read section 2.6.2 passages).
- Statement (section 2.6.2.1, end of the Multiple Model Switching and Tuning subsection, verbatim): "For systems with relatively few and well understood failure modes, multiple model switching and tuning has advantages in being fast and provably stable. However, the main limitation is that there may be failure scenarios that were not modelled, which would likely be the case for multiple or structural failures. A severe limitation for larger systems is that the number of models required increases exponentially with the number of simultaneous failures considered."
- Also (section 2.6.2 intro): "In the first two cases all expected failure scenarios are enumerated during a Failure Modes and Effects Analysis (FMEA) and fault models constructed which cover each situation."
- Platform: aircraft (control surfaces); not legged. Faults: actuator failures, multiple simultaneous. Sharing: none.
- Tags: M1-type statement in classical control (enumeration of failure scenarios grows exponentially with number of simultaneous failures) = yes for the problem statement, in a non-learning, non-legged field. Method overlap = no.

Other classical sources checked for such a statement by keyword scan of the full text (combinat*, exponential, enumerat*, "all possible", "number of faults/failures", explos*): Stolte et al., "Actuator Fault-Tolerant Vehicle Motion Control: A Survey" (arXiv 2103.13671; no such statement found), Review on Fault Diagnosis and FTC for Robotic Manipulators (arXiv 2402.02980; no such statement; it states one dual-NN work "enabling control even when up to three axes fail simultaneously... the first study to demonstrate FTC capability in case multiple axes failure"), Blaha et al., "A Survey of Optimal Control Allocation for Aerial Vehicle Control" (Actuators 12(7):282, 2023, mdpi pdf; no such statement; allocation is described as re-solving with changed effectiveness, not enumerating). Ren et al. backstepping survey (arXiv 2305.02066), section not recorded: "the model-based redundancy approach for fault-tolerant control is based on a bank of residual signals generated by multiple online monitoring modules running in parallel with specific possible failures. If the failures are not contained in the bank, the performance is unreliable."
Not opened (no legal full text found): Zhang and Jiang 2008 (Annu. Rev. Control), Johansen and Fossen 2013 (Automatica, control allocation survey).

---

## 3. Cards: peripheral items (one block each; none close)

Format: id | venue/year | platform | reading level | method | stated motivation (verbatim) | faults | sharing device | tags.

G-P1. HAFT: History-Aware Flow Policy for Torque-Degraded Quadrupedal Locomotion | OpenReview id 0v4s00VQIr, ICLR 2027 Conference Submission (anonymous, under review) | quadruped | ABSTRACT ONLY (OpenReview search API) | history-conditioned flow-matching policy that infers latent actuator effectiveness | "Actuator degradation violates this assumption by reducing joint-level actuator effectiveness, thereby altering the closed-loop dynamics and compromising coordinated whole-body locomotion." | "diverse actuator degradation patterns and severities" (counts not stated in abstract) | none stated | method overlap no; M1 no; M2 no; problem overlap partial (actuator degradation, quadruped).

G-P2. Fault-Aware Policy Reuse via Skill Libraries for Adaptive Robot Learning | OpenReview vcDfr1FrNk, ICLR 2027 Conference Submission | Franka Panda 7-DOF, MuJoCo | ABSTRACT ONLY | library of lightweight fault-indexed policies; reuse if fault known, initialise adaptation if unseen | "Existing fault-tolerant approaches either require fault-specific engineering or training a single monolithic policy to generalize across diverse changes in robot dynamics." and "policies indexed by the affected joint and fault severity"; claims "improves adaptation sample efficiency" | one joint x severity; unseen faults handled by adaptation | none (indexing per joint/severity) | method overlap no; M1 partial-adjacent (diverse fault changes vs monolithic policy, no counting statement in abstract); M2 partial-adjacent (sample efficiency of adaptation, not of sharing); problem overlap no (manipulator).

G-P3. Kin-Pi: Physics-Normalized Policies for Zero-Shot Humanoid Control | arXiv 2612.18220 (2026-12-11) | humanoids in MuJoCo, 28 bodies | FULL TEXT (pdf to text, keyword-scanned and read the sections around "joint locking") | one transformer with exact joint-axis sign symmetry and kinematic-tree attention; random joint locking | abstract: "kinematic-tree attention with random joint locking" | joint locking is a device to emulate fewer-DoF robots: "H2 (Tree attention and joint locking): Tree biases and random upper-body locking preserve control on fewer-DoF robots"; not a fault study | sign-symmetry of joint axes (exact), tree attention | method overlap partial-weak (symmetry built in; cross-embodiment); M1/M2 no; problem overlap no.

G-P4. Residual Fault Adaptation for Dexterous In-Hand Manipulation Under Runtime Joint Faults | arXiv 2609.17404 (2026-09-15); OpenAlex lists it as citing SGMA | dexterous hand | ABSTRACT ONLY | frozen healthy teacher + recurrent residual policy | "fault-injection domain randomization (FIDR) varies the fault mode, affected joint, severity, and onset time, while adaptive sampling increases the frequency of fault modes associated with lower recent performance" | runtime joint faults, single-joint implied (not stated) | none stated; what it says about SGMA not read | method overlap no; M1 no; M2 no; problem overlap no (hand).

G-P5. Enhancing Hardware Fault Tolerance in Machines with Reinforcement Learning Policy Gradient Algorithms | arXiv 2407.15283 (2024) | Gymnasium Ant-v5 and FetchReachDense-v3 | ABSTRACT ONLY (OpenAlex) | PPO vs SAC with four knowledge-transfer strategies after a fault | "Conventional fault-tolerant design duplicates hardware and reroutes control logic; reinforcement learning (RL) offers a learning-based alternative." | "rapid, fault-specific recovery"; fault types/counts not in abstract | none | all tags no.

G-P6. Action-Directed Information for Distributed Control and Agentic Interaction | arXiv 2609.27580 (2026-09-23) | 2-D four-limb embodied plant "DI-Walker", frozen Cross-Entropy-Method policies | ABSTRACT ONLY | compares each limb using own realized-force sensor vs peers' | "Under limb loss, limb slip, and weak central-control dropout, Peer-Sensor has lower late tracking error in several conditions." ... "under compound failure" | limb loss, slip, dropout; counts not in abstract | sharing not stated | method overlap no/unknown; problem partial (multi-limb failure, toy plant).

G-P7. Learning-Based Passive Fault-Tolerant Control of a Quadrotor with Rotor Failure | arXiv 2503.02649 (2025-03-04) | quadrotor, sim + real | ABSTRACT ONLY | Selector-Controller network, RL + BC + supervised | "handling arbitrary single-rotor failures ... Unlike existing methods that treat rotor faults as disturbances and rely on a single controller for multiple fault scenarios" | one rotor, arbitrary which; fault-free to total loss | none stated | method overlap no; M1 no; problem overlap partial-aerial.

G-P8. RL-based Fault-Tolerant Control for Quadrotor with Online Transformer Adaptation | arXiv 2505.08223 | PyBullet quadrotor | ABSTRACT ONLY | transformer infers latent for adaptation | "most previous approaches require prior knowledge of the multirotor model or struggle to adapt to new configurations" | loss-of-effectiveness actuator faults | none | all no.

G-P9. TransforMARS | arXiv 2509.14025 | modular aerial robot | ABSTRACT ONLY | planning/reconfiguration (not RL) | "transforms arbitrarily shaped MARS under multiple rotor and unit faults" | multiple rotor/unit faults | module structure | method no (planning); problem partial (modular + multiple faults, aerial).

G-P10. Enabling robustness to failure with modular field robots | Frontiers Robot. AI 2024, DOI 10.3389/frobt.2024.1225297 | modular reconfigurable field robots, Gazebo + field | ABSTRACT ONLY | switch locomotion style/eject failed modules | "Actuator failure on a remotely deployed robot results in decreased efficiency or even renders it inoperable." | actuator failure | modular architecture (no learned policy) | all no.

G-P11. The Sensory Neuron as a Transformer: Permutation-Invariant Neural Networks for RL | arXiv 2109.02869, NeurIPS 2021 | Atari/CarRacing/Ant-style tasks | ABSTRACT ONLY | each sensory input fed to identical network + attention | "the system can still perform its task even if the ordering of its inputs is randomly permuted several times during an episode" | input permutation, not failure | identical per-input networks | method partial for the sharing device; faults no.

G-P12. Health-Conditioned Vision-Language-Action Models for Malfunction-Aware Robot Control | OpenReview 7oJ9p4vA8N, CoRR 2026 / ICRA 2026 workshop | LIBERO manipulation | ABSTRACT ONLY | health vector input to VLA-Adapter | "most robots face physical degradations in various ways such as joint degradation, actuator failure, or weak gripper" | "different configurations of degraded joints" | none | all no.

G-P13. Damage-Aware Quadruped Locomotion: Zero-Shot Adaptation to Motor Failures via Pain-Inspired RL | OpenReview JwpvRd730L, CoRL 2026 Poster | Isaac Gym + real quadruped | ABSTRACT ONLY (full text still blocked, see 1.4) | pain-inspired reward + "ontology-sense module" exposing actuator-health cues + failure-probability curriculum | "Traditional fault-tolerant control methods typically rely on explicit fault detection or handcrafted recovery strategies, which limit their responsiveness and generalization." | "weakened-motor and locked-joint faults"; numbers not in abstract | none stated | method no; M1 no; M2 no; problem overlap partial (sudden motor failures, quadruped).

G-P14. Shared Modular Recurrence in Contextual MDPs for Universal Morphology Control | OpenReview Gegwgu6VmY, NeurIPS 2026 poster (also As9P6tWReA, CoRR 2025 version "Modular Recurrence in Contextual MDPs ...") | MuJoCo robots | ABSTRACT ONLY | transformer with shared modular recurrence | "A universal controller for any robot morphology would greatly improve computational and data efficiency." | none | shared across modules | method overlap partial (shared modular), M2-style wording (data efficiency) for multi-morphology; faults no.

G-P15. Multi-Modal Decentralized RL for Modular Reconfigurable Lunar Robots | arXiv 2510.20347 (known from S1/S4; abstract re-read) | wheel + 7-DoF limb modules | ABSTRACT ONLY | each module learns its own policy | "the combinatorial growth of morphologies hinders unified control" | no faults | per-module policies | M1-wording for morphology count, not faults.

(Not repeated here because already carded: Contrastive Forward Prediction CoRL 2025 (abstract this pass: "robots can adapt to locked joints without prior training ... universal applicability to both quadruped and hexapod"), Hybrid-MASAC hexapod CoRL 2024 ("treating each leg of the hexapod robot as an individual agent"; free-gait planning, no faults), QPLEX hexapod WRC-SARA 2024, DEFT, Adaptive Compensation 2409.14435 (full-text keyword scan: "trained under various joint failure conditions and tested in both seen and unseen scenarios", one nonfunctional joint, Franka), HeteroMorpheus/ModuMorph/HyperDistill titles.)

---

## 4. Direct answers per task

1. Forward citations and references: done for all 8 seeds, both OpenAlex and Semantic Scholar (see 1.2). No citing or cited work found that adds a per-limb-shared policy to actuator/joint/leg faults beyond the known set. JAT has 0 citers and is not indexed by Semantic Scholar; its reference list (24) came from OpenAlex only. ROLT's only citers are JAT and a hexapod review.
2. arXiv sweep: 38 API queries (1.1). Wheel-legged AND fault/failure/damage: 8 total hits, ReLimb the only on-topic one. No new close paper appeared in 2024-01..2026-12-14 for the four required query families.
3. OpenReview: search API usable without login (1.4); 37 queries. Damage-Aware full text still not obtainable (forum API 403 challenge, pdf 403, attachment 404). Abstract only (card G-P13). Two ICLR 2027 submissions (HAFT, Skill Library) are new to the survey; neither has limb-level sharing in its abstract.
4. (i) Found: Verhaegen et al. statement that the number of models "increases exponentially with the number of simultaneous failures considered" (G-C1); three other open surveys had no such statement; two classic surveys paywalled. (ii) Modular robots: no shared-module-policy-under-module-failure RL paper found; items are G-P9, G-P10, G-P15, plus the 2021 modular FTC control thesis. (iii) Permutation-invariant/sensory-substitution: G-P11 tests input shuffling only; no actuator-failure test found in abstracts. (iv) Multi-agent MuJoCo-style malfunction benchmarks: only the already known Findik/Relational Q-functionals and Collaborative Adaptation (2407.19128/2407.19144); nothing new. (v) Multirotor: G-P7, G-P8, G-P9; none with symmetric/shared structure in the abstract. (vi) 2015-2019 decentralised leg controllers: Sartoretti ICRA 2018/T-RO 2019 (known), Schilling 2020 (known); in OpenAlex 2015-2020 no additional learning-based per-leg controller with faults beyond G-C2 (non-RL).
5. Chinese-language: nothing retrievable; see 1.5 W5-W16 and section 7.

## 5. What was not covered / access status (facts)
- Not reachable without login/captcha/browser: Baidu Xueshu (403), Baidu web (captcha), CNKI overseas (verification page), CNKI kns (timeout), Wanfang (JS shell), Bing via script (anti-bot output), Google (blocked). The WebSearch tool is US-only and returned only English documents for 5 Chinese queries.
- Not opened (paywall or blocked): Damage-Aware full text; JAT (IEEE) full text; Zhang and Jiang 2008; Johansen and Fossen 2013; Springer/IEEE items listed in S5 section 7.
- Abstract-only items are marked per card; no negative claim in this file rests on an abstract-only reading except where written "abstract only".
- arXiv phrase queries are exact-string; zero-hit queries are not evidence of absence.
- OpenAlex cited_by for 2026-10..12 papers may lag (SGMA reported 8, retrieved 6; MASQ reported 12, retrieved 11).
- Semantic Scholar: 0 results for JAT (not indexed).
- Hybrid arXiv listing HTML pages not used.
