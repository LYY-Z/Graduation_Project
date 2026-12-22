# -*- coding: utf-8 -*-
"""答辩 PPT 第 1 版用图。输出到 figs/v1/（PNG 300 dpi 与 SVG），不改动第 0 版的图。

运行:  python make_defense_figs_v1.py [图名前缀 ...]
数据:  defense_fig_data.json（先运行 read_readout.py 更新）。
约定:  画布尺寸即幻灯片上的尺寸（厘米），1:1 插入。正式页图内文字 18 磅起（刻度与柱顶数字 16 磅），
       备用页图内文字 16 磅起。公共元件与配色取自 make_defense_figs.py。
"""
import os
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.patches import Circle, Polygon, Rectangle, Patch

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import make_defense_figs as m          # noqa: E402

V1 = os.path.join(os.path.dirname(os.path.abspath(__file__)), "v1")
os.makedirs(V1, exist_ok=True)
m.HERE = V1                            # save() 写到 v1 目录
DATA = m.DATA
T, box, arrow, line, poly_arrow, canvas, save = m.T, m.box, m.arrow, m.line, m.poly_arrow, m.canvas, m.save
C, NAME, HATCH, INK, GRAY, MID, TINT, GRID, RED = m.C, m.NAME, m.HATCH, m.INK, m.GRAY, m.MID, m.TINT, m.GRID, m.RED
ZH, EN, LW = m.ZH, m.EN, 1.5           # 示意图统一 1.5 磅描边
LW_NET = 2.6
F, FB, FH = 18, 20, 22                 # 正式页：正文、强调、栏头
F_T = 16                               # 刻度与柱顶数字
LEG_FILL = "#FBE9D9"
XT = ["无失效", "$k$ = 1", "$k$ = 2", "$k$ = 3", "$k$ = 4"]


def ticks(ax, fs=F_T):
    for t in ax.get_xticklabels() + ax.get_yticklabels():
        t.set_fontfamily(m.fam(t.get_text()))
        t.set_fontsize(fs)
        t.set_color(INK)


def rate_axis(ax, ylabel="行驶成功率", top=1.0, fs=F):
    ax.set_ylim(0, top)
    ax.set_yticks([0, 0.2, 0.4, 0.6, 0.8, 1.0])
    if ylabel:
        ax.set_ylabel(ylabel, fontsize=fs, fontfamily=ZH, color=INK, labelpad=8)
    m.clean(ax)


def bad_dot(ax, x, y, r=0.3, z=6):
    ax.add_patch(Circle((x, y), r, fc=RED, ec="white", lw=0, hatch="////", zorder=z))
    ax.add_patch(Circle((x, y), r, fc="none", ec=INK, lw=LW, zorder=z + 1))


# ------------------------------------------------------------------ 第 2 页：电机示意图（沿用第 0 版画法）
def P2():
    m.fig3_1s()
    os.replace(os.path.join(V1, "fig3-1_slide.png"), os.path.join(V1, "P2_motors.png"))
    os.replace(os.path.join(V1, "fig3-1_slide.svg"), os.path.join(V1, "P2_motors.svg"))


# ------------------------------------------------------------------ 第 3 页：三种网络
def P3():
    Wc, Hc = 30.6, 11.4
    fig, ax = canvas(Wc, Hc)
    cw = Wc / 3
    y_head, y_rob, s = 10.75, 7.75, 1.3
    yb1, yb0 = 4.55, 3.2                 # 网络框的上、下沿
    y_out, y_d, y_s = 2.25, 1.5, 0.55

    def head(cx, net):
        t = T(ax, cx + 0.35, y_head, NAME[net], fs=FH)
        fig.canvas.draw()
        e = t.get_window_extent(fig.canvas.get_renderer()).transformed(ax.transData.inverted())
        ax.add_patch(Rectangle((e.x0 - 0.8, y_head - 0.26), 0.52, 0.52, fc=C[net], ec="#333333", lw=0.6, hatch=HATCH[net]))

    def tail(cx, d, src):
        arrow(ax, (cx, yb0), (cx, y_out + 0.05), lw=LW)
        T(ax, cx, y_d, d, fs=F)
        T(ax, cx, y_s, src, fs=16, color=GRAY)

    # (a) 整机网络
    cx = cw * 0.5
    head(cx, "plain")
    m.robot_top(ax, cx, y_rob, s)
    arrow(ax, (cx, y_rob - s), (cx, yb1), lw=LW)
    T(ax, cx + 0.25, (y_rob - s + yb1) / 2, "整机观测", fs=16, color=GRAY, ha="left")
    box(ax, cx - 2.6, yb0, 5.2, yb1 - yb0, "整机网络", ec=C["plain"], lw=LW_NET, fs=F)
    tail(cx, "调用 1 次，输出 16 个电机指令", "基础代码 GRAM 的默认结构")

    # (b) 对称网络：一个框，两路输入
    cx = cw * 1.5
    head(cx, "sym")
    dx, s2 = 2.0, 0.95
    yr = y_rob - 0.25
    m.robot_top(ax, cx - dx, yr, s2, wheel_fc={"FL": INK, "FR": "white", "RL": "white", "RR": "white"})
    m.robot_top(ax, cx + dx, yr, s2, wheel_fc={"FR": INK, "FL": "white", "RL": "white", "RR": "white"})
    T(ax, cx - dx, yr + 1.5, "原输入", fs=16, color=GRAY)
    T(ax, cx + dx, yr + 1.5, "左右镜像", fs=16, color=GRAY)
    line(ax, [(cx, yr - 1.0), (cx, yr + 1.0)], color=MID, lw=1.0, ls=(0, (4, 3)))
    for sx in (-1, 1):
        arrow(ax, (cx + sx * dx, yr - s2), (cx + sx * dx, yb1), lw=LW)
    box(ax, cx - 3.3, yb0, 6.6, yb1 - yb0, "同一个整机网络", ec=C["sym"], lw=LW_NET, fs=F)
    tail(cx, "调用 2 次，两路输出取平均", "镜像取平均，见 ReLimb")

    # (c) 共享网络：一个腿网络框，四条腿各一条线
    cx = cw * 2.5
    head(cx, "leg")
    w = m.robot_top(ax, cx, y_rob, s)
    bw = 7.6
    xin = {"FL": cx - 3.0, "RL": cx - 1.59, "RR": cx + 1.59, "FR": cx + 3.0}
    num = {"FL": "1", "RL": "2", "RR": "3", "FR": "4"}      # 从左到右编号
    for leg, (sx, sy) in m.LEG_SIGN.items():
        wx, wy = w[leg]
        if sy > 0:
            pts = [(wx + sx * 0.15 * s, wy), (xin[leg], wy), (xin[leg], yb1)]
        else:
            pts = [(wx, wy - 0.37 * s), (xin[leg], wy - 0.37 * s - 0.001), (xin[leg], yb1)]
            pts = [(wx, wy - 0.37 * s), (wx, yb1)]
            xin[leg] = wx
        poly_arrow(ax, pts, color=C["leg"], lw=1.8)
        ax.add_patch(Circle((xin[leg], yb1 + 0.75), 0.3, fc="white", ec=C["leg"], lw=LW, zorder=5))
        T(ax, xin[leg], yb1 + 0.74, num[leg], fs=16, zorder=6)
    box(ax, cx - bw / 2, yb0, bw, yb1 - yb0, "腿网络（同一组参数）", ec=C["leg"], lw=LW_NET, fc=LEG_FILL, fs=F)
    tail(cx, "调用 4 次，每次输出本腿 4 个指令", "按部件共享参数，见 MASA")
    save(fig, "P3_networks")


# ------------------------------------------------------------------ 第 4 页：观测对齐（三步）
P4_H = 10.6
P4_W = (9.0, 14.2, 7.4)
P4_Y = (7.55, 2.75)                    # 两条输入带的中心高度
CELL_W, CELL_H = 2.45, 1.25


def _p4_step1(ax, ox=0.0):
    cx, cy = ox + 4.75, 5.2
    box(ax, cx - 0.9, cy - 1.75, 1.8, 3.5, "机身", fc=TINT, fs=F)
    arrow(ax, (cx, cy + 2.0), (cx, cy + 2.9), lw=1.8)
    T(ax, cx, cy + 3.35, "前进方向", fs=16, color=GRAY)
    names = {"FL": "左前腿", "FR": "右前腿", "RL": "左后腿", "RR": "右后腿"}
    for leg, (sx, sy) in m.LEG_SIGN.items():
        pts = [(cx + sx * (1.45 + 0.74 * k), cy + sy * (1.25 + 0.2 * k)) for k in range(4)]
        line(ax, [(cx + sx * 0.9, cy + sy * 1.12)] + pts, color=MID, lw=2.4, z=1)
        for k, (x, y) in enumerate(pts):
            if leg == "FL" and k == 2:
                bad_dot(ax, x, y, 0.36, z=4)
                bxy = (x, y)
            else:
                ax.add_patch(Circle((x, y), 0.3, fc="#444444" if k == 3 else "white", ec=INK, lw=LW, zorder=4))
        T(ax, cx + sx * 2.7, cy + sy * 2.85, names[leg], fs=F)
    line(ax, [(bxy[0], bxy[1] - 0.36), (bxy[0], cy + 0.75)], color=RED, lw=LW)
    T(ax, bxy[0] - 0.2, cy + 0.33, "小腿电机", fs=F, color=RED)
    T(ax, bxy[0] - 0.2, cy - 0.42, "失效", fs=F, color=RED)


def _p4_row(ax, ox, yc, me, title, bad_slot):
    lab = ["本腿", "对侧腿", "同侧腿", "对角腿"]
    T(ax, ox + 0.2, yc + 1.75, title, fs=FB, ha="left")
    # 小俯视图：本腿的轮涂橙，失效电机所在的左前腿上画红点
    rx = ox + 1.75
    wheel = {k: "white" for k in m.LEG_SIGN}
    wheel[me] = C["leg"]
    w = m.robot_top(ax, rx, yc - 0.1, 0.85, wheel_fc=wheel)
    fx, fy = w["FL"]
    bad_dot(ax, fx + 0.42, fy + 0.02, 0.2, z=7)
    # 四格输入带：顺序固定
    x0 = ox + 4.1
    for i, t in enumerate(lab):
        x = x0 + i * CELL_W
        isbad = i == bad_slot
        ax.add_patch(Rectangle((x, yc - CELL_H / 2), CELL_W, CELL_H, fc="#F6DAD6" if isbad else (LEG_FILL if i == 0 else "white"),
                               ec=INK, lw=LW, zorder=2))
        if isbad:
            ax.add_patch(Rectangle((x, yc - CELL_H / 2), CELL_W, CELL_H, fc="none", ec=RED, lw=0, hatch="////", zorder=3, alpha=0.55))
            ax.add_patch(Rectangle((x, yc - CELL_H / 2), CELL_W, CELL_H, fc="none", ec=RED, lw=2.2, zorder=4))
        T(ax, x + CELL_W / 2, yc, t, fs=F, zorder=5,
          bbox=dict(fc="#F6DAD6", ec="none", pad=1.5) if isbad else None)
        T(ax, x + CELL_W / 2, yc - CELL_H / 2 - 0.42, "第 %d 格" % (i + 1), fs=16, color=RED if isbad else GRAY)
    T(ax, x0 + bad_slot * CELL_W + CELL_W / 2, yc + CELL_H / 2 + 0.42, "失效在这里", fs=16, color=RED)


def _p4_step2(ax, ox=0.0):
    _p4_row(ax, ox, P4_Y[0], "FL", "轮到左前腿计算", 0)
    _p4_row(ax, ox, P4_Y[1], "RR", "轮到右后腿计算", 3)


def _p4_step3(ax, ox=0.0):
    bx0, bx1 = ox + 1.1, ox + 3.85
    by0, by1 = P4_Y[1] - CELL_H / 2 - 0.25, P4_Y[0] + CELL_H / 2 + 0.25
    for y in P4_Y:
        arrow(ax, (ox + 0.05, y), (bx0, y), lw=1.8)
    box(ax, bx0, by0, bx1 - bx0, by1 - by0, "腿网络\n同一组\n参数", ec=C["leg"], lw=LW_NET, fc=LEG_FILL, fs=F)
    ym = (by0 + by1) / 2
    arrow(ax, (bx1, ym), (bx1 + 0.8, ym), lw=1.8)
    T(ax, bx1 + 0.9, ym + 0.42, "本腿的", fs=F, ha="left")
    T(ax, bx1 + 0.9, ym - 0.42, "4 个指令", fs=F, ha="left")


def P4():
    for i, fn in enumerate((_p4_step1, _p4_step2, _p4_step3)):
        fig, ax = canvas(P4_W[i], P4_H)
        fn(ax)
        save(fig, "P4_step%d" % (i + 1))


# ------------------------------------------------------------------ 第 5 页：评测回合时间线（加高）
def P5():
    Wc, Hc = 30.6, 6.6
    fig, ax = canvas(Wc, Hc)
    x = lambda t: 1.1 + t * 1.415
    y0, yb, bh = 1.3, 1.62, 2.3
    line(ax, [(x(0), y0), (x(20), y0)])
    for t in range(0, 21, 5):
        line(ax, [(x(t), y0 - 0.16), (x(t), y0)])
        T(ax, x(t), y0 - 0.7, "%d s" % t, fs=F)
    ax.add_patch(Rectangle((x(0), yb), x(5) - x(0), bh, fc="white", ec=INK, lw=LW))
    T(ax, (x(0) + x(5)) / 2, yb + bh / 2, "正常行驶", fs=FB)
    ax.add_patch(Rectangle((x(5), yb), x(6) - x(5), bh, fc="white", ec=INK, lw=LW, ls=(0, (4, 3))))
    ax.add_patch(Rectangle((x(6), yb), x(20) - x(6), bh, fc="#E3E7EB", ec=INK, lw=LW))
    T(ax, (x(6) + x(20)) / 2, yb + bh / 2 + 0.42, "失效后继续行驶 15 s", fs=FB)
    T(ax, (x(6) + x(20)) / 2, yb + bh / 2 - 0.5, "从第 6 s 起统计沿指令方向的平均速度", fs=F, color=GRAY)
    line(ax, [(x(5), y0), (x(5), 5.3)], color=RED, lw=2.4, z=5)
    T(ax, x(5) - 0.3, 5.85, "第 5 s 电机失效", fs=FB, color=RED, ha="right")
    line(ax, [(x(5.5), yb + bh), (x(5.5), 5.3), (x(5.5) + 0.4, 5.3)], color=GRAY, lw=1.0)
    T(ax, x(5.5) + 0.55, 5.85, "1 s 调整时间，不计速度", fs=F, color=GRAY, ha="left")
    save(fig, "P5_timeline")


# ------------------------------------------------------------------ 第 6 页：主结果（全宽）
def P6():
    d = DATA["main"]
    Wc, Hc = 30.6, 11.6
    fig = plt.figure(figsize=(Wc / 2.54, Hc / 2.54))
    ax = fig.add_axes([0.075, 0.105, 0.915, 0.80])
    bw, sp = 0.265, 0.285
    ax.axvspan(1.5, 3.5, color=TINT, zorder=0, lw=0)
    tops = {}
    for gi in range(5):
        for ni, net in enumerate(("plain", "sym", "leg")):
            xx = gi + (ni - 1) * sp
            mean = float(d["mean"][net][gi])
            seeds = list(d["seeds"][net][gi])
            ax.bar(xx, mean, bw, color=C[net], hatch=HATCH[net], edgecolor="#333333", lw=0.8, zorder=2,
                   label=NAME[net] if gi == 0 else None)
            n = len(seeds)
            off = [(i - (n - 1) / 2) * bw * 0.72 / max(1, n - 1) for i in range(n)]
            ax.scatter([xx + o for o in off], seeds, s=34, c="white", edgecolors=INK, linewidths=1.1, zorder=4)
            top = max(seeds + [mean])
            tops[(gi, net)] = (xx, top)
            ax.text(xx, top + 0.022, d["mean"][net][gi], ha="center", va="bottom", fontsize=F_T, fontfamily=EN, color=INK,
                    fontweight="bold" if (net == "leg" and gi in (2, 3)) else "normal")
    # 用于判定的两组：括线 + 差值（百分点由未舍入的差值取整）
    for gi, k in ((2, "k2"), (3, "k3")):
        ctrl = d["judge"][k]["better"]
        x1, t1 = tops[(gi, ctrl)]
        x2, t2 = tops[(gi, "leg")]
        yb = t2 + 0.135
        ax.plot([x1, x1, x2, x2], [yb - 0.025, yb, yb, yb - 0.025], color=C["leg"], lw=1.8, zorder=5, solid_joinstyle="miter")
        ax.text((x1 + x2) / 2 + 0.12, yb + 0.025, "高约 %d 个百分点" % d["pp"][k], ha="center", va="bottom", fontsize=FH, fontfamily=ZH,
                color=C["leg"], fontweight="bold")
    ax.set_xticks(range(5))
    ax.set_xticklabels(XT)
    ax.set_xlim(-0.55, 4.55)
    rate_axis(ax, top=1.26)
    ax.spines["left"].set_bounds(0, 1.0)
    ticks(ax, F)
    ax.tick_params(axis="x", length=0, pad=8)
    for i in (2, 3):
        ax.get_xticklabels()[i].set_fontweight("bold")
    h, l = ax.get_legend_handles_labels()
    h.append(Line2D([0], [0], marker="o", ls="none", mfc="white", mec=INK, ms=7, mew=1.1))
    l.append("每一次训练")
    h.append(Patch(fc=TINT, ec="none"))
    l.append("用于判定的两组")
    fig.legend(h, l, frameon=False, prop={"family": ZH, "size": F}, handlelength=1.2, handleheight=0.9, handletextpad=0.5,
               borderaxespad=0.0, loc="upper left", bbox_to_anchor=(0.072, 0.995), ncol=5, columnspacing=1.5)
    save(fig, "P6_main")


# ------------------------------------------------------------------ 第 8 页：三项补充检验
def _pending(ax, l1, l2):
    x0, x1 = ax.get_xlim()
    dx = (x1 - x0) * 0.06
    ax.add_patch(Rectangle((x0 + dx, 0.06), (x1 - x0) - 2 * dx, 0.88, fc="none", ec=MID, lw=1.4, ls=(0, (5, 4)), zorder=3))
    ax.text((x0 + x1) / 2, 0.56, l1, ha="center", va="center", fontsize=F, color=MID, fontfamily=ZH, zorder=4)
    ax.text((x0 + x1) / 2, 0.42, l2, ha="center", va="center", fontsize=16, color=MID, fontfamily=ZH, zorder=4)


def P8():
    fm, fc = DATA["flag_means"], DATA["flag_checks"]
    pend = DATA["checks"]
    if not (pend["a_fair"].get("pending", True) and pend["c_sim"].get("pending", True)):
        sys.exit("checks 的 (a) 或 (c) 已填数：请补上 P8 对应分图的画数代码")
    Wc, Hc = 30.6, 9.6
    fig = plt.figure(figsize=(Wc / 2.54, Hc / 2.54))
    geo = [(0.078, 0.185), (0.345, 0.40), (0.805, 0.185)]
    ab, ah, ytitle = 0.37, 0.50, 0.945
    for i, (left, aw) in enumerate(geo):
        ax = fig.add_axes([left, ab, aw, ah])
        if i == 0:
            ax.set_xlim(-0.6, 1.6); ax.set_xticks([0, 1]); ax.set_xticklabels(["$k$ = 2", "$k$ = 3"])
            rate_axis(ax, top=1.0)
            _pending(ax, "待数据", "12-23 上午到位")
            leg = [Patch(fc=C["leg"], ec="#333333", hatch="////", label="共享网络"),
                   Patch(fc="white", ec=C["fair"], hatch="////", lw=1.4, label="公平对照网络"),
                   Patch(fc=C["fix"], ec="#333333", label="无前后换位")]
            ncol = 1
        elif i == 1:
            conds = [("d0", "准确"), ("d004", "晚 0.04 s"), ("d010", "晚 0.1 s"), ("d020", "晚 0.2 s"), ("miss", "漏报")]
            ax.axvspan(3.5, 4.5, color=TINT, zorder=0, lw=0)
            bw = 0.36
            for gi, (key, lab) in enumerate(conds):
                v = fm[key]["k2"]
                for ni, net in enumerate(("sym", "leg")):
                    ax.bar(gi + (ni - 0.5) * (bw + 0.03), v[net], bw, color=C[net], hatch=HATCH[net], edgecolor="#333333", lw=0.8, zorder=2)
                over = fc[key]["k2"]["cat"] == "高于"
                ax.text(gi, max(v["leg"], v["sym"]) + 0.03, fc[key]["k2"]["diff"], ha="center", va="bottom", fontsize=F_T,
                        fontfamily=EN, color=C["leg"] if over else GRAY, fontweight="bold" if over else "normal")
            ax.set_xlim(-0.6, 4.6); ax.set_xticks(range(5)); ax.set_xticklabels([c[1] for c in conds])
            rate_axis(ax, ylabel=None, top=1.0)
            ax.tick_params(axis="x", length=0, pad=6)
            leg = [Patch(fc=C["leg"], ec="#333333", hatch="////", label="共享网络"),
                   Patch(fc=C["sym"], ec="#333333", label="对称网络")]
            ncol = 2
        else:
            ax.set_xlim(-0.6, 2.6); ax.set_xticks([0, 1, 2]); ax.set_xticklabels(["整机", "对称", "共享"])
            rate_axis(ax, ylabel=None, top=1.0)
            _pending(ax, "待数据", "12-22 晚到位")
            leg = [Patch(fc="#555555", ec="#333333", label="Isaac Lab"), Patch(fc="#BBBBBB", ec="#333333", label="MuJoCo")]
            ncol = 1
        ticks(ax)
        ttl = ["（a）公平对照与消融", "（b）失效信号不准时", "（c）换仿真器"][i]
        fig.text(left - 0.004, ytitle, ttl, ha="left", va="center", fontsize=F, fontfamily=ZH, color=INK)
        fig.legend(handles=leg, loc="upper left", bbox_to_anchor=(left - 0.008, 0.285), ncol=ncol, frameon=False,
                   prop={"family": ZH, "size": 16}, handlelength=1.3, handleheight=0.9, handletextpad=0.4, columnspacing=1.0,
                   borderaxespad=0.2)
    save(fig, "P8_checks")


# ------------------------------------------------------------------ 备用：长训练折线
def B_longrun():
    d = DATA["longrun"]
    its = d["iters"]
    Wc, Hc = 20.5, 10.6
    fig = plt.figure(figsize=(Wc / 2.54, Hc / 2.54))
    mk = {"plain": ("o", 8), "sym": ("s", 7.5), "leg": ("^", 9)}
    n_show = len(its) - 1                      # 第 23499 次迭代的正式判定待数据，暂不画点
    for pi, (k, lab, yl) in enumerate((("k2", "失效 2 个电机", (0.5, 0.9)), ("k3", "失效 3 个电机", (0.2, 0.6)))):
        ax = fig.add_axes([0.095 + pi * 0.5, 0.27, 0.39, 0.52])
        for net in ("plain", "sym", "leg"):
            e = d["nets"][net][k]
            xs = list(range(n_show))
            for x in xs:
                ss = e["seeds"][x]
                ax.scatter([x] * len(ss), ss, s=16, c="white", edgecolors=C[net], linewidths=1.0, zorder=3)
            ax.plot(xs, e["mean"][:n_show], color=C[net], marker=mk[net][0], ms=mk[net][1], lw=2.2, zorder=4, label=NAME[net])
        ax.axvspan(n_show - 0.5, n_show + 0.5, color=TINT, zorder=0, lw=0)
        ax.text(n_show, (yl[0] + yl[1]) / 2, "待数据", ha="center", va="center", rotation=90, fontsize=16, color=MID, fontfamily=ZH)
        ax.set_xlim(-0.4, n_show + 0.5)
        ax.set_xticks(range(len(its)))
        ax.set_xticklabels(["5000", "10000", "14500", "19000", "23499"])
        ax.set_ylim(*yl)
        ax.set_yticks([round(yl[0] + 0.1 * j, 1) for j in range(5)])
        m.clean(ax)
        ticks(ax, 16)
        for t in ax.get_xticklabels():
            t.set_fontsize(16); t.set_rotation(30)
        if pi == 0:
            ax.set_ylabel("行驶成功率", fontsize=16, fontfamily=ZH, color=INK, labelpad=6)
            h, l = ax.get_legend_handles_labels()
            h.append(Line2D([0], [0], marker="o", ls="none", mfc="white", mec=INK, ms=5, mew=1.0)); l.append("每一次训练")
            fig.legend(h, l, frameon=False, prop={"family": ZH, "size": 16}, loc="upper left", bbox_to_anchor=(0.085, 0.995),
                       ncol=4, columnspacing=1.2, handlelength=1.6, handletextpad=0.4, borderaxespad=0.0)
        fig.text(0.095 + pi * 0.5, 0.845, lab, ha="left", va="center", fontsize=F, fontfamily=ZH, color=INK)
        ax.set_xlabel("训练迭代次数", fontsize=16, fontfamily=ZH, color=INK, labelpad=2)
    save(fig, "B_longrun")


# ------------------------------------------------------------------ 备用：存活率拆分（沿用第 0 版画法）
def B_survival():
    m.B2()
    for ext in (".png", ".svg"):
        os.replace(os.path.join(V1, "B2_survival_split" + ext), os.path.join(V1, "B_survival" + ext))


# ------------------------------------------------------------------ 备用：失效 4 个电机的回合构成
def B_k4():
    d = DATA["k4_outcomes"]
    Wc, Hc = 26.0, 8.6
    fig = plt.figure(figsize=(Wc / 2.54, Hc / 2.54))
    ax = fig.add_axes([0.16, 0.22, 0.82, 0.64])
    YP = [4.8, 3.0, 1.2]
    for i, (net, nseed, succ, slow, fall) in enumerate(d["rows"]):
        left = 0.0
        for j, (v, fcol, hatch, tc) in enumerate(((succ, C[net], HATCH[net], "white"), (slow, "#E3E7EB", None, INK), (fall, "white", None, INK))):
            ax.barh(YP[i], v, left=left, height=1.05, color=fcol, hatch=hatch, edgecolor="#333333", lw=0.8, zorder=2)
            ax.text(left + v / 2, YP[i], "%.3f" % v, ha="center", va="center", fontsize=16, fontfamily=EN, color=tc, zorder=4,
                    bbox=dict(fc=C[net], ec="none", pad=1.5) if (j == 0 and hatch) else None)
            if i == 0:
                ax.text(left + v / 2, YP[0] + 0.85, ["行驶成功", "存活但速度不达标", "未存活"][j], ha="center", va="bottom",
                        fontsize=16, fontfamily=ZH, color=INK)
            left += v
    ax.set_yticks(YP)
    ax.set_ylim(0.3, 5.7)
    ax.set_yticklabels([NAME[r[0]] for r in d["rows"]])
    ax.set_xlim(0, 1.0)
    ax.set_xticks([0, 0.2, 0.4, 0.6, 0.8, 1.0])
    for sname in ("top", "right", "left"):
        ax.spines[sname].set_visible(False)
    ax.tick_params(axis="y", length=0)
    ticks(ax, 16)
    ax.set_xlabel("占全部回合的比例", fontsize=16, fontfamily=ZH, color=INK, labelpad=4)
    save(fig, "B_k4")


# ------------------------------------------------------------------ 备用：未见过的三腿失效组合
def B_probe():
    d = DATA["probe"]
    Wc, Hc = 15.5, 9.6
    fig = plt.figure(figsize=(Wc / 2.54, Hc / 2.54))
    ax = fig.add_axes([0.14, 0.2, 0.84, 0.62])
    bw = 0.36
    for gi, net in enumerate(("leg", "sym", "fix")):
        for j, key in enumerate(("seen", "unseen")):
            v = float(d[net][key])
            ax.bar(gi + (j - 0.5) * (bw + 0.03), v, bw, color=C[net] if j == 0 else "white", edgecolor=C[net] if j else "#333333",
                   hatch=None if j == 0 else "////", lw=1.2 if j else 0.8, zorder=2)
            ax.text(gi + (j - 0.5) * (bw + 0.03), v + 0.015, d[net][key], ha="center", va="bottom", fontsize=16, fontfamily=EN, color=INK)
    ax.set_xlim(-0.6, 2.6)
    ax.set_xticks([0, 1, 2])
    ax.set_xticklabels(["共享网络", "对称网络", "无前后换位的\n共享网络"])
    rate_axis(ax, top=0.8, fs=16)
    ax.set_yticks([0, 0.2, 0.4, 0.6, 0.8])
    ticks(ax, 16)
    ax.tick_params(axis="x", length=0, pad=6)
    hs = [Patch(fc="#777777", ec="#333333", label="训练中见过的组合"), Patch(fc="white", ec="#777777", hatch="////", label="训练中未见的组合")]
    fig.legend(handles=hs, frameon=False, prop={"family": ZH, "size": 16}, loc="upper left", bbox_to_anchor=(0.13, 0.995), ncol=2,
               columnspacing=1.4, handlelength=1.3, handleheight=0.9, borderaxespad=0.0)
    save(fig, "B_probe")


def swatch():
    m.swatch()


FIGS = [swatch, P2, P3, P4, P5, P6, P8, B_longrun, B_survival, B_k4, B_probe]

if __name__ == "__main__":
    sel = sys.argv[1:]
    for f in FIGS:
        if not sel or any(f.__name__.startswith(s) for s in sel):
            f()
