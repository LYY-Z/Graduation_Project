# -*- coding: utf-8 -*-
"""Figures for thesis chapters 3-5 (draft). Run: python make_ch345_figs.py  (writes PNGs next to this file).
Every number below is copied from the repository documents listed in SOURCES.md (same folder); nothing is computed
here except plot positions. Style adapted from 06_reports/figs_2026-12-19/make_figs.py (public repo, not modified).
"""
import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Rectangle, Circle, FancyArrowPatch
from matplotlib.lines import Line2D

HERE = os.path.dirname(os.path.abspath(__file__))
plt.rcParams["font.family"] = ["SimSun"]
plt.rcParams["axes.unicode_minus"] = False
plt.rcParams["mathtext.fontset"] = "stix"

S_C = "#D9822B"     # leg-shared network (aligned)
M_C = "#1D7A8C"     # mirror-averaged plain network
P_C = "#7F8A94"     # plain network
F_C = "#6B4C9A"     # leg-shared, not aligned
NAVY = "#0B3C5D"
INK = "#1F2933"
MUTED = "#55606A"
TINT = "#EEF3F6"
LINE = "#C9D2DA"
RED = "#B03A2E"
DPI = 220


def save(fig, name):
    fig.savefig(os.path.join(HERE, name + ".png"), dpi=DPI, facecolor="white")
    plt.close(fig)
    print("saved", name)


def box(ax, x, y, w, h, fc=TINT, ec=LINE, lw=1.2, r=0.03, ls="-", z=2):
    p = FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0,rounding_size=%g" % r, fc=fc, ec=ec, lw=lw, ls=ls, zorder=z)
    ax.add_patch(p)
    return p


def arrow(ax, x1, y1, x2, y2, color=MUTED, lw=1.5, ms=12, z=3):
    ax.add_patch(FancyArrowPatch((x1, y1), (x2, y2), arrowstyle="-|>", mutation_scale=ms, color=color, lw=lw, zorder=z,
                                 shrinkA=0, shrinkB=0))


def clean(ax):
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    ax.grid(axis="y", color=LINE, lw=0.7, zorder=0)
    ax.set_axisbelow(True)


# ------------------------------------------------------------------ 3-1 robot and motor numbering
def fig3_1():
    fig = plt.figure(figsize=(10.5, 6.2))
    ax = fig.add_axes([0, 0, 1, 1]); ax.set_xlim(0, 10.5); ax.set_ylim(-0.1, 6.2); ax.axis("off")
    cx, cy = 3.2, 3.15
    box(ax, cx - 0.85, cy - 1.0, 1.7, 2.0, fc=NAVY, ec=NAVY, r=0.1)
    ax.text(cx, cy + 0.15, "机身", ha="center", va="center", color="white", fontsize=14)
    ax.annotate("", xy=(cx, cy + 1.75), xytext=(cx, cy + 1.1), arrowprops=dict(arrowstyle="-|>", color=NAVY, lw=1.8))
    ax.text(cx, cy + 1.85, "前进方向", ha="center", fontsize=11, color=NAVY)
    tn = ["髋", "大腿", "膝", "轮"]
    legs = {0: ("左前 FL（腿号 0）", -1, 1), 1: ("右前 FR（腿号 1）", 1, 1), 2: ("左后 RL（腿号 2）", -1, -1),
            3: ("右后 RR（腿号 3）", 1, -1)}
    faults = {0, 10, 13}            # example used in the report figures: FL hip, RL knee, FR wheel
    for L, (nm, sx, sy) in legs.items():
        for T in range(4):
            a = T * 4 + L
            x = cx + sx * (1.25 + 0.55 * T)
            y = cy + sy * (0.75 + 0.2 * T)
            bad = a in faults
            fc = RED if bad else (NAVY if T == 3 else M_C)
            ax.add_patch(Circle((x, y), 0.25, fc=fc, ec="white", lw=1.4, zorder=4))
            ax.text(x, y, str(a), ha="center", va="center", color="white", fontsize=11, zorder=5)
            ax.text(x, y + sy * 0.38, tn[T], ha="center", va="center", fontsize=9, color=INK)
        ax.text(cx + sx * 2.35, cy + sy * 2.05, nm, ha="center", va="center", fontsize=11, color=NAVY)
    lg = [(M_C, "关节电机（髋、大腿、膝）"), (NAVY, "轮电机"), (RED, "失驱电机示例：{0, 10, 13}")]
    for i, (c, t) in enumerate(lg):
        ax.add_patch(Circle((0.45, 0.75 - i * 0.3), 0.09, fc=c, ec="white", zorder=4))
        ax.text(0.65, 0.75 - i * 0.3, t, va="center", fontsize=10, color=INK)
    # right: numbering rule
    box(ax, 6.5, 0.45, 3.75, 5.3, fc=TINT, ec=LINE, r=0.06)
    ax.text(8.375, 5.4, "电机编号规则", ha="center", fontsize=13, color=NAVY)
    rows = [("编号", "a = 类型 × 4 + 腿号"), ("类型", "0 髋、1 大腿、2 小腿（膝）、3 轮"), ("腿号", "0 FL、1 FR、2 RL、3 RR"),
            ("腿关节", "a = 0–11（12 个）"), ("轮", "a = 12–15（4 个）"), ("所属腿", "a mod 4"),
            ("左右镜像", "腿号 0 与 1、2 与 3 互换"), ("", "髋关节量取反"),
            ("失驱", "第 j 个电机输出力矩恒为 0，"), ("", "关节仍可被外力带动")]
    for i, (k, v) in enumerate(rows):
        y = 4.85 - i * 0.42
        ax.text(6.75, y, k, fontsize=10.5, color=MUTED, va="center")
        ax.text(7.75, y, v, fontsize=10.5, color=INK, va="center")
    save(fig, "fig3-1_robot_motors")


# ------------------------------------------------------------------ 3-2 combination space and split
def fig3_2():
    ks = ["k = 1", "k = 2", "k = 3", "k = 4"]
    combos = [16, 120, 560, 1820]
    classes = [8, 64, 280, 924]
    dev = [8, 49, 150, 150]
    test = [0, 15, 79, 150]
    hold = [0, 0, 51, 165]
    unused = [0, 0, 0, 459]
    fig = plt.figure(figsize=(10.5, 5.2))
    ax = fig.add_axes([0.13, 0.22, 0.6, 0.68])
    y = range(4)
    parts = [(dev, "开发集（357 类）", S_C), (test, "测试集（244 类，尚未使用）", M_C),
             (hold, "留出结构组（216 类，尚未使用）", "#A9C8D6"), (unused, "未分配（459 类）", "#E3E7EB")]
    left = [0, 0, 0, 0]
    for vals, lab, c in parts:
        ax.barh(list(y), vals, left=left, color=c, edgecolor="white", height=0.6, label=lab, zorder=2)
        for i, v in enumerate(vals):
            if v >= 40:
                ax.text(left[i] + v / 2, i, str(v), ha="center", va="center", fontsize=10,
                        color="white" if c in (S_C, M_C) else INK, zorder=3)
            elif v > 0:
                ax.text(left[i] + v + 6, i + 0.0, str(v), ha="left", va="center", fontsize=10, color=INK, zorder=3)
        left = [a + b for a, b in zip(left, vals)]
    ax.set_yticks(list(y)); ax.set_yticklabels(ks, fontsize=11)
    ax.invert_yaxis()
    ax.set_xlabel("左右镜像等价类数", fontsize=11)
    ax.set_xlim(0, 1000)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    ax.grid(axis="x", color=LINE, lw=0.7, zorder=0); ax.set_axisbelow(True)
    ax.legend(loc="lower center", bbox_to_anchor=(0.5, 1.0), ncol=2, fontsize=9.5, frameon=False)
    ax2 = fig.add_axes([0.76, 0.22, 0.22, 0.68]); ax2.axis("off"); ax2.set_xlim(0, 1); ax2.set_ylim(-0.5, 3.5)
    ax2.invert_yaxis()
    ax2.text(0.0, -0.75, "组合数 → 镜像类数", fontsize=10.5, color=NAVY)
    for i in range(4):
        ax2.text(0.0, i, "%d → %d" % (combos[i], classes[i]), fontsize=11, va="center", color=INK)
    ax2.text(0.0, 3.75, "合计 2516 → 1276", fontsize=11, color=INK, va="center")
    fig.text(0.13, 0.06, "各集合以左右镜像等价类为单位划分，每类只评测一个固定的代表组合；集合在实验开始前用固定随机种子一次抽定。",
             fontsize=9.5, color=MUTED)
    save(fig, "fig3-2_dataset_split")


# ------------------------------------------------------------------ 3-3 evaluation timeline
def fig3_3():
    fig = plt.figure(figsize=(10.5, 2.6))
    ax = fig.add_axes([0.04, 0.02, 0.92, 0.96]); ax.set_xlim(-0.3, 20.6); ax.set_ylim(-1.1, 1.75); ax.axis("off")
    ax.plot([0, 20], [0, 0], color=INK, lw=1.4)
    for t in range(0, 21, 5):
        ax.plot([t, t], [-0.08, 0.08], color=INK, lw=1.2)
        ax.text(t, -0.35, "%d s" % t, ha="center", fontsize=10, color=INK)
    ax.add_patch(Rectangle((0, 0.15), 5, 0.45, fc="#E3E7EB", ec="none"))
    ax.text(2.5, 0.375, "健康行驶", ha="center", va="center", fontsize=10.5, color=INK)
    ax.add_patch(Rectangle((6, 0.15), 13.98, 0.45, fc=S_C, ec="none", alpha=0.85))
    ax.text(13, 0.375, "速度判定窗：第 6 s（第 300 步）至回合末", ha="center", va="center", fontsize=10.5, color="white")
    ax.annotate("失驱发生\n第 5 s（第 250 步）", xy=(5, 0.0), xytext=(5, 1.25), ha="center", fontsize=10, color=RED,
                arrowprops=dict(arrowstyle="-|>", color=RED, lw=1.4))
    ax.annotate("直立检查\n约 19.96 s", xy=(19.96, 0.0), xytext=(18.4, 1.25), ha="center", fontsize=10, color=NAVY,
                arrowprops=dict(arrowstyle="-|>", color=NAVY, lw=1.2))
    ax.text(10, -0.85, "回合 20 s = 1000 个控制步（每步 0.02 s）；评测中速度指令在回合内不重采样", ha="center", fontsize=9.5,
            color=MUTED)
    save(fig, "fig3-3_eval_timeline")


# ------------------------------------------------------------------ 4-1 three policy structures
def fig4_1():
    fig = plt.figure(figsize=(13, 6.6))
    ax = fig.add_axes([0, 0, 1, 1]); ax.set_xlim(0, 13); ax.set_ylim(0, 6.6); ax.axis("off")

    def panel(x0, w, title, col):
        box(ax, x0, 0.25, w, 6.1, fc="white", ec=col, lw=1.6, r=0.08)
        ax.text(x0 + w / 2, 5.95, title, ha="center", fontsize=13, color=col)

    # (a) plain
    panel(0.2, 3.6, "（a）普通网络", P_C)
    box(ax, 0.45, 4.6, 3.1, 0.95, fc=TINT, ec=P_C)
    ax.text(2.0, 5.07, "观测 o（53 维）\n上下文 c（30 维）→ 编码器 → z（8 维）", ha="center", va="center", fontsize=10, color=INK)
    arrow(ax, 2.0, 4.6, 2.0, 4.15, color=P_C)
    box(ax, 0.45, 2.95, 3.1, 1.2, fc=P_C, ec=P_C)
    ax.text(2.0, 3.55, "MLP 61-512-256-128-16\n动作网络 198,032 参数", ha="center", va="center", fontsize=10.5, color="white")
    arrow(ax, 2.0, 2.95, 2.0, 2.5, color=P_C)
    box(ax, 0.45, 1.55, 3.1, 0.95, fc=TINT, ec=P_C)
    ax.text(2.0, 2.02, "16 个电机的动作均值\n每步调用 1 次", ha="center", va="center", fontsize=10, color=INK)
    ax.text(2.0, 0.85, "动作噪声：16 个独立参数", ha="center", fontsize=9.5, color=MUTED)

    # (b) mirror average
    panel(4.0, 3.9, "（b）对称普通网络", M_C)
    box(ax, 4.2, 4.6, 1.65, 0.95, fc=TINT, ec=M_C)
    ax.text(5.025, 5.07, "(o, c)", ha="center", va="center", fontsize=11, color=INK)
    box(ax, 6.05, 4.6, 1.65, 0.95, fc=TINT, ec=M_C)
    ax.text(6.875, 5.07, "(Mo, Mc)\n左右镜像", ha="center", va="center", fontsize=10, color=INK)
    for xx in (5.025, 6.875):
        arrow(ax, xx, 4.6, xx, 4.15, color=M_C)
    box(ax, 4.2, 2.95, 3.5, 1.2, fc=M_C, ec=M_C)
    ax.text(5.95, 3.55, "同一个普通网络 π\n（参数量与 (a) 相同）", ha="center", va="center", fontsize=10.5, color="white")
    arrow(ax, 5.025, 2.95, 5.025, 2.5, color=M_C); arrow(ax, 6.875, 2.95, 6.875, 2.5, color=M_C)
    box(ax, 4.2, 1.55, 3.5, 0.95, fc=TINT, ec=M_C)
    ax.text(5.95, 2.02, "μ = ½[π(o, c) + M π(Mo, Mc)]\n严格左右等变", ha="center", va="center", fontsize=10, color=INK)
    ax.text(5.95, 0.85, "前向计算 2 次；镜像关节对共用噪声参数", ha="center", fontsize=9.5, color=MUTED)

    # (c) leg shared
    panel(8.1, 4.7, "（c）四腿共用网络", S_C)
    box(ax, 8.3, 4.6, 4.3, 0.95, fc=TINT, ec=S_C)
    ax.text(10.45, 5.07, "观测 o（53 维）+ 上下文 c（30 维，直接输入）\n按腿重排为 4 个视角 + 前/后标志位", ha="center", va="center",
            fontsize=10, color=INK)
    names = ["FL", "FR", "RL", "RR"]
    for i, nm in enumerate(names):
        x = 8.45 + i * 1.05
        arrow(ax, x + 0.45, 4.6, x + 0.45, 4.15, color=S_C, lw=1.2, ms=10)
    box(ax, 8.3, 2.95, 4.3, 1.2, fc=S_C, ec=S_C)
    ax.text(10.45, 3.55, "同一个腿网络（4 次调用，权重共用）\nMLP 84-512-256-128-4，208,260 参数", ha="center", va="center",
            fontsize=10.5, color="white")
    for i, nm in enumerate(names):
        x = 8.45 + i * 1.05
        arrow(ax, x + 0.45, 2.95, x + 0.45, 2.5, color=S_C, lw=1.2, ms=10)
        box(ax, x, 1.55, 0.9, 0.95, fc=TINT, ec=S_C)
        ax.text(x + 0.45, 2.02, nm + "\n4 维", ha="center", va="center", fontsize=10, color=INK)
    ax.text(10.45, 0.85, "输出放回原位，右侧腿髋关节取反；噪声按关节类型 4 个参数", ha="center", fontsize=9.5, color=MUTED)
    save(fig, "fig4-1_three_policies")


# ------------------------------------------------------------------ 4-2 per-leg views (aligned vs not aligned)
def fig4_2():
    fig = plt.figure(figsize=(12, 5.6))
    ax = fig.add_axes([0, 0, 1, 1]); ax.set_xlim(0, 12); ax.set_ylim(0, 5.6); ax.axis("off")
    hdr = ["视角（本腿）", "变换", "槽位 1（本腿）", "槽位 2", "槽位 3", "槽位 4", "前/后标志"]
    xs = [0.3, 1.75, 4.0, 5.45, 6.9, 8.35, 9.9]
    ax.text(6.0, 5.25, "（a）观测对齐（本文的四腿共用网络）", ha="center", fontsize=12.5, color=S_C)
    for x, h in zip(xs, hdr):
        ax.text(x, 4.8, h, fontsize=10.5, color=NAVY)
    rows = [("FL", "恒等 I", ["FL", "FR", "RL", "RR"], "0"), ("FR", "左右镜像 M", ["FR", "FL", "RR", "RL"], "0"),
            ("RL", "前后换位 S", ["RL", "RR", "FL", "FR"], "1"), ("RR", "复合 SM", ["RR", "RL", "FR", "FL"], "1")]
    for i, (nm, tr, order, bit) in enumerate(rows):
        y = 4.35 - i * 0.5
        ax.text(xs[0] + 0.3, y, nm, fontsize=11, color=INK, va="center")
        ax.text(xs[1], y, tr, fontsize=10.5, color=INK, va="center")
        for j, o in enumerate(order):
            ax.add_patch(Rectangle((xs[2 + j], y - 0.19), 1.0, 0.38, fc=S_C if j == 0 else "white", ec=S_C, lw=1))
            ax.text(xs[2 + j] + 0.5, y, o, ha="center", va="center", fontsize=10.5, color="white" if j == 0 else INK)
        ax.text(xs[6] + 0.45, y, bit, fontsize=11, color=INK, va="center")
    ax.text(6.0, 2.15, "（b）不对齐的对照（后腿不做前后换位）", ha="center", fontsize=12.5, color=F_C)
    rows2 = [("RL", "恒等 I", ["FL", "FR", "RL", "RR"], "1"), ("RR", "左右镜像 M", ["FR", "FL", "RR", "RL"], "1")]
    for i, (nm, tr, order, bit) in enumerate(rows2):
        y = 1.65 - i * 0.5
        ax.text(xs[0] + 0.3, y, nm, fontsize=11, color=INK, va="center")
        ax.text(xs[1], y, tr, fontsize=10.5, color=INK, va="center")
        for j, o in enumerate(order):
            own = (o == nm)
            ax.add_patch(Rectangle((xs[2 + j], y - 0.19), 1.0, 0.38, fc=F_C if own else "white", ec=F_C, lw=1))
            ax.text(xs[2 + j] + 0.5, y, o, ha="center", va="center", fontsize=10.5, color="white" if own else INK)
        ax.text(xs[6] + 0.45, y, bit, fontsize=11, color=INK, va="center")
    ax.text(0.3, 0.35, "前腿两行与（a）相同。槽位指各类关节量内部的腿顺序；上下文中的 12 个关节零偏和 16 个失驱标志同步重排。"
            "着色格为本腿所在槽位。", fontsize=9.5, color=MUTED)
    save(fig, "fig4-2_leg_views")


# ------------------------------------------------------------------ 5-1 capability map
def fig5_1():
    ks = ["无失驱", "k = 1", "k = 2", "k = 3", "k = 4"]
    runs = [("普通网络 种子 1", P_C, "-o", [.968, .863, .611, .284, .105]),
            ("普通网络 种子 2", P_C, "--o", [.972, .865, .627, .314, .116]),
            ("对称普通网络 种子 1", M_C, "-s", [.979, .902, .739, .443, .181]),
            ("对称普通网络 种子 2", M_C, "--s", [.983, .897, .732, .394, .149]),
            ("四腿共用网络 种子 1", S_C, "-^", [.974, .945, .839, .540, .256]),
            ("四腿共用网络 种子 2", S_C, "--^", [.949, .918, .798, .523, .246])]
    fig = plt.figure(figsize=(9.5, 5.8))
    ax = fig.add_axes([0.1, 0.24, 0.86, 0.7])
    for nm, c, st, v in runs:
        mfc = c if st.startswith("-") and not st.startswith("--") else "white"
        ax.plot(range(5), v, st, color=c, lw=1.8, ms=6.5, mfc=mfc, label=nm, zorder=3)
    ax.set_xticks(range(5)); ax.set_xticklabels(ks, fontsize=11)
    ax.set_ylim(0, 1.02); ax.set_ylabel("成功率", fontsize=11.5)
    clean(ax)
    ax.legend(loc="lower left", fontsize=9.5, frameon=False, ncol=1)
    fig.text(0.1, 0.07, "开发集（357 类），第 10000 轮（普通网络取第 9999 轮）；每种网络 2 个种子，每个种子 1 次训练。\n"
             "各点为该失驱个数下各类成功率的平均；部署输入，失驱电机加被动阻力（c = 0.2 N·m·s/rad，F = 0.5 N·m）。",
             fontsize=9.3, color=MUTED, va="center")
    save(fig, "fig5-1_capability_map")


# ------------------------------------------------------------------ 5-2 two-seed bars at 10000
def fig5_2():
    data = {"k2": {"普通网络": (.611, .627), "对称普通网络": (.739, .732), "四腿共用网络": (.839, .798)},
            "k3": {"普通网络": (.284, .314), "对称普通网络": (.443, .394), "四腿共用网络": (.540, .523)}}
    means = {("k2", "普通网络"): "0.619", ("k2", "对称普通网络"): "0.735", ("k2", "四腿共用网络"): "0.818",
             ("k3", "普通网络"): "0.299", ("k3", "对称普通网络"): "0.419", ("k3", "四腿共用网络"): "0.531"}
    hgt = {k: {n: float(v) for (kk, n), v in means.items() if kk == k} for k in ("k2", "k3")}
    cols = {"普通网络": P_C, "对称普通网络": M_C, "四腿共用网络": S_C}
    fig = plt.figure(figsize=(9.5, 5.8))
    ax = fig.add_axes([0.1, 0.22, 0.86, 0.64])
    w = 0.25
    for gi, k in enumerate(["k2", "k3"]):
        for ni, nm in enumerate(cols):
            x = gi + (ni - 1) * (w + 0.04)
            ax.bar(x, hgt[k][nm], w, color=cols[nm], zorder=2, label=nm if gi == 0 else None)
            ax.scatter([x - 0.05, x + 0.05], data[k][nm], s=34, c="white", edgecolors=INK, linewidths=1.1, zorder=4)
            ax.text(x, max(data[k][nm]) + 0.03, means[(k, nm)], ha="center", fontsize=10.5, color=INK)
    ax.text(0, 0.95, "四腿共用 - 对称普通：+0.083", ha="center", fontsize=10.5, color=S_C)
    ax.text(1, 0.66, "四腿共用 - 对称普通：+0.113", ha="center", fontsize=10.5, color=S_C)
    ax.set_xticks([0, 1]); ax.set_xticklabels(["k = 2", "k = 3"], fontsize=11.5)
    ax.set_ylim(0, 1.02); ax.set_ylabel("成功率", fontsize=11.5)
    clean(ax)
    h, l = ax.get_legend_handles_labels()
    h.append(Line2D([0], [0], marker="o", color="w", markerfacecolor="white", markeredgecolor=INK, markersize=7))
    l.append("单个种子")
    ax.legend(h, l, loc="lower center", ncol=4, fontsize=10, frameon=False, bbox_to_anchor=(0.5, 1.0))
    fig.text(0.1, 0.07, "柱高为两个种子的均值，圆点为单个种子；第 10000 轮（普通网络取第 9999 轮），开发集。\n"
             "按事先写定的双种子规则：两类的均值差均大于噪声界 0.05，8 个交叉配对全部为正。",
             fontsize=9.3, color=MUTED, va="center")
    save(fig, "fig5-2_bars10000")


# ------------------------------------------------------------------ 5-3 long-run curves
def fig5_3():
    its = [5000, 10000, 14500, 19000, 23499]
    plain = {"k2": [.536, .611, .657, .687, .721], "k3": [.245, .286, .312, .345, .401]}
    msym = {"k2": [.691, .739, .746, .789, .813], "k3": [.362, .443, .454, .477, .530]}
    s1 = {"k2": [.792, .839, .852], "k3": [.505, .540, .579]}
    s2 = {"k2": [.745, .798, .799, .823, .815], "k3": [.464, .523, .534, .554, .564]}
    fig, axs = plt.subplots(1, 2, figsize=(11.5, 5.6))
    fig.subplots_adjust(left=0.07, right=0.985, top=0.92, bottom=0.33, wspace=0.18)
    for ax, k, ttl in zip(axs, ["k2", "k3"], ["（a）k = 2", "（b）k = 3"]):
        ax.plot(its, plain[k], "-o", color=P_C, lw=1.8, ms=5.5, label="普通网络（种子 1）")
        ax.plot(its, msym[k], "-s", color=M_C, lw=1.8, ms=5.5, label="对称普通网络（种子 1）")
        ax.plot(its[:3], s1[k], "-^", color=S_C, lw=1.8, ms=6, label="四腿共用网络 种子 1（只训练到 14500 轮）")
        ax.plot(its, s2[k], "--^", color=S_C, lw=1.8, ms=6, mfc="white", label="四腿共用网络 种子 2")
        ax.set_title(ttl, fontsize=12, color=NAVY)
        ax.set_xticks(its); ax.set_xticklabels(["5000", "10000", "14500", "19000", "23499"], fontsize=10)
        ax.set_xlabel("训练轮数", fontsize=11)
        clean(ax); ax.grid(axis="x", color=LINE, lw=0.5)
        ax.set_xlim(4000, 24500)
    axs[0].set_ylabel("成功率", fontsize=11.5); axs[0].set_ylim(0.45, 0.9); axs[1].set_ylim(0.2, 0.65)
    h, l = axs[0].get_legend_handles_labels()
    fig.legend(h, l, loc="lower center", ncol=2, fontsize=10, frameon=False, bbox_to_anchor=(0.5, 0.09))
    fig.text(0.07, 0.035, "每条曲线为一次训练；普通网络与对称普通网络为种子 1，四腿共用网络种子 1 只训练到 14500 轮（末点为第 14499 轮）。"
             "开发集。", fontsize=9.3, color=MUTED)
    save(fig, "fig5-3_longrun")


# ------------------------------------------------------------------ 5-4 probe design
def fig5_4():
    fig = plt.figure(figsize=(11.5, 5.4))
    ax = fig.add_axes([0, 0, 1, 1]); ax.set_xlim(0, 11.5); ax.set_ylim(0, 5.4); ax.axis("off")
    box(ax, 0.3, 4.55, 10.9, 0.65, fc=TINT, ec=LINE)
    ax.text(5.75, 4.875, "256 种三腿组合（四条腿选三条，每条腿一个失驱电机：4 × 4³）按规则分为甲、乙两折，各 128 种，左右镜像在同一折",
            ha="center", va="center", fontsize=10.5, color=NAVY)
    ax.text(4.1, 4.12, "折甲（128 种）", ha="center", fontsize=11.5, color=NAVY)
    ax.text(6.95, 4.12, "折乙（128 种）", ha="center", fontsize=11.5, color=NAVY)
    runs = [("四腿共用（对齐）", S_C), ("对称普通网络", M_C), ("四腿共用（不对齐）", F_C)]
    k = 0
    for i, (nm, c) in enumerate(runs):
        for tr in ("甲", "乙"):
            y = 3.62 - k * 0.52
            ax.text(0.3, y, "%s，训练用%s" % (nm, tr), fontsize=9.6, color=c, va="center")
            for fold, fx in (("甲", 2.75), ("乙", 5.6)):
                if fold == tr:
                    box(ax, fx, y - 0.2, 2.7, 0.4, fc=c, ec=c, r=0.03)
                    ax.text(fx + 1.35, y, "训练用（见过）", ha="center", va="center", fontsize=9.5, color="white")
                else:
                    box(ax, fx, y - 0.2, 2.7, 0.4, fc="white", ec=c, lw=1.4, ls="--", r=0.03)
                    ax.text(fx + 1.35, y, "留出，只用于测试（未见）", ha="center", va="center", fontsize=9.5, color=c)
            k += 1
    rules = ["见过 - 未见：每个组合用“见过它的模型”", "减“未见它的模型”，两个互补训练", "交叉计算，抵消两折本身的难度差。",
             "噪声界 = max(0.05, 2 × 全见参照", "模型的种子离散)。",
             "判读规则（go / no-go / undetermined）", "在任何试探数据之前写定。"]
    for i, r in enumerate(rules):
        ax.text(8.55, 3.75 - i * 0.36, r, fontsize=9.3, color=INK)
    ax.text(0.3, 0.55, "所有训练：种子 1，10000 轮。k = 1、2 的失驱照常训练；被留出的三元组连同其镜像、以及包含它们的k = 4 组合"
            "（1820 种中 1200 种）不参与训练，k = 4 训练剩 620 种。", fontsize=9.5, color=MUTED)
    ax.text(0.3, 0.2, "“未见”只指熟悉的电机以新的三腿搭配出现，不涉及新的电机类型或新的失驱物理。", fontsize=9.5, color=MUTED)
    save(fig, "fig5-4_probe_design")


# ------------------------------------------------------------------ 5-5 probe results
def fig5_5():
    nets = [("四腿共用网络（对齐）", S_C, "+0.009", "0.050", [("留出乙", .605, .584), ("留出甲", .587, .591)]),
            ("对称普通网络", M_C, "+0.009", "0.065", [("留出乙", .498, .496), ("留出甲", .458, .441)]),
            ("四腿共用网络（不对齐）", F_C, "+0.010", "0.050", [("留出乙", .457, .449), ("留出甲", .486, .474)])]
    fig = plt.figure(figsize=(11, 5.8))
    ax = fig.add_axes([0.08, 0.22, 0.9, 0.62])
    w = 0.34
    xt, xl = [], []
    for ni, (nm, c, d, b, groups) in enumerate(nets):
        for gi, (gl, seen, unseen) in enumerate(groups):
            x = ni * 3.0 + gi * 1.2
            ax.bar(x - w / 2 - 0.01, seen, w, color=c, zorder=2, label="见过的那一折" if (ni == 0 and gi == 0) else None)
            ax.bar(x + w / 2 + 0.01, unseen, w, color="white", edgecolor=c, hatch="//", lw=1.3, zorder=2,
                   label="未见的那一折" if (ni == 0 and gi == 0) else None)
            ax.text(x - w / 2 - 0.01, seen + 0.012, "%.3f" % seen, ha="center", fontsize=9, color=INK)
            ax.text(x + w / 2 + 0.01, unseen + 0.012, "%.3f" % unseen, ha="center", fontsize=9, color=INK)
            xt.append(x); xl.append(gl)
        ax.text(ni * 3.0 + 0.6, 0.79, nm, ha="center", fontsize=11, color=c)
        ax.text(ni * 3.0 + 0.6, 0.715, "见过 - 未见 %s（界 %s）" % (d, b), ha="center", va="center", fontsize=9.6, color=INK)
    ax.set_xticks(xt); ax.set_xticklabels(xl, fontsize=10.5)
    ax.set_ylim(0, 0.85); ax.set_ylabel("成功率（三腿组合，全部 256 种）", fontsize=11)
    clean(ax)
    ax.legend(loc="upper center", ncol=2, fontsize=10, frameon=False, bbox_to_anchor=(0.5, 1.14))
    fig.text(0.08, 0.075, "每组柱为一次训练（种子 1，10000 轮），“留出乙”表示训练时不给乙折。三个网络的判定均为读不出差别，"
             "脚本判定 no-go。\n限定：一个种子、10000 轮、k = 4 训练限制在 620 种；k = 1、2 训练时都见过。",
             fontsize=9.3, color=MUTED, va="center")
    save(fig, "fig5-5_probe_result")


# ------------------------------------------------------------------ 5-6 aligned vs not aligned
def fig5_6():
    fig, axs = plt.subplots(1, 2, figsize=(11.5, 5.0), gridspec_kw={"width_ratios": [1, 1.6]})
    fig.subplots_adjust(left=0.07, right=0.985, top=0.86, bottom=0.27, wspace=0.25)
    ax = axs[0]
    sets = ["全部集合\n（256 种）", "主检验集合\n（128 种）"]
    ali = [.587, .590]; fix = [.461, .474]
    for i in range(2):
        ax.bar(i - 0.18, ali[i], 0.34, color=S_C, zorder=2, label="对齐" if i == 0 else None)
        ax.bar(i + 0.18, fix[i], 0.34, color=F_C, zorder=2, label="不对齐" if i == 0 else None)
        ax.text(i - 0.18, ali[i] + 0.012, "%.3f" % ali[i], ha="center", fontsize=9.5)
        ax.text(i + 0.18, fix[i] + 0.012, "%.3f" % fix[i], ha="center", fontsize=9.5)
    ax.text(0, 0.68, "+0.126", ha="center", fontsize=10.5, color=INK)
    ax.text(1, 0.68, "+0.116", ha="center", fontsize=10.5, color=INK)
    ax.set_xticks([0, 1]); ax.set_xticklabels(sets, fontsize=10)
    ax.set_ylim(0, 0.9); ax.set_ylabel("未见组合上的成功率", fontsize=10.5)
    ax.set_title("（a）未见的三腿组合", fontsize=11.5, color=NAVY)
    clean(ax); ax.legend(fontsize=9.5, frameon=False, loc="upper center", ncol=2)
    ax = axs[1]
    cats = ["无失驱", "k = 1", "k = 2", "k = 3", "k = 4"]
    runs = [("对齐 留出乙（训练用甲）", S_C, "", [-.003, -.009, -.026, -.024, -.014]),
            ("对齐 留出甲（训练用乙）", S_C, "//", [-.002, -.002, -.010, -.003, -.002]),
            ("不对齐 留出乙（训练用甲）", F_C, "", [.006, -.046, -.105, -.122, -.084]),
            ("不对齐 留出甲（训练用乙）", F_C, "//", [-.004, -.025, -.064, -.086, -.082])]
    w = 0.19
    for ri, (nm, c, hatch, v) in enumerate(runs):
        xs = [i + (ri - 1.5) * w for i in range(5)]
        ax.bar(xs, v, w, color=c if not hatch else "white", edgecolor=c, hatch=hatch, lw=1.1, label=nm, zorder=2)
    ax.axhline(0, color=INK, lw=0.8)
    ax.axhspan(-0.05, 0.05, color="#F2F4F6", zorder=0)
    ax.set_xticks(range(5)); ax.set_xticklabels(cats, fontsize=10)
    ax.set_ylim(-0.14, 0.03); ax.set_ylabel("开发集成功率之差", fontsize=10.5)
    ax.set_title("（b）开发集：各试探训练减全见四腿共用网络（种子 1）", fontsize=11.5, color=NAVY)
    clean(ax)
    ax.legend(fontsize=8.8, frameon=False, loc="lower left", ncol=2)
    fig.text(0.07, 0.07, "（a）每个组合取“训练时未见它的那个模型”的成功率后在集合内平均，是两个单次训练之差，噪声约为单次训练的 1.4 倍。\n"
             "（b）浅灰带为 ±0.05；四个试探训练都限制了训练用的三、k = 4 组合，其开发集数与全见模型不完全可比。",
             fontsize=9.2, color=MUTED, va="center")
    save(fig, "fig5-6_aligned_vs_fixed")


if __name__ == "__main__":
    for f in (fig3_1, fig3_2, fig3_3, fig4_1, fig4_2, fig5_1, fig5_2, fig5_3, fig5_4, fig5_5, fig5_6):
        f()
