# -*- coding: utf-8 -*-
"""答辩 PPT 第 6 版的数据图：按页面实际尺寸出图（1:1 放置，图中字号即页面字号，不小于 14 pt），300 dpi，输出 figs/v6/。
数据：defense_fig_data.json；图 split 的留出集类数取自论文表 3-2（ch3.md，表 c3-classes），运行时从源稿读出。
用法：python make_figs_v6.py（Python 3.7）"""
import io, json, os, re
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager as fm
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, "v6"); ROOT = os.path.normpath(os.path.join(HERE, "..", ".."))
FD = json.load(io.open(os.path.join(HERE, "defense_fig_data.json"), encoding="utf-8"))
INK, DARK, MAIN, ORANGE, RED, GRAY, SUB, RULE = "#1F2430", "#16296B", "#244094", "#E0661A", "#C8302B", "#8C9099", "#5A6170", "#DDE3EF"
MAIN2, MAIN3, REST = "#8FA3D1", "#C6D0E8", "#EEF0F4"
NET = [("plain", u"整机网络", GRAY), ("sym", u"对称网络", MAIN), ("leg", u"共享网络", ORANGE)]
plt.rcParams.update({"font.family": "sans-serif", "font.sans-serif": ["Microsoft YaHei"], "axes.unicode_minus": False, "font.size": 14, "text.color": INK,
                     "axes.labelcolor": INK, "xtick.color": INK, "ytick.color": INK, "axes.edgecolor": INK, "axes.linewidth": 1})
fm.findfont("Microsoft YaHei", fallback_to_default=False)


def spines(ax, keep):
    for s in ("top", "right", "left", "bottom"):
        ax.spines[s].set_visible(s in keep)


def save(fig, name):
    fig.savefig(os.path.join(OUT, name), dpi=300); plt.close(fig)


def table_classes():
    """论文表 3-2：每行 k, 组合数, 镜像类, 开发, 测试, 留出"""
    t = io.open(os.path.join(ROOT, "thesis_draft", "v5_filled", "ch3.md"), encoding="utf-8").read().split(u"{#tbl:c3-classes}")[1]
    rows = [[int(v) for v in m.groups()] for m in re.finditer(r"^\| ([1-4]) \| (\d+) \| (\d+) \| (\d+) \| (\d+) \| (\d+) \|", t, re.M)][:4]
    assert [r[1] for r in rows] == FD["combos"]["per_k"] and [r[3] for r in rows] == FD["combos"]["dev_per_k"] and sum(r[2] for r in rows) == FD["combos"]["classes_total"]
    return rows


def split():
    """第 5 页：各失效电机数的镜像类在评测集中的分布"""
    fig = plt.figure(figsize=(4.10, 2.2)); ax = fig.add_axes([.105, .03, .885, .82])
    for i, (k, _, n, a, b, c) in enumerate(table_classes()):
        x = 0
        for v, col in ((a, MAIN), (b, MAIN2), (c, MAIN3), (n - a - b - c, REST)):
            if v:
                ax.barh(i, v, left=x, height=.66, color=col, edgecolor="white", lw=.8)
                if v >= 79 and col != REST:
                    ax.text(x + v / 2., i, str(v), ha="center", va="center", color="white" if col == MAIN else INK)
                x += v
        ax.text(n + 12, i, u"共 %d 类" % n, ha="left", va="center") if k < 4 else ax.text(n - 14, i, u"共 %d 类" % n, ha="right", va="center")
    ax.set_ylim(3.55, -.5); ax.set_xlim(0, 935); ax.set_yticks(range(4)); ax.set_yticklabels(["1", "2", "3", "4"]); ax.set_xticks([])
    ax.tick_params(length=0, pad=5); spines(ax, ("left",))
    fig.text(0, .927, u"失效数", va="center", ha="left")
    x = .20
    for t, col, w in ((u"开发集", MAIN, .215), (u"测试集", MAIN2, .215), (u"留出集", MAIN3, .215), (u"其余", REST, .2)):
        fig.patches.append(plt.Rectangle((x, .895), .035, .07, transform=fig.transFigure, fc=col, ec=GRAY if col == REST else "none", lw=.6))
        fig.text(x + .045, .927, t, va="center"); x += w
    save(fig, "split.png")


def bars():
    """第 9 页：无失效与失效 1–4 个电机的行驶成功率；误差线为各次训练的样本标准差（与论文表 5-1 相同）"""
    fig = plt.figure(figsize=(7.6, 3.95)); ax = fig.add_axes([.075, .095, .92, .80]); bw = .295
    mean, seeds = FD["main"]["mean"], FD["main"]["seeds"]
    for k in range(5):
        top = 0
        for j, (n, _, c) in enumerate(NET):
            x = k + (j - 1) * bw; m = float(mean[n][k]) * 100; v = seeds[n][k]; a = sum(v) / len(v)
            sd = (sum((q - a) ** 2 for q in v) / (len(v) - 1)) ** .5 * 100
            ax.bar(x, m, bw * .94, color=c, lw=0, zorder=3)
            ax.errorbar(x, m, yerr=sd, color=INK, lw=1, capsize=2.5, capthick=1, zorder=4)
            ax.text(x, m + sd + 1.2, "%.1f" % (m + 1e-9), ha="center", va="bottom", fontsize=14, fontname="Arial", color=INK, fontweight="bold" if n == "leg" else "normal")
            top = max(top, m + sd)
        if k >= 2:                                      # 与对称网络之差
            y = top + 11.5; xs, xl = k, k + bw
            ax.plot([xs, xs, xl, xl], [y - 1.6, y, y, y - 1.6], color=ORANGE, lw=1.6, zorder=5)
            ax.text((xs + xl) / 2, y + 1, u"+%d" % round(float(FD["relative"]["vs_sym"]["k%d" % k]["diff"]) * 100), color=ORANGE, fontsize=18, fontname="Arial", fontweight="bold", ha="center", va="bottom")
    ax.set_xlim(-.5, 4.5); ax.set_ylim(0, 110); ax.set_yticks(range(0, 101, 20)); ax.set_xticks(range(5))
    ax.set_xticklabels([u"无失效"] + [u"失效 %d 个" % k for k in range(1, 5)], fontsize=16)
    ax.tick_params(axis="x", length=0, pad=6); ax.tick_params(axis="y", length=3); [t.set_fontname("Arial") for t in ax.get_yticklabels()]; ax.grid(axis="y", color=RULE, lw=.8, zorder=0); ax.set_axisbelow(True)
    spines(ax, ("left", "bottom"))
    fig.text(.004, .955, u"行驶成功率 / %", va="center", fontsize=14)
    x = .40
    for _, t, c in NET:
        fig.patches.append(plt.Rectangle((x, .935), .024, .042, transform=fig.transFigure, fc=c, lw=0)); fig.text(x + .032, .955, t, va="center", fontsize=16); x += .205
    save(fig, "bars.png")


def scatter():
    """第 9 页：357 类的逐类行驶成功率（横轴对称网络，纵轴共享网络）"""
    pts = FD["per_class"]["points"]; A = FD["per_class"]["by_k"]["all"]
    assert len(pts) == A["n"] == 357
    fig = plt.figure(figsize=(2.62, 2.42)); ax = fig.add_axes([.24, .235, .73, .73])
    ax.plot([0, 100], [0, 100], color=SUB, lw=1, ls=(0, (4, 3)), zorder=2)
    up = [p for p in pts if p[2] > p[1]]; dn = [p for p in pts if p[2] <= p[1]]
    print("scatter: 上方 %d，其余 %d（json gt_sym=%d）" % (len(up), len(dn), A["gt_sym"])); assert len(up) == A["gt_sym"]
    ax.scatter([p[1] * 100 for p in dn], [p[2] * 100 for p in dn], s=9, color=MAIN, alpha=.6, lw=0, zorder=3)
    ax.scatter([p[1] * 100 for p in up], [p[2] * 100 for p in up], s=9, color=ORANGE, alpha=.6, lw=0, zorder=3)
    ax.set_xlim(0, 100); ax.set_ylim(0, 100); ax.set_xticks([0, 50, 100]); ax.set_yticks([0, 50, 100]); ax.tick_params(length=3, pad=3)
    ax.get_xticklabels()[-1].set_ha("right"); [t.set_fontname("Arial") for t in ax.get_xticklabels() + ax.get_yticklabels()]; spines(ax, ("left", "bottom", "top", "right"))
    ax.set_xlabel(u"对称网络 / %", labelpad=2); ax.set_ylabel(u"共享网络 / %", labelpad=-5)
    save(fig, "scatter.png")


def cover():
    """封面右下的机器人渲染图：由静帧 S1 裁切"""
    im = Image.open(os.path.join(ROOT, "media", "isaac", "defense_v2", "S1_cover_1800x2000.png")).convert("RGB").crop((0, 700, 1800, 1500))
    im.save(os.path.join(OUT, "cover_robot.jpg"), quality=93)


if __name__ == "__main__":
    split(); bars(); scatter(); cover(); print(sorted(os.listdir(OUT)))
