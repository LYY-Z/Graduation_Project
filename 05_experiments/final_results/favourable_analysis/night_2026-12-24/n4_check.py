"""行进距离口径核对（含/不含未存活回合）、单失效髋电机在各读点、距离在各读点、MuJoCo 距离、完全分开类数的偶然水平、逐类持平容差。"""
import io, contextlib
with contextlib.redirect_stdout(io.StringIO()): from n1_main import *
RAW = {}
def raw(key, f):
    return np.concatenate([np.load(next(p for p in (os.path.join(x, f"G1W_{key}_{b}.npz") for x in DIRS) if os.path.exists(p)))[f] for b in BL])
def dist(rp, k, mode, sel=None):
    o = {}
    for n in NETS:
        r = []
        for s, key in sorted(m[(n, rp)].items()):
            d = load(key); q = d["k"] == k; x = d["al"][q] * 13.98
            if mode == "surv0": x = np.where(d["S"][q], x, 0)
            u, inv = np.unique(d["code"][q], return_inverse=True); c = np.bincount(inv); z = np.bincount(inv, weights=x) / c
            if sel is not None: z = z[[sel(decode(int(v))) for v in u]]
            r.append(z.mean())
        o[n] = np.array(r)
    return o
key = m[("LSC", 10000)][1]; d = load(key); nn = raw(key, "dep_p0_w0_n"); print("窗内有效步数 n：存活回合", np.unique(nn[d["S"]])[:5], "未存活回合分位", np.percentile(nn[~d["S"]], [0, 10, 25, 50, 75, 100]), "窗", [np.load(next(p for p in (os.path.join(x, f"G1W_{key}_main0.npz") for x in DIRS) if os.path.exists(p)))["p0_w0_ab"].tolist()])
k4 = m[("LSC", 10000)][4]; q = np.load(next(p for p in (os.path.join(x, f"G1W_{k4}_main1.npz") for x in DIRS) if os.path.exists(p))); L = float(q["p0_w0_ab"][1] - q["p0_w0_ab"][0]); print("核对主视频回合 main1#2374（应为 0.87 / 1.02）", q["dep_p0_w0_along"][2374] / L, q["dep_p0_w0_cmd"][2374] / L, "失效", np.where(q["fmask"][2374])[0], "L", L)
for mode in ("all", "surv0"):
    for rp in (5000, 10000, 14500, 19000, 23499):
        for k in (0, 1, 2, 3, 4):
            o = dist(rp, k, mode); a, b, p = (o[n] for n in NETS)
            print("距离", mode, rp, "k", k, {CN[n]: round(o[n].mean(), 2) for n in NETS}, f"对称比 {a.mean()/b.mean():.2f} 整机比 {a.mean()/p.mean():.2f}", pairs(a, b), pairs(a, p), "各种子", np.round(a, 2), np.round(b, 2))
print("单失效 髋两类（左前髋+左后髋等权）/其余 6 类，各读点")
for rp in (5000, 10000, 14500, 19000, 23499):
    c, T = table(rp); h = np.array([len(x) == 1 and x[0] < 4 for x in c]); r = np.array([len(x) == 1 and x[0] >= 4 for x in c])
    for lab, z in (("髋", h), ("非髋", r)):
        a, b, p = (T[n][:, z].mean(1) for n in NETS); print(rp, lab, "%.4f %.4f %.4f" % (a.mean(), b.mean(), p.mean()), f"{a.mean()-b.mean():+.4f}", pairs(a, b), pairs(a, p), "最低类", {CN[n]: round(T[n][:, h | r].mean(0).min(), 3) for n in NETS})
c, M = mujoco(); h = np.array([len(x) == 1 and x[0] < 4 for x in c]); r = np.array([len(x) == 1 and x[0] >= 4 for x in c])
for lab, z in (("髋", h), ("非髋", r)):
    a, b, p = (M[n][:, z].mean(1) for n in NETS); print("MuJoCo", lab, "%.4f %.4f %.4f" % (a.mean(), b.mean(), p.mean()), pairs(a, b), pairs(a, p))
print("MuJoCo 完全分开的类数", {k: (int((M["LSC"][:, z].min(0) > M["MSYM"][:, z].max(0) + E).sum()), int((M["MSYM"][:, z].min(0) > M["LSC"][:, z].max(0) + E).sum()), int((M["LSC"][:, z].min(0) > M["PHC"][:, z].max(0) + E).sum()), int((M["PHC"][:, z].min(0) > M["LSC"][:, z].max(0) + E).sum())) for k in (1, 2, 3, 4) for z in [np.array([len(x) == k for x in c])]})
print("若两种网络无差别，4 对 4 完全分开单向概率 1/70，357 类期望", 357 / 70, "；4 对 3 为 1/35，期望", 357 / 35)
z = np.load(os.path.join(MJ, "lsc_s1_dev.npz")); print("MuJoCo npz", {f: z[f].shape for f in z.files})
for rp in (5000, 14500, 19000, 23499):
    c, T = table(rp); q = np.array([len(x) > 0 for x in c]); a, b, p = (T[n][:, q] for n in NETS)
    print(rp, "完全分开 共享/对称", int((a.min(0) > b.max(0) + E).sum()), int((b.min(0) > a.max(0) + E).sum()), "共享/整机", int((a.min(0) > p.max(0) + E).sum()), int((p.min(0) > a.max(0) + E).sum()), "均值高于整机类数", int((a.mean(0) > p.mean(0) + E).sum()), "高于对称", int((a.mean(0) > b.mean(0) + E).sum()))
