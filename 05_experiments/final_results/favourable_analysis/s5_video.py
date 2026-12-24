"""视频选材：按写明的条件筛失效类，再列出跨种子一致的回合（机器人编号 = 评测块内下标，与录像清单的编号一致）。"""
from fa_lib import *
cls, T = table(10000); _, M = mujoco(); A = {n: T[n].mean(0) for n in NETS}; MJ = {n: np.concatenate([[np.nan], M[n].mean(0)]) for n in NETS}
m = manifest(); D = {n: [load(k) for s, k in sorted(m[(n, 10000)].items())] for n in NETS}
b = D["LSC"][0]; C = {n: sum(d["D"].astype(int) for d in D[n]) for n in NETS}; SV = {n: sum(d["S"].astype(int) for d in D[n]) for n in NETS}
print("== 跨种子一致的回合（同一编号，全部种子结局相同）")
for k in (1, 2, 3, 4):
    i = b["k"] == k; f = (C["LSC"] == 4) & (C["MSYM"] == 0); g = (C["LSC"] == 0) & (C["MSYM"] == 4)
    print(k, "回合数", int(i.sum()), "共享4/4且对称0/4", int((f & i).sum()), "反向", int((g & i).sum()), "| 共享4/4且对称0/4且整机0/3", int((f & (C["PHC"] == 0) & i).sum()), "反向(共享0/4,对称4/4,整机3/3)", int((g & (C["PHC"] == 3) & i).sum()),
          "| 共享4/4", int(((C["LSC"] == 4) & i).sum()), "对称4/4", int(((C["MSYM"] == 4) & i).sum()), "整机3/3", int(((C["PHC"] == 3) & i).sum()))
CRIT = {4: (.40, .15, .10), 3: (.65, .20, .10), 2: (.75, .15, .10)}
rows = []
for k, (lo, lead, mj) in CRIT.items():
    ok = []
    for i, c in enumerate(cls):
        if len(c) != k: continue
        a = A["LSC"][i]; con = max(A["MSYM"][i], A["PHC"][i]); mc = max(MJ["MSYM"][i], MJ["PHC"][i])
        if a >= lo - 1e-9 and a - con >= lead - 1e-9 and MJ["LSC"][i] - mc >= mj - 1e-9 and T["LSC"][:, i].min() > max(T["MSYM"][:, i].max(), T["PHC"][:, i].max()): ok.append(i)
    ok.sort(key=lambda i: -(A["LSC"][i] - max(A["MSYM"][i], A["PHC"][i])))
    print(f"\n== k={k}：共享>={lo}，领先两对照均>={lead}，MuJoCo 领先>={mj}，共享最低种子高于对照最高种子：{len(ok)} 类")
    for i in ok:
        c = cls[i]; r = b["code"] == sum(1 << a for a in c); sp = np.hypot(b["vx"], b["vy"])
        q = np.nonzero(r & (sp >= .5))[0]; U = q[(C["LSC"][q] == 4) & (C["MSYM"][q] == 0) & (C["PHC"][q] == 0)]; V = q[(C["LSC"][q] == 0) & (C["MSYM"][q] == 4)]
        print(cid(c), name(c), "| Isaac", [round(float(A[n][i]), 3) for n in NETS], "MuJoCo", [round(float(MJ[n][i]), 3) for n in NETS], "| 各种子", [np.round(T[n][:, i], 2).tolist() for n in NETS], "| 指令模>=0.5 的回合", len(q), "共享4/4对照全0:", len(U), "对称4/4共享0/4:", len(V), "块", sorted({BL[x] for x in b["blk"][r]}))
        for x in U:
            sr = {n: np.mean([d["al"][x] for d in D[n]]) for n in NETS}
            print("     编号", BL[b["blk"][x]], int(b["idx"][x]), f"指令({b['vx'][x]:+.2f},{b['vy'][x]:+.2f}) 模{sp[x]:.2f} 沿指令平均速度 共享{sr['LSC']:.2f} 对称{sr['MSYM']:.2f} 整机{sr['PHC']:.2f} 直立种子数 {SV['LSC'][x]}/4 {SV['MSYM'][x]}/4 {SV['PHC'][x]}/3")
            rows.append(dict(k=k, 类=cid(c), 电机=name(c), 评测块=BL[b["blk"][x]], 机器人编号=int(b["idx"][x]), vx=round(float(b["vx"][x]), 3), vy=round(float(b["vy"][x]), 3), 指令模=round(float(sp[x]), 3), 共享平均速度=round(float(sr["LSC"]), 3), 对称平均速度=round(float(sr["MSYM"]), 3), 整机平均速度=round(float(sr["PHC"]), 3), 共享直立="%d/4" % SV["LSC"][x], 对称直立="%d/4" % SV["MSYM"][x], 整机直立="%d/3" % SV["PHC"][x]))
with open(os.path.join(OUT, "video_episodes.csv"), "w", encoding="utf-8-sig", newline="") as f:
    w = csv.DictWriter(f, rows[0].keys()); w.writeheader(); w.writerows(rows)
