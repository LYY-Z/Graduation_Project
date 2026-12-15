# Adversarial review A of `synthesis_v1.CN.md` (2026-12-14)

Role: sceptical RA-L / IROS reviewer and auditor of the prior-art synthesis. I did not take the document's conclusions as given.
Read: synthesis_v1.CN.md (all), verify_V1 (§0–§6), verify_V2 (§0–§11, §16–§19), raw_G1 (all), review_protocol_r1.md, 00_main.CN.md §0–§8, raw_S2 B9–C5.
Current position under review = synthesis + all §11 corrections + the scribe's proposed categories (as instructed).
Own evidence taken from the brief: plain vs shared at k = 1/2/3/4 failures 0.86/0.61/0.28/0.11 → 0.95/0.84/0.54/0.26; no fault 0.97 vs 0.97; single seed; one second-seed point at 5000 iterations differs by ≤ 0.047; mirror test on a plain network; negative results (no measurable sharing across combinations; k = 4 stays low).

Verdict in one paragraph: no single paper kills the work. But **the contribution, as currently framed (M1 combinatorial explosion + M2 training efficiency + "multi-agent"), would be rejected.** M2 and the multi-agent reading are prior art (MASA, MASQ, MASH, Sartoretti). M1 is prior art as a statement (Verhaegen, DEFT, ARER). More importantly, M1 is not logically connected to leg sharing: the only exact compression leg sharing gives is the left–right mirror, which roughly halves 2516 to 1276 classes, and ReLimb already gets that same compression with a whole-body MLP. The most serious problem is a missing baseline, not a missing citation. Nothing in the current evidence separates "leg sharing helps" from "mirror symmetry helps", and ReLimb has already published the second. What survives is a narrower, controlled-measurement contribution (§5), and it depends on the experiments ranked in §5.

---

## 1. Attack on candidate statements C1–C4

### Two structural objections that apply to all four

**O-A: the exact-symmetry argument.** Counting with Burnside's lemma (my arithmetic; check it):
- Left–right mirror only (the group that the leg-frame transform plus an identical front/rear bit makes exact): orbits per k = (C(16,k) + fixed)/2. The fixed sets are unions of mirror motor pairs: C(8,k/2) for even k.
  - k=1: 16/2 = 8. k=2: (120 + C(8,1)=8)/2 = 64. k=3: 560/2 = 280. k=4: (1820 + C(8,2)=28)/2 = 924.
  - **Total 1276 of 2516 (50.7 %).**
- If front/rear were also an exact symmetry (Klein group on legs: 3 non-identity elements, each with fixed sets C(8,k/2)): 4 + 36 + 140 + 476 = **656**.

So the architecture's exact gain over a plain MLP is the mirror, which ReLimb's frame averaging already gives. A reviewer will ask whether the gain at k=2–3 is anything more than mirror symmetry. MASA reinforces the point: its "shared, no transform" arm (MA) fails. In other words, the transform does the work, not the sharing. Your E1 mirror test also reproduces ReLimb's finding: without symmetry handling the untrained side collapses, and with mirroring it matches the trained side.

**O-B: novelty by conjunction.** The negative statement "per-leg sharing + 1–4 of 16 actuators + wheeled + mid-drive + equal-budget comparison not found" is a five-way conjunction. Absence of a five-way conjunction is almost guaranteed and says little. Reviewers discount it. Each attribute separately has precedent (table below).

| Attribute | Precedent (verified in V1/V2 unless noted) |
|---|---|
| Wheel-legged, 16 motors, mid-motion onset, zero-torque ("limp") motors, multi-leg, held-out mirror classes | ReLimb (preprint v1) |
| Multiple simultaneous joint faults, random joint combinations, onset mid-episode at inference | UMC (A1 train 2–4, test 4–5). **Note: UMC's "motor failure" is a strength cap of 10–30 %, not torque loss** (V2 §9d). |
| Arbitrary subsets of 1–8 joints, zero authority included, same-budget baseline, 3 seeds | Joint-Health-Aware (Go2 sampled grid; fixed within episode) |
| Held-out fault combinations; per-joint weight-shared MLP vs plain MLP at matched parameters/budget | Higher-Order Priors (exactly 2 actuators, 22/66 held out; shared loses) |
| Shared per-joint policy vs monolithic PPO, success vs number of failed units | COMPOSER (snake; test-only faults; 0.90/0.55/0.33 vs PPO 0.51/0.28/0.17 at 0/1/2 failures) |
| Train one leg's fault, test other legs, leg-shared tokens | ROLT (single joint; no MLP control in fault tests) |
| Shared module across actuators; parameter-matched (<1 %) baseline; leave-one-actuator-out | CAPABLE (arm, single lock) |
| Observation re-expressed in each part's frame and fed to one shared policy; equal-budget single-agent baseline, 5 seeds | MASA (ICRA 2024) |

### C1 (problem + "capability map" of plain policies vs number of failures)

Strongest objection: "The setting is an instantiation of ReLimb (wheel-legged, 16 motors, mid-drive, limp motors, multi-leg) and JHA/UMC (arbitrary multi-joint subsets). A degradation-vs-number-of-failures curve for a monolithic policy is already in JHA (d = 1..8) and COMPOSER (0/1/2). A characterisation of a baseline is not a contribution."

Additional weaknesses:
- The success definition, onset distribution, and whether the policy observes fault flags are all undisclosed. ReLimb gives 16 online flags.
- The plain policy's curve is single-seed.

**Verdict: dies as a contribution.** It survives only as the experimental setting, stated without novelty language:
> "We study a wheeled-legged quadruped with 16 actuators in which any 1–4 actuators lose all torque at a random time while driving (2516 combinations). This extends single-policy recovery from limb loss on a wheel-legged robot [ReLimb] and multi-joint degradation on legged robots [UMC, JHA] to arbitrary actuator subsets with mid-drive onset."

The "capability map" can be a figure, not a claim.

### C2 (finding: leg sharing + frame raises success at equal training, no loss without faults)

Strongest objection: "The baseline is a straw man. The plain MLP has no symmetry handling. ReLimb shows a +20-point side gap without symmetry handling and 0 with frame averaging. MASA shows the transform, not the sharing, is what helps. The reported gain is therefore not attributable to leg sharing until you compare against a mirror-equivariant MLP (and a shared-without-transform arm) at matched parameters and budget, over ≥3 seeds."

Secondary objections:
1. Single seed. ReLimb, Higher-Order, CAPABLE and JHA all use ≥3 seeds; MASA uses 5.
2. "Equal iterations" is not efficiency. No learning curves, no iterations-to-threshold, no check whether the plain network catches up. Abdolhosseini measured "no consistent and predictable impact" on learning speed.
3. Parameter count and per-step compute are not matched (the leg net is called 4×).
4. It contradicts Higher-Order, where per-joint sharing loses to a monolithic MLP. You must explain why (granularity: leg vs joint; frame re-expression vs static type flags), otherwise the reviewer suspects a tuning artefact.
5. The "pattern" of the finding (shared degrades less than monolithic as the failure count grows) has a precedent in COMPOSER. **The synthesis omits COMPOSER from C2's literature list.**

**Verdict: dies as currently evidenced; survives if reworded and if experiments 1–2 in §5 come out positive.** Wording:
> "At equal PPO budget and matched parameter count, over N seeds, the leg-shared policy exceeds a plain MLP by Δ₁ and a mirror-equivariant MLP by Δ₂ at k = 2–3 failures, with no loss in the fault-free case."

If Δ₂ ≈ 0, the honest finding is "exact mirror symmetry accounts for the gain", which ReLimb already established. Then C2 dies outright.

### C3 (analysis: plain networks do not transfer across legs, mirror test; limits of sharing)

Strongest objection: "The mirror test on a plain network reproduces ReLimb's no-symmetry arm and Su et al. 2024's one-side training (not verified in V; raw_S2 C3). It shows the task is mirror-symmetric, not that your architecture transfers. ROLT already proposed and tested train-one-leg/test-others with leg-shared tokens. 'k = 4 stays low' and 'no measurable sharing across combinations' are negative observations, not an analysis. Worse, the second undermines your own M1."

**Verdict: dies as written.** It survives reworded to the one transfer that exact mirror symmetry cannot explain, **front↔rear**, plus held-out combinations and an exposure analysis:
> "Training faults only on the front legs and testing zero-shot on rear-leg faults (and on held-out combinations within each k), the leg-shared policy retains X % vs Y % for plain and mirror-equivariant MLPs. Success per combination depends on its training exposure with slope a (shared) vs b (plain)."

Report the negatives with it ("k = 4 remains at 0.26"). This needs experiments 3–4 in §5.

### C4 (motivation: combinations grow combinatorially, so each combination is practised little; sharing is a known efficiency device; its value under multi-actuator faults is unmeasured and contested)

Strongest objection, three parts:
1. **The combinatorial premise is old** (Verhaegen 2010; DEFT "scales combinatorially"; ARER "impractical"; Cully 2015). That is fine to cite but is not a contribution.
2. **The step from "many combinations" to "leg sharing" is broken.** Leg sharing exactly compresses the space only by about 2× (1276 classes; O-A). It does not make different combinations share experience by construction, and your own T8/TG result found no measurable sharing across combinations. A reviewer will say your evidence falsifies your motivation.
3. **"Practised too little" is an empirical claim with no supporting measurement.** With typical massively parallel PPO budgets, each combination may receive hundreds of episodes. The low k = 4 score may be physical difficulty, not data scarcity.
4. Also, "not measured" is false in general: Higher-Order, COMPOSER and CAPABLE measured sharing under actuator faults. Only the narrow version survives.

**Verdict: survives only reworded and stripped of the causal link.** Wording:
> "The number of fault combinations grows combinatorially with the number of simultaneous failures [Verhaegen; DEFT]. Under uniform sampling over the failure count, each 4-actuator combination receives about 1820/16 ≈ 114× less training than each single-actuator fault. Faults, however, are local to legs, and parameter sharing across body parts is a known route to data efficiency [MASA; Sartoretti]. Whether it helps under actuator faults is contested: per-joint sharing underperforms a monolithic MLP in [Higher-Order], while shared modules transfer across joints in [CAPABLE, COMPOSER]. We therefore measure it."

The 114× figure is valid only if sampling is uniform over k. State the actual sampling. Do not write "alleviates/solves combinatorial explosion".

**On M2 (training efficiency as motivation): dies.** MASA, MASQ, MASH, Sartoretti and Schilling state it. It can appear only as a measured outcome, after learning curves and seeds.

---

## 2. Targeted search for a killer paper (topic words only; 2026-12-14)

| # | Engine | Exact query | Result |
|---|---|---|---|
| W1 | WebSearch | multi-agent reinforcement learning hexapod each leg agent multiple leg failures fault-tolerant | Known items only (Sartoretti, 2402.08996 Hou, MoE-FT, TOLEBI); plus 2106.15653 and 2506.19968: hexapod damage, single policy / evolutionary, no per-leg sharing (snippets only) |
| W2 | WebSearch | shared leg policy quadruped multiple simultaneous joint failures reinforcement learning unseen combinations | Known: AcL, RJM 2403.00398, Hou 2402.08996, Saving the Limping, MoE-FT. Nothing new |
| W3 | WebSearch | wheeled-legged quadruped motor failure reinforcement learning fault-tolerant locomotion 2026 | Known only (DreamFLEX, AcL, TOLEBI, ACDR 2111.10005, Saving the Limping). No wheel-legged fault paper other than ReLimb |
| W4 | WebSearch | Meta-reinforcement learning hierarchical fault-tolerant controller multiple leg failures hexapod | Known (Hou 2402.08996, Chen TASE 2024); the JAT-reference title itself was not located |
| W5 | WebSearch | hexapod robot independent control policy each leg multi-agent cooperative upper layer damage locomotion reinforcement learning | **New: Weishu Zhan, "Motion Control Simulation of a Hexapod Robot", Dartmouth MS thesis 2023** (opened, F1). This is very likely the "zhan et al" the JAT patent criticises |
| F1 | WebFetch | digitalcommons.dartmouth.edu/masters_theses/113/ | Abstract page: QPLEX "treats each leg as a separate agent with local control modules"; parameter sharing not stated; **no failure tests on the page**; no centralised baseline described. Not a killer. Full PDF exists, not read |
| W6 | WebSearch | arXiv 2026 leg-level parameter sharing policy actuator failure quadruped "per-leg" network locomotion zero torque | Known only |
| Q1 | arXiv API | abs:"each leg" AND (abs:agent OR abs:agents) AND (abs:failure OR abs:fault OR abs:damage OR abs:broken OR abs:malfunction) | Empty response (no totalResults returned; treat as not executed) |
| Q2 | arXiv API | abs:"multiple joint failures" OR "multiple actuator failures" OR "multiple motor failures" OR "simultaneous actuator failures" OR "multi-actuator" OR "multiple faulty joints" | 18 hits, all off-topic (optics, hydraulics, disk drives) |
| Q3 | arXiv API | (equivariant OR "weight sharing" OR "weight-tied" OR "shared policy" OR "parameter sharing") AND (legged OR quadruped OR locomotion) AND (failure OR failures OR locked OR degradation OR damaged) | 4: ReLimb, MS-PPO (known); C-PHAST, humanoid navigation (off-topic) |
| Q4 | arXiv API | ("wheel-legged" OR "wheeled-legged" OR "wheeled quadruped" OR "wheel-leg") AND "reinforcement learning" | 28; titles screened; none on actuator faults |
| Q5 | arXiv API | (modular OR "per-limb" OR "limb-level" OR "leg-level" OR decentralized) AND policy AND ("limb loss" OR "missing limb" OR "disabled limb" OR "leg loss" OR "joint failure(s)" OR "actuator failure(s)" OR "motor failure") | 1: MoE-FT (known) |
| Q6 | arXiv API | (quadruped OR legged OR hexapod OR humanoid) AND ("joint failure(s)" OR "actuator failure(s)" OR "motor failure(s)" OR "actuator degradation" OR "joint malfunction" OR "locked joint" OR "limb loss") | 15; ≥2023 all known (Higher-Order, SG-CPG, 2608.07328, MoE-FT, FT-WBC, LocoFormer, UMC, SGMA, 2312.17606) |
| Q7 | arXiv API | ("multi-agent" OR "parameter sharing" OR "shared actor") AND (locomotion OR quadruped OR legged) AND ("training efficiency" OR "sample efficiency" OR "same budget" OR monolithic) | 3, off-topic |

Total: 6 web searches, 1 fetch, 7 arXiv API queries.

**Result: no killer paper found.** The previously unresolved "zhan et al" in the JAT patent appears to be the 2023 Dartmouth QPLEX hexapod thesis, which has no fault experiments on its abstract page.

Same-session coverage check: everything from 2024 onwards these queries surfaced was already in the survey. That supports, but does not prove, the survey's coverage of arXiv. My searches share the survey's blind spots: IEEE Xplore, Google Scholar, CNKI.

---

## 3. Framing: multi-agent vs weight-tied leg-shared policy

A reviewer accepts the **weight-tied, leg-shared policy with leg-frame observation re-expression**. It is exactly left–right equivariant and only softly shared between front and rear (via the bit). The multi-agent reading should appear only as a remark.

Reasons:
1. There is one reward, one PPO, one critic, and every "agent" sees the full observation. That is the degenerate multi-agent case. Calling it MARL invites demands for MAPPO/CTDE baselines and credit-assignment analysis you do not have.
2. MASA, the closest method, itself describes "network structures for single-agent control" (abstract), while also using MARL language and multi-agent PPO. You inherit MASA's structure, so cite it as the method source.
3. MASA's MA arm and Higher-Order's MLP-D show that sharing without the frame transform does not help. A multi-agent framing hides exactly the ingredient that matters.

**Do not call it "leg-equivariant".** The front/rear bit breaks front↔rear equivariance. Only the C2 mirror is exact, and that needs checking in the code: left and right legs must receive mirror-image re-expressions and the same bit.

Must cite:
- **Method source:** MASA.
- **Leg as agent / shared actor:** MASQ, MASH, Sartoretti T-RO 2019; COMPOSER (joint-level, with failures).
- **Leg tokens and cross-leg fault transfer:** ROLT.
- **Mirror equivariance and one-side training under limb loss on a wheel-legged robot:** ReLimb; also MS-PPO, SGMA, Su et al. 2024 (raw only, verify), Hakoda, Abdolhosseini (negative on speed).
- **Shared modular / morphology policies:** SMP, NerveNet, MetaMorph, Whitman; Pathak 2019, which removes limbs at test time with per-limb shared modules (raw_S2 B10, **missing from the synthesis tables**).
- **Contrary evidence:** Higher-Order, Body Transformer, Li et al. 2025.
- **Damage-induced locality as the reason for decentralisation:** DEMOS. It argues OOD local observations corrupt a coupled policy, which is closer to your mechanism than the synthesis notes.

---

## 4. Does the coverage support the negative statements? Which holes matter?

**Coverage is adequate for a narrow negative statement and inadequate for the stated one.**
- arXiv is well covered: G1 ran 38 queries without rate limiting and I ran 7. Forward and backward citations are done for 8 seeds; OpenReview abstracts are covered.
- The statement in §1 is a five-way conjunction (O-B), and §9.2's "no citing paper adds per-limb sharing to faults" is overstated while JAT is unread.

| Hole | Disqualifying? | Why / action |
|---|---|---|
| **JAT full text** | **Disqualifying for any "not measured / not found" sentence about sharing under multi-actuator damage**, and for C2/C4 literature claims. Not disqualifying for the project | Peer-reviewed (IJCNN 2026); joint-level structure; per the patent, damage is in training with up to 3 actuators; beats MLP and Transformer. If its tokenizer is weight-shared across joints and its MLP comparison is equal-budget, it is a direct precedent for "structure beats monolithic under multi-actuator damage" (hexapod, single-leg damage). Cheap to resolve: IEEE access via a campus account. Do it before writing |
| **IEEE Xplore search** | **Must be done before submission** (cheap) | RA-L/IROS/ICRA/T-Mech is where the closest work appears. JAT, FT-CPG and GRUFD-FTC are not on arXiv. Run the same query families there |
| **Google Scholar** (forward citations of MASA, ReLimb, ROLT, Higher-Order, MASQ) | Disclose; do it if any access exists | Semantic Scholar/OpenAlex lag for late-2026 papers (ReLimb, Higher-Order show 0 citers) |
| **Damage-Aware full text** | Disclose only | Abstract indicates whole-body health cues plus curriculum; low risk to the method/sharing claims. Keep it as U |
| **Chinese databases** | Disclose for RA-L/IROS. For the Chinese thesis, a school 查新 may require CNKI: run the stored queries with a campus account | Chinese patent CN122239752A already shows relevant domestic work exists. CNKI master's/PhD theses on 多智能体/每条腿 + 故障 are plausible |
| Reading depth ("full text" = abstract + intro + setup + keyword search) | Disclose | Adequate for motivation sentences; risky for "no X in paper" claims on long appendices (UMC 250k characters) |

---

## 5. Recommended contribution + motivation statement, and minimum experiments

### Statement (what I could not knock down, conditional on experiments 1–3)

> We study fault-tolerant driving of a 16-actuator wheeled-legged quadruped when any 1–4 actuators suddenly lose torque (2516 combinations). This setting extends single-policy recovery from wheel-legged limb loss [ReLimb] and multi-joint degradation [UMC, JHA] to arbitrary actuator subsets with mid-drive onset.
>
> Because the number of fault combinations grows combinatorially [Verhaegen; DEFT] while each fault is local to a leg, we adopt a leg-shared policy: one network applied per leg to the observation re-expressed in that leg's frame [MASA; cf. MASQ, ROLT]. It is exactly mirror-equivariant and additionally ties weights between front and rear legs.
>
> Whether such sharing helps under actuator faults is contested [Higher-Order vs CAPABLE, COMPOSER]. We therefore compare it at equal PPO budget and matched parameters, over N seeds, with a plain MLP and a mirror-equivariant MLP. This separates the gain due to exact mirror symmetry from the gain due to front–rear weight tying.
>
> With held-out legs and combinations and a per-combination exposure analysis, we show where the shared policy transfers and where it does not: four simultaneous failures remain largely unsolved.

The contribution is a controlled measurement plus a decomposition plus its limits, in a harder setting. It is not a new architecture and not a solution to combinatorial explosion.

### Minimum additional experiments, ranked by necessity

1. **Mirror-equivariant plain baseline and a shared-without-transform arm, at equal budget and matched parameters** (most decisive).
   - Arms: plain MLP, ReLimb-style frame averaging (or MASA's SASA-like single network with symmetric input), leg-shared with one-hot leg ID and no frame transform (MASQ/MASA-MA style), and yours.
   - Report per-k success.
   - Bar: ReLimb (3 arms × 3 seeds, 8000 updates, side-gap metric); MASA (SA / MA / SASA / MASA, 5 seeds); Higher-Order (parameter-matched, same 400M budget, 3 seeds).
   - If yours ≈ mirror-MLP, C2 dies and the work becomes a ReLimb replication in a new fault model.
2. **Seeds and learning curves.** At least 3 seeds per arm, with CIs per k, evaluating all 2516 combinations or a stratified sample with per-k CIs. Add learning curves, iterations to a success threshold, and a longer plain run (e.g. 2×) to test catch-up.
   - Bar: ReLimb/Higher-Order/CAPABLE/JHA (3 seeds), MASA (5); MASH (iterations to convergence); Abdolhosseini (speed claims can fail).
   - Required before any "efficiency" word.
3. **Held-out transfer, with front→rear as the key test.**
   - (a) Train faults only on front legs (or only FL), test on rear-leg faults zero-shot.
   - (b) Hold out a set of combinations within k = 2 and 3, such as whole mirror classes or a random 1/3, and test on them.
   - Bar: Higher-Order (44/22 split, parameter-matched), ROLT (train one leg / test others, but add the plain-MLP control ROLT lacks), CAPABLE (leave-one-actuator-out, 3 seeds), ReLimb (never-trained mirror classes).
   - This is the only test that can show something beyond the mirror symmetry.
4. **Exposure dose-response for M1.** Plot success per combination against its training exposure count for both networks; it is cheap from logs. If you want M1 as more than a premise, run once with deliberately non-uniform sampling within k. No direct precedent exists; this would be a genuine analysis contribution. Report the T8/TG negative result alongside it.
5. **Disclosure and matching** (no new training).
   - Parameter count and FLOPs per step for each arm.
   - Whether fault flags are observed (ReLimb has 16 flags; Higher-Order and JHA have none).
   - The onset distribution, the success definition, and the k-sampling distribution.

Exploration-phase rule: per the project's rule, multi-seed runs need user approval once the method is fixed. Items 1 and 3 can be explored single-seed first. Item 2 is mandatory before any paper claim.

---

## 6. Factual errors and overstatements in synthesis_v1.CN.md

1. **§1 (R0 text) is not updated to the accepted §11 corrections.** It still lists Allard 2022, CAPABLE and the JAT patent as precedents of the "fault combinations explode / cannot be enumerated" argument. §11 #1–#3 say Allard's "exponential growth" refers to skills, CAPABLE only says "too large to cover", and the patent is not citable. The headline paragraph contradicts the body.
2. **§1 and §6 C1, "multi-actuator simultaneous already exists ... UMC trains 2–4 / tests 4–5, more than our setting" (§3.2 UMC row; §11 #6).** This overstates equivalence. UMC's "motor failure" is a 10–30 % strength cap plus range/velocity limits, not torque loss (V2 §9d). ARER uses locked joints and needs 5 gradient steps of adaptation. DEFT uses locked/limited joints on a fixed-base arm with the failure vector given. JHA's degradation is fixed within an episode. The precise claim is "multiple simultaneous degradations exist", not "multiple simultaneous complete torque losses with mid-motion onset".
3. **§6 C2 lists Schilling as support for "sharing can be better".** V1 says Schilling never states whether weights are shared. It supports decentralisation, not sharing. (The synthesis itself warns about this in §7 item 13, but violates it in C2.)
4. **§6 C2 omits COMPOSER**, the closest precedent for the form of the finding: a shared per-joint policy vs monolithic PPO, with success rates at 0/1/2 failed units (0.90/0.55/0.33 vs 0.51/0.28/0.17).
5. **§8.1, row "Allard 2022 / JAT 专利":** the content is only the patent's criticism of per-leg grouping. Allard has nothing to do with it, so the label is wrong. The "zhan et al" the patent criticises is most likely Weishu Zhan's 2023 Dartmouth MS thesis (QPLEX, each leg an agent; no fault tests on the abstract page; found in this review).
6. **§4.4 and §9.2 vs G1:** "Semantic Scholar lists JAT as ROLT's only citer" (V1) conflicts with G1's "Semantic Scholar: 0 results for JAT (not indexed)" and "S2 citations of ROLT: 1". This inconsistency is not listed in §11.3.
7. **§9.2, "no citing paper adds per-limb sharing to actuator/joint/leg faults":** overstated. JAT, ROLT's citer, does joint-level structure + damage, and whether it shares weights is unknown (U). The correct statement is "none among those read; JAT undetermined".
8. **§4.1 and §3.1 MASA row, "A1 is split into left/right 2 agents":** V1 says left/right is inferred from Table III; the text does not say it explicitly. Mark it as an inference.
9. **§5 / §2.4 item 4, "about half" equivalence classes:** not computed in the document. Exact count under the left–right mirror: 8 + 64 + 280 + 924 = **1276 / 2516** (with front/rear also exact: 656). This should be in the document, because it is the core of objection O-A.
10. **§1 conclusion "可站住的贡献 = 问题设定 + 量化发现 + 分析":** the problem setting is not a standalone contribution given ReLimb + UMC + JHA (see C1). The finding is contingent on the mirror-MLP baseline, which the synthesis never identifies as the decisive missing control. That is the most important omission in the document.
11. **§3.2 ReLimb category C:** too narrow. ReLimb also anticipates the mechanism of C3 (exact mirror equivariance; untrained mirror classes match trained ones; a 20-point gap without symmetry handling), which directly covers E1. It should be "C + mechanism precedent for C3/E1".
12. **§3.4 / §3 tables:** Pathak et al. 2019 (per-limb shared modular policy, test-time change in the number of limbs, vs monolithic; raw_S2 B10, full text) is missing from the synthesis tables. DEMOS's motivation sentence (local OOD observations corrupt a coupled policy; decentralised is more robust to a stuck motor) is reduced to "anti-sharing", although it is the nearest statement of the "fault locality" rationale.
13. **§11 #8 and §3.2:** "authors are school students plus one faculty member" is irrelevant to the scientific assessment and should not appear in a document that may be shared. Keep "workshop paper".
14. **§2.2 / §6 C2, "no-fault non-degradation has no data":** now superseded by the brief (0.97 vs 0.97). Update it, and state the condition and seed.
15. **§6 C4, "each combination is practised little" marked "缺" (missing):** correct, but the synthesis does not note that the authors' own T8/TG result (no measurable sharing across combinations) argues against the M1→sharing link, not just "fails to support" it. That is the reviewer's strongest point against C4.
16. **§1, the negative statement:** formulated as a five-way conjunction. This is technically true but should be presented with the per-attribute precedent table (§1 above), not as a gap.

I found no errors in the arithmetic 16+120+560+1820 = 2516, in the quoted numbers for MASA/MASH/Higher-Order/CAPABLE/ReLimb (they match V1/V2), or in §7's prohibited-claims list.

Not verified by me (taken from V1/V2): all paper facts except the Dartmouth thesis abstract page (F1), which I opened. Su et al. 2024 is cited from a raw card only.

---

## Round 2 (review of synthesis_v2.CN.md; no new searches)

**(1) Were my items resolved in the text, not only listed in §13?**
Yes, for all 16 error items and objections O-A, O-B and C1–C4. I spot-checked the following against the body text:
- §1.1 (ReLimb, MASA, ROLT, mirror test listed as not ours)
- §1.2 (Allard, CAPABLE and the patent removed from the §1 precedent list)
- §2.4 (1276 classes)
- §3.1 (COMPOSER, Pathak, Schilling relabelled, MASA "inferred")
- §3.2 (UMC strength cap, ReLimb as C plus mechanism precedent, DEMOS)
- §4 (the Semantic Scholar / JAT inconsistency)
- §8.1 (Allard label)
- §7 #20–#22

My exposure dose-response experiment was downgraded (§12.3). I accept B's reason: sampling is uniform within each failure count, so per-combination exposure is completely confounded with the failure count.

Correction of my own Round-1 figure: the "≈114×" exposure ratio assumed uniform sampling over failure counts. With the actual shares (k1 0.2375, k4 0.095), the ratio is (0.2375/16)/(0.095/1820) ≈ 284×. v2 does not use either number, so no text change is needed.

**(2) and (3) Must-fix list**

1. **Strict mirror symmetry is stated as a fact before the code check (Z6).** §1.4 (D4 method wording) and §5 assert "严格左右镜像对称" unconditionally, but Z6 is still open. Until Z6 passes, append "（待 Z6 核对代码）" to the D4 sentence. The same applies to the T1 decision rule in §1.5: if the leg network is not exactly mirror-symmetric, T1 compares different things.

2. **"ReLimb = 同期工作" (§1.1, §3.2, §4, §6 S3) is an overstatement.** ReLimb was posted on arXiv on 5 Dec 2026, before any write-up of ours. We have read it and position against it. A reviewer will treat it as prior work (a preprint), not concurrent work. Reword to: "ReLimb（arXiv 2612.08960 v1，2026-12-05，预印本，最近的先行工作）". Do not use "同期" unless our paper is submitted within the venue's concurrency window, and say so explicitly.

3. **S3 misses the exact precedents for its own argument.** "Training one expert or teacher per combination does not scale" is stated almost verbatim by MoE-FT: scaling to more fault conditions "may require either additional simulation environments or more sophisticated parameter-sharing strategies among experts" (V2 §4). AcL also trains 11 teachers, one per fault case (raw). Add both to S3's literature boundary, and present the point as background, not as our observation. Also, "我们做老师覆盖时遇到了这个问题" is marked unverified (§6 S3). Either verify it against the main record or drop it.

4. **S1 wording attributes the residual too narrowly.** T1 isolates only (a), exact mirror symmetry. The residual (b) bundles front–rear weight tying, leg-frame inputs, per-leg modularity, and four gradient copies per update (R-e already lists this bundle). Reword the S1 conditional result to:
   > "共享 − 严格镜像普通网络 = 严格左右对称之外的全部效应（前后权重绑定、腿坐标系输入、按腿模块化）；T1b/T4 进一步拆分"

   Then, "the front–rear sharing explains the rest" may be written only after T1b/T4 have been run.

5. **S2 is open to a subgroup-fishing objection.** Z2 slices 357 dev classes into several structural subgroups at single seed. The only noise reference is a 0.05 seed-to-seed bound measured on aggregate per-k success, not per subgroup. Reword S2's method as:
   > "预先写定的结构分组（腿内/跨腿、前/后、轮/关节、自镜像类），每组报二项置信区间与类数，并以共享种子 2 的同组差作噪声参照"

   Fix the subgroup list in the document before running the script, in line with the preregistration practice.

6. **The JHA "zero authority" row is left unresolved, but the answer is in V2.** V2 §16(d) defines health h ∈ [0,1] with 0.0 = "no authority", and the manipulation tasks use values {0.7, 0.5, 0.3, 0.0}. V2 does not state which health values the Go2 grid uses. Replace "A 说含，未核对" with exactly that. My Round-1 table ("zero authority included") overstated this for Go2.

No other factual errors found. As a reviewer I could not knock down S1–S3 once items 1–5 are applied. All three remain conditional on T1, Z6, the JAT full text and the IEEE Xplore search, as v2 already states.

---

## Round 3 (confirmation on synthesis_v3.CN.md)

All six Round-2 items are resolved in the body text, not only in the §13.4 mapping:
1. Strict mirror symmetry is now hedged with "按构造应严格对称，待 Z6 用数据验证" in §1.4, §1.5 (T1 rule), §5 and §6 S1. §12 Z6 now requires checking the code and verifying with data.
2. ReLimb is called a "近期的在先预印本 (2026-12-05)" in §3.2. "同期" survives only in the historical B11 record line in §13.
3. S3 cites MoE-FT and AcL as background, and the unverified "we hit this ourselves" sentence is removed.
4. S1 treats (b) as a residual bundle, with credit to any component deferred to the T4 ablation.
5. S2 now uses preregistered subgroups with binomial CIs, class counts and the seed-2 noise reference, and adds "whether".
6. The JHA row now says zero is included for the manipulation tasks and the Go2 values are not stated.

Verdict: **no remaining objections.** S1–S3 stand as worded, conditional on T1, Z6, the JAT full text and the IEEE Xplore search, as the document states.
