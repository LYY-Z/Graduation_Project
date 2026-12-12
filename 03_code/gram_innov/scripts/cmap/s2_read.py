"""12-12 §7.60 S2 readout (master plan v3 branch-B supplement item 11 + "复审后补定"; rules written before the results).
S2 = go2w_s2rw (bbasex 14497 + 1500, GRAM_FF_KP 0.1125/0.09375/0.09375/0.35/0.35) vs PLAIN-CONT = go2w_bplainc_s1 (same switches without
GRAM_FF_KP, same seed / start / length, no teacher-combination sampling in either). Dev set W dep strict cont, big classes none / k1..k4
(dev() of p1_a3d_read.py, G1W_<KEY>_<blk> at model_15996). d = S2 - PLAIN-CONT per class.
Readings (single seed): k3 and k4 both >= +0.03 -> "redistribution effective at the big-class level" (not by itself "sharing between
combinations"); k3 and k4 both within +-0.015 -> "no within-class sharing measurable at this data amount"; any of none / k1 / k2
< -0.03 -> "redistribution has a cost" (reported alongside); otherwise "unreadable (single seed)".
Usage (from gram_innov): s2_read.py [--out results/p0/s2_read.json]"""
import json, sys
sys.argv_ = sys.argv; sys.argv = [sys.argv[0]]
exec(open("scripts/cmap/p1_a3d_read.py").read().split("R = {")[0])
sys.argv = sys.argv_
a, b = dev("BS2RW", 1500), dev("BPLC", 1500)
out = {"rules": __doc__}
if a and b:
    d = {c: a[c] - b[c] for c in a}
    r = ("redistribution effective at the big-class level" if d["k3"] >= 0.03 and d["k4"] >= 0.03 else
         "no within-class sharing measurable at this data amount" if abs(d["k3"]) <= 0.015 and abs(d["k4"]) <= 0.015 else "unreadable (single seed)")
    cost = [c for c in ("none", "k1", "k2") if d[c] < -0.03]
    out.update(S2=a, PLAINC=b, d=d, reading=r, cost_classes=cost)
    print("class   S2     PLAINC  d"); [print(f"{c:5s} {a[c]:.3f}  {b[c]:.3f}  {d[c]:+.3f}") for c in a]
    print("reading:", r, "| cost:", cost or "none")
else:
    print("evals incomplete:", {"BS2RW": a is not None, "BPLC": b is not None})
if len(sys.argv) > 2 and sys.argv[1] == "--out":
    json.dump(out, open(sys.argv[2], "w"), indent=1, default=str)
