# -*- coding: utf-8 -*-
"""答辩 PPT 用图（幻灯片样式）。

运行:  python make_defense_figs.py [图名前缀 ...]     例: python make_defense_figs.py N2 N5
输出:  本目录下同名 .png（300 dpi，插入 PPT 用）与 .svg（矢量，文字已转曲线）。
数据:  defense_fig_data.json（换数据只改它）。
约定:  每幅图的画布尺寸就是它在幻灯片上的尺寸（厘米），按 1:1 插入，所以这里的字号就是投影字号。
       图内文字不小于 16 磅；中文微软雅黑，纯西文与数字 Arial，变量 k 为 Times New Roman 斜体。
       配色、填充纹理与论文图一致（thesis_draft/figs/make_ch345_figs.py）。
依赖:  matplotlib >= 3.5；Windows 字体 Microsoft YaHei、Arial、Times New Roman。
脚本结束时检查文字是否超出画布、是否小于 16 磅，有问题打印 WARN。
"""
import json
import os
import re
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.patches import Circle, FancyArrowPatch, FancyBboxPatch, Polygon, Rectangle, Patch

HERE = os.path.dirname(os.path.abspath(__file__))
with open(os.environ.get("FIG_DATA") or os.path.join(HERE, "defense_fig_data.json"), encoding="utf-8") as _f:
    DATA = json.load(_f)

DPI = 300
FS = 16                   # 图内最小字号
FS_B = 18
ZH, EN = "Microsoft YaHei", "Arial"

plt.rcParams.update({
    "font.family": [ZH],
    "font.size": FS,
    "axes.unicode_minus": False,
    "mathtext.fontset": "custom",
    "mathtext.rm": EN,
    "mathtext.it": "Times New Roman:italic",
    "mathtext.bf": EN + ":bold",
    "axes.linewidth": 1.0,
    "xtick.major.width": 1.0,
    "ytick.major.width": 1.0,
    "xtick.major.size": 4,
    "ytick.major.size": 4,
    "hatch.linewidth": 0.9,
    "svg.fonttype": "path",
})

NAME = {"plain": "整机网络", "sym": "对称网络", "leg": "共享网络", "fix": "无前后换位的共享网络", "fair": "公平对照网络"}
C = {"plain": "#8F8F8F", "sym": "#1B4965", "leg": "#D9731A", "fix": "#7A4E9E", "fair": "#1B4965"}
MARK = {"plain": "o", "sym": "s", "leg": "^"}
HATCH = {"plain": None, "sym": None, "leg": "////"}
INK = "#1A1A1A"
GRAY = "#666666"
MID = "#9AA0A6"
TINT = "#F1F3F5"
GRID = "#D0D4D8"
RED = "#B03A2E"
LW = 1.3                  # 示意图统一线宽
LW_NET = 2.6              # 网络方框的边线

_CJK = re.compile("[\u2460-\u24ff\u3000-\u303f\u4e00-\u9fff\uff00-\uffef]")


def fam(s):
    return ZH if _CJK.search(s) else EN


def T(ax, x, y, s, fs=FS, color=INK, ha="center", va="center", **kw):
    return ax.text(x, y, s, fontsize=fs, color=color, ha=ha, va=va, fontfamily=fam(s), **kw)


def canvas(w_cm, h_cm):
    """示意图画布：坐标单位是厘米。"""
    fig = plt.figure(figsize=(w_cm / 2.54, h_cm / 2.54))
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, w_cm)
    ax.set_ylim(0, h_cm)
    ax.axis("off")
    return fig, ax


def box(ax, x, y, w, h, text="", fc="white", ec=INK, lw=LW, tc=INK, fs=FS, ls="-", r=0.14, z=2, hatch=None):
    p = FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0,rounding_size=%g" % r, fc=fc, ec=ec, lw=lw, ls=ls,
                       zorder=z, hatch=hatch)
    ax.add_patch(p)
    if text:
        T(ax, x + w / 2, y + h / 2, text, fs=fs, color=tc, zorder=z + 1, linespacing=1.3)
    return p


def arrow(ax, p1, p2, color=INK, lw=LW, z=3, ms=14):
    ax.add_patch(FancyArrowPatch(p1, p2, arrowstyle="-|>", mutation_scale=ms, color=color, lw=lw, zorder=z,
                                 shrinkA=0, shrinkB=0, joinstyle="miter"))


def line(ax, pts, color=INK, lw=LW, ls="-", z=2):
    ax.plot([p[0] for p in pts], [p[1] for p in pts], color=color, lw=lw, ls=ls, zorder=z,
            solid_capstyle="butt", solid_joinstyle="miter")


def poly_arrow(ax, pts, color=INK, lw=LW, z=3):
    """折线，末段带箭头。"""
    line(ax, pts[:-1], color=color, lw=lw, z=z)
    arrow(ax, pts[-2], pts[-1], color=color, lw=lw, z=z)


def clean(ax):
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    ax.grid(axis="y", color=GRID, lw=0.8, zorder=0)
    ax.set_axisbelow(True)


def style_ticks(ax):
    for t in ax.get_xticklabels() + ax.get_yticklabels():
        t.set_fontfamily(fam(t.get_text()))
        t.set_fontsize(FS)
        t.set_color(INK)


def save(fig, name):
    fig.canvas.draw()
    rd = fig.canvas.get_renderer()
    W, H = fig.canvas.get_width_height()
    for t in fig.findobj(matplotlib.text.Text):
        if t.get_visible() and t.get_text().strip():
            if t.get_fontsize() < FS - 0.01:
                print("  WARN %s 字号小于 16 磅: %r" % (name, t.get_text()))
            e = t.get_window_extent(rd)
            if e.x0 < -1 or e.y0 < -1 or e.x1 > W + 1 or e.y1 > H + 1:
                print("  WARN %s 文字超出画布: %r" % (name, t.get_text()))
    fig.savefig(os.path.join(HERE, name + ".png"), dpi=DPI, facecolor="white", metadata={"Software": None})
    fig.savefig(os.path.join(HERE, name + ".svg"), facecolor="white", metadata={"Date": None})
    plt.close(fig)
    print("saved", name)


# ------------------------------------------------------------------ 机器人俯视简图
LEG_SIGN = {"FL": (-1, 1), "FR": (1, 1), "RL": (-1, -1), "RR": (1, -1)}


def robot_top(ax, cx, cy, s=1.0, wheel_fc=None, z=2):
    """机身 + 四条腿 + 四个轮的俯视简图（示意，非比例）。返回各轮的中心。前进方向朝上。"""
    wheel_fc = wheel_fc or {}
    box(ax, cx - 0.55 * s, cy - 1.0 * s, 1.1 * s, 2.0 * s, fc=TINT, r=0.2 * s, z=z)
    ax.add_patch(Polygon([(cx - 0.2 * s, cy + 0.55 * s), (cx + 0.2 * s, cy + 0.55 * s), (cx, cy + 0.84 * s)],
                         closed=True, fc=INK, ec=INK, lw=0.5, zorder=z + 1))
    out = {}
    for leg, (sx, sy) in LEG_SIGN.items():
        y = cy + sy * 0.66 * s
        line(ax, [(cx + sx * 0.55 * s, y), (cx + sx * 1.08 * s, y)], color="#555555", lw=2.6 * min(s, 1.2), z=z)
        ww, wh = 0.30 * s, 0.74 * s
        wx = cx + sx * 1.22 * s
        box(ax, wx - ww / 2, y - wh / 2, ww, wh, fc=wheel_fc.get(leg, "#555555"), ec=INK, lw=1.0, r=0.1 * s, z=z + 1)
        out[leg] = (wx, y)
    return out


# ------------------------------------------------------------------ 图 3-1 幻灯片版：电机编号与失效示例
def fig3_1s():
    Wc, Hc = 16.5, 10.9
    fig, ax = canvas(Wc, Hc)
    cx, cy = Wc / 2, 5.55
    box(ax, cx - 1.3, cy - 1.5, 2.6, 3.0, "机身", fc=TINT, fs=FS)
    arrow(ax, (cx, cy + 1.75), (cx, cy + 2.75), lw=1.8)
    T(ax, cx, cy + 3.15, "前进方向")
    tn = ["髋", "大腿", "小腿", "轮"]
    legs = {0: ("左前腿 FL", -1, 1), 1: ("右前腿 FR", 1, 1), 2: ("左后腿 RL", -1, -1), 3: ("右后腿 RR", 1, -1)}
    bad = set(DATA["fault_example"]["motors"])
    for L, (nm, sx, sy) in legs.items():
        pts = [(cx + sx * (2.05 + 1.48 * k), cy + sy * (0.92 + 0.42 * k)) for k in range(4)]
        line(ax, [(cx + sx * 1.3, cy + sy * 0.72)] + pts, color=MID, lw=2.6, z=1)
        for k, (x, y) in enumerate(pts):
            a = k * 4 + L
            isbad = a in bad
            fc = RED if isbad else ("#444444" if k == 3 else "white")
            ax.add_patch(Circle((x, y), 0.45, fc=fc, ec="white" if isbad else INK, lw=0 if isbad else LW, zorder=4,
                                hatch="////" if isbad else None))
            if isbad:
                ax.add_patch(Circle((x, y), 0.45, fc="none", ec=INK, lw=LW, zorder=5))
                ax.add_patch(Circle((x, y), 0.27, fc=RED, ec="none", zorder=5))
            T(ax, x, y - 0.02, str(a), color="white" if (isbad or k == 3) else INK, zorder=6, fontweight="bold")
            T(ax, x, y + sy * 0.84, tn[k], color=GRAY)
        T(ax, cx + sx * 5.2, cy + sy * 3.75, nm, fs=FS_B)
    y = 0.5
    for x, fc, hatch, t in ((2.3, "white", None, "关节电机"), (6.3, "#444444", None, "轮电机"),
                            (9.9, RED, "////", "失效电机（示例）")):
        ax.add_patch(Circle((x, y), 0.26, fc=fc, ec="white" if hatch else INK, lw=0 if hatch else LW, hatch=hatch))
        if hatch:
            ax.add_patch(Circle((x, y), 0.26, fc="none", ec=INK, lw=LW))
        T(ax, x + 0.5, y, t, ha="left")
    save(fig, "fig3-1_slide")


# ------------------------------------------------------------------ N1 失效组合数
def N1():
    d = DATA["combos"]
    Wc, Hc = 13.0, 6.0
    fig, ax = canvas(Wc, Hc)
    x0, L = 3.0, 7.6
    T(ax, 0.1, 5.5, "同时失效", color=GRAY, ha="left")
    T(ax, x0, 5.5, "失效组合数", color=GRAY, ha="left")
    mx = max(d["per_k"])
    for i, v in enumerate(d["per_k"]):
        y = 4.5 - i * 0.95
        T(ax, 0.1, y, "%d 个电机" % (i + 1), ha="left")
        w = L * v / mx
        ax.add_patch(Rectangle((x0, y - 0.3), w, 0.6, fc=C["plain"], ec="none"))
        T(ax, x0 + w + 0.25, y, str(v), fs=FS_B, ha="left")
    line(ax, [(0.1, 1.1), (Wc - 0.6, 1.1)], color=GRID, lw=1.0)
    T(ax, 0.1, 0.5, "合计", ha="left", fs=20)
    T(ax, x0, 0.5, "%d 种" % d["total"], ha="left", fs=20)
    save(fig, "N1_combos")


# ------------------------------------------------------------------ N2 三种网络结构
def N2():
    Wc, Hc = 18.5, 12.7
    fig, ax = canvas(Wc, Hc)
    cw = Wc / 3
    y_head, y_rob = 12.2, 9.75
    y_box0, y_box1, y_out = 6.75, 7.85, 6.25
    y_d1, y_d2, y_s1, y_s2 = 5.6, 4.85, 3.7, 3.0

    def head(cx, net):
        t = T(ax, cx + 0.3, y_head, NAME[net], fs=FS_B)
        fig.canvas.draw()
        e = t.get_window_extent(fig.canvas.get_renderer()).transformed(ax.transData.inverted())
        ax.add_patch(Rectangle((e.x0 - 0.65, y_head - 0.2), 0.42, 0.42, fc=C[net], ec="#333333", lw=0.6,
                               hatch=HATCH[net]))

    def desc(cx, l1, l2, s1, s2):
        T(ax, cx, y_d1, l1)
        T(ax, cx, y_d2, l2)
        T(ax, cx, y_s1, s1, color=GRAY)
        T(ax, cx, y_s2, s2, color=GRAY)

    # (a) 整机网络
    cx = cw * 0.5
    head(cx, "plain")
    robot_top(ax, cx, y_rob, 1.1)
    arrow(ax, (cx, y_rob - 1.1), (cx, y_box1), lw=1.8)
    box(ax, cx - 1.7, y_box0, 3.4, y_box1 - y_box0, "整机网络", ec=C["plain"], lw=LW_NET)
    arrow(ax, (cx, y_box0), (cx, y_out))
    desc(cx, "整机观测，调用 1 次", "输出 16 个电机指令", "基础代码 GRAM 的", "默认结构")

    # (b) 对称网络
    cx = cw * 1.5
    head(cx, "sym")
    dx, s = 1.5, 0.74
    yb = y_rob - 0.25
    robot_top(ax, cx - dx, yb, s, wheel_fc={"FL": INK, "FR": "white", "RL": "white", "RR": "white"})
    robot_top(ax, cx + dx, yb, s, wheel_fc={"FR": INK, "FL": "white", "RL": "white", "RR": "white"})
    T(ax, cx - dx, yb + 1.18, "原输入", color=GRAY)
    T(ax, cx + dx, yb + 1.18, "左右镜像", color=GRAY)
    line(ax, [(cx, yb - 0.95), (cx, yb + 0.85)], color=MID, lw=1.0, ls=(0, (4, 3)))
    for sx in (-1, 1):
        arrow(ax, (cx + sx * dx, yb - s), (cx + sx * dx, y_box1), lw=1.8)
        box(ax, cx + sx * dx - 1.3, y_box0, 2.6, y_box1 - y_box0, "同一网络", ec=C["sym"], lw=LW_NET)
        line(ax, [(cx + sx * dx, y_box0), (cx + sx * dx, y_box0 - 0.22), (cx, y_box0 - 0.22)])
    arrow(ax, (cx, y_box0 - 0.22), (cx, y_out))
    desc(cx, "原输入、镜像各 1 次", "取平均，严格左右对称", "镜像取平均，", "见 ReLimb 等")

    # (c) 共享网络
    cx = cw * 2.5
    head(cx, "leg")
    w = robot_top(ax, cx, y_rob, 1.1)
    bx = {"FL": cx - 2.16, "RL": cx - 0.72, "RR": cx + 0.72, "FR": cx + 2.16}
    bw = 1.14
    for leg, (sx, sy) in LEG_SIGN.items():
        wx, wy = w[leg]
        if sy > 0:      # 前腿：从轮外侧水平引出，再向下
            pts = [(wx + sx * 0.165, wy), (bx[leg], wy), (bx[leg], y_box1)]
        else:           # 后腿：从轮下方引出
            pts = [(wx, wy - 0.41), (wx, 8.3), (bx[leg], 8.3), (bx[leg], y_box1)]
        poly_arrow(ax, pts, color=INK)
        box(ax, bx[leg] - bw / 2, y_box0, bw, y_box1 - y_box0, ec=C["leg"], lw=LW_NET, fc="#FBE9D9")
        line(ax, [(bx[leg], y_box0), (bx[leg], y_box0 - 0.22)])
    for xm in (cx - 1.44, cx, cx + 1.44):
        T(ax, xm, (y_box0 + y_box1) / 2, "=", color=C["leg"], fs=FS_B, fontweight="bold")
    line(ax, [(bx["FL"], y_box0 - 0.22), (bx["FR"], y_box0 - 0.22)])
    arrow(ax, (cx, y_box0 - 0.22), (cx, y_out))
    desc(cx, "同一腿网络调用 4 次", "每次输出本腿 4 个指令", "按部件共享参数，", "见 MASA，2024")

    # 贯穿箭头
    arrow(ax, (cw * 0.5 - 2.6, 1.55), (cw * 2.5 + 2.6, 1.55), lw=1.6, ms=18)
    T(ax, Wc / 2, 0.75, "结构约束逐级增加", fs=FS_B)
    save(fig, "N2_three_networks")


# ------------------------------------------------------------------ N3 观测对齐示例（三步）
N3_H = 10.9
N3_W = (9.0, 12.4, 9.2)
N3_PANEL_Y = (8.05, 2.75)       # 两个视角小图的中心高度（第 2、3 步共用）


def _n3_step1(ax, ox=0.0):
    cx, cy = ox + 4.5, 5.9
    box(ax, cx - 0.9, cy - 1.75, 1.8, 3.5, "机身", fc=TINT)
    arrow(ax, (cx, cy + 2.0), (cx, cy + 2.9), lw=1.8)
    T(ax, cx, cy + 3.3, "前进方向", color=GRAY)
    names = {"FL": "左前腿 FL", "FR": "右前腿 FR", "RL": "左后腿 RL", "RR": "右后腿 RR"}
    for leg, (sx, sy) in LEG_SIGN.items():
        pts = [(cx + sx * (1.45 + 0.78 * k), cy + sy * (1.25 + 0.2 * k)) for k in range(4)]
        line(ax, [(cx + sx * 0.9, cy + sy * 1.12)] + pts, color=MID, lw=2.4, z=1)
        for k, (x, y) in enumerate(pts):
            bad = leg == "FL" and k == 2
            if bad:
                ax.add_patch(Circle((x, y), 0.36, fc=RED, ec="white", lw=0, hatch="////", zorder=4))
                ax.add_patch(Circle((x, y), 0.36, fc="none", ec=INK, lw=LW, zorder=5))
                bad_xy = (x, y)
            else:
                ax.add_patch(Circle((x, y), 0.3, fc="#444444" if k == 3 else "white", ec=INK, lw=LW, zorder=4))
        T(ax, cx + sx * 2.75, cy + sy * 2.85, names[leg])
    # 失效电机的引线标注
    line(ax, [(bad_xy[0], bad_xy[1] - 0.36), (bad_xy[0], cy + 0.72)], color=RED, lw=LW)
    T(ax, bad_xy[0] - 0.25, cy + 0.35, "小腿电机", color=RED)
    T(ax, bad_xy[0] - 0.25, cy - 0.32, "失效", color=RED)
    T(ax, cx, 0.55, "例：左前腿小腿电机失效", fs=FS_B)


def _n3_view(ax, ox, yc, me, title, note):
    order = {"FL": ["FL", "FR", "RL", "RR"], "RR": ["RR", "RL", "FR", "FL"]}[me]
    lab = ["① 本腿", "② 对侧腿", "③ 同侧腿", "④ 对角腿"]
    bw, bh = 2.9, 1.12
    xb = ox + 4.0                               # 机身中心
    T(ax, ox + 0.25, yc + 2.05, title, fs=FS_B, ha="left")
    box(ax, xb - 0.42, yc - 1.42, 0.84, 2.5, fc=TINT, r=0.15)
    ax.add_patch(Polygon([(xb - 0.17, yc + 0.6), (xb + 0.17, yc + 0.6), (xb, yc + 0.85)], closed=True, fc=INK, ec=INK, zorder=4))
    for leg, (sx, sy) in LEG_SIGN.items():
        x = xb + sx * (0.42 + 0.3 + bw / 2)
        y = yc - 0.17 + sy * 0.7
        mine = leg == me
        slot = order.index(leg)
        box(ax, x - bw / 2, y - bh / 2, bw, bh, lab[slot], fc="#FBE9D9" if mine else "white",
            ec=C["leg"] if mine else INK, lw=LW_NET if mine else LW)
        if leg == "FL":                         # 失效电机所在腿
            px, py = x - bw / 2 + 0.05, y + bh / 2 - 0.05
            ax.add_patch(Circle((px, py), 0.3, fc=RED, ec="white", lw=0, hatch="////", zorder=6))
            ax.add_patch(Circle((px, py), 0.3, fc="none", ec=INK, lw=LW, zorder=7))
    T(ax, ox + 7.95, yc - 0.17, note, fs=FS_B, ha="left")


def _n3_step2(ax, ox=0.0):
    _n3_view(ax, ox, N3_PANEL_Y[0], "FL", "轮到左前腿计算", "失效在本腿")
    _n3_view(ax, ox, N3_PANEL_Y[1], "RR", "轮到右后腿计算", "失效在对角腿")


def _n3_step3(ax, ox=0.0):
    bx0, bx1, by0, by1 = ox + 2.9, ox + 7.7, 4.55, 6.25
    ya, yb = N3_PANEL_Y[0] - 0.17, N3_PANEL_Y[1] - 0.17
    poly_arrow(ax, [(ox + 0.15, ya), (ox + 1.5, ya), (ox + 1.5, 5.8), (bx0, 5.8)])
    poly_arrow(ax, [(ox + 0.15, yb), (ox + 1.5, yb), (ox + 1.5, 5.0), (bx0, 5.0)])
    box(ax, bx0, by0, bx1 - bx0, by1 - by0, "腿网络\n（同一组参数）", ec=C["leg"], lw=LW_NET, fc="#FBE9D9")
    xm = (bx0 + bx1) / 2
    arrow(ax, (xm, by0), (xm, 3.55))
    T(ax, xm, 3.05, "本腿 4 个电机指令")
    T(ax, xm, 1.75, "四条腿各算一次，", color=GRAY)
    T(ax, xm, 1.05, "拼成 16 个电机指令", color=GRAY)


def N3():
    for i, fn in enumerate((_n3_step1, _n3_step2, _n3_step3)):
        fig, ax = canvas(N3_W[i], N3_H)
        fn(ax)
        save(fig, "N3_step%d" % (i + 1))
    fig, ax = canvas(sum(N3_W), N3_H)          # 合成图（PDF 版或不用动画时用）
    _n3_step1(ax, 0)
    _n3_step2(ax, N3_W[0])
    _n3_step3(ax, N3_W[0] + N3_W[1])
    save(fig, "N3_full")


# ------------------------------------------------------------------ 图 3-3 幻灯片版：评测回合时间线
def fig3_3s():
    Wc, Hc = 30.6, 4.5
    fig, ax = canvas(Wc, Hc)
    x = lambda t: 1.0 + t * 1.42
    y0, yb, bh = 1.25, 1.5, 1.15
    line(ax, [(x(0), y0), (x(20), y0)])
    for t in range(0, 21, 5):
        line(ax, [(x(t), y0 - 0.14), (x(t), y0)])
        T(ax, x(t), y0 - 0.6, "%d s" % t)
    ax.add_patch(Rectangle((x(0), yb), x(5) - x(0), bh, fc="white", ec=INK, lw=LW))
    T(ax, (x(0) + x(5)) / 2, yb + bh / 2, "健康行驶")
    ax.add_patch(Rectangle((x(5), yb), x(6) - x(5), bh, fc="white", ec=INK, lw=LW, ls=(0, (4, 3))))
    ax.add_patch(Rectangle((x(6), yb), x(20) - x(6), bh, fc="#E3E7EB", ec=INK, lw=LW))
    T(ax, (x(6) + x(20)) / 2, yb + bh / 2, "速度判定窗（失效后第 1 s 起，到回合结束）")
    line(ax, [(x(5), y0), (x(5), 3.45)], color=RED, lw=2.2, z=5)
    T(ax, x(5) - 0.25, 3.75, "第 5 s 失效发生", color=RED, ha="right")
    line(ax, [(x(5.5), yb + bh), (x(5.5), 3.45), (x(5.5) + 0.35, 3.45)], color=GRAY, lw=1.0)
    T(ax, x(5.5) + 0.5, 3.75, "调整时间 1 s，不计入速度判定", color=GRAY, ha="left", va="center")
    save(fig, "fig3-3_slide")


# ------------------------------------------------------------------ N4 评测规模数字链
def N4():
    d = DATA["combos"]
    Wc, Hc = 15.0, 4.4
    fig, ax = canvas(Wc, Hc)
    items = [(str(d["total"]), "种失效组合"), (str(d["classes_total"]), "个镜像类"),
             (str(d["dev_total"]), "类（开发集）"), (str(d["episodes_per_model"]), "个回合 / 模型")]
    xs = [1.75, 5.55, 9.35, 13.2]
    for i, ((num, lab), xx) in enumerate(zip(items, xs)):
        T(ax, xx, 3.45, num, fs=24)
        T(ax, xx, 2.45, lab)
        if i < 3:
            arrow(ax, (xx + 1.35, 3.45), (xs[i + 1] - 1.35, 3.45))
    T(ax, 0.1, 0.75, "开发集中失效 1–4 个电机的类数：%s" % "、".join(str(v) for v in d["dev_per_k"]), color=GRAY, ha="left")
    save(fig, "N4_eval_scale")


# ------------------------------------------------------------------ 数据图公共部分
XT = ["无失效", "$k$ = 1", "$k$ = 2", "$k$ = 3", "$k$ = 4"]


def _bars_main(ax, groups, bw, labels=True, label_fs=FS, dot=42, gap=0.035, d=None):
    d = d or DATA["main"]
    for gi, col in enumerate(groups):
        for ni, net in enumerate(("plain", "sym", "leg")):
            xx = gi + (ni - 1) * (bw + 0.03)
            m = d["mean"][net][col]
            seeds = list(d["seeds"][net][col])        # 空列表：该档逐种子值未拿到，不画圆点
            ax.bar(xx, float(m), bw, color=C[net], hatch=HATCH[net], edgecolor="#333333", lw=0.8, zorder=2,
                   label=NAME[net] if gi == 0 else None)
            n = len(seeds)
            off = [(i - (n - 1) / 2) * min(bw * 0.42, bw * 0.72 / max(1, n - 1)) for i in range(n)]
            if n:
                ax.scatter([xx + o for o in off], seeds, s=dot, c="white", edgecolors=INK, linewidths=1.1, zorder=4)
            if labels:
                ax.text(xx, max(seeds + [float(m)]) + gap, m, ha="center", va="bottom", rotation=90,
                        fontsize=label_fs, fontfamily=EN, color=INK)


def _legend_main(ax, **kw):
    h, l = ax.get_legend_handles_labels()
    h.append(Line2D([0], [0], marker="o", ls="none", mfc="white", mec=INK, ms=7, mew=1.1))
    l.append("单个随机种子")
    return ax.legend(h, l, frameon=False, prop={"family": ZH, "size": FS}, handlelength=1.2, handleheight=0.9,
                     handletextpad=0.5, labelspacing=0.35, borderaxespad=0.2, **kw)


def _axis_rate(ax, ylabel="行驶成功率", top=1.0):
    ax.set_ylim(0, top)
    ax.set_yticks([0, 0.2, 0.4, 0.6, 0.8, 1.0])
    if ylabel:
        ax.set_ylabel(ylabel, fontsize=FS, fontfamily=ZH, color=INK, labelpad=6)
    clean(ax)


# ------------------------------------------------------------------ N5 主结果
def _n5(name, w_cm, h_cm, rect, legend_kw, bw=0.26, dot=42, gap=0.048):
    fig = plt.figure(figsize=(w_cm / 2.54, h_cm / 2.54))
    ax = fig.add_axes(rect)
    _bars_main(ax, range(5), bw, dot=dot, gap=gap)
    ax.set_xticks(range(5))
    ax.set_xticklabels(XT)
    ax.set_xlim(-0.55, 4.55)
    _axis_rate(ax, top=1.22)
    ax.spines["left"].set_bounds(0, 1.0)
    style_ticks(ax)
    ax.tick_params(axis="x", length=0, pad=8)
    for i in (2, 3):                              # 用于判定的两档
        ax.get_xticklabels()[i].set_fontweight("bold")
    h, l = ax.get_legend_handles_labels()
    h.append(Line2D([0], [0], marker="o", ls="none", mfc="white", mec=INK, ms=7, mew=1.1))
    l.append("单个随机种子")
    fig.legend(h, l, frameon=False, prop={"family": ZH, "size": FS}, handlelength=1.2, handleheight=0.9,
               handletextpad=0.5, borderaxespad=0.0, **legend_kw)
    save(fig, name)


def N5():
    _n5("N5_main_result", 21.8, 11.6, [0.105, 0.135, 0.885, 0.755], dict(loc="upper left", bbox_to_anchor=(0.1, 0.995), ncol=4, columnspacing=1.4))
    _n5("N5_main_result_small", 12.9, 9.6, [0.175, 0.15, 0.815, 0.63], dict(loc="upper left", bbox_to_anchor=(0.16, 0.995), ncol=2, columnspacing=1.2, labelspacing=0.3), bw=0.27, dot=20, gap=0.05)


# ------------------------------------------------------------------ N6 三项检验
def _pending(ax, text="待数据"):
    x0, x1 = ax.get_xlim()
    dx = (x1 - x0) * 0.06
    ax.add_patch(Rectangle((x0 + dx, 0.06), (x1 - x0) - 2 * dx, 0.88, fc="none", ec=MID, lw=1.4, ls=(0, (5, 4)), zorder=3))
    ax.text((x0 + x1) / 2, 0.5, text, ha="center", va="center", fontsize=FS_B, color=MID, fontfamily=ZH, zorder=4)


def N6():
    d = DATA["checks"]
    pend = [d["a_fair"].get("pending", True), d["b_delay"].get("pending", True), d["c_sim"].get("pending", True)]
    if not (pend[0] and pend[2]):
        sys.exit("checks 的 (a) 或 (c) 已填数：请按 BUILD_NOTES.md 的说明补上 N6 对应分图的画数代码（柱、成对柱）")
    Wc, Hc = 30.6, 9.2
    fig = plt.figure(figsize=(Wc / 2.54, Hc / 2.54))
    lefts, aw, ab, ah = [0.075, 0.405, 0.735], 0.25, 0.36, 0.50
    legends = [
        [Patch(fc=C["leg"], ec="#333333", hatch="////", label="共享网络"),
         Patch(fc="white", ec=C["fair"], hatch="////", lw=1.4, label="公平对照网络"),
         Patch(fc=C["fix"], ec="#333333", label="无前后换位")],
        [Line2D([0], [0], color=C["leg"], marker="^", ms=8, lw=2, label="共享网络"),
         Line2D([0], [0], color=C["sym"], marker="s", ms=7, lw=2, label="对称网络")],
        [Patch(fc="#555555", ec="#333333", label="Isaac Lab"),
         Patch(fc="#BBBBBB", ec="#333333", label="MuJoCo")],
    ]
    titles = ["（a）公平对照与消融", "（b）失效标志延迟（$k$ = 2）", "（c）换仿真器（$k$ = 2）"]
    for i in range(3):
        ax = fig.add_axes([lefts[i], ab, aw, ah])
        if i == 0:
            ax.set_xlim(-0.6, 1.6); ax.set_xticks([0, 1]); ax.set_xticklabels(["$k$ = 2", "$k$ = 3"])
        elif i == 1:
            ax.set_xlim(-0.04, 0.228); ax.set_xticks(d["b_delay"]["delay_s"])
            ax.set_xticklabels(["0", "0.04", "0.10", "0.20"])
            ax.set_xlabel("延迟 / s", fontsize=FS, fontfamily=ZH, color=INK, labelpad=2)
        else:
            ax.set_xlim(-0.6, 2.6); ax.set_xticks([0, 1, 2]); ax.set_xticklabels(["整机", "对称", "共享"])
        _axis_rate(ax, ylabel="行驶成功率" if i == 0 else None)
        style_ticks(ax)
        if i:
            ax.tick_params(axis="y", labelleft=True)
        if pend[i]:
            _pending(ax)
        else:                                      # (b) 标志延迟：两个种子的均值连线，端点标数
            xs = d["b_delay"]["delay_s"]
            for net, mk, ms, dy, va in (("leg", "^", 9, 0.05, "bottom"), ("sym", "s", 7.5, -0.05, "top")):
                ys = d["b_delay"]["k2"][net]["mean"]
                ax.plot(xs, ys, color=C[net], marker=mk, ms=ms, lw=2.2, zorder=4, clip_on=False)
                for j in (0, len(xs) - 1):
                    ax.text(xs[j], ys[j] + dy, "%.3f" % ys[j], ha="center", va=va, fontsize=FS, fontfamily=EN, color=INK)
        # 分图标题：含变量 k 的拆成两段，避免中文与公式混排
        if "$" in titles[i]:
            head, tail = titles[i].split("$k$")
            t1 = fig.text(lefts[i], 0.935, head, ha="left", va="center", fontsize=FS_B, fontfamily=ZH, color=INK)
            fig.canvas.draw()
            e = t1.get_window_extent(fig.canvas.get_renderer())
            xn = e.x1 / fig.bbox.width
            t2 = fig.text(xn + 0.002, 0.935, "$k$" + tail.replace("）", ""), ha="left", va="center", fontsize=FS_B,
                          fontfamily=EN, color=INK)
            fig.canvas.draw()
            e2 = t2.get_window_extent(fig.canvas.get_renderer())
            fig.text(e2.x1 / fig.bbox.width, 0.935, "）", ha="left", va="center", fontsize=FS_B, fontfamily=ZH, color=INK)
        else:
            fig.text(lefts[i], 0.935, titles[i], ha="left", va="center", fontsize=FS_B, fontfamily=ZH, color=INK)
        fig.legend(handles=legends[i], loc="upper left", bbox_to_anchor=(lefts[i] - 0.004, 0.215), ncol=2, frameon=False,
                   prop={"family": ZH if i != 2 else ZH, "size": FS}, handlelength=1.3, handleheight=0.9,
                   handletextpad=0.4, columnspacing=0.9, borderaxespad=0.2)
    save(fig, "N6_three_checks")


# ------------------------------------------------------------------ B2 存活率与行驶成功率拆分（备用页）
def B2():
    d = DATA["survival_split"]
    Wc, Hc = 22.0, 10.2
    fig = plt.figure(figsize=(Wc / 2.54, Hc / 2.54))
    for i, ttl in enumerate(("存活率", "行驶成功率")):
        ax = fig.add_axes([0.085 + i * 0.49, 0.12, 0.41, 0.66])
        ax.set_xlim(-0.6, 1.6); ax.set_xticks([0, 1]); ax.set_xticklabels(["$k$ = 2", "$k$ = 3"])
        _axis_rate(ax, ylabel=None, top=1.27)
        ax.spines["left"].set_bounds(0, 1.0)
        if i == 0:
            if d.get("pending"):
                _pending(ax)
            else:
                _bars_main(ax, (2, 3), 0.22, d=d["survival"], gap=0.06)
                for c in ax.containers:
                    c.set_label("_nolegend_")
        else:
            _bars_main(ax, (2, 3), 0.22, gap=0.06)
            # _bars_main 把组画在 0、1 上
        style_ticks(ax)
        ax.tick_params(axis="x", length=0, pad=8)
        fig.text(0.085 + i * 0.49, 0.84, ttl, ha="left", va="center", fontsize=FS_B, fontfamily=ZH, color=INK)
        if i == 1:
            h, l = ax.get_legend_handles_labels()
            h.append(Line2D([0], [0], marker="o", ls="none", mfc="white", mec=INK, ms=7, mew=1.1))
            l.append("单个随机种子")
            fig.legend(h, l, frameon=False, prop={"family": ZH, "size": FS}, handlelength=1.2, handleheight=0.9,
                       handletextpad=0.5, borderaxespad=0.0, loc="upper left", bbox_to_anchor=(0.08, 0.995), ncol=4,
                       columnspacing=1.4)
    save(fig, "B2_survival_split")


# ------------------------------------------------------------------ B7 失效 4 个电机时的回合构成（备用页）
def B7():
    d = DATA["k4_outcomes"]
    Wc, Hc = 26.0, 9.6
    fig = plt.figure(figsize=(Wc / 2.54, Hc / 2.54))
    ax = fig.add_axes([0.215, 0.27, 0.765, 0.71])
    rows = d["rows"]                 # 每行：网络、种子数、行驶成功、存活但速度不达标、摔倒（各有效种子的平均）
    YP = [4.8, 3.0, 1.2]
    for i, (net, nseed, succ, slow, fall) in enumerate(rows):
        y = YP[i]
        left = 0.0
        for j, (v, fc, hatch, tc) in enumerate(((succ, C[net], HATCH[net], "white"), (slow, "#E3E7EB", None, INK),
                                               (fall, "white", None, INK))):
            ax.barh(y, v, left=left, height=1.05, color=fc, hatch=hatch, edgecolor="#333333", lw=0.8, zorder=2)
            ax.text(left + v / 2, y, "%.3f" % v, ha="center", va="center", fontsize=FS, fontfamily=EN, color=tc,
                    zorder=4, bbox=dict(fc=C[net], ec="none", pad=1.5) if (j == 0 and hatch) else None)
            left += v
    ax.set_yticks(YP)
    ax.set_ylim(0.3, 5.7)
    ax.set_yticklabels([NAME[r[0]] for r in rows])
    ax.set_xlim(0, 1.0)
    ax.set_xticks([0, 0.2, 0.4, 0.6, 0.8, 1.0])
    for s in ("top", "right", "left"):
        ax.spines[s].set_visible(False)
    ax.tick_params(axis="y", length=0)
    style_ticks(ax)
    hs = [Patch(fc="#8F8F8F", ec="#333333", label="行驶成功"), Patch(fc="#E3E7EB", ec="#333333", label="存活但速度不达标"),
          Patch(fc="white", ec="#333333", label="判为摔倒")]
    fig.legend(handles=hs, loc="lower left", bbox_to_anchor=(0.21, -0.015), ncol=3, frameon=False,
               prop={"family": ZH, "size": FS}, handlelength=1.3, handleheight=0.9, columnspacing=1.6)
    save(fig, "B7_k4_outcomes")


# ------------------------------------------------------------------ 图例色块（幻灯片上网络名前的小方块）
def swatch():
    for net in ("plain", "sym", "leg"):
        fig, ax = canvas(0.6, 0.6)
        ax.add_patch(Rectangle((0.03, 0.03), 0.54, 0.54, fc=C[net], ec="#333333", lw=0.8, hatch=HATCH[net]))
        fig.savefig(os.path.join(HERE, "swatch_%s.png" % net), dpi=DPI, facecolor="white")
        plt.close(fig)
    print("saved swatch_*")


FIGS = [swatch, fig3_1s, N1, N2, N3, fig3_3s, N4, N5, N6, B2, B7]

if __name__ == "__main__":
    sel = sys.argv[1:]
    for f in FIGS:
        nm = f.__name__
        if not sel or any(nm.startswith(s) for s in sel):
            f()
