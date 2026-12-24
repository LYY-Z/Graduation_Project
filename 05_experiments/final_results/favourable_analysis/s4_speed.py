"""角度 6、10：速度跟随、指令速度与方向分层、存活回合达标率、逐回合配对结局。第 10000 次迭代，全部有效种子。"""
from fa_lib import *
m = manifest(); D = {n: {s: load(k) for s, k in sorted(m[(n, 10000)].items())} for n in NETS}
base = D["LSC"][1]; sp = np.hypot(base["vx"], base["vy"]); k = base["k"]
ax, ay = np.abs(base["vx"]), np.abs(base["vy"])
direc = np.where(sp < 0.2, "零速附近", np.where(ax >= ay, np.where(base["vx"] >= 0, "前进", "后退"), "侧向"))
STR = {"指令<0.2（只看存活）": sp < .2, "0.2-0.5 m/s": (sp >= .2) & (sp < .5), "0.5-0.8 m/s": (sp >= .5) & (sp < .8), ">=0.8 m/s": sp >= .8, "前进": direc == "前进", "后退": direc == "后退", "侧向": direc == "侧向"}
print("最大指令", sp.max())
rows = []
print("== 指令分层（回合级均值；层按初始指令，与 T13d 同法，扩展到全部种子）")
for kk in (1, 2, 3, 4):
    for g, s in STR.items():
        i = s & (k == kk); v = {n: np.array([d["D"][i].mean() for d in D[n].values()]) for n in NETS}
        d = v["LSC"][:, None] - v["MSYM"][None]; p = v["LSC"][:, None] - v["PHC"][None]
        r = dict(k=kk, 层=g, 回合数=int(i.sum()), 共享=v["LSC"].mean(), 对称=v["MSYM"].mean(), 整机=v["PHC"].mean(), 差_对称=d.mean(), 相对_对称=v["LSC"].mean() / v["MSYM"].mean() - 1, 配对_对称=f"{(d > 0).sum()}/{d.size}", 差_整机=p.mean(), 相对_整机=v["LSC"].mean() / v["PHC"].mean() - 1, 配对_整机=f"{(p > 0).sum()}/{p.size}")
        rows.append(r); print(" ".join(f"{x}={v:.3f}" if isinstance(v, float) else f"{x}={v}" for x, v in r.items()))
with open(os.path.join(OUT, "a6_cmd_strata.csv"), "w", encoding="utf-8-sig", newline="") as f:
    w = csv.DictWriter(f, rows[0].keys()); w.writeheader(); w.writerows(rows)
print("\n== 速度跟随（存活且平均指令>=0.2 的回合：实际/指令速度比；跨种子取平均）；存活回合速度达标率 D/S；达到 0.7 / 0.9 倍指令的全体回合占比")
for kk in (0, 1, 2, 3, 4):
    for n in NETS:
        o = []
        for d in D[n].values():
            i = d["k"] == kk; g = i & d["S"] & (d["cm"] >= .2); r = d["al"][g] / d["cm"][g]
            a = i & (d["cm"] >= .2); ra = np.where(d["S"][a], d["al"][a] / d["cm"][a], 0)
            o.append([np.median(r), np.clip(r, 0, 1).mean(), np.percentile(r, 25), (d["S"] & i & ((d["cm"] < .2) | (d["al"] >= .5 * d["cm"]))).sum() / (d["S"] & i).sum(), (ra >= .7).mean(), (ra >= .9).mean()])
        o = np.array(o); print(kk, CN[n], "中位 %.3f 截断均值 %.3f 下四分位 %.3f 达标率 %.3f >=0.7 %.3f >=0.9 %.3f" % tuple(o.mean(0)), "中位各种子", np.round(o[:, 0], 3))
print("\n== 逐回合配对（同一编号=同一失效、指令、初始状态）：全部种子交叉组合合计")
for kk in (1, 2, 3, 4):
    for ctl in ("MSYM", "PHC"):
        i = k == kk; a = b = c = 0
        for x in D["LSC"].values():
            for y in D[ctl].values():
                X, Y = x["D"][i], y["D"][i]; a += (X & ~Y).sum(); b += (~X & Y).sum(); c += X.size
        print(kk, CN[ctl], f"仅共享成功 {a / c:.4f} 仅对照成功 {b / c:.4f} 比值 {a / b:.2f} 总数 {c}")
print("\n== T13c 固定指令网格：按指令格（2 种子，回合级）")
G = {}
nm = {"四腿共用": "LSC", "普通加对称": "MSYM", "普通网络": "PHC"}
for r in csv.DictReader(open(os.path.join(RO, "T13c_b5_cmdgrid.csv"), encoding="utf-8-sig")):
    if r["D(0.5)"] != "只看存活": G.setdefault((r["k"], float(r["vx"]), float(r["vy"])), {}).setdefault(nm[r["网络"]], []).append(float(r["D(0.5)"]))
for kk in ("k2", "k3", "k4"):
    c = {g[1:]: v for g, v in G.items() if g[0] == kk}; dif = {g: np.mean(v["LSC"]) - np.mean(v["MSYM"]) for g, v in c.items()}; dp = {g: np.mean(v["LSC"]) - np.mean(v["PHC"]) for g, v in c.items()}
    print(kk, "共享>对称 的格", sum(x > 0 for x in dif.values()), "/", len(dif), "共享>整机", sum(x > 0 for x in dp.values()), "/", len(dp))
    for g in sorted(dif, key=lambda g: -dif[g]): print("   ", g, {n: round(np.mean(c[g][n]), 3) for n in NETS}, f"{dif[g]:+.3f}", f"{dp[g]:+.3f}")
