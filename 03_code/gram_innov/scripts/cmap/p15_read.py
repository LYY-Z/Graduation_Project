"""12-12 P1-5 readout (master_plan_v3 P1-5; §7.54): W cell, dep, strict cont, 1000 robots per rep (+ mirror alongside, MIRPAIR).
Rules: choose the coarsest teacher type (TG, else T8, else single-combo) that satisfies
 (a) on the 3 combos S1-S3: mean (type - single-combo specialist) >= -0.05 and none < -0.10;
 (b) of the 8 combos, at least 6 have (type - base) >= 0.15.
 Q6 flag: if at least 2 of S1-S3 have own gap (specialist - base) < 0.15 -> G = "专项也做不好".
Usage (from gram_innov): p15_read.py [--out f]"""
import json, os, re, sys
import numpy as np
D = json.load(open("results/p0/p1_5_draw.json")); T8 = D["T8"]; S3 = D["S1_S3"]
def load(r, K):
    j = f"P15W_{r.replace('+', 'p')}_{K}"; f = "results/ca/" + j
    if not os.path.exists(f + ".json"):
        return None
    z = np.load(f + ".npz"); m = "dep"
    up = (z[m + "_surv"] > 0.5) & (z[m + "_up998"] > 0.5)
    if m + "_tb_tevalfall" in z:
        up &= z[m + "_tb_tevalfall"] < 0
    ab = z["p0_w0_ab"]; Lw = float(ab[1] - ab[0]); al, cm = z[f"{m}_p0_w0_along"] / Lw, z[f"{m}_p0_w0_cmd"] / Lw
    cont = up & ((cm < 0.2) | (al >= 0.5 * cm)); g = np.asarray(z["fgrp"])
    lg = open(f"logs_console/ca/{j}.log", errors="replace").read()
    ok = bool(re.search(r"mirror pair check dep: pairs 1000 K 1 \| max abs diff after write \{'jpos': 0.0, 'z': 0.0", lg))
    return {"own": float(cont[g == 0].mean()), "mir": float(cont[g == 1].mean()), "ck": json.load(open(f + ".json"))["checkpoint"].split("/")[-2:], "mirror_ok": ok}
R = {"base": {r: load(r, "BBASEX") for r in T8}, "T8": {r: load(r, "P15T8") for r in T8}, "TG": {r: load(r, "P15TG") for r in T8},
     "S": {r: load(r, k) for r, k in zip(S3, ("P15S1", "P15S2", "P15S3"))}}
miss = [(t, r) for t in R for r in R[t] if R[t][r] is None]
print("missing:", miss)
print("combo        base   S_i    T8     TG   (own; mirror in json)")
for r in T8:
    f = lambda t: f"{R[t][r]['own']:.3f}" if R[t].get(r) else "  -  "
    print(f"{r:12s} {f('base')}  {f('S') if r in S3 else '  -  '}  {f('T8')}  {f('TG')}")
out = {"rows": R, "missing": miss}
if not miss:
    gaps = [R["S"][r]["own"] - R["base"][r]["own"] for r in S3]
    out["S_gaps"] = gaps; out["Q6_flag"] = sum(g < 0.15 for g in gaps) >= 2
    for t in ("TG", "T8"):
        da = [R[t][r]["own"] - R["S"][r]["own"] for r in S3]; db = [R[t][r]["own"] - R["base"][r]["own"] for r in T8]
        a_ok = np.mean(da) >= -0.05 and min(da) >= -0.10; b_ok = sum(x >= 0.15 for x in db) >= 6
        out[t] = {"a_diffs": da, "a_mean": float(np.mean(da)), "a_ok": bool(a_ok), "b_diffs": db, "b_count": int(sum(x >= 0.15 for x in db)), "b_ok": bool(b_ok)}
        print(f"{t}: (a) vs single {['%+.3f' % x for x in da]} mean {np.mean(da):+.3f} -> {a_ok} | (b) vs base {['%+.3f' % x for x in db]} count>=0.15: {out[t]['b_count']}/8 -> {b_ok}")
    print("S1-S3 own gaps vs base", ['%+.3f' % g for g in gaps], "-> Q6 flag (>=2 below 0.15):", out["Q6_flag"])
    out["choice"] = "TG" if out["TG"]["a_ok"] and out["TG"]["b_ok"] else ("T8" if out["T8"]["a_ok"] and out["T8"]["b_ok"] else "single")
    print("coarsest type satisfying (a) and (b):", out["choice"])
print("mirror lines ok:", all(R[t][r]["mirror_ok"] for t in R for r in R[t] if R[t][r]))
if len(sys.argv) > 2:
    json.dump(out, open(sys.argv[2], "w"), indent=1)
