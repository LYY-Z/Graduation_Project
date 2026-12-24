"""补充：开发集 k=3 分组在两类对照下的趋势；公平对照相对提升；稳健性条件相对提升；MuJoCo 动摩擦；分组 MuJoCo 种子配对；类级覆盖的保持。"""
from fa_lib import *
rd = lambda f: list(csv.DictReader(open(os.path.join(RO, f), encoding="utf-8-sig")))
print("== T12b/T13b/T06b/T08 相对提升 = 差/后者均值")
for f, ks in (("T12b_b4_compare.csv", ("k2", "k3")), ("T13b_b5_compare.csv", ("k2", "k3", "k4")), ("T06b_t3_compare.csv", ("k2", "k3", "k4")), ("T08_t4_compare.csv", ("k2", "k3", "k4"))):
    for r in rd(f):
        if r["k"] in ks: print(f[:4], r["比较"], r["条件/读点"], r["k"], f"{float(r['前者均值']):.3f} vs {float(r['后者均值']):.3f} 差 {float(r['差']):+.3f} 相对 {float(r['差']) / float(r['后者均值']):+.1%} {r['正配对/总数']}")
c, M = mujoco(); K = np.array([len(x) for x in c]); W = np.array([sum(a >= 12 for a in x) for x in c])
print("\n== MuJoCo 分组 种子配对")
for k in (3, 4):
    for g, s in ((">=2 轮", W >= 2), ("=1 轮", W == 1), ("=0 轮", W == 0)):
        s = s & (K == k); m = {n: M[n][:, s].mean(1) for n in NETS}; d = m["LSC"][:, None] - m["MSYM"][None]; p = m["LSC"][:, None] - m["PHC"][None]
        print(k, g, int(s.sum()), {n: round(m[n].mean(), 3) for n in NETS}, f"{d.mean():+.3f} {(d > 0).sum()}/{d.size} 整机 {p.mean():+.3f} {(p > 0).sum()}/{p.size}")
c, M = mujoco("dyn"); K = np.array([len(x) for x in c])
print("\n== MuJoCo 动摩擦", {k: {n: round(M[n][:, K == k].mean(), 3) for n in NETS} for k in (2, 3)}, "逐类胜率", {k: f"{int((M['LSC'].mean(0) > M['MSYM'].mean(0))[K == k].sum())}/{(K == k).sum()}" for k in (2, 3)})
cls, T = table(10000); _, MM = mujoco(); A = {n: T[n].mean(0)[1:] for n in NETS}; B = {n: MM[n].mean(0) for n in NETS}; K = np.array([len(x) for x in cls[1:]])
print("\n== 两个仿真器逐类一致性：Isaac 与 MuJoCo 类成功率相关", {n: round(np.corrcoef(A[n], B[n])[0, 1], 3) for n in NETS}, "类领先差相关", {k: round(np.corrcoef((A["LSC"] - A["MSYM"])[K == k], (B["LSC"] - B["MSYM"])[K == k])[0, 1], 3) for k in (2, 3, 4)})
g = A["LSC"] - A["MSYM"] > .1; print("Isaac 领先>0.1 的类", int(g.sum()), "其中 MuJoCo 仍领先", int((g & (B["LSC"] > B["MSYM"])).sum()))
i = cls[1:].index((0, 8, 10)); print("0+8+10 种子均值", {n: round(A[n][i], 4) for n in NETS})
print("\n== 平均到 5 个读点的行驶成功率（每读点先取种子均值；描述）")
for k in (1, 2, 3, 4):
    v = {n: np.mean([(lambda c, X: X[n][:, [len(q) == k for q in c]].mean())(*table(rp)) for rp in (5000, 10000, 14500, 19000, 23499)]) for n in NETS}; print(k, {n: round(x, 4) for n, x in v.items()})
