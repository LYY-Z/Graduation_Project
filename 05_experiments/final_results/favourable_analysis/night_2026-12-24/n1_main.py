"""夜间补充统计（只读原始评测文件）。口径同 ../fa_lib.py。所有分组与口径均为看过总体结果后选定（事后/探索性），除非注明。
逐类比较一律用整数成功回合数换算后的均值，比较容差 1e-9。"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from fa_lib import *
E = 1e-9
def pairs(a, b): d = np.asarray(a)[:, None] - np.asarray(b)[None]; return f"{int((d > E).sum())}/{d.size}"
def full(rp):
    cls, D = table(rp); _, S = table(rp, "S"); return cls, D, S
cls, D, S = full(10000); K = np.array([len(c) for c in cls]); m = manifest()
print("== A 无失效（4000 回合/模型）")
for n in NETS:
    for s, key in sorted(m[(n, 10000)].items()):
        d = load(key); q = d["k"] == 0; mv = q & (d["cm"] >= .2)
        r = d["al"][mv] / d["cm"][mv]
        print(CN[n], s, f"D={d['D'][q].mean():.4f} S={d['S'][q].mean():.4f} 速度比中位={np.median(r):.3f}", "成功/总", int(d['D'][q].sum()), int(q.sum()),
              " ".join(f"{t}:{d['D'][q & w].mean():.4f}(n={int((q&w).sum())})" for t, w in (("指令<0.5", np.hypot(d['vx'], d['vy']) < .5), ("0.5-0.8", (np.hypot(d['vx'], d['vy']) >= .5) & (np.hypot(d['vx'], d['vy']) < .8)), (">=0.8", np.hypot(d['vx'], d['vy']) >= .8))))
print("== B 失效 1 个：逐类")
for i in np.where(K == 1)[0]:
    x, y, p = (D[n][:, i] for n in NETS); sx, sy, sp = (S[n][:, i] for n in NETS)
    print(name(cls[i]), f"D 共享={x.mean():.4f} 对称={y.mean():.4f} 整机={p.mean():.4f} 差={x.mean()-y.mean():+.4f} 配对={pairs(x,y)} 对整机={pairs(x,p)} | S {sx.mean():.4f} {sy.mean():.4f} {sp.mean():.4f}", np.round(x, 3), np.round(y, 3))
i1 = K == 1
for n in NETS: print(CN[n], "8 类中最低（种子均值）=%.4f；各种子各自最低类=%s；8 类极差=%.4f" % (D[n][:, i1].mean(0).min(), np.round(D[n][:, i1].min(1), 4), np.ptp(D[n][:, i1].mean(0))))
print("各种子最低类 共享对对称", pairs(D["LSC"][:, i1].min(1), D["MSYM"][:, i1].min(1)), "对整机", pairs(D["LSC"][:, i1].min(1), D["PHC"][:, i1].min(1)))
print("== C 各 k：最差若干类的平均（每种网络各取自己种子均值最低的 10%/25% 类；以及取对称网络最低的 25% 类）")
for k in (1, 2, 3, 4):
    q = np.where(K == k)[0]
    for f in (.1, .25):
        c = max(1, round(len(q) * f)); v = {n: np.sort(D[n][:, q].mean(0))[:c].mean() for n in NETS}
        pr = {n: np.sort(D[n][:, q], 1)[:, :c].mean(1) for n in NETS}
        print(k, f"最低{f:.0%} ({c}类)", {CN[n]: round(v[n], 4) for n in NETS}, "按各种子自己排序的配对", pairs(pr["LSC"], pr["MSYM"]), pairs(pr["LSC"], pr["PHC"]))
print("== D 各类上 4 个共享种子全部高于 4 个对称种子的类数（完全分开），及相反情形；对整机同")
for k in (1, 2, 3, 4, 0):
    q = K == k if k else K > 0
    a, b, p = (D[n][:, q] for n in NETS)
    print(k or "合计", int(q.sum()), "共享全高", int((a.min(0) > b.max(0) + E).sum()), "对称全高", int((b.min(0) > a.max(0) + E).sum()), "| 对整机 共享全高", int((a.min(0) > p.max(0) + E).sum()), "整机全高", int((p.min(0) > a.max(0) + E).sum()))
print("== E 存活率：类均值再平均，及分组")
W = np.array([sum(a >= 12 for a in c) for c in cls]); NL = np.array([len({a % 4 for a in c}) for c in cls]); H = np.array([sum(a < 4 for a in c) for c in cls])
FR = np.array([sum(a % 4 < 2 for a in c) for c in cls])
def line(lab, q, T):
    a, b, p = (T[n][:, q].mean(1) for n in NETS)
    print(lab, int(q.sum()), "共享=%.4f 对称=%.4f 整机=%.4f" % (a.mean(), b.mean(), p.mean()), f"差对称={a.mean()-b.mean():+.4f} {pairs(a,b)} 差整机={a.mean()-p.mean():+.4f} {pairs(a,p)}")
for k in (0, 1, 2, 3, 4): line(f"S k={k}", K == k, S)
for k in (3, 4):
    for lab, g in (("轮0", W == 0), ("轮1", W == 1), ("轮>=2", W >= 2), ("腿数<=2", NL <= 2), ("腿数>=3", NL >= 3), ("含髋", H > 0), ("不含髋", H == 0), ("前腿为主", FR > k / 2), ("后腿为主", FR < k / 2), ("前后各半", FR == k / 2)):
        q = (K == k) & g
        if q.any(): line(f"S k={k} {lab}", q, S); line(f"D k={k} {lab}", q, D)
print("== F 速度条件换口径（类等权；0.3/0.5/0.7）与失效后行进距离（m，13.98 s 窗；含未存活回合，未存活回合只计终止前）")
for k in (0, 1, 2, 3, 4):
    out = {}
    for n in NETS:
        rows = []
        for s, key in sorted(m[(n, 10000)].items()):
            d = load(key); q = d["k"] == k; r = []
            for v in (.3, .5, .7):
                ok = d["S"] & ((d["cm"] < .2) | (d["al"] >= v * d["cm"])); r.append(ok[q].astype(float))
            r += [d["al"][q] * 13.98, d["cm"][q] * 13.98]
            u, inv = np.unique(d["code"][q], return_inverse=True); c = np.bincount(inv)
            rows.append([(np.bincount(inv, weights=x) / c).mean() for x in r])
        out[n] = np.array(rows)
    print(k, {CN[n]: np.round(out[n].mean(0), 4).tolist() for n in NETS}, "配对(0.3,0.5,0.7,距离) 对称", [pairs(out["LSC"][:, j], out["MSYM"][:, j]) for j in range(4)], "整机", [pairs(out["LSC"][:, j], out["PHC"][:, j]) for j in range(4)])
print("== G 未存活判定时刻：失效(第250步)后存活到 +1s/+3s/+5s 的比例（类等权；tevalfall<0 为整回合未触地）")
for k in (2, 3, 4):
    for dt in (50, 150, 250):
        o = {}
        for n in NETS:
            rr = []
            for s, key in sorted(m[(n, 10000)].items()):
                i = [np.load(next(p for p in (os.path.join(x, f"G1W_{key}_{b}.npz") for x in DIRS) if os.path.exists(p)))["dep_tb_tevalfall"] for b in BL]
                d = load(key); t = np.concatenate(i); q = d["k"] == k; ok = ((t < 0) | (t >= 250 + dt))[q].astype(float)
                u, inv = np.unique(d["code"][q], return_inverse=True); rr.append((np.bincount(inv, weights=ok) / np.bincount(inv)).mean())
            o[n] = np.array(rr)
        print(k, f"+{dt*.02:.0f}s", {CN[n]: round(o[n].mean(), 4) for n in NETS}, pairs(o["LSC"], o["MSYM"]), pairs(o["LSC"], o["PHC"]))
