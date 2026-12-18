"""12-14 video class selection (read-only): per dev class success of R18LSC10000 and R18PHC9999, median-difference class per big class."""
import os, re, sys, json
import numpy as np
sys.argv_ = sys.argv; sys.argv = [sys.argv[0]]
exec(open("scripts/cmap/p1_a3d_read.py").read().split("R = {")[0])
sys.argv = sys.argv_
def devcls(K):
    pc = {}
    for b in BL:
        f = f"results/ca/G1W_{K}_{b}"
        if not os.path.exists(f + ".json"): return None
        groups = re.search(r"W_DMASK=grp:(\S*)", T[b][4]).group(1).split(";"); cont, g = rob(f)
        cl = np.array([groups[x] if groups[x] else "none" for x in g])
        for c in np.unique(cl): pc.setdefault(c, []).append(cont[cl == c])
    return {c: (float(np.concatenate(v).mean()), int(sum(len(x) for x in v))) for c, v in pc.items()}
A = devcls("R18LSC10000"); B = devcls("R18PHC9999")
print("blocks", BL)
out = {}
for k in (0, 1, 2, 3, 4):
    cs = sorted(c for c in A if (0 if c == "none" else len(c.split("+"))) == k)
    rows = sorted(((A[c][0] - B[c][0], c) for c in cs))
    print(f"k{k}: {len(cs)} classes; class-equal mean LSC {np.mean([A[c][0] for c in cs]):.3f} PHC {np.mean([B[c][0] for c in cs]):.3f}; n per class {sorted(set(A[c][1] for c in cs))}")
    if k >= 2:
        m = len(rows); med = rows[(m - 1) // 2] if m % 2 else rows[m // 2 - 1: m // 2 + 1]
        print(f"   diff (LSC-PHC) sorted: min {rows[0][0]:+.3f} p25 {rows[m//4][0]:+.3f} median-index {(m-1)//2} max {rows[-1][0]:+.3f}; median entries: {med}")
        for d, c in rows[max(0, (m - 1) // 2 - 3):(m - 1) // 2 + 5]:
            print(f"     {c:14s} LSC {A[c][0]:.3f} PHC {B[c][0]:.3f} diff {d:+.3f}")
        out[f"k{k}"] = [(c, A[c][0], B[c][0], d) for d, c in rows]
json.dump(out, open("tmp/vid_cls.json", "w"), indent=0)
