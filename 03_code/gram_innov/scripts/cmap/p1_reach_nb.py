"""12-13 coordinator: neighbours of each specialist's own / mirror combination on the dev set (CPU readout of existing evals only).
Same robots and same metric as p1_spec_reach.py: W cell, dep mode, cont = up & (cmd < 0.2 or along >= 0.5 cmd), up = surv & up998 & no TB fall.
Models (all model_15996 except BBASEX = D1W_BBASEX_<blk>xa, model_14497): specialists P1SbFL P1SaFL P1Sg P1Sm P1Sf; controls P1C1-4 (mean);
G1b method P1G03S2-4 (mean). Rules fixed by the coordinator before the readout:
 classes per centre X in {own, mirror}: a = subsets with one motor fewer; b = supersets with one motor more; c = subsets with two motors fewer
 (non-empty); self = X itself; d = every other faulted dev combination (background, not in a/b/c/self of either centre).
 per combo: n, cont of spec / BBASEX / ctrl mean / method mean, spec - BBASEX with binomial SE sqrt(p1(1-p1)/n + p0(1-p0)/n),
 method - ctrl with SE sqrt(sum var_i / 9 + sum var_j / 16), var = p(1-p)/n.
 per class (own, mirror, merged): n-weighted mean of spec - BBASEX and of method - ctrl, SE = sqrt(sum w^2 se^2) / sum w,
 share of combos with spec - BBASEX >= +0.10 and <= -0.10. Per specialist and pooled over the 5 (pooled = all rows of all 5).
Usage (from gram_innov): p1_reach_nb.py [--out results/p0/p1_reach_nb.json]"""
import json, os, re, sys
import numpy as np
BL = ["main0", "main1", "main2", "main3", "main4", "k10", "w20", "fb0", "fa0"]
T = {l.split("|")[0][11:-2]: l.rstrip("\n").split("|") for l in open("scripts/cmap/ca_jobs_g1_template.txt")}
JOBS = {l.split("|")[0]: l.rstrip("\n").split("|") for l in open("scripts/cmap/ca_jobs_d1c.txt") if "|" in l}
MIR = {0: 1, 1: 0, 2: 3, 3: 2}
mir = lambda c: "+".join(str(x) for x in sorted(4 * (a // 4) + MIR[a % 4] for a in map(int, c.split("+"))))
SPEC = {"P1SbFL": "8+12", "P1SaFL": "4+8", "P1Sg": "3+4+6+11", "P1Sm": "1+6+13", "P1Sf": "4+8+11"}
RUNDIR = {}
CTRL = ["P1C1", "P1C2", "P1C3", "P1C4"]; METH = ["P1G03S2", "P1G03S3", "P1G03S4"]


def load(K):
    per = {}
    for b in BL:
        i = f"D1W_BBASEX_{b}xa" if K == "BBASEX" else f"G1W_{K}_{b}"
        f = "results/ca/" + i
        assert os.path.exists(f + ".json"), f
        ck = json.load(open(f + ".json"))["checkpoint"]
        assert ck.endswith("model_14497.pt" if K == "BBASEX" else "model_15996.pt"), (i, ck)
        RUNDIR.setdefault(K, set()).add(ck.split("/")[-2])
        z = np.load(f + ".npz"); m = "dep"
        groups = re.search(r"W_DMASK=grp:(\S*)", T[b][4]).group(1).split(";")
        cls = np.array([groups[g] if groups[g] else "none" for g in z["fgrp"]])
        up = (z[m + "_surv"] > 0.5) & (z[m + "_up998"] > 0.5)
        if m + "_tb_tevalfall" in z: up &= z[m + "_tb_tevalfall"] < 0
        ab = z["p0_w0_ab"]; Lw = float(ab[1] - ab[0]); al, cm = z[f"{m}_p0_w0_along"] / Lw, z[f"{m}_p0_w0_cmd"] / Lw
        cont = up & ((cm < 0.2) | (al >= 0.5 * cm))
        for c in np.unique(cls):
            per.setdefault(c, []).append(cont[cls == c])
    return {c: (float(np.concatenate(v).mean()), int(sum(len(x) for x in v))) for c, v in per.items()}


D = {K: load(K) for K in ["BBASEX"] + CTRL + METH + list(SPEC)}
var = lambda p, n: p * (1 - p) / n
S = lambda c: frozenset(map(int, c.split("+")))
combos = [c for c in D["BBASEX"] if c != "none"]
for K in D: assert all(D[K][c][1] == D["BBASEX"][c][1] for c in combos), K   # same robots


def row(K, c):
    n = D["BBASEX"][c][1]; ps, pb = D[K][c][0], D["BBASEX"][c][0]
    pc = [D[k][c][0] for k in CTRL]; pm = [D[k][c][0] for k in METH]
    return dict(combo=c, n=n, spec=ps, bbasex=pb, ctrl=float(np.mean(pc)), meth=float(np.mean(pm)),
                d_sb=ps - pb, se_sb=float(np.sqrt(var(ps, n) + var(pb, n))),
                d_mc=float(np.mean(pm) - np.mean(pc)),
                se_mc=float(np.sqrt(sum(var(p, n) for p in pm) / 9 + sum(var(p, n) for p in pc) / 16)))


def summ(rows):
    if not rows: return dict(n_combos=0)
    w = np.array([r["n"] for r in rows], float)
    f = lambda k, s: (float((w * [r[k] for r in rows]).sum() / w.sum()), float(np.sqrt((w ** 2 * np.square([r[s] for r in rows])).sum()) / w.sum()))
    sb, mc = f("d_sb", "se_sb"), f("d_mc", "se_mc")
    return dict(n_combos=len(rows), n_robots=int(w.sum()), d_sb=sb[0], se_sb=sb[1], d_mc=mc[0], se_mc=mc[1],
                share_sb_ge_010=float(np.mean([r["d_sb"] >= 0.10 for r in rows])), share_sb_le_m010=float(np.mean([r["d_sb"] <= -0.10 for r in rows])))


out, pool = {}, {}
CL = ["self", "a", "b", "c"]
for K, own in SPEC.items():
    cen = {"own": S(own), "mirror": S(mir(own))}
    lab = {}
    for cn, X in cen.items():
        for c in combos:
            s = S(c)
            k = "self" if s == X else ("a" if s < X and len(s) == len(X) - 1 else ("b" if s > X and len(s) == len(X) + 1 else
                ("c" if s < X and len(s) == len(X) - 2 else None)))
            if k: lab.setdefault(c, []).append(f"{k}_{cn}")
    rows = {c: dict(row(K, c), labels=lab.get(c, ["d"])) for c in combos}
    cells = {}
    for k in CL:
        for cn in ("own", "mirror"):
            cells[f"{k}_{cn}"] = summ([r for r in rows.values() if f"{k}_{cn}" in r["labels"]])
        cells[f"{k}_merged"] = summ([r for r in rows.values() if any(l.startswith(k + "_") for l in r["labels"])])
    cells["d"] = summ([r for r in rows.values() if r["labels"] == ["d"]])
    for key in cells:
        pool.setdefault(key, [])
        pool[key] += [r for r in rows.values() if (key == "d" and r["labels"] == ["d"]) or
                      (key.endswith("_merged") and any(l.startswith(key[:-7]) for l in r["labels"])) or key in r["labels"]]
    out[K] = dict(own=own, mirror=mir(own), cells=cells,
                  neighbours={c: r for c, r in rows.items() if r["labels"] != ["d"]})
out["POOLED_5"] = dict(cells={k: summ(v) for k, v in pool.items()})
out["_meta"] = dict(rundirs={k: sorted(v) for k, v in RUNDIR.items()}, n_dev_combos=len(combos), ctrl=CTRL, meth=METH, note="single seed per model; neighbours of both centres can overlap only if own and mirror overlap")
for K in list(SPEC) + ["POOLED_5"]:
    print(f"== {K}" + (f" own {SPEC[K]} mirror {mir(SPEC[K])}" if K in SPEC else ""))
    print("   class            combos robots | spec-BBASEX (SE)   >=+.10 <=-.10 | meth-ctrl (SE)")
    for k, e in out[K]["cells"].items():
        if e["n_combos"] == 0: print(f"   {k:16s} 0 combos"); continue
        print(f"   {k:16s} {e['n_combos']:6d} {e['n_robots']:6d} | {e['d_sb']:+.3f} ({e['se_sb']:.3f})  {e['share_sb_ge_010']:.2f}  {e['share_sb_le_m010']:.2f} | {e['d_mc']:+.3f} ({e['se_mc']:.3f})")
    if K in SPEC:
        for c, r in sorted(out[K]["neighbours"].items(), key=lambda x: x[1]["labels"]):
            print(f"     {c:12s} {','.join(r['labels']):22s} n {r['n']:5d} spec {r['spec']:.3f} bbx {r['bbasex']:.3f} ctrl {r['ctrl']:.3f} meth {r['meth']:.3f} "
                  f"s-b {r['d_sb']:+.3f}({r['se_sb']:.3f}) m-c {r['d_mc']:+.3f}({r['se_mc']:.3f})")
if len(sys.argv) > 2 and sys.argv[1] == "--out":
    json.dump(out, open(sys.argv[2], "w"), indent=1)
