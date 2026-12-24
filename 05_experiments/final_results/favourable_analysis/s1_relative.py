"""角度 1、4、5、8、9：相对提升、失败率下降、保持率、训练效率、种子一致性、MuJoCo / 测试集 / 留出集。"""
from fa_lib import *
rd = lambda f: list(csv.DictReader(open(os.path.join(RO, f), encoding="utf-8-sig")))
KN = {"none": 0, "k1": 1, "k2": 2, "k3": 3, "k4": 4}
def seeds_from(rows, want, netmap={"四腿共用": "LSC", "普通加对称": "MSYM", "普通网络": "PHC"}):
    o = {}
    for r in rows:
        if want(r) and r["种子"].isdigit():
            for kn, k in KN.items():
                if r.get(kn): o.setdefault((netmap[r["网络"]], k), {})[int(r["种子"])] = float(r[kn])
    return o
SETS = {}
def dev(rp):
    cls, T = table(rp); K = np.array([len(c) for c in cls]); m = manifest()
    return {(n, k): dict(zip(sorted(m[(n, rp)]), T[n][:, K == k].mean(1))) for n in NETS for k in range(5)}
SETS["开发集@10000"] = dev(10000)
SETS["测试集@10000"] = seeds_from(rd("T14_b7_test_values.csv"), lambda r: r["读点"] == "10000" and r["指标"] == "D0.5")
SETS["留出集@10000"] = seeds_from(rd("T14c_b7_heldout_values.csv"), lambda r: r["读点"] == "10000" and r["指标"] == "D0.5")
c, M = mujoco(); K = np.array([len(x) for x in c])
SETS["MuJoCo@10000"] = {(n, k): dict(enumerate(M[n][:, K == k].mean(1))) for n in NETS for k in (1, 2, 3, 4)}
rows = []
print("== 相对提升 / 失败率下降（均值之比；配对=种子交叉配对差为正的个数）")
for sname, V in SETS.items():
    for k in range(1, 5):
        if ("LSC", k) not in V: continue
        a = np.array(list(V[("LSC", k)].values()))
        for ctl in ("MSYM", "PHC"):
            b = np.array(list(V[(ctl, k)].values())); d = a[:, None] - b[None]
            r = dict(集合=sname, k=k, 对照=CN[ctl], 共享=a.mean(), 对照值=b.mean(), 差=a.mean() - b.mean(), 相对提升=a.mean() / b.mean() - 1,
                     失败率下降=1 - (1 - a.mean()) / (1 - b.mean()), 正配对=f"{(d > 0).sum()}/{d.size}", 最小配对差=d.min(), 最大配对差=d.max(),
                     共享最低=a.min(), 对照最高=b.max())
            rows.append(r); print(" ".join(f"{x}={v:.4f}" if isinstance(v, float) else f"{x}={v}" for x, v in r.items()))
def dump(name, rows):
    with open(os.path.join(OUT, name), "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, rows[0].keys()); w.writeheader(); w.writerows(rows)
dump("a1_relative.csv", rows)
print("\n== 保持率 D_k / D_0（同网络均值之比）")
V = SETS["开发集@10000"]
for n in NETS: print(CN[n], [round(np.mean(list(V[(n, k)].values())) / np.mean(list(V[(n, 0)].values())), 3) for k in range(1, 5)])
print("\n== 各读点（全部有效种子）")
RP = (5000, 10000, 14500, 19000, 23499); L = {rp: dev(rp) for rp in RP}; tr = []
for k in range(5):
    for n in NETS:
        r = dict(k=k, 网络=CN[n], **{f"@{rp}": np.mean(list(L[rp][(n, k)].values())) for rp in RP}); tr.append(r)
        print(k, CN[n], [round(r[f"@{rp}"], 4) for rp in RP], "min", [round(min(L[rp][(n, k)].values()), 4) for rp in RP], "max", [round(max(L[rp][(n, k)].values()), 4) for rp in RP])
dump("a4_readpoints.csv", tr)
common = {"LSC": (2, 3, 4), "MSYM": (1, 3, 4), "PHC": (1, 4)}
def curve(n, k, com): return [np.mean([v for s, v in L[rp][(n, k)].items() if not com or s in common[n]]) for rp in RP]
def reach(y, t):
    if y[0] >= t: return "<=5000"
    for i in range(1, 5):
        if y[i] >= t: return RP[i - 1] + (t - y[i - 1]) / (y[i] - y[i - 1]) * (RP[i] - RP[i - 1])
    return None
print("\n== 达到共享网络第 5000/10000 次迭代水平所需迭代（线性插值；com=各网络五个读点都有数据的同批种子）")
for com in (False, True):
    for k in range(1, 5):
        for t0, i in ((5000, 0), (10000, 1)):
            t = curve("LSC", k, com)[i]
            for ctl in ("MSYM", "PHC"):
                x = reach(curve(ctl, k, com), t)
                print(f"同批种子={com} k={k} 共享@{t0}={t:.4f} {CN[ctl]}:", f"{x:.0f} ({x / t0:.2f}x)" if isinstance(x, float) else ("23499 次仍未达到，末值 %.4f" % curve(ctl, k, com)[-1] if x is None else x))
print("\n== 对称 5000 次的水平与共享对比：共享@5000 对 对称@10000 / @14500，整机@23499")
for k in range(1, 5):
    a = L[5000][("LSC", k)].values()
    for ctl, rp in (("MSYM", 10000), ("MSYM", 14500), ("MSYM", 19000), ("PHC", 10000), ("PHC", 19000), ("PHC", 23499)):
        b = L[rp][(ctl, k)].values(); d = np.subtract.outer(list(a), list(b))
        print(k, f"共享@5000 - {CN[ctl]}@{rp}: {np.mean(list(a)) - np.mean(list(b)):+.4f} 正配对 {(d > 0).sum()}/{d.size} 共享最低 {min(a):.4f} 对照最高 {max(b):.4f}")
print("\n== 种子一致性：共享最低 > 对照最高？ 标准差")
for rp in RP:
    for k in range(1, 5):
        a, b, p = (list(L[rp][(n, k)].values()) for n in NETS)
        print(rp, k, "对对称", min(a) > max(b), "对整机", min(a) > max(p), "sd", [round(np.std(x, ddof=1), 4) for x in (a, b, p)])
