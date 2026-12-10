"""12-10 S7.36 reader. Usage: m736_read.py <m736_phs100.pt> [<m736_pphp.pt>] > tables.md
Pooled = the 3 measurement sets combined from (n, mean, std) per set; |A| share = mean over sets (sets have equal size)."""
import sys

import torch

CLS = ["none", "k1", "k2", "k3", "k4", "wholeleg"]
NM = {"none": "不坏", "k1": "坏 1", "k2": "坏 2", "k3": "坏 3", "k4": "坏 4", "wholeleg": "整腿"}
SPEC = ["spec_bFL", "spec_aFL", "spec_f", "spec_g", "spec_e", "spec_m"]


def pool(parts):
    """parts: list of (n, mean, std) -> pooled (n, mean, std)."""
    n = sum(p[0] for p in parts)
    if n == 0:
        return 0, float("nan"), float("nan")
    m = sum(p[0] * p[1] for p in parts) / n
    q = sum(p[0] * (p[2] ** 2 + p[1] ** 2) for p in parts) / n
    return n, m, max(q - m * m, 0.0) ** 0.5


def batch_tab(r, title):
    S = r["sets"]; out = [f"#### {title}", ""]
    out.append("| 类 | 样本占比 | GAE 回报 均值 ± 标准差 | 原始优势 均值 ± 标准差 | 归一化优势 均值 ± 标准差 | 归一化后 \\|A\\| 总和占比（3 组平均） | 回合回报 均值 ± 标准差（回合数） | 回合长度（步） | 解释方差 | 均方误差 |")
    out.append("|---|---|---|---|---|---|---|---|---|---|")
    rows = {}
    for g in ["all"] + CLS + SPEC:
        b = [s["batch"][g] for s in S]
        if b[0].get("n", 0) == 0:
            continue
        nR, mR, sR = pool([(x["n"], x["R_mean"], x["R_std"]) for x in b])
        _, mAr, sAr = pool([(x["n"], x["Araw_mean"], x["Araw_std"]) for x in b])
        _, mA, sA = pool([(x["n"], x["A_mean"], x["A_std"]) for x in b])
        nall = sum(s["batch"]["all"]["n"] for s in S)
        sh = sum(x["absA_share"] for x in b) / len(b)
        mse = sum(x["n"] * x["mse"] for x in b) / nR
        ev = 1 - sAr ** 2 / sR ** 2
        e = [s["episodes"][g] for s in S]
        ne, me, se = pool([(x["n"], x["ret_mean"], x["ret_std"]) for x in e if x["n"]])
        le = sum(x["n"] * x["len_mean"] for x in e if x["n"]) / max(ne, 1)
        rows[g] = dict(n=nR, share=nR / nall, R=(mR, sR), Ar=(mAr, sAr), A=(mA, sA), absA=sh, ep=(ne, me, se), len=le, ev=ev, mse=mse)
        nm = "全部" if g == "all" else NM.get(g, g)
        out.append(f"| {nm} | {nR / nall:.4f} ({nR}) | {mR:.3f} ± {sR:.3f} | {mAr:+.4f} ± {sAr:.4f} | {mA:+.3f} ± {sA:.3f} | {sh:.3f} | "
                   f"{me:.2f} ± {se:.2f} ({ne}) | {le:.0f} | {ev:.3f} | {mse:.4f} |")
    out.append("")
    out.append("- 每组解释方差（类内）：" + "; ".join(f"{NM[g]} " + "/".join(f"{s['batch'][g]['ev']:.3f}" for s in S) for g in CLS))
    out.append("- 每组归一化后 |A| 占比：" + "; ".join(f"{NM[g]} " + "/".join(f"{s['batch'][g]['absA_share']:.3f}" for s in S) for g in CLS))
    sp = [f"{g[5:]} {rows[g]['n'] if g in rows else 0}" for g in SPEC]
    out.append("- 六个专家坏法的样本数（3 组合计）：" + ", ".join(sp) + "（门槛 200000）")
    rr = [rows[g] for g in CLS]
    stds = [x["R"][1] for x in rr]; means = [abs(x["R"][0]) for x in rr]
    out.append(f"- 回报尺度：GAE 回报标准差 最大 / 最小 = {max(stds):.3f} / {min(stds):.3f} = {max(stds) / min(stds):.2f} 倍；"
               f"|均值| 最大 / 最小 = {max(means):.3f} / {min(means):.3f} = {max(means) / max(min(means), 1e-9):.2f} 倍；"
               f"回合回报标准差 最大 / 最小 = {max(x['ep'][2] for x in rr):.2f} / {min(x['ep'][2] for x in rr):.2f}")
    return out, rows


def grad_tab(r):
    S = r["sets"]; out = []
    if "grad" not in S[0]:
        return out
    for part, nm in (("actor", "actor（PPO 截断策略损失）"), ("critic", "critic（PPO 价值损失）")):
        out += ["", f"**梯度范数（每样本平均），{nm}；格内 = 第 1 / 2 / 3 组**", ""]
        out.append("| " + " | ".join(["全部"] + [NM[g] for g in CLS]) + " | 最大 / 最小 |")
        out.append("|---|" + "---|" * (len(CLS) + 1))
        cells, ratios = [], []
        for g in ["all"] + CLS:
            cells.append("/".join(f"{s['grad'][part + '_norm'][g]:.3f}" for s in S))
        for s in S:
            v = [s["grad"][part + "_norm"][g] for g in CLS]
            ratios.append(max(v) / min(v))
        out.append("| " + " | ".join(cells) + " | " + "/".join(f"{x:.2f}" for x in ratios) + " |")
        out += ["", f"**类间余弦，{nm}；格内 = 第 1 / 2 / 3 组**", ""]
        out.append("| | " + " | ".join(NM[g] for g in CLS) + " |")
        out.append("|---|" + "---|" * len(CLS))
        neg, mixed = [], []
        for i, g1 in enumerate(CLS):
            row = []
            for j, g2 in enumerate(CLS):
                v = [s["grad"][part + "_cos"][g1 + "|" + g2] for s in S]
                row.append("/".join(f"{x:+.2f}" for x in v))
                if j > i:
                    if all(x < 0 for x in v):
                        neg.append(f"{NM[g1]}–{NM[g2]} ({'/'.join(f'{x:+.2f}' for x in v)})")
                    elif any(x < 0 for x in v):
                        mixed.append(f"{NM[g1]}–{NM[g2]} ({'/'.join(f'{x:+.2f}' for x in v)})")
            out.append(f"| {NM[g1]} | " + " | ".join(row) + " |")
        out.append(f"- 三组都 < 0 的类对：{'; '.join(neg) if neg else '无'}")
        out.append(f"- 三组符号不一致的类对：{'; '.join(mixed) if mixed else '无'}")
        out.append("- 各类与“全部”的余弦：" + "; ".join(f"{NM[g]} " + "/".join(f"{s['grad'][part + '_cos'][g + '|all']:+.2f}" for s in S) for g in CLS))
    out.append("")
    out.append(f"- actor 梯度碰到的参数：{', '.join(S[0]['grad']['actor_params'])}")
    out.append(f"- critic 梯度碰到的参数：{', '.join(S[0]['grad']['critic_params'])}")
    mr = "/".join(f"{s['max_abs_ratio_minus_1']:.1e}" for s in S)
    out.append(f"- 每组 max |ratio − 1|：{mr}")
    return out


L = []
for i, p in enumerate(sys.argv[1:]):
    r = torch.load(p, weights_only=False)
    t, _ = batch_tab(r, p.split("/")[-1])
    L += t + grad_tab(r) + [""]
print("\n".join(L))
