"""12-13 plan item 19-B readout (rules fixed before results: master_plan_v3 item 19 "19-B" + 审稿后的修订 (B2) and the non-blocking
additions). Metric and caliber identical to the A3-d reading (p1_a3d_read.py: W cell, dep, strict cont, dev big classes none / k1..k4 at
it 1500 = model_15996; teacher combos 10).
 (1) unbounded (rho = inf, else A3-d) seeds 2, 3 (P19BS2 / P19BS3) minus the control 4-seed mean (P1C1..P1C4) on bad 2 (k2) and bad 3 (k3):
     all four <= -0.06 -> "无上限的代价可复现（3 个种子）"; all four > -0.03 -> "种子 1 的代价不可复现"（原因结论撤回重查）;
     else "其间" -> "代价方向一致、大小未复现，原因结论降为'有支持、未确认'" (all four < 0) or "其间，方向不一致，照实写".
     Listed: A3-d seed 1 (P1A3D) the same way; per seed "有上限 (G1b method arm P1G03S2 / S3) - 无上限" per big class and teacher combos.
 (2) 12-A (g12a_read.py labels per arm: usable / unreadable / not usable (gain insufficient | cost)).
 Conclusion sentence (B2): (1) reproduced and any 12-A arm usable -> "原因是模仿项相对强度过大；固定小权重（可用档：...）或相对上限都能解决";
     (1) reproduced and all three arms not usable (unreadable arms excluded) -> "在试过的 9 倍范围内固定权重做不到，需要相对上限（只对这三个值，单种子）";
     (1) reproduced, some arm unreadable and none usable -> "是否需要相对上限：未定"; (1) not reproduced -> "撤回"; (1) 其间 -> the 其间
     sentence; level: "改哪里能解决"层面的原因，机制（方向占满 / 优化器状态）未区分.
Usage (from gram_innov): g19b_read.py [--out results/p0/g19b_read.json] | g19b_read.py selftest"""
import json, sys
import numpy as np


def part1(d):
    """d: {seed: {'k2': diff, 'k3': diff}} for seeds 2, 3 (unbounded - control 4-seed mean)."""
    v = [d[s][k] for s in d for k in ("k2", "k3")]
    if all(x <= -0.06 for x in v): return "rep", "无上限的代价可复现（3 个种子）"
    if all(x > -0.03 for x in v): return "norep", "种子 1 的代价不可复现（原因结论撤回重查）"
    if all(x < 0 for x in v): return "between", "代价方向一致、大小未复现，原因结论降为'有支持、未确认'"
    return "between", "其间，方向不一致，照实写"


def sentence(p1, arms):
    """p1: code from part1; arms: {name: label} with labels from g12a_read."""
    lvl = "（'改哪里能解决'层面的原因，机制未区分）"
    if p1 == "norep": return "撤回：无上限的代价不可复现，原因结论撤回重查" + lvl
    if p1 == "between": return "代价方向一致、大小未复现，原因结论降为'有支持、未确认'" + lvl
    use = [a for a, l in arms.items() if l == "usable"]
    if use: return f"原因是模仿项相对强度过大；固定小权重（可用档：{'、'.join(use)}）或相对上限都能解决" + lvl
    if any(l == "unreadable" for l in arms.values()): return "是否需要相对上限：未定（有档读不出且没有可用的档）" + lvl
    return "在试过的 9 倍范围内固定权重做不到，需要相对上限（只对这三个值，单种子）" + lvl


def selftest():
    ok = True
    def chk(n, c):
        nonlocal ok; ok &= bool(c); print(("PASS " if c else "FAIL ") + n)
    D = lambda a, b, c, e: {2: dict(k2=a, k3=b), 3: dict(k2=c, k3=e)}
    chk("all <= -0.06 -> rep", part1(D(-.10, -.07, -.06, -.12))[0] == "rep")
    chk("one -0.05 -> between (direction consistent)", part1(D(-.10, -.05, -.06, -.12)) == ("between", "代价方向一致、大小未复现，原因结论降为'有支持、未确认'"))
    chk("all > -0.03 -> norep", part1(D(-.02, .01, -.029, 0.0))[0] == "norep")
    chk("mixed sign -> between, 方向不一致", part1(D(-.10, .02, -.06, -.12))[1].startswith("其间，方向不一致"))
    chk("-0.03 exactly is not > -0.03 -> between", part1(D(-.03, -.02, -.02, -.02))[0] == "between")
    A = lambda l, m, h: dict(P1FBL=l, P1FBM=m, P1FBH=h)
    chk("rep + mid usable -> 都能解决（可用档 P1FBM）", "可用档：P1FBM" in sentence("rep", A("not usable (cost)", "usable", "not usable (gain insufficient)")))
    chk("rep + none usable, none unreadable -> 需要相对上限", sentence("rep", A("not usable (cost)", "not usable (cost)", "not usable (gain insufficient)")).startswith("在试过的 9 倍范围内"))
    chk("rep + one unreadable, none usable -> 未定", sentence("rep", A("unreadable", "not usable (cost)", "not usable (cost)")).startswith("是否需要相对上限：未定"))
    chk("norep -> 撤回", sentence("norep", A("usable", "usable", "usable")).startswith("撤回"))
    chk("between -> 有支持、未确认", "有支持、未确认" in sentence("between", A("usable", "usable", "usable")))
    print("ALL PASS" if ok else "SOME FAIL")


if __name__ == "__main__":
    if sys.argv[1:2] == ["selftest"]: selftest(); sys.exit(0)
    sys.argv_ = sys.argv; sys.argv = [sys.argv[0]]
    exec(open("scripts/cmap/p1_a3d_read.py").read().split("R = {")[0])
    sys.argv = sys.argv_
    mean = lambda d: float(np.mean(list(d.values())))
    C = [(tc(k, 1500), dev(k, 1500)) for k in ("P1C1", "P1C2", "P1C3", "P1C4")]
    ct = float(np.mean([mean(t) for t, _ in C])); cd = {c: float(np.mean([d[c] for _, d in C])) for c in C[0][1]}
    out = dict(rules=__doc__, control=dict(tc=ct, dev=cd), seeds={}); miss = []
    for s, K, G in ((1, "P1A3D", None), (2, "P19BS2", "P1G03S2"), (3, "P19BS3", "P1G03S3")):
        t, d = tc(K, 1500), dev(K, 1500); tg, dg = (tc(G, 1500), dev(G, 1500)) if G else (None, None)
        if not (t and d): miss.append(K); continue
        r = dict(key=K, tc_minus_ctrl=mean(t) - ct, dev_minus_ctrl={c: d[c] - cd[c] for c in d})
        if tg and dg: r.update(capped=G, capped_minus_unbounded=dict(tc=mean(tg) - mean(t), **{c: dg[c] - d[c] for c in d}))
        out["seeds"][s] = r
        print(f"seed {s} {K}: tc-ctrl {r['tc_minus_ctrl']:+.3f} | " + " ".join(f"{c} {v:+.3f}" for c, v in r["dev_minus_ctrl"].items())
              + (f" || {G} - {K}: " + " ".join(f"{c} {v:+.3f}" for c, v in r["capped_minus_unbounded"].items()) if "capped" in r else ""))
    if miss: print("evals incomplete:", miss)
    else:
        code, lab = part1({s: out["seeds"][s]["dev_minus_ctrl"] for s in (2, 3)}); out["part1"] = dict(code=code, reading=lab); print("(1)", lab)
        try:
            a = json.load(open("results/p0/g12a_read.json"))["arms"]; arms = {k: v["label"] for k, v in a.items()}
            if len(arms) == 3: out["conclusion"] = sentence(code, arms); print("结论句:", out["conclusion"])
            else: print("12-A incomplete:", arms)
        except FileNotFoundError: print("12-A readout (results/p0/g12a_read.json) not yet written")
    if "--out" in sys.argv: json.dump(out, open(sys.argv[sys.argv.index("--out") + 1], "w"), indent=1, ensure_ascii=False)
