#!/usr/bin/env python3
"""ro_test.py -- unit tests of the decision rules (hand-made numbers, every category word, the 0.05 boundary) and of the hard seal gate.
Run: ro_test.py            (uses no evaluation data except one existing old-key file for the positive gate case, if present)"""
import os, sys, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import ro_lib as L
from ro_lib import HI, NS, LO, UN

N = 0
def eq(a, b, what):
    global N
    N += 1
    assert a == b, f"FAIL {what}: got {a!r}, expected {b!r}"

def cat(b2, b3, h=(0.05, 0.05), p2=(0.01,), p3=(0.01,)):
    return L.category({"k2": b2, "k3": b3}, {"k2": h[0], "k3": h[1]}, {"k2": list(p2), "k3": list(p3)})

# ---- categories
eq(cat(0.08, 0.11), HI, "higher")
eq(cat(0.01, -0.02), NS, "not separable")
eq(cat(-0.08, 0.00), LO, "lower (one class)")
eq(cat(0.20, -0.06), LO, "lower wins over a higher class")
eq(cat(0.08, 0.02), UN, "undetermined: one class over, one not")
eq(cat(0.08, 0.11, p2=(0.01, 0.0)), UN, "undetermined: a cross pair equal to 0")
eq(cat(0.08, 0.11, p3=(0.2, -0.001)), UN, "undetermined: a negative cross pair")
# boundary exactly 0.05 (float noise 0.55-0.50 = 0.050000000000000044)
eq(cat(0.55 - 0.50, 0.55 - 0.50), NS, "b == h == 0.05 is not 'higher'")
eq(cat(0.050000001, 0.050000001), HI, "just above 0.05")
eq(cat(0.50 - 0.55, 0.0), NS, "b == -h is not 'lower'")
eq(cat(-0.050001, 0.0), LO, "just below -0.05")
eq(cat(0.06, 0.06, h=(0.061, 0.05)), UN, "own h per class")
eq(L.category({"k3": 0.06}, {"k3": 0.05}, {"k3": [0.01]}), HI, "H6 k3 only higher")
eq(L.category({"k3": 0.01}, {"k3": 0.05}, {"k3": [0.01]}), NS, "H6 k3 only ns")
eq(L.why_undetermined({"k2": 0.08, "k3": 0.02}, {"k2": 0.05, "k3": 0.05}, {"k2": [1, -1], "k3": [1]}), "k2 均值差过界但有 1 个交叉配对 <= 0；k3 均值差未过界", "why")
# ---- s and h
eq(round(L.pooled_s([0.0, 0.1], [0.2, 0.2], [0.3, 0.3]), 10), round(float(np.sqrt(0.005 / 3)), 10), "pooled s by df")
eq(round(L.pooled_s([0.0, 0.1, 0.2], [0.5]), 10), 0.1, "pooled s with a 1-seed arm (T5b)")
eq(L.h_main([0.5, 0.5], [0.4, 0.4], [0.3, 0.3]), 0.05, "h floor")
eq(round(L.h_main([0.0, 0.1], [0.0, 0.1], [0.0, 0.1]), 6), round(2 * float(np.std([0, .1], ddof=1)), 6), "h = 2s")
eq(L.h_pair([0.5, 0.5], [0.4, 0.4], 0.07), 0.07, "h_pair takes h_main when larger")
eq(len(L.cross([1, 2, 3, 4], [1, 2, 3, 4])), 16, "16 cross pairs")
# ---- T3 16 cells
eq(len(L.T3CELL), 16, "16 cells")
for k, v in {(HI, HI): "S3", (HI, NS): "S1", (HI, LO): "S1", (HI, UN): "S1", (NS, HI): "S2", (NS, NS): "S5", (NS, LO): "S4", (NS, UN): "S4"}.items():
    eq(L.T3CELL[k], v, f"T3 {k}")
for i in (LO, UN):
    for j in (HI, NS, LO, UN):
        eq(L.T3CELL[(i, j)], "S4", "T3 S4 rows")
# ---- T5a (rulings 1, 2)
def t5a(d5, d10, per=None, h=0.05):
    D = {5000: dict(k2=d5, k3=d5), 10000: dict(k2=d10, k3=d10)}
    S = per or {r: {k: [D[r][k], D[r][k]] for k in ("k2", "k3")} for r in D}
    return L.t5a_rule(D, S, {r: dict(k2=h, k3=h) for r in D})
eq(t5a(0.05, -0.05), NS, "T5a |d| == h")
eq(t5a(-0.08, -0.09), "有差", "T5a difference")
eq(t5a(-0.02, -0.09), "有差", "T5a ruling 1: 5000 inside the bound, same sign")
eq(t5a(0.0, -0.09), UN, "T5a 5000 exactly zero has no sign")
eq(t5a(0.02, -0.09), UN, "T5a 5000 of opposite sign")
eq(t5a(-0.09, -0.05), UN, "T5a 10000 == h is not over (5000 over)")
eq(t5a(-0.09, -0.02), UN, "T5a over at 5000 only")
eq(t5a(0.08, -0.09), UN, "T5a sign flip")
eq(t5a(-0.08, -0.09, per={r: dict(k2=[-0.2, 0.01], k3=[-0.1, -0.1]) for r in (5000, 10000)}), UN, "T5a one seed of other sign")
# ---- B4 mirror baseline on the same class subset (ruling 6)
r = L.Reading()
r.cls["D0.5"] = {(0, 1): 0.2, (0, 5): 0.6, (4, 6): 0.8}          # (0, 1) collides
eq(round(r.kvals(keep=L.b4_keep("mirror"))["k2"], 10), 0.7, "mirror condition and its d=0 baseline drop the colliding class")
eq(round(r.kvals(keep=L.b4_keep("drop"))["k2"], 10), round(1.6 / 3, 10), "other conditions use all classes")
# ---- T5b
eq(L.t5b_rule(0.36, [0.25, 0.24, 0.26, 0.25]), "S_UP", "T5b up")
eq(L.t5b_rule(0.35, [0.25, 0.25, 0.25, 0.25]), "S_UP", "T5b exactly 0.10")
eq(L.t5b_rule(0.36, [0.10, 0.20, 0.30, 0.40]), "S_ASIS", "T5b above mean+0.10 needs above max (mean .25, max .40)")
eq(L.t5b_rule(0.28, [0.25] * 4), "S_NONE", "T5b exactly 0.03")
eq(L.t5b_rule(0.30, [0.25] * 4), "S_ASIS", "T5b between")
# ---- B1 confirmation
eq(L.b1_confirm(dict(k2=[0.90, 0.90], k3=[0.80, 0.80]), dict(k2=[0.95, 0.95], k3=[0.85, 0.75])), True, "B1 |d| == 0.05 confirmed")
eq(L.b1_confirm(dict(k2=[0.90, 0.90], k3=[0.80, 0.80]), dict(k2=[0.9501, 0.95], k3=[0.80, 0.80])), False, "B1 not confirmed")
# ---- mirroring / collisions / t quantile
eq(L.mirror_cls((0, 9)), (1, 8), "mirror ids")
eq(L.mirror_cls(L.mirror_cls((3, 4, 6, 11))), (3, 4, 6, 11), "mirror involution")
eq((L.collides((0, 1)), L.collides((0, 5)), L.collides(())), (True, False, False), "collision")
for df, q in ((1, 12.706), (2, 4.303), (6, 2.447), (9, 2.262), (30, 2.042)):
    eq(round(L.t_ppf(0.975, df), 3), q, f"t quantile df={df}")

# ---- the hard gate
def refused(fn, what):
    global N
    N += 1
    try:
        fn()
    except L.Sealed as e:
        print(f"  gate refused ({what}): {e}")
        return
    except Exception as e:
        raise AssertionError(f"FAIL gate {what}: other error {e!r}")
    raise AssertionError(f"FAIL gate {what}: not refused")

saved = L.MARK
L.MARK = os.path.join(tempfile.gettempdir(), "ro_no_such_marker_%d" % os.getpid())
refused(lambda: L.GATE.load(f"{L.CA}/G1W_R18LSCS310000_main0.npz", "R18LSCS310000", "go2w_r18lsc_s3"), "new seed-3 main reading")
refused(lambda: L.GATE.load(f"{L.CA}/G1W_R18A1S19999_main0.npz", "R18A1S19999", "go2w_r18a1_s1"), "A1 reading")
refused(lambda: L.GATE.load(f"{L.EQ}/EQ_B3_R18LSC10000_main0.npz", "R18LSC10000", "go2w_r18lsc_s1"), "backlog (B3) file of an old key")
refused(lambda: L.GATE.load(f"{L.CA}/G1W_R18LSCS310000_main0.npz", "R18LSC10000", "go2w_r18lsc_s1"), "new file passed off under an old key")
refused(lambda: L.GATE.load(f"{L.CA}/../ca/G1W_R18LSCS410000_main0.npz", "R18LSCS410000", "go2w_r18lsc_s4"), "seed-4 reading via another path")
old = f"{L.CA}/G1W_R18LSC10000_fa0.npz"
if os.path.exists(old):
    L.GATE.load(old, "R18LSC10000", "go2w_r18lsc_s1"); eq(True, True, "old key opens"); print("  gate allowed: old key R18LSC10000")
L.MARK = saved
print(f"ALL PASS ({N} checks)")
