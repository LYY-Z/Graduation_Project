"""MuJoCo 行程复核（38900 回合，块顺序按 json classes）；误报条件由 T12 重算；含髋分组 MuJoCo；测试/留出第 23499 次对整机；补充计数。"""
from fa_lib_path import *
E = 1e-9
def pairs(a, b): d = np.asarray(a)[:, None] - np.asarray(b)[None]; return f"{int((d > E).sum())}/{d.size}"
j = json.load(open(os.path.join(MJ, "lsc_s1_dev.json"), encoding="utf-8")); print([(k, v if not isinstance(v, (list, dict)) else type(v).__name__) for k, v in j.items()][:25]); print(j["classes"][:2])
o = {}
for n, seeds in (("LSC", (1, 2, 3, 4)), ("MSYM", (1, 2, 3, 4)), ("PHC", (1, 2, 4))):
    r = []
    for s in seeds:
        J = json.load(open(os.path.join(MJ, f"{n.lower()}_s{s}_dev.json"), encoding="utf-8")); z = np.load(os.path.join(MJ, f"{n.lower()}_s{s}_dev.npz"))
        i = 0; c = {}
        for q in J["classes"]:
            a = slice(i, i + q["n"]); i += q["n"]; ok = z["success"][a].mean(); assert abs(ok - q["success"]) < 1e-6, (q, ok)
            al = z["along"][a]; cm = z["cmd"][a]; sv = z["alive_end"][a] > .5; sv &= z["upright_nocontact"][a] > .5; c.setdefault(len(q["dead"]), []).append((np.where(sv, al, 0).mean(), al.mean(), cm.mean()))
        assert i == len(z["success"]); r.append([[np.mean([t[j_] for t in c[k]]) for j_ in range(3)] for k in (1, 2, 3, 4)])
    o[n] = np.array(r)
for i, k in enumerate((1, 2, 3, 4)): print("MuJoCo k", k, "行程 m(未存活计0)", {CN[n]: round(o[n][:, i, 0].mean() * 13.98, 2) for n in NETS}, pairs(o["LSC"][:, i, 0], o["MSYM"][:, i, 0]), pairs(o["LSC"][:, i, 0], o["PHC"][:, i, 0]), "指令(m/s)", round(o["LSC"][:, i, 2].mean(), 3))
T = {}
for r in csv.DictReader(open(os.path.join(RO, "T12_b4_values.csv"), encoding="utf-8-sig")):
    T.setdefault((r["条件"], r["网络"]), []).append([float(r[k]) for k in ("none", "k1", "k2", "k3")])
for c in dict.fromkeys(k[0] for k in T):
    a, b, p = (np.array(T[c, n]) for n in ("四腿共用", "普通加对称", "普通网络"))
    print(c, "无失效/k1/k2/k3 共享", a.mean(0).round(4), "对称", b.mean(0).round(4), "整机", p.mean(0).round(4), "配对对称", [pairs(a[:, i], b[:, i]) for i in range(4)], "整机", [pairs(a[:, i], p[:, i]) for i in range(4)])
for f, lab in (("T14_b7_test_values.csv", "测试"), ("T14c_b7_heldout_values.csv", "留出")):
    R = [r for r in csv.DictReader(open(os.path.join(RO, f), encoding="utf-8-sig"))]
    for rp in ("10000", "23499"):
        for ind in ("D0.5", "S"):
            for k in ("k2", "k3", "k4"):
                v = {n: [float(r[k]) for r in R if r["网络"] == n and r["读点"] == rp and r["指标"] == ind and r[k]] for n in ("四腿共用", "普通加对称", "普通网络")}
                if v["四腿共用"]: print(lab, rp, ind, k, {n: round(np.mean(x), 4) for n, x in v.items()}, pairs(v["四腿共用"], v["普通加对称"]), pairs(v["四腿共用"], v["普通网络"]))
cls, D = table(10000); c2, M = mujoco()
for lab, f in (("k2 含髋", lambda c: len(c) == 2 and min(c) < 4), ("k2 不含髋", lambda c: len(c) == 2 and min(c) >= 4), ("k3 含髋", lambda c: len(c) == 3 and min(c) < 4), ("k3 不含髋", lambda c: len(c) == 3 and min(c) >= 4), ("k1-2 含髋", lambda c: 0 < len(c) <= 2 and min(c) < 4)):
    for sim, cc, X in (("Isaac", cls, D), ("MuJoCo", c2, M)):
        z = np.array([f(c) for c in cc]); a, b, p = (X[n][:, z].mean(1) for n in NETS); print(lab, sim, z.sum(), "%.4f %.4f %.4f" % (a.mean(), b.mean(), p.mean()), pairs(a, b), pairs(a, p), "类胜", int((X["LSC"][:, z].mean(0) > X["MSYM"][:, z].mean(0) + E).sum()))
