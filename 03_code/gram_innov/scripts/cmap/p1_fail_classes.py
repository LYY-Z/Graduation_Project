"""12-12 §7.57 (coordinator): dev mirror classes of one model sorted by failure share (plan v3 supplement item 5 definition, applied per
class: share = (1 - cont of the class) / sum over all faulted dev classes of (1 - cont)), cumulative share vs number of classes, and
the number of classes carrying 50 % / 80 % of the failures. Same data, metric and class reading as p13.py (D1<cond>_<key>_<block>
[xa|xb], strict cont, dep). No new evals. Cross-check: summing the class shares per structure group must give p13_<key>.json's shares.
Usage (from gram_innov): p1_fail_classes.py <jobs_file> results/p0/p0_sets.json [--key BBASEX] [--out results/p0/p1_fail_classes.json]"""
import argparse, json, os, re
import numpy as np
ap = argparse.ArgumentParser()
ap.add_argument("jobs"); ap.add_argument("sets"); ap.add_argument("--key", default="BBASEX"); ap.add_argument("--cond", default="W")
ap.add_argument("--mode", default="dep"); ap.add_argument("--rd", default="results/ca"); ap.add_argument("--out", default="")
a = ap.parse_args()
o = json.load(open(a.sets))
rep2cls = {"+".join(map(str, c["rep"])): c for c in o["classes"] if c["set"] == "dev"}
acc = {}
for p in [l.rstrip("\n").split("|") for l in open(a.jobs) if l.startswith("D1")]:
    m_ = re.fullmatch(rf"D1{a.cond}_{re.escape(a.key)}_([a-z0-9]+?)(\d+)(x[a-z])?", p[0]); f = os.path.join(a.rd, p[0])
    if not m_ or not os.path.exists(f + ".json"):
        continue
    z = np.load(f + ".npz"); m = a.mode
    if m + "_surv" not in z:   # as p13.py: lines without this mode are skipped
        continue
    groups = re.search(r"W_DMASK=grp:(\S*)", p[4]).group(1).split(";")
    up = (z[m + "_surv"] > 0.5) & (z[m + "_up998"] > 0.5)
    if m + "_tb_tevalfall" in z:
        up &= z[m + "_tb_tevalfall"] < 0
    ab = z["p0_w0_ab"]; L = float(ab[1] - ab[0]); al, cm = z[f"{m}_p0_w0_along"] / L, z[f"{m}_p0_w0_cmd"] / L
    cont = up & ((cm < 0.2) | (al >= 0.5 * cm))
    for gi, g in enumerate(groups):
        if g:
            acc.setdefault(g, []).append(cont[np.asarray(z["fgrp"]) == gi])
cls = {g: (float(np.concatenate(v).mean()), int(sum(len(x) for x in v))) for g, v in acc.items() if g in rep2cls}
tot = sum(1 - v for v, _ in cls.values())
rows = sorted(({"class": g, "k": rep2cls[g]["k"], "group": rep2cls[g]["final_group"], "n_robots": n, "cont": v, "share": (1 - v) / tot}
               for g, (v, n) in cls.items()), key=lambda r: -r["share"])
c = 0.0
for i, r in enumerate(rows):
    c += r["share"]; r["rank"] = i + 1; r["cum_share"] = c
n50 = next(r["rank"] for r in rows if r["cum_share"] >= 0.5); n80 = next(r["rank"] for r in rows if r["cum_share"] >= 0.8)
zero = sum(1 for r in rows if r["share"] == 0)
print(f"model {a.key} cond {a.cond} mode {a.mode}: {len(rows)} faulted dev classes (dev classes in sets: {len(rep2cls)}); total failure "
      f"sum {tot:.2f}; classes with share 0 (cont 1.0): {zero}")
print(f"classes carrying 50 % of the failures: {n50} of {len(rows)} ({n50 / len(rows):.1%}); 80 %: {n80} ({n80 / len(rows):.1%})")
for q in (1, 5, 10, 20, 30, 50, 75, 100, 150, 200, 300, 400):
    if q <= len(rows): print(f"  top {q:4d}: cumulative share {rows[q - 1]['cum_share']:.3f}")
print("by k: " + " ".join(f"k{k} n {sum(1 for r in rows if r['k'] == k)} share {sum(r['share'] for r in rows if r['k'] == k):.3f}" for k in (1, 2, 3, 4)))
print("top 30 classes (rank, class, k, group, cont, share, cumulative):")
for r in rows[:30]:
    print(f"  {r['rank']:3d} {r['class']:12s} k{r['k']} {r['group']:20s} {r['cont']:.3f} {r['share']:.4f} {r['cum_share']:.3f}")
pf = f"results/p0/p13_{a.key}.json"
if os.path.exists(pf):
    P = {x["group"]: x["fail_share"] for x in json.load(open(pf))["rows"]}
    G = {}
    for r in rows: G[r["group"]] = G.get(r["group"], 0) + r["share"]
    d = max(abs(G.get(g, 0) - s) for g, s in P.items())
    print(f"cross-check vs {pf}: max |group share (sum of class shares) - p13 share| = {d:.2e} over {len(P)} groups")
if a.out:
    json.dump({"n_classes": len(rows), "n50": n50, "n80": n80, "total_fail": tot, "rows": rows}, open(a.out, "w"), indent=1)
