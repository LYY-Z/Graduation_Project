# -*- coding: utf-8 -*-
"""答辩 PPT v5.1 的 matplotlib 图：按页面上的实际尺寸出图（1:1 放置，字号即幻灯片字号，不小于 18 磅），300 dpi。
数据取自 defense_fig_data.json；第 10 页曲线按种子号从 longrun._source 指向的 T03_long_values.csv 取数，并与 json 的 efficiency.common 核对。
图内文字：中文微软雅黑，数字与西文 Arial（逐段拼排）。输出 figs/v5_1/*.png。用法：python make_defense_figs_v5_1.py（Python 3.7）"""
import csv, io, json, os, re
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.offsetbox import AnnotationBbox, DrawingArea, HPacker, TextArea
from matplotlib.patches import Circle, FancyArrow, FancyBboxPatch, Rectangle

HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, "v5_1")
if not os.path.isdir(OUT):
    os.makedirs(OUT)
FD = json.load(io.open(os.path.join(HERE, "defense_fig_data.json"), encoding="utf-8"))
T03 = os.path.normpath(os.path.join(HERE, "..", "..", "..", "05_experiments", "final_results", "readout_2026-12-23d", "T03_long_values.csv"))
NAVY, ORANGE, BLUE, GRAY, AXIS = "#14213D", "#AD5400", "#3E6FA3", "#666C78", "#A9B2C0"
C = {"plain": GRAY, "sym": BLUE, "leg": ORANGE}
plt.rcParams.update({"font.sans-serif": ["Arial"], "font.family": "sans-serif", "axes.unicode_minus": False, "font.size": 18,
                     "text.color": NAVY, "axes.labelcolor": NAVY, "xtick.color": NAVY, "ytick.color": NAVY, "axes.edgecolor": AXIS})
CJK = u"[\u2e80-\u9fff\uff00-\uffef]+"


def mixed(ax, xy, text, size=18, color=NAVY, weight="normal", align=(.5, .5), coords="data", bg=None, z=8):
    """一行文字：汉字用微软雅黑，其余用 Arial；“→”画成箭头。align 为锚点在文字框内的相对位置"""
    kids = []
    for r in re.findall(u"→|" + CJK + u"|[^→\u2e80-\u9fff\uff00-\uffef]+", text):
        if r == u"→":
            d = DrawingArea(size * 1.5, size * .72, 0, 0)
            d.add_artist(FancyArrow(size * .1, size * .36, size * 1.3, 0, width=size * .1, head_width=size * .5, head_length=size * .5, length_includes_head=True, color=color, lw=0))
            kids.append(d)
        else:
            kids.append(TextArea(r, textprops=dict(family="Microsoft YaHei" if re.match(CJK, r) else "Arial", size=size, color=color, weight=weight)))
    ab = AnnotationBbox(HPacker(children=kids, align="baseline", pad=0, sep=0), xy, xycoords=coords, box_alignment=align, pad=.12 if bg else 0,
                        frameon=bg is not None, annotation_clip=False, bboxprops=dict(facecolor=bg, edgecolor="none") if bg else None, zorder=z)
    ax.add_artist(ab)


def same_batch(k):
    """五个评测点都有数据的种子的均值；返回 {网络: (种子号, [五个评测点的均值])}"""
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
    """第 10 页：失效 3 个电机，行驶成功率随迭代次数的变化（同批训练的均值）"""
    its, B = same_batch("k3"); E = FD["efficiency"]["common"]["k3"]
    assert B["leg"][0] == [2, 3, 4] and B["sym"][0] == [1, 3, 4], B
    lv = B["leg"][1][0]; ys = B["sym"][1]
    j = [i for i in range(4) if ys[i] < lv <= ys[i + 1]][0]
    cross = its[j] + (its[j + 1] - its[j]) * (lv - ys[j]) / (ys[j + 1] - ys[j])
    print("第 10 页核对：共享网络第 5000 次 %.4f（json %s）；对称网络插值 %.0f 次（json %d）；比值 %.2f（json %s）；整机网络种子 %s"
          % (lv, E["level"], cross, E["at5000"][0], cross / 5000, E["at5000"][1], B["plain"][0]))
    assert "%.3f" % lv == E["level"] and abs(cross - E["at5000"][0]) <= 50 and "%.1f" % (cross / 5000) == E["at5000"][1]
    for n in ("leg", "sym", "plain"):
        print("  ", n, B[n][0], ["%.4f" % a for a in B[n][1]])
    x = [0.5, 1.0, 1.45, 1.9, 2.35]; xs = E["at5000"][0] / 1e4; lv *= 100; y0 = 15
    fig, ax = plt.subplots(figsize=(7.75, 5.2), dpi=300); fig.subplots_adjust(.085, .15, .985, .895)
    for n in ("plain", "sym", "leg"):
        ax.plot(x, [v * 100 for v in B[n][1]], "-o", color=C[n], lw=4.5 if n == "leg" else 3.5, ms=11 if n == "leg" else 9, mec="white", mew=1.6, zorder=3 + (n == "leg"))
    ax.plot([.5, xs], [lv, lv], ls=(0, (4, 3)), color=NAVY, lw=2, zorder=2)
    for a in (.5, xs):
        ax.plot([a, a], [y0, lv], ls=(0, (4, 3)), color=NAVY, lw=2, zorder=2)
    ax.scatter([xs], [lv], s=230, facecolor="white", edgecolor=NAVY, lw=2.6, zorder=6)
    ax.scatter([.5], [lv], s=230, facecolor=ORANGE, edgecolor=NAVY, lw=2.6, zorder=6)
    ax.annotate("", xy=(xs - .02, 18.2), xytext=(.52, 18.2), arrowprops=dict(arrowstyle="-|>,head_width=.4,head_length=.8", color=NAVY, lw=2.4, shrinkA=0, shrinkB=0))
    mixed(ax, ((.5 + xs) / 2, 19.6), u"5000 次 → 约 %.2f 万次" % xs, 20, weight="bold", align=(.5, 0))
    mixed(ax, (1.45, 55.6), u"共享网络", 22, ORANGE, "bold", (.5, 0))
    mixed(ax, (1.2, 41.6), u"对称网络", 22, BLUE, "bold", (0, 1), bg="white")
    mixed(ax, (2.0, 31.8), u"整机网络", 22, GRAY, "bold", (.5, 1), bg="white")
    ax.set_xlim(.38, 2.5); ax.set_ylim(y0, 60); ax.set_xticks([.5, 1, 1.5, 2, 2.35]); ax.set_xticklabels(["0.5", "1.0", "1.5", "2.0", "2.35"])
    ax.set_yticks([20, 30, 40, 50]); ax.tick_params(length=0, pad=8); ax.set_axisbelow(True); ax.grid(axis="y", color="#E3E8EF", lw=1)
    for s in ("top", "right", "left"):
        ax.spines[s].set_visible(False)
    mixed(ax, (.535, .028), u"训练迭代次数 / 万次", 18, coords="figure fraction")
    mixed(ax, (.012, .955), u"行驶成功率 / %（失效 3 个电机）", 18, align=(0, .5), coords="figure fraction")
    fig.savefig(os.path.join(OUT, "curve.png")); plt.close(fig)


def strip():
    """备用页 1：与第 7 页同一画法的柱图（实心柱、深色常规体数值标签、无纵轴），另以圆点标出各次独立训练"""
    sd, mn = FD["main"]["seeds"], FD["main"]["mean"]
    fig = plt.figure(figsize=(12.13, 3.45), dpi=300); ax = fig.add_axes([.004, .145, .992, .845])
    bw = .26
    for k in range(1, 5):
        for j, n in enumerate(("plain", "sym", "leg")):
            x0 = k + (j - 1) * bw; m = float(mn[n][k]) * 100; v = [a * 100 for a in sd[n][k]]
            ax.add_patch(Rectangle((x0 - bw / 2, 0), bw, m, color=C[n], lw=0))
            ax.scatter([x0 + (i - (len(v) - 1) / 2.) * .052 for i in range(len(v))], v, s=70, facecolor="white", edgecolor=NAVY, lw=1.6, zorder=4)
            ax.text(x0, max(v + [m]) + 4.4, "%.1f" % (m + 1e-9), ha="center", va="bottom", fontsize=18, color=NAVY)
        mixed(ax, (k, -4.5), u"失效 %d 个" % k, 18, align=(.5, 1))
    ax.set_xlim(.5, 4.5); ax.set_ylim(0, 110); ax.set_xticks([]); ax.set_yticks([])
    for s in ("top", "right", "left"):
        ax.spines[s].set_visible(False)
    ax.spines["bottom"].set_color(GRAY); ax.spines["bottom"].set_linewidth(1)
    fig.savefig(os.path.join(OUT, "strip.png")); plt.close(fig)


def icons():
    """第 3 页四个图标：同一线宽的白色线条，无填充"""
    W = "white"; LW = 6
    kw = dict(color=W, lw=LW, solid_capstyle="round", solid_joinstyle="round")

    def rr(ax, x, y, w, h, r=6):
        ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0,rounding_size=%g" % r, fc="none", ec=W, lw=LW))

    def robot(ax):                                   # 俯视机器人，一条腿打叉表示失效
        rr(ax, 39, 24, 22, 52)
        for x, y in ((17, 68), (83, 68), (17, 32), (83, 32)):
            ax.plot([39 if x < 50 else 61, x + (9 if x < 50 else -9)], [y, y], **kw)
            if (x, y) == (83, 68):
                ax.plot([x - 7, x + 7], [y - 7, y + 7], **kw); ax.plot([x - 7, x + 7], [y + 7, y - 7], **kw)
            else:
                ax.add_patch(Circle((x, y), 9, fc="none", ec=W, lw=LW))

    def share(ax):                                   # 四条腿接到同一个网络
        for x in (14, 38, 62, 86):
            ax.add_patch(Circle((x, 78), 8, fc="none", ec=W, lw=LW)); ax.plot([x, x, 50 + (x - 50) * .25], [70, 58, 40], **kw)
        rr(ax, 28, 16, 44, 24)

    def bars(ax):                                    # 三根柱
        ax.plot([10, 90], [18, 18], **kw)
        for x, h in ((18, 26), (41, 42), (64, 62)):
            ax.plot([x, x, x + 18, x + 18], [18, 18 + h, 18 + h, 18], **kw)

    def sims(ax):                                    # 两个仿真器窗口
        ax.plot([34, 12, 12, 62, 62], [46, 46, 80, 80, 62], **kw)
        rr(ax, 38, 20, 50, 36, 4)
    for n, f in (("icon1", robot), ("icon2", share), ("icon3", bars), ("icon4", sims)):
        fig = plt.figure(figsize=(2, 2), dpi=256); ax = fig.add_axes([0, 0, 1, 1]); ax.set_xlim(0, 100); ax.set_ylim(0, 100); ax.axis("off")
        f(ax); fig.savefig(os.path.join(OUT, n + ".png"), transparent=True); plt.close(fig)


if __name__ == "__main__":
    curve(); strip(); icons(); print(sorted(os.listdir(OUT)))
