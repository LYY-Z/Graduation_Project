# Referee review: probe on unseen triple-fault combinations (G34), before launch

Date 2026-12-18. Referee B, independent. Nothing was run on the server and no project file was changed; this is the only file written. One local enumeration (pure arithmetic on the fold rule, no simulation) is reported in section 2.

Read: `04_research/method_design/probe_unseen_combos_2026-12-18.CN.md` (all 248 lines); main record `05_experiments/capability_map/cause_analysis_2026-12-07.CN.md` section 7.76 addendum 7 (from line 12297) and 7.76 items 1, 2, 5; external reviewer's protocol `04_research/novelty/motivation_survey_2026-12-14/00_main.CN.md` sections 3.1-3.4. Report sections 7.4-7.5 and 9.1-9.2 were not re-read (headings only); I rely on the protocol file they summarise.

Terms: fold 甲/乙 = the two halves of the 256 one-fault-per-leg triples; V = success on the triples a model was trained on; U = success on the triples withheld from it; ali / fix / msym = shared-aligned, shared-fixed, mirror-averaged plain.

**Verdict: do not launch as planned. Four blocking items (B1-B4), all cheap; with them the first batch changes from {ali, fix, msym on 甲} to {ali on 甲, ali on 乙, msym on 甲}, with four-fault supersets of withheld triples excluded.** The preparation work itself (switches, unit tests, dry diffs, smoke, load test) is sound and reusable.

---

## 1. Question 1: the reading rule, one fold, use of three slots

### 1.1 The gap from one fold is not interpretable as a go/no-go

Plan section 6 item 5 and section 7 item 7 already say that V - U from one fold contains the difficulty difference between the two halves. A go/no-go then rests on a number whose confound is admitted and unmeasured. The fold is well balanced on single motors, pairs, type combinations and wheel counts (plan 2.1), but success on triples is exactly a three-way property, which the balance does not control. The only evidence on fold difficulty is from Part 0, on 60 one-sided classes split 25/35 (record 7.76 addendum 7), which is too small and one-sided to bound it.

Two things remove the confound; both are needed in different places.

- **Cross-over (new training).** The same arm trained on 甲 and on 乙. Each of the 256 triples is then once seen and once unseen, and gap = mean over triples of (seen - unseen). Composition cancels exactly. What remains is run-to-run noise between two trainings.
- **All-seen reference on the same evaluation lines (evaluation only).** Run the four fold evaluation lines on the existing models that saw every triple at the same budget: R18LSC 10000 seeds 1 and 2, R18MSYM 10000 seeds 1 and 2. This gives (i) the fold difficulty difference D0 = success(甲) - success(乙) per architecture under full training, (ii) its seed-to-seed spread, which is the empirical noise of every statistic in the plan (the 0.05 in plan 7.3 currently has no measured basis for 128-class means), and (iii) a direct, composition-free reading for a single fold: **cost of not seeing = reference(withheld half) - U**, on the same triples. About 4 x 4 lines of about 2 minutes each.

### 1.2 The decision rule as written

- The executor's interpretation ("no room" only if the gap is at most 0.05 for all arms on both the 128 set and the 64 primary set) is acceptable and conservative. Keep it.
- Missing: a validity condition. An arm counts only if its health checks pass and its dev none / k1 / k2 are within 0.05 of its all-seen reference at 10000 (those three distributions are untouched by the hold-out). Otherwise the run is invalid and yields neither go nor no-go. Plan 7.6 reports these numbers but gives them no role.
- Missing: what a null means. See section 2: with the leak left in, a null cannot be a no-go.
- Name clash: the plan's "G = V - U" per arm is not the protocol's G (protocol 3.4: G = difference of the gap between fixed and aligned). Rename the probe quantity (for example "seen-unseen gap g") before any number is written, or the two documents will be read against each other.
- A gap that exists for msym but not for ali is a "go" of a different kind (sharing helps composition). The rule's second branch covers it; say so explicitly.

### 1.3 Best use of three slots for the first batch

| Slot | Run | Why |
|---|---|---|
| 1 | ali trained on 甲 | current network |
| 2 | ali trained on 乙 | cross-over: the only composition-free gap for the network the project actually uses |
| 3 | msym trained on 甲 | the simple baseline; read through "reference(乙) - U" against R18MSYM 10000, and through V - U corrected by the measured D0 |

plus the evaluation-only reference lines of 1.1, queued before the trainings finish.

The fix arm is dropped from the first batch. It answers a mechanism question (does front-rear alignment matter for unseen triples) that only exists if there is a gap at all, it has no all-seen reference, and with one fold its number would be the least interpretable of the three. It goes into the second batch, both folds, only if the first batch says "go".

Reading of the first batch (to be written into plan section 7 before launch):
1. Primary statistic, ali: cross-over gap on the 64 + 64 primary triples; the 256 set as supplement.
2. msym: cost of not seeing = R18MSYM10000(乙) - U_msym(乙), and (V - U) - D0_msym as a second view; both must agree in sign and side of the bound to count.
3. Bound: max(0.05, twice the seed-to-seed spread of the corresponding all-seen statistic measured in 1.1).
4. No room: ali cross-over gap and both msym statistics at or below the bound, on both sets, all runs valid. Go: any of them above the bound on the primary set. Anything else: undetermined, and the next run is msym on 乙.

## 2. Question 2: leakage

- **Singles and pairs being seen does not invalidate "unseen".** It defines the regime: familiar elements in a new three-leg arrangement (protocol 3.2 says so). Every sentence must carry that qualifier.
- **Four-fault supersets do invalidate a null.** Enumeration with the protocol's fold(): of the 1820 four-fault sets, 1200 contain at least one withheld triple (240 of the 256 four-leg sets, 960 of the 1152 three-leg sets, none of the 412 sets on one or two legs), and every withheld triple has 13 four-fault supersets. With about 54-56 episodes per four-fault set per 10000 iterations and about 183 per triple under the base recipe (record 7.76 item 5), the policy would meet each "unseen" triple in roughly 700 episodes with one further motor dead, about four times the exposure the triple itself would have had. A gap that survives this is a strong go; a null says nothing about whether the gap would exist under isolation. Since a no-go is the stated purpose (plan section 1) and, in my expectation, the likelier outcome, the probe as planned cannot deliver its own conclusion.
- **Required:** exclude four-fault sets that contain a withheld triple, by the same rejection-redraw inside k = 4 (620 sets remain; fault-count proportions unchanged), with a unit test (zero occurrences in 1e6 draws; proportions; uniformity over the 620) and the `[HOLD]` line extended to count supersets (must be 0). This is the protocol's isolation rule (3.3 item 2) in its mildest form; whole-leg sampling contains no cross-leg triple and can stay. Consequence to state in the plan: k4 training is concentrated on 620 sets (about 2.9 times the exposure each), so the dev k4 number of the probe runs is not comparable with the base, and k3 dev classes that are not one-per-leg may shift. The cross-over gap is unaffected because both folds get the same treatment. The all-seen reference of 1.1 then differs from the probe in the k4 recipe as well; that is why the ali decision rests on the cross-over and the reference is the noise estimate and the msym reading, with this difference disclosed.
- If the coordinator keeps four-fault sampling unchanged instead, the rule must say in advance: a null is "no gap under the project's own training distribution" and is **not** a no-go for the direction; an isolated run is then still owed. I do not recommend this: it spends seven hours and three slots on a run whose likelier outcome decides nothing.

## 3. Question 3: msym keeps the 8-dimensional encoded context

Acceptable for the probe, not a confound of the go/no-go: the decision uses differences within one arm (seen against unseen, or against that arm's own all-seen reference), and the context path is constant within the arm. It is a confound of every cross-arm number (U_ali - U_msym, the protocol's E). Conditions: label the arm "R18MSYM as is (encoded context)" in every table; no sentence that attributes a cross-arm difference on unseen triples to weight sharing; if the second batch is run for a paper-grade statement, the raw-context msym of protocol 3.1 is owed then. The ali-fix comparison is not affected (same path).

## 4. Question 4: redistribution of the withheld probability

The plan redistributes the withheld mass over the other 432 triples; the measured ratio for seen triples is 1.30 (plan 4.2 H4; theory 560/432 = 1.296; I did not find a factor 1.42 in the plan). Effect on the reading:

- Seen triples get about 30 % more episodes than in the base. Doubling all exposure (5000 to 10000 iterations) moved LSC's k3 by about +0.04 (0.504 to 0.540), so 30 % more on k3 alone is worth at most about 0.01-0.02 on V. The direction is to enlarge V - U, that is, toward "go". A null is therefore safe; a gap just above the bound (0.05-0.07) must be reported with this caveat.
- In the cross-over both folds receive the same boost, so it does not bias the comparison between folds.
- For the composition-free reading "reference - U" the boost does not enter U's side at all.
- Not required, but cleaner if a second batch is run: keep each seen triple at its base probability and move the freed mass to the healthy class, so that "seen" equals the base exposure.

Not blocking.

## 5. Question 5: unit tests, dry diffs, evaluation lines

Sufficient: H1-H4 for the triple hold-out; L1-L4 for the fixed arm; dry diffs; smoke with required and forbidden log lines; evaluation load test with per-robot check of the dead-motor set; end-of-training exposure check (all 128 seen triples actually triggered).

Insufficient or missing:
1. The k = 4 exclusion of section 2 and its tests (new).
2. Normalisation for the fixed arm: the plan states that the statistics stay four-view averaged, but no test asserts it. Add: with the same runner statistics, the normalisation tensors with the switch on equal those with the switch off. (Only needed when the fix arm is run.)
3. Evaluation lines for the all-seen reference models (1.1): same four lines, dry-compared field by field with the probe lines apart from key and checkpoint; for msym with the `GRAM_MIRROR_AVG=1 W_P0_MAVG_DEP=1` prefix.
4. The read script must implement, and its selftest must cover, the cross-over gap per triple, the reference-based cost, D0, the bound from the reference seeds, and the validity condition; it must print class counts and the per-orbit (four positional images) breakdown for the primary set.
5. State in the plan that the evaluation scenarios are identical across models for the same line (same seeds), or that they are not; the plan (6 item 7) says common random numbers were not adopted, which is acceptable, but then per-triple differences between models are noisy at about 0.07 per triple and only set means are read.

---

## 6. Blocking list

- **B1.** One fold gives no interpretable gap. First batch = ali on 甲, ali on 乙, msym on 甲 (section 1.3); fix arm deferred to the second batch.
- **B2.** Exclude four-fault supersets of withheld triples (1200 of 1820 sets contain one; about four times the triple's own exposure), with unit test and `[HOLD]` count; or else pre-register that a null is not a no-go.
- **B3.** Before reading any probe number, evaluate the existing all-seen models (R18LSC and R18MSYM, 10000, both seeds) on the four fold lines; derive D0, the noise bound and the reference-based cost from them. Evaluation only.
- **B4.** Complete the pre-registered rule: validity condition (health checks; dev none / k1 / k2 within 0.05 of reference), statistics and bound of section 1.3, the "undetermined" branch, and rename the probe's G so that it does not collide with the protocol's G.

Not blocking: encoded context in msym (label and restrict wording, section 3); redistribution factor 1.30 (direction stated, section 4); items 2 and 5 of section 5.

---

# Re-check of the revised plan (second version, 2026-12-18)

Read: the revised `probe_unseen_combos_2026-12-18.CN.md` in full (312 lines). The reference numbers in its section 5 are taken as reported by the executor (`results/p0/p34_ref.txt`); I did not see the raw file. Nothing was run.

**NO REMAINING OBJECTIONS. The first batch (aliA, aliB, msymA) may be launched as written.**

| Item | Status | Where |
|---|---|---|
| B1 one fold not interpretable; first batch = ali on both folds + msym on 甲; fix deferred | resolved | plan 2.2 (fixA/fixB behind a separate gate, only after "go"; msymB only after "undetermined") |
| B2 four-fault supersets of withheld triples excluded, with tests and log count | resolved | plan 3 (redraw inside k = 4; 1200 of 1820 flagged, 620 remain, matching my enumeration); unit test H5 on both folds; `[HOLD]` line counts supersets and the control script stops on any occurrence; consequences (dev k4 not comparable, about 2.9 times exposure) written before data |
| B3 all-seen reference on the fold lines before any probe number | resolved | plan 2.3 and 5: fold difficulty difference at most 0.015 in absolute value; seed spreads 0.017-0.032; bounds 0.050 (shared, both sets), 0.065 / 0.051 (mirror plain, all / primary), fixed before probe data |
| B4 complete rule: validity, statistics, bound, undetermined branch, rename | resolved | plan 7 items 3-6; quantity renamed d; selftest covers the three outcomes, invalid runs and disagreement of the two mirror-plain views |

Non-blocking items of the first review (label "R18MSYM as is", no cross-arm attribution, exposure caveat for a marginal reading, normalisation test N1, statement on evaluation seeds) are also in the text (plan 2.2, 3, 4.1, 4.2, 7.8).

No new blocking objection arises from the revision. Two remarks for the read-out, neither a condition for launch:

1. The two mirror-plain statistics share U and differ only by (V of the probe run on 甲) minus (reference on 甲), i.e. by the effect of the changed recipe (seen triples at 1.3 times, four-fault sets concentrated) plus seed noise. Print that difference with the result. If its absolute value exceeds the mirror-plain bound, the reference-based cost is not a clean reading and the mirror-plain arm should be reported as undetermined even if both statistics fall on the same side.
2. A "no-go" sentence must carry, besides the qualifier already required in plan 7.8, "one seed, 10000 iterations, withheld half of the one-fault-per-leg triples, four-fault training restricted to 620 sets". It closes the direction for this setting only.
