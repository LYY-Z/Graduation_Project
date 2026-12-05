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
os.makedirs(OUT + "/figs", exist_ok=True)
DT, T = 0.02, 1000
MODELS = [("M0", "原生 DR"), ("M1", "GRAM"), ("M2s1", "GRAM+故障 s1"), ("M2s2", "GRAM+故障 s2"), ("M2s4", "GRAM+故障 s4"),
          ("M3", "DR+故障"), ("M4s1", "GRAM+故障族 s1"), ("M4s2", "GRAM+故障族 s2")]
GRAMS = {"M1", "M2s1", "M2s2", "M2s4", "M4s1", "M4s2"}
COL = {"M0": "#444444", "M1": "#1f77b4", "M2s1": "#d62728", "M2s2": "#ff7f0e", "M2s4": "#e377c2", "M3": "#2ca02c",
       "M4s1": "#9467bd", "M4s2": "#8c564b"}
S, tier = axes()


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
            for k, key in ((250, "up5"), (500, "up10"), (T - 1, "up20")):
                m[key] = float(z[f"{mode}_up{k}"].mean())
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
        fig.savefig(f"{OUT}/figs/{suite}_{'surv' if metric == 'primary' else 'ret'}.png", dpi=80); plt.close(fig)
open(OUT + "/tables.md", "w").write("\n".join(L))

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
cmpc = [("M0", "gram"), ("M1", "gram"), ("M1", "full"), ("M2s1", "gram"), ("M2s1", "zero"), ("M2s1", "full")]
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
open(OUT + "/gaps.md", "w").write("\n".join(G))
print(f"runs found: {len(R)}; models: {present}; wrote {OUT}/tables.md, gaps.md, cm_all.csv, figs/")
