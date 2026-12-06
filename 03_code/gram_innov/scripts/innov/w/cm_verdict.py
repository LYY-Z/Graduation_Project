"""Pre-registered multi-seed checks of candidate_gaps.CN.md (12-07). Usage: python cm_verdict.py <results/cmap> <out_dir>
Writes <out_dir>/verdict.md (plain Chinese). Run by cm_daemon.sh after every summary, so it updates itself as results land.

E1.1 (card 1, GRAM gate), rule fixed on 12-06 before seed 2/3 existed:
  a seed is POSITIVE if zero >= gram + 0.05 (survival) in >= 3 non-terrain families; the card is SUPPORTED if >= 2 of the
  3 K1 seeds are positive, REFUTED if >= 2 seeds are negative, otherwise PENDING.
  family = one dose series (suite + sweep) of the tier-1/2 axes; excluded: B3 terrain, D1 recovery (outside training),
  E_command, G* (new axes). A condition counts only if it is 'informative' (not all three modes >= 0.99 or all <= 0.01).
E3.1 (card 3, compound interaction): for every F_combo condition, interaction = observed survival - product of the two
  single-factor survivals (same model, same seed, same mode = deployed); reported per seed and as seed mean. 'Stable'
  = same sign and |mean| >= 0.05 on every available seed.
Also: card 2 (lateral vs fore-aft force/impulse) and card 7 (yaw command, low friction) key numbers per seed, K1 vs M0.
"""
import glob
import json
import os
import sys

import numpy as np

RD, OUT = sys.argv[1], sys.argv[2]
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cm_gen import axes  # noqa: E402

S, tier = axes()
K1 = ["M1", "M1s2", "M1s3"]; M0 = ["M0", "M0s2", "M0s3"]
EXCL = {"B3_terrain", "D1_recovery", "E_command"}


def load(m, suite, tag):
    f = f"{RD}/{m}/{suite}/{tag}.json"
    if not os.path.isfile(f):
        return None
    try:
        return json.load(open(f))["modes"]
    except Exception:
        return None


def sv(md, mode="gram"):
    return None if md is None or mode not in md else md[mode]["survival_rate"]


L = ["# 候选 gap 的多种子判定（自动生成，cm_verdict.py；规则是 12-06 事先定的，见 candidate_gaps.CN.md 第 4 步）", ""]
# ---------------- E1.1 ----------------
L += ["## E1.1 卡片 1（GRAM 门控）：zero ≥ gram + 0.05 是否在 ≥ 3 类非地形扰动上、≥ 2 个种子里都出现", "",
      "| 种子 | 已测的有信息量条件 | zero ≥ gram+0.05 的条件 / 类 | gram ≥ zero+0.05 的条件 / 类 | 平均存活 gram / zero / 教师 | 本种子判定 |",
      "|---|---|---|---|---|---|"]
pos = neg = 0
detail = {}
for m in K1:
    zg, gz, n_inf, mg, mz, mf = [], [], 0, [], [], []
    for suite, rows in S.items():
        if tier.get(suite) not in (1, 2) or suite in EXCL:
            continue
        for tag, _e, _a, sw, dose in rows:
            md = load(m, suite, tag)
            g, z, f = sv(md), sv(md, "zero"), sv(md, "full")
            if g is None or z is None:
                continue
            vals = [x for x in (g, z, f) if x is not None]
            if min(vals) >= 0.99 or max(vals) <= 0.01:
                continue
            n_inf += 1; mg.append(g); mz.append(z)
            if f is not None:
                mf.append(f)
            if z >= g + 0.05:
                zg.append((suite, sw, dose, g, z))
            if g >= z + 0.05:
                gz.append((suite, sw, dose, g, z))
    if n_inf == 0:
        L.append(f"| {m} | 0（还没有结果） | — | — | — | 待测 |"); continue
    fz = sorted({(a, b) for a, b, *_ in zg}); fg = sorted({(a, b) for a, b, *_ in gz})
    # judge only when the seed is (nearly) complete: >= 90 % of seed 1's informative count
    complete = n_inf >= 90
    ok = len(fz) >= 3
    verdict = ("阳性" if ok else "阴性") if complete else (f"未测完（{'已' if ok else '暂未'}达到 3 类）")
    if complete:
        pos += ok; neg += (not ok)
    detail[m] = (zg, gz)
    L.append(f"| {m} | {n_inf} | {len(zg)} / {len(fz)} | {len(gz)} / {len(fg)} | {np.mean(mg):.3f} / {np.mean(mz):.3f} / "
             f"{(np.mean(mf) if mf else float('nan')):.3f} | {verdict} |")
v = "**成立**（≥ 2 个种子阳性）" if pos >= 2 else "**不成立**（≥ 2 个种子阴性）" if neg >= 2 else f"**待定**（阳性 {pos}、阴性 {neg}，其余种子未测完）"
L += ["", f"判定：{v}。", ""]
for m, (zg, gz) in detail.items():
    L.append(f"- {m}：zero 更好的类 = " + "；".join(sorted({f'{a}/{b}' for a, b, *_ in zg})) + "。gram 更好的类 = "
             + ("；".join(sorted({f'{a}/{b}' for a, b, *_ in gz})) or "无") + "。")
# key conditions across seeds
KEYC = [("C2_force", "fy060", "侧向恒力 60 N"), ("C1_push", "lat30", "侧向冲击 3 m/s"), ("A1_dead_struct", "wheels_k4", "坏 4 个轮"),
        ("A4_control", "gbias_roll20", "重力横滚偏差 20°"), ("A4_control", "delay3", "延迟 3 步"), ("A2_weak_all", "all050", "全体强度 0.5")]
L += ["", "关键条件逐种子（gram / zero / 教师 存活）：", "", "| 条件 | " + " | ".join(K1) + " |", "|---|" + "---|" * len(K1)]
for suite, tag, nm in KEYC:
    cells = []
    for m in K1:
        md = load(m, suite, tag)
        cells.append("—" if md is None else " / ".join(f"{sv(md, x):.2f}" if sv(md, x) is not None else "—" for x in ("gram", "zero", "full")))
    L.append(f"| {nm}（{suite}/{tag}） | " + " | ".join(cells) + " |")

# ---- seed-level statistics (method_notes_gap_finding.CN.md §4 items 2-5; added 12-06 22:10, before any seed-2/3 result existed)
TQ = {2: 12.71, 3: 4.30}
L += ["", "### 种子间稳定性（重复单位 = 训练种子；按 04_research/method_notes_gap_finding.CN.md 第 4 节第 2–5 条，12-06 22:10 在种子 2/3 出结果前加入）", "",
      "探索清单 = 种子 1 上 |zero − 部署| ≥ 0.05 的条件。每格：各种子的差（zero − 部署）；同号数；均值；种子间标准差 σ；t 区间（2 个种子 ×12.71，3 个种子 ×4.30）；"
      "'通过' = 全部种子同号且 |均值| ≥ max(0.05, 2σ)。只有 1 个种子时不判。", "",
      "| 条件 | 各种子的差 | 同号 | 均值 | σ | 95 % t 区间 | 通过 |", "|---|---|---|---|---|---|---|"]
expl = []
for suite, rows in S.items():
    if tier.get(suite) not in (1, 2) or suite in EXCL:
        continue
    for tag, _e, _a, sw, dose in rows:
        md = load("M1", suite, tag)
        g, z = sv(md), sv(md, "zero")
        if g is not None and z is not None and abs(z - g) >= 0.05:
            expl.append((suite, tag))
npass = nchk = 0
for suite, tag in expl:
    ds = []
    for m in K1:
        md = load(m, suite, tag)
        if sv(md) is not None and sv(md, "zero") is not None:
            ds.append(sv(md, "zero") - sv(md))
    if len(ds) < 2:
        L.append(f"| {suite}/{tag} | {', '.join(f'{x:+.2f}' for x in ds)} | — | — | — | — | 待种子 2/3 |"); continue
    a = np.array(ds); mu = a.mean(); sd = a.std(ddof=1); hw = TQ[len(a)] * sd / np.sqrt(len(a))
    same = max((a > 0).sum(), (a < 0).sum())
    ok = (same == len(a)) and abs(mu) >= max(0.05, 2 * sd)
    nchk += 1; npass += ok
    L.append(f"| {suite}/{tag} | {', '.join(f'{x:+.2f}' for x in a)} | {same}/{len(a)} | {mu:+.3f} | {sd:.3f} | [{mu - hw:+.2f}, {mu + hw:+.2f}] | {'是' if ok else '否'} |")
L += ["", f"探索清单 {len(expl)} 条，已有 ≥ 2 个种子的 {nchk} 条，通过 {npass} 条。", ""]
# cross-fitted gate bound: choose the mode per condition on one seed, score it on another seed
cond = [(s_, r[0]) for s_, rows in S.items() if tier.get(s_) in (1, 2) and s_ not in EXCL for r in rows]
avail = [m for m in K1 if any(load(m, s_, t_) is not None for s_, t_ in cond[:50])]
if len(avail) >= 2:
    out_ = []
    for sc in avail:
        for ch in avail:
            if ch == sc:
                continue
            tot = {"cross": [], "gram": [], "zero": []}
            for s_, t_ in cond:
                a_, b_ = load(ch, s_, t_), load(sc, s_, t_)
                if None in (sv(a_), sv(a_, "zero"), sv(b_), sv(b_, "zero")):
                    continue
                pick = "zero" if sv(a_, "zero") > sv(a_) else "gram"
                tot["cross"].append(sv(b_, pick)); tot["gram"].append(sv(b_)); tot["zero"].append(sv(b_, "zero"))
            if tot["cross"]:
                out_.append(f"| 用 {ch} 选、在 {sc} 上打分 | {len(tot['cross'])} | {np.mean(tot['cross']):.3f} | {np.mean(tot['gram']):.3f} | {np.mean(tot['zero']):.3f} |")
    L += ["**交叉拟合的'逐条件选模式'上限**（替代种子 1 内部的 0.656；比'永远 zero'高才说明门控有空间）：", "",
          "| 选法 | 条件数 | 交叉选 | 永远部署 | 永远 zero |", "|---|---|---|---|---|"] + out_ + [""]

# ---------------- E3.1 ----------------
L += ["", "## E3.1 卡片 3（组合交互）：实测 − 两个单因素存活之积（部署模式）", ""]
single = {}
for tag, _e, _a, sw, dose in S["B2_friction"]:
    if sw == "friction_all":
        single[("f", dose)] = ("B2_friction", tag)
for tag, _e, _a, sw, dose in S["B1_payload"]:
    if sw == "payload_kg":
        single[("m", dose)] = ("B1_payload", tag)
for tag, _e, _a, sw, dose in S["C1_push"]:
    single[(sw, dose)] = ("C1_push", tag)
kmap = {k: ("A1_dead_k", f"k{k:02d}") for k in (1, 2, 3)}


def parts(tag):
    if "push" in tag:
        v = int(tag[-2:]) / 10
        return kmap[1], single[("push_lat_mps" if "lat" in tag else "push_fore_mps", v)]
    if "_f" in tag:
        k = int(tag[1]); f = int(tag.split("_f")[1]) / 100
        return kmap[k], single[("f", f)]
    if "_m" in tag:
        return kmap[1], single[("m", int(tag.split("_m")[1]))]
    v = int(tag[-2:]) / 10
    return kmap[1], single[("push_lat_mps" if "lat" in tag else "push_fore_mps", v)]


models = K1 + M0
L += ["| 组合 | " + " | ".join(models) + " | K1 平均 | M0 平均 | 稳定？ |", "|---|" + "---|" * (len(models) + 3)]
for tag, *_ in S["F_combo"]:
    a, b = parts(tag)
    cells, k1v, m0v = [], [], []
    for m in models:
        o = sv(load(m, "F_combo", tag)); pa = sv(load(m, *a)); pb = sv(load(m, *b))
        if None in (o, pa, pb):
            cells.append("—"); continue
        d = o - pa * pb
        cells.append(f"{o:.2f} vs {pa * pb:.2f} ({d:+.2f})")
        (k1v if m in K1 else m0v).append(d)
    stab = "—"
    if len(k1v) >= 2:
        stab = "是" if (all(x <= -0.05 for x in k1v) or all(x >= 0.05 for x in k1v)) else "否"
    L.append(f"| {tag} | " + " | ".join(cells) + f" | {np.mean(k1v) if k1v else float('nan'):+.2f} | "
             f"{np.mean(m0v) if m0v else float('nan'):+.2f} | {stab}（K1 {len(k1v)} 种子） |")
L += ["", "格子 = 实测存活 vs 相乘预测（差）。差为负 = 组合比'相互独立'更糟（超加性）。", ""]

# ---------------- card 2 / card 7 key numbers ----------------
L += ["## 卡片 2（纵横不对称）与卡片 7（偏航 / 低摩擦）的关键数字，逐种子（部署存活；括号 = 跟踪分数）", ""]
C27 = [("C2_force", "fx080", "向前恒力 80 N"), ("C2_force", "fy060", "侧向恒力 60 N"), ("C1_push", "fore40", "向前冲击 4 m/s"),
       ("C1_push", "lat40", "侧向冲击 4 m/s"), ("E_command", "wz10", "偏航指令 1 rad/s"), ("E_command", "wz20", "偏航指令 2 rad/s"),
       ("B2_friction", "f010", "全部轮摩擦 0.1")]
L += ["| 条件 | " + " | ".join(models) + " |", "|---|" + "---|" * len(models)]
for suite, tag, nm in C27:
    cells = []
    for m in models:
        md = load(m, suite, tag)
        cells.append("—" if md is None else f"{md['gram']['survival_rate']:.2f} ({md['gram']['norm_return_mean']:.2f})")
    L.append(f"| {nm} | " + " | ".join(cells) + " |")
os.makedirs(OUT, exist_ok=True)
open(f"{OUT}/verdict.md", "w").write("\n".join(L) + "\n")
print("wrote", f"{OUT}/verdict.md")
