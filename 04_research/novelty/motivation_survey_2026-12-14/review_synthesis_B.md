# Adversarial review B of `synthesis_v1.CN.md` (2026-12-14)

Referee B, independent of referee A. Nothing was run; no file other than this one was written.

What I read: `synthesis_v1.CN.md` sections 1-8, 10, 11 in full (section 9 search log and 3.3/3.4 not read); `raw_G1_gap_searches.md` sections 3 (part), 4, 5; of `verify_V1_*` and `verify_V2_*` only the section headings, so for the literature facts I rely on the synthesis's reproduction of them and did not re-check any paper. Own-evidence numbers were checked by me against the main record `D:\LYY\Graduation_Project\05_experiments\capability_map\cause_analysis_2026-12-07.CN.md` (line numbers below refer to that file). Items marked "coordinator-reported" I could not find in the record.

Verdict: **the literature half is usable after the section 11 corrections; the own-evidence half is out of date and partly wrong, and the motivation as worded in C4 is not supported by our data. Synthesis v2 is required before any text is derived from it.**

---

## 1. Own evidence against the candidate statements

### 1.0 Numbers in the synthesis that do not match the record

| # | Synthesis says | Record says | Consequence |
|---|---|---|---|
| N1 | E2 (0.86/0.61/0.28/0.11 -> 0.95/0.84/0.54/0.26) is "old condition" and should be replaced by the cleaner 5000-iteration comparison (2.3, 11.1 #10) | The shared row is R18LSC model_10000: 0.974 / 0.945 / 0.839 / 0.540 / 0.256 (line 10964). That is the new condition, from scratch, clipping fixed, i.e. the same pair of runs as the 5000 comparison, read at 10000. | E2 is not old-condition. The two readings are one experiment at two read points. Report both. |
| N2 | Plain row 0.86/0.61/0.28/0.11 | **Not in the record.** R18PHC9999 appears only as "pending" (lines 10848-10875) and as "not yet written" (line 11262). Coordinator-reported only. | Must be written into the record with the readout command before it is quoted anywhere. |
| N3 | "0.28 is the plain network's k3 figure" (11.3) | 0.26-0.28 for k4 is the shared network at two read points: 0.256 at 10000 (line 10964) and 0.276 at 14499 (coordinator-reported). | Delete the guess in 11.3. |
| N4 | Clean comparison: "k2, k3 each about 0.26 higher"; no data in the folder | Line 10970-10971: R18PHC5000 0.957 / 0.810 / 0.536 / 0.245 / 0.084; R18LSC5000 - R18PHC5000 = +0.009 / +0.118 / +0.256 / +0.259 / +0.146; teacher combos +0.262. | Matches. Add k1 and k4, which the synthesis omits. |
| N5 | "No data for 'no drop without faults'" (11.1 #11) | none class: +0.009 at 5000 (line 10971); 0.974 shared at 10000. | Data exist. The half-sentence stays, with numbers. |
| N6 | Number of equivalence classes "not computed, referee estimates about half" (2.4 item 4) | Computed and unit-tested on 12-11: mirror classes per fault count 8 / 64 / 280 / 924 (table at lines 8116-8119: 8; 49+15; 150+79+51; 150+150+165+459) = **1276**; test `ut_p0_sets.py` (line 8112). | Replace "about half" by 1276 (factor 1.97). |
| N7 | "Single seed" for C1/C2 | A second shared-network seed exists at 5000: 0.963 / 0.911 / 0.745 / 0.464 / 0.205, differences to seed 1 -0.004 / -0.017 / -0.047 / -0.041 / -0.025 (lines 11869-11873). Against the single plain run this gives +0.006 / +0.101 / +0.209 / +0.219 / +0.121. | Strength is "two shared seeds, one plain seed, 5000 iterations", not "single seed". The plain seed is the missing one. |
| N8 | E1 "FL 0.98, FR 0.00, mirrored 0.96" | Matches section 6.10 / P8 (lines 1090-1099, 1305). Not stated in the synthesis: the fault is a **whole leg** (4 motors), the model is the old "mini general model" (plain), and the **front-back map failed completely** (same lines). | Add the three facts. |
| N9 | Two different sets both labelled C1.. (2.2 "claims C1-C3", section 6 "candidate statements C1-C4") | - | Relabel one set. |

### 1.1 C1 (problem + capability map of a plain policy)

- Supports: R18PHC from scratch in the new condition, dev set of 357 faulted mirror classes, strict cont: 5000 its 0.957 / 0.810 / 0.536 / 0.245 / 0.084 (line 10970); 10000 its 0.97 / 0.86 / 0.61 / 0.28 / 0.11 (coordinator-reported, N2). Monotone degradation with fault count at both read points.
- Strength: one seed, one training length (10000), plain network not trained to plateau. The "map" is a learning-curve snapshot, not a capability ceiling.
- Contradicts: nothing. The synthesis's remark that "success definition, onset distribution and per-type breakdown are not in the folder" is a folder problem; they exist in the record (dev-set definition lines 8105-8125, onset at second 5).
- Rating: adequate as a problem statement; as a "map" it needs the plain network at the final budget (see 3, item T2).

### 1.2 C2 (finding: sharing raises k1..k4, no healthy cost)

- Supports: the R18LSC vs R18PHC pair (N1, N4, N7). The gap does not shrink from 5000 to 10000 (k2 +0.256 -> +0.23, k3 +0.259 -> +0.26). The plain network at 10000 (k2 0.61, k3 0.28) is still below the shared network at 5000 (k2 0.79, k3 0.50), so in iterations-to-level the shared network is more than twice as fast at these levels. Second shared seed moves the classes by at most 0.047, about a fifth of the gap.
- Strength: moderate for "higher at equal iterations up to 10000"; **none** for "higher ceiling", because no plain run goes beyond 10000 and from-scratch seed noise of the plain network is unmeasured.
- Not established and not in the record as far as I found (grep for parameter counts returned nothing): parameter parity and per-step compute parity. R18PHC ran at 3.10 s/it (line 10936); the shared figure must be put beside it.
- Contradicts: nothing in our data. In the literature the nearest contrary result (Higher-Order, shared per-joint MLP loses) differs by having no leg-frame re-expression; we have no ablation that shows the re-expression is what matters (see 3, item T4).

### 1.3 C3 (analysis: plain does not transfer across legs; limits of sharing)

- "Plain network does not transfer across legs": E1 only. Old condition, single seed, whole-leg fault, and it shows that the *task* is left-right symmetric and that a plain network trained on one side fails on the other. It says nothing about the shared network. No new-condition measurement exists.
- "The shared network transfers across legs": left-right is true by construction, so it is not a finding. For front-rear the only measurement I found is **negative**: the shared-actor specialist trained on FL knee + wheel reaches 0.99 / 0.99 on the front legs (FR through the built-in mirror) but 0.68 / 0.67 on the untrained rear legs, below the general model's 0.94 / 0.95 (lines 3336-3339; old condition, single seed, a specialist not a general policy). The synthesis does not list this. The sentence "what one leg learns is directly usable by the other legs" (M2, claim C2 of section 2.2) is therefore supported only for the mirror partner and contradicted for front-rear.
- "Limits of sharing": k4 0.256-0.276; S1 (section 7.60.3: joint training of 8 combinations vs specialists at matched data -0.061 / +0.022 / +0.004, group teacher -0.117 / +0.048 / -0.052) on the old base with clipping ineffective, fault-only training, hardest group; teaching does not spread to untaught combinations in class averages (section 7.59.1), spill-over to one-more-motor supersets +0.052 overall with 14 of 54 at +0.10 or more (section 7.62.2). All single seed, all "direction-credible, not paper numbers" by plan item 22.
- Rating: the negative half is the better-supported half. The positive mechanism sentence has no support beyond construction.

### 1.4 C4 (motivation wording)

- "The number of combinations grows combinatorially": arithmetic, true.
- "So each combination gets little practice": arithmetic from the sampling distribution, and it cuts against the intended reading. Within a fault count the sampler is uniform, so exposure per combination is roughly 0.2375/16 = 1.5 % of episodes for k1 and 0.095/1820 = 0.005 % for k4. Two consequences:
  1. The study proposed in synthesis 2.4 item 1 (success against number of times practised, from existing logs) cannot work: exposure varies only between fault counts and is fully confounded with difficulty. Drop it.
  2. At k1 there are 16 combinations (8 classes), each practised heavily, and the plain network is still 0.10-0.12 below the shared one. A gain where there is no explosion cannot be explained by the explosion. At k4 no network practises individual combinations at all; both must generalise across combinations, and the shared one does that better by +0.12 to +0.15 while staying at 0.26.
- "Sharing mitigates it": no supporting data; S1 and the teacher results are against it.
- Rating: as a reason for the architecture gain, unsupported and partly contradicted. See 2.

---

## 2. The narrowest claim that is true and worth a paper

### 2.1 Is "combinatorial explosion" defensible as our motivation?

Only as a description of the problem, and of why per-combination remedies do not scale (2516 specialists or teachers cannot be trained; this is what our teacher-coverage work actually ran into). It is **not** defensible as the reason the leg-shared network helps: (a) the gain is present at k1; (b) we measured no sharing across combinations; (c) the exact reduction the network enforces is 2516 -> 1276, a factor of two, which does not remove an explosion; (d) DEFT and Verhaegen already own the sentence. Do not write "we address the combinatorial explosion by sharing".

### 2.2 Is "symmetry of the fault set" the honest version?

Closer, but as worded ("far fewer leg-equivalence classes, and a plain network does not exploit that") it overstates twice.

- "Far fewer": the only exact equivalence in our network is the left-right mirror, 1276 classes. Classes under leg relabelling including front-rear would be about a quarter of 2516, but the robot is not front-rear symmetric (our own P8 result, ReLimb, Whitman, MS-PPO all say so) and our network only has a 1-bit flag there. That part is a hypothesis.
- "A plain network does not exploit that": for left-right this is ReLimb's result (monolithic network, exact mirror averaging, 3 seeds, 20-point side gap without symmetry handling). If our gain over the plain network were equal to what exact left-right symmetry on a plain network gives, our finding would be a replication of ReLimb's mechanism on a different fault unit. We have not measured this.

So the honest version has to be stated as a decomposition that is still open:

> gain of the leg-shared network over a plain network = (a) exact left-right symmetry + (b) everything else (soft front-rear sharing, per-leg modularity, four gradient contributions per update to one small network).

Part (a) is known (ReLimb, SGMA, MS-PPO, Mittal). Only part (b), if it is non-zero, is ours.

### 2.3 Which measurement establishes it

- M-a (decisive): **plain network with exact left-right symmetry** (mirror averaging, and/or mirror augmentation) in the same trainer, same condition, same iterations, read on the same dev set. Shared minus this arm = part (b). The literature chain already contains these arms (mirror average, AUG); they count only if they trained healthily (several literature arms collapsed) and at the same read points.
- M-b (cheap, no training): left-right asymmetry of the plain network in the new condition: evaluate R18PHC on the mirror partners of the dev representatives and report |left - right| per class and per fault count. This replaces E1.
- M-c (only if a front-rear statement is wanted): leg hold-out, see 3 item T3.

### 2.4 The claim I would let through today

> On a 16-actuator wheeled-legged quadruped with any 1-4 actuators losing torque while driving (2516 combinations, 1276 up to left-right mirror), a weight-tied, leg-frame policy (an existing design, cited) trained with the same PPO and the same number of iterations as a monolithic MLP continues driving markedly more often: at 5000 iterations +0.12 / +0.26 / +0.26 / +0.15 for 1 / 2 / 3 / 4 failed actuators, with no loss when healthy; the gap is unchanged at 10000 iterations and the second seed of the shared policy moves it by less than 0.05. Four simultaneous failures remain mostly unsolved (0.26-0.28), and joint training of several combinations in the shared network shows no measurable sharing between them.

Worth a paper only as the measurement part of a larger contribution (problem setting + this measurement + the teacher/coverage analysis). On its own it is a single-platform architecture comparison whose mechanism is not isolated; with M-a done and part (b) clearly positive it becomes a finding; with part (b) near zero the architecture stops being a contribution at all and is described as "exact left-right symmetry, as in ReLimb, implemented by weight tying". The synthesis should say this conditional explicitly.

Note on ReLimb: arXiv 2612.08960 is this month. It is concurrent work on the same robot class and must be treated as such (cited, differences stated factually, numbers flagged as v1).

---

## 3. Additional experiments, ranked by necessity

Cost basis: about 3.2 s/iteration per run (5000 its = 4.4 h, 10000 = 8.9 h, 23500 = 20.9 h), three training slots, all currently occupied by the mainline. Evaluation-only items do not take a training slot.

No new training:

| Rank | Item | Why | Cost |
|---|---|---|---|
| Z1 required | Write R18PHC9999 readout into the record (N2); put parameter counts and s/iteration of both networks side by side | C2 cannot be quoted without it | minutes |
| Z2 required | Breakdown of (shared - plain) on the existing 357 dev classes at 5000 and 10000 by structure: faults within one leg vs spread over legs; front vs rear; wheel vs joint; self-mirror classes vs others. Seed 2 of the shared network as the noise reference (bound 0.05) | Shows where the gain is; cheapest evidence for or against "the gain comes from leg structure" | script only |
| Z3 required | M-b: evaluate R18PHC (5000, 9999) on mirror partners of the dev representatives | New-condition replacement for E1; directly measures "plain network does not use the left-right symmetry" | evaluation only, same size as one dev readout per checkpoint |
| Z4 required | State the exposure arithmetic per combination and the 1276 count with their sources | Replaces two "missing" items in 2.4 | none |
| Z5 dropped | Success against times practised (synthesis 2.4 item 1) | Confounded by construction (1.4) | - |

New training:

| Rank | Item | Why | Cost |
|---|---|---|---|
| T1 required | M-a: plain network with exact left-right symmetry, from scratch, same trainer, read at 5000 and 10000. Reuse the literature-chain arm if it is healthy and has both read points | Decides whether anything beyond known left-right symmetry is ours. Without it C2 cannot be attributed to leg sharing | 8.9 h, one slot; zero if an existing arm qualifies |
| T2 required for any "efficiency" or "ceiling" word | Plain network, uninterrupted, to the fixed budget 23500 (same read points as R18LSCX / seed 2) | Faster or higher ceiling; also makes C1's map a map | 20.9 h, one slot |
| T2b required before paper numbers, needs the user's consent under the no-multi-seed rule | Plain network seed 2 to 10000 | Plain seed noise is the unmeasured half of every difference | 8.9 h, one slot |
| T3 required only if any cross-leg or untrained-case sentence is kept; otherwise delete the sentences | Leg hold-out: both networks trained with faults confined to the front legs, tested on the rear-leg images (and the reverse if a slot is free), 5000 its | The only direct test of "what one leg learns the others can use" beyond the mirror; the existing evidence is negative (1.3) | 2 runs x 4.4 h, parallel |
| T4 recommended | Ablation of the shared network: no leg-frame re-expression (MASA's failed "MA", and the difference to Higher-Order's MLP-D); no front/rear flag | Answers the referee question "why does your shared network win when the shared per-joint MLP loses" | 2 runs x 4.4 h |
| T5 optional | Combination hold-out with the existing held-out groups (51 k3 + 165 k4 classes, lines 8116-8121), both networks | Needed only for a sentence about untrained combinations; I expect small seen/unseen differences for both networks because no k3/k4 combination is individually practised. I found no record that any training run excluded these groups | 2 runs x 4.4 h |

Minimum set before the motivation is fixed: Z1-Z4 and T1. T2 can ride on the already planned fixed-budget schedule. Total new training for the minimum set: 8.9 h on one slot.

---

## 4. Ruling on the multi-agent wording

**Do not use "multi-agent" in the title, abstract, contribution list or method name.** Allowed: one sentence in related work or the method section, of the form "the policy can equivalently be read as four parameter-sharing agents that each observe the full state and share one reward; it is trained with single-agent PPO", citing MASA.

Reasons: (1) nothing in training is multi-agent: one reward, one PPO, one advantage, full observation in every call; (2) the wording invites the demand for MARL baselines (MAPPO, value decomposition) and for decentralised-observation results we do not have; (3) MASA's own ablation shows the multi-agent structure without the frame transformation fails, so the label names the part that does not carry the effect; (4) MASQ and MASH, the papers that use the label most directly, are unpublished and lack the transformation; (5) the label buys no novelty, since the multi-agent reading is itself prior art. Preferred name: weight-tied leg policy with leg-frame re-expression, exactly left-right equivariant, front/rear distinguished by a flag. The synthesis's recommended wording in section 5 is acceptable if "can be read as" is confined to that one sentence. Quote both of MASA's self-descriptions (11.1 #9).

---

## 5. Must-fix list for synthesis v2

1. Replace section 2 with the current evidence table: both read points of the R18LSC / R18PHC pair, seed 2 at 5000, condition and clipping state, source line for each number; mark R18PHC9999 as not yet in the record until Z1 is done (N1, N2, N4, N7).
2. Remove "E2 is old condition" and the "0.28 is plain k3" guess; state k4 = 0.256 at 10000 and 0.276 at 14499 for the shared network (N1, N3).
3. Put in the class count 1276 with its source; remove "about half, not computed" (N6).
4. E1: add whole-leg fault, plain mini model, front-back map failed; state that it is to be replaced by Z3 (N8).
5. Add the negative front-rear result of the shared-actor specialist (lines 3336-3339) to 8.2, and restrict every "one leg to the other legs" sentence to the mirror partner until T3 exists.
6. Rewrite C4: combinatorial growth is the problem description and the reason per-combination remedies do not scale; it is not offered as what sharing fixes. Add the k1 argument and the exposure arithmetic (1.4).
7. Delete study 2.4 item 1; replace 2.4 by the ranked list in section 3 above.
8. Add the decomposition of 2.2 and state the conditional outcome of T1 in section 1: if shared minus (plain + exact mirror) is within noise, the architecture is not a contribution.
9. Section 1 (R0): apply all section 11 corrections in the text itself, not only in section 11 (Allard, CAPABLE, patent out of the precedent list; "multi-actuator simultaneous failure" listed as existing: UMC, JHA, ARER, DEFT, Higher-Order). What remains unfound must be worded with its scope and date, and with JAT and Damage-Aware named as unread.
10. Reclassify as agreed: Whitman and MetaMorph to B (MetaMorph marked unverified); UMC, DEFT, ARER-MetaRL, Joint-Health-Aware to C-partial; ReLimb wording per 11.1 #7; change the protocol's definition of B so that ROLT and COMPOSER fit.
11. ReLimb: mark as concurrent (this month), same robot class; list the two differences that survive (fault unit = arbitrary single-actuator subsets; leg sharing beyond the mirror) and note that the second depends on T1.
12. C2 "disputed in the literature": separate the comparisons that include a frame transformation (MASA) from those that do not (Higher-Order MLP-D, Body Transformer tokenizers, MASQ/MASH); the dispute is partly explained by that difference, and T4 is our test of it.
13. Multi-agent wording per section 4; add it to the "must not write" list as a positive rule, not only item 17.
14. Rename one of the two C-series (N9); every strength label must name seeds, condition, read point.
15. Keep every "not found" tied to the search log, and keep the Chinese-database gap and the two unread classic surveys visible in section 1, not only in section 10.

---

# Round 2 (synthesis_v2.CN.md, 2026-12-14)

Read: v2 sections 1, 2, 6, 12, 13 in full; sections 3-5, 7-11 not re-read (I take 13.1's mapping for B9-B12, B15 on trust except where noted). Main record re-checked only for the mirror arms.

## R2.1 My 15 items

Resolved in the text: B1-B8, B11, B13, B14 (checked). B9, B10, B12: resolved according to 13.1, not re-read. **B15 only partly**: section 1.6 names JAT and Damage-Aware but not the Chinese-database gap, the two unread classic surveys, or the missing IEEE Xplore search; add one line.

## R2.2 Own numbers

- **R18MML4999 is in the record**: section 7.73 addendum 3 ("§7.73 补记三", 12-14 18:2x, coordinator re-ran g18_table.py), lines about 11321-11325: dev .945 / .803 / .549 / .263 / .093; "all five classes unreadable against R18PHC5000" (rule: |difference| < 0.05); last-2500-iteration gains at most 0.018; tracking 0.334. Matches what the coordinator quoted. Checklist entry for the arm: line 11150 (mirror loss coefficient 4.0, target detached).
- **Missing from v2 and more relevant than MML**: the same addendum, lines about 11313-11319, has **R18AUG4999** (plain network + left-right mirror augmentation, Mittal): .947 / .639 / .382 / .198 / .102, i.e. k1 -0.170 and k2 -0.154 **below** the plain network at 5000, and still rising fast (last 2500 iterations: none +0.505, k1 +0.217; "learns later than the plain network", cause not established). Add it as a row in 2.1 and a line in 2.2.
- All other numbers in 2.1-2.4 match the record or are correctly marked as not yet in it. The 10000 difference row is computed from two-decimal values; say so.

## R2.3 Remaining must-fix (numbered)

1. **T1 reading rule, because of R18AUG.** A symmetry-constrained plain network may start late. (a) T1's primary read is 10000, not 5000, with the health check and the end-segment gain reported; (b) the contribution (b) is "shared minus the better of {plain, mirror-symmetric plain} at the same read point", otherwise a slow symmetric arm inflates it; (c) state in 12.2 that neither existing arm can stand in for T1 (MML is a soft constraint and flat; AUG is not exact equivariance and is delayed); (d) frame averaging doubles the forward passes: report it under compute.
2. **S1 wording.** "同参数量" cannot be promised (the two networks differ in size by construction): write "parameter counts and per-step compute reported side by side". "前后共享 + 腿坐标系重表达带来的收益" over-attributes: part (b) is a residual that also contains per-leg modularity and four gradient contributions per update; write "the remainder", split further only by T4. "At least 3 seeds" needs the user's consent under the no-multi-seed rule; say so in S1 as in T2b.
3. **S2 wording.** "跨腿复用在哪里有效、在哪里止步" presupposes that it is effective; the only front-rear evidence is negative. Write "whether, and where". In the conditional reading, Z2 is descriptive: "consistent with", not "shows".
4. **Section 1.1 / 1.4: "方法来源 MASA".** Write provenance as it is: same family of design as MASA, which precedes us and is cited as the precedent; list the differences factually (four leg modules instead of MASA's two on A1, front/rear flag, single-agent PPO). Do not write that the method was taken from MASA unless that is what happened.
5. **T1b and the first half of T4 are the same arm** (shared without frame re-expression). Merge.
6. Section 1.6: the line from R2.1 (B15).

No other objections to S1-S3. S3 is acceptable as worded.

---

# Round 3 (synthesis_v3.CN.md, 2026-12-14)

Read: v3 sections 1.1, 1.4-1.6, 2.1 (new rows), 2.2 R-f/R-f2, 6 S1-S2, 12.1 Z6, 12.2 T1/T4, 13.4. Nothing else re-read.

All six round-2 items are resolved in the text (T1 read rule in 1.5, 6 S1 and 12.2; residual wording and parameter/compute/seed wording in S1; "whether" in S2; MASA as prior work of the same family, reached independently, priority unchanged; T1b merged into T4; section 1.6 lists all holes; R18AUG and R18MML rows with record locations). No objection to S1-S3.

The T1 decision rule is **not yet complete enough to pre-register**: "noise" has no number and three branches are missing. Add these five lines to 12.2 T1 before the gate is opened; nothing else is required.

1. Decision classes: k2 and k3 (largest gap, most headroom); k1, k4, none reported, not decisive.
2. Noise bound per class: max(0.05, |shared seed 1 - shared seed 2| at the same read point), the bound already written in section 7.73 addendum 4 of the record. "Better of {plain, mirror-symmetric plain}" is chosen per class.
3. Outcomes at 10000: (b) > bound on both k2 and k3 -> positive; |(b)| <= bound on both -> architecture not a contribution; (b) < -bound on either -> negative; anything else -> undetermined, reported as such. All outcomes are provisional on one seed per plain arm; the sentence may enter a paper only after the multi-seed step the user has to approve.
4. Validity: the arm counts only if it passes the health check fixed in its checklist and its none-class is within 0.05 of the plain network at 10000. If not, the arm is invalid; it is not evidence that symmetry hurts, and (b) is not computed.
5. Late start: if the arm's last-2500-iteration gain on k2 or k3 exceeds 0.02 at 10000, continue it uninterrupted to 14500 and take the decision there against R18LSC 14499 with the same rule; no further extension.
