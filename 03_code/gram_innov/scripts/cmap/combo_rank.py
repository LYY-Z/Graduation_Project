"""12-14 coordinator (§7.71 draft, plan item 21 (b)): per-combination strict-cont scores of a model on the dev set (9 blocks G1W_<KEY>_<blk>,
W cell, dep; same rob() / class mapping as dev() of p1_a3d_read.py), for all k2 and k3 combinations, sorted ascending; BBASEX
(D1W_BBASEX_<blk>xa, same robots) listed beside. Existing data only, no new evals. Mirror pairs are separate classes here.
Usage (from gram_innov): combo_rank.py <KEY> [--out f]"""
import json, os, re, sys
import numpy as np
K = sys.argv[1]; sys.argv_ = sys.argv; sys.argv = [sys.argv[0]]
exec(open("scripts/cmap/p1_a3d_read.py").read().split("R = {")[0])
def per(Kx):
    pc = {}
    for b in BL:
        f = f"results/ca/D1W_BBASEX_{b}xa" if Kx == "BBASEX" else f"results/ca/G1W_{Kx}_{b}"
        groups = re.search(r"W_DMASK=grp:(\S*)", T[b][4]).group(1).split(";"); cont, g = rob(f)
        cls = np.array([groups[x] if groups[x] else "none" for x in g])
        for c in np.unique(cls): pc.setdefault(c, []).append(cont[cls == c])
    return {c: (float(np.concatenate(v).mean()), int(sum(len(x) for x in v))) for c, v in pc.items()}
A, B = per(K), per("BBASEX")
rows = []
for c, (v, n) in A.items():
    k = kind(c)
    if k in ("k2", "k3"): rows.append((k, c, v, n, B[c][0]))
out = {}
for k in ("k2", "k3"):
    R = sorted([r for r in rows if r[0] == k], key=lambda r: r[2])
    print(f"== {k}: {len(R)} dev combinations, {K} ascending (combo | {K} | BBASEX | diff | n)")
    for _, c, v, n, b in R: print(f"  {c:12s} {v:.3f} {b:.3f} {v - b:+.3f} {n}")
    out[k] = [dict(combo=c, score=v, bbasex=b, n=n) for _, c, v, n, b in R]
for c in ("8+12", "9+13", "4+8", "5+9", "3+4+6+11", "2+5+7+10", "1+6+13", "0+7+12", "4+8+11", "5+9+10"):
    if c in A: print(f"old teacher combo {c:10s} {K} {A[c][0]:.3f} BBASEX {B[c][0]:.3f} n {A[c][1]}")
if "--out" in sys.argv_: json.dump(out, open(sys.argv_[sys.argv_.index("--out") + 1], "w"), indent=1)
