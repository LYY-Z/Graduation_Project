# -*- coding: utf-8 -*-
"""答辩 PPT 第 7 版第 7–11 页与备 3 的数据图：1:1 放置，图中字号即页面字号（不小于 16 pt），300 dpi，输出 figs/v7/b_*.png。
数据：defense_fig_data.json；长训练曲线取数沿用 make_figs_v6_b.same_batch。用法：python make_figs_v7_b.py（Python 3.7）"""
import os
import make_figs_v6_b as V
from make_figs_v6_b import plt, B, FD, INK, MAIN, ORANGE, GRAY, SUB, RULE, NET, HERE, COL, NAME, spines, arial, num, same_batch
from matplotlib.patches import Patch
from matplotlib.lines import Line2D

plt.rcParams["font.size"] = 16
OUT = os.path.join(HERE, "v7"); DARK = B.DARK


def save(fig, name):
    fig.savefig(os.path.join(OUT, name), dpi=300); plt.close(fig)


def bars():
    """第 7 页：无失效与失效 1–4 个电机的行驶成功率；误差线为各次训练的样本标准差（论文表 5-1）"""
    fig = plt.figure(figsize=(8.75, 4.1)); ax = fig.add_axes([.062, .1, .935, .79]); bw = .305
    mean, seeds = FD["main"]["mean"], FD["main"]["seeds"]
    for k in range(5):
        for j, (n, _, c) in enumerate(NET):
            x = k + (j - 1) * bw; m = float(mean[n][k]) * 100; v = seeds[n][k]; a = sum(v) / len(v)
            sd = (sum((q - a) ** 2 for q in v) / (len(v) - 1)) ** .5 * 100
            ax.bar(x, m, bw * .95, color=c, lw=0, zorder=3)
            ax.errorbar(x, m, yerr=sd, color=INK, lw=1, capsize=2.5, capthick=1, zorder=4)
            num(ax, x, m + sd + 1.2, "%.1f" % (m + 1e-9), 16, fontweight="bold" if n == "leg" and k else "normal"); top = m + sd
        if k in (2, 3):                                 # 与对称网络之差（百分点）
            y = top + 12.5; xs, xl = k, k + bw
            ax.plot([xs, xs, xl, xl], [y - 2, y, y, y - 2], color=ORANGE, lw=2.2, zorder=5)
            num(ax, (xs + xl) / 2, y + 1, u"+%d" % round(float(FD["relative"]["vs_sym"]["k%d" % k]["diff"]) * 100), 28, color=ORANGE, fontweight="bold")
    ax.set_xlim(-.5, 4.5); ax.set_ylim(0, 112); ax.set_yticks(range(0, 101, 20)); ax.set_xticks(range(5))
    ax.set_xticklabels([u"无失效"] + [u"失效 %d 个" % k for k in range(1, 5)], fontsize=18)
    ax.tick_params(axis="x", length=0, pad=6); ax.tick_params(axis="y", length=3); [t.set_fontname("Arial") for t in ax.get_yticklabels()]
    ax.grid(axis="y", color=RULE, lw=.8); ax.set_axisbelow(True); spines(ax, ("left", "bottom"))
    fig.text(.002, .955, u"行驶成功率 / %", va="center")
    fig.legend(handles=[Patch(color=c, label=t) for _, t, c in NET], loc="center right", bbox_to_anchor=(1.0, .955), ncol=3, frameon=False, fontsize=18, handlelength=.9, handleheight=.8, handletextpad=.4, columnspacing=1.4)
    save(fig, "b_bars.png")


def efficiency():
    """第 9 页：达到共享网络第 5000 次迭代的水平所需迭代次数（论文 5.4 节的倍数，共享网络 5000 次为 1）"""
    E = FD["efficiency"]["common"]; v = [float(E["k%d" % k]["at5000"][1]) for k in range(1, 5)]
    assert v == [3.6, 3.4, 3.5, 3.9]
    fig = plt.figure(figsize=(7.7, 3.72)); ax = fig.add_axes([.262, .01, .735, .98])
    y = [0, 1.35, 2.35, 3.35, 4.35]
    ax.barh(y, [1] + v, height=.72, color=[ORANGE] + [MAIN] * 4, lw=0, zorder=3)
    ax.plot([1, 1], [.36, 4.85], color=ORANGE, lw=2, ls=(0, (4, 3)), zorder=5)
    ax.text(1.07, 0, u"5000 次", va="center", fontsize=22, fontweight="bold", color=ORANGE)
    for a, b in zip(y[1:], v):
        ax.text(b + .07, a, u"约 %.1f 倍" % b, va="center", fontsize=22, fontweight="bold", color=MAIN)
    ax.set_xlim(0, 5.25); ax.set_ylim(4.95, -.5); ax.set_xticks([]); ax.set_yticks([]); spines(ax, ("left",))
    ax.text(-.08, 0, u"共享网络", ha="right", va="center", fontsize=18, fontweight="bold", color=ORANGE)
    for k, a in enumerate(y[1:]):
        ax.text(-.08, a, u"失效 %d 个" % (k + 1), ha="right", va="center", fontsize=18)
    f = lambda t: ax.transData.transform((0, t))[1] / fig.dpi / fig.get_figheight()
    fig.text(.012, (f(1.35) + f(4.35)) / 2, u"对\n称\n网\n络", va="center", ha="left", fontsize=18, fontweight="bold", color=MAIN, linespacing=1.25)
    fig.add_artist(Line2D([.062, .062], [f(1.0), f(4.7)], color=MAIN, lw=2.5))
    save(fig, "b_efficiency.png")


def ablation():
    """第 10 页①：只画论文给出的差值（5.5 节）"""
    d, e = FD["fair"]["leg_fair"], FD["ablation"]["leg_fix"]
    a = [float(d[k]["diff"]) * 100 for k in ("k2", "k3")]; b = [-float(e[k]["diff"]) * 100 for k in ("k2", "k3")]
    assert [round(q, 1) for q in a + b] == [4.0, 5.1, -4.8, -6.4]
    fig = plt.figure(figsize=(3.56, 3.38)); ax = fig.add_axes([.01, .02, .98, .96]); x = [0, .62, 1.75, 2.37]
    ax.bar(x, a + b, .54, color=[ORANGE] * 2 + ["#F2B48E"] * 2, lw=0, zorder=3); ax.axhline(0, color=INK, lw=1.2, zorder=4)
    for p, q in zip(x, a + b):
        num(ax, p, q + (.25 if q > 0 else -.25), ("%+.1f" % q).replace("-", u"−"), 22, va="bottom" if q > 0 else "top", fontweight="bold", color=ORANGE if q > 0 else INK)
        ax.text(p, -.3 if q > 0 else .3, u"%d 个" % (2 if p in (x[0], x[2]) else 3), ha="center", va="top" if q > 0 else "bottom", fontsize=16)
    ax.text(.31, 9.2, u"统一输入后\n仍高于对称网络", ha="center", va="center", fontsize=16, linespacing=1.3)
    ax.text(2.06, 3.75, u"取消前后换位\n成功率下降", ha="center", va="center", fontsize=16, linespacing=1.3)
    ax.set_xlim(-.55, 2.92); ax.set_ylim(-8.9, 11.1); ax.set_xticks([]); ax.set_yticks([]); spines(ax, ())
    save(fig, "b_ablation.png")


def detector():
    """第 10 页③：检测器闭环下较对称网络的提升"""
    d = FD["flag_checks"]["detector"]; v = [float(d[k]["diff"]) * 100 for k in ("k2", "k3")]
    fig = plt.figure(figsize=(3.56, 1.95)); ax = fig.add_axes([.01, .17, .98, .82])
    ax.bar([0, 1], v, .56, color=ORANGE, lw=0)
    for i, q in enumerate(v):
        num(ax, i, q + .25, "+%d" % round(q), 26, fontweight="bold", color=ORANGE)
    ax.set_xlim(-.7, 1.7); ax.set_ylim(0, 14.2); ax.set_yticks([]); ax.set_xticks([0, 1]); ax.set_xticklabels([u"失效 2 个", u"失效 3 个"], fontsize=16); ax.tick_params(length=0, pad=4); spines(ax, ("bottom",))
    save(fig, "b_detector.png")


def curve():
    """备 3 左：失效 3 个电机，完整学习曲线（0.5–2.35 万次，五个评测点）"""
    its, S = same_batch("k3"); x = [.5, 1, 1.45, 1.9, 2.35]
    assert [len(S[n][0]) for n in ("leg", "sym", "plain")] == [3, 3, 2]
    fig = plt.figure(figsize=(6.5, 3.55)); ax = fig.add_axes([.083, .195, .91, .665])
    for n in ("plain", "sym", "leg"):
        ax.plot(x, [v * 100 for v in S[n][1]], "-o", color=COL[n], lw=3.4 if n == "leg" else 2.8, ms=9 if n == "leg" else 7.5, mec="white", mew=1.3, zorder=3 + (n == "leg"))
    for n, a, b, h in (("leg", 1.2, 54.2, "center"), ("sym", 1.24, 42.8, "left"), ("plain", 1.62, 30.6, "left")):
        ax.text(a, b, NAME[n], fontsize=18, fontweight="bold", color=COL[n], ha=h, va="bottom" if n == "leg" else "top")
    ax.set_xlim(.4, 2.45); ax.set_ylim(20, 60); ax.set_xticks([.5, 1, 1.5, 2, 2.35]); ax.set_xticklabels(["0.5", "1.0", "1.5", "2.0", "2.35"]); ax.set_yticks([20, 30, 40, 50, 60])
    ax.tick_params(length=3); arial(ax); ax.grid(axis="y", color=RULE, lw=.8); ax.set_axisbelow(True); spines(ax, ("left", "bottom"))
    ax.set_xlabel(u"训练迭代次数 / 万次", labelpad=2); fig.text(.002, .95, u"行驶成功率 / %", va="center"); save(fig, "b_curve.png")


def delay():
    """备 3 右：失效标志延迟（论文图 5-5）"""
    t = [0, .04, .10, .20]; F = FD["flag_means"]; fig = plt.figure(figsize=(5.0, 3.55))
    for i, k in enumerate(("k2", "k3")):
        ax = fig.add_axes([.08 + i * .505, .195, .405, .6]); lo, hi = ((50, 90), (20, 60))[i]
        for n in ("plain", "sym", "leg"):
            ax.plot(t, [F[d][k][n] * 100 for d in ("d0", "d004", "d010", "d020")], "-o", color=COL[n], lw=3 if n == "leg" else 2.4, ms=7, mec="white", mew=1, zorder=3)
        ax.set_xlim(-.012, .215); ax.set_ylim(lo, hi); ax.set_yticks(range(lo, hi + 1, 10)); ax.set_xticks([0, .1, .2]); ax.set_xticklabels(["0", "0.1", "0.2"]); ax.tick_params(length=3, pad=3); arial(ax)
        ax.grid(axis="y", color=RULE, lw=.8); ax.set_axisbelow(True); spines(ax, ("left", "bottom")); ax.set_title(u"失效 %d 个" % (i + 2), fontsize=16, pad=6)
    fig.text(.54, .045, u"失效标志延迟 / s", ha="center", va="center"); fig.text(.002, .95, u"行驶成功率 / %", va="center"); save(fig, "b_delay.png")


if __name__ == "__main__":
    bars(); efficiency(); ablation(); detector(); curve(); delay()
