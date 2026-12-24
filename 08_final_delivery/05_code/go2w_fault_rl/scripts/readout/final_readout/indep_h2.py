# independent recomputation of H1 (no ro_lib import): 10000-iteration D(0.5), k2/k3, from the raw G1W npz files
import numpy as np, collections, itertools
CA = "/path/to/ws/gram_innov/results/ca"
keys = {"LSC": ["R18LSCS223499", "R18LSCS323499", "R18LSCS423499"],
        "MSYM": ["R18MSYML23499", "R18MSYMS323499", "R18MSYMS423499"],
        "PHC": ["R18PHCL23499", "R18PHCS423499"]}
def reading(k):
    acc = collections.defaultdict(lambda: [0, 0])
    for b in "main0 main1 main2 main3 main4 k10 w20 fb0 fa0".split():
        z = np.load(f"{CA}/G1W_{k}_{b}.npz")
        ab = z["p0_w0_ab"]; L = float(ab[1] - ab[0])
        al, cm = z["dep_p0_w0_along"] / L, z["dep_p0_w0_cmd"] / L
        ok = (z["dep_surv"] > .5) & (z["dep_up998"] > .5) & (z["dep_tb_tevalfall"] < 0) & ((cm < .2) | (al >= .5 * cm))
        for row, o in zip(z["fmask"].astype(bool), ok):
            a = acc[row.tobytes()]; a[0] += int(o); a[1] += 1
    out = {}
    for n in (0, 2, 3):
        v = [a[0] / a[1] for c, a in acc.items() if sum(np.frombuffer(c, bool)) == n]
        out[n] = (float(np.mean(v)), len(v))
    return out
R = {a: [reading(k) for k in ks] for a, ks in keys.items()}
for n in (0, 2, 3):
    V = {a: np.array([r[n][0] for r in R[a]]) for a in R}
    s = np.sqrt(sum((len(v) - 1) * v.var(ddof=1) for v in V.values()) / sum(len(v) - 1 for v in V.values()))
    best = max(("MSYM", "PHC"), key=lambda a: V[a].mean())
    pairs = [x - y for x in V["LSC"] for y in V[best]]
    pp = [x - y for x in V["LSC"] for y in V["PHC"]]
    print(f"k{n} classes={R['LSC'][0][n][1]} means " + " ".join(f"{a}={v.mean():.4f}" for a, v in V.items()),
          f"| best={best} b={V['LSC'].mean()-V[best].mean():+.4f} s={s:.4f} h={max(.05,2*s):.4f} pairs+={sum(p>0 for p in pairs)}/{len(pairs)} min={min(pairs):+.4f}",
          f"| vsPHC pairs+={sum(p>0 for p in pp)}/{len(pp)}")
    print("   per seed", {a: [round(float(x), 4) for x in v] for a, v in V.items()})

P = reading("R18PANCL23499")
for n in (2, 3):
    v = np.array([r[n][0] for r in R["LSC"]]); h = max(.05, 2 * v.std(ddof=1))
    print(f"PANC k{n} {P[n][0]:.4f} diff={P[n][0]-v.mean():+.4f} h_twoarm={h:.4f} above_max={P[n][0]-v.max():+.4f}")
