"""12-12 §7.59 G1b readout (master plan v3, branch B supplement item 10 + "审稿后补定"; rules written before the results).
Same per-robot metric and files as p1_a3d_read.py / p1_vrho_read.py: W cell, dep, strict cont; teacher combinations = 5 lines x
direct/mirror (P1TW_<k>_<KEY>, model_15996); dev big classes none / k1..k4 = mean over combinations (G1W_<KEY>_<blk>). All at it 1500.
Method M-rho (rho 0.3) seeds 2/3/4 = P1G03S2/S3/S4; control seeds 2/3/4 = P1C2/P1C3/P1C4.
(a) mean over 3 method seeds - mean over 3 control seeds on the teacher combinations >= 0.144 (the three same-seed differences listed,
    not a criterion).
(b) per dev big class: d = method mean - control mean, SE = sqrt(var_m/3 + var_c/3) (sample variances, ddof 1).
    pass = every class d >= -0.03; fail = any class d < -0.03 - 2 SE; else between ("cost clearly reduced, not shown removed";
    k3 / k4 intervals d +- 2 SE given).
(c) per dev big class: method mean - BBASEX >= -0.03.
Outcome: (a) & (b) pass & (c) -> candidate established; (a) & (b) between & (c) -> continue with the weaker claim only; else not
established. k3 / k4 with d in [-0.03, 0) listed separately.
Side arms (seed 1, not in the gate): rho 0.1 (P1V01) and lr-replay (P1LR1) vs control mean; control mean for the side arms = mean of
control seeds 1-4 at 1500 (C1 alone also listed). lr-replay rule: none class < control - 0.05 -> "untestable"; every class >= control
- 0.03 -> "lr path suffices"; every class within 0.03 of A3-d -> "not the lr path"; else "unreadable".
Usage (from gram_innov): g1b_read.py [--out results/p0/g1b_read.json]"""
import json, os, re, sys
import numpy as np
sys.argv_ = sys.argv; sys.argv = [sys.argv[0]]
exec(open("scripts/cmap/p1_a3d_read.py").read().split("R = {")[0])   # rob / tc / dev / constants (no readout side effects)
sys.argv = sys.argv_
M = ["P1G03S2", "P1G03S3", "P1G03S4"]; C = ["P1C2", "P1C3", "P1C4"]; CLS = ["none", "k1", "k2", "k3", "k4"]
mean = lambda d: float(np.mean(list(d.values())))
out = {"rules": __doc__}
TM = {k: tc(k, 1500) for k in M}; TC = {k: tc(k, 1500) for k in C}
DM = {k: dev(k, 1500) for k in M}; DC = {k: dev(k, 1500) for k in C}; B = dev("BBASEX", 1500)
miss = [k for k, v in {**TM, **TC, **DM, **DC}.items() if v is None]
print("missing (evals at 1500 incomplete):", sorted(set(miss)) or "none")
if not miss:
    tm = [mean(TM[k]) for k in M]; tcv = [mean(TC[k]) for k in C]
    a = float(np.mean(tm) - np.mean(tcv)); pairs = [tm[i] - tcv[i] for i in range(3)]
    out["a"] = dict(method_tc=tm, control_tc=tcv, diff=a, same_seed_diffs=pairs, pass_=a >= 0.144)
    print(f"(a) teacher combos: method {np.round(tm, 3)} mean {np.mean(tm):.3f} | control {np.round(tcv, 3)} mean {np.mean(tcv):.3f} | "
          f"diff {a:+.3f} -> {'PASS' if a >= 0.144 else 'FAIL'} (>= 0.144) | same-seed diffs s2/s3/s4 {np.round(pairs, 3)}")
    b = {}
    for c in CLS:
        m = np.array([DM[k][c] for k in M]); n = np.array([DC[k][c] for k in C])
        d = float(m.mean() - n.mean()); se = float(np.sqrt(m.var(ddof=1) / 3 + n.var(ddof=1) / 3))
        b[c] = dict(method=m.tolist(), control=n.tolist(), d=d, se=se, lo=d - 2 * se, hi=d + 2 * se)
        print(f"(b) {c:4s}: method {np.round(m, 3)} mean {m.mean():.3f} | control {np.round(n, 3)} mean {n.mean():.3f} | d {d:+.3f} SE {se:.3f} "
              f"[d-2SE {d - 2 * se:+.3f}, d+2SE {d + 2 * se:+.3f}]")
    bl = "pass" if all(v["d"] >= -0.03 for v in b.values()) else "fail" if any(v["d"] < -0.03 - 2 * v["se"] for v in b.values()) else "between"
    out["b"] = dict(per_class=b, label=bl); print(f"(b) label: {bl}")
    nb = [c for c in ("k3", "k4") if -0.03 <= b[c]["d"] < 0]
    if nb: print(f"    k3/k4 with d in [-0.03, 0): {nb}")
    cc = {c: float(np.mean([DM[k][c] for k in M]) - B[c]) for c in CLS}
    cp = all(v >= -0.03 for v in cc.values())
    out["c"] = dict(method_minus_bbasex=cc, bbasex=B, pass_=cp)
    print("(c) method mean - BBASEX: " + " ".join(f"{c} {v:+.3f}" for c, v in cc.items()) + f" -> {'PASS' if cp else 'FAIL'}")
    res = ("candidate established" if out["a"]["pass_"] and bl == "pass" and cp else
           "continue with the weaker claim only (cost clearly reduced, not shown removed)" if out["a"]["pass_"] and bl == "between" and cp else
           "not established")
    out["outcome"] = res; print("== G1b outcome by the pre-written rules:", res)
# side arms
cs = {k: (tc(k, 1500), dev(k, 1500)) for k in ["P1C1", "P1C2", "P1C3", "P1C4"]}
cs = {k: v for k, v in cs.items() if v[0] and v[1]}
if cs:
    ct = float(np.mean([mean(v[0]) for v in cs.values()])); cd = {c: float(np.mean([v[1][c] for v in cs.values()])) for c in CLS}
    A3 = dev("P1A3D", 1500); A3t = tc("P1A3D", 1500)
    out["side_control"] = dict(seeds=list(cs), tc=ct, dev=cd)
    print(f"== side arms; control mean over {list(cs)}: tc {ct:.3f}; dev " + " ".join(f"{c} {cd[c]:.3f}" for c in CLS))
    for K in ["P1V01", "P1LR1", "P1A3D", "P1V03"]:
        t, d = tc(K, 1500), dev(K, 1500)
        if not (t and d): print(f"  {K}: evals at 1500 incomplete"); continue
        dd = {c: d[c] - cd[c] for c in CLS}; e = dict(gain=mean(t) - ct, dev_minus_ctrl=dd, worst=min(dd.values()),
                                                     dev_minus_c1={c: d[c] - cs["P1C1"][1][c] for c in CLS} if "P1C1" in cs else None)
        if K == "P1LR1" and A3:
            e["reading"] = ("untestable" if dd["none"] < -0.05 else "lr path suffices" if all(v >= -0.03 for v in dd.values()) else
                            "not the lr path" if all(abs(d[c] - A3[c]) <= 0.03 for c in CLS) else "unreadable")
            e["minus_a3d"] = {c: d[c] - A3[c] for c in CLS}
        out.setdefault("side", {})[K] = e
        print(f"  {K}: gain {e['gain']:+.3f} | dev - ctrl " + " ".join(f"{c} {v:+.3f}" for c, v in dd.items()) +
              (f" | - A3-d " + " ".join(f"{c} {v:+.3f}" for c, v in e['minus_a3d'].items()) + f" | reading: {e['reading']}" if "reading" in e else ""))
if len(sys.argv) > 2 and sys.argv[1] == "--out":
    json.dump(out, open(sys.argv[2], "w"), indent=1, default=str)
