# -*- coding: utf-8 -*-
"""答辩 PPT 第 2 版的全部图。输出到 figs/v2/（PNG 300 dpi 与 SVG）。
用法：python make_defense_figs_v2.py [图名前缀 ...]
数字一律取 figs/defense_fig_data.json（由 read_readout.py 从读数目录生成）。
每幅图按“放到页面上的实际大小”（厘米）出图，页面上 1:1 插入，所以图内字号就是页面上的字号。
全篇只有一个机器人俯视符号（robot()）。颜色与字号见 DESIGN_v2.md 第 2 节。
"""
from __future__ import unicode_literals
import csv
import io
import json
import os
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, FancyBboxPatch, Polygon, Rectangle

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "v2")
MEDIA = os.path.normpath(os.path.join(HERE, "..", "..", "media", "isaac"))
D = json.load(io.open(os.path.join(HERE, "defense_fig_data.json"), encoding="utf-8"))

ZH = "Microsoft YaHei"
plt.rcParams["font.family"] = ZH
plt.rcParams["font.sans-serif"] = [ZH]
plt.rcParams["axes.unicode_minus"] = False
plt.rcParams["svg.fonttype"] = "none"
plt.rcParams["hatch.linewidth"] = 0.8

INK, GRAY, WEAK = "#1A1A1A", "#5C6570", "#8A9199"
GRID, TINT = "#D5D9DE", "#F3F4F6"
C = {"plain": "#A9AEB5", "sym": "#1B4965", "leg": "#D9731A", "fix": "#7A4E9E", "nobit": "#B9A3CF", "fair": "#6C9CC0"}
LEG_TINT, RED = "#FBE9D7", "#B03A2E"
NAME = {"plain": "整机网络", "sym": "对称网络", "leg": "共享网络", "fair": "对称网络（统一输入）", "fix": "无前后换位"}
ORDER = ["plain", "sym", "leg"]
LW = 1.5
WARN = []


def canvas(w, h):
    """w、h 为厘米；坐标单位即厘米，原点在左下。"""
    fig = plt.figure(figsize=(w / 2.54, h / 2.54))
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, w); ax.set_ylim(0, h); ax.axis("off")
    return fig, ax


def T(ax, x, y, s, fs=18, color=INK, ha="center", va="center", **kw):
    return ax.text(x, y, s, fontsize=fs, color=color, ha=ha, va=va, **kw)


def box(ax, x, y, w, h, ec=INK, fc="white", lw=LW, r=0.15):
    ax.add_patch(FancyBboxPatch((x + r, y + r), w - 2 * r, h - 2 * r, boxstyle="round,pad=%.3f" % r, ec=ec, fc=fc, lw=lw, zorder=3))


def arrow(ax, p0, p1, color=INK, lw=LW):
    ax.annotate("", xy=p1, xytext=p0, zorder=4,
                arrowprops=dict(arrowstyle="-|>,head_width=0.28,head_length=0.55", color=color, lw=lw, shrinkA=0, shrinkB=0))


def line(ax, pts, color=INK, lw=LW, ls="-", z=2):
    ax.plot([p[0] for p in pts], [p[1] for p in pts], color=color, lw=lw, ls=ls, solid_capstyle="round", solid_joinstyle="round", zorder=z)


def swatch(ax, x, y, net, size=0.5):
    ax.add_patch(Rectangle((x, y - size / 2), size, size, fc=C[net], ec="none", zorder=3))


def save(fig, name, min_fs=14):
    if not os.path.isdir(OUT):
        os.makedirs(OUT)
    fig.canvas.draw()
    r = fig.canvas.get_renderer()
    bb = fig.bbox
    for t in fig.findobj(matplotlib.text.Text):
        if not t.get_text().strip() or not t.get_visible():
            continue
        e = t.get_window_extent(r)
        if e.x0 < bb.x0 - 1 or e.x1 > bb.x1 + 1 or e.y0 < bb.y0 - 1 or e.y1 > bb.y1 + 1:
            WARN.append("%s 文字超出画布: %r" % (name, t.get_text()))
        if t.get_fontsize() < min_fs:
            WARN.append("%s 字号 %.0f 小于 %d: %r" % (name, t.get_fontsize(), min_fs, t.get_text()))
    fig.savefig(os.path.join(OUT, name + ".png"), dpi=300)
    fig.savefig(os.path.join(OUT, name + ".svg"))
    plt.close(fig)
    print("saved", name)


# ------------------------------------------------------------------ 机器人俯视符号
LEGS = {"FL": (-1, 1), "FR": (1, 1), "RL": (-1, -1), "RR": (1, -1)}
LEG_ZH = {"FL": "左前腿", "FR": "右前腿", "RL": "左后腿", "RR": "右后腿"}
GAPS = (0.6, 1.15, 1.7, 2.3)         # 髋、大腿、小腿、轮到机身侧边的距离（× s）
JOINT = ["髋", "大腿", "小腿", "轮"]


def joint_xy(cx, cy, s, leg, j):
    sx, sy = LEGS[leg]
    return cx + sx * (0.5 * s + GAPS[j] * s), cy + sy * (0.55 * s + 0.12 * s * GAPS[j])


def robot(ax, cx, cy, s, failed=(), names=False, name_fs=16, lw=LW, name_off=0.95):
    """failed: [(腿, 关节序号 0–3)]。整体宽约 6.0 s，高约 2.4 s。"""
    for leg, (sx, sy) in LEGS.items():
        x0, y0 = cx + sx * 0.5 * s, cy + sy * 0.55 * s
        x1, y1 = joint_xy(cx, cy, s, leg, 3)
        line(ax, [(x0, y0), (x1, y1)], color=INK, lw=lw, z=2)
    box(ax, cx - 0.5 * s, cy - 0.95 * s, s, 1.9 * s, ec=INK, fc=TINT, lw=lw, r=0.12 * s)
    ax.add_patch(Polygon([(cx, cy + 0.72 * s), (cx - 0.2 * s, cy + 0.38 * s), (cx + 0.2 * s, cy + 0.38 * s)], fc=INK, ec="none", zorder=5))
    for leg in LEGS:
        for j in range(4):
            x, y = joint_xy(cx, cy, s, leg, j)
            bad = (leg, j) in failed
            fc = RED if bad else ("#4A4F55" if j == 3 else "white")
            ax.add_patch(Circle((x, y), 0.21 * s, fc=fc, ec=RED if bad else INK, lw=lw, zorder=6))
    if names:
        for leg, (sx, sy) in LEGS.items():
            x, y = joint_xy(cx, cy, s, leg, 2)
            T(ax, x, y + sy * (name_off if not isinstance(name_off, dict) else name_off[leg]) * s, LEG_ZH[leg], fs=name_fs, color=GRAY)


EX = [("FL", 0), ("RL", 2), ("FR", 3)]     # 论文中的示例组合 {0, 10, 13}：左前腿髋、左后腿小腿、右前腿轮


# ------------------------------------------------------------------ 第 1、2 页
def cover_symbol():
    fig, ax = canvas(15.0, 9.0)
    robot(ax, 7.5, 4.5, 2.2, lw=2.0)
    save(fig, "P1_symbol")


def P2():
    # 没有渲染图时的主图：大符号，带腿名与一条腿上的关节名
    w, h = 17.6, 12.4
    fig, ax = canvas(w, h)
    s, cx, cy = 2.5, w / 2, 6.3
    robot(ax, cx, cy, s, failed=EX, names=True, name_fs=18, lw=2.0, name_off={"FL": 0.85, "FR": 0.85, "RL": 1.2, "RR": 1.2})
    yl = joint_xy(cx, cy, s, "RR", 3)[1] - 1.55
    for j in range(4):                       # 右后腿上标关节名（同一基线）
        x, y = joint_xy(cx, cy, s, "RR", j)
        line(ax, [(x, y - 0.21 * s - 0.1), (x, yl + 0.5)], color=GRAY, lw=1.0)
        T(ax, x, yl, JOINT[j], fs=18)
    T(ax, cx, cy + 0.95 * s + 0.7, "前进方向", fs=16, color=GRAY)
    x, y = joint_xy(cx, cy, s, "FL", 0)
    line(ax, [(x, y + 0.21 * s + 0.1), (x, 11.2)], color=RED, lw=1.2)
    T(ax, x - 0.3, 11.75, "失效：输出力矩突降为零", fs=18, color=RED)
    save(fig, "P2_robot")
    # 有渲染图时放在右栏的小符号
    fig, ax = canvas(10.7, 5.6)
    robot(ax, 5.35, 2.8, 1.3, failed=EX, names=True, name_fs=16)
    save(fig, "P2_symbol")
    # 与近景渲染图（S2）同一组失效：左前髋、左前小腿、左后小腿
    fig, ax = canvas(10.7, 5.6)
    robot(ax, 5.35, 2.8, 1.3, failed=[("FL", 0), ("FL", 2), ("RL", 2)], names=True, name_fs=16)
    save(fig, "P2_symbol_s2")


# ------------------------------------------------------------------ 第 3 页：闭环框图
def _loop(name, w, h=9.9, wide=True):
    fig, ax = canvas(w, h)
    b1, b2, b3 = (4.4, 3.2, 4.0) if wide else (3.3, 2.9, 3.7)
    xin = 5.75                                   # 输入列右缘
    g = (w - xin - 1.0 - b1 - b2 - b3) / 2.0
    x1 = xin + 1.0; x2 = x1 + b1 + g; x3 = x2 + b2 + g
    yc, bh = 6.3, 3.4
    ins = [("机身姿态与角速度", INK), ("关节位置与速度", INK), ("速度指令", INK), ("失效标志（16 位）", RED)]
    for i, (t, c) in enumerate(ins):
        T(ax, xin - 0.35, yc + 1.5 - i * 1.0, t, fs=18, color=c, ha="right")
    line(ax, [(xin - 0.15, yc + 1.9), (xin, yc + 1.9), (xin, yc - 1.9), (xin - 0.15, yc - 1.9)], lw=LW)
    arrow(ax, (xin, yc), (x1, yc))
    for x, bw, t1, t2, fc, lw in ((x1, b1, "策略网络", "50 Hz", TINT, 2.0), (x2, b2, "PD 控制", "200 Hz", "white", LW),
                                  (x3, b3, "Go2-W", "Isaac Lab 仿真", "white", LW)):
        box(ax, x, yc - bh / 2, bw, bh, fc=fc, lw=lw)
        T(ax, x + bw / 2, yc + 0.45, t1, fs=20 if wide else 18, zorder=6)
        T(ax, x + bw / 2, yc - 0.55, t2, fs=16 if wide or len(t2) < 8 else 14, color=GRAY, zorder=6)
    arrow(ax, (x1 + b1, yc), (x2, yc)); arrow(ax, (x2 + b2, yc), (x3, yc))
    yl = yc + 0.6 if wide else yc + bh / 2 + 0.5
    T(ax, x1 + b1 + g / 2, yl, "16 个电机的目标值", fs=16)
    T(ax, x2 + b2 + g * (0.3 if wide else 0.5), yl, "力矩", fs=16)
    xm = x2 + b2 + g * (0.68 if wide else 0.42)                        # 红色断开符号
    line(ax, [(xm - 0.22, yc - 0.42), (xm + 0.22, yc + 0.42)], color=RED, lw=2.5, z=7)
    line(ax, [(xm - 0.22 + 0.3, yc - 0.42), (xm + 0.22 + 0.3, yc + 0.42)], color=RED, lw=2.5, z=7)
    line(ax, [(xm + 0.15, yc - 0.5), (xm + 0.15, 3.55)], color=RED, lw=1.0)
    if wide:
        T(ax, min(xm + 0.15, w - 3.6), 3.1, "失效：所选电机的力矩为零", fs=16, color=RED)
    else:                                       # 窄版：文字放在引线左侧，不压反馈线
        T(ax, xm - 0.05, 3.1, "失效：所选电机的力矩为零", fs=16, color=RED, ha="right")
    yf = 1.3                                    # 反馈线
    line(ax, [(x3 + b3 / 2, yc - bh / 2), (x3 + b3 / 2, yf), (2.4, yf)])
    arrow(ax, (2.4, yf), (2.4, yc - 2.3))
    T(ax, (2.4 + x3 + b3 / 2) / 2, yf + 0.45, "状态", fs=16)
    save(fig, name)


def _loop_narrow(name, w=18.9, h=9.9):
    """有并行仿真图时用的窄版：三路输入各自进入策略网络，状态反馈只指向状态两项。"""
    fig, ax = canvas(w, h)
    xin = 5.3
    x1, b1 = 5.9, 3.0
    x2, b2 = 10.6, 2.7
    x3, b3 = 15.1, 3.7
    yc = 6.2
    box(ax, x1, 4.0, b1, 4.4, fc=TINT, lw=2.0)
    T(ax, x1 + b1 / 2, yc + 0.45, "策略网络", fs=16, zorder=6); T(ax, x1 + b1 / 2, yc - 0.55, "50 Hz", fs=14, color=GRAY, zorder=6)
    for x, bw, t1, t2 in ((x2, b2, "PD 控制", "200 Hz"), (x3, b3, "Go2-W", "Isaac Lab 仿真")):
        box(ax, x, yc - 1.6, bw, 3.2, fc="white", lw=LW)
        T(ax, x + bw / 2, yc + 0.45, t1, fs=16, zorder=6); T(ax, x + bw / 2, yc - 0.55, t2, fs=14, color=GRAY, zorder=6)
    # 输入三路：失效标志、速度指令、状态（两项）
    yflag, ycmd, ys1, ys2 = 7.8, 6.6, 5.4, 4.65
    T(ax, xin - 0.08, yflag + 0.33, "失效标志（16 位）", fs=16, color=RED, ha="right"); T(ax, xin - 0.3, yflag - 0.33, "哪几个电机失效", fs=16, color=RED, ha="right"); arrow(ax, (xin - 0.1, yflag), (x1, yflag), color=RED)
    T(ax, xin - 0.3, ycmd, "速度指令", fs=16, ha="right"); arrow(ax, (xin - 0.1, ycmd), (x1, ycmd))
    T(ax, xin - 0.3, ys1, "机身姿态与角速度", fs=16, ha="right"); T(ax, xin - 0.3, ys2, "关节位置与速度", fs=16, ha="right")
    ysm = (ys1 + ys2) / 2
    line(ax, [(xin - 0.22, ys1 + 0.35), (xin - 0.1, ys1 + 0.35), (xin - 0.1, ys2 - 0.35), (xin - 0.22, ys2 - 0.35)], lw=LW)
    arrow(ax, (xin - 0.1, ysm), (x1, ysm))
    # 前向
    arrow(ax, (x1 + b1, yc), (x2, yc)); arrow(ax, (x2 + b2, yc), (x3, yc))
    T(ax, (x1 + b1 + x2) / 2, yc + 0.5, "目标值", fs=14)
    T(ax, x2 + b2 + 0.6, yc + 0.5, "力矩", fs=14)
    xm = x2 + b2 + 1.25                                             # 红色断开符号
    line(ax, [(xm - 0.2, yc - 0.4), (xm + 0.2, yc + 0.4)], color=RED, lw=2.5, z=7)
    line(ax, [(xm - 0.2 + 0.28, yc - 0.4), (xm + 0.2 + 0.28, yc + 0.4)], color=RED, lw=2.5, z=7)
    line(ax, [(xm + 0.14, yc - 0.5), (xm + 0.14, 3.15)], color=RED, lw=1.0)
    T(ax, xm + 0.5, 2.7, "失效：所选电机的力矩为零", fs=16, color=RED, ha="right")
    # 状态反馈：只回到状态两项的下方
    yf, xf = 1.2, 2.6
    line(ax, [(x3 + b3 / 2, yc - 1.6), (x3 + b3 / 2, yf), (xf, yf)])
    arrow(ax, (xf, yf), (xf, ys2 - 0.5))
    T(ax, (xf + x3 + b3 / 2) / 2, yf + 0.45, "状态", fs=16)
    save(fig, name)


def P3():
    _loop("P3_loop_wide", 30.56, wide=True)
    _loop_narrow("P3_loop")


# ------------------------------------------------------------------ 第 4 页：三种网络
def _nets(name, h, s, cap_fs=18):
    w, cw, gap = 30.56, 9.86, 0.49
    fig, ax = canvas(w, h)
    caps = {"plain": "调用 1 次\n直接输出 16 个电机的指令", "sym": "调用 2 次再取平均\n左右镜像的情形，动作也互为镜像", "leg": "调用 4 次，每次读入整机状态\n只输出本腿的 4 个电机的指令"}
    ycap = 1.0; yb0 = 3.55 if h > 9 else 3.2; bh = 1.25 if h > 9 else 1.15; ytop = h - 0.55; yr = ytop - 0.9 - 1.3 * s
    for i, net in enumerate(ORDER):
        cx = i * (cw + gap) + cw / 2
        tw = 0.846 * 4 + 0.75                                  # 色块 + 4 个 24 磅汉字
        swatch(ax, cx - tw / 2, ytop, net, 0.5)
        T(ax, cx - tw / 2 + 0.75, ytop, NAME[net], fs=24, ha="left")
        robot(ax, cx, yr, s)
        col = C[net] if net != "plain" else "#7C838B"
        ybt = yb0 + bh
        if net == "plain":
            bw = 5.2
            # 四条腿的线汇成一束
            for leg, (sx, sy) in LEGS.items():
                x, y = joint_xy(cx, yr, s, leg, 3)
                ym = yr - 1.3 * s - (0.3 if sy < 0 else 0.6)
                xe = cx + sx * (0.12 if sy < 0 else 0.36)
                xo = x + sx * (0.0 if sy < 0 else 0.45 * s)
                if sy > 0:
                    line(ax, [(x + sx * 0.21 * s, y), (xo, y), (xo, ym), (xe, ym), (xe, ybt + 0.6)], color=col)
                else:
                    line(ax, [(x, y - 0.21 * s), (x, ym), (xe, ym), (xe, ybt + 0.6)], color=col)
            arrow(ax, (cx, ybt + 0.6), (cx, ybt), color=col)
            line(ax, [(cx - 0.36, ybt + 0.6), (cx + 0.36, ybt + 0.6)], color=col)
            box(ax, cx - bw / 2, yb0, bw, bh, ec=col, lw=2.0)
            T(ax, cx, yb0 + bh / 2, "整机网络", fs=20, zorder=6)
            arrow(ax, (cx, yb0), (cx, yb0 - (1.3 if h > 9 else 1.1)))
        elif net == "sym":
            bw = 6.4
            y0 = yr - 0.95 * s
            ym = y0 - 0.45
            for sx, lab, ha in ((-1, "原输入", "right"), (1, "镜像输入", "left")):
                xe = cx + sx * 1.9
                line(ax, [(cx, y0), (cx, ym), (xe, ym)], color=col)
                arrow(ax, (xe, ym), (xe, ybt), color=col)
                T(ax, xe - sx * 0.25 if False else xe + sx * 0.25, (ym + ybt) / 2 - 0.05, lab, fs=16, color=GRAY, ha="left" if sx > 0 else "right")
            box(ax, cx - bw / 2, yb0, bw, bh, ec=col, lw=2.0)
            T(ax, cx, yb0 + bh / 2, "同一个整机网络", fs=20, zorder=6)
            arrow(ax, (cx, yb0), (cx, yb0 - (1.3 if h > 9 else 1.1)))
        else:
            # 四次调用都从整机取状态；①–④ 的顺序与第 5 页的四格一致（左前、右前、左后、右后）
            bw = 9.0
            y0 = yr - 0.95 * s
            ym = ybt + (1.25 if h > 9 else 0.95)
            line(ax, [(cx, y0), (cx, ym)], color=col)
            xs = [cx - 4.0 + 2.15 * j for j in range(4)]
            line(ax, [(min(xs[0], cx), ym), (max(xs[3], cx), ym)], color=col)
            if h > 9:
                T(ax, cx - 0.25, (yr - 1.35 * s + ym) / 2, "整机状态", fs=16, color=GRAY, ha="right")
                T(ax, cx + 0.25, (yr - 1.35 * s + ym) / 2, "本腿排第一", fs=16, color=GRAY, ha="left")
            for xe, t in zip(xs, ("①左前", "②右前", "③左后", "④右后")):
                arrow(ax, (xe, ym), (xe, ybt), color=col)
                T(ax, xe + 0.18, (ym + ybt) / 2 + 0.05, t, fs=14, color=INK, ha="left")
            box(ax, cx - bw / 2, yb0, bw, bh, ec=col, fc=LEG_TINT, lw=2.0)
            T(ax, cx, yb0 + bh / 2, "腿网络", fs=20, zorder=6)
            arrow(ax, (cx, yb0), (cx, yb0 - (1.3 if h > 9 else 1.1)))
        T(ax, cx, ycap, caps[net], fs=cap_fs, linespacing=1.25)
    save(fig, name)


def P4():
    _nets("P4_networks", 10.5, 0.68)
    _nets("P4_networks_short", 8.6, 0.5)
    # 9 页版：闭环框图压成一条横带
    w, h = 30.56, 2.9
    fig, ax = canvas(w, h)
    yc = 1.75
    T(ax, 0, yc, "状态与失效标志", fs=16, ha="left")
    xs = [(5.2, 5.6, "策略网络　50 Hz", TINT), (15.6, 5.6, "PD 控制　200 Hz", "white"), (23.4, 7.1, "Go2-W，Isaac Lab 仿真", "white")]
    arrow(ax, (4.2, yc), (5.2, yc))
    for x, bw, t, fc in xs:
        box(ax, x, yc - 0.75, bw, 1.5, fc=fc, lw=2.0 if fc == TINT else LW)
        T(ax, x + bw / 2, yc, t, fs=16, zorder=6)
    arrow(ax, (10.8, yc), (15.6, yc)); T(ax, 13.2, yc + 0.45, "16 个电机的目标值", fs=14)
    arrow(ax, (21.2, yc), (23.4, yc)); T(ax, 22.3, yc + 0.45, "力矩", fs=14)
    line(ax, [(27.0, yc - 0.75), (27.0, 0.35), (2.0, 0.35)]); arrow(ax, (2.0, 0.35), (2.0, yc - 0.45))
    save(fig, "P4_band")


# ------------------------------------------------------------------ 第 5 页：观测对齐
def _flag16(ax, x, y, w, h, leg_idx, names=True, legs=True):
    """16 格失效标志：按髋、大腿、小腿、轮分四组，每组 4 格（左前、右前、左后、右后）。"""
    gg = 0.35; gw = (w - 3 * gg) / 4; cw = gw / 4
    for g in range(4):
        gx = x + g * (gw + gg)
        for c in range(4):
            bad = (g == 2 and c == leg_idx)
            ax.add_patch(Rectangle((gx + c * cw, y), cw, h, fc=RED if bad else "white", ec=INK, lw=1.0, zorder=3))
        if names:
            T(ax, gx + gw / 2, y + h + 0.4, JOINT[g], fs=14, color=GRAY)
        if legs and g == 2:                      # 失效所在的那一组下面写明四格各是哪条腿
            T(ax, gx + (leg_idx + 0.5) * cw, y - 0.5, ("左前腿", "右前腿", "左后腿", "右后腿")[leg_idx], fs=16, color=RED)


def _slot4(ax, x, y, w, h, bad_slot, bad_joint=2, fs=16):
    """四大格：本腿、对侧腿、同侧腿、对角腿；每格下沿四个小圆点代表该腿的四个电机。"""
    cw = w / 4
    for i, t in enumerate(["本腿", "对侧腿", "同侧腿", "对角腿"]):
        ax.add_patch(Rectangle((x + i * cw, y), cw, h, fc=LEG_TINT if i == 0 else "white", ec=INK, lw=1.0, zorder=3))
        T(ax, x + (i + 0.5) * cw, y + h * 0.7, t, fs=fs, zorder=5)
        for j in range(4):
            bad = (i == bad_slot and j == bad_joint)
            ax.add_patch(Circle((x + i * cw + cw * (0.2 + 0.2 * j), y + h * 0.26), 0.18 if fs >= 16 else 0.15, fc=RED if bad else "white", ec=RED if bad else GRAY, lw=1.0, zorder=5))
    ax.add_patch(Rectangle((x + bad_slot * cw, y), cw, h, fc="none", ec=RED, lw=2.0, zorder=6))


def P5():
    h = 11.0
    y1, y2 = 7.75, 2.75                           # 两行的中心高度
    # 左：失效情形 + 整机网络读到的失效标志
    w = 17.9
    fig, ax = canvas(w, h)
    for yc, leg in ((y1, "FL"), (y2, "RR")):
        robot(ax, 3.1, yc + 0.15, 0.95, failed=[(leg, 2)])
        T(ax, 3.1, yc - 1.95, LEG_ZH[leg] + "小腿电机失效", fs=18)
    x0, sw, sh = 7.7, 10.15, 1.5
    swatch(ax, x0, h - 0.5, "plain", 0.5)
    T(ax, x0 + 0.75, h - 0.5, "整机网络读到的失效标志", fs=20, ha="left")
    _flag16(ax, x0, y1 - sh / 2, sw, sh, 0)
    _flag16(ax, x0, y2 - sh / 2, sw, sh, 3, names=False)
    ym = (y1 + y2) / 2
    T(ax, x0 + 1.1, ym - 0.15, "≠", fs=36)
    T(ax, x0 + 2.2, ym - 0.15, "两种不同的输入，分别去学", fs=18, ha="left")
    save(fig, "P5_left")
    # 右：共享网络中失效的那条腿读到的
    w = 11.63
    fig, ax = canvas(w, h)
    swatch(ax, 0, h - 0.5, "leg", 0.5)
    T(ax, 0.72, h - 0.5, "共享网络：失效腿读到的失效标志", fs=20, ha="left")
    sw, sh = 8.3, 2.1
    _slot4(ax, 0, y1 - sh / 2, sw, sh, 0)
    _slot4(ax, 0, y2 - sh / 2, sw, sh, 0)
    ym = (y1 + y2) / 2
    T(ax, 1.1, ym - 0.15, "=", fs=36, color=C["leg"])
    T(ax, 2.2, ym - 0.15, "同一位置", fs=18, ha="left")
    bx = 9.35
    box(ax, bx, y2 - 1.2, w - bx - 0.03, y1 - y2 + 2.4, ec=C["leg"], fc=LEG_TINT, lw=2.0)
    T(ax, (bx + w) / 2, ym, "腿\n网\n络", fs=20, zorder=6, linespacing=1.3)
    arrow(ax, (sw + 0.1, y1), (bx, y1), color=C["leg"]); arrow(ax, (sw + 0.1, y2), (bx, y2), color=C["leg"])
    save(fig, "P5_right")


# ------------------------------------------------------------------ 第 6 页：一个回合
def _episode_files():
    p = os.path.join(OUT, "media", "V1_k3main_steps.csv")      # 由 prep_media_v2.py 从素材目录复制
    return p if os.path.isfile(p) else None


def P6():
    ep = _episode_files()
    if ep:
        # 录像回合的逐步数据：三种网络沿指令方向的速度（0.5 s 滑动平均），第 6–20 s 的平均值写在右侧
        w, h = 30.56, 5.0
        col = {"plain": "phc", "sym": "msym", "leg": "lsc"}
        rows = list(csv.DictReader(io.open(ep, encoding="utf-8-sig")))
        t = [float(r["time_s"]) for r in rows]; cmd = float(rows[0]["cmd_speed_mps"])
        fig = plt.figure(figsize=(w / 2.54, h / 2.54))
        ax = fig.add_axes([0.13, 0.2, 0.575, 0.64])
        ax.axvspan(6, 20, color=TINT, zorder=0)
        k = int(round(0.5 / (t[1] - t[0])))
        means = {}
        for net in ORDER:
            v = [float(r["v_along_cmd_%s_mps" % col[net]]) for r in rows]
            vs = [sum(v[max(0, i - k + 1):i + 1]) / len(v[max(0, i - k + 1):i + 1]) for i in range(len(v))]
            ax.plot(t, vs, color=C[net], lw=2.6 if net == "leg" else 2.2, zorder=4 if net == "leg" else 3, solid_capstyle="round")
            sel = [x for x, tt in zip(v, t) if tt >= 6.0]
            means[net] = sum(sel) / len(sel)
        ax.axhline(cmd, color=INK, lw=1.0, ls="--", zorder=2)
        ax.plot([6, 20], [cmd / 2, cmd / 2], color=GRAY, lw=1.2, ls=":", zorder=2)
        ax.axvline(5, color=RED, lw=1.6, zorder=5)
        ax.set_xlim(0, 20); ax.set_ylim(-0.12, 1.3)
        ax.set_xticks([0, 5, 10, 15, 20]); ax.set_xticklabels(["0", "5", "10", "15", "20 s"], fontsize=14)
        ax.set_yticks([0, cmd / 2, cmd]); ax.set_yticklabels(["0", "指令的一半", "指令 %.2f" % cmd], fontsize=14)
        fig.text(0.0095, 0.52, "速度（m/s）", fontsize=14, color=INK, ha="center", va="center", rotation=90)
        ax.text(5, 1.34, "第 5 s　电机失效", color=RED, fontsize=14, ha="center", va="bottom")
        for sp in ("top", "right"):
            ax.spines[sp].set_visible(False)
        ax.tick_params(length=4, width=1.0)
        # 右侧：第 6–20 s 的平均速度，顺序固定为整机、对称、共享
        fig.text(0.735, 0.90, "第 6–20 s 平均速度（m/s）", fontsize=14, color=GRAY, ha="left", va="center")
        for i, net in enumerate(ORDER):
            y = 0.70 - i * 0.2
            fig.patches.append(Rectangle((0.735, y - 0.006 * w / h), 0.012, 0.012 * w / h, transform=fig.transFigure, fc=C[net], ec="none"))
            fig.text(0.755, y, NAME[net], fontsize=16, color=INK, ha="left", va="center")
            fig.text(0.841, y, "%.2f" % means[net], fontsize=20 if net == "leg" else 16, fontweight="bold" if net == "leg" else "normal", color=INK, ha="left", va="center")
            ok = means[net] >= cmd / 2
            fig.text(0.907, y, "行驶成功" if ok else "速度不达标", fontsize=14, color=INK if ok else GRAY, ha="left", va="center")
        io.open(os.path.join(OUT, "media", "V1_means.json"), "w", encoding="utf-8").write(
            json.dumps({"cmd": round(cmd, 4), "mean_6_20": dict((n, round(means[n], 4)) for n in ORDER)}, ensure_ascii=False))
        save(fig, "P6_speed")
        return
    # 没有回合数据：只画评测回合的时间线与判据（不画任何速度曲线）
    w, h = 30.56, 9.4
    fig = plt.figure(figsize=(w / 2.54, h / 2.54))
    ax = fig.add_axes([0.105, 0.17, 0.875, 0.66])
    ax.axvspan(6, 20, color=TINT, zorder=0)
    ax.axhline(1.0, color=INK, lw=1.2, ls="--", zorder=2)
    ax.plot([6, 20], [0.5, 0.5], color=GRAY, lw=1.5, ls=":", zorder=2)
    ax.axvline(5, color=RED, lw=2.0, zorder=3)
    ax.text(5, 1.36, "第 5 s　电机失效", color=RED, fontsize=20, ha="center", va="bottom")
    ax.text(2.5, 0.62, "正常行驶", fontsize=18, ha="center", color=INK)
    ax.text(13, 1.36, "第 6–20 s　统计平均速度", fontsize=18, ha="center", va="bottom", color=GRAY)
    ax.text(13, 0.74, "平均速度不低于指令的一半，且全程不倒：行驶成功", fontsize=18, ha="center", va="center", color=INK)
    ax.text(13, 0.25, "低于指令的一半，或中途倒下：不算成功", fontsize=18, ha="center", va="center", color=GRAY)
    ax.annotate("", xy=(6, 1.17), xytext=(5, 1.17), arrowprops=dict(arrowstyle="<->", color=GRAY, lw=1.0))
    ax.text(5.5, 1.2, "1 s", fontsize=14, color=GRAY, ha="center", va="bottom")
    ax.set_xlim(0, 20); ax.set_ylim(0, 1.32)
    ax.set_xticks([0, 5, 10, 15, 20]); ax.set_xticklabels(["0", "5", "10", "15", "20 s"], fontsize=16)
    ax.set_yticks([0, 0.5, 1.0]); ax.set_yticklabels(["0", "指令的一半", "速度指令"], fontsize=16)
    for sp in ("top", "right"):
        ax.spines[sp].set_visible(False)
    ax.spines["left"].set_linewidth(1.0); ax.spines["bottom"].set_linewidth(1.0)
    ax.tick_params(length=4, width=1.0)
    save(fig, "P6_criterion")


# ------------------------------------------------------------------ 柱图与折线图的公共部分
def _style(ax, fs=16, ylab="行驶成功率（%）"):
    for sp in ("top", "right"):
        ax.spines[sp].set_visible(False)
    ax.spines["left"].set_linewidth(1.0); ax.spines["bottom"].set_linewidth(1.0)
    ax.yaxis.grid(True, color=GRID, lw=0.75, zorder=0); ax.set_axisbelow(True)
    ax.tick_params(labelsize=fs, length=4, width=1.0, colors=INK)
    ax.tick_params(axis="x", length=0)
    if ylab:
        ax.set_ylabel(ylab, fontsize=fs, color=INK, labelpad=8)


def _dots(ax, x, vals, bw):
    n = len(vals)
    for i, v in enumerate(vals):
        dx = (i - (n - 1) / 2.0) * bw * 0.2
        ax.plot([x + dx], [v], marker="o", ms=7, mfc="white", mec=INK, mew=1.0, ls="none", zorder=5)


def _legend_row(fig, x, y, items, fs=16):
    """图上方左侧一行：色块加名字。items: [(net 或 None, 文字)]。x、y 为图比例坐标。"""
    ax = fig.add_axes([0, 0, 1, 1]); ax.axis("off"); ax.set_xlim(0, 1); ax.set_ylim(0, 1)
    W, H = fig.get_size_inches()
    for net, t in items:
        if net:
            ax.add_patch(Rectangle((x, y - 0.11 / H), 0.22 / W, 0.22 / H, fc=C[net], ec="none"))
        else:
            ax.plot([x + 0.11 / W], [y], marker="o", ms=7, mfc="white", mec=INK, mew=1.0)
        ax.text(x + 0.32 / W, y, t, fontsize=fs, va="center", color=INK)
        x += (0.32 + len(t) * fs / 72.0 + 0.4) / W


def pct(v):
    return "%.1f" % (float(v) * 100 + 1e-9)


def P7():
    w, h = 30.56, 9.35
    fig = plt.figure(figsize=(w / 2.54, h / 2.54))
    ax = fig.add_axes([0.075, 0.115, 0.915, 0.735])
    m = D["main"]
    groups = ["无失效", "失效 1 个", "失效 2 个", "失效 3 个", "失效 4 个"]
    bw = 0.25
    for gi in range(5):
        key = gi in (2, 3, 4)
        for ni, net in enumerate(ORDER):
            x = gi + (ni - 1) * (bw + 0.02)
            v = float(m["mean"][net][gi]) * 100
            ax.bar(x, v, bw, color=C[net], zorder=3)
            sv = [s * 100 for s in m["seeds"][net][gi]]
            _dots(ax, x, sv, bw)
            ax.text(x, max(sv + [v]) + 2.5, pct(m["mean"][net][gi]), ha="center", va="bottom",
                    fontsize=18, color=INK, zorder=6)
        if key:
            k = "k%d" % gi
            xs, xl = gi, gi + bw + 0.02
            top = max(s * 100 for s in m["seeds"]["leg"][gi]) + 18
            ax.plot([xs, xs, xl, xl], [top - 1.5, top, top, top - 1.5], color=C["leg"], lw=1.5, zorder=6)
            n_ = m["pp"][k] if k in m["pp"] else int(round(float(D["relative"]["vs_sym"][k]["diff"]) * 100))
            ax.text((xs + xl) / 2 + 0.03, top + 3.0, "+%d" % n_, fontsize=26, fontweight="bold", color=C["leg"], ha="right", va="baseline", zorder=6)
            ax.text((xs + xl) / 2 + 0.05, top + 3.0, "个百分点", fontsize=14, color=C["leg"], ha="left", va="baseline", zorder=6)
    ax.set_xticks(range(5)); ax.set_xticklabels(groups, fontsize=18)
    ax.set_ylim(0, 128); ax.set_yticks([0, 20, 40, 60, 80, 100]); ax.set_xlim(-0.5, 4.5)
    _style(ax)
    ax.spines["left"].set_bounds(0, 100)
    _legend_row(fig, 0.075, 0.905, [(n, NAME[n]) for n in ORDER] + [(None, "每一次训练")])
    save(fig, "P7_main")


def P8():
    w, h = 30.56, 10.9
    fig = plt.figure(figsize=(w / 2.54, h / 2.54))
    L = D["longrun"]; it = L["iters"]
    mk = {"leg": "^", "sym": "s", "plain": "o"}
    for pi, (k, ttl, ylim) in enumerate((("k2", "失效 2 个电机", (50, 92)), ("k3", "失效 3 个电机", (20, 62)))):
        ax = fig.add_axes([0.07 + pi * 0.5, 0.15, 0.42, 0.70])
        ref = L["nets"]["leg"][k]["mean"][0] * 100
        ax.plot([it[0], it[4] + 450], [ref, ref], color=C["leg"], lw=1.5, ls=(0, (5, 3)), zorder=2)
        for net in ORDER:
            e = L["nets"][net][k]
            for x, ss in zip(it, e["seeds"]):
                ax.plot([x] * len(ss), [s * 100 for s in ss], ls="none", marker="o", ms=5, mfc=C[net], mec="none", alpha=0.75, zorder=3)
            ys = [v * 100 for v in e["mean"]]
            ax.plot(it, ys, color=C[net], lw=2.5, marker=mk[net], ms=9, mfc=C[net], mec="white", mew=1.0, zorder=4)
        for net in ORDER:                                        # 名字写在第 10000–14500 次之间的线旁（共享在上，另两种在下）
            m1, m2 = [L["nets"][net][k]["mean"][i] * 100 for i in (1, 2)]
            ax.text((it[1] + it[2]) / 2.0 + (-150 if net == "leg" else 250), (m1 + m2) / 2.0 + (2.9 if net == "leg" else -2.9), NAME[net], fontsize=16, color=C[net] if net != "plain" else GRAY, va="center", ha="center", zorder=6)
        xr = D["efficiency"]["all"][k]["at5000"][0]            # 图上画的是各读点全部训练的均值，交点取同一口径
        # 两种口径（同批训练、全部训练）的插值结果取范围，与副标题的倍数、B3a 的表一致
        e2 = [D["efficiency"][c_]["k2"]["at5000"][0] for c_ in ("common", "all")] + [D["efficiency"][c_]["k3"]["at5000"][0] for c_ in ("common", "all")]
        RNG = "约 %.1f–%.1f 万次" % (min(e2) / 1e4, max(e2) / 1e4)
        assert RNG == "约 1.7–1.8 万次", RNG
        ax.plot([xr], [ref], marker="o", ms=15, mfc="none", mec=C["sym"], mew=1.8, zorder=5)
        ax.plot([xr, xr], [ylim[0], ref - (ylim[1] - ylim[0]) * 0.03], color=C["sym"], lw=1.2, ls=":", zorder=2)
        ax.text(xr - 250, ylim[0] + 1.6, RNG, fontsize=18, fontweight="bold", color=C["sym"], ha="right", va="bottom", zorder=6)
        ax.text(it[0], ref + 2.3, "%.1f" % ref, fontsize=16, color=INK, ha="center", va="bottom", zorder=6)
        yl, ys_ = L["nets"]["leg"][k]["mean"][1] * 100, L["nets"]["sym"][k]["mean"][1] * 100
        xb = it[1] + 520
        ax.plot([xb - 220, xb, xb, xb - 220], [yl, yl, ys_, ys_], color=C["leg"], lw=1.5, zorder=6)
        ax.text(xb + 250, yl - 1.9, "+%d" % D["main"]["pp"][k], fontsize=18, color=C["leg"], ha="left", va="center", zorder=6)
        ax.set_xlim(it[0] - 1500, it[4] + 900); ax.set_ylim(*ylim)
        ax.set_xticks(it); ax.set_xticklabels(["0.5", "1", "1.45", "1.9", "2.35"], fontsize=15)
        ax.set_yticks(range(ylim[0], ylim[1], 10))
        _style(ax, ylab="行驶成功率（%）" if pi == 0 else None)
        ax.tick_params(axis="x", length=4)
        ax.set_xlabel("训练迭代次数（万次）", fontsize=16, labelpad=6)
        ax.text(0.0, 1.06, ttl, transform=ax.transAxes, fontsize=20, ha="left", va="bottom")
        if pi:
            continue
        ax.plot([0.42, 0.50], [1.105, 1.105], transform=ax.transAxes, color=C["leg"], lw=1.5, ls=(0, (5, 3)), clip_on=False)
        ax.text(0.52, 1.105, "共享网络第 5000 次的水平", transform=ax.transAxes, fontsize=14, color=GRAY, ha="left", va="center")
    save(fig, "P8_curves")


def _pairs(name, w, h, labels, vals, diffs, weak=(), xlabel=None, ylab=True, left=0.13, legend=True):
    fig = plt.figure(figsize=(w / 2.54, h / 2.54))
    ax = fig.add_axes([left, 0.13, 0.985 - left, 0.73])
    bw = 0.34
    for gi, (vs, vl) in enumerate(vals):
        if gi in weak:
            ax.axvspan(gi - 0.47, gi + 0.47, color=TINT, zorder=0)
        ax.bar(gi - bw / 2 - 0.01, vs * 100, bw, color=C["sym"], zorder=3)
        ax.bar(gi + bw / 2 + 0.01, vl * 100, bw, color=C["leg"], zorder=3)
        d = float(diffs[gi]) * 100
        ax.text(gi, max(vs, vl) * 100 + 2.5, "%+.1f" % d, ha="center", va="bottom",
                fontsize=16 if gi in weak else 20, color=WEAK if gi in weak else C["leg"], zorder=6)
    ax.set_xticks(range(len(labels))); ax.set_xticklabels(labels, fontsize=16)
    ax.set_ylim(0, 100); ax.set_yticks([0, 20, 40, 60, 80, 100]); ax.set_xlim(-0.55, len(labels) - 0.45)
    _style(ax, ylab="行驶成功率（%）" if ylab else None)
    if xlabel:
        ax.set_xlabel(xlabel, fontsize=16, labelpad=8)
    if legend:
        _legend_row(fig, left, 0.95, [("sym", "对称网络"), ("leg", "共享网络")])
    save(fig, name)


def _bars3(name, w, h, nets, vals, brackets, ylab, left=0.14):
    """第 9 页的三幅小图：失效 2 个、3 个两组。vals[net] = [k2, k3]（三位小数的字符串）；brackets = [(前一网络, 后一网络, [k2 差, k3 差])]。"""
    fig = plt.figure(figsize=(w / 2.54, h / 2.54))
    ax = fig.add_axes([left, 0.1, 0.995 - left, 0.86])
    bw, st = 0.27, 0.29
    xof = dict((n, (i - (len(nets) - 1) / 2.0) * st) for i, n in enumerate(nets))
    for gi in (0, 1):
        for n in nets:
            v = float(vals[n][gi]) * 100
            ax.bar(gi + xof[n], v, bw, color=C[n], zorder=3)
            ax.text(gi + xof[n], v + 1.0, "%.1f" % v, ha="center", va="bottom", fontsize=14, color=INK, zorder=6)
        for bi, (a, b, dd) in enumerate(brackets):
            top = max(float(vals[b][gi]), float(vals[a][gi])) * 100 + 12
            xa, xb = gi + xof[a] + 0.02, gi + xof[b] - 0.02
            ax.plot([xa, xa, xb, xb], [top - 1.8, top, top, top - 1.8], color=C["leg"] if b == "leg" else C["fair"], lw=1.5, zorder=6)
            ax.text((xa + xb) / 2 + (0 if len(brackets) == 1 else (-0.03, 0.03)[bi]), top + 1.0, "%+.1f" % (float(dd[gi]) * 100), ha="center", va="bottom", fontsize=20 if len(brackets) == 1 else 16,
                    color=C["leg"] if b == "leg" else "#3F7299", zorder=6)
    ax.set_xticks([0, 1]); ax.set_xticklabels(["失效 2 个", "失效 3 个"], fontsize=16)
    ax.set_ylim(0, 108); ax.set_yticks([0, 20, 40, 60, 80, 100]); ax.set_xlim(-0.5, 1.5)
    _style(ax, ylab="行驶成功率（%）" if ylab else None)
    ax.spines["left"].set_bounds(0, 100)
    save(fig, name)


def P9():
    w, h = 9.75, 8.9
    ts, mj, fa = D["test_set"], D["mujoco"], D["fair"]
    pick2 = lambda m: [m["k2"], m["k3"]]
    ab = lambda e: [e["k2"]["diff"], e["k3"]["diff"]]
    _bars3("P9_test", w, h, ORDER, dict((n, pick2(ts["nets"][n]["mean"])) for n in ORDER), [("sym", "leg", ab(ts["compare"]))], False)
    _bars3("P9_mujoco", w, h, ORDER, dict((n, mj["mean"][n][2:4]) for n in ORDER), [("sym", "leg", pick2(mj["diff"]))], False)
    _bars3("P9_fair", w, h, ["sym", "fair", "leg"], dict((n, pick2(fa["nets"][n]["mean"])) for n in ("sym", "fair", "leg")),
           [("sym", "fair", ab(fa["fair_sym"])), ("fair", "leg", ab(fa["leg_fair"]))], False)


def B4a():
    """结构消融：取消前后换位。"""
    w, h = 16.0, 9.6
    fig = plt.figure(figsize=(w / 2.54, h / 2.54))
    ax = fig.add_axes([0.155, 0.1, 0.835, 0.75])
    bw = 0.27; ab = D["ablation"]
    for gi, k in enumerate(("k2", "k3")):
        for ni, n in enumerate(("fix", "leg")):
            x = gi + (ni - 0.5) * (bw + 0.02); e = ab["nets"][n]; v = float(e["mean"][k]) * 100; sv_ = [q * 100 for q in e["seeds"][k]]
            ax.bar(x, v, bw, color=C[n], zorder=3)
            _dots(ax, x, sv_, bw)
            ax.text(x, max(sv_) + 3, pct(e["mean"][k]), ha="center", va="bottom", fontsize=16, color=INK)
    ax.set_xticks([0, 1]); ax.set_xticklabels(["失效 2 个", "失效 3 个"], fontsize=16)
    ax.set_ylim(0, 100); ax.set_yticks([0, 20, 40, 60, 80, 100]); ax.set_xlim(-0.55, 1.55)
    _style(ax, ylab="行驶成功率（%）")
    _legend_row(fig, 0.13, 0.94, [("fix", "无前后换位"), ("leg", "共享网络")])
    save(fig, "B_ablation")


def B5a():
    fm, fc = D["flag_means"], D["flag_checks"]
    conds = [("d0", "准确"), ("d020", "晚 0.2 s"), ("false_alarm", "误报一个"), ("detector", "由检测器给出")]
    _pairs("B_flag", 17.6, 8.8, [c[1] for c in conds], [(fm[c]["k2"]["sym"], fm[c]["k2"]["leg"]) for c, _ in conds],
           [fc[c]["k2"]["diff"] for c, _ in conds])
    sp = D["speed_threshold"]
    _pairs("B_speed", 11.4, 8.8, ["30%", "50%", "70%"], [(sp[i]["k2"]["sym"], sp[i]["k2"]["leg"]) for i in ("D0.3", "D0.5", "D0.7")],
           [sp[i]["k2"]["diff"] for i in ("D0.3", "D0.5", "D0.7")], ylab=False, left=0.13, legend=False)


# ------------------------------------------------------------------ 备用页
def B2():
    w, h = 30.56, 9.4
    fig = plt.figure(figsize=(w / 2.54, h / 2.54))
    sv, m = D["survival_split"]["survival"], D["main"]
    for pi, (src, ttl) in enumerate(((sv, "存活率"), (m, "行驶成功率"))):
        ax = fig.add_axes([0.06 + pi * 0.49, 0.11, 0.44, 0.66])
        bw = 0.27
        for gi, tier in enumerate((2, 3)):
            for ni, net in enumerate(ORDER):
                x = gi + (ni - 1) * (bw + 0.02)
                v = float(src["mean"][net][tier]) * 100; sv_ = [s * 100 for s in src["seeds"][net][tier]]
                ax.bar(x, v, bw, color=C[net], zorder=3)
                _dots(ax, x, sv_, bw)
                ax.text(x, max(sv_ + [v]) + 3, pct(src["mean"][net][tier]), ha="center", va="bottom", fontsize=14, color=INK)
        ax.set_xticks([0, 1]); ax.set_xticklabels(["失效 2 个", "失效 3 个"], fontsize=16)
        ax.set_ylim(0, 112); ax.set_yticks([0, 20, 40, 60, 80, 100]); ax.set_xlim(-0.55, 1.55)
        _style(ax, ylab=None)
        ax.text(0, 1.04, ttl + "（%）", transform=ax.transAxes, fontsize=18, ha="left", va="bottom")
    _legend_row(fig, 0.06, 0.95, [(n, NAME[n]) for n in ORDER] + [(None, "每一次训练")])
    save(fig, "B_survival")


def B8():
    w, h = 26.0, 8.4
    fig = plt.figure(figsize=(w / 2.54, h / 2.54))
    ax = fig.add_axes([0.15, 0.22, 0.83, 0.62])
    rows = dict((r[0], r) for r in D["k4_outcomes"]["rows"])
    for i, net in enumerate(["leg", "sym", "plain"]):
        r = rows[net]; y = 2 - i; x = 0
        for j, (v, fc, tc) in enumerate(((r[2], C[net], "white" if net != "plain" else INK), (r[3], TINT, INK), (r[4], "white", INK))):
            ax.barh(y, v * 100, 0.58, left=x, color=fc, edgecolor=INK, lw=1.0, zorder=3)
            ax.text(x + v * 50, y, "%.1f%%" % (v * 100), ha="center", va="center", fontsize=16, color=tc, zorder=5)
            x += v * 100
    r = rows["leg"]
    for xc, t in ((r[2] * 50, "行驶成功"), (r[2] * 100 + r[3] * 50, "存活但速度不达标"), ((r[2] + r[3]) * 100 + r[4] * 50, "未存活")):
        ax.text(xc, 2.48, t, ha="center", va="bottom", fontsize=16, color=INK)
    ax.set_yticks([2, 1, 0]); ax.set_yticklabels([NAME[n] for n in ("leg", "sym", "plain")], fontsize=16)
    ax.set_xlim(0, 100.6); ax.set_ylim(-0.5, 2.5); ax.set_xticks([0, 20, 40, 60, 80, 100])
    for sp in ("top", "right", "left"):
        ax.spines[sp].set_visible(False)
    ax.tick_params(labelsize=16, length=4); ax.tick_params(axis="y", length=0)
    ax.set_xlabel("占全部回合的比例（%）", fontsize=16, labelpad=6)
    save(fig, "B_k4")


def B13():
    # 同一处失效（左前腿小腿电机），在左前腿、右后腿计算时分别落在第 1、4 格
    w, h = 26.0, 7.6
    fig, ax = canvas(w, h)
    robot(ax, 3.6, 3.9, 1.0, failed=[("FL", 2)], names=True, name_fs=14)
    for yc, t, slot in ((5.5, "左前腿计算时", 0), (1.9, "右后腿计算时", 3)):
        T(ax, 8.6, yc, t, fs=18, ha="left")
        _slot4(ax, 12.9, yc - 0.75, 8.8, 1.5, slot)
        T(ax, 22.0, yc, "失效在第 %d 格" % (slot + 1), fs=16, color=RED, ha="left")
    save(fig, "B_align")


def B1a():
    """357 类失效组合：横轴对称网络，纵轴共享网络。"""
    w, h = 13.6, 12.0
    fig = plt.figure(figsize=(w / 2.54, h / 2.54))
    ax = fig.add_axes([0.18, 0.14, 0.77, 0.83])
    ax.plot([0, 100], [0, 100], color=INK, lw=1.0, ls="--", zorder=2)
    for k_, a, b in D["per_class"]["points"]:
        ax.plot([a * 100], [b * 100], ls="none", marker="o", ms=5.5, mfc=C["leg"] if b > a else C["sym"], mec="white", mew=0.4, alpha=0.85, zorder=3)
    ax.set_xlim(0, 100); ax.set_ylim(0, 100); ax.set_xticks(range(0, 101, 20)); ax.set_yticks(range(0, 101, 20))
    _style(ax, ylab="共享网络（%）"); ax.xaxis.grid(True, color=GRID, lw=0.75, zorder=0)
    ax.set_xlabel("对称网络（%）", fontsize=16, labelpad=6)
    ax.text(5, 92, "共享网络更高", fontsize=16, color=C["leg"], ha="left", va="center")
    ax.text(97, 7, "对称网络不低于共享网络", fontsize=16, color=C["sym"], ha="right", va="center")
    save(fig, "B_classes")


def B15d():
    """失效 4 个电机的示例类：符号图与三种网络的成功率。"""
    w, h = 11.0, 5.0
    fig, ax = canvas(w, h)
    robot(ax, w / 2, h / 2, 1.25, failed=[("FL", 1), ("FL", 3), ("RL", 3), ("RR", 3)], names=True, name_fs=16)
    save(fig, "B_k4sym")
    w, h = 16.0, 9.6
    fig = plt.figure(figsize=(w / 2.54, h / 2.54))
    ax = fig.add_axes([0.13, 0.1, 0.86, 0.76])
    ex = D["k4_example"]
    for gi, vals in enumerate(([float(ex["rate"][n]) for n in ORDER], [float(D["main"]["mean"][n][4]) for n in ORDER])):
        for ni, n in enumerate(ORDER):
            x = gi + (ni - 1) * 0.29
            ax.bar(x, vals[ni] * 100, 0.27, color=C[n], zorder=3)
            ax.text(x, vals[ni] * 100 + 1.2, pct(vals[ni]), ha="center", va="bottom", fontsize=18, color=INK, zorder=6)
    ax.set_xticks([0, 1]); ax.set_xticklabels(["示例所在的失效组合", "失效 4 个电机，150 类平均"], fontsize=16)
    ax.set_ylim(0, 65); ax.set_yticks([0, 20, 40, 60]); ax.set_xlim(-0.55, 1.55)
    _style(ax)
    _legend_row(fig, 0.13, 0.94, [(n, NAME[n]) for n in ORDER])
    save(fig, "B_k4rate")


FIGS = [("P1", cover_symbol), ("P2", P2), ("P3", P3), ("P4", P4), ("P5", P5), ("P6", P6), ("P7", P7), ("P8", P8), ("P9", P9),
        ("B1a", B1a), ("B15d", B15d), ("B2", B2), ("B4a", B4a), ("B5a", B5a), ("B8", B8), ("B13", B13)]

if __name__ == "__main__":
    want = sys.argv[1:]
    for n, f in FIGS:
        if not want or any(n.startswith(x) for x in want):
            f()
    for wmsg in WARN:
        print("  WARN", wmsg)
