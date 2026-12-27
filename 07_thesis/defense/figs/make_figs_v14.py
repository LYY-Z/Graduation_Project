# -*- coding: utf-8 -*-
"""答辩 PPT 第 14 版配图，输出 figs/v14/。第 11 页的行驶成功率柱状图由 make_figs_v13.py 的 bars() 复制，
增加一行随机种子口径（论文表 5-1 注），坐标区下移；第 14 页两幅差值图写明相减的双方；第 18 页检测器图统一数字颜色。数据均不变，其余图沿用 figs/v13、v10。
用法：D:/sortware/Python/Install/python.exe make_figs_v14.py（Python 3.7）"""
import os
from make_figs_v6_b import plt, FD, INK, ORANGE, RULE, NET, HERE, spines, num
from matplotlib.patches import Patch

import make_figs_v13 as V
plt.rcParams["font.size"] = 16
OUT = os.path.join(HERE, "v14")
if not os.path.isdir(OUT):
    os.makedirs(OUT)


def bars():
    """第 11 页（论文表 5-1）：行驶成功率；误差线为各次训练的样本标准差"""
    fig = plt.figure(figsize=(8.3, 4.12)); ax = fig.add_axes([.064, .1, .933, .76]); bw = .305
    mean, seeds = FD["main"]["mean"], FD["main"]["seeds"]
    assert [len(seeds[n][2]) for n, _, _ in NET] == [3, 4, 4]                 # 整机、对称、共享网络的随机种子数
    for k in range(5):
        for j, (n, _, c) in enumerate(NET):
            x = k + (j - 1) * bw; m = float(mean[n][k]) * 100; v = seeds[n][k]; a = sum(v) / len(v)
            sd = (sum((q - a) ** 2 for q in v) / (len(v) - 1)) ** .5 * 100
            ax.bar(x, m, bw * .95, color=c, lw=0, zorder=3)
            ax.errorbar(x, m, yerr=sd, color=INK, lw=1, capsize=2.5, capthick=1, zorder=4)
            num(ax, x, m + sd + 1.2, "%.1f" % (m + 1e-9), 16, fontweight="bold" if n == "leg" and k else "normal"); top = m + sd
        if k in (2, 3):
            y = top + 13.5; xs, xl = k, k + bw
            ax.plot([xs, xs, xl, xl], [y - 2, y, y, y - 2], color=ORANGE, lw=2.2, zorder=5)
            num(ax, (xs + xl) / 2, y + 1, u"+%d" % round(float(FD["relative"]["vs_sym"]["k%d" % k]["diff"]) * 100), 26, color=ORANGE, fontweight="bold")
    ax.set_xlim(-.5, 4.5); ax.set_ylim(0, 112); ax.set_yticks(range(0, 101, 20)); ax.set_xticks(range(5))
    ax.set_xticklabels([u"无失效"] + [u"失效 %d 个" % k for k in range(1, 5)], fontsize=18)
    ax.tick_params(axis="x", length=0, pad=5); ax.tick_params(axis="y", length=3); [t.set_fontname("Arial") for t in ax.get_yticklabels()]
    ax.grid(axis="y", color=RULE, lw=.8); ax.set_axisbelow(True); spines(ax, ("left", "bottom"))
    fig.text(.002, .956, u"行驶成功率 / %", va="center")
    fig.text(.976, .876, u"均值 ± 标准差，随机种子 3–4 个", va="center", ha="right")
    fig.legend(handles=[Patch(color=c, label=t) for _, t, c in NET], loc="center right", bbox_to_anchor=(1.0, .956), ncol=3, frameon=False, fontsize=18, handlelength=.9, handleheight=.8, handletextpad=.4, columnspacing=1.4)
    fig.savefig(os.path.join(OUT, "b_bars.png"), dpi=300); plt.close(fig)


def ablation():
    """第 14 页：论文 5.5 节的差值"""
    V.OUT = OUT; a, b = V.pp(FD["fair"]["leg_fair"]), [-q for q in V.pp(FD["ablation"]["leg_fix"])]
    assert [round(q, 1) for q in a + b] == [4.0, 5.1, -4.8, -6.4]
    V.diff(a, "b_fair.png", (5.7, 1.92), unit=u"共享网络 −\n统一输入的\n对称网络\n（百分点）"); V.diff(b, "b_flip.png", (5.7, 1.92), unit=u"取消前后换位\n− 完整方法\n（百分点）")


def detector():
    """第 18 页中：检测器闭环下共享网络与对称网络之差（论文 5.6 节）"""
    v = V.pp(FD["flag_checks"]["detector"]); assert [round(q) for q in v] == [8, 11]
    fig = plt.figure(figsize=(2.6, 3.8)); ax = fig.add_axes([.01, .09, .98, .9]); ax.bar([0, 1], v, .5, color=[V.ORANGE2, ORANGE], lw=0)
    for i, q in enumerate(v):
        num(ax, i, q + .25, "+%d" % round(q), 28, fontweight="bold", color=ORANGE)
    ax.text(.5, 14.4, u"共享网络减去对称网络\n（百分点）", ha="center", va="center", fontsize=16, linespacing=1.3); ax.set_xlim(-.55, 1.55); ax.set_ylim(0, 15.6); ax.set_yticks([]); ax.set_xticks([0, 1]); ax.set_xticklabels([u"失效 2 个", u"失效 3 个"], fontsize=16); ax.tick_params(length=0, pad=4); spines(ax, ("bottom",))
    fig.savefig(os.path.join(OUT, "b_detector_large.png"), dpi=300); plt.close(fig)


if __name__ == "__main__":
    bars(); ablation(); detector()
