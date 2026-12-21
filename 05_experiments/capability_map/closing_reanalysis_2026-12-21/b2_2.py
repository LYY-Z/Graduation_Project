"""B2-2：k=4 失败方式。类别：摔倒 / 存活但速度不达标 / 成功；按失效电机构成分组；最难与最容易的类。"""
import sys, json; sys.path.insert(0, ".")
from lib import *
MODELS = [("LSC", 1, 10000), ("LSC", 2, 10000), ("MSYM", 1, 10000), ("MSYM", 2, 10000), ("PHC", 1, 9999), ("PHC", 2, 9999)]
LINKS = ["base", "FL_hip", "FL_thigh", "FR_hip", "FR_thigh", "Head_upper", "Head_lower", "RL_hip", "RL_thigh", "RR_hip", "RR_thigh"]

def cls_table(d):
    """每个 k=4 类：n、摔倒率、慢率、成功率；类标识 = fmask"""
    D = drv(d); up = d["up"]
    fall = ~up; slow = up & ~D
    A = ~d["surv"]; B = d["surv"] & (d["tev"] >= 0); C = d["surv"] & (d["tev"] < 0) & ~d["up998"]
    assert ((A | B | C) == fall).all()
    u, first, inv = np.unique(d["cls"], return_index=True, return_inverse=True)
    n = np.bincount(inv)
    f = lambda x: np.bincount(inv, weights=x.astype(float)) / n
    fm = d["fm"][first]
    kk = fm.sum(1)
    return dict(fm=fm, k=kk, n=n, fall=f(fall), slow=f(slow), succ=f(D), A=f(A), B=f(B), C=f(C), low_fall=f(fall & (d["cmdn"] < 0.2)), lowcmd=f(d["cmdn"] < 0.2))

def group_of(fm):
    legs = np.zeros(4, int); wheels = 0
    for j in np.where(fm)[0]:
        legs[j % 4] += 1
        wheels += int(j >= 12)
    pat = "+".join(str(x) for x in sorted(legs[legs > 0], reverse=True))
    front = int(legs[0] + legs[1])
    calves = int(sum(1 for j in np.where(fm)[0] if 8 <= j < 12))
    return pat, int(wheels), front, calves

def name(fm):
    return "+".join(MOTORS[j] for j in np.where(fm)[0])

out = {"models": {}}
T = {}
for net, seed, ro in MODELS:
    d = load(KEYS[(net, seed)][ro]); t = cls_table(d); T[(net, seed)] = t
    s = t["k"] == 4
    m = {x: float(t[x][s].mean()) for x in ("fall", "slow", "succ", "A", "B", "C")}
    m["n_cls"] = int(s.sum())
    # 机器人级（k=4）：摔倒时刻与部位
    r4 = d["k"] == 4
    A = r4 & ~d["surv"]; B = r4 & d["surv"] & (d["tev"] >= 0)
    tf = d["tfall"][A]; tf = tf[tf >= 0]
    m["A_fall_after_onset_s"] = {"n": int(len(tf)), "q10_50_90": [float(np.percentile((tf - 250) * 0.02, q)) for q in (10, 50, 90)], "frac_within_1s": float(((tf - 250) < 50).mean())}
    tv = d["tev"][B]
    m["B_first_contact_after_onset_s"] = {"n": int(len(tv)), "q10_50_90": [float(np.percentile((tv - 250) * 0.02, q)) for q in (10, 50, 90)], "frac_before_onset": float((tv < 250).mean())}
    fl = d["fall_link"][A]; names = np.load(f"{RD}/G1W_{KEYS[(net, seed)][ro]}_main0.npz")["fall_link_names"]
    cnt = {}
    for v in fl:
        nm = "无接触记录" if v < 0 else str(names[v]); cnt[nm] = cnt.get(nm, 0) + 1
    m["A_fall_link"] = cnt
    # 低指令下摔倒（真实指令<0.2）
    lo = r4 & (d["cmdn"] < 0.2)
    m["lowcmd"] = {"n": int(lo.sum()), "fall": float((~d["up"][lo]).mean()), "slow_not_applicable": "指令<0.2 豁免速度检查"}
    # 成功但 ... 速度未达标者里指令小（0.2–0.5）占比
    out["models"][f"{net}|{seed}|{ro}"] = m
# 分组表（k=4，类级，两个种子平均，每网络）
groups = {}
for net in ("LSC", "MSYM", "PHC"):
    t1, t2 = T[(net, 1)], T[(net, 2)]
    s = t1["k"] == 4
    assert (t1["fm"] == t2["fm"]).all()
    idx = np.where(s)[0]
    rows = []
    for i in idx:
        pat, wh, fr, ca = group_of(t1["fm"][i])
        rows.append((i, pat, wh, fr, ca))
    for gname, gi in (("pattern", 1), ("wheels", 2), ("front", 3), ("calves", 4)):
        for key in sorted(set(r[gi] for r in rows), key=str):
            ii = [r[0] for r in rows if r[gi] == key]
            g = {x: float(np.mean([(t1[x][ii].mean() + t2[x][ii].mean()) / 2])) for x in ("fall", "slow", "succ", "A", "B", "C")}
            g["n_cls"] = len(ii)
            groups.setdefault(gname, {}).setdefault(str(key), {})[net] = g
out["groups"] = groups
# 最难/最容易：以 LSC 两个种子均值的成功率排序
t1, t2 = T[("LSC", 1)], T[("LSC", 2)]; m1, m2 = T[("MSYM", 1)], T[("MSYM", 2)]; p1, p2 = T[("PHC", 1)], T[("PHC", 2)]
s = np.where(t1["k"] == 4)[0]
lsc = (t1["succ"] + t2["succ"]) / 2; msy = (m1["succ"] + m2["succ"]) / 2; phc = (p1["succ"] + p2["succ"]) / 2
order = s[np.argsort(lsc[s])]
def row(i):
    pat, wh, fr, ca = group_of(t1["fm"][i])
    return {"cls": name(t1["fm"][i]), "pattern": pat, "wheels": wh, "n_per_seed": int(t1["n"][i]),
            "LSC": float(lsc[i]), "LSC_s1": float(t1["succ"][i]), "LSC_s2": float(t2["succ"][i]), "MSYM": float(msy[i]), "PHC": float(phc[i]),
            "LSC_fall": float((t1["fall"][i] + t2["fall"][i]) / 2), "LSC_slow": float((t1["slow"][i] + t2["slow"][i]) / 2)}
out["hardest"] = [row(i) for i in order[:10]]; out["easiest"] = [row(i) for i in order[::-1][:10]]
out["class_corr_LSC_vs_MSYM_succ"] = float(np.corrcoef(lsc[s], msy[s])[0, 1])
out["class_corr_seed1_vs_seed2_LSC"] = float(np.corrcoef(t1["succ"][s], t2["succ"][s])[0, 1])
out["lsc_succ_dist"] = {"min": float(lsc[s].min()), "p25": float(np.percentile(lsc[s], 25)), "median": float(np.median(lsc[s])), "p75": float(np.percentile(lsc[s], 75)), "max": float(lsc[s].max())}
json.dump(out, open("out/b2_2.json", "w"), ensure_ascii=False, indent=1)
for k, v in out["models"].items(): print(k, {a: (round(b, 3) if isinstance(b, float) else b) for a, b in v.items()})
for g, dd in groups.items():
    print(g)
    for key, nets in dd.items():
        print("  ", key, {n: (x["n_cls"], round(x["fall"], 3), round(x["slow"], 3), round(x["succ"], 3)) for n, x in nets.items()})
print("hardest", [(r["cls"], round(r["LSC"], 2), round(r["MSYM"], 2)) for r in out["hardest"]])
print("easiest", [(r["cls"], round(r["LSC"], 2), round(r["MSYM"], 2)) for r in out["easiest"]])
print(out["class_corr_LSC_vs_MSYM_succ"], out["class_corr_seed1_vs_seed2_LSC"], out["lsc_succ_dist"])
