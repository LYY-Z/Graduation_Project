# -*- coding: utf-8 -*-
"""Figures for the short survey report (2026-12-19).
All numbers come from 06_reports/2026-12-18_literature_and_motivation_full.CN.md
(sections noted next to each data block). Run: python make_figs.py
"""
import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Rectangle, Circle, Polygon, FancyArrowPatch
from matplotlib.font_manager import FontProperties
from matplotlib.lines import Line2D

HERE = os.path.dirname(os.path.abspath(__file__))
plt.rcParams["font.family"] = ["Microsoft YaHei"]
plt.rcParams["axes.unicode_minus"] = False
SYM = FontProperties(family="Segoe UI Symbol")

OURS = "#E07A1F"      # our work / leg-shared network (fixed everywhere)
NAVY = "#0B3C5D"
TEAL = "#1D7A8C"      # mirror-symmetric plain network
GREY = "#8A949E"      # plain network
INK = "#1F2933"
MUTED = "#5B6770"
TINT = "#EEF3F6"
LINE = "#D5DCE2"
RED = "#C0392B"       # fault / highlight
DPI = 200


def save(fig, name):
    fig.savefig(os.path.join(HERE, name + ".png"), dpi=DPI, facecolor="white")
    plt.close(fig)
    print("saved", name)


def box(ax, x, y, w, h, fc=TINT, ec=LINE, lw=1.2, r=0.02, ls="-", z=2):
    p = FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0,rounding_size=%g" % r,
                       fc=fc, ec=ec, lw=lw, ls=ls, zorder=z)
    ax.add_patch(p)
    return p


def arrow(ax, x1, y1, x2, y2, color=MUTED, lw=1.8, ms=14, z=3):
    ax.add_patch(FancyArrowPatch((x1, y1), (x2, y2), arrowstyle="-|>", mutation_scale=ms,
                                 color=color, lw=lw, zorder=z, shrinkA=0, shrinkB=0))


# ---------------------------------------------------------------- fig1
def fig1():
    fig = plt.figure(figsize=(14, 7.2))
    ax = fig.add_axes([0, 0, 1, 1]); ax.set_xlim(0, 14); ax.set_ylim(0, 7.2); ax.axis("off")
    # left panel: robot with 16 motors
    box(ax, 0.3, 0.06, 6.3, 6.84, fc="white", ec=LINE, r=0.1)
    ax.text(3.45, 6.55, "机器人：Go2-W，4 条腿 × 4 个电机 = 16 个电机", ha="center", fontsize=14, color=NAVY, weight="bold")
    # body
    box(ax, 2.55, 2.95, 1.8, 2.0, fc=NAVY, ec=NAVY, r=0.12)
    ax.text(3.45, 4.2, "机身", ha="center", color="white", fontsize=15, weight="bold")
    ax.text(3.45, 3.65, "前进方向", ha="center", color="#D6E4EC", fontsize=11)
    arrow(ax, 3.45, 3.3, 3.45, 4.0 - 0.0, color="#D6E4EC", lw=0, ms=1)
    ax.annotate("", xy=(3.45, 5.55), xytext=(3.45, 5.05), arrowprops=dict(arrowstyle="-|>", color=NAVY, lw=2))
    ax.text(3.45, 5.62, "前", ha="center", fontsize=12, color=NAVY)
    names = ["髋", "腿", "膝", "轮"]
    # fault example 0+10+13 : (type, leg) -> hip FL, knee RL, wheel FR
    faults = {(0, 0), (2, 2), (3, 1)}   # (type, leg)  leg: 0 FL,1 FR,2 RL,3 RR
    legs = {0: ("左前腿", -1, 1), 1: ("右前腿", 1, 1), 2: ("左后腿", -1, -1), 3: ("右后腿", 1, -1)}
    for leg, (nm, sx, sy) in legs.items():
        for t in range(4):
            # motors run outward along a diagonal-ish path: hip near body
            cx = 3.45 + sx * (1.35 + 0.0 * t) + sx * 0.0
            cx = 3.45 + sx * (1.55 + 0.62 * t) * 0.78
            cy = 3.95 + sy * (1.35 + 0.0) + (0.0)
            cy = 3.95 + sy * (1.02 + 0.28 * t)
            bad = (t, leg) in faults
            fc = RED if bad else (NAVY if t == 3 else TEAL)
            ax.add_patch(Circle((cx, cy), 0.27, fc=fc, ec="white", lw=1.5, zorder=4))
            ax.text(cx, cy - 0.01, names[t] if not bad else "×", ha="center", va="center",
                    color="white", fontsize=12 if not bad else 17, weight="bold", zorder=5)
        lx = 3.45 + sx * 2.35
        ly = 3.95 + sy * 2.25
        ax.text(lx, ly, nm, ha="center", va="center", fontsize=12.5, color=NAVY, weight="bold")
    # legend
    lg = [(TEAL, "关节电机（髋、大腿、膝）"), (NAVY, "轮电机"), (RED, "失效电机（示例：左前髋、左后膝、右前轮）")]
    for i, (c, tt) in enumerate(lg):
        ax.add_patch(Circle((0.7, 1.15 - i * 0.32), 0.1, fc=c, ec="white", zorder=4))
        ax.text(0.92, 1.15 - i * 0.32, tt, va="center", fontsize=11, color=INK)
    ax.text(0.6, 0.2 + 0.0, "失效 = 主动力矩变 0，关节仍可被外力带动，不是锁死", fontsize=10.5, color=MUTED, va="center")
    # right panel: four elements
    els = [
        ("问题", NAVY, ["行驶中第 5 秒，16 个电机里任意 1–4 个主动力矩变 0（共 2516 种）",
                      "失效位置已知（16 个失效标志）；要求继续按指令行驶", "仿真，平地，没有实机结果"]),
        ("动机", TEAL, ["M1 故障组合多，逐个练不过来", "M2 四条腿结构相同，想复用经验",
                      "M3 同样训练量下效果更好"]),
        ("方法", OURS, ["四条腿共用一套权重", "整机观测重排到每条腿的视角（右侧左右取反、后腿前后换位）",
                      "加 1 位前后标志；一个奖励、普通 PPO"]),
        ("检验方式", GREY, ["三种网络配平对比：普通 / 加左右对称 / 四腿共用", "两个种子；长训练到 23499 轮",
                        "留出未见故障组合的试探（运行中，结果待更新）"]),
    ]
    y0 = 6.9
    hh = 1.55
    for i, (t, c, ls_) in enumerate(els):
        y = y0 - (i + 1) * hh - i * 0.12
        box(ax, 7.0, y, 6.7, hh, fc=TINT, ec=TINT, r=0.06)
        box(ax, 7.0, y, 1.35, hh, fc=c, ec=c, r=0.06)
        ax.text(7.675, y + hh / 2, t, ha="center", va="center", color="white", fontsize=15, weight="bold")
        for j, s in enumerate(ls_):
            ax.text(8.5, y + hh - 0.33 - j * 0.42, "· " + s, fontsize=11, color=INK, va="center")
    save(fig, "fig1_elements")


# ---------------------------------------------------------------- fig2
def fig2():
    fig = plt.figure(figsize=(14, 7.4))
    ax = fig.add_axes([0, 0, 1, 1]); ax.set_xlim(0, 14); ax.set_ylim(0, 7.4); ax.axis("off")
    # left: plain network
    box(ax, 0.3, 0.3, 4.3, 6.8, fc="white", ec=LINE, r=0.1)
    ax.text(2.45, 6.7, "普通网络", ha="center", fontsize=16, color=GREY, weight="bold")
    box(ax, 0.6, 4.7, 3.7, 1.15, fc=TINT, ec=GREY)
    ax.text(2.45, 5.28, "整机观测 53 维\n+ 隐变量 8 维", ha="center", va="center", fontsize=12.5, color=INK)
    arrow(ax, 2.45, 4.7, 2.45, 4.15, color=GREY)
    box(ax, 0.6, 2.95, 3.7, 1.2, fc=GREY, ec=GREY)
    ax.text(2.45, 3.55, "一个全连接网络（MLP）\n动作网络 198,032 参数", ha="center", va="center", fontsize=12.5, color="white", weight="bold")
    arrow(ax, 2.45, 2.95, 2.45, 2.4, color=GREY)
    box(ax, 0.6, 1.2, 3.7, 1.2, fc=TINT, ec=GREY)
    ax.text(2.45, 1.8, "一次输出 16 个电机指令\n（每步调用 1 次）", ha="center", va="center", fontsize=12.5, color=INK)
    ax.text(2.45, 0.62, "左腿坏、右腿坏当作互不相干的事", ha="center", fontsize=11, color=MUTED)
    # right: leg-shared
    box(ax, 4.9, 0.3, 8.8, 6.8, fc="white", ec=OURS, r=0.1, lw=1.8)
    ax.text(9.3, 6.7, "四腿共用网络（腿网络调用 4 次，同一套权重）", ha="center", fontsize=16, color=OURS, weight="bold")
    box(ax, 5.15, 5.25, 3.0, 1.0, fc=TINT, ec=OURS)
    ax.text(6.65, 5.75, "整机观测 53 维\n+ 条件 30 维（含 16 个失效标志）", ha="center", va="center", fontsize=11, color=INK)
    views = [("左前视角", "原顺序", ["左前", "右前", "左后", "右后"], "0"),
             ("右前视角", "左右镜像：左右方向的量取反", ["右前", "左前", "右后", "左后"], "0"),
             ("左后视角", "前后换位（只重排，不取反）", ["左后", "右后", "左前", "右前"], "1"),
             ("右后视角", "镜像 + 前后换位", ["右后", "左后", "右前", "左前"], "1")]
    ytop = 5.0
    for i, (nm, how, order, flag) in enumerate(views):
        y = 4.0 - i * 1.05
        box(ax, 5.15, y - 0.05, 3.0, 0.9, fc=TINT, ec=OURS)
        ax.text(5.25, y + 0.62, nm + "：" + how, fontsize=9.5, color=INK, va="center")
        for j, o in enumerate(order):
            ax.add_patch(Rectangle((5.25 + j * 0.62, y + 0.05), 0.58, 0.34, fc=OURS if j == 0 else "white", ec=OURS, lw=1, zorder=4))
            ax.text(5.25 + j * 0.62 + 0.29, y + 0.22, o, ha="center", va="center", fontsize=9.5, zorder=5,
                    color="white" if j == 0 else INK)
        ax.text(8.1, y + 0.22, "标志" + flag, ha="right", va="center", fontsize=9.5, color=MUTED)
        arrow(ax, 8.15, y + 0.4, 8.75, y + 0.4, color=OURS, lw=1.5, ms=11)
        arrow(ax, 10.75, y + 0.4, 11.3, y + 0.4, color=OURS, lw=1.5, ms=11)
    arrow(ax, 6.65, 5.25, 6.65, 4.95, color=OURS, lw=1.5, ms=11)
    # shared net block
    box(ax, 8.75, 0.95, 2.0, 4.05, fc=OURS, ec=OURS, r=0.06)
    ax.text(9.75, 3.0, "同一个\n腿网络\n\n隐藏层\n512-256-128\n\n动作网络\n208,260 参数", ha="center", va="center",
            fontsize=11.5, color="white", weight="bold")
    # outputs
    outs = ["左前腿 4 个电机", "右前腿 4 个电机", "左后腿 4 个电机", "右后腿 4 个电机"]
    for i, o in enumerate(outs):
        y = 4.0 - i * 1.05
        box(ax, 11.3, y - 0.05, 2.2, 0.9, fc=TINT, ec=OURS)
        ax.text(12.4, y + 0.4, o + "\n（髋、大腿、膝、轮）", ha="center", va="center", fontsize=9.8, color=INK)
    ax.text(9.3, 0.55, "观测内部顺序依次放：本腿、对侧腿、同侧另一条腿、对角腿；输出再放回各腿原位置（右侧髋符号翻回）",
            ha="center", fontsize=10.2, color=MUTED)
    save(fig, "fig2_networks")


# ---------------------------------------------------------------- fig3
def fig3():
    fig = plt.figure(figsize=(14, 7.2))
    ax = fig.add_axes([0, 0, 1, 1]); ax.set_xlim(0, 14); ax.set_ylim(0, 7.2); ax.axis("off")
    stages = [
        ("检索组", "5 个检索组 S1–S5 + 补搜 G1 + 2 个复核组 V1、V2 + 2 名审稿人独立补搜",
         "各查一个角度；用 arXiv、OpenAlex、Semantic Scholar 引用、OpenReview 搜索、网页"),
        ("候选论文", "各组卡片：S1 22 · S2 25 · S3 32 · S4 约 35 张（合计约 114，未去重）",
         "S5 另有引用记录 690 条、arXiv 去重 139 篇、OpenAlex 去重 116 篇"),
        ("逐篇判定打分", "30 篇按 0–3 分打分，分三层（0A.3）",
         "第一层 6 篇，第二层 16 篇，第三层 8 篇"),
        ("读过原文", "12-18 重开原文核对 23 篇；学生提供全文 PDF 9 份",
         "两项来自文档不同位置，未去重；NerveNet 只读到项目页"),
        ("第一层（最接近）", "6 篇：ReLimb、MASA、ROLT、Higher-Order、MASQ、MASH",
         "任一要素得 3 分即入第一层"),
    ]
    cols = [NAVY, "#2A5C80", TEAL, "#4F9AAE", OURS]
    wtop, wbot = 6.4, 2.0
    n = len(stages)
    H = 0.98
    gap = 0.1
    ytop = 7.1
    cx = 3.7
    for i, (t, a, b) in enumerate(stages):
        w1 = wtop - (wtop - wbot) * i / n
        w2 = wtop - (wtop - wbot) * (i + 1) / n
        y1 = ytop - i * (H + gap)
        y2 = y1 - H
        poly = Polygon([(cx - w1 / 2, y1), (cx + w1 / 2, y1), (cx + w2 / 2, y2), (cx - w2 / 2, y2)],
                       fc=cols[i], ec="white", lw=2, zorder=2)
        ax.add_patch(poly)
        ax.text(cx, (y1 + y2) / 2, t, ha="center", va="center", color="white", fontsize=14, weight="bold", zorder=3)
        ax.text(7.2, (y1 + y2) / 2 + 0.23, a, fontsize=11.5, color=INK, va="center", weight="bold")
        ax.text(7.2, (y1 + y2) / 2 - 0.23, b, fontsize=10.5, color=MUTED, va="center")
    ax.text(cx, 0.45, "漏斗宽度只表示层层缩小，不按比例", ha="center", fontsize=10.5, color=MUTED)
    # unsearched box
    box(ax, 7.1, 0.25, 6.7, 1.0, fc="#FDF2E6", ec=OURS, r=0.05)
    ax.text(7.3, 0.98, "还没查（4.8）：IEEE Xplore 站内检索 · 知网 / 万方 / 百度学术 · Google Scholar 引用列表",
            fontsize=10.8, color=INK, va="center")
    ax.text(7.3, 0.55, "Scopus / Web of Science · 两篇经典容错综述 · NerveNet 正文 · 除 MoE-FT 外的代码仓库",
            fontsize=10.8, color=INK, va="center")
    save(fig, "fig3_funnel")


# ---------------------------------------------------------------- fig4
# 0A.3 scores: name: (problem, motivation, method, test)
PAPERS = {
    "ReLimb": (3, 2, 1, 2), "MASA": (0, 3, 3, 2), "ROLT": (1, 3, 2, 1), "Higher-Order": (2, 0, 1, 3),
    "MASQ": (0, 3, 2, 1), "MASH": (0, 3, 2, 1),
    "JAT": (2, 2, 2, 1), "COMPOSER": (1, 2, 2, 2), "FT-CPG": (2, 2, 1, 1), "Sartoretti": (1, 2, 2, 1),
    "CAPABLE": (1, 2, 1, 2), "UMC": (2, 2, 0, 1), "Damage-Aware": (2, 1, 0, 2), "SGMA": (1, 2, 1, 1),
    "MoE-FT": (1, 2, 1, 1), "ARER": (1, 2, 0, 2), "AcL": (2, 2, 0, 0), "JHA": (2, 0, 0, 2),
    "MS-PPO": (1, 1, 1, 1), "DEFT": (1, 2, 0, 1), "Fault-Aware": (1, 2, 0, 1), "Saving the Limping": (1, 2, 0, 1),
    "Whitman": (0, 2, 2, 1), "MetaMorph": (0, 2, 2, 1), "Abdolhosseini": (0, 2, 1, 2), "Su": (0, 2, 1, 1),
    "Cully 2015": (1, 2, 0, 0), "Verhaegen": (1, 2, 0, 0), "Hakoda": (0, 0, 1, 2), "Matsuura": (2, 0, 0, 0),
}
TOTALS = {"ReLimb": 8, "MASA": 8, "ROLT": 7, "Higher-Order": 6, "MASQ": 6, "MASH": 6, "JAT": 7, "COMPOSER": 7,
          "FT-CPG": 6, "Sartoretti": 6, "CAPABLE": 6, "UMC": 5, "Damage-Aware": 5, "SGMA": 5, "MoE-FT": 5,
          "ARER": 5, "AcL": 4, "JHA": 4, "MS-PPO": 4, "DEFT": 4, "Fault-Aware": 4, "Saving the Limping": 4,
          "Whitman": 5, "MetaMorph": 5, "Abdolhosseini": 5, "Su": 4, "Cully 2015": 3, "Verhaegen": 3,
          "Hakoda": 3, "Matsuura": 2}
for k, v in PAPERS.items():
    assert sum(v) == TOTALS[k], k


def fig4():
    # cell layout (deterministic spread = jitter)
    cells = {}
    for k, v in PAPERS.items():
        cells.setdefault((v[2], v[0]), []).append(k)
    pos = {}
    offs = {1: [(0, 0)], 2: [(-0.2, 0.0), (0.2, 0.0)],
            3: [(-0.22, 0.17), (0.22, 0.17), (0.0, -0.2)],
            4: [(-0.22, 0.2), (0.22, 0.2), (-0.22, -0.2), (0.22, -0.2)],
            5: [(-0.26, 0.22), (0.26, 0.22), (0.0, 0.0), (-0.26, -0.22), (0.26, -0.22)],
            6: [(-0.26, 0.22), (0.0, 0.22), (0.26, 0.22), (-0.26, -0.22), (0.0, -0.22), (0.26, -0.22)]}
    for c, names in cells.items():
        for nm, (dx, dy) in zip(names, offs[len(names)]):
            pos[nm] = (c[0] + dx, c[1] + dy)
    shade = {0: "#F2F4F6", 1: "#A9C8D6", 2: "#4F9AAE", 3: "#0B3C5D"}
    fig = plt.figure(figsize=(13, 8.4))
    ax = fig.add_axes([0.14, 0.12, 0.56, 0.84])
    ax.set_xlim(-0.55, 3.55); ax.set_ylim(-0.55, 3.55)
    for g in (-0.5, 0.5, 1.5, 2.5, 3.5):
        ax.axhline(g, color=LINE, lw=0.8, zorder=0); ax.axvline(g, color=LINE, lw=0.8, zorder=0)
    labelled = ["ReLimb", "MASA", "ROLT", "Higher-Order", "MASQ", "MASH", "JAT", "COMPOSER", "FT-CPG",
                "Sartoretti", "CAPABLE", "Damage-Aware"]
    for nm, (x, y) in pos.items():
        m = PAPERS[nm][1]
        ax.scatter([x], [y], s=210 if nm in labelled else 110, c=shade[m], edgecolors=NAVY,
                   linewidths=1.3 if nm in labelled else 0.8, zorder=3)
    ax.scatter([3], [3], s=900, marker="*", c=OURS, edgecolors="white", linewidths=1.5, zorder=4)
    ax.annotate("我们的研究\n(3, 3)", (3, 3), xytext=(2.45, 3.3), fontsize=12.5, color=OURS, weight="bold",
                ha="center", arrowprops=dict(arrowstyle="-", color=OURS, lw=1.2))
    # label offsets (dx, dy in data units), ha
    lab = {"ReLimb": (0.0, 0.28, "center"), "MASA": (-0.03, -0.3, "center"), "ROLT": (-0.26, 0.27, "right"),
           "Higher-Order": (-0.05, 0.3, "center"), "MASQ": (-0.45, -0.22, "right"), "MASH": (0.35, -0.3, "left"),
           "JAT": (0.3, 0.0, "left"), "COMPOSER": (0.32, 0.12, "left"), "FT-CPG": (0.3, -0.04, "left"),
           "Sartoretti": (0.34, -0.17, "left"), "CAPABLE": (-0.18, -0.3, "right"), "Damage-Aware": (-0.3, 0.3, "center")}
    for nm, (dx, dy, ha) in lab.items():
        x, y = pos[nm]
        ax.annotate(nm, (x, y), xytext=(x + dx, y + dy), fontsize=11.5, color=INK, ha=ha, va="center",
                    arrowprops=dict(arrowstyle="-", color=MUTED, lw=0.8, shrinkA=0, shrinkB=5), zorder=6)
    ax.set_xticks(range(4)); ax.set_yticks(range(4))
    ax.set_xticklabels(["0 不同", "1 部分思想", "2 只共享无重排", "3 共用+重排"], fontsize=11)
    ax.set_yticklabels(["0 无故障", "1 有故障\n中 0–2 点", "2 中三点", "3 四点全中"], fontsize=11)
    ax.set_xlabel("方法重合度（0–3，与我们的做法比）", fontsize=13, color=NAVY, labelpad=12)
    ax.set_ylabel("问题重合度（0–3，与我们的故障设置比）", fontsize=13, color=NAVY, labelpad=10)
    for s in ax.spines.values():
        s.set_color(LINE)
    ax.tick_params(length=0)
    # right side: legend + notes
    ax2 = fig.add_axes([0.72, 0.12, 0.27, 0.84]); ax2.axis("off"); ax2.set_xlim(0, 1); ax2.set_ylim(0, 1)
    ax2.text(0.0, 0.97, "点的颜色 = 动机重合度", fontsize=12.5, color=NAVY, weight="bold", va="top")
    lbl = ["0 不同", "1 只沾边", "2 论证形式相同\n对象或办法不同", "3 同类动机\n同类对象和办法"]
    for i in range(4):
        y = 0.88 - i * 0.075
        ax2.scatter([0.04], [y], s=170, c=shade[i], edgecolors=NAVY, linewidths=1)
        ax2.text(0.12, y, lbl[i].replace("\n", " "), fontsize=10, va="center", color=INK)
    ax2.scatter([0.04], [0.57], s=500, marker="*", c=OURS, edgecolors="white")
    ax2.text(0.12, 0.57, "我们（按定义放在 3, 3）", fontsize=10, va="center", color=INK)
    notes = ("图的读法\n"
             "· 共 30 篇，来自 0A.3 打分表。\n"
             "· 同一格里的点已错开，仅为看清；\n"
             "  点的位置没有别的含义。\n"
             "· 只标了 12 篇名字（第一层 6 篇 +\n"
             "  JAT 等 6 篇），其余在文档 0A.3。\n"
             "· 右上角只有我们，没有别的点；\n"
             "  最近的是 ReLimb（问题 3）\n"
             "  和 MASA（方法 3）。\n"
             "· 这些分数是调研作者的判断，\n"
             "  不是客观量；别人可能差一分。\n"
             "· 另有“检验”一项没画在图上。")
    ax2.text(0.0, 0.48, notes, fontsize=10.2, color=INK, va="top", linespacing=1.5)
    save(fig, "fig4_map")


# ---------------------------------------------------------------- fig5
COLS = ["ReLimb", "MASA", "ROLT", "Higher-Order", "MASQ", "MASH", "JAT", "COMPOSER", "FT-CPG", "Sartoretti",
        "CAPABLE", "UMC", "Damage-Aware", "SGMA", "MoE-FT", "ARER", "AcL", "JHA", "MS-PPO", "DEFT",
        "Fault-Aware", "Saving the Limping"]
ROWS = [
    ("B1 按腿共用权重", "✗ ✓ 部 部 ✓ 部 部 部 部 ✓ 部 ? ✗ ✗ ✗ ✗ ✗ ✗ 部 ✗ ✗ ✗"),
    ("B2 观测重排到每条腿", "✗ ✓ ✗ ✗ ✗ ✗ ✗ ✗ ✗ ✗ ✗ ✗ ✗ ✗ ✗ ✗ ✗ ✗ 部 ✗ ✗ ✗"),
    ("B3 利用左右对称", "✓ ✓ ✗ ✗ ✗ ✗ ✗ ✗ ✗ ✗ ✗ ✗ ✗ ✓ 部 ✗ ✗ ✗ ✓ ✗ ✗ ✗"),
    ("B4 轮足平台", "✓ " + "✗ " * 20 + "✗"),
    ("B5 电机完全失去力矩", "✓ ✗ 部 部 ✗ ✗ ✓ ✓ ✓ ✗ ✗ ✗ ✓ ? ? ✗ ✓ 部 ✓ ✗ ✗ ✗"),
    ("B6 行驶中发生", "✓ ✗ ? ✗ ✗ ✗ ? ✗ ? ✗ ? ✓ ✓ ? ? ? 部 ✗ ✗ ✗ ? ✓"),
    ("B7 同时坏 2 个以上", "✓ ✗ ✗ ✓ ✗ ✗ ✓ ✓ ✓ ✗ ✗ ✓ 部 ✗ ✓ ✓ ✓ ✓ ✗ ✓ ✓ 部"),
    ("B8 任意组合", "部 ✗ ✗ 部 ✗ ✗ 部 部 ✗ ✗ ✗ 部 部 ✗ ✗ 部 ✗ 部 ✗ 部 部 ✗"),
    ("B9 位置已知", "✓ ✗ ? ? ✗ ✗ 部 ? ? ✗ ✗ ? ✗ ? ✗ ✗ ? ✗ ✗ ✓ ✓ 部"),
    ("B10 与加对称的整机网络配平比较", "部 ✗ ✗ 部 ✗ ✗ ✗ ✗ ✗ ✗ ✗ ✗ ✗ ✗ ✗ ✗ ✗ ✗ 部 ✗ ✗ ✗"),
    ("B11 长训练曲线（练足后看差距）", "部 部 ? ? 部 ? ? ? ? ? ? ? ? 部 ? ? ? ? ? ? ? ?"),
    ("B12 未见组合留出测试", "部 ✗ 部 ✓ ✗ ✗ ? 部 ✗ ✗ 部 部 部 部 ✗ 部 ✗ ✗ ✗ 部 ? 部"),
    ("B13 真机", "✓ ✓ ✓ ✗ ✓ 部 ✓ ✗ ✓ ✓ ✓ ✗ ✓ ✓ 部 ✗ ✓ ✗ 部 ✓ 部 ✓"),
]
MATRIX = []
for nm, s in ROWS:
    toks = s.split()
    assert len(toks) == 22, (nm, len(toks))
    MATRIX.append(toks)


def fig5():
    nr, nc = len(ROWS), len(COLS)
    fig = plt.figure(figsize=(15.5, 10.8))
    ax = fig.add_axes([0.0, 0.0, 1.0, 1.0]); ax.set_xlim(0, 15.5); ax.set_ylim(0, 10.8); ax.axis("off")
    x0, cw = 3.6, 0.5
    y_top, rh = 8.4, 0.46
    colr = {"✓": TEAL, "部": "#A9D3DC", "✗": "#F2F4F6", "?": "#D5DCE2"}
    group_of = {0: "方法", 3: "问题", 9: "检验", 12: "真机"}
    # column headers
    for j, c in enumerate(COLS):
        ax.text(x0 + j * cw + cw / 2, y_top + 0.12, c, rotation=60, ha="left", va="bottom", fontsize=10.5,
                color=NAVY if j < 6 else INK, weight="bold" if j < 6 else "normal")
    ax.text(x0 - 0.1, y_top + 1.35, "第一层 →", ha="right", fontsize=10, color=MUTED)
    ax.add_patch(Rectangle((x0, y_top + 0.03), 6 * cw, 0.07, fc=NAVY, ec=NAVY))
    ax.text(x0 + 6 * cw + 0.08, y_top + 1.35, "第二层 →", ha="left", fontsize=10, color=MUTED)
    for i, (nm, _) in enumerate(ROWS):
        y = y_top - (i + 1) * rh
        ax.text(x0 - 0.12, y + rh / 2, nm, ha="right", va="center", fontsize=11.2, color=INK)
        for j in range(nc):
            t = MATRIX[i][j]
            ax.add_patch(Rectangle((x0 + j * cw, y), cw, rh, fc=colr[t], ec="white", lw=1.5))
            if t == "✓":
                ax.text(x0 + j * cw + cw / 2, y + rh / 2, "✓", ha="center", va="center", color="white",
                        fontproperties=FontProperties(family="Segoe UI Symbol", size=11, weight="bold"))
            elif t == "部":
                ax.text(x0 + j * cw + cw / 2, y + rh / 2, "部分", ha="center", va="center", color=NAVY, fontsize=7.6)
            elif t == "?":
                ax.text(x0 + j * cw + cw / 2, y + rh / 2, "?", ha="center", va="center", color=MUTED, fontsize=10)
        cnt = sum(1 for t in MATRIX[i] if t == "✓")
        ax.text(x0 + nc * cw + 0.25, y + rh / 2, str(cnt), ha="center", va="center", fontsize=11.5,
                color=RED if cnt <= 1 else INK, weight="bold")
    ax.text(x0 + nc * cw + 0.25, y_top - nr * rh - 0.3, "本行“有”\n的篇数", ha="center", va="top", fontsize=9.5, color=MUTED)
    # group labels at far left
    for i0, g in group_of.items():
        ax.text(0.25, y_top - (i0 + 0.5) * rh - 0.0, g, fontsize=11, color=MUTED, rotation=0, va="center")
    # highlights
    def row_y(i):
        return y_top - (i + 1) * rh
    # MASA column B1+B2
    ax.add_patch(Rectangle((x0 + 1 * cw, row_y(1)), cw, 2 * rh, fc="none", ec=RED, lw=2.6, zorder=6))
    # B5 & B7 pattern: ReLimb, JAT, COMPOSER, FT-CPG, AcL
    both = [j for j in range(nc) if MATRIX[4][j] == "✓" and MATRIX[6][j] == "✓"]
    assert [COLS[j] for j in both] == ["ReLimb", "JAT", "COMPOSER", "FT-CPG", "AcL"], both
    for j in both:
        ax.add_patch(Rectangle((x0 + j * cw, row_y(4)), cw, rh, fc="none", ec=OURS, lw=2.6, zorder=6))
        ax.add_patch(Rectangle((x0 + j * cw, row_y(6)), cw, rh, fc="none", ec=OURS, lw=2.6, zorder=6))
    # rows nobody has: B8, B10, B11
    for i in (7, 9, 10):
        ax.add_patch(Rectangle((x0 - 0.04, row_y(i)), nc * cw + 0.08, rh, fc="none", ec=RED, lw=2.0, ls="--", zorder=6))
    # explanation at bottom
    yb = y_top - (nr + 1) * rh - 0.1
    leg = [(TEAL, "原文有（深色）"), ("#A9D3DC", "部分（有一部分或对象不同）"), ("#F2F4F6", "没有（含不涉及）"), ("#D5DCE2", "？ 原文未说明或记录无")]
    xx = 0.4
    for c, t in leg:
        ax.add_patch(Rectangle((xx, yb), 0.3, 0.26, fc=c, ec=LINE))
        ax.text(xx + 0.4, yb + 0.13, t, fontsize=10.5, va="center", color=INK)
        xx += 3.55
    ax.text(0.4, yb - 0.5, "红色实框：同时具备“按腿共用权重 + 观测重排”的只有 MASA，而 MASA 不涉及故障。", fontsize=11, color=RED, va="center")
    ax.text(0.4, yb - 0.92, "橙色实框：同时具备“电机完全失去力矩 + 同时坏 2 个以上”的是 ReLimb、JAT、COMPOSER、FT-CPG、AcL，它们都没有前一组。",
            fontsize=11, color=OURS, va="center")
    ax.text(0.4, yb - 1.34, "红色虚线框：这三行没有任何一篇是“有”（任意组合、配平比较、长训练曲线）。“?”不等于原文肯定没有。",
            fontsize=11, color=RED, va="center")
    save(fig, "fig5_coverage")


# ---------------------------------------------------------------- fig6
MEANS = {('k2','普通网络'): '.619', ('k2','加左右对称的普通网络'): '.735', ('k2','四腿共用网络'): '.818',
         ('k3','普通网络'): '.299', ('k3','加左右对称的普通网络'): '.419', ('k3','四腿共用网络'): '.531'}


def fig6():
    # 6.5.1: (seed1, seed2) at 10000 (plain: 9999)
    data = {
        "k2": {"普通网络": (.611, .627), "加左右对称的普通网络": (.739, .732), "四腿共用网络": (.839, .798)},
        "k3": {"普通网络": (.284, .314), "加左右对称的普通网络": (.443, .394), "四腿共用网络": (.540, .523)},
    }
    colors = {"普通网络": GREY, "加左右对称的普通网络": TEAL, "四腿共用网络": OURS}
    fig = plt.figure(figsize=(11, 6.6))
    ax = fig.add_axes([0.08, 0.17, 0.9, 0.68])
    w = 0.25
    names = list(colors)
    for gi, k in enumerate(["k2", "k3"]):
        for ni, nm in enumerate(names):
            x = gi + (ni - 1) * (w + 0.04)
            s = data[k][nm]
            m = sum(s) / 2
            ax.bar(x, m, w, color=colors[nm], zorder=2, label=nm if gi == 0 else None)
            ax.scatter([x - 0.045, x + 0.045], s, s=46, c="white", edgecolors=INK, linewidths=1.2, zorder=4)
            ax.text(x, m + 0.085, MEANS[(k, nm)],
                    ha="center", fontsize=11.5, color=INK, weight="bold")
    # differences (mean LSC - mean MSYM)
    for gi, (k, d) in enumerate([("k2", "+0.083"), ("k3", "+0.113")]):
        ax.text(gi, 0.97 if gi == 0 else 0.67, "四腿共用 − 加左右对称：" + d, ha="center", fontsize=12, color=OURS, weight="bold")
    ax.set_xticks([0, 1]); ax.set_xticklabels(["坏 2 个电机（k2）", "坏 3 个电机（k3）"], fontsize=13)
    ax.set_ylim(0, 1.05); ax.set_ylabel("成功率", fontsize=13)
    ax.set_yticks([0, .2, .4, .6, .8, 1.0])
    ax.grid(axis="y", color=LINE, lw=0.8, zorder=0); ax.set_axisbelow(True)
    for s in ["top", "right"]:
        ax.spines[s].set_visible(False)
    h, l = ax.get_legend_handles_labels()
    h.append(Line2D([0], [0], marker="o", color="w", markerfacecolor="white", markeredgecolor=INK, markersize=8))
    l.append("单个种子（每种网络 2 个）")
    ax.legend(h, l, loc="lower center", ncol=4, fontsize=11, frameon=False, bbox_to_anchor=(0.5, 1.0))
    fig.text(0.08, 0.055, "第 10000 轮（普通网络取第 9999 轮）；柱高 = 两个种子的均值；开发集 357 类故障，仿真平地。\n"
             "成功率 = 故障后保持直立且沿指令方向的速度达到指令的一半以上；指令方向随机。8 个交叉配对（共用种子 − 对称网络种子）全为正。",
             fontsize=9.8, color=MUTED, va="center")
    save(fig, "fig6_bars10000")


# ---------------------------------------------------------------- fig7
def fig7():
    its = [5000, 10000, 14500, 19000, 23499]
    plain = {"k2": [.536, .611, .657, .687, .721], "k3": [.245, .286, .312, .345, .401]}
    msym = {"k2": [.691, .739, .746, .789, .813], "k3": [.362, .443, .454, .477, .530]}
    s1 = {"k2": [.792, .839, .852], "k3": [.505, .540, .579]}           # to 14499/14500 only
    s2 = {"k2": [.745, .798, .799, .823, .815], "k3": [.464, .523, .534, .554, .564]}
    gap = {"k2": {14500: "+0.053", 19000: "+0.034", 23499: "+0.002"}, "k3": {14500: "+0.080", 19000: "+0.077", 23499: "+0.034"}}
    fig, axs = plt.subplots(1, 2, figsize=(13, 7.2), sharex=True)
    fig.subplots_adjust(left=0.07, right=0.985, top=0.92, bottom=0.34, wspace=0.16)
    for ax, k, ttl in zip(axs, ["k2", "k3"], ["坏 2 个电机（k2）", "坏 3 个电机（k3）"]):
        ax.plot(its, plain[k], "-o", color=GREY, lw=2.4, ms=7, label="普通网络（种子 1）")
        ax.plot(its, msym[k], "-o", color=TEAL, lw=2.4, ms=7, label="加左右对称的普通网络（种子 1）")
        ax.plot(its[:3], s1[k], "-s", color=OURS, lw=2.4, ms=7, label="四腿共用 种子 1（只练到 14500 轮）")
        ax.plot(its, s2[k], "--^", color=OURS, lw=2.4, ms=7, mfc="white", label="四腿共用 种子 2")
        ax.set_title(ttl, fontsize=14, color=NAVY, weight="bold")
        ax.set_xticks(its); ax.set_xticklabels(["5000", "10000", "14500", "19000", "23499"], fontsize=11)
        ax.set_xlabel("训练轮数", fontsize=12.5)
        ax.grid(color=LINE, lw=0.8); ax.set_axisbelow(True)
        for s in ["top", "right"]:
            ax.spines[s].set_visible(False)
        ax.set_xlim(4200, 25200)
        # end labels
        yE = (msym[k][-1] + s2[k][-1]) / 2
        ax.annotate("共用种子 2 − 对称网络\n= %s（23499 轮）" % gap[k][23499], xy=(23499, s2[k][-1]), xytext=(15300, (0.93 if k == "k2" else 0.66)),
                    fontsize=10.2, color=INK, arrowprops=dict(arrowstyle="-", color=MUTED, lw=0.9))
        d1 = {"k2": "+0.106", "k3": "+0.125"}[k]
        ax.annotate("共用种子 1 − 对称网络\n= %s（14499 / 14500 轮）" % d1, xy=(14500, s1[k][2]), xytext=(5000, (0.93 if k == "k2" else 0.7)),
                    fontsize=10.2, color=INK, arrowprops=dict(arrowstyle="-", color=MUTED, lw=0.9))
    axs[0].set_ylabel("成功率", fontsize=13); axs[0].set_ylim(0.4, 1.0); axs[1].set_ylim(0.2, 0.75)
    h, l = axs[0].get_legend_handles_labels()
    fig.legend(h, l, loc="lower center", ncol=2, fontsize=11, frameon=False, bbox_to_anchor=(0.5, 0.075))
    fig.text(0.07, 0.03, "每种网络的长训练只有 1 次，且种子不同：普通网络和对称网络是种子 1；四腿共用有种子 1（到 14500 轮）和种子 2（到 23499 轮）。\n"
             "所以“差距只剩 +0.002 / +0.034”只是共用种子 2 对种子 1 的对称网络的一次读数，不能写成“追平”。开发集，仿真。",
             fontsize=10, color=MUTED, va="center")
    save(fig, "fig7_longrun")


# ---------------------------------------------------------------- fig8
def fig8():
    fig = plt.figure(figsize=(14, 7.6))
    ax = fig.add_axes([0, 0, 1, 1]); ax.set_xlim(0, 14); ax.set_ylim(0, 7.6); ax.axis("off")
    box(ax, 0.3, 6.35, 8.6, 0.95, fc=TINT, ec=LINE)
    ax.text(4.6, 6.83, "256 种三腿组合 = 4 × 4³（四选三条腿，每条腿一个失驱电机）；左右镜像在同一折",
            ha="center", va="center", fontsize=12.5, color=NAVY, weight="bold")
    # headers
    ax.text(2.0, 5.95, "折甲（128 种）", ha="center", fontsize=13, color=NAVY, weight="bold")
    ax.text(5.0, 5.95, "折乙（128 种）", ha="center", fontsize=13, color=NAVY, weight="bold")
    runs = [("aliA", "四腿共用网络（共享对齐）", "A", OURS), ("aliB", "四腿共用网络（共享对齐）", "B", OURS),
            ("msymA", "镜像整机（R18MSYM 原样）", "A", TEAL)]
    for i, (rn, desc, fold, c) in enumerate(runs):
        y = 4.55 - i * 1.55
        ax.text(0.3, y + 0.95, "%s：%s" % (rn, desc), fontsize=11.5, color=c, weight="bold")
        for fi, (fx, nm) in enumerate([(0.5, "A"), (3.5, "B")]):
            seen = (nm == fold)
            if seen:
                box(ax, fx, y - 0.1, 3.0, 0.95, fc=c, ec=c, r=0.05)
                ax.text(fx + 1.5, y + 0.375, "训练用（见过）\n单、双故障也照常练", ha="center", va="center", color="white", fontsize=11, weight="bold")
            else:
                box(ax, fx, y - 0.1, 3.0, 0.95, fc="white", ec=RED, lw=2.2, ls="--", r=0.05)
                ax.text(fx + 1.5, y + 0.375, "留出，只用来测试\n（未见的三腿搭配）", ha="center", va="center", color=RED, fontsize=11, weight="bold")
    ax.text(0.3, 0.55, "图中画第一批三个运行；第二批另三个（镜像整机练乙、共用不对齐练甲和乙）设置相同。六个训练都是种子 1，10000 轮。", fontsize=10.8, color=MUTED)
    ax.text(0.3, 0.2, "“未见”只指熟悉的电机以新的三腿搭配出现；不涉及新电机类型或新失效物理。", fontsize=10.8, color=MUTED)
    # right: reading rule + placeholder
    box(ax, 9.3, 3.2, 4.4, 4.1, fc="white", ec=LINE, r=0.06)
    ax.text(11.5, 7.0, "读法（看数据前已写定）", ha="center", fontsize=12.5, color=NAVY, weight="bold")
    rules = [("go", "共享网络的交叉缺口超过噪声界", TEAL), ("no-go", "三个统计量在两个集合上都不超界", GREY),
             ("undetermined", "其余情况", MUTED)]
    for i, (a, b, c) in enumerate(rules):
        y = 6.2 - i * 0.95
        box(ax, 9.5, y - 0.3, 1.55, 0.7, fc=c, ec=c, r=0.05)
        ax.text(10.275, y + 0.05, a, ha="center", va="center", color="white", fontsize=11, weight="bold")
        ax.text(11.2, y + 0.05, b, va="center", fontsize=10.2, color=INK, wrap=True)
    ax.text(9.5, 3.5, "噪声界 = max(0.05, 2 × 全见参照的种子离散)", fontsize=10.2, color=MUTED)
    box(ax, 9.3, 0.3, 4.4, 2.6, fc="#FDF2E6", ec=OURS, lw=2.2, ls="--", r=0.06)
    ax.text(11.5, 2.05, "结果见图 9", ha="center", va="center", fontsize=26, color=OURS, weight="bold")
    ax.text(11.5, 1.3, "六个训练已跑完，判定：no-go。", ha="center", va="center", fontsize=11, color=INK)
    save(fig, "fig8_probe_design")


# ---------------------------------------------------------------- fig9
def fig9():
    # source: 05_experiments/capability_map/p34_results_2026-12-18/p34_read_batch1.txt, p34_read_batch2.txt ("all" set)
    nets = [("四腿共用+观测对齐", OURS, "+0.009", "0.050", [("留出乙", .605, .584), ("留出甲", .587, .591)]),
            ("普通网络+左右对称", TEAL, "+0.009", "0.065", [("留出乙", .498, .496), ("留出甲", .458, .441)]),
            ("四腿共用+观测不对齐", GREY, "+0.010", "0.050", [("留出乙", .457, .449), ("留出甲", .486, .474)])]
    fig = plt.figure(figsize=(12, 6.8))
    ax = fig.add_axes([0.07, 0.2, 0.91, 0.64])
    w = 0.34
    xt, xl = [], []
    for ni, (nm, c, d, b, groups) in enumerate(nets):
        for gi, (gl, seen, unseen) in enumerate(groups):
            x = ni * 3.0 + gi * 1.25
            ax.bar(x - w / 2 - 0.01, seen, w, color=c, zorder=2, label="见过的组合" if (ni == 0 and gi == 0) else None)
            ax.bar(x + w / 2 + 0.01, unseen, w, color="white", edgecolor=c, hatch="//", lw=1.6, zorder=2,
                   label="没见过的组合" if (ni == 0 and gi == 0) else None)
            ax.text(x - w / 2 - 0.01, seen + 0.015, "%.3f" % seen, ha="center", fontsize=10.5, color=INK)
            ax.text(x + w / 2 + 0.01, unseen + 0.015, "%.3f" % unseen, ha="center", fontsize=10.5, color=INK)
            xt.append(x); xl.append(gl)
        ax.text(ni * 3.0 + 0.625, 0.80, nm, ha="center", fontsize=12.5, color=c if c != GREY else MUTED, weight="bold")
        ax.text(ni * 3.0 + 0.625, 0.735, "见过 − 没见过（交叉设计）%s\n噪声界 %s：读不出差别" % (d, b),
                ha="center", va="center", fontsize=10.5, color=INK)
    ax.set_xticks(xt); ax.set_xticklabels(xl, fontsize=11.5)
    ax.set_ylim(0, 0.88); ax.set_ylabel("成功率（三腿组合，全部集合）", fontsize=12)
    ax.set_yticks([0, .2, .4, .6, .8])
    ax.grid(axis="y", color=LINE, lw=0.8, zorder=0); ax.set_axisbelow(True)
    for s_ in ["top", "right"]:
        ax.spines[s_].set_visible(False)
    ax.legend(loc="upper center", ncol=2, fontsize=11, frameon=False, bbox_to_anchor=(0.5, 1.13))
    fig.text(0.07, 0.085, "单次训练（种子 1，10000 轮）；四电机训练限制在 620 种；单、双电机故障训练时都见过。\n"
             "“留出乙”= 乙折（128 种）训练时没给；实心柱 = 训练见过的那一折。“见过 − 没见过”用两个互补训练交叉计算，抵消两折本身难度的差别。\n"
             "共用对齐比共用不对齐：没见过的组合上高 +0.126（单次训练之差，噪声约为单次的 1.4 倍）。",
             fontsize=9.8, color=MUTED, va="center")
    save(fig, "fig9_probe_result")


if __name__ == "__main__":
    for f in (fig1, fig2, fig3, fig4, fig5, fig6, fig7, fig8, fig9):
        f()
