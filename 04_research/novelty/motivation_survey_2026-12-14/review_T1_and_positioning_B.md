# Review B: T1 result and positioning draft (2026-12-15)

Referee B, independent. Nothing was run; this is the only file written.

Read: main record `D:\LYY\Graduation_Project\05_experiments\capability_map\cause_analysis_2026-12-07.CN.md` section 7.76 with both addenda (lines 12042-12192, in full); report `D:\LYY\Graduation_Project\06_reports\2026-12-15_innovation_motivation_report.CN.md` sections 5, 6, 7 (lines 596-810, in full); `synthesis_v3.CN.md` section 12.2 rule lines (499-503) and the lines on AcL (236, 316-319, 423). No paper was opened; every literature statement below is taken from the synthesis as reviewed. "Record" = the main record; "report" = the 12-15 report.

Abbreviations: PHC = plain network; MSYM = plain network made exactly left-right symmetric by action-level mirror averaging; LSC = leg-shared network; (b) = LSC minus the better of {PHC, MSYM}.

**Verdict.** The rule was applied correctly and "positive, provisional on one seed" is the right label. The size is overstated (it is 0.06-0.10, not "about 0.10"), the k3 gap is shrinking with training, and the reading rule for the seed-2 replications that are already running has not been written. Three blocking items (B1-B3) concern the evidence, four (B4-B7) concern the draft text in report section 7 and section 5.

---

## 1. Question 1: the rule, the stand-in, the parameter difference

### 1.1 Application of the rule: correct

Checked line by line against record 7.76 item 6 (rule) and addendum 2 (result):

| Rule item | Record | Check |
|---|---|---|
| Decision classes k2, k3 | used | ok |
| Bound max(0.05, shared seed difference at 10000) | seed 2 minus seed 1 at 10000: k2 -0.041, k3 -0.017 (7.76 item 1) -> 0.05 / 0.05 | ok |
| Better arm per class | MSYM on both (0.739 > 0.611; 0.443 > 0.284) | ok |
| (b) | k2 0.839 - 0.739 = +0.100; k3 0.540 - 0.443 = +0.097; both > 0.05 | ok -> positive |
| Validity | health checks passed; none 0.979 vs 0.968 | ok |
| Late start | 7500 -> 10000: k2 +0.014, k3 +0.018, both <= 0.02 -> stop at 10000 | ok |

Report section 6.2-6.4 reproduces this without error.

### 1.2 What the label hides (to be stated next to it)

1. **Size.** The rule was evaluated with shared seed 1, which is the higher of the two shared seeds on every class. With seed 2 the same difference is k2 +0.059, k3 +0.080 (record addendum 2; report 6.4). The honest figure is "0.06-0.10 depending on the shared seed; mean of the two seeds +0.080 / +0.089". Report 6.4 "剩下约 0.10" and the task description "~0.10" use the favourable seed. The decomposition table (0.227 = 0.128 + 0.100) has the same problem.
2. **Strength.** The bound I approved (0.05) rests on one seed difference of one arm. If 0.041 is taken as a rough single-run spread at k2, the difference of two single runs has a spread of the same order as the bound itself; +0.100 is then about two such spreads and +0.059 about one and a half. The rule is passed; the evidence is modest. This is what "provisional" must mean in the report, and it is my own rule's limitation.
3. **The k3 gap is shrinking with training.** LSC seed 1 minus MSYM: at 5000, k2 0.792 - 0.691 = +0.101, k3 0.504 - 0.362 = +0.142; at 10000, k2 +0.100, k3 +0.097 (LSC 5000 values from record lines 10970-10971, MSYM from addendum 2). MSYM gained +0.081 on k3 between 5000 and 10000 while LSC gained +0.036. The late-start rule (0.02 per 2500) did not trigger, but 0.018 was just under it. Whether (b) on k3 survives at the project's fixed budget of 23500 is open. The record and report do not show this comparison; report 6.5 should.
4. **The "symmetry part" (MSYM - PHC = 0.128 / 0.159) is measured on a one-sided dev set.** The dev set contains left-side representatives only (record 7.76 item 3: "357 个类里 350 个的左右镜像不在开发集里"), and the plain network is not left-right symmetric (mirror-pair gap up to 0.144 at 9999, same item). So PHC's dev numbers are for one side; the average over both sides may be higher or lower. This biases the first term of the decomposition, not (b) (MSYM and LSC are symmetric). The A3 mirror evaluation (record 7.76 item 4, 8 blocks queued) is what fixes it; until then the split percentages (56-62 %, report 6.4) are not reportable.

### 1.3 Is action-level mirror averaging a fair and strong enough stand-in?

Yes for the purpose of the rule; no further symmetry arm is required, with two disclosures.

- It is exact by construction and unit-tested (record 7.76 item 6: error 3.8e-6 with trained weights; switch-off equals the plain network bit for bit; same parameter count 1,391,005). It follows the mirror-averaging construction the synthesis attributes to ReLimb (v3 section 3.2 as reviewed), with sigma tying.
- The two softer variants already exist in the same trainer and both are below MSYM at 5000: augmentation R18AUG .639 / .382 (k1/k2), mirror loss R18MML .803 / .549 / .263 (k1/k2/k3), MSYM .889 / .691 / .362 (record 7.73 addendum 3; 7.76 addendum 2). So MSYM is the strongest of the three symmetry treatments we have. A table for a paper should list all three, with the note already in the record that the augmentation arm was still rising at 5000 and was not continued; do not write "augmentation is worse".
- Disclosures: (i) the critic is not symmetrised in MSYM (record 7.76 item 6); LSC uses the same plain critic, so the comparison is even, but say it. (ii) Hard-wired equivariant networks (the synthesis lists such baselines under Hakoda and MS-PPO) were not tried; state as a limitation, not as a required arm.
- One fairness question the record does not answer and a referee will ask: on which architecture were the shared trainer settings (learning-rate schedule, entropy, clipping, network widths) chosen? If they were selected while developing the shared network, both plain arms are at a disadvantage. State the provenance in one sentence; no run needed unless the answer is "tuned on the shared network only".

### 1.4 The 5 % actor-parameter difference

Not a confound that needs a control run for the provisional statement. Actor 208,260 vs 198,032 (record 7.76 item 2); everything else identical; the two actors are different shapes (84 -> 4 called four times vs 61 -> 16), so "equal parameters" cannot be made exact anyway, and MSYM uses two passes of the full plain actor. Report both counts and the update-time figures (0.317 vs 0.334 s; MSYM 0.282 s in smoke, record addendum 1) side by side. Correct the group-meeting statement "not more parameters" (report 6.6 already does). If an external reviewer insists, one plain MSYM run with hidden width raised to match is the answer; lowest priority.

---

## 2. Question 2: minimum additional evidence, prioritised

| Priority | Item | Status | What it allows us to write |
|---|---|---|---|
| **1 (blocking, no compute)** | **Write the reading rule for the seed-2 replications before their 10000 readings exist** (they started 12:55, record addendum 2). Proposed text in 2.1 below | not written | Without it the two-seed result is post hoc |
| 2 | PHC seed 2 and MSYM seed 2 to 10000 | running | With the rule of 2.1 passed: "at 10000 iterations the leg-shared policy exceeds an exactly left-right-symmetric plain network by X (k2) and Y (k3), two seeds per arm". Still nothing about the final budget or about the cause |
| **3 (blocking for a paper sentence)** | **MSYM uninterrupted to 23500**, read at 14500 / 19000 / 23499 against LSC seed 1 (14499) and seed 2 (14500 / 19000 / 23499, already in record addendum 2) and R18LSCX | not planned (MSYM seed 1 was stopped at 10000; seed 2 is capped at 14500) | "(b) holds at the final budget" or "the symmetric plain network catches up by N iterations". Needed because the better-of arm is MSYM, not PHC, and the k3 gap is closing (1.2 item 3). About 21 h on one slot; MSYM's extra forward pass may add time |
| 4 | PHC uninterrupted to 23500 | queued (record addendum 2) | The words "ceiling" / "catches up" relative to the plain network, and C1's capability map at the final budget. It does **not** settle (b). If only one slot is free, item 3 goes first |
| 5 | Z6: unit test of exact left-right equivariance of the shared actor (same test as `ut_msym.py`), plus the remaining A3 blocks | Z6 not done (report 6.5); A3 queued | "exactly left-right equivariant" for LSC; a both-sides figure for PHC, hence a reportable symmetry share |
| 6 | Ablations of the residual, 10000 iterations each, one seed first: (i) front and rear legs with separate weights, each still mirror-tied and in the leg frame (isolates front-rear weight tying); (ii) shared weights without leg-frame re-expression (v3 T4 first half); (iii) no front/rear flag (v3 T4 second half) | not planned | Attribution: until at least (i) and (ii) exist, the only permitted sentence is "a residual beyond exact left-right symmetry, not attributed". With them: "the residual is / is not due to front-rear weight tying / the leg frame" |
| 7 | Third seed per arm | only if item 2 comes out undetermined; needs the user's consent | Resolves an undetermined two-seed reading |
| 8 | Width-matched MSYM | optional | Removes the 5 % remark |

Items 2, 3 and 5 are the minimum before the gain may be stated in a paper at all. Item 6 is the minimum before it may be explained.

### 2.1 Proposed reading rule for the two-seed result (to be copied into the record now)

1. Classes k2 and k3, read point 10000 (PHC 9999), as before.
2. For each arm take the mean of its two seeds. Better arm = larger of the PHC mean and the MSYM mean, per class. (b)2 = LSC mean minus that mean.
3. Spread: s = square root of the mean, over the three arms, of (seed 1 - seed 2)^2 / 2, per class. With two seeds per arm, s is also the standard error of the difference of two arm means.
4. Positive: (b)2 > max(0.05, 2 s) on both classes **and** all four cross pairings (each LSC seed minus each seed of the better arm) are > 0 on both classes. Not a contribution: |(b)2| <= max(0.05, 2 s) on both. Negative: (b)2 < -max(0.05, 2 s) on either. Otherwise undetermined, reported as such; the only follow-up is a third seed per arm, with the user's consent.
5. Validity and late-start rules for MSYM seed 2 unchanged. If MSYM seed 2 continues to 14500 under the late-start rule while seed 1 stopped at 10000, the two-seed reading is still taken at 10000, and the 14500 reading is reported separately.

---

## 3. Question 3: the draft in report section 7.4-7.5

### 3.1 Motivation sentences

| # | Draft | Objection | Reword |
|---|---|---|---|
| M1 | "...逐个组合训练专家或老师无法扩展（引 MoE-FT、AcL）" | AcL has not been independently verified (v3 section 10, line 423; report line 826 says so itself). MoE-FT supports the sentence per the verified quote in v3 section 6 S3 | Cite MoE-FT only until AcL is opened and checked. Keep "2516 combinations, 1276 up to mirror" |
| M2 | "已有的故障研究多限于单个关节、同一条腿或测试时才出现的故障，多电机同时失效下的系统评测较少" | **Contradicted by the reviewed synthesis.** v3 section 6 S3 lists multi-actuator simultaneous degradation as existing: UMC, Joint-Health-Aware (1-8), ARER (up to 6), DEFT (1-7), Higher-Order (2, held-out pairs), and ReLimb on a 16-motor wheeled-legged robot. It is also a "few have done" sentence, which report 7.6 forbids until JAT and IEEE Xplore are done | "Multi-actuator faults have been studied with torque limits, locked joints, faults fixed per episode, or limb-level damage units (list). What differs here is the fault unit and protocol: any subset of 1-4 of 16 actuators losing all torque while driving, scored per fault count over mirror classes." No frequency word |
| M3 | "四条腿结构相同，可以用权重绑定的按腿共享策略..." | "结构相同" hides that front and rear are not equivalent (record 7.76 item 5: the front-back map fails even when healthy; 1-bit flag) | "The four legs are mechanically identical but mounted differently front and rear; a weight-tied leg policy with leg-frame observations (prior work: MASA) uses the first fact and needs a flag for the second" |
| M4 | "但共享是否有益...在文献中有相反的结果（Higher-Order 对 CAPABLE、COMPOSER），需要把左右对称的收益与其余部分分开测量" | "相反" overstates: the three differ in platform, sharing unit and fault count (v3 section 3.2), and Higher-Order is a workshop paper (v1 section 11.1 #8). And the need for the split does not follow from that disagreement; it follows from the fact that exact symmetry on a plain network already yields a gain (ReLimb per v3; our MSYM) | "Reported comparisons of shared and monolithic policies under faults disagree and are not on like settings; and left-right symmetry alone, imposed on a monolithic network, is already known to help. How much a leg-shared policy adds beyond that symmetry has not, within the searched scope, been measured" (last clause only after the two literature holes are closed) |

### 3.2 Contribution points

| # | Draft | Objection | Reword / condition |
|---|---|---|---|
| C1 | "问题设定...并给出 2516 种组合的系统评测" | (a) No evaluation of 2516 combinations exists: the dev set is 357 mirror classes (8 + 49 + 150 + 150), the test set 244, and 459 k4 classes are unused (record lines 8116-8119). (b) Contradicts report 7.3 and v3 section 6 S3: "S3 单独不是贡献" | Not a contribution point. Fold into the setup: "evaluation protocol: stratified sample of N of 1276 mirror classes, fault at second 5, strict continue criterion". It becomes a (minor) contribution only if the protocol and class lists are released |
| C2 | "三种网络同预算对比，把增益拆成两部分（0.227 = 0.128 + 0.100）" | Single favourable seed (1.2 item 1); the split's first term is one-sided (1.2 item 4); "同预算" is 10000 iterations, not the fixed budget | State as a range and a read point: "at 10000 iterations, 0.06-0.10 beyond exact left-right symmetry (one seed per plain arm, provisional)". Number enters a paper only after section 2 items 2, 3, 5 |
| C3 | "边界：跨腿复用在哪里有效、在哪里失效（前→后迁移是反面结果，坏 4 个仍低）" | "在哪里有效" drops the "是否" that v3 S2 and report 7.2 require. The front-to-rear result is old condition, single seed, a specialist (record lines 3336-3339); report 7.6 itself forbids conclusion sentences on such evidence. The A2 breakdown is descriptive with bucket noise up to 0.07 (record 7.76 item 3) | At present C3 has no paper-grade evidence. Either run the front-to-rear hold-out on the current base (v3 T3) or reduce C3 to one limitation sentence: "four simultaneous failures remain mostly unsolved (0.26-0.28)" |
| Method note | "与 MASA 的差别：...1-4 个电机力矩丢失对无故障" | That is a difference of problem, not of method | List only method differences (four leg modules, front/rear flag, single-agent PPO); put the fault setting under the problem |

### 3.3 Is "measurement and boundary" enough for RA-L / IROS?

My assessment, as a referee would score it: **not for RA-L; borderline at best for IROS**, even after multi-seed and ablations. Reasons, all from our own files: the architecture is prior work (v3 section 1.1); the problem setting is not an independent contribution (v3 S3); the measured residual is 0.06-0.10 on one simulated platform on flat ground (report 6.5) and currently unattributed; the boundary part has no evidence on the current base; and the absolute level at k3-k4 is 0.54 / 0.26. It is sufficient as a thesis chapter. This is a judgement about venues, not a measured fact.

What kind of added method would be defensible. I do not design it; the constraints that follow from the record are:

1. It must act where the measured boundary is: k3-k4, or front-to-rear reuse. A method that raises k1-k2 further does not answer the boundary.
2. It must not be per-combination (M1 is our own motivation), and its cost must be stated per taught item.
3. It must be compared at equal total budget against the leg-shared base simply trained longer (plan item 17), and against MSYM where the claim is about structure.
4. The project already holds one line that meets 1 and 2 and is absent from report section 7: guided training from a small number of specialists under a gradient-ratio cap, with coverage measured as closure against the number of teachers (plan items 9-17; record sections 7.58-7.62). Its present numbers are from the old base and are "direction-credible, not paper numbers" (plan item 22), so it would have to be re-established on the fixed-budget base (the centering experiment already planned). Report section 7.5 should list it as a route, with that caveat, instead of presenting only measurement routes.
5. A front-rear method (anything replacing the 1-bit flag) has, today, no supporting measurement on the current base; ablation (i) of section 2 item 6 is the precondition for proposing one.

### 3.4 Routes A/B/C (report 7.5)

- Route A: "最不容易被推翻" is fair, but add "and by itself probably not enough for RA-L" (3.3).
- Route B: correctly says the evidence is negative or missing.
- Route C: the listed risks are correct. Add that both referees ruled the multi-agent label out of title, abstract and contributions (v3 section 1.4); the route is a decision against a reviewed ruling, which the advisor is entitled to take but should see stated.
- Missing route: the teacher-coverage method line (3.3 item 4).

---

## 4. Question 4: report section 5 against the reviewed synthesis

| Report | Statement | Problem | Fix |
|---|---|---|---|
| 5.2, row "我们的证据", **"支持"** | "每种坏 4 个的组合期望只练到约 56 次...在这种地方共用网络高 +0.151" offered as support for the combinatorial-explosion motivation | Misstated. In v3 section 2.3 item 3 the same facts are stated neutrally (both networks must generalise; the shared one does better but stays at 0.26), and v3 section 1.2 says the explosion is not to be used to explain the gain. The numbers also run the other way: the gain is larger where exposure is larger (k2 +0.227 with about 2,100 episodes per combination, k3 +0.256 with about 180) than at k4 (+0.151 with about 56) (record 7.76 items 2 and 5), and more than half of the gain is obtained by MSYM without any sharing (report 6.4) | Delete the word "支持"; keep the facts under "neutral"; add the exposure-versus-gain observation |
| 5.2, "协调者建议的写法" | "（引 MoE-FT、AcL）" | AcL unverified (3.1 M1) | MoE-FT only until verified |
| 5.1, "备选" | "如果老师更倾向多智能体讲法，也是可以的" | Softer than the reviewed ruling (v3 section 1.4: not in title, abstract, contribution list, method name) | Keep the option but state that it departs from the ruling of both referees and what it costs |
| 5.4, "协调者建议" | "贡献 = 问题设定与测量 + 边界" | v3 section 6 S3: the problem setting alone is not a contribution; ReLimb, UMC, JHA precede | "Contribution = measurement (and boundary, once it has evidence); the problem setting is the frame" |
| 5.3, "我们的证据" | "坏 2 个 +0.23、坏 3 个 +0.26"; "共用网络 2 个种子" | Correct for seed 1 against PHC. With seed 2 the 10000 differences are +0.187 / +0.239 (0.798 - 0.611; 0.523 - 0.284, record 7.76 items 1-2). Give both | Add the seed-2 figures |
| 5.3, "备注" | "现有结论已能支持" "同等训练量下效果更好" | Acceptable only with "at 10000 iterations, against a plain network"; against the symmetric plain network the figure is 0.06-0.10 and its persistence is open (1.2 item 3) | Add that clause |
| 5.2, 5.3 literature rows | lists of precedents | Agree with v3 as reviewed; not re-checked against papers | none |

Section 6 of the report agrees with the record on every number I checked (6.3, 6.4, 6.6). Two omissions: the shrinking k3 gap (1.2 item 3) and the one-sided dev set behind the split (1.2 item 4).

---

## 5. Blocking list

- **B1.** Write the two-seed reading rule (2.1) into the record before the seed-2 readings at 10000 exist.
- **B2.** No paper sentence on a gain "beyond mirror symmetry" until MSYM has been run uninterrupted to the fixed budget and read against LSC there (section 2 item 3); the k3 gap fell from 0.142 to 0.097 between 5000 and 10000.
- **B3.** Replace "about 0.10" and the split "0.227 = 0.128 + 0.100" by the two-seed range (0.06-0.10) everywhere; do not report symmetry-share percentages until the plain network has a both-sides reading (A3).
- **B4.** Motivation sentence 2 contradicts the reviewed synthesis and is a "few have done" sentence; reword as in 3.1.
- **B5.** Contribution 1: there is no evaluation of 2516 combinations, and the problem setting is not a contribution by the synthesis's own ruling; contribution 3 has no evidence on the current base.
- **B6.** Report 5.2 presents the k4 exposure figures as support for the combinatorial-explosion motivation; remove.
- **B7.** AcL may not be cited until verified.

Not blocking: parameter difference (report both), additional symmetry variants (not needed), venue judgement (3.3), missing method route in 7.5 (3.4).
