"""角度 3 补充：失效轮电机数分组在各读点的表现（检查结论随训练是否改变）；两级自助法区间（种子 x 类，描述）。"""
from fa_lib import *
RP = (5000, 10000, 14500, 19000, 23499); rng = np.random.default_rng(0); rows = []
def boot(X, Y, n=4000):
    d = [X[rng.integers(0, len(X), len(X))][:, c].mean() - Y[rng.integers(0, len(Y), len(Y))][:, c].mean() for c in (rng.integers(0, X.shape[1], X.shape[1]) for _ in range(n))]
    return np.percentile(d, [2.5, 97.5])
for rp in RP:
    cls, T = table(rp); K = np.array([len(c) for c in cls]); W = np.array([sum(a >= 12 for a in c) for c in cls]); N = np.array([len({a % 4 for a in c}) for c in cls])
    H = np.array([max([sum(a % 4 == l for a in c) for l in range(4)]) for c in cls])
    for k in (3, 4):
        for g, s in (("失效轮电机>=2", W >= 2), ("失效轮电机=1", W == 1), ("失效轮电机=0", W == 0), ("涉及>=3条腿", N >= 3), ("涉及<=2条腿", N <= 2)):
            s = s & (K == k); X = {n: T[n][:, s] for n in NETS}; m = {n: X[n].mean(1) for n in NETS}
            d = m["LSC"][:, None] - m["MSYM"][None]; p = m["LSC"][:, None] - m["PHC"][None]; lo, hi = boot(X["LSC"], X["MSYM"])
            r = dict(读点=rp, k=k, 分组=g, 类数=int(s.sum()), 共享=m["LSC"].mean(), 对称=m["MSYM"].mean(), 整机=m["PHC"].mean(), 差_对称=d.mean(), 自助下=lo, 自助上=hi, 配对_对称=f"{(d > 0).sum()}/{d.size}", 差_整机=p.mean(), 配对_整机=f"{(p > 0).sum()}/{p.size}")
            rows.append(r); print(" ".join(f"{x}={v:.3f}" if isinstance(v, float) else f"{x}={v}" for x, v in r.items()))
    A = {n: T[n].mean(0) for n in NETS}
    print("  逐类胜率 共享>对称", {k: f"{int((A['LSC'] > A['MSYM'])[K == k].sum())}/{(K == k).sum()}" for k in (1, 2, 3, 4)}, "共享>整机", {k: f"{int((A['LSC'] > A['PHC'])[K == k].sum())}/{(K == k).sum()}" for k in (1, 2, 3, 4)},
          ">=0.5 类数", {k: tuple(int((A[n][K == k] >= .5 - 1e-9).sum()) for n in NETS) for k in (2, 3, 4)})
with open(os.path.join(OUT, "a3_groups_readpoints.csv"), "w", encoding="utf-8-sig", newline="") as f:
    w = csv.DictWriter(f, rows[0].keys()); w.writeheader(); w.writerows(rows)
