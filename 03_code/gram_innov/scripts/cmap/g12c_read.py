"""12-13 §7.61 12-C readout (plan item 12, "复审后再改定"; rules written before the results). Single seed.
go2w_bplc3k = PLAIN-CONT (go2w_bplainc_s1 model_15996) continued 3000 its; dev big classes W dep strict cont at model_16500 / 17000 /
17500 / 18000 / 18500 / 18995 (= +504 .. +2999; ids P12C<ck>W_BPLC3K_<blk>). Main reading only on the total increase of the last
checkpoint (+2999) over PLAIN-CONT (G1W_BPLC_<blk>, model_15996): k3 and k4 both >= +0.06 -> "more training still improving";
both <= +0.02 -> "more training has plateaued"; otherwise "unreadable, reported as is". The per-checkpoint numbers and the linear
slope (least squares over the 7 points incl. PLAIN-CONT, per 1000 its) are reported only. Usage: g12c_read.py [--out results/p0/g12c_read.json]"""
import json, sys
import numpy as np
sys.argv_ = sys.argv; sys.argv = [sys.argv[0]]
exec(open("scripts/cmap/p1_a3d_read.py").read().split("R = {")[0])
sys.argv = sys.argv_
CK = [(16500, 504), (17000, 1004), (17500, 1504), (18000, 2004), (18500, 2504), (18995, 2999)]
for c, _ in CK: DPRE[c] = f"P12C{c}W"
P = dev("BPLC", 1500); pts = [(0, P)] + [(d, dev("BPLC3K", c)) for c, d in CK]
out = {"rules": __doc__}
if any(v is None for _, v in pts): print("evals incomplete:", [d for d, v in pts if v is None])
else:
    for d, v in pts: print(f"+{d:<5} " + " ".join(f"{c} {v[c]:.3f}" for c in v))
    inc = {c: pts[-1][1][c] - P[c] for c in P}
    x = np.array([d for d, _ in pts]) / 1000.0
    slope = {c: float(np.polyfit(x, [v[c] for _, v in pts], 1)[0]) for c in P}
    r = ("more training still improving" if inc["k3"] >= 0.06 and inc["k4"] >= 0.06 else
         "more training has plateaued" if inc["k3"] <= 0.02 and inc["k4"] <= 0.02 else "unreadable, reported as is")
    out.update(points={d: v for d, v in pts}, increase_2999=inc, slope_per_1000=slope, reading=r)
    print("increase +2999 vs PLAIN-CONT: " + " ".join(f"{c} {v:+.3f}" for c, v in inc.items()))
    print("slope per 1000 its (report only): " + " ".join(f"{c} {v:+.4f}" for c, v in slope.items()))
    print("reading:", r)
if len(sys.argv) > 2 and sys.argv[1] == "--out":
    json.dump(out, open(sys.argv[2], "w"), indent=1, default=str)
