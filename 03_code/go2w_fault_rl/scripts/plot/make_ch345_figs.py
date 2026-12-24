# -*- coding: utf-8 -*-
"""论文插图。画布宽度 = 版心内 14 cm（5.5 in），成品按 1:1 插入，所以这里的字号就是纸面字号（最小 9 磅 = 小五号）。

运行:  python make_ch345_figs.py [图号前缀 ...]      例: python make_ch345_figs.py fig5 fig4-1
依赖:  matplotlib >= 3.6（需要西文 Times New Roman + 中文宋体的逐字回退）；Windows 字体 SimSun、Times New Roman。
输出:  本目录下 600 dpi PNG。
原始记录（相对仓库根目录）:
    fig3-2、fig5-1、5-2、5-3  05_experiments/capability_map/cause_analysis_2026-12-07.CN.md
    fig5-5、5-6              05_experiments/capability_map/p34_results_2026-12-18/p34_read_batch{1,2}.txt
                             04_research/method_design/probe_unseen_combos_2026-12-18.CN.md

数据:  数据图的全部数字在同目录 fig_data.json（换数据只改它）；数字出处见 SOURCES.md。
       fig5-1/5-2/5-3/5-5/5-6、fig3-2 为数据图；其余为示意图，不含实验读数，
       其中的设置值（步长、环境数等）抄自论文第 3、4 章源稿。
"""
import json
import os
import re
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.patches import Circle, FancyArrowPatch, FancyBboxPatch, Rectangle

if tuple(int(v) for v in matplotlib.__version__.split(".")[:2]) < (3, 6):
    sys.exit("需要 matplotlib >= 3.6（中西文字体回退），当前 %s" % matplotlib.__version__)

HERE = os.path.dirname(os.path.abspath(__file__))
# 环境变量 FIG_DATA / FIG_OUT：填数脚本换用另一份数据与输出目录
with open(os.environ.get("FIG_DATA") or os.path.join(HERE, "fig_data.json"), encoding="utf-8") as _f:
    DATA = json.load(_f)

WIDTH_CM = 13.97          # 5.5 in
DPI = 600
FS = 9                    # 最小字号（小五号）
FS_B = 10.5               # 五号，用于标题性文字

plt.rcParams.update({
    "font.family": ["Times New Roman", "SimSun"],
    "font.size": FS,
    "axes.unicode_minus": True,
    "mathtext.fontset": "stix",
    "axes.linewidth": 0.8,
    "xtick.major.width": 0.8,
    "ytick.major.width": 0.8,
    "xtick.labelsize": FS,
    "ytick.labelsize": FS,
    "legend.fontsize": FS,
    "axes.labelsize": FS,
    "axes.titlesize": FS_B,
    "lines.linewidth": 1.4,
    "hatch.linewidth": 0.7,
})

# 网络名称与术语以 v4_staging/STYLE_NOTES.md 第 2 节为准
NAME = {"plain": "整机网络", "sym": "对称网络", "leg": "共享网络", "fix": "无前后换位的共享网络"}
# 配色：灰度下再靠线型、标记、填充纹理区分
C = {"plain": "#8F8F8F", "sym": "#1B4965", "leg": "#D9731A", "fix": "#7A4E9E"}
MARK = {"plain": "o", "sym": "s", "leg": "^", "fix": "D"}
INK = "#1A1A1A"
NAVY = "#1B4965"
TINT = "#F1F3F5"
GRID = "#D0D4D8"
RED = "#B03A2E"
LW = 1.0                  # 示意图统一线宽

_fit_checks = []          # (图, 文本对象, 框对象)


# ------------------------------------------------------------------ 公共工具
def canvas(h_cm):
    """示意图画布：坐标单位就是厘米。"""
    fig = plt.figure(figsize=(WIDTH_CM / 2.54, h_cm / 2.54))
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, WIDTH_CM)
    ax.set_ylim(0, h_cm)
    ax.axis("off")
    return fig, ax


def box(ax, x, y, w, h, text="", fc="white", ec=INK, lw=LW, tc=INK, fs=FS, ls="-", r=0.12, z=2):
    p = FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0,rounding_size=%g" % r, fc=fc, ec=ec, lw=lw, ls=ls, zorder=z)
    ax.add_patch(p)
    if text:
        t = ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", color=tc, fontsize=fs, zorder=z + 1,
                    linespacing=1.35)
        _fit_checks.append((ax.figure, t, p))
    return p


def arrow(ax, p1, p2, color=INK, lw=LW, ls="-", z=3, head=8):
    ax.add_patch(FancyArrowPatch(p1, p2, arrowstyle="-|>", mutation_scale=head, color=color, lw=lw, ls=ls, zorder=z,
                                 shrinkA=0, shrinkB=0))


def line(ax, pts, color=INK, lw=LW, ls="-", z=2):
    ax.plot([p[0] for p in pts], [p[1] for p in pts], color=color, lw=lw, ls=ls, zorder=z, solid_capstyle="butt")


def clean(ax, grid="y"):
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    if grid:
        ax.grid(axis=grid, color=GRID, lw=0.6, zorder=0)
    ax.set_axisbelow(True)


def data_fig(h_cm, w_cm=WIDTH_CM):
    return plt.figure(figsize=(w_cm / 2.54, h_cm / 2.54))


ORDER = ("leg", "sym", "plain")          # 图例与表格行序一致：共享、对称、整机


def ordered_legend(ax):
    h, l = ax.get_legend_handles_labels()
    key = {NAME[n]: i for i, n in enumerate(ORDER)}
    pairs = sorted(zip(h, l), key=lambda p: key.get(p[1].split(" ")[0], 9))
    return [p[0] for p in pairs], [p[1] for p in pairs]


_CJK = re.compile("[\u3000-\u303f\u4e00-\u9fff\uff00-\uffef]")


def fix_mixed_math(fig):
    """matplotlib 的 mathtext 不做字体回退：同一字符串里既有公式又有中文时，整串改用宋体，
    公式外的西文与数字包成 \\mathrm{}（STIX 字形与 Times New Roman 一致）。"""
    for t in fig.findobj(matplotlib.text.Text):
        s = t.get_text()
        if "$" not in s or not _CJK.search(s):
            continue
        parts = s.split("$")
        for i in range(0, len(parts), 2):
            parts[i] = re.sub(r"[A-Za-z0-9]+(?:\.[0-9]+)?| +", lambda m: "$\\:$" if m.group(0)[0] == " "
                              else "$\\mathrm{%s}$" % m.group(0), parts[i])
        for i in range(1, len(parts), 2):
            parts[i] = "$%s$" % parts[i]
        t.set_fontfamily(["SimSun"])
        t.set_text("".join(parts).replace("$$", ""))


def save(fig, name):
    fix_mixed_math(fig)
    fig.canvas.draw()
    rd = fig.canvas.get_renderer()
    W, H = fig.canvas.get_width_height()
    for f, t, p in _fit_checks:
        if f is fig:
            a, b = t.get_window_extent(rd), p.get_window_extent(rd)
            if a.width > b.width + 1 or a.height > b.height + 1:
                print("  WARN %s 文字超出框: %r" % (name, t.get_text()))
    for t in fig.findobj(matplotlib.text.Text):
        if t.get_visible() and t.get_text():
            if t.get_fontsize() < FS - 0.01:
                print("  WARN %s 字号过小: %r" % (name, t.get_text()))
            e = t.get_window_extent(rd)
            if e.x0 < -1 or e.y0 < -1 or e.x1 > W + 1 or e.y1 > H + 1:
                print("  WARN %s 文字超出画布: %r" % (name, t.get_text()))
    fig.savefig(os.path.join(os.environ.get("FIG_OUT") or HERE, name + ".png"), dpi=DPI, facecolor="white", metadata={"Software": None})
    plt.close(fig)
    print("saved", name)


def robot_side(ax, x, y, s=1.0, bad=(), label_joints=False):
    """轮足机器人侧视简图（自绘示意，非比例）。bad: 失效的部位 {'f_hip','f_thigh','f_calf','f_wheel', 'r_...'}。"""
    box(ax, x, y, 3.2 * s, 0.75 * s, fc=TINT, ec=INK, r=0.15 * s)
    for side, hx in (("r", x + 0.5 * s), ("f", x + 2.7 * s)):
        hip = (hx, y + 0.3 * s)
        knee = (hx - 0.55 * s, y - 0.55 * s)
        wheel = (hx + 0.05 * s, y - 1.45 * s)
        line(ax, [hip, knee], lw=2.2 * s, color="#444444", z=4)
        line(ax, [knee, wheel], lw=2.2 * s, color="#444444", z=4)
        ax.add_patch(Circle(wheel, 0.38 * s, fc="white", ec=INK, lw=1.6, zorder=4))
        for part, pt, rad in (("hip", hip, 0.17), ("thigh", ((hip[0] + knee[0]) / 2, (hip[1] + knee[1]) / 2), 0.0),
                              ("calf", knee, 0.15), ("wheel", wheel, 0.13)):
            key = "%s_%s" % (side, part)
            if rad == 0.0:
                continue
            ax.add_patch(Circle(pt, rad * s, fc=RED if key in bad else "white", ec=INK, lw=LW, zorder=5))
            if key in bad:
                ax.plot(*pt, marker="x", color="white", ms=5 * s, mew=1.4, zorder=6)
    return {"hip": (x + 2.7 * s, y + 0.3 * s), "knee": (x + 2.15 * s, y - 0.55 * s), "wheel": (x + 2.75 * s, y - 1.45 * s),
            "thigh": (x + 2.42 * s, y - 0.12 * s)}


# ------------------------------------------------------------------ 1-1 技术路线图
def fig1_1():
    rows = [
        ("问题", ["轮足机器人行驶中 1 至 4 个电机突然失效"]),
        ("建模与评测", ["失效与被动阻力建模", "组合枚举与镜像归类", "评测集划分与判定标准"]),
        ("策略设计", ["整机网络", "对称网络", "共享网络（观测对齐）"]),
        ("训练", ["Isaac Lab 并行仿真 + PPO（失效标志作为策略输入）"]),
        ("实验分析", ["分层比较与测试集验证", "统一输入对照与结构消融", "鲁棒性与跨仿真器验证"]),
    ]
    x0, w0, x1, w1 = 0.1, 2.05, 2.5, 11.25
    bh, gap, pad = 0.56, 0.52, 0.05           # 行高、行距、外框比内框多出的边
    h = len(rows) * bh + (len(rows) - 1) * gap + 0.2
    fig, ax = canvas(h)
    cols = (3.4, 3.95, 3.4)                   # 三列宽度（中列文字最长）
    y = h - 0.1
    for i, (stage, items) in enumerate(rows):
        y -= bh
        box(ax, x0, y, w0, bh, stage, fc=NAVY, ec=NAVY, tc="white", fs=FS_B)
        box(ax, x1 - 0.1, y - pad, w1 + 0.2, bh + 2 * pad, ec="#8A8F94", lw=0.8, z=1)
        x = x1
        for it, iw in zip(items, cols if len(items) > 1 else (w1,)):
            box(ax, x, y + 0.02, iw, bh - 0.04, it, fc=TINT if len(items) == 1 else "white")
            x += iw + 0.25
        if i < len(rows) - 1:
            arrow(ax, (x1 + w1 / 2, y - pad - 0.05), (x1 + w1 / 2, y - gap + pad), lw=1.8, head=15)
        y -= gap
    save(fig, "fig1-1_roadmap")


# ------------------------------------------------------------------ 2-2 PPO 训练流程
def fig2_2():
    fig, ax = canvas(6.2)
    w, h = 3.7, 1.75
    a = (0.2, 4.3); b = (5.13, 4.3); c = (10.07, 4.3); d = (10.07, 1.0); e = (5.13, 1.0); f = (0.2, 1.0)
    box(ax, *a, w, h, "策略网络 $\\pi_\\theta$\n输出动作分布")
    box(ax, *b, w, h, "4096 个并行环境\n各执行 24 个控制步")
    box(ax, *c, w, h, "采样数据\n观测、动作、奖励、\n终止标志")
    box(ax, *d, w, h, "价值网络 $V_\\varphi$\n计算 GAE 优势\n$\\hat{A}_t$ 与回报")
    box(ax, *e, w, h, "PPO 更新\n5 个周期 ×\n4 个小批量")
    box(ax, *f, w, h, "更新参数\n$\\theta$，$\\varphi$")
    arrow(ax, (a[0] + w, 5.15), (b[0], 5.15))
    arrow(ax, (b[0] + w, 5.15), (c[0], 5.15))
    arrow(ax, (c[0] + w / 2, c[1]), (d[0] + w / 2, d[1] + h))
    arrow(ax, (d[0], 1.95), (e[0] + w, 1.95))
    arrow(ax, (e[0], 1.95), (f[0] + w, 1.95))
    arrow(ax, (f[0] + w / 2, f[1] + h), (a[0] + w / 2, a[1]))
    ax.text(2.25, 3.55, "下一次迭代", fontsize=FS, va="center")
    ax.text(WIDTH_CM / 2, 0.45, "一次训练迭代：采样一次并更新一次", fontsize=FS, ha="center")
    save(fig, "fig2-2_ppo_loop")


# ------------------------------------------------------------------ 3-1 机器人与电机编号
def fig3_1():
    fig, ax = canvas(6.9)
    cx, cy = WIDTH_CM / 2, 3.72
    box(ax, cx - 1.1, cy - 1.25, 2.2, 2.5, "机身", fc=NAVY, ec=NAVY, tc="white", fs=FS_B)
    arrow(ax, (cx, cy + 1.45), (cx, cy + 2.35), color=NAVY, lw=1.6)
    ax.text(cx, cy + 2.55, "前进方向", ha="center", fontsize=FS, color=NAVY)
    tn = ["髋", "大腿", "小腿", "轮"]
    legs = {0: ("左前腿 FL（腿号 0）", -1, 1), 1: ("右前腿 FR（腿号 1）", 1, 1),
            2: ("左后腿 RL（腿号 2）", -1, -1), 3: ("右后腿 RR（腿号 3）", 1, -1)}
    bad = set(DATA["fig3_1_fault_example"])
    for L, (nm, sx, sy) in legs.items():
        pts = [(cx + sx * (1.75 + 1.25 * T), cy + sy * (0.8 + 0.35 * T)) for T in range(4)]
        line(ax, [(cx + sx * 1.1, cy + sy * 0.6)] + pts, color="#999999", lw=2, z=1)
        for T, (x, y) in enumerate(pts):
            a = T * 4 + L
            isbad = a in bad
            fc = RED if isbad else ("#333333" if T == 3 else "white")
            ax.add_patch(Circle((x, y), 0.36, fc=fc, ec=INK, lw=LW, zorder=4, hatch="////" if isbad else None))
            ax.text(x, y, str(a), ha="center", va="center", color="white" if (isbad or T == 3) else INK,
                    fontsize=FS_B, fontweight="bold", zorder=5)
            ax.text(x, y + sy * 0.6, tn[T], ha="center", va="center", fontsize=FS)
        ax.text(cx + sx * 4.2, cy + sy * 2.95, nm, ha="center", va="center", fontsize=FS_B, color=NAVY)
    y = 0.2
    for x, fc, hatch, t in ((1.5, "white", None, "关节电机"), (4.4, "#333333", None, "轮电机"),
                            (7.0, RED, "////", "失效电机示例 {%s}" % ", ".join(str(v) for v in sorted(bad)))):
        ax.add_patch(Circle((x, y), 0.18, fc=fc, ec=INK, lw=LW, hatch=hatch))
        ax.text(x + 0.35, y, t, va="center", fontsize=FS)
    save(fig, "fig3-1_robot_motors")


# ------------------------------------------------------------------ 3-2 评测集划分
def fig3_2():
    d = DATA["fig3_2_split"]
    fig = data_fig(4.6)
    ax = fig.add_axes([0.085, 0.23, 0.89, 0.515])
    y = list(range(4))
    parts = [("dev", "开发集", C["leg"], "black"), ("test", "测试集", C["sym"], "white"),
             ("idle", "其余镜像类", "#EDEDED", "black")]
    d = dict(d, idle=[a + b for a, b in zip(d["holdout"], d["unused"])])
    left = [0] * 4
    for key, lab, col, tc in parts:
        vals = d[key]
        ax.barh(y, vals, left=left, color=col, edgecolor="#555555", lw=0.5, height=0.66,
                label=("其余镜像类（%d 类，含留出集 216 类）" if key == "idle" else lab + "（%d 类）") % sum(vals), zorder=2)
        for i, v in enumerate(vals):
            if v >= 55:
                ax.text(left[i] + v / 2, i, str(v), ha="center", va="center", color=tc, zorder=3)
        left = [a + b for a, b in zip(left, vals)]
    for i in y:                        # 条太短放不下的数字，写在条右侧
        small = [(n, d[key][i]) for key, n in (("dev", "开发"), ("test", "测试"), ("idle", "其余")) if 0 < d[key][i] < 55]
        if small:
            ax.text(left[i] + 12, i, "，".join("%s %d" % s for s in small), va="center")
    ax.set_yticks(y)
    ax.set_yticklabels(["$k$ = %d" % (i + 1) for i in y])
    ax.invert_yaxis()
    ax.set_xlabel("镜像类数")
    ax.set_xlim(0, 960)
    ax.set_xticks(range(0, 801, 200))
    clean(ax, "x")
    ax.legend(loc="lower center", bbox_to_anchor=(0.5, 1.01), ncol=2, frameon=False, columnspacing=2.0)
    save(fig, "fig3-2_dataset_split")


# ------------------------------------------------------------------ 3-3 评测回合时间线
def fig3_3():
    fig, ax = canvas(3.35); ax.set_ylim(0.35, 3.7)      # 纵向略压缩，使评测指标公式能排进同页
    x = lambda t: 0.6 + t * 0.63
    y0 = 1.5
    line(ax, [(x(0), y0), (x(20), y0)])
    for t in range(0, 21, 5):
        line(ax, [(x(t), y0 - 0.1), (x(t), y0 + 0.1)])
        ax.text(x(t), y0 - 0.42, "%d s" % t, ha="center")
    for t0, t1, lab, fc in ((0, 5, "健康行驶", "#E3E7EB"), (5, 6, "", "white"), (6, 19.98, "速度检查窗口（第 300 至 998 步）", "#F4C799")):
        ax.add_patch(Rectangle((x(t0), y0 + 0.15), x(t1) - x(t0), 0.65, fc=fc, ec=INK, lw=0.6,
                               ls="--" if not lab else "-", hatch=None))
        if lab:
            ax.text((x(t0) + x(t1)) / 2, y0 + 0.47, lab, ha="center", va="center")
    ax.annotate("失效发生\n第 5 s（第 250 步）", xy=(x(5), y0 + 0.82), xytext=(x(4.2), 2.95), ha="center", color=RED,
                arrowprops=dict(arrowstyle="-|>", color=RED, lw=1.2))
    ax.annotate("调整时间 1 s", xy=(x(5.5), y0 + 0.8), xytext=(x(9.2), 2.8), ha="center",
                arrowprops=dict(arrowstyle="-|>", color=INK, lw=0.8))
    ax.annotate("直立检查\n约 19.96 s", xy=(x(19.96), y0 + 0.82), xytext=(x(17.8), 2.95), ha="center", color=NAVY,
                arrowprops=dict(arrowstyle="-|>", color=NAVY, lw=1.2))
    ax.text(x(10), 0.55, "回合长 20 s = 1000 个控制步（每步 0.02 s）", ha="center")
    save(fig, "fig3-3_eval_timeline")


# ------------------------------------------------------------------ 3-4 失效场景示意
def fig3_4():
    fig, ax = canvas(4.4); ax.set_ylim(1.05, 5.45)
    ax.text(2.6, 4.82, "（a）失效前：$t$ < 5 s", ha="center", fontsize=FS_B)
    ax.text(8.6, 4.82, "（b）失效后：$t$ ≥ 5 s", ha="center", fontsize=FS_B)
    robot_side(ax, 1.0, 3.35)
    j = robot_side(ax, 7.0, 3.35, bad=("f_calf", "r_wheel"))
    for x0 in (1.0, 7.0):
        line(ax, [(x0 - 0.4, 1.52), (x0 + 3.9, 1.52)], lw=1.2)
    arrow(ax, (4.75, 3.65), (6.65, 3.65), lw=1.6)
    ax.text(5.7, 3.9, "电机失效", ha="center", color=RED)
    kx, ky = j["knee"]
    line(ax, [(kx + 0.16, ky), (10.9, ky)], color=RED, lw=0.9, z=6)
    ax.text(11.05, ky, "失效电机：\n主动力矩为零，\n关节可被外力带动", ha="left", va="center", linespacing=1.35)
    save(fig, "fig3-4_fault_scene")


# ------------------------------------------------------------------ 3-5 训练与评测流程
def fig3_5():
    fig, ax = canvas(9.4)
    ax.text(3.35, 9.05, "（a）训练", ha="center", fontsize=FS_B)
    ax.text(10.6, 9.05, "（b）评测", ha="center", fontsize=FS_B)
    left = ["回合开始：随机抽取\n失效组合与被动阻力", "第 $t_f$ 步注入失效", "4096 个并行环境交互\n（每次迭代 24 步）",
            "PPO 更新网络参数", "达到设定迭代次数后\n保存策略"]
    right = ["取每个镜像类的\n代表失效组合", "并行机器人各跑\n1 个回合", "第 5 s 注入失效\n（上限被动阻力）",
             "按成功判据记录\n成功或失败", "类内求行驶成功率，再对\n同一 $k$ 的类取平均"]
    for items, x in ((left, 0.45), (right, 7.7)):
        y = 8.7
        for i, t in enumerate(items):
            y -= 1.3
            box(ax, x, y, 5.8, 1.3, t, fc=TINT if i in (0, len(items) - 1) else "white")
            if i < len(items) - 1:
                arrow(ax, (x + 2.9, y), (x + 2.9, y - 0.4))
            y -= 0.4
    # 训练循环回线
    line(ax, [(0.45, 3.15), (0.15, 3.15), (0.15, 6.55)])
    arrow(ax, (0.15, 6.55), (0.45, 6.55))
    arrow(ax, (6.25, 0.85), (7.7, 7.9), ls="--")
    save(fig, "fig3-5_train_eval_flow")


# ------------------------------------------------------------------ 4-1 三种策略网络结构
def fig4_1():
    fig, ax = canvas(14.1); ax.set_ylim(-0.9, 13.2)
    W = WIDTH_CM

    def title(y, t):
        ax.text(0.15, y, t, fontsize=FS_B, color=INK, va="center")

    # (a)
    title(12.92, "（a）%s" % NAME["plain"])
    box(ax, 0.15, 11.4, 2.75, 1.1, "部署条件向量 $\\hat{c}$\n（30 维）", fc=TINT)
    box(ax, 3.3, 11.45, 2.6, 1.0, "上下文编码器\nenc")
    box(ax, 2.6, 10.45, 3.3, 0.7, "观测 $o_t$（53 维）", fc=TINT)
    box(ax, 7.45, 10.55, 3.4, 1.8, "", ec=C["plain"], lw=2)
    ax.text(9.15, 11.7, "$f_\\theta$: MLP\n61-512-256-128-16", ha="center", va="center", linespacing=1.35, zorder=3)
    ax.text(9.15, 11.0, "198032 个参数", ha="center", va="center", zorder=3)
    box(ax, 11.45, 11.0, 2.45, 1.0, "动作均值 $\\mu_t$\n（16 维）", fc=TINT)
    arrow(ax, (2.9, 11.95), (3.3, 11.95))
    arrow(ax, (5.9, 11.95), (7.45, 11.95)); ax.text(6.67, 12.22, "$z$（8 维）", ha="center")
    arrow(ax, (5.9, 10.85), (7.45, 11.0))
    arrow(ax, (10.85, 11.5), (11.45, 11.5))

    # (b)
    line(ax, [(0.15, 10.2), (W - 0.15, 10.2)], color=GRID)
    title(9.85, "（b）%s" % NAME["sym"])
    box(ax, 0.2, 8.6, 2.7, 0.8, "$o_t$, $\\hat{c}$", fc=TINT)
    box(ax, 0.2, 7.15, 2.7, 1.05, "左右镜像\n$M_o o_t$, $M_c\\hat{c}$", fc=TINT)
    for yy in (8.6, 7.27):
        box(ax, 3.7, yy, 4.2, 0.8, "enc → $f_\\theta$（权重相同）", ec=C["sym"], lw=2)
    arrow(ax, (1.55, 8.6), (1.55, 8.2))
    arrow(ax, (2.9, 9.0), (3.7, 9.0)); arrow(ax, (2.9, 7.67), (3.7, 7.67))
    box(ax, 8.45, 7.2, 1.8, 0.95, "动作镜像\n$M_a$")
    arrow(ax, (7.9, 7.67), (8.45, 7.67))
    box(ax, 10.75, 7.9, 1.55, 0.95, "取平均\n½(·+·)")
    line(ax, [(7.9, 9.0), (11.52, 9.0)]); arrow(ax, (11.52, 9.0), (11.52, 8.85))
    line(ax, [(10.25, 7.67), (11.52, 7.67)]); arrow(ax, (11.52, 7.67), (11.52, 7.9))
    box(ax, 12.47, 7.88, 1.45, 1.0, "$\\mu_t$\n（16 维）", fc=TINT)
    arrow(ax, (12.3, 8.38), (12.47, 8.38))

    # (c)：总线加直角分支
    line(ax, [(0.15, 6.9), (W - 0.15, 6.9)], color=GRID)
    title(6.57, "（c）%s（观测对齐）" % NAME["leg"])
    box(ax, 2.0, 5.6, 10.0, 0.65, "观测 $o_t$（53 维） + 部署条件向量 $\\hat{c}$（30 维，不经编码器）", fc=TINT)
    names = [("FL", "$I$"), ("FR", "$M$"), ("RL", "$P$"), ("RR", "$PM$")]
    bw, step, xl = 3.2, 3.38, 0.32
    cx = [xl + i * step + bw / 2 for i in range(4)]
    mid = (cx[0] + cx[-1]) / 2
    line(ax, [(mid, 5.6), (mid, 5.32)]); line(ax, [(cx[0], 5.32), (cx[-1], 5.32)])
    line(ax, [(cx[0], 0.42), (cx[-1], 0.42)]); arrow(ax, (mid, 0.42), (mid, 0.2))
    # 四个腿网络框外的虚线框：四次调用用的是同一个网络
    box(ax, xl - 0.2, 1.52, 3 * step + bw + 0.4, 1.95, ec=C["leg"], lw=1.3, ls="--", z=1)
    ax.text(mid, 3.2, "同一组权重 $\\theta$", ha="center", va="center", color="#A8530B", fontsize=FS_B)
    for i, (nm, tr) in enumerate(names):
        x, cxx = xl + i * step, cx[i]
        arrow(ax, (cxx, 5.32), (cxx, 5.07))
        box(ax, x, 3.97, bw, 1.1, "%s 视角：%s\n前后腿标志位 $b_i$ = %d" % (nm, tr, i // 2))
        arrow(ax, (cxx, 3.97), (cxx, 2.75))
        ax.text(cxx + 0.12, 3.72, "84 维", va="center")
        box(ax, x, 1.7, bw, 1.05, "$\\ell_\\theta$: MLP\n84-512-256-128-4", ec=C["leg"], lw=2)
        arrow(ax, (cxx, 1.7), (cxx, 1.08))
        ax.text(cxx + 0.12, 1.3, "4 维", va="center")
        box(ax, x, 0.6, bw, 0.48, "放回原位 $R_i^{-1}$")
        line(ax, [(cxx, 0.6), (cxx, 0.42)])
    box(ax, 3.2, -0.4, 7.6, 0.6, "动作均值 $\\mu_t$（16 维）", fc=TINT)
    ax.text(mid, -0.76, "四次调用使用同一组权重 $\\theta$（208260 个参数）", ha="center")
    save(fig, "fig4-1_three_policies")


# ------------------------------------------------------------------ 4-2 视角重排
def fig4_2():
    fig, ax = canvas(7.4)
    order = {"FL": ["FL", "FR", "RL", "RR"], "FR": ["FR", "FL", "RR", "RL"],
             "RL": ["RL", "RR", "FL", "FR"], "RR": ["RR", "RL", "FR", "FL"]}
    xs = [0.25, 1.55, 4.1, 6.0, 7.9, 9.8, 12.75]
    HI = "#F6CFA4"

    def table(y, title, rows):
        ax.text(0.15, y + 0.95, title, ha="left", fontsize=FS_B)
        for i, h in enumerate(["本腿", "视角变换", "位置 1", "位置 2", "位置 3", "位置 4", "前后腿标志位"]):
            ax.text(xs[i] + (0.85 if 2 <= i <= 5 else 0.0), y + 0.3, h,
                    ha="center" if (2 <= i <= 5 or i == 6) else "left", va="center")
        line(ax, [(0.15, y + 0.66), (13.85, y + 0.66)], lw=1.2)
        line(ax, [(0.15, y + 0.02), (13.85, y + 0.02)], lw=0.8)
        for i, (nm, tr, od, bit) in enumerate(rows):
            yy = y - 0.4 - i * 0.68
            ax.text(xs[0], yy, nm, va="center")
            ax.text(xs[1], yy, tr, va="center")
            for j, o in enumerate(od):
                own = o == nm
                box(ax, xs[2 + j], yy - 0.27, 1.7, 0.54, o, r=0.02, fc=HI if own else "white",
                    lw=1.6 if own else 0.8)
            ax.text(xs[6], yy, bit, va="center", ha="center")
        line(ax, [(0.15, yy - 0.42), (13.85, yy - 0.42)], lw=1.2)

    table(6.1, "（a）观测对齐", [("FL", "恒等 $I$", order["FL"], "0"), ("FR", "左右镜像 $M$", order["FR"], "0"),
                             ("RL", "前后换位 $P$", order["RL"], "1"), ("RR", "复合 $PM$", order["RR"], "1")])
    table(1.8, "（b）无前后换位（仅后腿两行不同）", [("RL", "恒等 $I$", order["FL"], "1"), ("RR", "左右镜像 $M$", order["FR"], "1")])
    save(fig, "fig4-2_leg_views")


# ------------------------------------------------------------------ 4-3 系统总体框图
def fig4_3():
    fig, ax = canvas(10.0)
    ts = "--"                                     # 虚线：仅训练时使用
    # 第一行：失效注入 → 机器人与执行器模型 ⇄ 仿真环境
    box(ax, 0.1, 8.3, 3.3, 1.6, "失效注入模块\n电机强度置零\n（加被动阻力）", ec=RED, lw=1.6)
    box(ax, 4.9, 8.3, 4.3, 1.6, "机器人与执行器模型\nGo2-W，腿关节 PD 控制，\n轮电机速度控制")
    box(ax, 10.5, 8.3, 3.35, 1.6, "仿真环境\nIsaac Lab，物理\n步长 5 ms（200 Hz）", fc=TINT)
    arrow(ax, (3.4, 9.1), (4.9, 9.1), color=RED)
    arrow(ax, (9.2, 9.35), (10.5, 9.35)); ax.text(9.85, 9.5, "力矩", ha="center")
    arrow(ax, (10.5, 8.8), (9.2, 8.8)); ax.text(9.85, 8.38, "状态", ha="center")
    # 第二、三行：策略与价值网络（共用一个编码器框）
    box(ax, 3.95, 2.6, 8.8, 4.7, ec="#8A8F94", lw=0.9, z=1)
    ax.text(4.15, 6.95, "策略与价值网络", va="center", fontsize=FS_B, color=NAVY)
    box(ax, 0.1, 4.35, 3.3, 1.95, "部署条件向量 $\\hat{c}$\n（30 维）\n失效标志 $m$，\n其余取标称值", fc=TINT)
    box(ax, 0.1, 2.75, 3.3, 1.15, "真实上下文 $c$\n（仅训练时使用）", fc=TINT, ls=ts)
    box(ax, 4.5, 2.8, 1.9, 2.55, "上下文\n编码器\nenc")
    box(ax, 7.3, 4.35, 5.2, 2.75, ec=C["leg"], lw=2)
    ax.text(9.9, 6.75, "策略网络 $\\pi_\\theta$（50 Hz）", ha="center", va="center", zorder=4)
    box(ax, 7.55, 5.5, 4.7, 0.82, "共享网络")
    box(ax, 7.55, 4.52, 4.7, 0.82, "整机网络、对称网络")
    box(ax, 7.3, 2.8, 5.2, 1.05, "价值网络 $V_\\varphi$", ls=ts)
    arrow(ax, (1.75, 8.3), (1.75, 6.3), color=RED); ax.text(1.9, 7.3, "失效标志", va="center")
    arrow(ax, (3.4, 5.91), (7.55, 5.91)); ax.text(5.45, 6.05, "直接读取", ha="center")
    arrow(ax, (3.4, 4.93), (4.5, 4.93))
    arrow(ax, (6.4, 4.93), (7.55, 4.93)); ax.text(6.85, 5.07, "$z$", ha="center")
    arrow(ax, (3.4, 3.32), (4.5, 3.32), ls=ts)
    arrow(ax, (6.4, 3.32), (7.3, 3.32), ls=ts); ax.text(6.85, 3.46, "$z$", ha="center")
    arrow(ax, (7.9, 7.1), (7.9, 8.3)); ax.text(8.05, 7.72, "动作 $a_t$（16 维）", va="center")
    arrow(ax, (11.1, 8.3), (11.1, 7.1)); ax.text(11.22, 7.72, "观测 $o_t$\n（53 维）", va="center")
    # 第四行：PPO 训练循环 → 检查点 → 评测程序
    box(ax, 7.3, 0.15, 5.2, 1.5, "PPO 训练循环\n计算优势估计，更新策略、\n价值网络与编码器", ls=ts)
    box(ax, 0.1, 0.15, 5.3, 1.5, "评测程序\n加载检查点，按失效类分组\n并行仿真，统计行驶成功率", ec=NAVY, lw=1.6)
    arrow(ax, (7.3, 0.9), (5.4, 0.9)); ax.text(6.35, 1.04, "检查点", ha="center")
    arrow(ax, (8.5, 2.8), (8.5, 1.65), ls=ts); ax.text(8.65, 2.12, "价值估计", va="center")
    arrow(ax, (10.8, 1.65), (10.8, 2.6), ls=ts); ax.text(10.95, 2.12, "更新参数", va="center")
    line(ax, [(13.2, 8.3), (13.2, 0.9)], ls=ts); arrow(ax, (13.2, 0.9), (12.5, 0.9), ls=ts)
    arrow(ax, (13.2, 3.32), (12.5, 3.32), ls=ts)
    ax.text(13.55, 5.2, "观测、奖励（训练时）", ha="center", va="center", rotation=90)
    save(fig, "fig4-3_system")


# ------------------------------------------------------------------ 5-1 能力地图
def fig5_1():
    d = DATA["fig5_1_capability"]
    fig = data_fig(7.6)
    ax = fig.add_axes([0.095, 0.09, 0.885, 0.73])
    for net in ("plain", "sym", "leg"):
        if len(d[net]) > 2:      # 多种子：均值折线，误差棒为样本标准差（与表 5-1 同口径）
            v = [sum(c) / len(c) for c in zip(*d[net])]
            err = [(sum((x - m) ** 2 for x in c) / (len(c) - 1)) ** 0.5 for m, c in zip(v, zip(*d[net]))]
            ax.errorbar(range(5), v, yerr=err, color=C[net], marker=MARK[net], ms=5, capsize=3, label=NAME[net], zorder=3)
            continue
        for s, v in enumerate(d[net]):
            ax.plot(range(5), v, color=C[net], ls="-" if s == 0 else "--", marker=MARK[net], ms=5,
                    mfc=C[net] if s == 0 else "white", label="%s 种子 %d" % (NAME[net], s + 1), zorder=3)
    ax.set_xticks(range(5))
    ax.set_xticklabels(["无失效", "$k$ = 1", "$k$ = 2", "$k$ = 3", "$k$ = 4"])
    ax.set_ylim(0, 1.02)
    ax.set_ylabel("行驶成功率")
    clean(ax)
    h, l = ordered_legend(ax)
    fig.legend(h, l, loc="upper center", ncol=3, frameon=False, columnspacing=1.0, handlelength=2.4,
               handletextpad=0.5)
    save(fig, "fig5-1_capability_map")


# ------------------------------------------------------------------ 5-2 两种子柱状图
def fig5_2():
    d = DATA["fig5_2_bars"]
    fig = data_fig(7.0)
    ax = fig.add_axes([0.095, 0.085, 0.885, 0.77])
    hatch = {"plain": None, "sym": None, "leg": "////"}
    w = 0.25
    for gi, k in enumerate(["k2", "k3"]):
        for ni, net in enumerate(("plain", "sym", "leg")):
            x = gi + (ni - 1) * (w + 0.04)
            seeds = d[k]["seeds"][net]
            ax.bar(x, float(d[k]["mean"][net]), w, color=C[net], hatch=hatch[net], edgecolor="#333333", lw=0.6,
                   zorder=2, label=NAME[net] if gi == 0 else None)
            ax.scatter([x + (i - (len(seeds) - 1) / 2) * min(0.1, 0.18 / max(1, len(seeds) - 1)) for i in range(len(seeds))], seeds, s=20, c="white", edgecolors=INK, linewidths=0.9, zorder=4)
            ax.text(x, max(seeds) + 0.03, d[k]["mean"][net], ha="center")
        ax.text(gi, 0.95, "共享 − 对称：%s" % d[k]["diff"], ha="center",
                bbox=dict(fc="white", ec="none", pad=1.5), zorder=5)
    ax.set_xticks([0, 1])
    ax.set_xticklabels(["$k$ = 2", "$k$ = 3"])
    ax.set_ylim(0, 1.02)
    ax.set_yticks([0, 0.2, 0.4, 0.6, 0.8, 1.0])
    ax.set_ylabel("行驶成功率")
    clean(ax)
    h, l = ax.get_legend_handles_labels()
    h.append(Line2D([0], [0], marker="o", ls="none", mfc="white", mec=INK, ms=5))
    l.append("单个种子")
    fig.legend(h, l, loc="upper center", ncol=4, frameon=False, columnspacing=1.0, handletextpad=0.4)
    save(fig, "fig5-2_bars10000")


# ------------------------------------------------------------------ 5-3 长训练
def fig5_3():
    d = DATA["fig5_3_longrun"]
    its = d["iters"]
    fig = data_fig(8.0)
    # 序列键为 <网络>_s<种子>；两个以内种子按线型区分，多种子时细线加图例只区分网络
    keys = sorted(d["k2"], key=lambda k: (("plain", "sym", "leg").index(k.split("_s")[0]), int(k.split("_s")[1])))
    many = len(keys) > 6
    spec = []
    for key in keys:
        net, seed = key.split("_s")
        first = not any(x[1] == net for x in spec)
        if many:
            spec.append((key, net, "-", NAME[net] if first else "_nolegend_", True))
        else:
            spec.append((key, net, "-" if first else "--", "%s 种子 %s" % (NAME[net], seed), first))
    lo = min(v for k in ("k2", "k3") for s in d[k].values() for v in s if v is not None)
    hi = max(v for k in ("k2", "k3") for s in d[k].values() for v in s if v is not None)
    axs = []
    for i, (k, ttl) in enumerate((("k2", "（a）$k$ = 2"), ("k3", "（b）$k$ = 3"))):
        ax = fig.add_axes([0.095 + i * 0.475, 0.125, 0.41, 0.67])
        for key, net, ls, lab, filled in spec:
            pts = [(x, v) for x, v in zip(its, d[k][key]) if v is not None]
            ax.plot([p[0] for p in pts], [p[1] for p in pts], color=C[net], ls=ls, marker=MARK[net], ms=3 if many else 4.5,
                    lw=0.9 if many else 1.4, alpha=0.85 if many else 1.0, mfc=C[net] if filled else "white", label=lab)
        ax.set_title(ttl, pad=3)
        ax.set_xticks([5000, 10000, 14500, 19000, 23499])
        ax.set_xticklabels(["5", "10", "14.5", "19", "23.5"])
        ax.set_xlabel("训练迭代次数（千次）")
        ax.set_xlim(4000, 24500)
        ax.set_ylim(int(lo * 10) / 10.0, int(hi * 10 + 1) / 10.0)     # 两图同一刻度
        clean(ax)
        ax.grid(axis="x", color=GRID, lw=0.5)
        axs.append(ax)
    axs[0].set_ylabel("行驶成功率")
    h, l = ordered_legend(axs[0])
    fig.legend(h, l, loc="upper center", ncol=3 if len(l) != 4 else 2, frameon=False, handlelength=2.6,
               columnspacing=1.0)
    save(fig, "fig5-3_longrun")


# ------------------------------------------------------------------ 备用：存活率与行驶成功率
def fig5_7():
    d = DATA["fig5_7_survival"]
    fig = data_fig(7.4)
    w = 0.36
    for i, (k, ttl) in enumerate((("k2", "（a）$k$ = 2"), ("k3", "（b）$k$ = 3"))):
        ax = fig.add_axes([0.095 + i * 0.46, 0.095, 0.43, 0.68])
        for ni, net in enumerate(ORDER):
            for mi, m in enumerate(("S", "D")):
                x = ni + (mi - 0.5) * w
                seeds = d[k][net][m]
                v = sum(seeds) / len(seeds)
                ax.bar(x, v, w, color="white" if m == "S" else C[net], hatch="////" if m == "S" else None,
                       edgecolor=C[net], lw=0.9, zorder=2)
                ax.scatter([x] * len(seeds), seeds, s=9, c="white", edgecolors=INK, linewidths=0.6, zorder=4)
                ax.text(x + (0.04 if mi else -0.04), max(seeds) + 0.035, "%.3f" % v, ha="center", zorder=5,
                        bbox=dict(fc="white", ec="none", pad=0.4))
        ax.set_title(ttl, pad=3)
        ax.set_xticks(range(3))
        ax.set_xticklabels([NAME[n] for n in ORDER])
        ax.set_ylim(0, 1.13)
        ax.set_yticks([0, 0.2, 0.4, 0.6, 0.8, 1.0])
        clean(ax)
        if i:
            ax.set_yticklabels([])
        else:
            ax.set_ylabel("回合比例")
    h = [matplotlib.patches.Patch(fc="white", ec=INK, hatch="////"), matplotlib.patches.Patch(fc="#777777", ec=INK),
         Line2D([0], [0], marker="o", ls="none", mfc="white", mec=INK, ms=4)]
    fig.legend(h, ["存活率 $S_k$（斜线）", "行驶成功率 $D_k$（实心）", "单个种子"], loc="upper center", ncol=3,
               frameon=False, columnspacing=1.2, handletextpad=0.5)
    save(fig, "fig5-7_survival")


# ------------------------------------------------------------------ 备用：失效标志延迟
def fig5_8():
    d = DATA["fig5_8_delay"]
    t = d["delay_s"]
    fig = data_fig(7.4)
    axs = []
    for i, (k, ttl) in enumerate((("k2", "（a）$k$ = 2"), ("k3", "（b）$k$ = 3"))):
        ax = fig.add_axes([0.095 + i * 0.475, 0.14, 0.42, 0.67])
        vals = [v for n in ORDER for v in d[k][n]]
        lo = int(min(vals) * 10) / 10.0           # 两图各取下界，跨度同为 0.4，便于比较差值
        assert max(vals) < lo + 0.38
        for net in ("plain", "sym", "leg"):
            ax.plot(t, d[k][net], color=C[net], marker=MARK[net], ms=4.5, lw=1.4, label=NAME[net], zorder=3)
            for x, v in zip(t, d[k][net]):
                ax.annotate("%.3f" % v, (x, v), xytext=(0, 5.5), textcoords="offset points", ha="center", va="bottom",
                            color="#5F5F5F" if net == "plain" else C[net], zorder=2.5, bbox=dict(fc="white", ec="none", pad=0.3))
        ax.set_title(ttl, pad=3)
        ax.set_xticks(t)
        ax.set_xticklabels(["0" if x == 0 else "%.2f" % x for x in t])
        ax.set_xlabel("失效标志延迟（s）")
        ax.set_xlim(-0.018, 0.218)
        ax.set_ylim(lo, lo + 0.4)
        ax.set_yticks([lo + 0.1 * j for j in range(5)])
        ax.set_yticklabels(["%.1f" % (lo + 0.1 * j) for j in range(5)])
        clean(ax)
        axs.append(ax)
    axs[0].set_ylabel("行驶成功率")
    h, l = ordered_legend(axs[0])
    fig.legend(h, l, loc="upper center", ncol=3, frameon=False, handlelength=2.4, columnspacing=1.0)
    save(fig, "fig5-8_flag_delay")


# ------------------------------------------------------------------ 5-4 试探设计
def fig5_4():
    fig, ax = canvas(8.0)
    box(ax, 0.2, 6.75, 13.6, 1.1, "256 种三腿组合（四条腿选三条，每条腿一个失效电机）\n按固定规则分为 A、B 两组，各 128 种；左右镜像在同一组",
        fc=TINT)
    ax.text(7.0, 6.35, "A 组（128 种）", ha="center", fontsize=FS_B)
    ax.text(11.55, 6.35, "B 组（128 种）", ha="center", fontsize=FS_B)
    k = 0
    for net in ("leg", "sym", "fix"):
        nm = NAME[net]
        for tr in ("A", "B"):
            y = 5.55 - k * 0.82
            ax.text(0.2, y + 0.3, "%s\n留出 %s 组" % (nm, "B" if tr == "A" else "A"), va="center", linespacing=1.2)
            for fold, x in (("A", 4.85), ("B", 9.4)):
                if fold == tr:
                    box(ax, x, y, 4.3, 0.62, "训练（见过）", fc="#C9D6DF", ec=C[net], lw=1.4)
                else:
                    box(ax, x, y, 4.3, 0.62, "留出，只测试（未见）", ec=C[net], lw=1.4, ls="--")
            k += 1
    ax.text(WIDTH_CM / 2, 0.55, "训练设置：种子 1，10000 次迭代；$k$ = 1、2 失效照常训练\n"
            "含被留出组合的 $k$ = 4 组合（1200 种）不参与训练，其余 620 种参与", ha="center", va="center", linespacing=1.5)
    save(fig, "fig5-4_probe_design")


# ------------------------------------------------------------------ 5-5 试探结果
def fig5_5():
    d = DATA["fig5_5_probe"]
    fig = data_fig(8.0)
    ax = fig.add_axes([0.095, 0.085, 0.885, 0.79])
    w = 0.5
    xt, xl = [], []
    for ni, net in enumerate(("leg", "sym", "fix")):
        for gi, (key, gl) in enumerate((("B", "留出 B"), ("A", "留出 A"))):
            seen, unseen = d[net][key]
            x = ni * 3.0 + gi * 1.25
            for off, v, fc, hatch, lab in ((-w / 2 - 0.02, seen, C[net], None, "见过的那一组"),
                                           (w / 2 + 0.02, unseen, "white", "////", "未见的那一组")):
                ax.bar(x + off, v, w, color=fc, edgecolor=C[net], hatch=hatch, lw=1.1, zorder=2,
                       label=lab if ni == 0 and gi == 0 else None)
                ax.text(x + off + (-0.04 if off < 0 else 0.04), v + 0.012, "%.3f" % v, ha="center", fontsize=FS,
                        rotation=90, va="bottom")
            xt.append(x)
            xl.append(gl)
        nm = NAME[net]
        ax.text(ni * 3.0 + 0.625, 0.935, nm.replace("的共享", "的\n共享"), ha="center", va="center", fontsize=FS, linespacing=1.1)
        ax.text(ni * 3.0 + 0.625, 0.805, "见过 − 未见 %s\n（阈值 %s）" % (d[net]["diff"], d[net]["bound"]), ha="center",
                va="center", fontsize=FS)
    ax.set_xticks(xt)
    ax.set_xticklabels(xl)
    ax.set_ylim(0, 0.97)
    ax.set_yticks([0, 0.2, 0.4, 0.6])
    ax.set_xlim(-0.8, 8.05)
    ax.set_ylabel("行驶成功率")
    clean(ax, None)
    fig.legend(loc="upper center", ncol=2, frameon=False)
    save(fig, "fig5-5_probe_result")


# ------------------------------------------------------------------ 5-6 对齐对照
def fig5_6():
    d = DATA["fig5_6_align"]
    fig = data_fig(13.6)
    ax = fig.add_axes([0.11, 0.625, 0.87, 0.26])
    for i in range(2):
        for off, key, net, hatch, lab in ((-0.18, "unseen_aligned", "leg", None, "共享网络"),
                                          (0.18, "unseen_fixed", "fix", "xxx", NAME["fix"])):
            v = d[key][i]
            ax.bar(i + off, v, 0.32, color=C[net], hatch=hatch, edgecolor="#333333", lw=0.6, zorder=2,
                   label=lab if i == 0 else None)
            ax.text(i + off, v + 0.025, "%.3f" % v, ha="center", va="bottom", zorder=5,
                    bbox=dict(fc="white", ec="none", pad=0.6))
        ax.text(i, 0.73, "差 %s" % d["unseen_diff"][i].replace("-", "\u2212"), ha="center")
    ax.set_xticks([0, 1])
    ax.set_xticklabels(["全部集合（256 种）", "主检验集合（128 种）"])
    ax.set_xlim(-0.6, 1.6)
    ax.set_ylim(0, 0.82)
    ax.set_ylabel("行驶成功率")
    ax.set_title("（a）未见三腿组合上的行驶成功率", pad=26)
    clean(ax, None)
    ax.legend(loc="lower center", bbox_to_anchor=(0.5, 0.98), ncol=2, frameon=False)

    ax = fig.add_axes([0.11, 0.07, 0.87, 0.35])
    runs = [("aligned_B", "leg", None, "共享网络，留出 B"), ("aligned_A", "leg", "////", "共享网络，留出 A"),
            ("fixed_B", "fix", None, "无前后换位，留出 B"), ("fixed_A", "fix", "////", "无前后换位，留出 A")]
    w = 0.19
    for ri, (key, net, hatch, lab) in enumerate(runs):
        ax.bar([i + (ri - 1.5) * w for i in range(5)], d["dev_diff"][key], w, color="white" if hatch else C[net],
               edgecolor=C[net], hatch=hatch, lw=1.0, label=lab, zorder=2)
    ax.axhline(0, color=INK, lw=0.8, zorder=3)
    ax.axhspan(-d["bound"], d["bound"], color="#EDEDED", zorder=0)
    ax.set_xticks(range(5))
    ax.set_xticklabels(["无失效", "$k$ = 1", "$k$ = 2", "$k$ = 3", "$k$ = 4"])
    ax.set_ylim(-0.14, 0.06)
    ax.set_ylabel("行驶成功率之差")
    ax.set_title("（b）开发集：留出训练减全组合训练的共享网络", pad=38)
    clean(ax, None)
    ax.legend(loc="lower center", bbox_to_anchor=(0.5, 0.99), ncol=2, frameon=False)
    save(fig, "fig5-6_aligned_vs_fixed")


# ------------------------------------------------------------------ 5-5 失效前后的行为对比（仿真画面 + 速度曲线）
MEDIA = os.path.join(HERE, "..", "..", "media", "isaac", "showcase", "paper_keyframes")
BEHAV_NETS = (("leg", "lsc"), ("sym", "msym"), ("plain", "phc"))      # 论文网络代号 -> 录像文件里的代号
BEHAV_FRAMES = (("04.0", "$t$ = 4 s"), ("08.0", "$t$ = 8 s"), ("15.0", "$t$ = 15 s"))
BEHAV_CROP_W, BEHAV_CROP_H = 780, 530           # 1920x1080 原始帧上的裁剪尺寸（九格相同，机器人大小可比）
# 各帧机器人中心（像素），裁剪框以此居中
BEHAV_CENTER = {("phc", "04.0"): (943, 558), ("phc", "08.0"): (930, 580), ("phc", "15.0"): (946, 580),
                ("msym", "04.0"): (965, 573), ("msym", "08.0"): (950, 592), ("msym", "15.0"): (964, 600),
                ("lsc", "04.0"): (962, 528), ("lsc", "08.0"): (965, 566), ("lsc", "15.0"): (993, 562)}


def behav_tone(im):
    """统一的明度曲线（九格相同）：压暗浅灰地面、保留白色机身，色相不变。只改显示对比度，不改画面内容。"""
    import numpy as np
    a = np.asarray(im.convert("RGB"), dtype=float) / 255.0
    lum = a @ np.array([0.299, 0.587, 0.114])
    new = np.interp(lum, [0, 0.35, 0.60, 0.80, 0.86, 0.93, 1.0], [0, 0.36, 0.52, 0.64, 0.75, 0.94, 1.0])
    return np.clip(a * (new / np.maximum(lum, 1e-6))[..., None], 0, 1)


def fig5_9():
    import csv
    from PIL import Image
    with open(os.path.join(MEDIA, "V1_k3main_steps.csv"), encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f))
    t = [float(r["time_s"]) for r in rows]
    H, WF = 13.6, WIDTH_CM                   # 图宽用满版心
    fig = data_fig(H, WF)
    x0, gap, head = 0.6, 0.08, 0.4
    w = (WF - x0 - 2 * gap - 0.02) / 3
    h = w * BEHAV_CROP_H / BEHAV_CROP_W
    for j, (net, tag) in enumerate(BEHAV_NETS):
        fig.text((x0 + j * (w + gap) + w / 2) / WF, (H - head / 2) / H, NAME[net], ha="center", va="center")
        for i, (frame, lab) in enumerate(BEHAV_FRAMES):
            y = H - head - (i + 1) * h - i * gap
            ax = fig.add_axes([(x0 + j * (w + gap)) / WF, y / H, w / WF, h / H])
            im = Image.open(os.path.join(MEDIA, "V1_%s_t%ss_1920x1080.png" % (tag, frame)))
            cx, cy = BEHAV_CENTER[(tag, frame)]
            box4 = (cx - BEHAV_CROP_W // 2, cy - BEHAV_CROP_H // 2, cx + BEHAV_CROP_W // 2, cy + BEHAV_CROP_H // 2)
            ax.imshow(behav_tone(im.crop(box4)), interpolation="lanczos", aspect="auto")
            ax.set_xticks([])
            ax.set_yticks([])
            for sp in ax.spines.values():
                sp.set_color(GRID)
            if j == 0:
                fig.text(0.28 / WF, (y + h / 2) / H, lab, ha="center", va="center", rotation=90)
    top = H - head - 3 * h - 2 * gap
    ax = fig.add_axes([1.15 / WF, 1.05 / H, (WF - 1.55) / WF, (top - 1.05 - 0.78) / H])
    cmd = float(rows[0]["cmd_speed_mps"])
    sty = {"leg": dict(color=C["leg"], lw=1.0, marker="^", ms=4.5, mfc="white", mew=0.9, zorder=5),
           "sym": dict(color=C["sym"], lw=1.6, zorder=4),
           "plain": dict(color=C["plain"], lw=1.5, zorder=3)}
    every = max(1, int(round(1.0 / (t[1] - t[0]))))          # 共享网络每隔 1 s 一个三角标记
    for net, tag in BEHAV_NETS:
        ax.plot(t, [float(r["v_along_cmd_%s_mps" % tag]) for r in rows], label=NAME[net],
                markevery=every if net == "leg" else None, **sty[net])
    ax.axhline(cmd, color=INK, lw=0.9, ls="--", label="指令速度", zorder=2)
    ax.axhline(cmd / 2, color=INK, lw=0.9, ls=":", label="指令速度的一半", zorder=2)
    ax.axvline(5.0, color=RED, lw=0.9, zorder=2)
    ax.text(5.15, 1.42, "第 5 s 电机失效", color=RED, va="center")
    ax.set_xlim(0, 20)
    ax.set_ylim(-0.1, 1.55)
    ax.set_xlabel("时间（s）")
    ax.set_ylabel("速度（m/s）")
    ax.set_xticks(range(0, 21, 5))
    ax.set_yticks([0, 0.5, 1.0, 1.5])
    ax.yaxis.set_label_coords(-0.06, 0.5)
    clean(ax)
    ax.legend(loc="lower center", bbox_to_anchor=(0.5, 1.0), ncol=5, frameon=False, columnspacing=0.9,
              handlelength=1.8, handletextpad=0.4)
    save(fig, "fig5-9_behavior")


FIGS = [fig1_1, fig2_2, fig3_1, fig3_2, fig3_3, fig3_4, fig3_5, fig4_1, fig4_2, fig4_3,
        fig5_1, fig5_2, fig5_3, fig5_4, fig5_5, fig5_6, fig5_7, fig5_8, fig5_9]

if __name__ == "__main__":
    sel = sys.argv[1:]
    for f in FIGS:
        name = f.__name__.replace("_", "-")
        if not sel or any(name.startswith(s) for s in sel):
            f()
