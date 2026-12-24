"""候选类在指令模>=0.5 m/s 的回合中，共享成功且两种对照均失败的占比，与相反情形的占比（全部 4x4x3 种子组合平均）。"""
from fa_lib import *
m = manifest(); b = load(m[("LSC", 10000)][1]); sp = np.hypot(b["vx"], b["vy"])
for c in ((4, 12, 14, 15), (2, 4, 14, 15), (0, 7, 12, 15), (6, 12, 13, 15), (4, 5, 12, 15), (2, 6, 15), (2, 7, 14), (2, 7, 13), (8, 12, 15), (2, 15), (2, 9), (2, 6), (0, 8, 10)):
    q = (b["code"] == sum(1 << a for a in c)) & (sp >= .5); a = n = r = 0
    for x in m[("LSC", 10000)].values():
        for y in m[("MSYM", 10000)].values():
            for z in m[("PHC", 10000)].values():
                X, Y, Z = (load(t)["D"][q] for t in (x, y, z)); a += (X & ~Y & ~Z).sum(); r += (~X & (Y | Z)).sum(); n += X.size
    print(cid(c), name(c), f"回合 {int(q.sum())} 仅共享成功 {a / n:.3f} 共享失败而至少一种对照成功 {r / n:.3f}")
