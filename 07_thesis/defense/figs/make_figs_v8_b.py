# -*- coding: utf-8 -*-
"""答辩 PPT 第 8 版第 8、10、11、12 页与备用 17 的数据图：1:1 放置，图中字号即页面字号（不小于 18 pt），300 dpi，输出 figs/v8/b_*.png。
数据：defense_fig_data.json；长训练曲线取数沿用 make_figs_v6_b.same_batch。用法：python make_figs_v8_b.py（Python 3.7）"""
import os
import make_figs_v6_b as V
from make_figs_v6_b import plt, B, FD, INK, MAIN, ORANGE, SUB, RULE, NET, HERE, COL, NAME, spines, arial, num, same_batch
from matplotlib.patches import Patch
from matplotlib.lines import Line2D

plt.rcParams["font.size"] = 18
OUT = os.path.join(HERE, "v8"); ORANGE2 = "#F2B48E"


def save(fig, name):
    fig.savefig(os.path.join(OUT, name), dpi=300); plt.close(fig)


def pp(d):
    return [float(d[k]) * 100 if not isinstance(d[k], dict) else float(d[k]["diff"]) * 100 for k in ("k2", "k3")]


def bars():
    """第 8 页：无失效与失效 1–4 个电机的行驶成功率；误差线为各次训练的样本标准差（论文表 5-1）"""
    fig = plt.figure(figsize=(9.95, 4.5)); ax = fig.add_axes([.06, .1, .935, .78]); bw = .305
    mean, seeds = FD["main"]["mean"], FD["main"]["seeds"]
    for k in range(5):
        for j, (n, _, c) in enumerate(NET):
            x = k + (j - 1) * bw; m = float(mean[n][k]) * 100; v = seeds[n][k]; a = sum(v) / len(v)
            sd = (sum((q - a) ** 2 for q in v) / (len(v) - 1)) ** .5 * 100
            ax.bar(x, m, bw * .95, color=c, lw=0, zorder=3)
            ax.errorbar(x, m, yerr=sd, color=INK, lw=1, capsize=2.5, capthick=1, zorder=4)
            num(ax, x, m + sd + 1.2, "%.1f" % (m + 1e-9), 18, fontweight="bold" if n == "leg" and k > 1 else "normal", color=INK if k > 1 else SUB); top = m + sd
        if k in (2, 3):                                 # 与对称网络之差（百分点）
            y = top + 13; xs, xl = k, k + bw
            ax.plot([xs, xs, xl, xl], [y - 2, y, y, y - 2], color=ORANGE, lw=2.6, zorder=5)
            num(ax, (xs + xl) / 2, y + 1, u"+%d" % round(float(FD["relative"]["vs_sym"]["k%d" % k]["diff"]) * 100), 36, color=ORANGE, fontweight="bold")
    ax.set_xlim(-.5, 4.5); ax.set_ylim(0, 115); ax.set_yticks(range(0, 101, 20)); ax.set_xticks(range(5))
    ax.set_xticklabels([u"无失效"] + [u"失效 %d 个" % k for k in range(1, 5)], fontsize=20)
    ax.tick_params(axis="x", length=0, pad=6); ax.tick_params(axis="y", length=3); [t.set_fontname("Arial") for t in ax.get_yticklabels()]
    ax.grid(axis="y", color=RULE, lw=.8); ax.set_axisbelow(True); spines(ax, ("left", "bottom"))
    fig.text(.002, .955, u"行驶成功率 / %", va="center")
    fig.legend(handles=[Patch(color=c, label=t) for _, t, c in NET], loc="center right", bbox_to_anchor=(1.0, .955), ncol=3, frameon=False, fontsize=20, handlelength=.9, handleheight=.8, handletextpad=.4, columnspacing=1.4)
    save(fig, "b_bars.png")


def efficiency():
    """第 10 页：达到共享网络第 5000 次迭代的水平所需迭代次数（论文 5.4 节的倍数，共享网络 5000 次为 1）"""
    E = FD["efficiency"]["common"]; v = [float(E["k%d" % k]["at5000"][1]) for k in range(1, 5)]
    assert v == [3.6, 3.4, 3.5, 3.9]
    fig = plt.figure(figsize=(10.4, 4.42)); ax = fig.add_axes([.235, .175, .755, .82])
    y = [0, 1.4, 2.4, 3.4, 4.4]
    ax.barh(y, [1] + v, height=.68, color=[ORANGE] + [MAIN] * 4, lw=0, zorder=3)
    ax.plot([1, 1], [.34, 4.9], color=ORANGE, lw=2.2, ls=(0, (4, 3)), zorder=5)
    ax.text(1.07, 0, u"5000 次迭代", va="center", fontsize=24, fontweight="bold", color=ORANGE)
    for a, b in zip(y[1:], v):
        ax.text(b + .07, a, u"约 %.1f 倍" % b, va="center", fontsize=24, fontweight="bold", color=MAIN)
    ax.set_xlim(0, 5.0); ax.set_ylim(4.95, -.5); ax.set_xticks(range(6)); ax.tick_params(axis="x", length=3, labelsize=18); [q.set_fontname("Arial") for q in ax.get_xticklabels()]; ax.set_yticks([]); spines(ax, ("left", "bottom"))
    ax.set_xlabel(u"所需训练迭代次数（以共享网络 5000 次为 1）", fontsize=18, labelpad=3)
    ax.text(-.08, 0, u"共享网络", ha="right", va="center", fontsize=22, fontweight="bold", color=ORANGE)
    for k, a in enumerate(y[1:]):
        ax.text(-.08, a, u"失效 %d 个" % (k + 1), ha="right", va="center", fontsize=20)
    f = lambda t: ax.transData.transform((0, t))[1] / fig.dpi / fig.get_figheight()
    fig.text(.012, (f(1.4) + f(4.4)) / 2, u"对\n称\n网\n络", va="center", ha="left", fontsize=22, fontweight="bold", color=MAIN, linespacing=1.25)
    fig.add_artist(Line2D([.062, .062], [f(1.06), f(4.74)], color=MAIN, lw=2.5))
    save(fig, "b_efficiency.png")


def ydiff(ax, lo, hi, st):
    ax.set_ylim(lo, hi); ax.set_yticks(range(st * -(-int(round(lo)) // st), int(hi) + 1, st)); ax.tick_params(axis="y", length=3); ax.set_xticks([])
    ax.set_yticklabels([str(int(q)).replace("-", u"−") for q in ax.get_yticks()]); [q.set_fontname("Arial") for q in ax.get_yticklabels()]
    ax.grid(axis="y", color=RULE, lw=.8); ax.set_axisbelow(True); spines(ax, ("left",)); ax.axhline(0, color=INK, lw=1.4, zorder=5)


def legend23(fig):
    fig.legend(handles=[Patch(color=c, label=t) for c, t in ((ORANGE2, u"失效 2 个电机"), (ORANGE, u"失效 3 个电机"))], loc="center right", bbox_to_anchor=(1.005, .96), ncol=2, frameon=False, fontsize=18, handlelength=.9, handleheight=.8, handletextpad=.4, columnspacing=1.1)


def checks():
    """第 12 页：三种条件下共享网络与对称网络的行驶成功率之差（论文表 5-2、表 5-5 与 5.6 节）"""
    G = [(u"更换评测集", u"测试集 244 类", pp(FD["test_set"]["compare"])), (u"更换仿真器", u"MuJoCo", pp(FD["mujoco"]["diff"])), (u"更换标志来源", u"检测器在线给出", pp(FD["flag_checks"]["detector"]))]
    assert [round(q) for g in G for q in g[2]] == [8, 13, 7, 9, 8, 11]
    fig = plt.figure(figsize=(8.3, 4.2)); ax = fig.add_axes([.06, .205, .935, .7]); bw = .34
    for i, (a, b, v) in enumerate(G):
        for j, q in enumerate(v):
            x = i + (j - .5) * (bw + .03)
            ax.bar(x, q, bw, color=(ORANGE2, ORANGE)[j], lw=0, zorder=3)
            num(ax, x, q + .2, "+%d" % round(q), 28, fontweight="bold", color=ORANGE if j else INK)
        ax.text(i, -.5, a, ha="center", va="top", fontsize=20, fontweight="bold", color=B.DARK)
        ax.text(i, -2.1, b, ha="center", va="top", fontsize=18)
    ax.set_xlim(-.5, 2.5); ydiff(ax, 0, 15.6, 5)
    fig.text(.002, .96, u"行驶成功率之差 / 百分点", va="center", fontsize=18); legend23(fig)
    save(fig, "b_checks.png")


def ablation():
    """第 11 页：论文 5.5 节给出的差值。左：共享网络减统一输入对称网络；右：无前后换位变体减共享网络"""
    a, b = pp(FD["fair"]["leg_fair"]), [-q for q in pp(FD["ablation"]["leg_fix"])]
    assert [round(q, 1) for q in a + b] == [4.0, 5.1, -4.8, -6.4]
    fig = plt.figure(figsize=(10.4, 4.22)); ax = fig.add_axes([.055, .01, .94, .895]); x = [0, .62, 1.9, 2.52]
    ax.bar(x, a + b, .54, color=[ORANGE2, ORANGE] * 2, lw=0, zorder=3)
    for p, q in zip(x, a + b):
        num(ax, p, q + (.2 if q > 0 else -.2), ("%+.1f" % q).replace("-", u"−"), 30, va="bottom" if q > 0 else "top", fontweight="bold", color=INK if p in (x[0], x[2]) else ORANGE)
    ax.text(.31, -.5, u"统一输入对照", ha="center", va="top", fontsize=22, fontweight="bold", color=B.DARK)
    ax.text(.31, -2.0, u"共享网络 − 统一输入对称网络", ha="center", va="top", fontsize=18)
    ax.text(2.21, 2.3, u"取消前后换位", ha="center", va="bottom", fontsize=22, fontweight="bold", color=B.DARK)
    ax.text(2.21, .8, u"无前后换位变体 − 共享网络", ha="center", va="bottom", fontsize=18)
    ax.set_xlim(-.5, 3.02); ydiff(ax, -8.4, 7.4, 2)
    fig.text(.002, .96, u"行驶成功率之差 / 百分点", va="center", fontsize=18); legend23(fig)
    save(fig, "b_ablation.png")


def lines(ax, x, get):
    for n in ("plain", "sym", "leg"):
        ax.plot(x, get(n), "-o", color=COL[n], lw=3.4 if n == "leg" else 2.8, ms=9 if n == "leg" else 7.5, mec="white", mew=1.3, zorder=3 + (n == "leg"))
    ax.set_ylim(0, 65); ax.set_yticks(range(0, 61, 20)); ax.tick_params(length=3); arial(ax); ax.grid(axis="y", color=RULE, lw=.8); ax.set_axisbelow(True); spines(ax, ("left", "bottom"))


def curve():
    """备用 17 左：失效 3 个电机，完整学习曲线（0.5–2.35 万次，五个评测点），纵轴自 0 起"""
    its, S = same_batch("k3"); x = [.5, 1, 1.45, 1.9, 2.35]
    assert [len(S[n][0]) for n in ("leg", "sym", "plain")] == [3, 3, 2]
    fig = plt.figure(figsize=(6.9, 3.95)); ax = fig.add_axes([.075, .185, .915, .705])
    lines(ax, x, lambda n: [v * 100 for v in S[n][1]])
    ax.set_xlim(0, 2.47); ax.set_xticks([0] + x); ax.set_xticklabels(["0", "0.5", "1.0", "1.45", "1.9", "2.35"]); arial(ax)
    for n, a, b in (("leg", .75, 53.5), ("sym", .78, 37.8), ("plain", .78, 25.5)):
        ax.text(a, b, NAME[n], fontsize=20, fontweight="bold", color=COL[n], ha="center" if n == "leg" else "left", va="bottom" if n == "leg" else "top")
    ax.set_xlabel(u"训练迭代次数 / 万次", labelpad=3); fig.text(.002, .955, u"行驶成功率 / %", va="center"); save(fig, "b_curve.png")


def delay():
    """备用 17 右：失效标志延迟，失效 3 个电机（论文图 5-5），纵轴自 0 起"""
    t = [0, .04, .10, .20]; F = FD["flag_means"]; fig = plt.figure(figsize=(5.0, 3.95)); ax = fig.add_axes([.105, .185, .87, .705])
    lines(ax, t, lambda n: [F[d]["k3"][n] * 100 for d in ("d0", "d004", "d010", "d020")])
    ax.set_xlim(-.008, .21); ax.set_xticks(t); ax.set_xticklabels(["0", "0.04", "0.10", "0.20"]); arial(ax)
    for n, a, b in (("leg", .15, 49.5), ("sym", .15, 35.2), ("plain", .15, 23.5)):
        ax.text(a, b, NAME[n], fontsize=20, fontweight="bold", color=COL[n], ha="center", va="bottom" if n == "leg" else "top")
    ax.set_xlabel(u"失效标志延迟 / s", labelpad=3); fig.text(.002, .955, u"行驶成功率 / %", va="center"); save(fig, "b_delay.png")


if __name__ == "__main__":
    bars(); efficiency(); checks(); ablation(); curve(); delay()
