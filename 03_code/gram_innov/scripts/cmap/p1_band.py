"""12-12 P1-1 "另报告" (master_plan_v3 6.3 / P1-1; report only, not a gate): development-set combinations WITHOUT a teacher
(not one of the 10 teacher combos), banded by distance to the nearest teacher (teachers incl. mirrors):
  near = shares a leg with some teacher AND the failed joint types on that leg overlap;
  leg  = shares a failed leg with some teacher but never overlapping types;
  far  = no failed leg in common with any teacher.
Within each band: tertiles of the base's own per-combo cont (low / mid / high, cut points over all no-teacher faulted combos).
Cell value = mean over combos of (A - B) per-combo cont (each combo once); 95 % interval by resampling combos (2000) only for
cells with >= 10 combos (plan: < 10 -> descriptive only). Usage: p1_band.py <A> <B> [--preA G1W --preB G1W] [--out f]"""
import argparse, json, os, re
import numpy as np
ap = argparse.ArgumentParser(); ap.add_argument("A"); ap.add_argument("B"); ap.add_argument("--preA", default="G1W"); ap.add_argument("--preB", default="G1W")
ap.add_argument("--out", default=""); a = ap.parse_args(); rng = np.random.default_rng(0)
BL = ["main0", "main1", "main2", "main3", "main4", "k10", "w20", "fb0", "fa0"]
T = {l.split("|")[0][11:-2]: l.rstrip("\n").split("|") for l in open("scripts/cmap/ca_jobs_g1_template.txt")}
TEACH = ["8+12", "9+13", "4+8", "5+9", "3+4+6+11", "2+5+7+10", "1+6+13", "0+7+12", "4+8+11", "5+9+10"]
def percombo(K, pre):
    d = {}
    for b in BL:
        j = f"D1W_BBASEX_{b}xa" if K == "BBASEX" else f"{pre}_{K}_{b}"; f = "results/ca/" + j
        z = np.load(f + ".npz"); m = "dep"
        groups = re.search(r"W_DMASK=grp:(\S*)", T[b][4]).group(1).split(";")
        cls = np.array([groups[g] if groups[g] else "none" for g in z["fgrp"]])
        up = (z[m + "_surv"] > 0.5) & (z[m + "_up998"] > 0.5)
        if m + "_tb_tevalfall" in z:
            up &= z[m + "_tb_tevalfall"] < 0
        ab = z["p0_w0_ab"]; Lw = float(ab[1] - ab[0]); al, cm = z[f"{m}_p0_w0_along"] / Lw, z[f"{m}_p0_w0_cmd"] / Lw
        cont = up & ((cm < 0.2) | (al >= 0.5 * cm))
        for c in np.unique(cls):
            d.setdefault(c, []).append(cont[cls == c])
    return {c: float(np.concatenate(v).mean()) for c, v in d.items()}
legmap = lambda c: {l: {a_ // 4 for a_ in map(int, c.split("+")) if a_ % 4 == l} for l in range(4)}
TL = [legmap(t) for t in TEACH]
def band(c):
    m = legmap(c); shared = False
    for t in TL:
        for l in range(4):
            if m[l] and t[l]:
                shared = True
                if m[l] & t[l]:
                    return "near"
    return "leg" if shared else "far"
A, B, base = percombo(a.A, a.preA), percombo(a.B, a.preB), percombo("BBASEX", "")
combos = [c for c in base if c != "none" and c not in TEACH]
assert all(c in A and c in B for c in combos)
q = np.quantile([base[c] for c in combos], [1 / 3, 2 / 3])
tier = lambda c: "low" if base[c] < q[0] else ("mid" if base[c] < q[1] else "high")
print(f"{a.preA}_{a.A} - {a.preB}_{a.B}; {len(combos)} no-teacher faulted dev combos; base tertile cuts {q[0]:.3f} / {q[1]:.3f}")
out = {"A": a.A, "B": a.B, "cuts": q.tolist(), "cells": {}}
for bd in ("near", "leg", "far", "all"):
    for tr in ("low", "mid", "high", "all"):
        cs = [c for c in combos if (bd == "all" or band(c) == bd) and (tr == "all" or tier(c) == tr)]
        if not cs:
            continue
        d = np.array([A[c] - B[c] for c in cs]); e = {"n": len(cs), "mean": float(d.mean()), "base": float(np.mean([base[c] for c in cs]))}
        if len(cs) >= 10:
            bs = [d[rng.integers(0, len(d), len(d))].mean() for _ in range(2000)]; e["lo"], e["hi"] = float(np.percentile(bs, 2.5)), float(np.percentile(bs, 97.5))
        out["cells"][f"{bd}/{tr}"] = e
        print(f"{bd:4s} {tr:4s} n={len(cs):3d} base {e['base']:.3f}  A-B {e['mean']:+.3f}" + (f" [{e['lo']:+.3f}, {e['hi']:+.3f}]" if "lo" in e else " (descriptive, n < 10)"))
if a.out:
    json.dump(out, open(a.out, "w"), indent=1)
