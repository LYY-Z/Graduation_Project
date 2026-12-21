"""由 out/*.json 生成 Markdown 表格片段 out/tbl_*.md，并输出 B1 差值判读。"""
import json, numpy as np
B1 = json.load(open("out/b1_all.json")); B21 = json.load(open("out/b2_1.json")); B22 = json.load(open("out/b2_2.json"))
KS = ["none", "k1", "k2", "k3", "k4"]
NM = {"LSC": "四腿共用", "MSYM": "对称普通", "PHC": "普通", "MSYML": "对称普通(长训练)", "PHCL": "普通(长训练)"}
def f3(x): return f"{x:.3f}"
def sgn(x): return f"{x:+.3f}"
tbl = {}
def md(head, rows):
    s = "| " + " | ".join(head) + " |\n|" + "---|" * len(head) + "\n"
    for r in rows: s += "| " + " | ".join(str(c) for c in r) + " |\n"
    return s
# 表 1：10000 轮 S / D(0.5) / D/S，按网络、种子、k
M10 = [("LSC", 1, 10000), ("LSC", 2, 10000), ("MSYM", 1, 10000), ("MSYM", 2, 10000), ("PHC", 1, 9999), ("PHC", 2, 9999)]
rows = []
for n, s, ro in M10:
    r = B1[f"{n}|{s}|{ro}"]
    for lab, fn in (("存活率 S", lambda k: r["S"][k]), ("行驶成功率 D(0.5)", lambda k: r["D0.5"][k]), ("存活者中达标比例 D/S", lambda k: r["D0.5"][k] / r["S"][k])):
        rows.append([NM[n], s, ro, lab] + [f3(fn(k)) for k in KS])
tbl["b1_main"] = md(["网络", "种子", "读点", "量", "无故障", "k=1", "k=2", "k=3", "k=4"], rows)
# 表 2：速度线
rows = []
for n, s, ro in M10:
    r = B1[f"{n}|{s}|{ro}"]
    for k in ("k2", "k3", "k4"):
        rows.append([NM[n], s, ro, k, f3(r["S"][k])] + [f3(r[f"D{t}"][k]) for t in (0.3, 0.4, 0.5, 0.6, 0.7)])
tbl["b1_thr"] = md(["网络", "种子", "读点", "k", "S", "D(0.3)", "D(0.4)", "D(0.5)", "D(0.6)", "D(0.7)"], rows)
# 差值与判读（LSC − MSYM，10000 轮，2×2）
def diffblock(readouts_l, readouts_m, nets_for_sigma, label):
    """readouts_l: [(net,seed,ro)...] LSC；readouts_m: MSYM 的；返回行"""
    out = []
    for meas in ("S", "D0.3", "D0.5", "D0.7"):
        for k in KS:
            L = [B1[f"{n}|{s}|{ro}"][meas][k] for n, s, ro in readouts_l]; Mm = [B1[f"{n}|{s}|{ro}"][meas][k] for n, s, ro in readouts_m]
            b = np.mean(L) - np.mean(Mm)
            pairs = [l - m for l in L for m in Mm]
            sig = None
            if nets_for_sigma:
                v = []
                for grp in nets_for_sigma:
                    x = [B1[f"{n}|{s}|{ro}"][meas][k] for n, s, ro in grp]
                    v.append(np.var(x, ddof=1))
                sig = float(np.sqrt(np.mean(v)))
            h = max(0.05, 2 * sig) if sig is not None else None
            out.append(dict(meas=meas, k=k, b=b, pairs=pairs, sig=sig, h=h, L=L, M=Mm))
    return out
G10 = [[("LSC", 1, 10000), ("LSC", 2, 10000)], [("MSYM", 1, 10000), ("MSYM", 2, 10000)], [("PHC", 1, 9999), ("PHC", 2, 9999)]]
db10 = diffblock([("LSC", 1, 10000), ("LSC", 2, 10000)], [("MSYM", 1, 10000), ("MSYM", 2, 10000)], G10, "10000")
def classify(e):
    return None
def cls_of(dk):  # 只对 k2,k3 同时判
    res = {}
    for meas in ("S", "D0.3", "D0.5", "D0.7"):
        e2 = [e for e in dk if e["meas"] == meas and e["k"] == "k2"][0]; e3 = [e for e in dk if e["meas"] == meas and e["k"] == "k3"][0]
        pos = lambda e: e["b"] > e["h"] and all(p > 0 for p in e["pairs"])
        if pos(e2) and pos(e3): c = "更高"
        elif abs(e2["b"]) <= e2["h"] and abs(e3["b"]) <= e3["h"]: c = "读不出差别"
        elif e2["b"] < -e2["h"] or e3["b"] < -e3["h"]: c = "较低"
        else: c = "未定"
        res[meas] = c
    return res
c10 = cls_of(db10)
rows = []
for e in db10:
    rows.append([e["meas"].replace("D", "D(") + (")" if e["meas"] != "S" else ""), e["k"], f3(np.mean(e["L"])), f3(np.mean(e["M"])), sgn(e["b"]), f"{e['sig']:.4f}", f"{e['h']:.3f}",
                 " ".join(sgn(p) for p in e["pairs"])])
tbl["b1_diff10000"] = md(["量", "k", "四腿共用 2 种子均值", "对称普通 2 种子均值", "差 b", "σs", "界 h", "4 个交叉配对差"], rows)
json.dump({"class_10000": c10}, open("out/b1_class.json", "w"), ensure_ascii=False)
print("class 10000", c10)
# 14500 附近：LSC 种子1 14499、种子2 14500；MSYM 种子1(长训练 MSYML)14500、种子2 14499
L14 = [("LSC", 1, 14499), ("LSC", 2, 14500)]; M14 = [("MSYML", 1, 14500), ("MSYM", 2, 14499)]
db14 = diffblock(L14, M14, None, "14500")
rows = []
for e in db14:
    if e["k"] in ("k2", "k3", "k4"):
        rows.append([e["meas"].replace("D", "D(") + (")" if e["meas"] != "S" else ""), e["k"], f3(np.mean(e["L"])), f3(np.mean(e["M"])), sgn(e["b"]), " ".join(sgn(p) for p in e["pairs"])])
tbl["b1_diff14500"] = md(["量", "k", "四腿共用 2 种子均值", "对称普通 2 种子均值", "差 b", "4 个交叉配对差"], rows)
# 19000、23499：LSC 种子2 vs MSYML 种子1
rows = []
for ro, kl in ((19000, 0), (23499, 0)):
    for meas in ("S", "D0.3", "D0.5", "D0.7"):
        for k in ("k2", "k3", "k4"):
            l = B1[f"LSC|2|{ro}"][meas][k]; m = B1[f"MSYML|1|{ro}"][meas][k]
            rows.append([ro, meas.replace("D", "D(") + (")" if meas != "S" else ""), k, f3(l), f3(m), sgn(l - m)])
tbl["b1_diff_long"] = md(["读点", "量", "k", "四腿共用 种子2", "对称普通 种子1(长训练)", "差"], rows)
# 全读点总表：S 与 D(0.5)，k2/k3/k4
rows = []
order = [("LSC", 1), ("LSC", 2), ("MSYM", 1), ("MSYML", 1), ("MSYM", 2), ("PHC", 1), ("PHCL", 1), ("PHC", 2)]
for n, s in order:
    for key, r in B1.items():
        nn, ss, ro = key.split("|")
        if nn == n and int(ss) == s:
            rows.append([NM[n], s, ro] + [f"{r['S'][k]:.3f} / {r['D0.5'][k]:.3f}" for k in ("none", "k1", "k2", "k3", "k4")])
tbl["b1_all"] = md(["网络", "种子", "读点", "无故障 S / D", "k=1 S / D", "k=2 S / D", "k=3 S / D", "k=4 S / D"], rows)
# 审稿人对照
def get(n, s, ro, meas, k): return B1[f"{n}|{s}|{ro}"][meas][k]
rows = []
F1 = {("LSC", 1, 10000): [.945, .845, .642], ("LSC", 2, 10000): [.928, .831, .616], ("MSYM", 1, 10000): [.950, .852, .642], ("MSYM", 2, 10000): [.940, .827, .601]}
for (n, s, ro), v in F1.items():
    for k, x in zip(("k2", "k3", "k4"), v):
        y = get(n, s, ro, "S", k)
        rows.append(["F1 存活", f"{NM[n]} 种子{s} {ro} {k}", f"{x:.3f}", f3(y), "一致" if round(y, 3) == x else "差 %+.3f" % (y - x)])
F1L = {"k2": (.914, .938), "k3": (.803, .845), "k4": (.591, .656)}
for k, (a, b) in F1L.items():
    ya = get("LSC", 2, 23499, "S", k); yb = get("MSYML", 1, 23499, "S", k)
    rows.append(["F1 存活", f"四腿共用 种子2 23499 {k}", f"{a:.3f}", f3(ya), "一致" if round(ya, 3) == a else "差 %+.3f" % (ya - a)])
    rows.append(["F1 存活", f"对称普通(长) 种子1 23499 {k}", f"{b:.3f}", f3(yb), "一致" if round(yb, 3) == b else "差 %+.3f" % (yb - b)])
for meas, t, refs in (("D0.3", 0.3, (0.061, 0.110)), ("D0.7", 0.7, (0.084, 0.083)), ("D0.5", 0.5, (0.083, 0.113))):
    for k, ref in zip(("k2", "k3"), refs):
        e = [e for e in db10 if e["meas"] == meas and e["k"] == k][0]
        rows.append(["F2 速度线", f"LSC−MSYM 速度线 {t} {k}（两种子均值差）", sgn(ref), sgn(e["b"]), "一致" if round(e["b"], 3) == ref else "差 %+.3f" % (e["b"] - ref)])
tbl["rev_cmp_b1"] = md(["编号", "项", "审稿人", "本次", "对照"], rows)
for k, v in tbl.items(): open(f"out/tbl_{k}.md", "w", encoding="utf8").write(v)
# B2-1 表
BL_ = ["<0.2", "0.2–0.5", "0.5–1.0", ">1.0"]
rows = []
for key, r in B21.items():
    n, s, ro = key.split("|")
    if n in ("MSYML", "PHCL"): n_ = NM[n]
    else: n_ = NM[n]
    for k in ("k2", "k3", "k4"):
        cells = []
        for b in BL_:
            t = r["tab"][f"真实指令|{k}|{b}"]
            cells.append(f"{t['S']:.3f}")
        rows.append([n_, s, ro, k] + cells + [str(r["tab"][f"真实指令|{k}|{b}"]["n"]) for b in BL_[:1]])
tbl["b21_S_true"] = md(["网络", "种子", "读点", "k", "S：<0.2", "0.2–0.5", "0.5–1.0", ">1.0", "<0.2 档回合数"], rows)
rows = []
for key, r in B21.items():
    n, s, ro = key.split("|")
    for k in ("k2", "k3", "k4"):
        d = r["diff"][k]
        rows.append([NM[n], s, ro, k, f3(d["S_lo_cm"]), f3(d["S_hi_cm"]), sgn(d["diff_cm"]), f3(d["S_lo_true"]), f3(d["S_hi_true"]), sgn(d["diff_true"]), f"{d['se']:.3f}"])
tbl["b21_cmp"] = md(["网络", "种子", "读点", "k", "窗口均值<0.2 的 S", "窗口均值≥0.5 的 S", "差", "真实指令<0.2 的 S", "真实指令≥0.5 的 S", "差", "差的二项标准误"], rows)
rows = []
for key, r in B21.items():
    n, s, ro = key.split("|")
    for k in (2, 3, 4):
        c = r[f"cmlow_k{k}"]
        rows.append([NM[n], s, ro, f"k{k}", c["n"], f"{c['frac_true_cmd_ge_0.2']:.3f}", f"{c['S_among_true_ge_0.2']:.3f}", f"{c['S_among_true_lt_0.2']:.3f}", f"{c['steps_median']:.0f}"])
tbl["b21_cmlow"] = md(["网络", "种子", "读点", "k", "窗口均值<0.2 的回合数", "其中真实指令≥0.2 的占比", "这部分的 S", "真实指令<0.2 的这部分 S", "该档存活步数中位数(满=749)"], rows)
# D 的分档（含无故障）与判据副作用：LSC / MSYM / PHC 种子1,2
rows = []
for key in ["LSC|1|10000", "LSC|2|10000", "MSYM|1|10000", "MSYM|2|10000", "PHC|1|9999", "PHC|2|9999"]:
    r = B21[key]; n, s, ro = key.split("|")
    for k in ("k0", "k2", "k4"):
        rows.append([NM[n], s, k.replace("k0", "无故障")] + [f"{r['tab'][f'真实指令|{k}|{b}']['S']:.3f} / {r['tab'][f'真实指令|{k}|{b}']['D']:.3f}" for b in BL_])
tbl["b21_SD"] = md(["网络", "种子", "k", "<0.2 S/D", "0.2–0.5 S/D", "0.5–1.0 S/D", ">1.0 S/D"], rows)
# 分层
rows = []
for key in ["LSC|1|10000", "LSC|2|10000", "MSYM|1|10000", "MSYM|2|10000", "PHC|1|9999", "PHC|2|9999"]:
    r = B21[key]; n, s, ro = key.split("|")
    for st, v in r["strata"].items():
        k, nm = st.split("|")
        if k == "k4" or k == "k3":
            rows.append([NM[n], s, k, nm, v["n_lo"], f3(v["S_lo"]), v["n_hi"], f3(v["S_hi"]), sgn(v["S_lo"] - v["S_hi"])])
tbl["b21_strata"] = md(["网络", "种子", "k", "层", "真实指令<0.2 回合数", "S", "真实指令≥0.5 回合数", "S", "差(低−高)"], rows)
# B2-2 表
rows = []
for key, m in B22["models"].items():
    n, s, ro = key.split("|")
    rows.append([NM[n], s, ro, f3(m["succ"]), f3(m["slow"]), f3(m["fall"]), f3(m["A"]), f3(m["B"]), f3(m["C"])])
tbl["b22_main"] = md(["网络", "种子", "读点", "成功", "存活但速度不达标", "摔倒（合计）", "其中：机身触地被终止", "其中：髋/大腿/头触地但未终止", "其中：其余（末步不直立）"], rows)
rows = []
for key, m in B22["models"].items():
    n, s, ro = key.split("|")
    a = m["A_fall_after_onset_s"]; b = m["B_first_contact_after_onset_s"]
    rows.append([NM[n], s, ro, a["n"], "/".join(f"{x:.2f}" for x in a["q10_50_90"]), f"{a['frac_within_1s']:.3f}", b["n"], "/".join(f"{x:.2f}" for x in b["q10_50_90"])])
tbl["b22_time"] = md(["网络", "种子", "读点", "被终止回合数(k=4)", "失效后到终止的秒数 P10/P50/P90", "其中 1 s 内", "触地未终止回合数(k=4)", "失效后到首次触地的秒数 P10/P50/P90"], rows)
rows = []
for gname, lab in (("pattern", "各腿上失效电机数（降序）"), ("wheels", "含轮电机个数"), ("front", "前腿上失效电机数"), ("calves", "小腿(calf)电机个数")):
    for key, nets in B22["groups"][gname].items():
        for n in ("LSC", "MSYM", "PHC"):
            g = nets[n]
            rows.append([lab, key, g["n_cls"], NM[n], f3(g["succ"]), f3(g["slow"]), f3(g["fall"])])
tbl["b22_groups"] = md(["分组方式", "组", "类数", "网络", "成功", "存活但速度不达标", "摔倒"], rows)
def hr(L):
    return md(["失效电机", "含轮个数", "四腿共用 种子1", "四腿共用 种子2", "四腿共用均值", "对称普通均值", "普通均值", "四腿共用 摔倒/慢"], [[r["cls"], r["wheels"], f"{r['LSC_s1']:.2f}", f"{r['LSC_s2']:.2f}", f"{r['LSC']:.2f}", f"{r['MSYM']:.2f}", f"{r['PHC']:.2f}", f"{r['LSC_fall']:.2f}/{r['LSC_slow']:.2f}"] for r in L])
tbl["b22_hard"] = hr(B22["hardest"]); tbl["b22_easy"] = hr(B22["easiest"])
for k, v in tbl.items(): open(f"out/tbl_{k}.md", "w", encoding="utf8").write(v)
print("tables:", list(tbl))
for e in db10:
    if e["k"] in ("k2", "k3"): print(e["meas"], e["k"], round(e["b"], 3), "sig", round(e["sig"], 4), "h", round(e["h"], 3), [round(p, 3) for p in e["pairs"]])
for e in db10:
    if e["k"] in ("none", "k1", "k4") and e["meas"] in ("S", "D0.5"): print("desc", e["meas"], e["k"], round(e["b"], 3))
print(c10)
# 豁免线敏感性（只描述）
rows = []
for n, s, ro in M10:
    r = B1[f"{n}|{s}|{ro}"]
    for ex in (0.1, 0.2, 0.3):
        rows.append([NM[n], s, ro, ex] + [f3(r[f"Dex{ex}"][k]) for k in KS])
open("out/tbl_b1_exempt.md", "w", encoding="utf8").write(md(["网络", "种子", "读点", "指令豁免线(m/s)", "无故障", "k=1", "k=2", "k=3", "k=4"], rows))
