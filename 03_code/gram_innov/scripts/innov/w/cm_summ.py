"""Capability-map summary (12-05). python cm_summ.py <results/cmap dir> <out dir>
Writes <out>/tables.md (one table per axis: rows = dose, columns = model/mode), <out>/gaps.md (collapse doses),
<out>/cm_all.csv (every metric of every finished run) and <out>/figs/<suite>_{surv,ret}.png.
Metrics per (model, mode, condition):
  surv   fraction of envs without a fall (base / hip / thigh / head contact) in 20 s (D1: fraction upright at 10 s)
  ret    normalised return = tracking reward sum / 30 (as in all earlier tables; falls stop the sum)
  prog   progress ratio: (v_xy . unit command) integrated after onset / (|command| * time after onset), envs with |c| >= 0.1;
         a fall counts as zero velocity for the rest of the episode
  verr   |command_xy - v_xy| averaged over alive steps          power  mean sum_j |tau_j * qdot_j| over alive steps (W)
  fall_t median time of the falls (s); fall_roll = share of falls whose pre-fall tilt is mainly roll (|g_y| > |g_x|);
  fall_fwd = share of falls with nose-down pre-fall tilt (g_x > 0); fall_h = median pre-fall base height (m)
  D1 only: up5 / up10 / up20 = fraction upright (tilt < 30 deg and base > 0.25 m) at 5 / 10 / 20 s; rec = fraction that was
  upright for 0.5 s at some time; rec_t = median time of that (s)
"""
import csv, json, os, sys
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cm_gen import axes, ORDER1  # noqa: E402

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

RD, OUT = sys.argv[1], sys.argv[2]
os.makedirs(OUT + "/figs", exist_ok=True); os.makedirs(OUT + "/figs_appendix", exist_ok=True)
DT, T = 0.02, 1000
MODELS = [("M0", "原生 DR"), ("M1", "GRAM"), ("M2s1", "GRAM+故障 s1"), ("M2s2", "GRAM+故障 s2"), ("M2s4", "GRAM+故障 s4"),
          ("M3", "DR+故障"), ("M4s1", "GRAM+故障族 s1"), ("M4s2", "GRAM+故障族 s2"),
          ("RRL", "鲁棒 RL"), ("CRL", "情境 RL"), ("M0s2", "原生 DR s2"), ("M1s2", "GRAM s2"), ("M0s3", "原生 DR s3"),
          ("M1s3", "GRAM s3"), ("RLr1", "robot_lab 粗糙 s1"), ("RLr2", "robot_lab 粗糙 s2"), ("RLf1", "robot_lab 平地 s1"),
          ("RLf2", "robot_lab 平地 s2")]
GRAMS = {"M1", "M2s1", "M2s2", "M2s4", "M4s1", "M4s2", "M1s2", "M1s3"}
COL = {"M0": "#444444", "M1": "#1f77b4", "M2s1": "#d62728", "M2s2": "#ff7f0e", "M2s4": "#e377c2", "M3": "#2ca02c",
       "M4s1": "#9467bd", "M4s2": "#8c564b", "RRL": "#17becf", "CRL": "#bcbd22", "M0s2": "#999999", "M1s2": "#6baed6",
       "M0s3": "#bbbbbb", "M1s3": "#9ecae1", "RLr1": "#e6550d", "RLr2": "#fd8d3c", "RLf1": "#31a354", "RLf2": "#74c476"}
S, tier = axes()
from rl_gen import RLAX  # noqa: E402
S["B3_rl_terrain"] = RLAX; tier["B3_rl_terrain"] = 2


def metrics(model, suite, tag):
    f = f"{RD}/{model}/{suite}/{tag}"
    if not os.path.exists(f + ".json"):
        return None
    j = json.load(open(f + ".json")); z = np.load(f + ".npz")
    onset = j["onset"]; tpost = (T - onset) * DT
    out = {}
    for mode, v in j["modes"].items():
        m = {"surv": v["survival_rate"], "ret": v["norm_return_mean"], "by_kind": v.get("by_kind")}
        # command: the onset snapshot is all-zero when onset = 0 (the command term fills it after the first step), so use the
        # per-env mean command over alive post-onset steps (constant commands -> identical; for W_CMDREV runs prog is not meaningful)
        c = z[mode + "_cmd_onset"][:, :2]
        if not np.abs(c).any():
            c = z[mode + "_cmd_orig"][:, :2]
        cn = np.linalg.norm(c, axis=1); ok = cn >= 0.1
        m["prog"] = float((z[mode + "_sum_prog"][ok] / tpost / cn[ok]).mean()) if ok.any() else np.nan
        m["verr"] = float(z[mode + "_verr_orig"].mean())
        if mode + "_tfall" in z:
            tf = z[mode + "_tfall"]; fell = tf >= 0; pg = z[mode + "_fail_pg"][fell]
            m["fall_frac"] = float(fell.mean())
            m["fall_t"] = float(np.median(tf[fell]) * DT) if fell.any() else np.nan
            m["fall_roll"] = float((np.abs(pg[:, 1]) > np.abs(pg[:, 0])).mean()) if fell.any() else np.nan
            m["fall_fwd"] = float((pg[:, 0] > 0).mean()) if fell.any() else np.nan
            m["fall_h"] = float(np.median(z[mode + "_fail_h"][fell])) if fell.any() else np.nan
            m["power"] = float(z[mode + "_power"].mean())
            for k, key in ((250, "up5"), (500, "up10"), (T - 2, "up20")):   # up998 since the 12-06 fix; old runs (up999) were invalid
                m[key] = float(z[f"{mode}_up{k}"].mean()) if f"{mode}_up{k}" in z else np.nan
            tr = z[mode + "_trec"]; m["rec"] = float((tr >= 0).mean()); m["rec_t"] = float(np.median(tr[tr >= 0]) * DT) if (tr >= 0).any() else np.nan
        out[mode] = m
    return out


def primary(suite, m):
    return m.get("up10", np.nan) if suite == "D1_recovery" else m["surv"]


R = {}   # (model, suite, tag) -> {mode: metrics}
for suite, rows in S.items():
    for mk, _ in MODELS:
        for r in rows:
            x = metrics(mk, suite, r[0])
            if x is not None:
                R[(mk, suite, r[0])] = x
present = [mk for mk, _ in MODELS if any(k[0] == mk for k in R)]
lab = dict(MODELS)


def f3(x):
    return "—" if x is None or (isinstance(x, float) and np.isnan(x)) else f"{x:.2f}"


# ---------------- CSV ----------------
keys = ["surv", "ret", "prog", "verr", "fall_frac", "fall_t", "fall_roll", "fall_fwd", "fall_h", "power", "up5", "up10", "up20", "rec", "rec_t"]
with open(OUT + "/cm_all.csv", "w", newline="") as fh:
    w = csv.writer(fh); w.writerow(["model", "suite", "sweep", "dose", "tag", "mode"] + keys)
    for suite, rows in S.items():
        for tag, _e, _a, sw, dose in rows:
            for mk in present:
                for mode, m in R.get((mk, suite, tag), {}).items():
                    w.writerow([mk, suite, sw, dose, tag, mode] + [round(m[k], 4) if isinstance(m.get(k), float) else m.get(k) for k in keys])

# ---------------- tables ----------------
L = ["# 能力地图结果表（自动生成，cm_summ.py）", "",
     "格子 = 存活 / 分数 / 前进比（D1 为 10 秒时直立比例 / 分数 / 5 秒后恢复比例 rec）。— = 未跑完。单种子，差值 < 0.01 不解读。", ""]
for suite in ORDER1 + [s for s in S if s not in ORDER1]:
    rows = S[suite]
    if not any((mk, suite, r[0]) in R for mk in present for r in rows):
        continue
    L += [f"## {suite}", ""]
    cols = [(mk, "gram") for mk in present] + [(mk, md) for mk in present if mk in GRAMS for md in ("zero", "full")]
    cols = [c for c in cols if any(c[1] in R.get((c[0], suite, r[0]), {}) for r in rows)]
    L.append("| 序列 | 剂量 | 标签 | " + " | ".join(f"{lab[mk]}{'' if md == 'gram' else (' z=0' if md == 'zero' else ' 教师')}" for mk, md in cols) + " |")
    L.append("|" + "---|" * (3 + len(cols)))
    for tag, _e, _a, sw, dose in rows:
        cells = []
        for mk, md in cols:
            m = R.get((mk, suite, tag), {}).get(md)
            if m is None:
                cells.append("—")
            elif suite == "D1_recovery":
                cells.append(f"{f3(m.get('up10'))} / {f3(m['ret'])} / {f3(m.get('rec'))}")
            else:
                cells.append(f"{f3(m['surv'])} / {f3(m['ret'])} / {f3(m['prog'])}")
        L.append(f"| {sw} | {dose} | {tag} | " + " | ".join(cells) + " |")
    if suite == "A2_weak_one":   # per joint type
        L += ["", "按坏的关节类型（部署模式，存活 / 分数）：", ""]
        L.append("| 强度 | " + " | ".join(f"{lab[mk]} {k}" for mk in present for k in ("hip", "thigh", "calf", "wheel")) + " |")
        L.append("|" + "---|" * (1 + 4 * len(present)))
        for tag, _e, _a, sw, dose in rows:
            cells = []
            for mk in present:
                bk = (R.get((mk, suite, tag), {}).get("gram") or {}).get("by_kind") or {}
                cells += [f"{bk[k]['surv']:.2f} / {bk[k]['ret']:.2f}" if k in bk else "—" for k in ("hip", "thigh", "calf", "wheel")]
            L.append(f"| {dose} | " + " | ".join(cells) + " |")
    # failure modes at the most severe finished dose of each sweep (deployed)
    L += ["", "摔倒方式（部署模式；每个序列最重的已完成剂量）：摔倒比例 / 摔倒时间中位数 s / 以横滚为主的比例 / 前倾比例 / 摔前机身高度中位数 m", ""]
    L.append("| 序列 | 标签 | " + " | ".join(lab[mk] for mk in present) + " |"); L.append("|" + "---|" * (2 + len(present)))
    sweeps = []
    for r in rows:
        if r[3] not in sweeps:
            sweeps.append(r[3])
    for sw in sweeps:
        tags = [r[0] for r in rows if r[3] == sw]
        last = next((t for t in reversed(tags) if any((mk, suite, t) in R for mk in present)), None)
        if last is None:
            continue
        cells = []
        for mk in present:
            m = R.get((mk, suite, last), {}).get("gram")
            cells.append("—" if m is None or "fall_frac" not in m else
                         f"{f3(m['fall_frac'])} / {f3(m['fall_t'])} / {f3(m['fall_roll'])} / {f3(m['fall_fwd'])} / {f3(m['fall_h'])}")
        L.append(f"| {sw} | {last} | " + " | ".join(cells) + " |")
    L.append("")
    # ---------------- figures ----------------
    sweeps_n = [sw for sw in sweeps if any((mk, suite, r[0]) in R for mk in present for r in rows if r[3] == sw)]
    for metric, ylab in (("primary", "survival (D1: upright at 10 s)"), ("ret", "normalised return")):
        nc = min(4, len(sweeps_n)); nr = (len(sweeps_n) + nc - 1) // nc
        fig, axs = plt.subplots(nr, nc, figsize=(max(6.0, 3.2 * nc), 2.6 * nr + 0.8), squeeze=False)
        for i, sw in enumerate(sweeps_n):
            ax = axs[i // nc][i % nc]
            rr = [r for r in rows if r[3] == sw]
            numeric = sw not in ("struct", "struct_w", "cmd_combo", "cmd_reverse")
            xs = [r[4] if numeric else k for k, r in enumerate(rr)]
            for mk in present:
                for md, ls in (("gram", "-"), ("full", ":")):
                    if md == "full" and mk not in ("M1", "M2s1"):
                        continue
                    ys = []
                    for r in rr:
                        m = R.get((mk, suite, r[0]), {}).get(md)
                        ys.append(np.nan if m is None else (primary(suite, m) if metric == "primary" else m["ret"]))
                    if np.all(np.isnan(ys)):
                        continue
                    ax.plot(xs, ys, ls, marker="o", ms=3, lw=1.4 if md == "gram" else 1.0, color=COL[mk],
                            label=mk + ("" if md == "gram" else " teacher"))
            if not numeric:
                ax.set_xticks(xs); ax.set_xticklabels([r[0] for r in rr], rotation=30, fontsize=6)
            if metric == "primary":
                ax.axhline(0.9, color="grey", lw=0.5, ls="--"); ax.axhline(0.5, color="grey", lw=0.5, ls="--"); ax.set_ylim(-0.03, 1.03)
            ax.set_title(sw, fontsize=8); ax.tick_params(labelsize=7)
        for k in range(len(sweeps_n), nr * nc):
            axs[k // nc][k % nc].axis("off")
        h, lb = axs[0][0].get_legend_handles_labels()
        fig.legend(h, lb, fontsize=7, loc="lower center", ncol=min(4, max(1, len(lb))), frameon=False)
        fig.suptitle(f"{suite}: {ylab} (single seed per model)", fontsize=9)
        fig.tight_layout(rect=(0, 0.12, 1, 0.93))
        fig.savefig(f"{OUT}/figs_appendix/{suite}_{'surv' if metric == 'primary' else 'ret'}.png", dpi=80); plt.close(fig)
open(OUT + "/tables_appendix.md", "w").write("\n".join(L))

# ---------------- gap list ----------------
G = ["# gap 清单（自动生成，事实）", "",
     "每个剂量序列（从轻到重）上，部署模式的主指标（存活率；D1 为 10 秒直立比例）第一次低于 0.9 / 0.5 的剂量。"
     "'>x' = 到最重剂量 x 仍未低于。单种子。", ""]
G.append("| 轴 | 序列 | " + " | ".join(f"{lab[mk]} <0.9 / <0.5" for mk in present) + " |")
G.append("|" + "---|" * (2 + len(present)))
first_drop = {}
for suite in ORDER1 + [s for s in S if s not in ORDER1]:
    rows = S[suite]; sweeps = []
    for r in rows:
        if r[3] not in sweeps:
            sweeps.append(r[3])
    for sw in sweeps:
        rr = [r for r in rows if r[3] == sw]
        if len(rr) < 2 or sw in ("struct", "struct_w", "cmd_combo", "cmd_reverse"):
            continue
        cells, anyv = [], False
        for mk in present:
            vals = [(r[4], R.get((mk, suite, r[0]), {}).get("gram")) for r in rr]
            done = [(d, primary(suite, m)) for d, m in vals if m is not None]
            if not done:
                cells.append("—"); continue
            anyv = True
            d9 = next((d for d, v in done if v < 0.9), None); d5 = next((d for d, v in done if v < 0.5), None)
            first_drop[(mk, suite, sw)] = d9
            cells.append(f"{d9 if d9 is not None else '>' + str(done[-1][0])} / {d5 if d5 is not None else '>' + str(done[-1][0])}")
        if anyv:
            G.append(f"| {suite} | {sw} | " + " | ".join(cells) + " |")
G += ["", "在 GRAM+故障 s1（M2s1）部署模式第一次低于 0.9 的剂量处（没有低于则取最重剂量）比较各模型的主指标：", ""]
cmpc = [("M0", "gram"), ("RRL", "gram"), ("CRL", "gram"), ("M3", "gram"), ("M1", "gram"), ("M1", "full"), ("M2s1", "gram"),
        ("M2s1", "zero"), ("M2s1", "full"), ("M4s1", "gram"), ("M4s1", "full")]
cmpc = [c for c in cmpc if c[0] in present]
G.append("| 轴 | 序列 | 剂量 | " + " | ".join(f"{lab[mk]}{'' if md == 'gram' else (' z=0' if md == 'zero' else ' 教师')}" for mk, md in cmpc)
         + " | M2s1 教师−部署 | M2s1−M0 | M2s1−M1 |")
G.append("|" + "---|" * (6 + len(cmpc)))
for suite in ORDER1 + [s for s in S if s not in ORDER1]:
    rows = S[suite]; sweeps = []
    for r in rows:
        if r[3] not in sweeps:
            sweeps.append(r[3])
    for sw in sweeps:
        rr = [r for r in rows if r[3] == sw]
        if len(rr) < 2 or sw in ("struct", "struct_w", "cmd_combo", "cmd_reverse"):
            continue
        d9 = first_drop.get(("M2s1", suite, sw))
        cand = [r for r in rr if r[4] == d9] if d9 is not None else [r for r in reversed(rr) if ("M2s1", suite, r[0]) in R][:1]
        if not cand:
            continue
        r = cand[0]
        vals = {}
        for mk, md in cmpc:
            m = R.get((mk, suite, r[0]), {}).get(md)
            vals[(mk, md)] = primary(suite, m) if m is not None else np.nan
        dd = lambda a, b: f"{a - b:+.2f}" if not (np.isnan(a) or np.isnan(b)) else "—"
        G.append(f"| {suite} | {sw} | {r[4]} | " + " | ".join(f3(vals[c]) for c in cmpc) + " | "
                 + dd(vals.get(("M2s1", "full"), np.nan), vals.get(("M2s1", "gram"), np.nan)) + " | "
                 + dd(vals.get(("M2s1", "gram"), np.nan), vals.get(("M0", "gram"), np.nan)) + " | "
                 + dd(vals.get(("M2s1", "gram"), np.nan), vals.get(("M1", "gram"), np.nan)) + " |")

# ---- (12-06) ceiling at each GRAM-type model's own collapse doses, ranked lists, seed counts ----
MAINM = [m for m in ["M0", "RRL", "CRL", "M3", "M1", "M2s1", "M4s1"] if m in present]
FAM = {"M0": ["M0", "M0s2"], "M1": ["M1", "M1s2"], "M2s1": ["M2s1", "M2s2", "M2s4"], "M4s1": ["M4s1", "M4s2"]}
TEACH = [m for m in ["M1", "M2s1", "M4s1", "M1s2", "M2s2", "M2s4", "M4s2"] if m in present]


def pv(mk, suite, tag, md="gram"):
    m = R.get((mk, suite, tag), {}).get(md)
    return primary(suite, m) if m is not None else np.nan


def seeds(mk, suite, tag):
    """value string with seed count: s1 value, plus range over the family's seeds that have this result"""
    fam = [x for x in FAM.get(mk, [mk]) if not np.isnan(pv(x, suite, tag))]
    v = [pv(x, suite, tag) for x in fam]
    if len(v) <= 1:
        return f"{pv(mk, suite, tag):.2f}（1 种子）"
    return f"{pv(mk, suite, tag):.2f}（{len(v)} 种子 {min(v):.2f}–{max(v):.2f}）"


SW = []   # (suite, sweep, rows)
for suite in ORDER1 + [s for s in S if s not in ORDER1]:
    seen = []
    for r in S[suite]:
        if r[3] not in seen:
            seen.append(r[3])
    for sw in seen:
        rr = [r for r in S[suite] if r[3] == sw]
        if len(rr) >= 2 and sw not in ("struct", "struct_w", "cmd_combo", "cmd_reverse"):
            SW.append((suite, sw, rr))

G += ["", "## 各 GRAM 类模型在**自己的**崩溃点处：部署 → 教师（教师 − 部署 = 拿到真实信息时还能多保住的比例，即上限）", "",
      "格子：剂量: 部署 → 教师（差）。'—' = 该模型在这个序列上没有低于阈值或还没测。", ""]
G.append("| 轴 | 序列 | " + " | ".join(f"{lab[m]} @<0.9 | {lab[m]} @<0.5" for m in TEACH) + " |")
G.append("|" + "---|" * (2 + 2 * len(TEACH)))
CEIL = []
for suite, sw, rr in SW:
    cells, anyv = [], False
    for m in TEACH:
        for thr in (0.9, 0.5):
            r = next((r for r in rr if pv(m, suite, r[0]) < thr), None)
            if r is None:
                cells.append("—"); continue
            a, b = pv(m, suite, r[0]), pv(m, suite, r[0], "full"); anyv = True
            cells.append(f"{r[4]}: {a:.2f} → {b:.2f}（{b - a:+.2f}）" if not np.isnan(b) else f"{r[4]}: {a:.2f} → —")
    if anyv:
        G.append(f"| {suite} | {sw} | " + " | ".join(cells) + " |")
    for m in TEACH:          # all doses, for the ranked ceiling list
        for r in rr:
            a, b = pv(m, suite, r[0]), pv(m, suite, r[0], "full")
            if not (np.isnan(a) or np.isnan(b)):
                CEIL.append((b - a, m, suite, sw, r[4], a, b))

G += ["", "## 排序：最大的 gap（事实，自动生成）", "",
      "**(1) 所有主模型（原生 DR、鲁棒 RL、情境 RL、DR+故障、GRAM、GRAM+故障 s1、GRAM+故障族 s1）都低于 0.5 的条件**，"
      "按最好那个模型的部署值从低到高；每个序列只列最轻的这种剂量。种子数 = 这个模型族里已有该结果的种子数。只统计 ≥5 个主模型已测的剂量。", "",
      "| # | 轴 | 序列 | 剂量 | 已测主模型数 | 最好的模型 | 最好值 | 最差的模型 | 最差值 |", "|---|---|---|---|---|---|---|---|---|"]
U = []
for suite, sw, rr in SW:
    for r in rr:
        v = {m: pv(m, suite, r[0]) for m in MAINM}
        v = {m: x for m, x in v.items() if not np.isnan(x)}
        if len(v) >= 5 and max(v.values()) < 0.5:
            b = max(v, key=v.get); w_ = min(v, key=v.get)
            U.append((v[b], suite, sw, r[4], len(v), b, w_, v[w_], r[0])); break
for i, (bv, suite, sw, d, n, b, w_, wv, tag) in enumerate(sorted(U)[:20], 1):
    G.append(f"| {i} | {suite} | {sw} | {d} | {n} | {lab[b]} | {seeds(b, suite, tag)} | {lab[w_]} | {wv:.2f} |")
G += ["", "**(2) 主模型之间差别最大的条件**（部署值，最好 − 最差，每个序列取差最大的剂量，前 20）：", "",
      "| # | 轴 | 序列 | 剂量 | 最好的模型 | 最好值 | 最差的模型 | 最差值 | 差 |", "|---|---|---|---|---|---|---|---|---|"]
DIF = []
for suite, sw, rr in SW:
    best = None
    for r in rr:
        v = {m: pv(m, suite, r[0]) for m in MAINM}
        v = {m: x for m, x in v.items() if not np.isnan(x)}
        if len(v) >= 5:
            b = max(v, key=v.get); w_ = min(v, key=v.get)
            c = (v[b] - v[w_], suite, sw, r[4], b, w_, v[w_], r[0])
            if best is None or c[0] > best[0]:
                best = c
    if best:
        DIF.append(best)
for i, (dv, suite, sw, d, b, w_, wv, tag) in enumerate(sorted(DIF, reverse=True)[:20], 1):
    G.append(f"| {i} | {suite} | {sw} | {d} | {lab[b]} | {seeds(b, suite, tag)} | {lab[w_]} | {seeds(w_, suite, tag)} | {dv:+.2f} |")
G += ["", "**(3) 教师 − 部署最大的条件**（GRAM 类模型，全部剂量，前 20；正值 = 部署时的估计比真实信息差）：", "",
      "| # | 模型 | 轴 | 序列 | 剂量 | 部署 | 教师 | 差 |", "|---|---|---|---|---|---|---|---|"]
for i, (dv, m, suite, sw, d, a, b) in enumerate(sorted(CEIL, reverse=True)[:20], 1):
    G.append(f"| {i} | {lab[m]} | {suite} | {sw} | {d} | {a:.2f} | {b:.2f} | {dv:+.2f} |")
G += ["", "**(4) 教师比部署更差的条件**（差 ≤ −0.10，前 10）：", "",
      "| # | 模型 | 轴 | 序列 | 剂量 | 部署 | 教师 | 差 |", "|---|---|---|---|---|---|---|---|"]
for i, (dv, m, suite, sw, d, a, b) in enumerate([c for c in sorted(CEIL) if c[0] <= -0.10][:10], 1):
    G.append(f"| {i} | {lab[m]} | {suite} | {sw} | {d} | {a:.2f} | {b:.2f} | {dv:+.2f} |")
G += ["", "**(5) 需要复查的结果（自动筛）**：同一序列里更重的剂量比前一个更轻的剂量高 0.15 以上（不单调）：", "",
      "| 模型 | 模式 | 轴 | 序列 | 较轻剂量 → 值 | 较重剂量 → 值 |", "|---|---|---|---|---|---|"]
for suite, sw, rr in SW:
    for m in present:
        for md in ("gram", "full"):
            vv = [(r[4], pv(m, suite, r[0], md)) for r in rr]
            vv = [x for x in vv if not np.isnan(x[1])]
            for (d1, a), (d2, b) in zip(vv, vv[1:]):
                if b - a > 0.15:
                    G.append(f"| {lab[m]} | {md} | {suite} | {sw} | {d1} → {a:.2f} | {d2} → {b:.2f} |")
open(OUT + "/gaps_appendix.md", "w").write("\n".join(G))
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "cm_summ_k.py"), encoding="utf-8").read())
print(f"runs found: {len(R)}; models: {present}; wrote {OUT}/tables.md, gaps.md, cm_all.csv, figs/")
