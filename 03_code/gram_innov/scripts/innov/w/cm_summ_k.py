# Main view of the capability map after the 12-06 refocus (executed at the end of cm_summ.py, shares its globals:
# R, S, ORDER1, primary, f3, lab, OUT, np, plt). Key subjects: K1 = GRAM as in the paper (no fault training, seeds 1-3),
# K2 = robot_lab's Go2-W policy (rough-terrain recipe, and the flat variant), control = our native DR policy M0 (seeds 1-3).
# Writes tables.md, gaps.md and figs/*.png; the older all-model outputs are tables_appendix.md / gaps_appendix.md / figs_appendix/.
FAMS = [("K1", "GRAM 原版", ["M1", "M1s2", "M1s3"], "#1f77b4"),
        ("K2r", "robot_lab 粗糙", ["RLr1", "RLr2"], "#e6550d"),
        ("K2f", "robot_lab 平地", ["RLf1", "RLf2"], "#31a354"),
        ("M0", "原生 DR 对照", ["M0", "M0s2", "M0s3"], "#444444")]
REAL_CTX = {"A1_dead_k", "A1_dead_struct", "A1_dead_more", "A2_weak_all", "A2_weak_one"}   # teacher context holds the disturbance
REAL_SW = {("B1_payload", "payload_kg"), ("B2_friction", "friction_all")}
SKIP_SW = ("struct", "struct_w", "cmd_combo", "cmd_reverse")


def fv(members, suite, tag, md="gram", key="primary"):
    v = []
    for mk in members:
        m = R.get((mk, suite, tag), {}).get(md)
        if m is not None:
            x = primary(suite, m) if key == "primary" else m.get(key, np.nan)
            if x is not None and not (isinstance(x, float) and np.isnan(x)):
                v.append(float(x))
    return v


def mean_or_nan(v):
    return float(np.mean(v)) if v else np.nan


def cell(v):
    if not v:
        return "—"
    return f"{np.mean(v):.2f}" + ("" if len(v) == 1 else f"（{len(v)}种子 {min(v):.2f}–{max(v):.2f}）")


fams = [f for f in FAMS if any((mk, s_, r[0]) in R for mk in f[2] for s_ in S for r in S[s_])]
ORD = ORDER1 + [s for s in S if s not in ORDER1]
SWL = []
for suite in ORD:
    seen = []
    for r in S[suite]:
        if r[3] not in seen:
            seen.append(r[3])
    for sw in seen:
        SWL.append((suite, sw, [r for r in S[suite] if r[3] == sw]))

# ---------------- tables.md ----------------
L = ["# 能力地图主表（自动生成，cm_summ.py + cm_summ_k.py）", "",
     "主角：**K1 = GRAM 论文原版**（不练故障，种子 1–3）、**K2 = robot_lab 的 Go2-W 策略**（粗糙地形配方；平地配方另列）；"
     "对照：**M0 = 我们环境里的原生 DR 策略**（种子 1–3）。其余模型（鲁棒 RL、情境 RL、练故障的模型）见 tables_appendix.md。", "",
     "格子 = 存活 / 分数 / 前进比，均为已有种子的平均；括号里是种子数和各种子范围（只给存活）。D1 为 10 秒时直立比例 / 分数 / 恢复比例。"
     "K1 教师 = 用真实特权信息的 GRAM（只在电机强度、居中加质量、全部轮摩擦这几条轴上是真实信息）。— = 未测。", ""]
for suite in ORD:
    rows = S[suite]
    if not any((mk, suite, r[0]) in R for f in fams for mk in f[2] for r in rows):
        continue
    L += [f"## {suite}", ""]
    hdr = [f[1] for f in fams] + (["K1 教师"] if any(f[0] == "K1" for f in fams) else [])
    L.append("| 序列 | 剂量 | 标签 | " + " | ".join(hdr) + " |"); L.append("|" + "---|" * (3 + len(hdr)))
    for tag, _e, _a, sw, dose in rows:
        cs = []
        for f in fams:
            p_ = fv(f[2], suite, tag); r_ = fv(f[2], suite, tag, key="ret")
            third = fv(f[2], suite, tag, key="rec" if suite == "D1_recovery" else "prog")
            cs.append("—" if not p_ else f"{cell(p_)} / {mean_or_nan(r_):.2f} / {mean_or_nan(third):.2f}")
        if any(f[0] == "K1" for f in fams):
            t_ = fv(FAMS[0][2], suite, tag, md="full")
            cs.append(cell(t_))
        L.append(f"| {sw} | {dose} | {tag} | " + " | ".join(cs) + " |")
    L.append("")
open(OUT + "/tables.md", "w").write("\n".join(L))

# ---------------- figures ----------------
for suite in ORD:
    sws = [(sw, rr) for s_, sw, rr in SWL if s_ == suite and any((mk, suite, r[0]) in R for f in fams for mk in f[2] for r in rr)]
    if not sws:
        continue
    for metric in ("primary", "ret"):
        nc = min(4, len(sws)); nr = (len(sws) + nc - 1) // nc
        fig, axs = plt.subplots(nr, nc, figsize=(max(6.0, 3.2 * nc), 2.6 * nr + 0.8), squeeze=False)
        for i, (sw, rr) in enumerate(sws):
            ax = axs[i // nc][i % nc]
            numeric = sw not in SKIP_SW
            xs = np.array([r[4] if numeric else k for k, r in enumerate(rr)], dtype=float)
            for code, name, mem, col in fams:
                for md, ls in (("gram", "-"), ("full", ":")):
                    if md == "full" and code != "K1":
                        continue
                    vals = [fv(mem, suite, r[0], md=md, key=metric) for r in rr]
                    if not any(vals):
                        continue
                    mu = np.array([np.mean(v) if v else np.nan for v in vals])
                    lo = np.array([min(v) if v else np.nan for v in vals]); hi = np.array([max(v) if v else np.nan for v in vals])
                    ns = max(len(v) for v in vals)
                    ax.plot(xs, mu, ls, marker="o", ms=3, lw=1.4 if md == "gram" else 1.0, color=col,
                            label=f"{code}{' teacher' if md == 'full' else ''} (n={ns})")
                    if md == "gram" and ns > 1:
                        ax.fill_between(xs, lo, hi, color=col, alpha=0.15, lw=0)
            if not numeric:
                ax.set_xticks(xs); ax.set_xticklabels([r[0] for r in rr], rotation=30, fontsize=6)
            if metric == "primary":
                ax.axhline(0.9, color="grey", lw=0.5, ls="--"); ax.axhline(0.5, color="grey", lw=0.5, ls="--"); ax.set_ylim(-0.03, 1.03)
            ax.set_title(sw, fontsize=8); ax.tick_params(labelsize=7)
        for k in range(len(sws), nr * nc):
            axs[k // nc][k % nc].axis("off")
        h, lb = axs[0][0].get_legend_handles_labels()
        fig.legend(h, lb, fontsize=7, loc="lower center", ncol=min(5, max(1, len(lb))), frameon=False)
        fig.suptitle(f"{suite}: {'survival (D1: upright at 10 s)' if metric == 'primary' else 'normalised return'}"
                     " - K1 GRAM original, K2 robot_lab, M0 native DR; line = seed mean, band = seed range", fontsize=8)
        fig.tight_layout(rect=(0, 0.12, 1, 0.93))
        fig.savefig(f"{OUT}/figs/{suite}_{'surv' if metric == 'primary' else 'ret'}.png", dpi=80); plt.close(fig)

# ---------------- gaps.md ----------------
fam = {f[0]: f for f in fams}


def drops(code, suite, rr, md="gram"):
    """first dose with seed-mean < 0.9 / < 0.5, the heaviest tested dose, and the per-seed first doses (< 0.9)."""
    mem = fam[code][2]
    pts = [(r, fv(mem, suite, r[0], md=md)) for r in rr]
    pts = [(r, v) for r, v in pts if v]
    if not pts:
        return None
    d9 = next((r for r, v in pts if np.mean(v) < 0.9), None); d5 = next((r for r, v in pts if np.mean(v) < 0.5), None)
    per = []
    for mk in mem:
        pv_ = [(r, fv([mk], suite, r[0], md=md)) for r in rr]
        pv_ = [(r, v[0]) for r, v in pv_ if v]
        if pv_:
            x = next((r[4] for r, v in pv_ if v < 0.9), None)
            per.append(str(x) if x is not None else f">{pv_[-1][0][4]}")
    return d9, d5, pts[-1][0], per, max(len(v) for _, v in pts)


G = ["# gap 清单（自动生成，事实）", "",
     "主角 K1（GRAM 原版）与 K2（robot_lab），对照 M0（原生 DR）。崩溃点 = 部署模式主指标（存活率；D1 为 10 秒直立比例）的**种子平均**"
     "第一次低于 0.9 / 0.5 的剂量；'>x' = 到最重剂量 x 仍未低于；括号 = 种子数和各种子自己的 <0.9 剂量。练故障等其他模型见 gaps_appendix.md。", ""]
G.append("| 轴 | 序列 | " + " | ".join(f"{f[1]} <0.9 / <0.5" for f in fams) + " |"); G.append("|" + "---|" * (2 + len(fams)))
D = {}
for suite, sw, rr in SWL:
    if len(rr) < 2 or sw in SKIP_SW:
        continue
    cs, anyv = [], False
    for f in fams:
        x = drops(f[0], suite, rr)
        D[(f[0], suite, sw)] = x
        if x is None:
            cs.append("—"); continue
        anyv = True
        d9, d5, last, per, ns = x
        cs.append(f"{d9[4] if d9 else '>' + str(last[4])} / {d5[4] if d5 else '>' + str(last[4])}（{ns}：{', '.join(per)}）")
    if anyv:
        G.append(f"| {suite} | {sw} | " + " | ".join(cs) + " |")

if "K1" in fam:
    G += ["", "## K1 在自己的崩溃点处：部署 → 教师（种子平均；只有教师信息真实的轴才算上限）", "",
          "| 轴 | 序列 | 教师信息真实？ | @<0.9：剂量 部署 → 教师（差） | @<0.5：剂量 部署 → 教师（差） | 种子数 |", "|---|---|---|---|---|---|"]
    CE = []
    for suite, sw, rr in SWL:
        x = D.get(("K1", suite, sw))
        if not x:
            continue
        real = suite in REAL_CTX or (suite, sw) in REAL_SW
        cs = []
        for r in (x[0], x[1]):
            if r is None:
                cs.append("—"); continue
            a = fv(fam["K1"][2], suite, r[0]); b = fv(fam["K1"][2], suite, r[0], md="full")
            cs.append(f"{r[4]}: {np.mean(a):.2f} → {np.mean(b):.2f}（{np.mean(b) - np.mean(a):+.2f}）" if b else f"{r[4]}: {np.mean(a):.2f} → —")
        if x[0] is None and x[1] is None:
            continue
        G.append(f"| {suite} | {sw} | {'是' if real else '否'} | {cs[0]} | {cs[1]} | {x[4]} |")
        if real:
            for r in rr:
                a = fv(fam["K1"][2], suite, r[0]); b = fv(fam["K1"][2], suite, r[0], md="full")
                if a and b:
                    CE.append((np.mean(b) - np.mean(a), suite, sw, r[4], np.mean(a), np.mean(b), len(a)))

G += ["", "## 主角与对照的差别：在 K1 第一次低于 0.9 的剂量处（没有低于则取最重剂量；部署，种子平均）", ""]
cols = [f[0] for f in fams]
G.append("| 轴 | 序列 | 剂量 | " + " | ".join(fam[c][1] for c in cols) + " | K1 − K2粗糙 | K1 − M0 | K2粗糙 − M0 |")
G.append("|" + "---|" * (6 + len(cols)))
for suite, sw, rr in SWL:
    if len(rr) < 2 or sw in SKIP_SW:
        continue
    ref = D.get(("K1", suite, sw)) or D.get(("K2r", suite, sw))
    if not ref:
        continue
    r = ref[0] or ref[2]
    v = {c: fv(fam[c][2], suite, r[0]) for c in cols}
    dd = lambda a, b: f"{np.mean(v[a]) - np.mean(v[b]):+.2f}" if v.get(a) and v.get(b) else "—"
    G.append(f"| {suite} | {sw} | {r[4]} | " + " | ".join(cell(v[c]) for c in cols) + f" | {dd('K1', 'K2r')} | {dd('K1', 'M0')} | {dd('K2r', 'M0')} |")

G += ["", "## 排序（事实，自动生成）", "",
      "**(1) K1 和 K2（粗糙或平地，取较好的那个）都低于 0.5 的最轻剂量**，按两者中较好的值从低到高（每个序列一行）：", "",
      "| # | 轴 | 序列 | 剂量 | K1（种子） | K2 粗糙 | K2 平地 | M0 |", "|---|---|---|---|---|---|---|---|"]
U = []
for suite, sw, rr in SWL:
    if sw in SKIP_SW:
        continue
    for r in rr:
        k1 = fv(fam["K1"][2], suite, r[0]) if "K1" in fam else []
        k2 = [fv(fam[c][2], suite, r[0]) for c in ("K2r", "K2f") if c in fam]
        k2 = [x for x in k2 if x]
        if k1 and k2 and np.mean(k1) < 0.5 and max(np.mean(x) for x in k2) < 0.5:
            best = max([np.mean(k1)] + [np.mean(x) for x in k2])
            U.append((best, suite, sw, r)); break
for i, (b, suite, sw, r) in enumerate(sorted(U, key=lambda z: z[0])[:25], 1):
    G.append(f"| {i} | {suite} | {sw} | {r[4]} | " + " | ".join(cell(fv(fam[c][2], suite, r[0])) if c in fam else "—"
                                                             for c in ("K1", "K2r", "K2f", "M0")) + " |")
if not U:
    G.append("| — | 还没有 K1 和 K2 都测过的条件 | | | | | | |")
G += ["", "**(2) K1 与 K2 粗糙差别最大的条件**（每个序列取 |差| 最大的剂量，前 20）：", "",
      "| # | 轴 | 序列 | 剂量 | K1 | K2 粗糙 | 差 K1 − K2 |", "|---|---|---|---|---|---|---|"]
DF = []
for suite, sw, rr in SWL:
    if sw in SKIP_SW or "K1" not in fam or "K2r" not in fam:
        continue
    best = None
    for r in rr:
        a = fv(fam["K1"][2], suite, r[0]); b = fv(fam["K2r"][2], suite, r[0])
        if a and b and (best is None or abs(np.mean(a) - np.mean(b)) > abs(best[0])):
            best = (np.mean(a) - np.mean(b), suite, sw, r, a, b)
    if best:
        DF.append(best)
for i, (d_, suite, sw, r, a, b) in enumerate(sorted(DF, key=lambda z: -abs(z[0]))[:20], 1):
    G.append(f"| {i} | {suite} | {sw} | {r[4]} | {cell(a)} | {cell(b)} | {d_:+.2f} |")
if not DF:
    G.append("| — | 还没有 K2 结果 | | | | | |")
if "K1" in fam:
    G += ["", "**(3) K1 教师 − 部署最大的条件**（只算教师信息真实的轴，全部剂量，前 15）：", "",
          "| # | 轴 | 序列 | 剂量 | 部署 | 教师 | 差 | 种子数 |", "|---|---|---|---|---|---|---|---|"]
    for i, (d_, suite, sw, dose, a, b, n_) in enumerate(sorted(CE, key=lambda z: -z[0])[:15], 1):
        G.append(f"| {i} | {suite} | {sw} | {dose} | {a:.2f} | {b:.2f} | {d_:+.2f} | {n_} |")
G += ["", "**(4) 需要复查（自动筛）**：同一序列里更重的剂量比前一个高 0.15 以上（单个种子），或同一剂量各种子相差 0.3 以上：", "",
      "| 模型 | 轴 | 序列 | 现象 |", "|---|---|---|---|"]
for suite, sw, rr in SWL:
    if sw in SKIP_SW:
        continue
    for f in fams:
        for mk in f[2]:
            vv = [(r[4], fv([mk], suite, r[0])) for r in rr]
            vv = [(d, v[0]) for d, v in vv if v]
            for (d1, a), (d2, b) in zip(vv, vv[1:]):
                if b - a > 0.15:
                    G.append(f"| {lab[mk]} | {suite} | {sw} | 剂量 {d1} → {a:.2f}，更重的 {d2} → {b:.2f} |")
        for r in rr:
            v = fv(f[2], suite, r[0])
            if len(v) > 1 and max(v) - min(v) > 0.3:
                G.append(f"| {f[1]} | {suite} | {sw} | 剂量 {r[4]} 各种子 {', '.join(f'{x:.2f}' for x in v)} |")
open(OUT + "/gaps.md", "w").write("\n".join(G))
