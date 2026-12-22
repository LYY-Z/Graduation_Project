"""Unit tests of analyze.py on synthetic numbers (plan v2, section 4 and 5). usage: python test_analyze.py"""
import copy
import itertools
import unittest

import analyze as A

SEEDS = dict(phc=(1, 2, 4, 5), msym=(1, 2, 3, 4), lsc=(1, 2, 3, 4))


def mk(lv, seeds=SEEDS, spread=0.002):
    """lv[net] = level, or (level k2, level k3)."""
    out = {}
    for n in A.NETS:
        l2, l3 = lv[n] if isinstance(lv[n], tuple) else (lv[n], lv[n])
        out[n] = {s: {1: l2 + spread * i, 2: l2 + spread * i, 3: l3 + spread * i, 4: l3 + spread * i}
                  for i, s in enumerate(seeds[n])}
    return out


def ok(seeds=SEEDS, **bad):
    out = {n: {s: 0.97 for s in seeds[n]} for n in A.NETS}
    for key, v in bad.items():
        n, s = key.split("_")
        out[n][int(s)] = v
    return out


def isaac(sr, seeds=SEEDS):
    pk = {k: A.stats(sr, k) for k in A.JUDGE_K}
    full = {n: {s: {**v, 0: 0.97} for s, v in sr[n].items()} for n in A.NETS}
    return dict(verdict=A.four_class(pk), sr=full)


UP = dict(phc=.3, msym=.4, lsc=.6)
DOWN = dict(phc=.3, msym=.6, lsc=.4)
FLAT = dict(phc=.40, msym=.41, lsc=.43)
MIXED = dict(phc=.3, msym=.4, lsc=(.6, .42))       # k2 leads, k3 within the bound


class Rule(unittest.TestCase):
    def total(self, mj, isa, healthy=None):
        return A.report(mk(mj), healthy or ok(), isaac=isaac(mk(isa)))["overall"]

    def test_classes(self):
        for lv, want in ((UP, A.HIGHER), (DOWN, A.LOWER), (FLAT, A.NODIFF), (MIXED, A.OPEN)):
            self.assertEqual(A.four_class({k: A.stats(mk(lv), k) for k in A.JUDGE_K}), want)

    def test_over_bound_but_one_pair_not_positive_is_open_not_nodiff(self):
        sr = mk(UP)
        for k in (1, 2, 3, 4):
            sr["lsc"][1][k] = 0.38
            for s in (2, 3, 4):
                sr["lsc"][s][k] = 0.75
        pk = {k: A.stats(sr, k) for k in A.JUDGE_K}
        self.assertGreater(pk[2]["delta"], 0)
        self.assertLess(pk[2]["pair_min"], 0)
        self.assertNotIn(A.four_class(pk), (A.HIGHER, A.NODIFF))

    def test_sixteen_pairs_and_pooled_spread_with_different_seed_sets(self):
        sr = mk(UP, spread=0.1)
        st = A.stats(sr, 2)
        self.assertEqual(st["n_pairs"], 16)
        sd = 0.1 * (5 / 3) ** 0.5                                  # sample sd of 0, .1, .2, .3
        self.assertAlmostEqual(st["s"], sd)
        self.assertAlmostEqual(st["bound"], 2 * sd)
        three = dict(SEEDS, phc=(1, 2, 4))
        st = A.stats(mk(dict(phc=.5, msym=.4, lsc=.6), three, spread=0.1), 2)
        self.assertEqual((st["control"], st["n_pairs"]), ("phc", 12))
        self.assertAlmostEqual(st["s"], ((2 * 0.01 + 3 * sd ** 2 + 3 * sd ** 2) / 8) ** 0.5)

    def test_consistent_partial_inconsistent_unreadable(self):
        self.assertEqual(self.total(UP, UP), "一致")
        self.assertEqual(self.total(MIXED, UP), "部分一致（k=2）")
        self.assertEqual(self.total(DOWN, UP), "不一致")
        self.assertEqual(self.total(FLAT, UP), A.UNREADABLE)
        self.assertEqual(self.total(DOWN, DOWN), "一致（四腿共用较低）")
        self.assertEqual(self.total(UP, DOWN), "不一致")
        self.assertEqual(self.total(FLAT, DOWN), A.UNREADABLE)

    def test_isaac_not_higher_never_gives_plain_consistent(self):
        for isa in (DOWN, FLAT, MIXED):
            for mj in (UP, DOWN, FLAT, MIXED):
                self.assertNotEqual(self.total(mj, isa), "一致")
        for isa in (FLAT, MIXED):
            self.assertEqual(self.total(UP, isa), "不作一致性判断")

    def test_merge_table_complete(self):
        lead = {2: dict(leads=False), 3: dict(leads=False)}
        for i, m in itertools.product((A.HIGHER, A.NODIFF, A.LOWER, A.OPEN),
                                      (A.HIGHER, A.NODIFF, A.LOWER, A.OPEN, A.UNREADABLE)):
            out = A.merge(i, m, lead)
            self.assertEqual(out == "一致", i == m == A.HIGHER)
            if i in (A.NODIFF, A.OPEN):
                self.assertEqual(out, "不作一致性判断")
        with self.assertRaises(ValueError):
            A.merge("正面", A.HIGHER, lead)

    def test_one_invalid_network_blocks_the_comparison(self):
        # review M1: the symmetric network is invalid and therefore low; the plain network becomes the control
        sr = dict(phc=.3, msym=.1, lsc=.6)
        healthy = ok(**{f"msym_{s}": 0.70 for s in SEEDS["msym"]})
        rep = A.report(mk(sr), healthy, isaac=isaac(mk(UP)))
        self.assertEqual((rep["mujoco"]["verdict"], rep["mujoco"]["reason"]), (A.UNREADABLE, "有效性不满足"))
        self.assertEqual(rep["overall"], A.UNREADABLE)
        self.assertEqual(self.total(UP, UP, ok(lsc_3=0.89)), A.UNREADABLE)     # a single model is enough

    def test_validity_reference_is_the_plain_network(self):
        h = ok(phc_1=0.99, phc_2=0.96, phc_4=0.96, phc_5=0.96, lsc_1=0.91)
        v = A.validity(h)
        self.assertTrue(v["phc"][1])          # 0.99 vs mean of the other plain seeds 0.96
        self.assertFalse(v["lsc"][1])         # >= 0.90 but 0.057 below the plain mean
        self.assertFalse(A.validity(ok(msym_2=0.899))["msym"][2])

    def test_floor(self):
        low = dict(phc=.01, msym=.02, lsc=.09)
        rep = A.report(mk(low), ok(), isaac=isaac(mk(UP)))
        self.assertEqual(rep["mujoco"]["verdict"], A.UNREADABLE)
        self.assertIn("触底", rep["mujoco"]["reason"])

    def test_without_isaac_no_overall(self):
        self.assertEqual(A.report(mk(UP), ok())["overall"], "待 Isaac 结论")

    def test_isaac_input_is_cross_checked(self):
        bad = isaac(mk(FLAT))
        bad["verdict"] = A.HIGHER
        with self.assertRaises(AssertionError):
            A.report(mk(UP), ok(), isaac=bad)

    def test_dynamic_arm_reported_without_changing_the_verdict(self):
        dyn = {n: {s: {k: v[k] for k in (2, 3)} for s, v in mk(DOWN)[n].items()} for n in A.NETS}
        rep = A.report(mk(UP), ok(), dyn=dyn, isaac=isaac(mk(UP)))
        self.assertEqual(rep["overall"], "一致")
        self.assertTrue(rep["dynamic_friction_arm"]["differs_from_main"])

    def test_seeds_1_2_descriptive(self):
        self.assertEqual(A.report(mk(UP), ok())["seeds_1_2_only"]["per_k"][2]["n_pairs"], 4)

    def test_large_degradation_flag(self):
        rep = A.report(mk(dict(phc=.2, msym=.22, lsc=.29)), ok(), isaac=isaac(mk(UP)))
        self.assertEqual(rep["large_degradation_k"], [1, 2, 3, 4])
        self.assertEqual(A.report(mk(UP), ok(), isaac=isaac(mk(UP)))["large_degradation_k"], [])

    def test_diverged_hold(self):
        share = A.diverged_share({"phc": [dict(all=dict(diverged=3, n=1000))], "msym": [dict(all=dict(diverged=1, n=1000))],
                                  "lsc": [dict(all=dict(diverged=0, n=1000))]})
        self.assertEqual(A.report(mk(UP), ok(), diverged=share)["diverged_hold"], ["phc"])


class Files(unittest.TestCase):
    model = dict(net="phc", seed=1, npz_md5="w")

    def run_dict(self, stage):
        opts = dict(A.DEFAULT_OPTS, friction="dynamic" if stage == "dyn" else "static")
        md5 = dict(weights="w", xml="x", classes=None if stage == "healthy" else "c", **{"sim.py": "a", "policy.py": "b",
                                                                                       "run_eval.py": "r"})
        if stage == "healthy":
            classes = [dict(dead=[], n=4000, success=.97)]
        else:
            ks = (2, 3) if stage == "dyn" else (1, 2, 3, 4)
            classes = [dict(dead=list(range(k)), success=.5, n=50 if stage == "dyn" else (500 if k == 1 else 100))
                       for k in ks for _ in range(A.CLASS_COUNT[k])]
        return dict(net="phc", train_seed=1, scenario_seed=1, chunk=10, opts=opts, md5=md5, classes=classes)

    def test_accepts_frozen_settings(self):
        ref = {}
        for stage in ("healthy", "dev", "dyn"):
            A.check_run(self.run_dict(stage), self.model, stage, ref)

    def test_rejects_deviations(self):
        def breaks(stage, edit):
            r = copy.deepcopy(self.run_dict(stage))
            edit(r)
            with self.assertRaises(AssertionError):
                A.check_run(r, self.model, stage, {"sim.py": "a"})

        breaks("dev", lambda r: r.update(chunk=25))
        breaks("dev", lambda r: r.update(scenario_seed=2))
        breaks("dev", lambda r: r["classes"].pop())
        breaks("dev", lambda r: r["classes"][0].update(n=100))
        breaks("dev", lambda r: r["opts"].update(impratio=10.0))
        breaks("dev", lambda r: r["md5"].update(weights="other"))
        breaks("dev", lambda r: r["md5"].update({"sim.py": "changed"}))
        breaks("healthy", lambda r: r["classes"][0].update(n=1000))
        breaks("dyn", lambda r: r["opts"].update(friction="static"))


if __name__ == "__main__":
    unittest.main(verbosity=1)
