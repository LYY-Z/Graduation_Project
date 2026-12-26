"""训练进度：共享第 10000 次 对 对称/整机第 23499 次；各读点最好值；曲线下平均。口径事后选定。"""
from n1_main import *
print("\n\n######## n2")
RP = (5000, 10000, 14500, 19000, 23499); V = {}
for rp in RP:
    c, T = table(rp); k_ = np.array([len(x) for x in c])
    for n in NETS: V[n, rp] = {k: dict(zip(sorted(m[(n, rp)]), T[n][:, k_ == k].mean(1))) for k in (0, 1, 2, 3, 4)}
for a, b, nb in ((10000, 23499, "MSYM"), (10000, 19000, "MSYM"), (5000, 14500, "MSYM"), (5000, 10000, "MSYM"), (5000, 23499, "PHC"), (10000, 23499, "PHC"), (23499, 23499, "PHC"), (23499, 23499, "MSYM"), (19000, 19000, "MSYM")):
    print(f"共享@{a} 对 {CN[nb]}@{b}")
    for k in (0, 1, 2, 3, 4):
        x, y = V["LSC", a][k], V[nb, b][k]; X, Y = np.array(list(x.values())), np.array(list(y.values()))
        z = np.array([x[s] for s in x if s in (2, 3, 4)])
        print("  k", k, f"{X.mean():.4f} vs {Y.mean():.4f} 差 {X.mean()-Y.mean():+.4f} 配对 {pairs(X,Y)}；共享只用种子2,3,4：{z.mean():.4f} 差 {z.mean()-Y.mean():+.4f} {pairs(z,Y)}")
print("读点平均（5 读点均有数据的同批种子：共享2,3,4 对称1,3,4 整机1,4；读点间按迭代数梯形加权）")
SB = dict(LSC=(2, 3, 4), MSYM=(1, 3, 4), PHC=(1, 4))
for k in (1, 2, 3, 4):
    o = {}
    for n in NETS: o[n] = np.array([np.trapezoid([V[n, r][k][s] for r in RP], RP) / (RP[-1] - RP[0]) if hasattr(np, "trapezoid") else np.trapz([V[n, r][k][s] for r in RP], RP) / (RP[-1] - RP[0]) for s in SB[n]])
    print(k, {CN[n]: (round(o[n].mean(), 4), np.round(o[n], 4).tolist()) for n in NETS}, pairs(o["LSC"], o["MSYM"]), pairs(o["LSC"], o["PHC"]))
print("逐种子最好读点（各种子在有数据的读点中取最高）")
for k in (2, 3, 4):
    print(k, {CN[n]: {s: max((V[n, r][k][s], r) for r in RP if s in V[n, r][k]) for s in m[(n, 10000)]} for n in NETS})
