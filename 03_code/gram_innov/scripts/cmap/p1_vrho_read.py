"""12-12 §7.58 V-rho readout (master plan v3, branch B supplement item 9; rules written before the results).
Same per-robot metric and files as p1_a3d_read.py (W cell, dep, strict cont; teacher combinations = 5 lines x direct/mirror;
dev big classes none / k1..k4 = mean over combinations). Control mean = mean(P1C1, P1C2) at the same checkpoint (C2 falls back to
C1 where a checkpoint is missing; noted). Arms P1V03 / P1V1 / P1V3 (rho 0.3 / 1 / 3), A3-d = the uncapped arm.
At it 1500: gain = teacher-combination mean - control mean (>= +0.144 'reached', <= +0.07 'none', else 'partial');
cost = any dev class (none, k1..k4) > 0.03 below the control mean; k1 listed separately; dosed = mean imitation distance over the
10 teacher combinations at the end (mean of the [VRHO] per-iteration values over its 15897-15996) <= 1.2;
head ratio (||g_imit|| / ||g_rl|| on the last layer, after s) <= 1 in >= 80 % of iterations = 'most of training'.
R1 / R2 / R3 / unreadable as in the plan. Points (cost, gain) for every arm and checkpoint 500 / 1000 / 1500, plus method s1 @500
and A3-d: cost = worst dev class minus control mean (and the mean over classes), gain as above.
Usage (from gram_innov): p1_vrho_read.py [--out results/p0/p1_vrho_read.json]"""
import json, os, re, sys
import numpy as np
sys.argv_ = sys.argv; sys.argv = [sys.argv[0]]
exec(open("scripts/cmap/p1_a3d_read.py").read().split("R = {")[0])   # rob / tc / dev / constants (no readout side effects)
sys.argv = sys.argv_
ARMS = {"P1V03": ("go2w_p1v03", 0.3), "P1V1": ("go2w_p1v1", 1.0), "P1V3": ("go2w_p1v3", 3.0)}
CKS = (500, 1000, 1500)
mean = lambda d: float(np.mean(list(d.values()))) if d else float("nan")
def ctrl(t, what):
    f = tc if what == "tc" else dev
    a, b = f("P1C1", t), f("P1C2", t)
    if a is None: return None, "no C1"
    if b is None: return a, "C1 only"
    return {k: (a[k] + b[k]) / 2 for k in a}, "C1+C2"
def vlog(tag):
    L = f"runs/_console/{tag}.log"
    if not os.path.exists(L): return None
    rows = []
    for l in open(L, errors="replace"):
        if l.startswith("[VRHO] it "):
            m = re.search(r"it (\d+):.*head ratio imit/rl raw ([0-9.]+) after s ([0-9.]+) \| s mean ([0-9.]+) min ([0-9.]+) s\*beta ([0-9.]+) \| lr ([0-9.e+-]+) \| KL mean ([0-9.e+-]+) \| head Adam exp_avg_sq mean ([0-9.e+-]+|nan)", l)
            d = re.search(r"mean over (\d+) combos ([0-9.]+)", l)
            if m:
                rows.append(dict(it=int(m.group(1)), ratio_raw=float(m.group(2)), ratio_eff=float(m.group(3)), s=float(m.group(4)), smin=float(m.group(5)),
                                 sbeta=float(m.group(6)), lr=float(m.group(7)), kl=float(m.group(8)), v2=float(m.group(9)),
                                 dist=float(d.group(2)) if d and int(d.group(1)) == 10 else float("nan")))
    return rows
out = {"arms": {}, "points": []}
print("== V-rho readout (it 1500 rules) | arm | gain (tc - ctrl) | label | worst dev class - ctrl | cost | k1 - ctrl | dosed (dist) | head ratio<=1 share")
for K, (tag, rho) in ARMS.items():
    A, D = tc(K, 1500), dev(K, 1500); Ct, nt = ctrl(1500, "tc"); Cd, nd = ctrl(1500, "dev"); V = vlog(tag)
    e = dict(rho=rho, tc=A, dev=D)
    if V:
        last = [r["dist"] for r in V if r["it"] >= 15897 and not np.isnan(r["dist"])]
        e.update(dist_end=float(np.mean(last)) if last else float("nan"), head_ratio_le1_share=float(np.mean([r["ratio_eff"] <= 1 for r in V])),
                 s_mean=float(np.mean([r["s"] for r in V])), lr_mean=float(np.mean([r["lr"] for r in V])), n_its=len(V))
        e["dosed"] = bool(e["dist_end"] <= 1.2)
    if A and D and Ct and Cd:
        g = mean(A) - mean(Ct); dd = {c: D[c] - Cd[c] for c in D}
        e.update(gain=g, gain_label="reached" if g >= 0.144 else "none" if g <= 0.07 else "partial", dev_minus_ctrl=dd,
                 cost=any(v < -0.03 for v in dd.values()), ctrl_note=(nt, nd))
        print(f"  {K:6s} rho {rho:<4} | {g:+.3f} | {e['gain_label']:8s} | {min(dd.values()):+.3f} | {'COST' if e['cost'] else 'no cost'} | {dd['k1']:+.3f} | "
              f"{e.get('dosed', '?')} ({e.get('dist_end', float('nan')):.3f}) | {e.get('head_ratio_le1_share', float('nan')):.2f}")
    else:
        print(f"  {K:6s} rho {rho:<4} | evals at 1500 incomplete")
    out["arms"][K] = e
# A3-d by the same rule (label expected unchanged: +0.200, cost)
A, D = tc("P1A3D", 1500), dev("P1A3D", 1500); Ct, _ = ctrl(1500, "tc"); Cd, _ = ctrl(1500, "dev")
if A and D and Ct and Cd:
    dd = {c: D[c] - Cd[c] for c in D}; g = mean(A) - mean(Ct)
    out["arms"]["P1A3D"] = dict(rho=float("inf"), gain=g, cost=any(v < -0.03 for v in dd.values()), dev_minus_ctrl=dd)
    print(f"  P1A3D  rho inf  | {g:+.3f} | {'reached' if g >= 0.144 else 'none' if g <= 0.07 else 'partial':8s} | {min(dd.values()):+.3f} | {'COST' if any(v < -0.03 for v in dd.values()) else 'no cost'} | {dd['k1']:+.3f}")
for K, lab in [(k, k) for k in ARMS] + [("P1A3D", "P1A3D"), ("P1M1", "P1M1")]:
    for t in (CKS if K != "P1M1" else (500,)):
        A, D = tc(K, t), dev(K, t); Ct, nt = ctrl(t, "tc"); Cd, nd = ctrl(t, "dev")
        if A and D and Ct and Cd:
            dd = [D[c] - Cd[c] for c in D]
            out["points"].append(dict(model=lab, it=t, gain=mean(A) - mean(Ct), cost_worst=min(dd), cost_mean=float(np.mean(dd)), ctrl=(nt, nd)))
print("== points (model, it, gain, worst dev class - ctrl, mean dev - ctrl, control used)")
for p in out["points"]:
    print(f"  {p['model']:6s} @{p['it']:<4} {p['gain']:+.3f} {p['cost_worst']:+.3f} {p['cost_mean']:+.3f} {p['ctrl']}")
ar = {k: v for k, v in out["arms"].items() if k in ARMS and "gain" in v}
if len(ar) == 3 and all("dosed" in v for v in ar.values()):
    if any(v["gain_label"] == "reached" and not v["cost"] for v in ar.values()):
        r = "R1"
    elif [v for v in ar.values() if v["dosed"] and not v["cost"]] and all(v["gain_label"] == "none" for v in ar.values() if v["dosed"] and not v["cost"]):
        r = "R2"
    elif ar["P1V03"]["cost"]:
        r = "R3" if ar["P1V03"]["head_ratio_le1_share"] >= 0.8 else "R3-unreadable (head ratio > 1 too often)"
    else:
        r = "unreadable with one seed"
    out["reading"] = r; print(f"== reading by the pre-written rules: {r}")
if len(sys.argv) > 2 and sys.argv[1] == "--out":
    json.dump(out, open(sys.argv[2], "w"), indent=1, default=str)
