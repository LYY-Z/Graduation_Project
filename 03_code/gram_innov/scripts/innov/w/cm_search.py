"""Random-scenario search (G6) analysis, 12-07. Usage: python cm_search.py <results/cmap> <out_dir>
Every env of a G6 job had its own scenario (command incl. outside the training range, constant force of random direction /
size / onset, push of random direction / size / time, 0-2 dead motors at 5 s, base mass -1..12 kg, friction x0.05..1.5).
Here: pool all G6 jobs of a model, then (1) failure rate per single factor (binned), (2) 'failure clusters' = the
conjunctions of <= 2 factor bins with the highest failure rate (support >= 1.5 % of scenarios), ranked, with the share of
all failures they cover, (3) the weakest failing magnitude per disturbance type among scenarios with nothing else,
(4) paired gram vs zero (same scenario in both modes): where does only one of them fall. Writes <out_dir>/search.md and
search_<model>.npz-free csv (search_scenarios_<model>.csv) for the video picker."""
import glob
import json
import os
import sys

import numpy as np

RD, OUT = sys.argv[1], sys.argv[2]
MODELS = ["M1", "M1s2", "M1s3", "M0", "M0s2", "M0s3", "RLf1", "RLf2", "RLr1", "RLr2"]
LAB = {"M1": "K1 s1", "M1s2": "K1 s2", "M1s3": "K1 s3", "M0": "M0 s1", "M0s2": "M0 s2", "M0s3": "M0 s3",
       "RLf1": "K2 平地 s1", "RLf2": "K2 平地 s2", "RLr1": "K2 粗糙 s1", "RLr2": "K2 粗糙 s2"}


def load(m):
    fs = sorted(glob.glob(f"{RD}/{m}/G6_random_search/rs*.npz"))
    if not fs:
        return None
    parts = []
    for f in fs:
        z = np.load(f)
        if "rs_cmd" not in z:
            continue
        d = {}
        c = z["rs_cmd"]; F = z["rs_force"]; Pv = z["rs_push"]
        d["vx"], d["vy"], d["wz"] = c[:, 0], c[:, 1], c[:, 2]
        d["speed"] = np.hypot(c[:, 0], c[:, 1]); d["abs_wz"] = np.abs(c[:, 2])
        d["force"] = np.linalg.norm(F, axis=1); d["force_lat"] = np.abs(F[:, 1]); d["force_fore"] = np.abs(F[:, 0])
        d["force_on_s"] = z["rs_force_on"] * 0.02
        d["push"] = np.linalg.norm(Pv, axis=1); d["push_lat"] = np.abs(Pv[:, 1]); d["push_fore"] = np.abs(Pv[:, 0])
        fm = z["fmask"] if "fmask" in z else np.zeros((len(c), 16), bool)
        d["n_dead"] = fm.sum(1); d["dead_wheels"] = fm[:, 12:].sum(1); d["dead_joints"] = fm[:, :12].sum(1)
        if "rs_mass_add" in z:
            d["mass_add"] = z["rs_mass_add"]; d["fric_mult"] = z["rs_mu_static"] / 0.8   # wheel static mu / 0.8 = multiplier
        for md in ("gram", "zero", "full"):
            if md + "_surv" in z:
                d["surv_" + md] = z[md + "_surv"]; d["ret_" + md] = z[md + "_ret"]
        d["job"] = np.full(len(c), os.path.basename(f))
        parts.append(d)
    if not parts:
        return None
    keys = set.intersection(*[set(p) for p in parts])
    return {k: np.concatenate([p[k] for p in parts]) for k in keys}


BINS = {"speed": [0, 0.5, 1.0, 1.5, 2.2], "abs_wz": [0, 0.5, 1.0, 1.5], "force": [0, 1e-6, 20, 40, 60, 80.1],
        "force_lat": [0, 1e-6, 20, 40, 80.1], "force_fore": [0, 1e-6, 20, 40, 80.1], "push": [0, 1e-6, 1, 2, 3.01],
        "push_lat": [0, 1e-6, 1, 2, 3.01], "n_dead": [0, 1, 2, 3], "dead_wheels": [0, 1, 2, 3], "dead_joints": [0, 1, 2, 3],
        "mass_add": [-1.01, 3, 6, 9, 12.01], "fric_mult": [0, 0.2, 0.5, 1.0, 1.51]}


def bins_of(d):
    out = {}
    for f, b in BINS.items():
        if f not in d:
            continue
        x = d[f]; idx = np.clip(np.digitize(x, b) - 1, 0, len(b) - 2)
        for i in range(len(b) - 1):
            lo, hi = b[i], b[i + 1]
            nm = f"{f}=0" if (lo == 0 and hi == 1e-6) else f"{f}∈[{lo:g},{hi:g})"
            out[nm] = idx == i
    return out


L = ["# 随机场景搜索（G6）的失败聚类（自动生成，cm_search.py）", "",
     "每只机器狗一个随机场景：指令 vx ±1.5、vy ±1.0、wz ±1.5（15 % 为零指令，含训练范围外）；40 % 有恒定外力（方向随机、0–80 N、0–10 s 开始）；"
     "40 % 有一次冲击（方向随机、0–3 m/s、2–18 s）；第 5 秒坏 0 / 1 / 2 个电机（60 / 25 / 15 %）；加质量 −1~12 kg；摩擦 ×0.05~1.5。"
     "同一编号的场景在 gram / zero / 教师三种模式下完全相同（配对比较）。'失败' = 20 秒内机身碰地。", ""]
rows_csv = []
for m in MODELS:
    d = load(m)
    if d is None or "surv_gram" not in d:
        continue
    N = len(d["vx"]); fail = d["surv_gram"] < 0.5
    L += [f"## {LAB.get(m, m)}（{N} 个场景，{len(set(d['job']))} 个任务）", "",
          f"总失败率（部署）：**{fail.mean():.3f}**" + (f"；zero {np.mean(d['surv_zero'] < 0.5):.3f}" if "surv_zero" in d else "")
          + (f"；教师 {np.mean(d['surv_full'] < 0.5):.3f}" if "surv_full" in d else "") + "。", ""]
    B = bins_of(d)
    # (1) marginals
    L += ["**单因素失败率**（只列失败率 ≥ 总体 1.5 倍、且样本 ≥ 50 的分箱）：", "", "| 因素分箱 | 场景数 | 失败率 |", "|---|---|---|"]
    marg = sorted(((fail[msk].mean(), nm, msk.sum()) for nm, msk in B.items() if msk.sum() >= 50), reverse=True)
    for fr, nm, c in marg:
        if fr >= 1.5 * fail.mean():
            L.append(f"| {nm} | {c} | {fr:.2f} |")
    # (2) clusters: pairs of bins
    names = list(B)
    cand = []
    for i, a in enumerate(names):
        for b in names[i + 1:]:
            if a.split("∈")[0].split("=")[0] == b.split("∈")[0].split("=")[0]:
                continue
            msk = B[a] & B[b]
            if msk.sum() < max(30, 0.015 * N):
                continue
            cand.append((fail[msk].mean(), a, b, msk))
    cand.sort(key=lambda z: -z[0])
    L += ["", "**失败聚类**（两个因素同时成立时失败率最高的组合，样本 ≥ 1.5 % 且 ≥ 30；去掉被更高者包含的重复）：", "",
          "| # | 组合 | 场景数 | 失败率 | 覆盖全部失败的比例 | 部署 − zero 失败率差 |", "|---|---|---|---|---|---|"]
    shown, used = 0, []
    for fr, a, b, msk in cand:
        if any((msk & u).sum() > 0.8 * msk.sum() for u in used):
            continue
        dz = (fail[msk].mean() - (d["surv_zero"][msk] < 0.5).mean()) if "surv_zero" in d else float("nan")
        L.append(f"| {shown + 1} | {a} 且 {b} | {msk.sum()} | {fr:.2f} | {(fail & msk).sum() / max(fail.sum(), 1):.2f} | {dz:+.2f} |")
        used.append(msk); shown += 1
        if shown >= 12:
            break
    # (2b) interaction lift: pairs whose failure rate exceeds BOTH single-factor rates by the most (not just the strongest factor)
    marg_rate = {nm: fail[msk].mean() for nm, msk in B.items() if msk.sum() >= 50}
    lift = []
    for fr, a, b, msk in cand:
        if a in marg_rate and b in marg_rate:
            lift.append((fr - max(marg_rate[a], marg_rate[b]), fr, a, b, msk))
    lift.sort(key=lambda z: -z[0])
    L += ["", "**交互最强的组合**（组合失败率 − 两个单因素失败率中较大者；> 0 = 两者叠加比任一单独都更糟）：", "",
          "| # | 组合 | 场景数 | 组合失败率 | 单因素 A / B | 增量 |", "|---|---|---|---|---|---|"]
    for i, (lf, fr, a, b, msk) in enumerate(lift[:10]):
        L.append(f"| {i + 1} | {a} 且 {b} | {msk.sum()} | {fr:.2f} | {marg_rate[a]:.2f} / {marg_rate[b]:.2f} | {lf:+.2f} |")
    # (2c) without dead motors: commands x external disturbances x mass x friction only
    nd0 = d["n_dead"] == 0
    if nd0.sum() >= 500:
        f0 = fail & nd0
        L += ["", f"**没有坏电机的场景**（{nd0.sum()} 个，失败率 {fail[nd0].mean():.3f}）里失败率最高的单因素与两因素组合（样本 ≥ 40）：", "",
              "| 条件 | 场景数 | 失败率 |", "|---|---|---|"]
        rows0 = [(fail[m_ & nd0].mean(), nm, (m_ & nd0).sum()) for nm, m_ in B.items() if (m_ & nd0).sum() >= 40 and not nm.startswith(("n_dead", "dead_"))]
        for i, a in enumerate(names):
            for b in names[i + 1:]:
                if a.startswith(("n_dead", "dead_")) or b.startswith(("n_dead", "dead_")) or a.split("∈")[0].split("=")[0] == b.split("∈")[0].split("=")[0]:
                    continue
                m_ = B[a] & B[b] & nd0
                if m_.sum() >= 40:
                    rows0.append((fail[m_].mean(), f"{a} 且 {b}", m_.sum()))
        for fr, nm, c in sorted(rows0, reverse=True)[:12]:
            L.append(f"| {nm} | {c} | {fr:.2f} |")
    # (3) weakest failing magnitude, single disturbance only
    L += ["", "**单一扰动下最弱的失败**（场景里只有这一种扰动、指令 |v| ≤ 1 且 |wz| ≤ 1、加质量 ≤ 3 kg、摩擦 ≥ 0.5）：", ""]
    base = (d["speed"] <= 1) & (d["abs_wz"] <= 1) & (d.get("mass_add", np.zeros(N)) <= 3) & (d.get("fric_mult", np.ones(N)) >= 0.5)
    only = {"恒定外力 N": (d["force"] > 0) & (d["push"] == 0) & (d["n_dead"] == 0), "冲击 m/s": (d["push"] > 0) & (d["force"] == 0) & (d["n_dead"] == 0)}
    for nm, msk in only.items():
        msk = msk & base
        key = "force" if "外力" in nm else "push"
        f_ = msk & fail
        if msk.sum() == 0:
            continue
        q = np.sort(d[key][f_])
        L.append(f"- {nm}：{msk.sum()} 个场景中失败 {f_.sum()} 个；失败里最小的 5 个幅值 {', '.join(f'{x:.1f}' for x in q[:5]) or '—'}；"
                 f"按幅值分箱的失败率 " + ", ".join(f"[{lo:g},{hi:g}) {fail[msk & (d[key] >= lo) & (d[key] < hi)].mean():.2f}"
                                          for lo, hi in ((0, 20), (20, 40), (40, 60), (60, 81)) if key == "force")
                 + ", ".join(f"[{lo:g},{hi:g}) {fail[msk & (d[key] >= lo) & (d[key] < hi)].mean():.2f}" for lo, hi in ((0, 1), (1, 2), (2, 3.01)) if key == "push"))
    # (4) paired gram vs zero
    if "surv_zero" in d:
        g_only = (d["surv_gram"] < 0.5) & (d["surv_zero"] >= 0.5); z_only = (d["surv_zero"] < 0.5) & (d["surv_gram"] >= 0.5)
        L += ["", f"**配对比较（同一场景）**：只有部署（gram）摔 {g_only.sum()} 个，只有 zero 摔 {z_only.sum()} 个，两者都摔 "
              f"{((d['surv_gram'] < 0.5) & (d['surv_zero'] < 0.5)).sum()} 个。", ""]
        for nm, sel in (("只有 gram 摔", g_only), ("只有 zero 摔", z_only)):
            if sel.sum() < 20:
                continue
            top = sorted(((sel[msk].mean() / max(sel.mean(), 1e-9), k, msk.sum()) for k, msk in B.items() if msk.sum() >= 50), reverse=True)[:5]
            L.append(f"- {nm}：最集中的因素分箱（相对总体的倍数）：" + "；".join(f"{k} ×{r:.1f}（{c}）" for r, k, c in top))
    L.append("")
    # csv for video picking
    for i in range(N):
        rows_csv.append((m, d["job"][i], i % 2048, d["vx"][i], d["vy"][i], d["wz"][i], d["force"][i], d["force_lat"][i], d["force_on_s"][i],
                         d["push"][i], d["push_lat"][i], d["n_dead"][i], d.get("mass_add", np.zeros(N))[i], d.get("fric_mult", np.ones(N))[i],
                         d["surv_gram"][i], d.get("surv_zero", np.full(N, np.nan))[i]))
os.makedirs(OUT, exist_ok=True)
open(f"{OUT}/search.md", "w").write("\n".join(L) + "\n")
with open(f"{OUT}/search_scenarios.csv", "w") as f:
    f.write("model,job,env,vx,vy,wz,force,force_lat,force_on_s,push,push_lat,n_dead,mass_add,fric_mult,surv_gram,surv_zero\n")
    for r in rows_csv:
        f.write(",".join(str(x) if isinstance(x, str) else f"{float(x):.4g}" for x in r) + "\n")
print("wrote", f"{OUT}/search.md", len(rows_csv), "scenarios")
