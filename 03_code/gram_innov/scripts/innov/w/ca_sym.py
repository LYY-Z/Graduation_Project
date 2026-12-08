"""12-08 S1 symmetric-error check: per B2 configuration, upright of the configuration vs its left-right mirror
(FL<->FR, RL<->RR, same joint type). Reports mean |u(c) - u(mirror c)| over unordered pairs, by fault class, plus the
value expected from sampling noise alone for a perfectly symmetric policy (sqrt(2/pi) * sqrt(p(1-p)(1/n1+1/n2))).
Usage: python ca_sym.py results/ca results/ca/groups_B2.json LABEL:B2file:S3file:mode [...]"""
import json
import os
import sys

import numpy as np

RD = sys.argv[1]
G = json.load(open(sys.argv[2]))
groups, gcls = [tuple(sorted(g)) for g in G["groups"]], G["class"]
LP = [1, 0, 3, 2]
mir = lambda a: (a // 4) * 4 + LP[a % 4]
uniq = sorted(set(g for g in groups if g))   # duplicate configurations (same actuator set in several slots) are pooled
gid = {g: [i for i, h in enumerate(groups) if h == g] for g in uniq}
ucls = {g: gcls[gid[g][0]] for g in uniq}
pairs = []
for a_, g in enumerate(uniq):
    mg = tuple(sorted(mir(a) for a in g))
    if mg in gid and uniq.index(mg) > a_:
        pairs.append((g, mg))


def upk(d, m):
    return [k for k in d.files if k.startswith(m + "_up") and k[len(m) + 3:].isdigit() and int(k[len(m) + 3:]) > 900][0]


def pooled(d, m):
    u = d[m + "_surv"].astype(float) * d[upk(d, m)]
    f = d["fgrp"]
    out = {}
    for g in uniq:
        sel = np.isin(f, gid[g])
        out[g] = (u[sel].mean() if sel.any() else np.nan, sel.sum())
    return out


def per_group(d, m, ng):
    u = d[m + "_surv"].astype(float) * d[upk(d, m)]
    f = d["fgrp"]
    return np.array([u[f == k].mean() if (f == k).any() else np.nan for k in range(ng)]), np.array([(f == k).sum() for k in range(ng)])


print(f"B2 unique configurations {len(uniq)}, mirror pairs {len(pairs)} (self-mirrored and random 3/4-dead without a mirror partner excluded); robots per pair side: {sorted(set(len(gid[a]) for a, _ in pairs))} slots")
classes = sorted(set(ucls[g] for g, _ in pairs))
print("| system | all pairs: mean abs(L-R) | noise-only expectation | " + " | ".join(classes) + " | whole leg FL-FR, RL-RR |")
print("|---|---|---|" + "---|" * len(classes) + "---|")
for spec in sys.argv[3:]:
    lab, b2, s3, m = spec.split(":")
    d = np.load(os.path.join(RD, b2 + ".npz"))
    U = pooled(d, m)
    dif = np.array([abs(U[a][0] - U[b][0]) for a, b in pairs])
    p = np.array([(U[a][0] + U[b][0]) / 2 for a, b in pairs])
    nz = np.sqrt(2 / np.pi) * np.sqrt(p * (1 - p) * np.array([1 / U[a][1] + 1 / U[b][1] for a, b in pairs]))
    pc = [np.nanmean([abs(U[a][0] - U[b][0]) for a, b in pairs if ucls[a] == c]) for c in classes]
    s = np.load(os.path.join(RD, s3 + ".npz"))
    us, _ = per_group(s, m, int(s["fgrp"].max()) + 1)
    wl = f"{abs(us[1] - us[2]):.2f}, {abs(us[3] - us[4]):.2f}"
    print(f"| {lab} | {np.nanmean(dif):.3f} | {np.nanmean(nz):.3f} | " + " | ".join(f"{x:.3f}" for x in pc) + f" | {wl} |")
