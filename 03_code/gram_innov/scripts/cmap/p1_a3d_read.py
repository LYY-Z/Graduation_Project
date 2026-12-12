"""12-12 (§7.54 / §7.54.2). Teacher combinations (10 = 5 lines x direct/mirror) and dev-set big classes, W cell, dep, strict cont.
Part 1 (diagnostic, 诊断): method s1-s3 / control s1-s2 at it 500 / 1000 / 1500 (model_15000 / 15500 / 15996).
Part 2 (A3-d, pre-written reading, master_plan_v3 supplement item 8): A3-d - mean(control s1, s2) per combination and mean
(>= +0.18 'retained', <= +0.10 'not retained', between 'unreadable'); cost: any dev big class (incl. none) > 0.03 below the control
mean or below the 3-seed method mean (all at it 1500); vs base listed only. Usage: p1_a3d_read.py [--out f]"""
import json, os, re, sys
import numpy as np
CASES = [("bFL", "8+12", "9+13"), ("aFL", "4+8", "5+9"), ("g", "3+4+6+11", "2+5+7+10"), ("m", "1+6+13", "0+7+12"), ("f", "4+8+11", "5+9+10")]
PRE = {500: "P1TD15000", 1000: "P1TD15500", 1500: "P1TW"}; DPRE = {500: "G1D15000W", 1000: "G1D15500W", 1500: "G1W"}
MODELS = ["P1M1", "P1M2", "P1M3", "P1C1", "P1C2", "P1A3D"]
def rob(f):
    z = np.load(f + ".npz"); m = "dep"
    up = (z[m + "_surv"] > 0.5) & (z[m + "_up998"] > 0.5)
    if m + "_tb_tevalfall" in z:
        up &= z[m + "_tb_tevalfall"] < 0
    ab = z["p0_w0_ab"]; Lw = float(ab[1] - ab[0]); al, cm = z[f"{m}_p0_w0_along"] / Lw, z[f"{m}_p0_w0_cmd"] / Lw
    return up & ((cm < 0.2) | (al >= 0.5 * cm)), np.asarray(z["fgrp"])
def tc(K, t):
    out = {}
    for k, c, mc in CASES:
        f = f"results/ca/{PRE[t]}_{k}_{K}"
        if not os.path.exists(f + ".json"):
            return None
        lg = open(f"logs_console/ca/{os.path.basename(f)}.log", errors="replace").read()
        assert re.search(r"mirror pair check dep: pairs 1000 K 1 \| max abs diff after write \{'jpos': 0.0, 'z': 0.0", lg), f
        assert f"model_{ {500: 15000, 1000: 15500, 1500: 15996}[t]}.pt" in json.load(open(f + ".json"))["checkpoint"], f
        cont, g = rob(f); out[c] = float(cont[g == 0].mean()); out[mc] = float(cont[g == 1].mean())
    return out
BL = ["main0", "main1", "main2", "main3", "main4", "k10", "w20", "fb0", "fa0"]
T = {l.split("|")[0][11:-2]: l.rstrip("\n").split("|") for l in open("scripts/cmap/ca_jobs_g1_template.txt")}
kind = lambda c: "none" if c == "none" else f"k{len(c.split('+'))}"
def dev(K, t):
    pc = {}
    for b in BL:
        f = f"results/ca/D1W_BBASEX_{b}xa" if K == "BBASEX" else f"results/ca/{DPRE[t]}_{K}_{b}"
        if not os.path.exists(f + ".json"):
            return None
        groups = re.search(r"W_DMASK=grp:(\S*)", T[b][4]).group(1).split(";"); cont, g = rob(f)
        cls = np.array([groups[x] if groups[x] else "none" for x in g])
        for c in np.unique(cls):
            pc.setdefault(c, []).append(cont[cls == c])
    pc = {c: np.concatenate(v).mean() for c, v in pc.items()}
    return {k: float(np.mean([x for c, x in pc.items() if kind(c) == k])) for k in ("none", "k1", "k2", "k3", "k4")}
R = {"tc": {f"{K}@{t}": tc(K, t) for K in MODELS for t in (500, 1000, 1500)},
     "dev": {f"{K}@{t}": dev(K, t) for K in MODELS for t in (500, 1000, 1500)}}
R["dev"]["BBASEX"] = dev("BBASEX", 1500)
mean = lambda d: float(np.mean(list(d.values()))) if d else float("nan")
print("== Part 1 (诊断): teacher-combination mean cont (10 combos)")
for K in MODELS:
    print(f"{K:6s} " + "  ".join(f"it{t} {mean(R['tc'][f'{K}@{t}']):.3f}" if R['tc'][f'{K}@{t}'] else f"it{t}   -  " for t in (500, 1000, 1500)))
for a_, b_ in (("P1M1", "P1C1"), ("P1M2", "P1C2"), ("P1M3", "P1C1"), ("P1M3", "P1C2")):
    print(f"{a_} - {b_}: " + "  ".join(f"it{t} {mean(R['tc'][f'{a_}@{t}']) - mean(R['tc'][f'{b_}@{t}']):+.3f}" if R['tc'][f'{a_}@{t}'] and R['tc'][f'{b_}@{t}'] else f"it{t} -" for t in (500, 1000, 1500)))
print("dev classes (cont) none k1 k2 k3 k4:")
for n, v in R["dev"].items():
    if v:
        print(f"  {n:12s} " + " ".join(f"{v[c]:.3f}" for c in v))
A = R["tc"]["P1A3D@1500"]
if A:
    c1, c2 = R["tc"]["P1C1@1500"], R["tc"]["P1C2@1500"]
    print("== Part 2 A3-d (it 1500) per combination: A3-d | control s1 | control s2 | ctrl mean | A3-d - ctrl mean | A3-d @500 @1000")
    for c in A:
        cm_ = (c1[c] + c2[c]) / 2
        print(f"  {c:9s} {A[c]:.3f} | {c1[c]:.3f} | {c2[c]:.3f} | {cm_:.3f} | {A[c] - cm_:+.3f} | "
              + " ".join(f"{R['tc'][f'P1A3D@{t}'][c]:.3f}" if R['tc'][f'P1A3D@{t}'] else "-" for t in (500, 1000)))
    d = mean(A) - (mean(c1) + mean(c2)) / 2
    print(f"  MEAN A3-d {mean(A):.3f}, controls {mean(c1):.3f} / {mean(c2):.3f} (mean {(mean(c1) + mean(c2)) / 2:.3f}); A3-d - ctrl mean {d:+.3f} "
          f"-> rule: >= +0.18 留住了; <= +0.10 没留住; between 分不清 => " + ("留住了" if d >= 0.18 else "没留住" if d <= 0.10 else "分不清"))
    D = R["dev"]["P1A3D@1500"]
    if D:
        cm_ = {c: (R["dev"]["P1C1@1500"][c] + R["dev"]["P1C2@1500"][c]) / 2 for c in D}
        mm = {c: np.mean([R["dev"][f"P1M{s}@1500"][c] for s in (1, 2, 3)]) for c in D}
        bad = [c for c in D if D[c] - cm_[c] < -0.03 or D[c] - mm[c] < -0.03]
        print("  dev: class A3-d | ctrl mean | A3-d-ctrl | method mean | A3-d-method | base | A3-d-base (listed only)")
        for c in D:
            print(f"  {c:4s} {D[c]:.3f} | {cm_[c]:.3f} | {D[c] - cm_[c]:+.3f} | {mm[c]:.3f} | {D[c] - mm[c]:+.3f} | {R['dev']['BBASEX'][c]:.3f} | {D[c] - R['dev']['BBASEX'][c]:+.3f}")
        print("  cost rule (any class > 0.03 below ctrl mean or 3-seed method mean) -> " + (f"有代价 ({bad})" if bad else "无代价"))
if len(sys.argv) > 2 and sys.argv[1] == "--out":
    json.dump(R, open(sys.argv[2], "w"), indent=1)
