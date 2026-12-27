# -*- coding: utf-8 -*-
"""答辩 PPT 第 10 版配图，输出 figs/v10/。1:1 放置，图中字号即页面字号（不小于 16 pt），300 dpi。
由 make_figs_v9.py 复制，数据不变（defense_fig_data.json），只按第 10 版面板尺寸重排；失效前后画面仍用 figs/v9。
用法：D:/sortware/Python/Install/python.exe make_figs_v10.py（Python 3.7）"""
import os
from make_figs_v6_b import plt, B, FD, INK, MAIN, ORANGE, RULE, NET, HERE, spines, num
from matplotlib.patches import Patch
from matplotlib.lines import Line2D

plt.rcParams["font.size"] = 16
OUT = os.path.join(HERE, "v10"); ORANGE2 = "#F2B48E"
if not os.path.isdir(OUT):
    os.makedirs(OUT)


def save(fig, name):
    fig.savefig(os.path.join(OUT, name), dpi=300); plt.close(fig)


def bars():
    """第 10 页：行驶成功率；误差线为各次训练的样本标准差（论文表 5-1）"""
    fig = plt.figure(figsize=(8.6, 3.92)); ax = fig.add_axes([.064, .105, .933, .785]); bw = .305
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
    E = FD["efficiency"]["common"]; v = [float(E["k%d" % k]["at5000"][1]) for k in range(1, 5)]
    assert v == [3.6, 3.4, 3.5, 3.9]
    fig = plt.figure(figsize=(6.0, 3.84)); ax = fig.add_axes([.31, .175, .685, .82]); y = [0, 1.3, 2.3, 3.3, 4.3]
    ax.barh(y, [1] + v, height=.7, color=[ORANGE] + [MAIN] * 4, lw=0, zorder=3)
    ax.plot([1, 1], [.35, 4.8], color=ORANGE, lw=2, ls=(0, (4, 3)), zorder=5)
    ax.text(1.07, 0, u"5000 次迭代", va="center", fontsize=20, fontweight="bold", color=ORANGE)
    for a, b in zip(y[1:], v):
        ax.text(b + .07, a, u"约 %.1f 倍" % b, va="center", fontsize=20, fontweight="bold", color=MAIN)
    ax.set_xlim(0, 5.6); ax.set_ylim(4.8, -.5); ax.set_xticks(range(6)); ax.tick_params(axis="x", length=3); [q.set_fontname("Arial") for q in ax.get_xticklabels()]; ax.set_yticks([]); spines(ax, ("left", "bottom"))
    ax.set_xlabel(u"所需训练迭代（共享网络 5000 次为 1）", fontsize=16, labelpad=2)
    ax.text(-.08, 0, u"共享网络", ha="right", va="center", fontsize=18, fontweight="bold", color=ORANGE)
    for k, a in enumerate(y[1:]):
        ax.text(-.08, a, u"失效 %d 个" % (k + 1), ha="right", va="center", fontsize=18)
    f = lambda t: ax.transData.transform((0, t))[1] / fig.dpi / fig.get_figheight()
    fig.text(.012, (f(1.3) + f(4.3)) / 2, u"对\n称\n网\n络", va="center", ha="left", fontsize=18, fontweight="bold", color=MAIN, linespacing=1.2)
    fig.add_artist(Line2D([.075, .075], [f(.95), f(4.65)], color=MAIN, lw=2.5)); save(fig, "b_efficiency.png")


def pp(d):
    return [float(d[k]["diff"]) * 100 for k in ("k2", "k3")]


def ablation():
    """第 13 页左：论文 5.5 节的差值"""
    a, b = pp(FD["fair"]["leg_fair"]), [-q for q in pp(FD["ablation"]["leg_fix"])]
    assert [round(q, 1) for q in a + b] == [4.0, 5.1, -4.8, -6.4]
    fig = plt.figure(figsize=(5.6, 3.35)); ax = fig.add_axes([.005, .01, .99, .98]); x = [0, .85, 2.3, 3.15]
    ax.bar(x, a + b, .62, color=[ORANGE2, ORANGE] * 2, lw=0, zorder=3); ax.axhline(0, color=INK, lw=1.2, zorder=4)
    for i, (p, q) in enumerate(zip(x, a + b)):
        num(ax, p, q + (.2 if q > 0 else -.2), ("%+.1f" % q).replace("-", u"−"), 24, va="bottom" if q > 0 else "top", fontweight="bold", color=ORANGE if i % 2 else INK)
        ax.text(p, -.3 if q > 0 else .3, u"失效 %d 个" % (2 + i % 2), ha="center", va="top" if q > 0 else "bottom", fontsize=16)
    for c, s in ((.425, u"共享网络减去\n统一输入对称网络"), (2.725, u"共享网络取消\n前后换位后的变化")):
        ax.text(c, 8.9, s, ha="center", va="center", fontsize=18, linespacing=1.3)
    ax.set_xlim(-.5, 3.65); ax.set_ylim(-8.4, 10.6); ax.set_xticks([]); ax.set_yticks([]); spines(ax, ()); save(fig, "b_ablation.png")


def detector():
    """第 14 页中：检测器闭环下共享网络与对称网络之差"""
    v = pp(FD["flag_checks"]["detector"]); assert [round(q) for q in v] == [8, 11]
    fig = plt.figure(figsize=(2.6, 3.8)); ax = fig.add_axes([.01, .09, .98, .9])
    ax.bar([0, 1], v, .5, color=[ORANGE2, ORANGE], lw=0)
    for i, q in enumerate(v):
        num(ax, i, q + .25, "+%d" % round(q), 28, fontweight="bold", color=ORANGE if i else INK)
    ax.text(.5, 14.4, u"共享网络减去对称网络\n（百分点）", ha="center", va="center", fontsize=16, linespacing=1.3); ax.set_xlim(-.55, 1.55); ax.set_ylim(0, 15.6); ax.set_yticks([]); ax.set_xticks([0, 1]); ax.set_xticklabels([u"失效 2 个", u"失效 3 个"], fontsize=16); ax.tick_params(length=0, pad=4); spines(ax, ("bottom",)); save(fig, "b_detector.png")


def curve():
    """第 12 页右、第 14 页右：同 make_figs_v8_b 的 curve、delay，整机网络的标签改放在避开网格线处"""
    import make_figs_v8_b as E
    its, S = E.same_batch("k3"); x = [.5, 1, 1.45, 1.9, 2.35]
    fig = plt.figure(figsize=(5.53, 3.3)); ax = fig.add_axes([.09, .215, .885, .67])
    E.lines(ax, x, lambda n: [v * 100 for v in S[n][1]])
    ax.set_xlim(0, 2.47); ax.set_xticks([0] + x); ax.set_xticklabels(["0", "0.5", "1.0", "1.45", "1.9", "2.35"]); E.arial(ax)
    fig.legend(handles=[Patch(color=c, label=s) for _, s, c in NET], loc="center", bbox_to_anchor=(.535, .295), ncol=3, frameon=False, fontsize=16, handlelength=.8, handleheight=.7, handletextpad=.4, columnspacing=1.2)
    ax.set_xlabel(u"训练迭代次数 / 万次", labelpad=3); fig.text(.002, .955, u"行驶成功率 / %", va="center"); save(fig, "b_curve.png")
    t = [0, .04, .10, .20]; F = FD["flag_means"]; fig = plt.figure(figsize=(4.0, 3.8)); ax = fig.add_axes([.125, .185, .845, .71])
    E.lines(ax, t, lambda n: [F[d]["k3"][n] * 100 for d in ("d0", "d004", "d010", "d020")])
    ax.set_xlim(-.008, .21); ax.set_xticks(t); ax.set_xticklabels(["0", "0.04", "0.10", "0.20"]); E.arial(ax)
    for n, a, b, va in (("leg", .15, 49.5, "bottom"), ("sym", .15, 34.6, "top"), ("plain", .15, 19.2, "top")):
        ax.text(a, b, E.NAME[n], fontsize=20, fontweight="bold", color=E.COL[n], ha="center", va=va)
    ax.set_xlabel(u"失效标志延迟 / s", labelpad=3); fig.text(.002, .955, u"行驶成功率 / %", va="center"); save(fig, "b_delay.png"); plt.rcParams["font.size"] = 16


if __name__ == "__main__":
    bars(); efficiency(); ablation(); detector(); curve()
