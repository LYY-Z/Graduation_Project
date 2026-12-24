"""角度 2、3：逐类胜率、阈值覆盖、事先规定的结构分组。Isaac 开发集第 10000 次迭代（共享 4、对称 4、整机 3 个种子），并列 MuJoCo 同一批类。"""
from fa_lib import *
cls, T = table(10000); c2, M = mujoco(); assert c2 == [c for c in cls if c]
K = np.array([len(c) for c in cls]); A = {n: T[n].mean(0) for n in NETS}
MJm = {n: np.concatenate([[np.nan], M[n].mean(0)]) for n in NETS}
_, Ssurv = table(10000, "S"); SV = {n: Ssurv[n].mean(0) for n in NETS}
rows = []
for i, c in enumerate(cls):
    r = dict(类=cid(c), 电机=name(c), k=len(c))
    for n in NETS: r[CN[n]] = round(A[n][i], 4)
    r["共享-对称"] = round(A["LSC"][i] - A["MSYM"][i], 4); r["共享-整机"] = round(A["LSC"][i] - A["PHC"][i], 4)
    r["共享种子范围"] = f"{T['LSC'][:, i].min():.2f}-{T['LSC'][:, i].max():.2f}"; r["对称种子范围"] = f"{T['MSYM'][:, i].min():.2f}-{T['MSYM'][:, i].max():.2f}"
    r["整机种子范围"] = f"{T['PHC'][:, i].min():.2f}-{T['PHC'][:, i].max():.2f}"
    for n in NETS: r["MuJoCo" + CN[n]] = round(MJm[n][i], 4)
    for n in NETS: r["存活" + CN[n]] = round(SV[n][i], 4)
    rows.append(r)
with open(os.path.join(OUT, "per_class_dev_10000.csv"), "w", encoding="utf-8-sig", newline="") as f:
    w = csv.DictWriter(f, rows[0].keys()); w.writeheader(); w.writerows(rows)
print("== 逐类胜率（类均值严格大于）与差值分位")
def win(X, tag, keep):
    for ctl in ("MSYM", "PHC"):
        for k in (1, 2, 3, 4, (1, 2, 3, 4), (2, 3, 4)):
            s = np.isin(K, k) & keep; d = (X["LSC"] - X[ctl])[s]
            print(f"{tag} 共享>{CN[ctl]} k={k}: {(d > 0).sum()}/{s.sum()}={(d > 0).mean():.3f} 平 {(d == 0).sum()} 中位 {np.median(d):+.4f} Q1 {np.percentile(d, 25):+.4f} Q3 {np.percentile(d, 75):+.4f} >+0.1 的类 {(d > .1).sum()} <-0.1 的类 {(d < -.1).sum()}")
    s = keep & (K > 0); print(tag, "共享为三者最高的类", {k: f"{((X['LSC'] > X['MSYM']) & (X['LSC'] > X['PHC']))[K == k].sum()}/{(K == k).sum()}" for k in (1, 2, 3, 4)})
win(A, "Isaac", K > 0); win(MJm, "MuJoCo", K > 0)
print("\n== 类均值成功率不低于阈值的类数")
for tag, X in (("Isaac", A), ("MuJoCo", MJm)):
    for th in (0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9):
        print(tag, th, {f"k{k}": tuple(int((X[n][K == k] >= th - 1e-9).sum()) for n in NETS) for k in (1, 2, 3, 4)}, "合计", tuple(int((X[n][K > 0] >= th - 1e-9).sum()) for n in NETS))
for k in (3, 4):
    s = K == k; print("k", k, "对称/整机均<0.5 而共享>=0.5:", int((s & (A["LSC"] >= .5) & (A["MSYM"] < .5) & (A["PHC"] < .5)).sum()), "反向(对称>=0.5 而共享<0.5):", int((s & (A["LSC"] < .5) & (A["MSYM"] >= .5)).sum()))
print("\n== 类分布：10%、25%、50%、75%、90% 分位 与最低")
for k in (2, 3, 4): print(k, {CN[n]: [round(float(x), 3) for x in np.percentile(A[n][K == k], [0, 10, 25, 50, 75, 90, 100])] for n in NETS})

def groups(c):
    legs = sorted({a % 4 for a in c}); per = [sum(a % 4 == l for a in c) for l in range(4)]; nt = [sum(a // 4 == t for a in c) for t in range(4)]
    g = [f"A 涉及腿数={len(legs)}", f"B 失效轮电机数={nt[3]}", f"C 单腿最多失效数={max(per)}"]
    for t in range(4): g.append(f"D {'含' if nt[t] else '不含'}{TYPE[t]}电机")
    g.append("E 只含腿关节电机" if nt[3] == 0 else ("E 只含轮电机" if nt[3] == len(c) else "E 腿关节与轮电机混合"))
    if len(legs) == 2:
        g.append("F 两腿：" + {(0, 2): "同侧", (1, 3): "同侧", (0, 1): "前方两腿", (2, 3): "后方两腿", (0, 3): "对角", (1, 2): "对角"}[tuple(legs)])
    if len(legs) == 1: g.append("F 单腿")
    g.append("G 含某腿全部三个腿关节" if any(all(4 * t + l in c for t in range(3)) for l in range(4)) else "G 无整腿关节失效")
    f = sum(a % 4 < 2 for a in c); g.append("H 前后：" + ("全在前腿" if f == len(c) else "全在后腿" if f == 0 else "前后都有"))
    return g
print("\n== 结构分组（全部列出；分组按几何与电机类型事先规定）")
gr = []
for k in (2, 3, 4):
    G = {}
    for i, c in enumerate(cls):
        if len(c) == k:
            for g in groups(c): G.setdefault(g, []).append(i)
    for g in sorted(G):
        i = G[g]; sd = {n: T[n][:, i].mean(1) for n in NETS}; d = sd["LSC"][:, None] - sd["MSYM"][None]; dp = sd["LSC"][:, None] - sd["PHC"][None]
        a, b, p = (A[n][i].mean() for n in NETS); ma, mb, mp = (MJm[n][i].mean() for n in NETS)
        r = dict(k=k, 分组=g, 类数=len(i), 共享=a, 对称=b, 整机=p, 差_对称=a - b, 相对_对称=a / b - 1 if b else float("nan"), 配对_对称=f"{(d > 0).sum()}/{d.size}", 差_整机=a - p, 配对_整机=f"{(dp > 0).sum()}/{dp.size}",
                 类胜率_对称=f"{int((A['LSC'][i] > A['MSYM'][i]).sum())}/{len(i)}", MuJoCo共享=ma, MuJoCo对称=mb, MuJoCo整机=mp)
        gr.append(r); print(" ".join(f"{x}={v:.3f}" if isinstance(v, float) else f"{x}={v}" for x, v in r.items()))
with open(os.path.join(OUT, "a3_groups.csv"), "w", encoding="utf-8-sig", newline="") as f:
    w = csv.DictWriter(f, gr[0].keys()); w.writeheader(); w.writerows(gr)
print("\n== 领先最多的类（Isaac 差排序；MuJoCo 为同类复核）")
for k in (1, 2, 3, 4):
    s = np.nonzero(K == k)[0]; s = s[np.argsort(-(A["LSC"] - A["MSYM"])[s])][:12 if k > 1 else 8]
    for i in s: print(k, cid(cls[i]), name(cls[i]), "Isaac", [round(A[n][i], 3) for n in NETS], "MuJoCo", [round(MJm[n][i], 3) for n in NETS], "种子", rows[i]["共享种子范围"], rows[i]["对称种子范围"], rows[i]["整机种子范围"])
print("\n== k=3/k=4 共享网络成功率最高的类")
for k in (3, 4):
    s = np.nonzero(K == k)[0]; s = s[np.argsort(-A["LSC"][s])][:20]
    for i in s: print(k, cid(cls[i]), name(cls[i]), "Isaac", [round(A[n][i], 3) for n in NETS], "MuJoCo", [round(MJm[n][i], 3) for n in NETS])
print("\n== 共享落后最多的类")
for k in (1, 2, 3, 4):
    s = np.nonzero(K == k)[0]; s = s[np.argsort((A["LSC"] - A["MSYM"])[s])][:4]
    for i in s: print(k, cid(cls[i]), name(cls[i]), [round(A[n][i], 3) for n in NETS])
