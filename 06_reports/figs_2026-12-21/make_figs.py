# -*- coding: utf-8 -*-
"""12-21 组会用图：四腿共用策略的架构图。事实出处见 06_reports/advisor_deck_2026-12-21/FACT_TRACE.md。
运行：python make_figs.py   （输出同目录 png）。字体：微软雅黑。"""
import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Rectangle, FancyArrowPatch

plt.rcParams["font.family"] = ["Microsoft YaHei"]
plt.rcParams["axes.unicode_minus"] = False
OUT = os.path.dirname(os.path.abspath(__file__))
INK, NAVY, TEAL, ORANGE, GREY, MUTED = "#1F2933", "#0B3C5D", "#1D7A8C", "#E07A1F", "#8A949E", "#5B6770"
TINT, WARM, TEALT, RED, REDT, PURP = "#EEF3F6", "#FDF2E6", "#E3F1F4", "#C0392B", "#F8E5E2", "#6B4C9A"


def canvas(w, h, ytop):
    """w、h：英寸（宽 12.1 = 幻灯片内容宽，按 1:1 放入 PPT，字号即 PPT 字号）；ytop：纵向坐标上限（纵向按比例压缩）"""
    fig = plt.figure(figsize=(w, h), dpi=200)
    ax = fig.add_axes([0, 0, 1, 1]); ax.set_xlim(0, 100); ax.set_ylim(0, ytop); ax.axis("off")
    return fig, ax


def box(ax, x, y, w, h, text, fc=TINT, ec=GREY, fs=14, tc=INK, bold=False, lw=1.6, r=0.8, ha="center"):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle=f"round,pad=0,rounding_size={r}", fc=fc, ec=ec, lw=lw))
    tx = x + w / 2 if ha == "center" else x + 1.2
    ax.text(tx, y + h / 2, text, ha=ha, va="center", fontsize=fs, color=tc, fontweight="bold" if bold else "normal", linespacing=1.35)


def arr(ax, x1, y1, x2, y2, c=MUTED, lw=2.0):
    ax.add_patch(FancyArrowPatch((x1, y1), (x2, y2), arrowstyle="-|>", mutation_scale=16, color=c, lw=lw, shrinkA=0, shrinkB=0))


# ---------------------------------------------------------------- 图 1 总体架构
def fig_overview():
    fig, ax = canvas(12.1, 5.6, 53.1)
    H = 53.0
    box(ax, 1, 33, 16, 10, "观测 o\n53 维", TINT, GREY, 16, bold=True)
    box(ax, 1, 17.5, 16, 12.5, "上下文 ĉ\n30 维\n含 16 个故障标志", TINT, GREY, 14, bold=True)
    arr(ax, 17, 38, 22.5, 33); arr(ax, 17, 24, 22.5, 29)
    box(ax, 22.5, 17.5, 20, 28, "", WARM, ORANGE, 14, lw=2)
    ax.text(32.5, 43, "按腿重排", ha="center", va="center", fontsize=16, fontweight="bold", color=ORANGE)
    ax.text(32.5, 39.2, "把整机观测换成\n“以本腿为中心”的视角", ha="center", va="center", fontsize=13, color=INK, linespacing=1.3)
    ax.text(32.5, 31.0, "FL：恒等    FR：左右镜像\nRL：前后换位\nRR：先镜像再换位", ha="center", va="center", fontsize=13, color=INK, linespacing=1.45)
    ax.text(32.5, 21.5, "另加 1 位前/后标志\n（前腿 0，后腿 1）", ha="center", va="center", fontsize=13, color=ORANGE, linespacing=1.35)
    legs = ["左前 FL", "右前 FR", "左后 RL", "右后 RR"]
    ys = [38.3, 28.8, 19.3, 9.8]
    for l, y in zip(legs, ys):
        arr(ax, 42.5, 31.5 + (y - 28) * 0.15, 48, y + 3.6, ORANGE, 1.6)
        box(ax, 48, y, 21, 7.2, f"腿网络（{l}）\n84 → 4", ORANGE, ORANGE, 14, tc="white", bold=True)
        arr(ax, 69, y + 3.6, 74, y + 3.6, ORANGE, 1.6)
    # 同一套权重括号
    ax.add_patch(Rectangle((46.6, 8.4), 23.8, 38.4, fc="none", ec=ORANGE, lw=2.0, ls=(0, (5, 3))))
    ax.text(58.5, 49.2, "同一套权重：4 次调用共用 208,260 个参数", ha="center", va="center", fontsize=14, fontweight="bold", color=ORANGE)
    box(ax, 74, 9.8, 24, 35.7, "", TEALT, TEAL, 14, lw=2)
    ax.text(86, 42.2, "放回原位", ha="center", va="center", fontsize=16, fontweight="bold", color=TEAL)
    ax.text(86, 30.5, "每条腿输出 4 个数\n（髋、大腿、小腿、轮）\n\n按 “类型×4+腿号” 拼成\n16 维动作均值 μ\n\n右侧腿（FR、RR）的\n髋输出取反", ha="center", va="center", fontsize=13, color=INK, linespacing=1.4)
    box(ax, 1, 1.0, 97, 5.6, "μ  +  探索噪声（按关节类型 4 个参数，四条腿共用）  →  动作 a（16 维）  →  腿 3 个关节：目标角度；轮：目标速度", TINT, GREY, 13.5, bold=False)
    arr(ax, 86, 9.8, 86, 6.8, TEAL)
    box(ax, 1, 8.6, 41.5, 7.4, "critic（价值网络）：另一个独立网络，不按腿拆分\n读整机观测 + 真实上下文，只在训练时使用", "white", GREY, 12.5, tc=MUTED, lw=1.2)
    fig.savefig(os.path.join(OUT, "fig_arch_overview.png")); plt.close(fig)


# ---------------------------------------------------------------- 图 2 一条腿的输入输出
def fig_leg_io():
    fig, ax = canvas(12.1, 5.5, 56.9)
    segs = [("全局量", 9, "角速度、重力投影\n速度指令 各 3", "#4F9AAE"),
            ("腿关节角", 12, "髋/大腿/小腿\n×4 腿", "#4F9AAE"),
            ("关节速度", 16, "含 4 个轮速\n4 类×4 腿", "#4F9AAE"),
            ("上一步动作", 16, "4 类×4 腿", "#4F9AAE"),
            ("质量 摩擦", 2, "", TEAL),
            ("关节零偏", 12, "3 类×4 腿", TEAL),
            ("电机强度\n（故障标志）", 16, "健康＝标称值\n失驱＝−5", RED),
            ("前后", 1, "", ORANGE)]
    tot = 84.0; x0, W = 2.0, 93.5; y = 36.0; h = 8.0
    xs = x0
    for (nm, d, sub, c) in segs:
        w = W * d / tot
        ax.add_patch(Rectangle((xs, y), w, h, fc=c, ec="white", lw=2))
        ax.text(xs + w / 2, y + h / 2, str(d), ha="center", va="center", color="white", fontsize=15 if d > 3 else 11, fontweight="bold")
        if d == 2:
            ax.text(xs + w / 2, y + h + 1.2, "质量\n摩擦", ha="center", va="bottom", fontsize=11, color=INK, linespacing=1.1)
        if d >= 9:
            ax.text(xs + w / 2, y + h + 1.2, nm, ha="center", va="bottom", fontsize=12.5, color=INK, linespacing=1.2)
            if sub: ax.text(xs + w / 2, y - 1.2, sub, ha="center", va="top", fontsize=12.5, color=MUTED, linespacing=1.25)
        xs += w
    # 括号：观测 / 上下文 / 标志
    def brace(xa, xb, text, c, yy=51.0):
        ax.plot([xa, xa, xb, xb], [yy - 0.9, yy, yy, yy - 0.9], color=c, lw=2.2)
        ax.text((xa + xb) / 2, yy + 1.2, text, ha="center", va="bottom", fontsize=14, fontweight="bold", color=c)
    wA = W * 53 / tot; wB = W * 30 / tot; wC = W * 1 / tot
    brace(x0, x0 + wA - 0.4, "观测 o（53 维）：已按本腿视角重排", "#2A7C94")
    brace(x0 + wA + 0.4, x0 + wA + wB - 0.4, "上下文 ĉ（30 维部署输入）：不经编码器直接读", TEAL)
    ax.text(x0 + W + 1.4, y - 1.2, "前/后\n标志", ha="center", va="top", fontsize=12.5, color=ORANGE, fontweight="bold", linespacing=1.15)
    # 网络
    ax.text(11, 24.6, "输入 84 维", ha="center", fontsize=15, fontweight="bold", color=NAVY)
    arr(ax, 11, 23.2, 11, 19.6, NAVY)
    sizes = [("512", 2), ("256", 1.6), ("128", 1.3)]
    cx = 12
    box(ax, 4, 11.6, 14, 7.6, "Linear\n84→512\nELU", WARM, ORANGE, 12.5)
    box(ax, 24, 11.6, 14, 7.6, "Linear\n512→256\nELU", WARM, ORANGE, 12.5)
    box(ax, 44, 11.6, 14, 7.6, "Linear\n256→128\nELU", WARM, ORANGE, 12.5)
    box(ax, 64, 11.6, 14, 7.6, "Linear\n128→4\n（无激活）", WARM, ORANGE, 12.5)
    for a, b in ((18, 24), (38, 44), (58, 64)): arr(ax, a, 15.4, b, 15.4, ORANGE, 1.8)
    arr(ax, 78, 15.4, 82, 15.4, ORANGE, 1.8)
    box(ax, 82, 9.6, 16, 11.6, "本腿 4 个动作\n髋  大腿\n小腿  轮", TEALT, TEAL, 13, bold=True)
    ax.text(50, 6.6, "参数量：43,520 + 131,328 + 32,896 + 516 = 208,260", ha="center", fontsize=14, color=INK)
    ax.text(50, 2.6, "输出再放回 16 维动作的对应位置；FR、RR 两条腿的髋输出取反", ha="center", fontsize=14, color=INK)
    fig.savefig(os.path.join(OUT, "fig_leg_io.png")); plt.close(fig)


# ---------------------------------------------------------------- 图 3 四条腿视角
def dog(ax, cx, cy, hl, s=1.0):
    """俯视狗：机身 + 4 条腿；hl = 高亮腿 0..3 (FL,FR,RL,RR)。前方朝上。"""
    ax.add_patch(Rectangle((cx - 2.2 * s, cy - 3.6 * s), 4.4 * s, 7.2 * s, fc=NAVY, ec=NAVY))
    pos = [(-4.2, 3.0), (4.2, 3.0), (-4.2, -3.0), (4.2, -3.0)]
    names = ["FL", "FR", "RL", "RR"]
    for i, (dx, dy) in enumerate(pos):
        c = ORANGE if i == hl else "#4F9AAE"
        ax.add_patch(plt.Circle((cx + dx * s, cy + dy * s), 1.45 * s, fc=c, ec="white", lw=1.5))
        ax.text(cx + dx * s, cy + dy * s, names[i], ha="center", va="center", fontsize=10.5, color="white", fontweight="bold")
    ax.annotate("", xy=(cx, cy + 6.3 * s), xytext=(cx, cy + 3.9 * s), arrowprops=dict(arrowstyle="-|>", color=MUTED, lw=1.5))


def fig_leg_views():
    fig, ax = canvas(12.1, 5.75, 58.5)
    H = 100 * 7.6 / 13.0
    heads = [(2, "本腿"), (17, "变换"), (36, "槽位 1（本腿）"), (50, "槽位 2"), (62, "槽位 3"), (74, "槽位 4"), (87, "前/后标志")]
    for x, t in heads: ax.text(x, H - 3, t, fontsize=14, fontweight="bold", color=NAVY, ha="left" if x < 30 else "center", va="center")
    rows = [("FL", "恒等 I", ["FL", "FR", "RL", "RR"], 0, 0), ("FR", "左右镜像 M\n（髋取反）", ["FR", "FL", "RR", "RL"], 1, 0),
            ("RL", "前后换位 S\n（只换位，不取反）", ["RL", "RR", "FL", "FR"], 2, 1), ("RR", "先 M 再 S\n（髋取反）", ["RR", "RL", "FR", "FL"], 3, 1)]
    for i, (leg, tr, slots, hl, bit) in enumerate(rows):
        yc = H - 12.2 - i * 11.6
        ax.add_patch(Rectangle((0.5, yc - 5.4), 99, 10.8, fc=TINT if i % 2 == 0 else "white", ec="none"))
        dog(ax, 6, yc, hl, 0.62)
        ax.text(12.2, yc, leg, fontsize=17, fontweight="bold", va="center", color=ORANGE)
        ax.text(17, yc, tr, fontsize=13.5, va="center", color=INK, linespacing=1.3)
        for j, nm in enumerate(slots):
            cx = [36, 50, 62, 74][j]
            own = j == 0
            box(ax, cx - 4.6, yc - 2.9, 9.2, 5.8, nm, ORANGE if own else "white", ORANGE, 16, tc="white" if own else INK, bold=own, lw=1.8)
        ax.text(87, yc, str(bit), fontsize=22, fontweight="bold", color=PURP if bit else GREY, ha="center", va="center")
    ax.text(2, 3.6, "槽位 = 每类关节量（角度、速度、上一步动作、零偏、故障标志）内部的腿顺序；本腿永远在槽位 1，其后是对侧腿、同侧另一条腿、对角腿。", fontsize=12.5, color=MUTED, va="center")
    ax.text(2, 0.9, "来源：legshare.py 第 28–36、69–75 行（排列表 [1,0,3,2] 与 [2,3,0,1]；标志 bit = [0,0,1,1]）", fontsize=12.5, color=MUTED, va="center")
    fig.savefig(os.path.join(OUT, "fig_leg_views.png")); plt.close(fig)


# ---------------------------------------------------------------- 图 4 三种网络并排
def fig_three_nets():
    fig, ax = canvas(12.1, 5.9, 67.7)
    cols = [(1.0, "① 普通网络（R18PHC）", GREY), (34.8, "② 普通网络 + 镜像平均（R18MSYM）", TEAL), (68.6, "③ 四腿共用 + 观测对齐（R18LSC）", ORANGE)]
    W = 30.4
    for x, t, c in cols:
        ax.add_patch(FancyBboxPatch((x, 2), W, 63.5, boxstyle="round,pad=0,rounding_size=1", fc="white", ec=c, lw=2.6))
        ax.add_patch(FancyBboxPatch((x, 58.5), W, 7.0, boxstyle="round,pad=0,rounding_size=1", fc=c, ec=c, lw=2))
        ax.text(x + W / 2, 62, t, ha="center", va="center", fontsize=13, color="white", fontweight="bold")
    # col1
    x = 1.0
    box(ax, x + 1.6, 48, 12.5, 7, "观测 53", TINT, GREY, 13.5)
    box(ax, x + W - 14.1, 48, 12.5, 7, "上下文 30", TINT, GREY, 13.5)
    box(ax, x + W - 14.1, 38.5, 12.5, 6, "编码器→z(8)", TINT, GREY, 12)
    arr(ax, x + W - 7.85, 48, x + W - 7.85, 44.5, GREY)
    arr(ax, x + 7.85, 48, x + 7.85, 34.5, GREY)
    box(ax, x + 2, 24.5, W - 4, 10, "一个 MLP\n61-512-256-128-16", GREY, GREY, 14, tc="white", bold=True)
    arr(ax, x + W - 7.85, 38.5, x + W - 7.85, 34.5, GREY)
    box(ax, x + 2, 12.5, W - 4, 7, "16 个动作均值", TINT, GREY, 13.5)
    arr(ax, x + W / 2, 24.5, x + W / 2, 19.5, GREY)
    ax.text(x + W / 2, 7.2, "调用 1 次/步 · 噪声 16 个参数", ha="center", fontsize=12.5, color=MUTED)
    # col2
    x = 34.8
    box(ax, x + 1.6, 48, 12.5, 7, "(o, c)", TINT, TEAL, 13.5)
    box(ax, x + W - 14.1, 48, 12.5, 7, "(Mo, Mc)\n左右镜像", TINT, TEAL, 12)
    arr(ax, x + 7.85, 48, x + 7.85, 40, TEAL); arr(ax, x + W - 7.85, 48, x + W - 7.85, 40, TEAL)
    box(ax, x + 2, 28, W - 4, 11.5, "同一个普通 MLP（同上）\n算 2 次，参数不变\n198,032", TEAL, TEAL, 13, tc="white", bold=True)
    arr(ax, x + 7.85, 28, x + 7.85, 21.5, TEAL); arr(ax, x + W - 7.85, 28, x + W - 7.85, 21.5, TEAL)
    box(ax, x + 2, 12.5, W - 4, 8.5, "μ = ½[π(o,c) + M·π(Mo,Mc)]\n输出镜像回来再平均", TINT, TEAL, 12.2)
    ax.text(x + W / 2, 7.2, "调用 2 次/步 · 镜像对共用噪声", ha="center", fontsize=12.5, color=MUTED)
    # col3
    x = 68.6
    box(ax, x + 2, 48, W - 4, 7, "观测 53 + 上下文 30（直接读）", WARM, ORANGE, 13)
    arr(ax, x + W / 2, 48, x + W / 2, 44.5, ORANGE)
    box(ax, x + 2, 38.5, W - 4, 6, "按腿重排 ×4 + 前后标志", WARM, ORANGE, 13)
    for k, nm in enumerate(["FL", "FR", "RL", "RR"]):
        bx = x + 1.7 + k * 7.1
        arr(ax, bx + 3.1, 38.5, bx + 3.1, 34.4, ORANGE, 1.5)
        box(ax, bx, 25, 6.2, 9.2, nm, ORANGE, ORANGE, 12.5, tc="white", bold=True, lw=1.2)
    ax.text(x + W / 2, 21.7, "同一个腿网络 · 208,260 参数", ha="center", fontsize=12.5, color=ORANGE, fontweight="bold")
    box(ax, x + 2, 12.5, W - 4, 6.5, "放回原位 → 16 个动作均值", TINT, ORANGE, 13)
    ax.text(x + W / 2, 7.2, "调用 4 次/步 · 噪声 4 个参数", ha="center", fontsize=12.5, color=MUTED)
    fig.savefig(os.path.join(OUT, "fig_three_nets.png")); plt.close(fig)


if __name__ == "__main__":
    fig_overview(); fig_leg_io(); fig_leg_views(); fig_three_nets(); print("ok")
