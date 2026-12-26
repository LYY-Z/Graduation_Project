# -*- coding: utf-8 -*-
"""答辩 PPT 第 9 版配图，输出 figs/v9/。1:1 放置，图中字号即页面字号（不小于 16 pt），300 dpi。
a_fall_before/after：与第 8 版同一回合、同一素材（整机网络，失效电机 0、8、10），改裁为横幅；说明见 make_figs_v8_a.py。
b_*：数据取 defense_fig_data.json，绘法沿用 make_figs_v7_b.py。用法：D:/sortware/Python/Install/python.exe make_figs_v9.py（Python 3.7）"""
import os
import cv2
import numpy as np
from make_figs_v6_b import plt, B, FD, INK, MAIN, ORANGE, RULE, NET, HERE, spines, num
from matplotlib.patches import Patch
from matplotlib.lines import Line2D

plt.rcParams["font.size"] = 16
OUT = os.path.join(HERE, "v9"); ORANGE2 = "#F2B48E"; ISAAC = os.path.normpath(os.path.join(HERE, "..", "..", "media", "isaac", "defense_v2"))
if not os.path.isdir(OUT):
    os.makedirs(OUT)


def save(fig, name):
    fig.savefig(os.path.join(OUT, name), dpi=300); plt.close(fig)


def fall():
    W, H = 760, 486
    c = cv2.VideoCapture(os.path.join(ISAAC, "V2_k3opp.mp4")); c.set(cv2.CAP_PROP_POS_MSEC, 1700.); ok, f = c.read(); assert ok
    f = cv2.resize(f[:, :960], (1080, 720), interpolation=cv2.INTER_LANCZOS4)
    g = cv2.imdecode(np.fromfile(os.path.join(ISAAC, "V2_k3opp_phc_lastframe_clean_1280x720.png"), np.uint8), 1)
    for n, m, cx, cy in (("a_fall_before.png", f, 478, 365), ("a_fall_after.png", g, 700, 425)):
        x, y = cx - W // 2, cy - H // 2
        assert x >= 0 and y >= 75 and x + W <= m.shape[1] and y + H <= m.shape[0]
        cv2.imencode(".png", cv2.resize(m[y:y + H, x:x + W], (1140, 729), interpolation=cv2.INTER_LANCZOS4))[1].tofile(os.path.join(OUT, n))


def bars():
    """第 8 页：行驶成功率；误差线为各次训练的样本标准差（论文表 5-1）"""
    fig = plt.figure(figsize=(8.6, 3.58)); ax = fig.add_axes([.064, .115, .933, .765]); bw = .305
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
    """第 10 页：论文 5.4 节的倍数，共享网络 5000 次为 1"""
    E = FD["efficiency"]["common"]; v = [float(E["k%d" % k]["at5000"][1]) for k in range(1, 5)]
    assert v == [3.6, 3.4, 3.5, 3.9]
    fig = plt.figure(figsize=(7.7, 3.5)); ax = fig.add_axes([.262, .2, .73, .795]); y = [0, 1.3, 2.3, 3.3, 4.3]
    ax.barh(y, [1] + v, height=.7, color=[ORANGE] + [MAIN] * 4, lw=0, zorder=3)
    ax.plot([1, 1], [.35, 4.8], color=ORANGE, lw=2, ls=(0, (4, 3)), zorder=5)
    ax.text(1.07, 0, u"5000 次迭代", va="center", fontsize=20, fontweight="bold", color=ORANGE)
    for a, b in zip(y[1:], v):
        ax.text(b + .07, a, u"约 %.1f 倍" % b, va="center", fontsize=20, fontweight="bold", color=MAIN)
    ax.set_xlim(0, 5.1); ax.set_ylim(4.8, -.5); ax.set_xticks(range(6)); ax.tick_params(axis="x", length=3); [q.set_fontname("Arial") for q in ax.get_xticklabels()]; ax.set_yticks([]); spines(ax, ("left", "bottom"))
    ax.set_xlabel(u"所需训练迭代次数（以共享网络 5000 次为 1）", fontsize=16, labelpad=2)
    ax.text(-.08, 0, u"共享网络", ha="right", va="center", fontsize=18, fontweight="bold", color=ORANGE)
    for k, a in enumerate(y[1:]):
        ax.text(-.08, a, u"失效 %d 个" % (k + 1), ha="right", va="center", fontsize=18)
    f = lambda t: ax.transData.transform((0, t))[1] / fig.dpi / fig.get_figheight()
    fig.text(.012, (f(1.3) + f(4.3)) / 2, u"对\n称\n网\n络", va="center", ha="left", fontsize=18, fontweight="bold", color=MAIN, linespacing=1.2)
    fig.add_artist(Line2D([.062, .062], [f(.95), f(4.65)], color=MAIN, lw=2.5)); save(fig, "b_efficiency.png")


def pp(d):
    return [float(d[k]["diff"]) * 100 for k in ("k2", "k3")]


def ablation():
    """第 11 页左：论文 5.5 节的差值"""
    a, b = pp(FD["fair"]["leg_fair"]), [-q for q in pp(FD["ablation"]["leg_fix"])]
    assert [round(q, 1) for q in a + b] == [4.0, 5.1, -4.8, -6.4]
    fig = plt.figure(figsize=(3.64, 2.8)); ax = fig.add_axes([.005, .01, .99, .98]); x = [0, .62, 1.8, 2.42]
    ax.bar(x, a + b, .54, color=[ORANGE2, ORANGE] * 2, lw=0, zorder=3); ax.axhline(0, color=INK, lw=1.2, zorder=4)
    for i, (p, q) in enumerate(zip(x, a + b)):
        num(ax, p, q + (.25 if q > 0 else -.25), ("%+.1f" % q).replace("-", u"−"), 20, va="bottom" if q > 0 else "top", fontweight="bold", color=ORANGE if i % 2 else INK)
        ax.text(p, -.35 if q > 0 else .35, u"%d 个" % (2 + i % 2), ha="center", va="top" if q > 0 else "bottom", fontsize=16)
    ax.text(.31, 10.0, u"共享网络减去\n统一输入对称网络", ha="center", va="center", fontsize=16, linespacing=1.3)
    ax.text(2.18, 10.0, u"取消前后换位\n后的变化", ha="center", va="center", fontsize=16, linespacing=1.3)
    ax.set_xlim(-.6, 3.0); ax.set_ylim(-9.0, 12.0); ax.set_xticks([]); ax.set_yticks([]); spines(ax, ()); save(fig, "b_ablation.png")


def detector():
    """第 11 页右：检测器闭环下共享网络与对称网络之差"""
    v = pp(FD["flag_checks"]["detector"]); assert [round(q) for q in v] == [8, 11]
    fig = plt.figure(figsize=(3.64, 1.95)); ax = fig.add_axes([.01, .17, .98, .82])
    ax.bar([0, 1], v, .5, color=[ORANGE2, ORANGE], lw=0)
    for i, q in enumerate(v):
        num(ax, i, q + .25, "+%d" % round(q), 24, fontweight="bold", color=ORANGE if i else INK)
    ax.set_xlim(-.7, 1.7); ax.set_ylim(0, 14.2); ax.set_yticks([]); ax.set_xticks([0, 1]); ax.set_xticklabels([u"失效 2 个", u"失效 3 个"], fontsize=16); ax.tick_params(length=0, pad=4); spines(ax, ("bottom",)); save(fig, "b_detector.png")


def curve():
    """备用 16 两图：同 make_figs_v8_b 的 curve、delay，整机网络的标签改放在避开网格线处"""
    import make_figs_v8_b as E
    its, S = E.same_batch("k3"); x = [.5, 1, 1.45, 1.9, 2.35]
    fig = plt.figure(figsize=(6.9, 3.95)); ax = fig.add_axes([.075, .185, .915, .705])
    E.lines(ax, x, lambda n: [v * 100 for v in S[n][1]])
    ax.set_xlim(0, 2.47); ax.set_xticks([0] + x); ax.set_xticklabels(["0", "0.5", "1.0", "1.45", "1.9", "2.35"]); E.arial(ax)
    for n, a, b in (("leg", .75, 53.5), ("sym", .78, 37.8), ("plain", 1.9, 31.5)):
        ax.text(a, b, E.NAME[n], fontsize=20, fontweight="bold", color=E.COL[n], ha="left" if n == "sym" else "center", va="bottom" if n == "leg" else "top")
    ax.set_xlabel(u"训练迭代次数 / 万次", labelpad=3); fig.text(.002, .955, u"行驶成功率 / %", va="center"); save(fig, "b_curve.png")
    t = [0, .04, .10, .20]; F = FD["flag_means"]; fig = plt.figure(figsize=(5.0, 3.95)); ax = fig.add_axes([.105, .185, .87, .705])
    E.lines(ax, t, lambda n: [F[d]["k3"][n] * 100 for d in ("d0", "d004", "d010", "d020")])
    ax.set_xlim(-.008, .21); ax.set_xticks(t); ax.set_xticklabels(["0", "0.04", "0.10", "0.20"]); E.arial(ax)
    for n, a, b, va in (("leg", .15, 49.5, "bottom"), ("sym", .15, 35.2, "top"), ("plain", .065, 30.2, "bottom")):
        ax.text(a, b, E.NAME[n], fontsize=20, fontweight="bold", color=E.COL[n], ha="center", va=va)
    ax.set_xlabel(u"失效标志延迟 / s", labelpad=3); fig.text(.002, .955, u"行驶成功率 / %", va="center"); save(fig, "b_delay.png"); plt.rcParams["font.size"] = 16


if __name__ == "__main__":
    fall(); bars(); efficiency(); ablation(); detector(); curve()
