# -*- coding: utf-8 -*-
"""答辩 PPT 第 6 版第 9–19 页的数据图：1:1 放置，图中字号即页面字号（不小于 14 pt），300 dpi，输出 figs/v6/b_*。
数据：defense_fig_data.json；第 11 页曲线按种子从 T03_long_values.csv 取数（同批训练均值，口径与 make_defense_figs_v5_1.py 相同）。
配色、字体与 spines/save 沿用 make_figs_v6.py。用法：python make_figs_v6_b.py（Python 3.7）"""
import csv, io, os
import make_figs_v6 as B
from make_figs_v6 import plt, FD, INK, MAIN, ORANGE, GRAY, SUB, RULE, MAIN2, NET, HERE, OUT, spines, save
from matplotlib.patches import Patch, Rectangle
from matplotlib.lines import Line2D
from PIL import Image

T03 = os.path.normpath(os.path.join(HERE, "..", "..", "..", "05_experiments", "final_results", "readout_2026-12-23d", "T03_long_values.csv"))
ORANGE2 = "#F2B48E"
NAME = {n: t for n, t, _ in NET}; COL = {n: c for n, _, c in NET}


def arial(ax):
    for t in ax.get_xticklabels() + ax.get_yticklabels():
        t.set_fontname("Arial")


def num(ax, x, y, v, size=14, **k):
    k.setdefault("ha", "center"); k.setdefault("va", "bottom")
    ax.text(x, y, v, fontsize=size, fontname="Arial", **k)


def scatter():
    """第 9 页：357 类逐类行驶成功率（与 make_figs_v6.scatter 相同，画幅略矮）"""
    pts = FD["per_class"]["points"]; A = FD["per_class"]["by_k"]["all"]
    fig = plt.figure(figsize=(2.3, 2.12)); ax = fig.add_axes([.285, .255, .69, .7])
    ax.plot([0, 100], [0, 100], color=SUB, lw=1, ls=(0, (4, 3)), zorder=2)
    up = [p for p in pts if p[2] > p[1]]; dn = [p for p in pts if p[2] <= p[1]]
    assert len(up) == A["gt_sym"] == 296 and len(pts) == 357
    for q, c in ((dn, MAIN), (up, ORANGE)):
        ax.scatter([p[1] * 100 for p in q], [p[2] * 100 for p in q], s=8, color=c, alpha=.6, lw=0, zorder=3)
    ax.set_xlim(0, 100); ax.set_ylim(0, 100); ax.set_xticks([0, 50, 100]); ax.set_yticks([0, 50, 100]); ax.tick_params(length=3, pad=3)
    ax.get_xticklabels()[-1].set_ha("right"); arial(ax)
    ax.set_xlabel(u"对称网络 / %", labelpad=1); ax.set_ylabel(u"共享网络 / %", labelpad=-5)
    save(fig, "b_scatter.png")


def same_batch(k):
    name = {u"四腿共用": "leg", u"普通加对称": "sym", u"普通网络": "plain"}; v = {}
    for r in csv.DictReader(io.open(T03, encoding="utf-8-sig")):
        if r[u"种子"].isdigit() and r[u"指标"] == "D0.5" and not r[u"状态"]:
            v.setdefault(name[r[u"网络"]], {}).setdefault(int(r[u"种子"]), {})[int(r[u"读点"])] = float(r[k])
    its = [5000, 10000, 14500, 19000, 23499]; out = {}
    for n, sd in v.items():
        ids = sorted(s for s in sd if all(i in sd[s] for i in its))
        out[n] = (ids, [sum(sd[s][i] for s in ids) / len(ids) for i in its])
    return its, out


def curve():
    """第 11 页：失效 3 个电机，行驶成功率随训练迭代次数的变化"""
    its, S = same_batch("k3"); E = FD["efficiency"]["common"]["k3"]
    assert S["leg"][0] == [2, 3, 4] and S["sym"][0] == [1, 3, 4]
    lv, ys = S["leg"][1][0], S["sym"][1]
    j = [i for i in range(4) if ys[i] < lv <= ys[i + 1]][0]
    cross = its[j] + (its[j + 1] - its[j]) * (lv - ys[j]) / (ys[j + 1] - ys[j])
    assert "%.3f" % lv == E["level"] and abs(cross - E["at5000"][0]) <= 50
    print("curve: 基准 %.4f，对称网络插值 %.0f 次（json %d）" % (lv, cross, E["at5000"][0]), {n: a[0] for n, a in S.items()})
    x = [.5, 1, 1.45, 1.9, 2.35]; xs = E["at5000"][0] / 1e4; lv *= 100; y0 = 15
    fig = plt.figure(figsize=(7.6, 3.95)); ax = fig.add_axes([.068, .165, .925, .745])
    for n in ("plain", "sym", "leg"):
        ax.plot(x, [v * 100 for v in S[n][1]], "-o", color=COL[n], lw=3.6 if n == "leg" else 2.8, ms=9 if n == "leg" else 7.5, mec="white", mew=1.3, zorder=3 + (n == "leg"))
    D = B.DARK; ds = (0, (4, 3))
    ax.plot([.5, xs], [lv, lv], ls=ds, color=D, lw=1.8, zorder=2)
    for a in (.5, xs):
        ax.plot([a, a], [y0, lv], ls=ds, color=D, lw=1.8, zorder=2)
    ax.scatter([.5], [lv], s=150, facecolor=ORANGE, edgecolor=D, lw=2, zorder=6); ax.scatter([xs], [lv], s=150, facecolor="white", edgecolor=D, lw=2, zorder=6)
    ax.annotate("", xy=(xs - .015, 18), xytext=(.515, 18), arrowprops=dict(arrowstyle="-|>,head_width=.35,head_length=.7", color=D, lw=2, shrinkA=0, shrinkB=0))
    ax.text((.5 + xs) / 2, 19.2, u"5000 次  →  约 %.2f 万次" % xs, fontsize=18, fontweight="bold", color=D, ha="center", va="bottom")
    ax.text(1.45, 54.8, NAME["leg"], fontsize=18, fontweight="bold", color=ORANGE, ha="center", va="bottom")
    ax.text(1.22, 42.6, NAME["sym"], fontsize=18, fontweight="bold", color=MAIN, ha="left", va="top")
    ax.text(2.03, 33.8, NAME["plain"], fontsize=18, fontweight="bold", color=GRAY, ha="left", va="top")
    ax.set_xlim(.4, 2.45); ax.set_ylim(y0, 60); ax.set_xticks([.5, 1, 1.5, 2, 2.35]); ax.set_xticklabels(["0.5", "1.0", "1.5", "2.0", "2.35"]); ax.set_yticks([20, 30, 40, 50, 60])
    ax.tick_params(length=3); arial(ax); ax.grid(axis="y", color=RULE, lw=.8); ax.set_axisbelow(True); spines(ax, ("left", "bottom"))
    ax.set_xlabel(u"训练迭代次数 / 万次", labelpad=3); fig.text(.004, .955, u"行驶成功率 / %", va="center", fontsize=14)
    save(fig, "b_curve.png")


def pair(name, a, b, ca, cb, la, lb, dif):
    """第 12 页：两种设置在失效 2、3 个电机时的对比"""
    fig = plt.figure(figsize=(3.56, 1.7)); ax = fig.add_axes([.01, .16, .98, .69]); bw = .34
    for i in range(2):
        for x, v, c in ((i - bw / 2, a[i], ca), (i + bw / 2, b[i], cb)):
            ax.bar(x, v, bw * .95, color=c, lw=0); num(ax, x, v + 1.5, "%.1f" % v, fontweight="bold" if c == ORANGE else "normal")
        ax.text(i + bw + .03, b[i] * .5, dif[i], fontsize=16, fontname="Arial", fontweight="bold", color=INK, ha="left", va="center")
    ax.set_xlim(-.42, 1.68); ax.set_ylim(0, 114); ax.set_yticks([]); ax.set_xticks([0, 1]); ax.set_xticklabels([u"失效 2 个", u"失效 3 个"]); ax.tick_params(length=0, pad=4); spines(ax, ("bottom",))
    fig.legend(handles=[Patch(color=ca, label=la), Patch(color=cb, label=lb)], loc="upper left", bbox_to_anchor=(-.015, 1.05), ncol=2, frameon=False, fontsize=14, handlelength=.8, handleheight=.8, handletextpad=.35, columnspacing=.9)
    save(fig, name)


def ablation():
    f = lambda s, n: [float(FD[s]["nets"][n]["mean"][k]) * 100 for k in ("k2", "k3")]
    L = f("fair", "leg"); d = FD["fair"]["leg_fair"]; e = FD["ablation"]["leg_fix"]
    assert (d["k2"]["diff"], d["k3"]["diff"], e["k2"]["diff"], e["k3"]["diff"]) == ("+0.040", "+0.051", "+0.048", "+0.064")
    pair("b_fair.png", f("fair", "fair"), L, MAIN2, ORANGE, u"统一输入对称网络", u"共享网络", ["+4.0", "+5.1"])
    pair("b_ablation.png", L, f("ablation", "fix"), ORANGE, ORANGE2, u"完整共享网络", u"取消前后换位", [u"−4.8", u"−6.4"])


def delay(name, size, rects, big):
    """第 12、19 页：失效标志延迟下的行驶成功率（论文图 5-5）"""
    t = [0, .04, .10, .20]; F = FD["flag_means"]; fig = plt.figure(figsize=size)
    for i, k in enumerate(("k2", "k3")):
        ax = fig.add_axes(rects[i]); lo, hi = ((50, 90), (20, 60))[i]
        for n in ("plain", "sym", "leg"):
            v = [F[d][k][n] * 100 for d in ("d0", "d004", "d010", "d020")]
            if (k, n) == ("k3", "plain"):
                v[1] = 29.2                             # 原值 0.2925，舍入取论文图 5-5 的 0.292
            ax.plot(t, v, "-o", color=COL[n], lw=3 if n == "leg" else 2.4, ms=7 if big else 5.5, mec="white", mew=1, zorder=3)
            if big:
                for a, b in zip(t, v):
                    num(ax, a + (.004 if a == 0 else 0), b + 1.3, "%.1f" % b, color=COL[n] if n != "plain" else SUB, fontweight="bold" if n == "leg" else "normal")
        ax.set_xlim(-.014 if big else -.012, .215); ax.set_ylim(lo, hi); ax.set_yticks(range(lo, hi + 1, 10)); ax.set_xticks(t if big else [0, .1, .2])
        ax.set_xticklabels(["0", "0.04", "0.10", "0.20"] if big else ["0", "0.1", "0.2"]); ax.tick_params(length=3, pad=3); arial(ax)
        ax.grid(axis="y", color=RULE, lw=.8); ax.set_axisbelow(True); spines(ax, ("left", "bottom")); ax.set_title(u"失效 %d 个电机" % (i + 2) if big else u"失效 %d 个" % (i + 2), fontsize=16 if big else 14, pad=6)
        if big:
            ax.set_xlabel(u"失效标志延迟 / s", labelpad=3)
    if big:
        fig.text(.004, .965, u"行驶成功率 / %", va="center")
        fig.legend(handles=[Line2D([], [], color=c, lw=3, marker="o", mec="white", label=n) for _, n, c in NET], loc="upper right", bbox_to_anchor=(1.0, 1.02), ncol=3, frameon=False, fontsize=16, handlelength=1.3, columnspacing=1.2, handletextpad=.4)
    else:
        fig.text(.5, .055, u"失效标志延迟 / s", ha="center", va="center")
    save(fig, name)


def survival():
    """第 17 页：存活率与行驶成功率（论文图 5-2）"""
    sv, dv = FD["survival_split"]["survival"], FD["main"]; fig = plt.figure(figsize=(7.6, 3.95)); bw = .4
    for i, k in enumerate((2, 3)):
        ax = fig.add_axes([.07 + i * .475, .09, .45, .75])
        for j, (n, t, c) in enumerate(NET):
            for x, src, kw in ((j - bw / 2, sv, dict(facecolor="white", edgecolor=c, hatch="////", lw=1.5)), (j + bw / 2, dv, dict(facecolor=c, edgecolor=c, lw=1.5))):
                m = float(src["mean"][n][k]) * 100; s = [q * 100 for q in src["seeds"][n][k]]
                ax.bar(x, m, bw * .92, zorder=3, **kw)
                ax.scatter([x + (a - (len(s) - 1) / 2.) * .07 for a in range(len(s))], s, s=22, facecolor="white", edgecolor=INK, lw=1, zorder=5)
                num(ax, x, max(s) + 2.5, "%.1f" % (m + 1e-9), fontweight="bold" if n == "leg" else "normal")
        ax.set_xlim(-.5, 2.5); ax.set_ylim(0, 110); ax.set_xticks(range(3)); ax.set_xticklabels([t for _, t, _ in NET], fontsize=14); ax.set_yticks(range(0, 101, 20))
        ax.tick_params(axis="x", length=0, pad=5); ax.tick_params(axis="y", length=3); [q.set_fontname("Arial") for q in ax.get_yticklabels()]; ax.grid(axis="y", color=RULE, lw=.8); ax.set_axisbelow(True); spines(ax, ("left", "bottom"))
        if i:
            ax.set_yticklabels([])
        ax.set_title(u"失效 %d 个电机" % k, fontsize=16, pad=4)
    fig.text(.004, .965, u"回合比例 / %", va="center")
    fig.legend(handles=[Patch(facecolor="white", edgecolor=SUB, hatch="////", label=u"存活率"), Patch(color=SUB, label=u"行驶成功率"), Line2D([], [], ls="", marker="o", mfc="white", mec=INK, ms=6, label=u"单次训练")],
               loc="upper right", bbox_to_anchor=(1.0, 1.02), ncol=3, frameon=False, fontsize=14, handlelength=1.6, columnspacing=1.2, handletextpad=.4)
    save(fig, "b_survival.png")


def strip():
    """第 18 页：各次独立训练的行驶成功率"""
    sd, mn = FD["main"]["seeds"], FD["main"]["mean"]; fig = plt.figure(figsize=(7.6, 3.95)); ax = fig.add_axes([.07, .095, .925, .8]); bw = .295
    for k in range(1, 5):
        for j, (n, _, c) in enumerate(NET):
            x = k + (j - 1) * bw; m = float(mn[n][k]) * 100; v = [a * 100 for a in sd[n][k]]
            ax.bar(x, m, bw * .94, color=c, lw=0, zorder=3)
            ax.scatter([x + (i - (len(v) - 1) / 2.) * .06 for i in range(len(v))], v, s=34, facecolor="white", edgecolor=INK, lw=1.2, zorder=5)
            num(ax, x, max(v + [m]) + 2.8, "%.1f" % (m + 1e-9), fontweight="bold" if n == "leg" else "normal")
    ax.set_xlim(.5, 4.5); ax.set_ylim(0, 105); ax.set_yticks(range(0, 101, 20)); ax.set_xticks(range(1, 5)); ax.set_xticklabels([u"失效 %d 个" % k for k in range(1, 5)], fontsize=16)
    ax.tick_params(axis="x", length=0, pad=6); [t.set_fontname("Arial") for t in ax.get_yticklabels()]; ax.grid(axis="y", color=RULE, lw=.8); ax.set_axisbelow(True); spines(ax, ("left", "bottom"))
    fig.text(.004, .96, u"行驶成功率 / %", va="center")
    fig.legend(handles=[Patch(color=c, label=t) for _, t, c in NET] + [Line2D([], [], ls="", marker="o", mfc="white", mec=INK, ms=6.5, label=u"单次训练")], loc="upper right", bbox_to_anchor=(1.0, 1.02), ncol=4, frameon=False, fontsize=16, handlelength=.9, handleheight=.8, columnspacing=1.1, handletextpad=.4)
    save(fig, "b_strip.png")


def split():
    """第 13 页：镜像类在各评测集中的分布（论文表 3-2；第 5 页 split.png 的窄幅版）"""
    fig = plt.figure(figsize=(3.56, 1.9)); ax = fig.add_axes([.2, .02, .795, .82])
    for i, (k, _, n, a, b, c) in enumerate(B.table_classes()):
        x = 0
        for v, col in ((a, MAIN), (b, MAIN2), (c, B.MAIN3), (n - a - b - c, B.REST)):
            if v:
                ax.barh(i, v, left=x, height=.68, color=col, edgecolor="white", lw=.8)
                if v >= 150 and col != B.REST:
                    ax.text(x + v / 2., i, str(v), ha="center", va="center", color="white" if col == MAIN else INK)
                x += v
        ax.text(n + 12 if k < 4 else n - 14, i, u"共 %d 类" % n, ha="left" if k < 4 else "right", va="center")
    ax.set_ylim(3.5, -.5); ax.set_xlim(0, 930); ax.set_yticks(range(4)); ax.set_yticklabels([u"%d 个" % k for k in range(1, 5)]); ax.set_xticks([]); ax.tick_params(length=0, pad=5); spines(ax, ("left",))
    fig.legend(handles=[Patch(fc=c, ec=GRAY if c == B.REST else "none", lw=.6, label=t) for t, c in ((u"开发集", MAIN), (u"测试集", MAIN2), (u"留出集", B.MAIN3), (u"其余", B.REST))], loc="upper left", bbox_to_anchor=(-.02, 1.06), ncol=4, frameon=False, fontsize=14, handlelength=.7, handleheight=.7, handletextpad=.25, columnspacing=.6)
    save(fig, "b_split.png")


def stills():
    """第 13 页：两个仿真器的画面，取自两段视频的封面帧"""
    m = os.path.join(HERE, "media_v5_1"); a = Image.open(os.path.join(m, "k3_poster.png")).convert("RGB").crop((1310, 96, 1910, 594)); b = Image.open(os.path.join(m, "mujoco_poster.png")).convert("RGB")
    w = int(612 * 600 / 498.); x = (1024 - w) // 2; b = b.crop((x, 0, x + w, 612)).resize((600, 498), Image.LANCZOS)
    a.save(os.path.join(OUT, "b_isaac.jpg"), quality=93); b.save(os.path.join(OUT, "b_mujoco.jpg"), quality=93)


if __name__ == "__main__":
    scatter(); curve(); ablation(); survival(); strip(); split(); stills()
    delay("b_delay_small.png", (3.56, 1.95), ([.09, .255, .375, .6], [.595, .255, .375, .6]), False)
    delay("b_delay.png", (7.6, 3.95), ([.06, .15, .425, .65], [.57, .15, .425, .65]), True)
