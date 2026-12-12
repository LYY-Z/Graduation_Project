"""12-12 §7.55 step 1 (existing dev-set files only): where do the dev-set losses of guided models sit, by relation to the teachers.
Dev set W cell, dep mode, per-combination strict cont and up (each combination's robots pooled over the blocks it appears in).
Models: BBASEX (base), P1C1/P1C2 @1500, P1C1 @500, P1M1 @500/@1500, P1M2/P1M3 @1500, P1A3D @500/@1000/@1500.
Groups for faulted non-teacher combos C (first match wins): G1 C strictly contains a teacher combo; G2 C strict subset of one;
G3 some leg of C has exactly the same non-empty dead set as that leg in a teacher combo; G4 shares >= 1 dead motor; G5 none shared.
Also: k, max Jaccard with any teacher combo (terciles), any front-leg dead, wheels only. 95 % interval = resampling combos within the cell.
Pre-fault part: onset snapshot (npz <mode>_onst, 29 values taken at the onset step right after the fault flag is set, before the next
physics step) and up250; no-fault robots: their post-onset means (height, tilt, vel_err, speed, power...) = healthy driving.
Usage (from gram_innov): p1_cost_where.py [--out results/p0/p1_cost_where.json]"""
import json, os, re, sys
import numpy as np
rng = np.random.default_rng(0)
BL = ["main0", "main1", "main2", "main3", "main4", "k10", "w20", "fb0", "fa0"]
T = {l.split("|")[0][11:-2]: l.rstrip("\n").split("|") for l in open("scripts/cmap/ca_jobs_g1_template.txt")}
TEACH = ["8+12", "9+13", "4+8", "5+9", "3+4+6+11", "2+5+7+10", "1+6+13", "0+7+12", "4+8+11", "5+9+10"]
TS = [set(map(int, t.split("+"))) for t in TEACH]
M = {"base": ("BBASEX", None), "C1": ("P1C1", "G1W"), "C2": ("P1C2", "G1W"), "C1@500": ("P1C1", "G1D15000W"),
     "M1@500": ("P1M1", "G1D15000W"), "M1": ("P1M1", "G1W"), "M2": ("P1M2", "G1W"), "M3": ("P1M3", "G1W"),
     "A3D@500": ("P1A3D", "G1D15000W"), "A3D@1000": ("P1A3D", "G1D15500W"), "A3D": ("P1A3D", "G1W")}
PRE = ["cmd_x", "cmd_y", "cmd_wz", "v_x", "v_y", "v_z", "w_x", "w_y", "w_z", "height", "g_x", "g_y", "g_z"] + [f"q{i}" for i in range(12)] + [f"fz{i}" for i in range(4)]
POST = ["height", "tilt", "vel_err", "speed", "power", "verr_orig", "werr", "jdev", "sat", "arate", "fj_dev"]
def load(K, pre):
    per, rob = {}, {}
    for b in BL:
        f = f"results/ca/D1W_BBASEX_{b}xa" if K == "BBASEX" else f"results/ca/{pre}_{K}_{b}"
        z = np.load(f + ".npz"); m = "dep"
        groups = re.search(r"W_DMASK=grp:(\S*)", T[b][4]).group(1).split(";")
        cls = np.array([groups[g] if groups[g] else "none" for g in z["fgrp"]])
        up = (z[m + "_surv"] > 0.5) & (z[m + "_up998"] > 0.5)
        if m + "_tb_tevalfall" in z:
            up &= z[m + "_tb_tevalfall"] < 0
        ab = z["p0_w0_ab"]; Lw = float(ab[1] - ab[0]); al, cm = z[f"{m}_p0_w0_along"] / Lw, z[f"{m}_p0_w0_cmd"] / Lw
        cont = up & ((cm < 0.2) | (al >= 0.5 * cm))
        for c in np.unique(cls):
            s = cls == c; per.setdefault(c, [[], []]); per[c][0].append(cont[s]); per[c][1].append(up[s])
        rob[b] = dict(cls=cls, onst=z[m + "_onst"], up250=z[m + "_up250"], jdef=z["jdefault"], **{k: z[m + "_" + k] for k in POST})
    return {c: (float(np.concatenate(v[0]).mean()), float(np.concatenate(v[1]).mean())) for c, v in per.items()}, rob
D, R = {}, {}
for n, (K, p) in M.items():
    D[n], R[n] = load(K, p)
combos = [c for c in D["base"] if c != "none" and c not in TEACH]
assert all(c in D[n] for n in D for c in combos)
def group(c):
    s = set(map(int, c.split("+")))
    if any(s > t for t in TS): return "G1 superset"
    if any(s < t for t in TS): return "G2 subset"
    leg = lambda x, l: {a for a in x if a % 4 == l}
    if any(leg(s, l) and leg(s, l) == leg(t, l) for t in TS for l in range(4)): return "G3 same-leg-pattern"
    if any(s & t for t in TS): return "G4 shares motor"
    return "G5 shares none"
info = {}
for c in combos:
    s = set(map(int, c.split("+")))
    info[c] = dict(group=group(c), k=len(s), jac=max(len(s & t) / len(s | t) for t in TS), front=any(a % 4 in (0, 1) and a < 12 for a in s),
                   wheels=all(a >= 12 for a in s))
q = np.quantile([info[c]["jac"] for c in combos], [1 / 3, 2 / 3])
for c in combos:
    j = info[c]["jac"]; info[c]["jterc"] = "J low" if j <= q[0] else ("J mid" if j <= q[1] else "J high")
def val(n, c, w):
    return D[n][c][w]
DIFF = {"A3D-ctrl": lambda c, w: val("A3D", c, w) - (val("C1", c, w) + val("C2", c, w)) / 2,
        "M1@500-C1@500": lambda c, w: val("M1@500", c, w) - val("C1@500", c, w),
        "meth-ctrl@1500": lambda c, w: np.mean([val(m, c, w) for m in ("M1", "M2", "M3")]) - (val("C1", c, w) + val("C2", c, w)) / 2,
        "A3D@500-C1@500": lambda c, w: val("A3D@500", c, w) - val("C1@500", c, w)}
LEV = {"base": lambda c, w: val("base", c, w), "ctrl": lambda c, w: (val("C1", c, w) + val("C2", c, w)) / 2,
       "meth": lambda c, w: np.mean([val(m, c, w) for m in ("M1", "M2", "M3")]), "A3D": lambda c, w: val("A3D", c, w)}
def cell(cs):
    e = {"n": len(cs)}
    for wi, wn in ((0, "cont"), (1, "up")):
        for ln, f in LEV.items():
            e[f"{wn}_{ln}"] = float(np.mean([f(c, wi) for c in cs]))
        for dn, f in DIFF.items():
            d = np.array([f(c, wi) for c in cs]); e[f"{wn}_{dn}"] = float(d.mean())
            if len(cs) >= 5:
                bs = [d[rng.integers(0, len(d), len(d))].mean() for _ in range(2000)]
                e[f"{wn}_{dn}_ci"] = [float(np.percentile(bs, 2.5)), float(np.percentile(bs, 97.5))]
    return e
out = {"n_combos": len(combos), "jac_cuts": q.tolist(), "cells": {}, "combos": {}}
ORDER = [("group", sorted({info[c]["group"] for c in combos})), ("k", sorted({info[c]["k"] for c in combos})), ("jterc", ["J low", "J mid", "J high"]),
         ("front", [True, False]), ("wheels", [True, False])]
print(f"{len(combos)} faulted non-teacher dev combos; Jaccard tercile cuts {q[0]:.3f} / {q[1]:.3f}")
for wn in ("cont", "up"):
    print(f"== {wn}: cell | n | base ctrl meth A3D | A3D-ctrl [CI] | M1@500-C1@500 [CI] | meth-ctrl@1500 [CI] | A3D@500-C1@500")
    for key, vals in ORDER + [("all", ["all"])]:
        for v in vals:
            cs = combos if key == "all" else [c for c in combos if info[c][key] == v]
            if not cs: continue
            e = cell(cs); out["cells"][f"{key}={v}"] = e
            ci = lambda d: (f"[{e[f'{wn}_{d}_ci'][0]:+.3f},{e[f'{wn}_{d}_ci'][1]:+.3f}]" if f"{wn}_{d}_ci" in e else "(n<5)")
            print(f"{key}={v!s:20s} {e['n']:3d} | {e[wn + '_base']:.3f} {e[wn + '_ctrl']:.3f} {e[wn + '_meth']:.3f} {e[wn + '_A3D']:.3f} | "
                  f"{e[wn + '_A3D-ctrl']:+.3f} {ci('A3D-ctrl')} | {e[wn + '_M1@500-C1@500']:+.3f} {ci('M1@500-C1@500')} | "
                  f"{e[wn + '_meth-ctrl@1500']:+.3f} {ci('meth-ctrl@1500')} | {e[wn + '_A3D@500-C1@500']:+.3f}")
for c in combos:
    out["combos"][c] = dict(info[c], **{f"cont_{n}": D[n][c][0] for n in D}, **{f"up_{n}": D[n][c][1] for n in D},
                            cont_A3D_ctrl=float(DIFF["A3D-ctrl"](c, 0)))
names = lambda c: ",".join(["FL", "FR", "RL", "RR"][a % 4] + ["hip", "thigh", "calf", "wheel"][a // 4] for a in map(int, c.split("+")))
srt = sorted(combos, key=lambda c: DIFF["A3D-ctrl"](c, 0))
for lab, cs in (("largest A3-d - ctrl LOSS (cont)", srt[:15]), ("largest A3-d - ctrl GAIN (cont)", srt[::-1][:15])):
    print("== " + lab + ": combo | group | k | Jac | dead | base ctrl A3D | A3D-ctrl")
    for c in cs:
        i = info[c]
        print(f"  {c:12s} {i['group']:20s} {i['k']} {i['jac']:.2f} {names(c):40s} {val('base', c, 0):.3f} {LEV['ctrl'](c, 0):.3f} {val('A3D', c, 0):.3f} {DIFF['A3D-ctrl'](c, 0):+.3f}")
# pre-fault / healthy part: robots are the same across models (same job lines, seeded) -> paired per robot
def pooled(n, sel):
    return {k: np.concatenate([R[n][b][k][sel(R[n][b])] for b in BL]) for k in ("onst", "up250") + tuple(POST)}
print("== pre-fault (onset snapshot, faulted robots) and no-fault robots (post-onset = healthy driving); paired by robot; mean (SE)")
out["prefault"] = {}
for lab, sel in (("faulted robots, onset snapshot", lambda r: r["cls"] != "none"), ("no-fault robots", lambda r: r["cls"] == "none")):
    P = {n: pooled(n, sel) for n in ("base", "C1", "C2", "M1", "A3D")}
    jd = R["base"]["main0"]["jdef"]
    def feats(p):
        o = p["onst"]
        f = {"onset |v_xy - cmd_xy|": np.linalg.norm(o[:, 3:5] - o[:, 0:2], axis=1), "onset speed |v_xy|": np.linalg.norm(o[:, 3:5], axis=1),
             "onset height": o[:, 9], "onset tilt |g_xy|": np.linalg.norm(o[:, 10:12], axis=1), "onset |w_xy|": np.linalg.norm(o[:, 6:8], axis=1),
             "onset mean |q - q_default|": np.abs(o[:, 13:25] - jd).mean(1), "up250": p["up250"]}
        if lab == "no-fault robots":
            f.update({f"post-onset {k}": p[k] for k in POST})
        return f
    F = {n: feats(P[n]) for n in P}; out["prefault"][lab] = {}
    print(f"-- {lab}: n {len(P['A3D']['up250'])} robots | " + " ".join(f"{n}" for n in F) + " | A3D - mean(C1,C2) (SE) | M1 - mean(C1,C2) (SE)")
    for k in F["A3D"]:
        cm_ = (F["C1"][k] + F["C2"][k]) / 2; d = F["A3D"][k] - cm_; dm = F["M1"][k] - cm_
        out["prefault"][lab][k] = {n: float(F[n][k].mean()) for n in F} | {"A3D-ctrl": float(d.mean()), "A3D-ctrl_se": float(d.std() / len(d) ** 0.5),
                                                                          "M1-ctrl": float(dm.mean()), "M1-ctrl_se": float(dm.std() / len(dm) ** 0.5)}
        print(f"   {k:32s} " + " ".join(f"{F[n][k].mean():.4f}" for n in F) + f" | {d.mean():+.4f} ({d.std() / len(d) ** 0.5:.4f}) | {dm.mean():+.4f} ({dm.std() / len(dm) ** 0.5:.4f})")
if len(sys.argv) > 2 and sys.argv[1] == "--out":
    json.dump(out, open(sys.argv[2], "w"), indent=1)
