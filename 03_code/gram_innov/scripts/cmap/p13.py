"""12-12 P1-3 on the new base (branch B order, coordinator 03:45): development-set structure-group ranking of one model.
Usage (from gram_innov): p13.py <jobs_file> <p0_sets.json> [--key BBASEX] [--cond W] [--mode dep] [--boot 2000] [--out results/p0/p13_<key>.json]
Data = the D1 eval lines D1<cond>_<key>_<block>[xa|xb] (development set, 100 robots per class; k1 500; wheel pairs 1400; 8+12 and
4+8 4000). Per class: cont rate (strict upright-and-driving, as d1_metric.py). Per structure group (p0_sets 'final_group'):
  mean cont over its classes (each class weighs once), failure rate = 1 - that, failure share = sum over its classes of (1 - cont)
  / the same sum over all faulted dev classes, 95 % half-width of the group mean from resampling its CLASSES (plan P1-3 rule:
  half-width < 0.05, else descriptive only and not a candidate for P1-5's group G).
Group G candidates (P1-5): non-held-out groups with >= 8 mirror classes in the dev set, k = 3 or 4, half-width < 0.05; G = the one
with the largest failure share (also printed: largest failure rate, in case the plan's term means the rate)."""
import argparse
import json
import os
import re

import numpy as np

ap = argparse.ArgumentParser()
ap.add_argument("jobs"); ap.add_argument("sets"); ap.add_argument("--key", default="BBASEX"); ap.add_argument("--cond", default="W")
ap.add_argument("--mode", default="dep"); ap.add_argument("--boot", type=int, default=2000); ap.add_argument("--rd", default="results/ca")
ap.add_argument("--out", default="")
a = ap.parse_args()
rng = np.random.default_rng(0)
o = json.load(open(a.sets))
rep2cls = {"+".join(map(str, c["rep"])): c for c in o["classes"] if c["set"] == "dev"}
J = [l.rstrip("\n").split("|") for l in open(a.jobs) if l.startswith("D1")]
acc = {}
for p in J:
    m_ = re.fullmatch(rf"D1{a.cond}_{re.escape(a.key)}_([a-z0-9]+?)(\d+)(x[a-z])?", p[0])
    f = os.path.join(a.rd, p[0])
    if not m_ or not os.path.exists(f + ".json"):
        continue
    z = np.load(f + ".npz")
    m = next((c for c in (a.mode, a.mode.replace(":", "_")) if c + "_surv" in z), None)
    if m is None:
        continue
    groups = re.search(r"W_DMASK=grp:(\S*)", p[4]).group(1).split(";")
    up = (z[m + "_surv"] > 0.5) & (z[m + "_up998"] > 0.5)
    if m + "_tb_tevalfall" in z:
        up &= z[m + "_tb_tevalfall"] < 0
    ab = z["p0_w0_ab"]; L = float(ab[1] - ab[0])
    al, cm = z[f"{m}_p0_w0_along"] / L, z[f"{m}_p0_w0_cmd"] / L
    cont = up & ((cm < 0.2) | (al >= 0.5 * cm))
    for gi, g in enumerate(groups):
        if g:
            acc.setdefault(g, []).append(cont[np.asarray(z["fgrp"]) == gi])
cls_mean = {g: float(np.concatenate(v).mean()) for g, v in acc.items()}
missing = [r for r in rep2cls if r not in cls_mean]
by = {}
for r, v in cls_mean.items():
    c = rep2cls.get(r)
    if c is None:
        continue
    by.setdefault(c["final_group"], []).append((r, v, c["k"]))
tot_fail = sum(1 - v for r, v in cls_mean.items() if r in rep2cls)
rows = []
for g, L_ in by.items():
    v = np.array([x[1] for x in L_]); n = len(v)
    bs = [v[rng.integers(0, n, n)].mean() for _ in range(a.boot)]
    hw = (np.percentile(bs, 97.5) - np.percentile(bs, 2.5)) / 2
    rows.append({"group": g, "k": sorted({x[2] for x in L_}), "n_classes": n, "cont": float(v.mean()), "fail_rate": float(1 - v.mean()),
                 "fail_share": float((1 - v).sum() / tot_fail), "halfwidth": float(hw), "precise": bool(hw < 0.05)})
rows.sort(key=lambda r: -r["fail_share"])
print(f"model {a.key} cond {a.cond} mode {a.mode}: {len(cls_mean)} classes read, dev classes missing {len(missing)}")
print(f"{'group':22s} {'k':6s} {'n':>4s} {'cont':>6s} {'fail':>6s} {'share':>6s} {'hw':>6s}")
for r in rows:
    print(f"{r['group']:22s} {str(r['k']):6s} {r['n_classes']:4d} {r['cont']:6.3f} {r['fail_rate']:6.3f} {r['fail_share']:6.3f} {r['halfwidth']:6.3f}{'' if r['precise'] else '  (hw >= 0.05: descriptive only)'}")
cand = [r for r in rows if r["n_classes"] >= 8 and set(r["k"]) <= {3, 4} and r["precise"]]
G_share = max(cand, key=lambda r: r["fail_share"]) if cand else None
G_rate = max(cand, key=lambda r: r["fail_rate"]) if cand else None
print("P1-5 group G candidates (>= 8 classes, k 3/4, hw < 0.05):", [r["group"] for r in cand])
print("G by failure share:", G_share and G_share["group"], "| G by failure rate:", G_rate and G_rate["group"])
if a.out:
    json.dump({"rows": rows, "G_share": G_share, "G_rate": G_rate, "missing": missing}, open(a.out, "w"), indent=1)
