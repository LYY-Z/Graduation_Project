# -*- coding: utf-8 -*-
"""答辩 PPT 第 13 版配图，输出 figs/v13/。1:1 放置，图中字号即页面字号（不小于 16 pt），300 dpi。
由 make_figs_v12.py 复制，只改画幅、差值图数字颜色和检测器图的纵轴标签，数据不变；其余图沿用 figs/v10、v9、v8。
用法：D:/sortware/Python/Install/python.exe make_figs_v13.py（Python 3.7）"""
import os
from make_figs_v6_b import plt, FD, INK, MAIN, ORANGE, RULE, NET, HERE, spines, num
from matplotlib.patches import Patch
from matplotlib.lines import Line2D
import make_figs_v8_b as E

plt.rcParams["font.size"] = 16
OUT = os.path.join(HERE, "v13"); ORANGE2 = "#F2B48E"
if not os.path.isdir(OUT):
    os.makedirs(OUT)


def save(fig, name):
    fig.savefig(os.path.join(OUT, name), dpi=300); plt.close(fig)


def pp(d):
    return [float(d[k]["diff"]) * 100 for k in ("k2", "k3")]


def diff(v, name, size, fmt="%+.1f", top=1.0, unit=u"行驶成功率之差\n（百分点）", rot=0):
    """差值柱状图：失效 2、3 个电机；正值向上，负值向下"""
    W, H = size; fig = plt.figure(figsize=size); neg = v[0] < 0; lab = .34 / H
    x0 = (.68 if rot else 1.62) / W
    ax = fig.add_axes([x0, .01 if neg else lab, .99 - x0, 1 - lab - .01]); m = max(abs(q) for q in v)
    ax.bar([0, 1], v, .5, color=[ORANGE2, ORANGE], lw=0); ax.axhline(0, color=INK, lw=1.4, zorder=4)
    for i, q in enumerate(v):
        num(ax, i, q + (-.03 if neg else .03) * m, (fmt % q).replace("-", u"−"), 26, va="top" if neg else "bottom", fontweight="bold", color=ORANGE)
    r = m * (1 + top * .44 / (H - .34 - .44)); ax.set_xlim(-.55, 1.55); ax.set_ylim(*((-r, 0) if neg else (0, r)))
    ax.set_yticks([]); ax.set_xticks([]); spines(ax, ())
    for i in (0, 1):
        ax.annotate(u"失效 %d 个" % (i + 2), (i, 0), xytext=(0, 5 if neg else -5), textcoords="offset points", ha="center", va="bottom" if neg else "top", fontsize=16, annotation_clip=False)
    for x, q in zip((.17, .41), unit.split("\n")) if rot else [(.78, unit)]:      # 竖排时两行分开放，行距可控
        fig.text(x / W, .5, q, rotation=rot, ha="center", va="center", fontsize=16, linespacing=1.2)
    save(fig, name)


def ablation():
    """第 13 页：论文 5.5 节的差值，左右两幅"""
    a, b = pp(FD["fair"]["leg_fair"]), [-q for q in pp(FD["ablation"]["leg_fix"])]
    assert [round(q, 1) for q in a + b] == [4.0, 5.1, -4.8, -6.4]
    diff(a, "b_fair.png", (5.7, 1.92)); diff(b, "b_flip.png", (5.7, 1.92))


def detector():
    """第 14 页右：检测器在线给出失效标志时，共享网络与对称网络之差（论文 5.6 节）"""
    v = pp(FD["flag_checks"]["detector"]); assert [round(q) for q in v] == [8, 11]
    diff(v, "b_detector.png", (3.0, 1.8), "%+.0f", rot=90)


def bars():
    """第 10 页（论文表 5-1）：行驶成功率；误差线为各次训练的样本标准差（论文表 5-1）"""
    fig = plt.figure(figsize=(8.3, 4.12)); ax = fig.add_axes([.064, .1, .933, .795]); bw = .305
    mean, seeds = FD["main"]["mean"], FD["main"]["seeds"]
    for k in range(5):
        for j, (n, _, c) in enumerate(NET):
            x = k + (j - 1) * bw; m = float(mean[n][k]) * 100; v = seeds[n][k]; a = sum(v) / len(v)
            sd = (sum((q - a) ** 2 for q in v) / (len(v) - 1)) ** .5 * 100
            ax.bar(x, m, bw * .95, color=c, lw=0, zorder=3)
            ax.errorbar(x, m, yerr=sd, color=INK, lw=1, capsize=2.5, capthick=1, zorder=4)
            num(ax, x, m + sd + 1.2, "%.1f" % (m + 1e-9), 16, fontweight="bold" if n == "leg" and k else "normal"); top = m + sd
        if k in (2, 3):
            y = top + 14.5; xs, xl = k, k + bw
            ax.plot([xs, xs, xl, xl], [y - 2, y, y, y - 2], color=ORANGE, lw=2.2, zorder=5)
            num(ax, (xs + xl) / 2, y + 1, u"+%d" % round(float(FD["relative"]["vs_sym"]["k%d" % k]["diff"]) * 100), 26, color=ORANGE, fontweight="bold")
    ax.set_xlim(-.5, 4.5); ax.set_ylim(0, 115); ax.set_yticks(range(0, 101, 20)); ax.set_xticks(range(5))
    ax.set_xticklabels([u"无失效"] + [u"失效 %d 个" % k for k in range(1, 5)], fontsize=18)
    ax.tick_params(axis="x", length=0, pad=5); ax.tick_params(axis="y", length=3); [t.set_fontname("Arial") for t in ax.get_yticklabels()]
    ax.grid(axis="y", color=RULE, lw=.8); ax.set_axisbelow(True); spines(ax, ("left", "bottom"))
    fig.text(.002, .952, u"行驶成功率 / %", va="center")
    fig.legend(handles=[Patch(color=c, label=t) for _, t, c in NET], loc="center right", bbox_to_anchor=(1.0, .952), ncol=3, frameon=False, fontsize=18, handlelength=.9, handleheight=.8, handletextpad=.4, columnspacing=1.4)
    save(fig, "b_bars.png")


def efficiency():
    """第 12 页左：论文 5.4 节的倍数，共享网络 5000 次为 1"""
    D = FD["efficiency"]["common"]; v = [float(D["k%d" % k]["at5000"][1]) for k in range(1, 5)]
    assert v == [3.6, 3.4, 3.5, 3.9]
    fig = plt.figure(figsize=(6.6, 4.12)); ax = fig.add_axes([.28, .165, .715, .83]); y = [0, 1.3, 2.3, 3.3, 4.3]
    ax.barh(y, [1] + v, height=.7, color=[ORANGE] + [MAIN] * 4, lw=0, zorder=3)
    ax.plot([1, 1], [.35, 4.8], color=ORANGE, lw=2, ls=(0, (4, 3)), zorder=5)
    ax.text(1.07, 0, u"5000 次迭代", va="center", fontsize=20, fontweight="bold", color=ORANGE)
    for a, b in zip(y[1:], v):
        ax.text(b + .07, a, u"约 %.1f 倍" % b, va="center", fontsize=20, fontweight="bold", color=MAIN)
    ax.set_xlim(0, 5.4); ax.set_ylim(4.8, -.5); ax.set_xticks(range(6)); ax.tick_params(axis="x", length=3); [q.set_fontname("Arial") for q in ax.get_xticklabels()]; ax.set_yticks([]); spines(ax, ("left", "bottom"))
    ax.set_xlabel(u"所需训练迭代次数（共享网络 5000 次为 1）", fontsize=16, labelpad=2)
    ax.text(-.08, 0, u"共享网络", ha="right", va="center", fontsize=18, fontweight="bold", color=ORANGE)
    for k, a in enumerate(y[1:]):
        ax.text(-.08, a, u"失效 %d 个" % (k + 1), ha="right", va="center", fontsize=18)
    f = lambda t: ax.transData.transform((0, t))[1] / fig.dpi / fig.get_figheight()
    fig.text(.012, (f(1.3) + f(4.3)) / 2, u"对\n称\n网\n络", va="center", ha="left", fontsize=18, fontweight="bold", color=MAIN, linespacing=1.2)
    fig.add_artist(Line2D([.072, .072], [f(.95), f(4.65)], color=MAIN, lw=2.5)); save(fig, "b_efficiency.png")


def curve():
    """第 12 页右：失效 3 个电机的学习曲线（五个评测点均有数据的各次训练均值）"""
    its, S = E.same_batch("k3"); x = [.5, 1, 1.45, 1.9, 2.35]
    print("curve seeds", [(n, S[n][0]) for n in ("leg", "sym", "plain")])
    fig = plt.figure(figsize=(4.93, 3.28)); ax = fig.add_axes([.1, .21, .885, .675])
    E.lines(ax, x, lambda n: [v * 100 for v in S[n][1]])
    ax.set_xlim(0, 2.5); ax.set_xticks([0] + x); ax.set_xticklabels(["0", "0.5", "1.0", "1.45", "1.9", "2.35"]); E.arial(ax)
    fig.legend(handles=[Patch(color=c, label=s) for _, s, c in NET], loc="center", bbox_to_anchor=(.545, .29), ncol=3, frameon=False, fontsize=16, handlelength=.8, handleheight=.7, handletextpad=.3, columnspacing=.8)
    ax.set_xlabel(u"训练迭代次数 / 万次", labelpad=3); fig.text(.002, .95, u"行驶成功率 / %", va="center"); save(fig, "b_curve.png")


if __name__ == "__main__":
    bars(); ablation(); detector(); efficiency(); curve()
