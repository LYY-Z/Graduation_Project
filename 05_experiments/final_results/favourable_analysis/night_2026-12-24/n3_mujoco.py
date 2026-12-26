"""MuJoCo：无失效、逐类、最差类、两仿真器一致的类。"""
from fa_lib_path import *
E = 1e-9
def pairs(a, b): d = np.asarray(a)[:, None] - np.asarray(b)[None]; return f"{int((d > E).sum())}/{d.size}"
c1, I = table(10000); c2, M = mujoco(); I = {n: I[n][:, [i for i, c in enumerate(c1) if c]] for n in NETS}; c1 = [c for c in c1 if c]
ix = [i for i, c in enumerate(c2) if c]; M = {n: M[n][:, ix] for n in NETS}; c2 = [c2[i] for i in ix]; assert c1 == c2; K = np.array([len(c) for c in c1])
for n in ("lsc", "msym", "phc"):
    for f in sorted(os.listdir(MJ)):
        if f.startswith(n) and f.endswith("healthy.json"):
            r = json.load(open(os.path.join(MJ, f), encoding="utf-8")); print(f, [(c["dead"], c["success"], c.get("n")) for c in r["classes"]][:2] if "classes" in r else list(r)[:8])
for k in (1, 2, 3, 4):
    q = K == k; dI = I["LSC"][:, q].mean(0) - I["MSYM"][:, q].mean(0); dM = M["LSC"][:, q].mean(0) - M["MSYM"][:, q].mean(0)
    print(k, "类数", q.sum(), "两仿真器都是共享高", int(((dI > E) & (dM > E)).sum()), "都是对称高", int(((dI < -E) & (dM < -E)).sum()), "MuJoCo 高", int((dM > E).sum()), "对整机都高", int(((I["LSC"][:, q].mean(0) > I["PHC"][:, q].mean(0) + E) & (M["LSC"][:, q].mean(0) > M["PHC"][:, q].mean(0) + E)).sum()),
          "MuJoCo 最低类", {CN[n]: round(M[n][:, q].mean(0).min(), 4) for n in NETS}, "各种子最低类配对", pairs(M["LSC"][:, q].min(1), M["MSYM"][:, q].min(1)),
          ">=0.3/0.5 类数", {CN[n]: (int((M[n][:, q].mean(0) >= .3 - E).sum()), int((M[n][:, q].mean(0) >= .5 - E).sum())) for n in NETS}, "平均", {CN[n]: round(M[n][:, q].mean(), 4) for n in NETS})
q = K == 1
for i in np.where(q)[0]: print(name(c1[i]), {CN[n]: round(M[n][:, i].mean(), 4) for n in NETS})
