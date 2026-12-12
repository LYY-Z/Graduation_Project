"""12-12 §7.57: how far beyond its own combination each of the 5 new specialists (model_15996) reaches. Dev set, W cell, dep mode,
lines G1W_<P1Sx>_<blk> (p1b_jobs.py dev; same robots as D1W_BBASEX_<blk>xa and the controls G1W_P1C1/P1C2_<blk>).
Per robot as g1_dev.py: up = survived & upright (& no TB fall); cont = up & (cmd < 0.2 or along >= 0.5 cmd) on window w0.
Per dev combination (robots pooled over blocks): specialist minus BBASEX and minus control mean ((C1 + C2) / 2, @1500).
Relation of a faulted combination C to THIS specialist's set S = {own combo, its mirror} (as §7.55, first match wins):
own (C in S); G1 C strictly contains a member of S; G2 C strict subset of one; G3 some leg of C has exactly the same non-empty dead set as
that leg in a member of S; G4 shares >= 1 dead motor; G5 none shared. Also by k and by Jaccard with S (max over S; bins 0 | (0,1/3] |
(1/3,1) | own = 1). none class separately. Lists combinations with cont(spec) - control mean >= 0.05.
Usage (from gram_innov): p1_spec_reach.py [--out results/p0/p1_spec_reach.json]"""
import json, os, re, sys
import numpy as np
BL = ["main0", "main1", "main2", "main3", "main4", "k10", "w20", "fb0", "fa0"]
T = {l.split("|")[0][11:-2]: l.rstrip("\n").split("|") for l in open("scripts/cmap/ca_jobs_g1_template.txt")}
MIR = {0: 1, 1: 0, 2: 3, 3: 2}
mir = lambda c: "+".join(str(x) for x in sorted(4 * (a // 4) + MIR[a % 4] for a in map(int, c.split("+"))))
SPEC = {"P1SbFL": "8+12", "P1SaFL": "4+8", "P1Sg": "3+4+6+11", "P1Sm": "1+6+13", "P1Sf": "4+8+11"}
def load(K):
    per = {}
    for b in BL:
        f = f"results/ca/D1W_BBASEX_{b}xa" if K == "BBASEX" else f"results/ca/G1W_{K}_{b}"
        if not os.path.exists(f + ".json"): return None
        z = np.load(f + ".npz"); m = "dep"
        groups = re.search(r"W_DMASK=grp:(\S*)", T[b][4]).group(1).split(";")
        cls = np.array([groups[g] if groups[g] else "none" for g in z["fgrp"]])
        up = (z[m + "_surv"] > 0.5) & (z[m + "_up998"] > 0.5)
        if m + "_tb_tevalfall" in z: up &= z[m + "_tb_tevalfall"] < 0
        ab = z["p0_w0_ab"]; Lw = float(ab[1] - ab[0]); al, cm = z[f"{m}_p0_w0_along"] / Lw, z[f"{m}_p0_w0_cmd"] / Lw
        cont = up & ((cm < 0.2) | (al >= 0.5 * cm))
        for c in np.unique(cls):
            s = cls == c; per.setdefault(c, [[], []]); per[c][0].append(cont[s]); per[c][1].append(up[s])
    return {c: (float(np.concatenate(v[0]).mean()), float(np.concatenate(v[1]).mean())) for c, v in per.items()}
base, c1, c2 = load("BBASEX"), load("P1C1"), load("P1C2")
assert base and c1 and c2, "BBASEX / control dev lines missing"
ctrl = {c: tuple((c1[c][w] + c2[c][w]) / 2 for w in (0, 1)) for c in base}
def rel(c, S):
    s = set(map(int, c.split("+"))); TS = [set(map(int, t.split("+"))) for t in S]
    if any(s == t for t in TS): return "own"
    if any(s > t for t in TS): return "G1 superset"
    if any(s < t for t in TS): return "G2 subset"
    leg = lambda x, l: {a for a in x if a % 4 == l}
    if any(leg(s, l) and leg(s, l) == leg(t, l) for t in TS for l in range(4)): return "G3 same-leg-pattern"
    if any(s & t for t in TS): return "G4 shares motor"
    return "G5 shares none"
def jbin(j):
    return "J=0" if j == 0 else ("J(0,1/3]" if j <= 1 / 3 else ("J(1/3,1)" if j < 1 else "J=1 own"))
out = {}
for K, own in SPEC.items():
    D = load(K)
    if D is None:
        print(f"== {K}: dev lines incomplete"); continue
    S = [own, mir(own)]; rows = {}
    for c in base:
        r = dict(cont=D[c][0], up=D[c][1], cont_d_base=D[c][0] - base[c][0], up_d_base=D[c][1] - base[c][1],
                 cont_d_ctrl=D[c][0] - ctrl[c][0], up_d_ctrl=D[c][1] - ctrl[c][1])
        if c != "none":
            s = set(map(int, c.split("+")))
            r.update(rel=rel(c, S), k=len(s), jac=max(len(s & set(map(int, t.split("+")))) / len(s | set(map(int, t.split("+")))) for t in S))
            r["jbin"] = jbin(r["jac"])
        rows[c] = r
    cells = {}
    fc = [c for c in rows if c != "none"]
    for key, vals in (("rel", ["own", "G1 superset", "G2 subset", "G3 same-leg-pattern", "G4 shares motor", "G5 shares none"]),
                      ("k", [1, 2, 3, 4]), ("jbin", ["J=0", "J(0,1/3]", "J(1/3,1)", "J=1 own"])):
        for v in vals:
            cs = [c for c in fc if rows[c][key] == v]
            if cs:
                cells[f"{key}={v}"] = dict(n=len(cs), **{f: float(np.mean([rows[c][f] for c in cs])) for f in ("cont_d_base", "up_d_base", "cont_d_ctrl", "up_d_ctrl")})
    cells["none"] = {f: rows["none"][f] for f in ("cont_d_base", "up_d_base", "cont_d_ctrl", "up_d_ctrl")}
    win = sorted([c for c in fc if rows[c]["cont_d_ctrl"] >= 0.05], key=lambda c: -rows[c]["cont_d_ctrl"])
    out[K] = dict(own=S, combos=rows, cells=cells, beats_ctrl_005=win, n_beats_ctrl_005=len(win), n_faulted=len(fc))
    print(f"== {K} (own {S}): {len(fc)} faulted dev combos; cont >= ctrl + 0.05 in {len(win)}")
    print("   cell | n | cont-base up-base | cont-ctrl up-ctrl")
    for k_, e in cells.items():
        print(f"   {k_:24s} {e.get('n', '-')!s:>3s} | {e['cont_d_base']:+.3f} {e['up_d_base']:+.3f} | {e['cont_d_ctrl']:+.3f} {e['up_d_ctrl']:+.3f}")
    print("   beats ctrl by >= 0.05 (cont): " + ", ".join(f"{c}[{rows[c]['rel'].split()[0]}]{rows[c]['cont_d_ctrl']:+.2f}" for c in win))
if len(sys.argv) > 2 and sys.argv[1] == "--out":
    json.dump(out, open(sys.argv[2], "w"), indent=1)
