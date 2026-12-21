import sys, json; sys.path.insert(0, ".")
import numpy as np, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
plt.rcParams["font.sans-serif"] = ["Microsoft YaHei", "SimHei"]; plt.rcParams["axes.unicode_minus"] = False
plt.rcParams.update({"font.size": 10, "axes.spines.top": False, "axes.spines.right": False})
B1 = json.load(open("out/b1_all.json")); B21 = json.load(open("out/b2_1.json")); B22 = json.load(open("out/b2_2.json"))
KS = ["none", "k1", "k2", "k3", "k4"]; KL = ["无故障", "k=1", "k=2", "k=3", "k=4"]
COL = {"LSC": "#1f77b4", "MSYM": "#e69f00", "PHC": "#7f7f7f"}; NM = {"LSC": "四腿共用", "MSYM": "对称普通", "PHC": "普通"}
RO = {"LSC": 10000, "MSYM": 10000, "PHC": 9999}
def get(n, s, meas, k): return B1[f"{n}|{s}|{RO[n]}"][meas][k]

# 图1 存活/行驶拆分
fig, axs = plt.subplots(1, 2, figsize=(11, 4.2), sharey=True)
w = 0.26
for ax, meas, ttl in ((axs[0], "S", "存活率 S（不摔倒）"), (axs[1], "D0.5", "行驶成功率 D(0.5)（存活且速度达标）")):
    for i, n in enumerate(("PHC", "MSYM", "LSC")):
        v = np.array([[get(n, s, meas, k) for k in KS] for s in (1, 2)])
        x = np.arange(5) + (i - 1) * w
        ax.bar(x, v.mean(0), w, color=COL[n], label=NM[n])
        for s in range(2): ax.plot(x, v[s], "k.", ms=3.5)
    ax.set_xticks(range(5)); ax.set_xticklabels(KL); ax.set_title(ttl); ax.set_ylim(0, 1.02); ax.grid(axis="y", alpha=.3)
axs[0].set_ylabel("成功比例（按类平均）"); h_, l_ = axs[0].get_legend_handles_labels(); fig.legend(h_, l_, loc="lower center", ncol=3, frameon=False, bbox_to_anchor=(0.5, -0.06))
fig.text(0.5, -0.1, "第 10000 轮（普通网络第 9999 轮），开发集；柱高 = 2 个种子均值，黑点 = 各种子", ha="center", fontsize=9)
fig.tight_layout(); fig.savefig("figs/fig1_surv_drive_split.png", dpi=170, bbox_inches="tight"); plt.close(fig)

# 图2 速度线敏感性
T = [0.3, 0.4, 0.5, 0.6, 0.7]
fig, axs = plt.subplots(1, 4, figsize=(14, 3.9))
for ax, k in zip(axs[:3], ("k2", "k3", "k4")):
    for n in ("PHC", "MSYM", "LSC"):
        for s in (1, 2):
            ax.plot(T, [get(n, s, f"D{t}", k) for t in T], "-o", ms=3, lw=1.4, color=COL[n], alpha=1 if s == 1 else .55, ls="-" if s == 1 else "--", label=f"{NM[n]} 种子{s}")
        ax.axhline(np.mean([get(n, s, "S", k) for s in (1, 2)]), color=COL[n], lw=.8, ls=":")
    ax.set_title(f"{k.replace('k','k=')}（虚线=各种子，点线=存活率 S 均值）", fontsize=9); ax.set_xlabel("速度线 t（要求沿指令速度 ≥ t × 指令）"); ax.set_ylim(0, 1); ax.grid(alpha=.3)
axs[0].set_ylabel("行驶成功率 D(t)"); axs[0].legend(fontsize=7, frameon=False, loc="lower left")
ax = axs[3]
for k, c in (("k2", "#2ca02c"), ("k3", "#d62728"), ("k4", "#9467bd")):
    d = [np.mean([get("LSC", s, f"D{t}", k) for s in (1, 2)]) - np.mean([get("MSYM", s, f"D{t}", k) for s in (1, 2)]) for t in T]
    ax.plot(T, d, "-o", color=c, label=k.replace("k", "k="))
    ds = np.mean([get("LSC", s, "S", k) for s in (1, 2)]) - np.mean([get("MSYM", s, "S", k) for s in (1, 2)])
    ax.plot([T[0], T[-1]], [ds, ds], ls=":", color=c)
ax.axhspan(-0.05, 0.05, color="k", alpha=.08); ax.axhline(0, color="k", lw=.6)
ax.set_title("四腿共用 − 对称普通（2 种子均值差；点线=存活率差；灰带=±0.05）", fontsize=8); ax.set_xlabel("速度线 t"); ax.set_ylabel("差"); ax.legend(frameon=False); ax.grid(alpha=.3)
fig.suptitle("速度线敏感性（第 10000 轮，开发集，每网络 2 个种子）", y=1.02)
fig.tight_layout(); fig.savefig("figs/fig2_speed_line.png", dpi=170, bbox_inches="tight"); plt.close(fig)

# 图3 指令分档存活率：真实指令 vs 窗口均值（旧口径）
BL_ = ["<0.2", "0.2–0.5", "0.5–1.0", ">1.0"]
fig, axs = plt.subplots(2, 3, figsize=(12, 6.6), sharey=True)
for j, k in enumerate(("k2", "k3", "k4")):
    for i, mname in enumerate(("真实指令", "窗口均值(旧口径)")):
        ax = axs[i, j]
        for n in ("PHC", "MSYM", "LSC"):
            for s in (1, 2):
                key = f"{n}|{s}|{RO[n]}"
                ax.plot(range(4), [B21[key]["tab"][f"{mname}|{k}|{b}"]["S"] for b in BL_], "-o", ms=3.5, color=COL[n], ls="-" if s == 1 else "--", alpha=1 if s == 1 else .6, label=f"{NM[n]} 种子{s}")
        ax.set_xticks(range(4)); ax.set_xticklabels(BL_); ax.set_ylim(0, 1.02); ax.grid(alpha=.3)
        ax.set_title(f"{k.replace('k','k=')}：按“{'真实指令速度（回合内恒定）' if i == 0 else '窗口均值指令（旧分档口径，随摔倒变小）'}”分档", fontsize=9)
        ax.set_xlabel("指令速度档 (m/s)")
axs[0, 0].set_ylabel("存活率 S"); axs[1, 0].set_ylabel("存活率 S"); axs[0, 0].legend(fontsize=7, frameon=False, loc="lower left")
fig.suptitle("“低指令更易摔”只在旧分档口径下出现（第 10000 轮，开发集；类等权）", y=1.0)
fig.tight_layout(); fig.savefig("figs/fig3_cmd_bins_survival.png", dpi=170, bbox_inches="tight"); plt.close(fig)

# 图4 k=4 失败方式堆叠
fig, axs = plt.subplots(1, 2, figsize=(12.5, 4.4), gridspec_kw={"width_ratios": [1, 1.5]})
ax = axs[0]
labs = []; i = 0
for n in ("LSC", "MSYM", "PHC"):
    for s in (1, 2):
        m = B22["models"][f"{n}|{s}|{RO[n]}"]
        vals = [m["succ"], m["slow"], m["B"], m["A"], m["C"]]
        b = 0
        for v, c, lab in zip(vals, ("#2ca02c", "#f2c14e", "#e07b7b", "#a61e1e", "#c9a0a0"), ("成功", "存活但速度不达标", "摔倒：髋/大腿/头触地但未终止", "摔倒：机身触地被终止", "摔倒：其余（末步不直立）")):
            ax.bar(i, v, bottom=b, color=c, label=lab if i == 0 else None, width=.7); 
            if v > .04: ax.text(i, b + v / 2, f"{v:.2f}", ha="center", va="center", fontsize=8)
            b += v
        labs.append(f"{NM[n]}\n种子{s}"); i += 1
ax.set_xticks(range(6)); ax.set_xticklabels(labs, fontsize=8); ax.set_ylim(0, 1.0); ax.set_ylabel("k=4 回合占比（150 类等权）"); ax.set_title("k=4 三类结局（第 10000 轮）", fontsize=10)
ax.legend(fontsize=7, frameon=False, loc="upper center", bbox_to_anchor=(0.5, -0.18), ncol=2)
ax = axs[1]
pat = ["1+1+1+1", "2+1+1", "2+2", "3+1"]; patl = {"1+1+1+1": "分散在 4 条腿\n各 1 个", "2+1+1": "3 条腿\n(2,1,1)", "2+2": "2 条腿\n(2,2)", "3+1": "2 条腿\n(3,1)"}
wh = ["0", "1", "2", "3"]
xs = []; names = []
x = 0
for gname, keys, lab in (("pattern", pat, "{}"), ("wheels", wh, "含轮电机\n{} 个")):
    for key in keys:
        g = B22["groups"][gname][key]
        for n in ("LSC", "MSYM", "PHC"):
            v = g[n]; b = 0
            for val, c in zip((v["succ"], v["slow"], v["fall"]), ("#2ca02c", "#f2c14e", "#c0392b")):
                ax.bar(x, val, bottom=b, color=c, width=.8); b += val
            x += 1
        names.append(((x - 2), (patl[key] if gname == "pattern" else lab.format(key)) + f"\n({g['LSC']['n_cls']}类)"))
        x += 0.8
    x += 1.2
ax.set_xticks([a for a, _ in names]); ax.set_xticklabels([b for _, b in names], fontsize=7.5)
ax.set_ylim(0, 1.0); ax.set_title("按失效电机构成分组（每组 3 根柱 = 四腿共用 / 对称普通 / 普通；2 种子均值）", fontsize=9)
ax.text(0.5, -0.30, "（每组内从左到右：四腿共用、对称普通、普通；绿=成功 黄=存活但速度不达标 红=摔倒）", transform=ax.transAxes, ha="center", fontsize=8)
fig.tight_layout(); fig.savefig("figs/fig4_k4_failure_modes.png", dpi=170, bbox_inches="tight"); plt.close(fig)
print("done")
