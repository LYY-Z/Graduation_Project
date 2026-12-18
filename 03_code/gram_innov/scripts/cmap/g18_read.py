"""12-13 item 18 readout for R18PLR vs R18LS (rules fixed before results, coordinator 22:5x, main record §7.70).
Caliber: dev 9 blocks, W cell, dep, strict cont, big classes none/k1..k4 class-equal over mirror classes (g15_read.dev; = bl_new_read caliber
of 'our method' .954/.925/.794/.493/.229).
 Main: at model_9999, R18PLR - R18LS per big class: any >= +0.05 and all others >= -0.03 -> "有收益"; all within +-0.03 -> "持平";
 any <= -0.05 and none >= +0.05 -> "更差"; else "读不出". model_5000 listed only.
 Validity: R18LS model_9999 none cont >= 0.90, else "R18LS 不能当参照".
 "比我们好" criterion (plan item 19, 22:45): vs our method 3-seed mean (P1G03S2-4): any big class >= +0.05 and none below -0.03;
 0.03-0.05 -> 读不出. "有收益" or "比我们好" -> flagged "单种子、待复核" (one more seed on both sides before a conclusion).
 Listed (descriptive): R18LS - BBASEX; PLR log lines ([PLR] / [PLR-DIST]) at it 1000 / 5000 / 9999 (nearest report <= it); no-fault share 0.285
 (PLR) vs 0.30 x 0.95 = 0.285 under kdead + whole leg (see §7.70: the whole leg replaces the k draw with p 0.05, so kdead's no-fault is 0.285 too).
Usage (from gram_innov): g18_read.py [--out f] | g18_read.py selftest"""
import json, re, sys
import numpy as np
BIG = ("none", "k1", "k2", "k3", "k4")


def rule(d):
    v = [d[k] for k in BIG]
    if any(x >= 0.05 for x in v) and all(x >= -0.03 for x in v if x < 0.05): return "有收益"
    if all(abs(x) <= 0.03 for x in v): return "持平"
    if any(x <= -0.05 for x in v) and not any(x >= 0.05 for x in v): return "更差"
    return "读不出"


def better(d):
    v = [d[k] for k in BIG]
    if any(x >= 0.05 for x in v) and all(x >= -0.03 for x in v): return "比我们好"
    if any(0.03 < x < 0.05 for x in v) and all(x >= -0.03 for x in v): return "读不出"
    return "否"


def selftest():
    ok = True
    def chk(n, c):
        nonlocal ok; ok &= bool(c); print(("PASS " if c else "FAIL ") + n)
    D = lambda *v: dict(zip(BIG, v))
    chk("k3 +0.06, others >= -0.03 -> 有收益", rule(D(0, -.02, .01, .06, .0)) == "有收益")
    chk("k3 +0.06 but k1 -0.04 -> 读不出", rule(D(0, -.04, .01, .06, .0)) == "读不出")
    chk("all within 0.03 -> 持平", rule(D(.03, -.03, .0, .01, .02)) == "持平")
    chk("k4 -0.05, none >= .05 -> 更差", rule(D(0, 0, 0, 0, -.05)) == "更差")
    chk("k2 +0.04 only -> 读不出", rule(D(0, 0, .04, 0, 0)) == "读不出")
    chk("better: k3 +0.05 others ok -> 比我们好", better(D(0, 0, 0, .05, 0)) == "比我们好")
    chk("better: +0.04 -> 读不出", better(D(0, 0, 0, .04, 0)) == "读不出")
    chk("better: +0.06 but k1 -0.04 -> 否", better(D(0, -.04, 0, .06, 0)) == "否")
    print("ALL PASS" if ok else "SOME FAIL")


def plr_lines(its):
    txt = open("runs/_console/go2w_r18plr_s1.log", errors="replace").read().splitlines(); out = {}
    for it in its:
        best = None
        for i, l in enumerate(txt):
            m = re.match(r"\[PLR\] it (\d+):", l)
            if m and int(m.group(1)) <= it:
                best = (l, txt[i + 1] if i + 1 < len(txt) and txt[i + 1].startswith("[PLR-DIST]") else "")
        out[it] = best
    return out


if __name__ == "__main__":
    if sys.argv[1:2] == ["selftest"]: selftest(); sys.exit(0)
    src = open("scripts/cmap/g15_read.py", encoding="utf-8").read().split("def teachers")[0]; g = {"__name__": "g15r"}; exec(src, g)
    big = lambda K, ck: (lambda D: None if D is None else {k: g["big"](D, i) for i, k in enumerate(BIG)})(g["dev"](K, ck))
    R = {n: dict(LS=big(f"R18LS{n}", f"model_{n}.pt"), PLR=big(f"R18PLR{n}", f"model_{n}.pt")) for n in (5000, 9999)}
    M = [big(k, "model_15996.pt") for k in ("P1G03S2", "P1G03S3", "P1G03S4")]; ours = {k: float(np.mean([m[k] for m in M])) for k in BIG}
    bx = json.load(open("results/p0/e2_phs_read.json"))["BBASEX_dep"]["cont"]
    out = dict(rules=__doc__, ours=ours, points=R)
    f = lambda d: " ".join(f"{k} {d[k]:+.3f}" for k in BIG)
    for n in (5000, 9999):
        a, b = R[n]["PLR"], R[n]["LS"]
        if a and b:
            d = {k: a[k] - b[k] for k in BIG}; out[f"diff_{n}"] = d; print(f"model_{n}: R18PLR - R18LS: {f(d)}" + ("" if n == 9999 else " (listed only)"))
        for nm, x in (("R18LS", b), ("R18PLR", a)):
            if x: print(f"  {nm} {n}: " + " ".join(f"{k} {x[k]:.3f}" for k in BIG) + f" | - ours: {f({k: x[k] - ours[k] for k in BIG})}"
                        + (f" | - BBASEX: {f({k: x[k] - bx[k] for k in BIG})}" if nm == "R18LS" else ""))
    a, b = R[9999]["PLR"], R[9999]["LS"]
    if a and b:
        ref_ok = b["none"] >= 0.90; r = rule(out["diff_9999"]); bt = better({k: a[k] - ours[k] for k in BIG})
        flag = "（单种子、待复核）" if r == "有收益" or bt == "比我们好" else ""
        out.update(main=r if ref_ok else "R18LS 不能当参照（不坏 cont < 0.90）", ref_ok=ref_ok, plr_vs_ours=bt, flag=flag)
        print(f"main: {out['main']}{flag}; R18PLR vs ours: {bt}; R18LS none {b['none']:.3f} (>= 0.90 needed)")
    else: print("evals incomplete:", g["MIS"][:6])
    try:
        out["plr_log"] = plr_lines((1000, 5000, 9999))
        for it, v in out["plr_log"].items(): print(f"PLR log <= it {it}:", v)
    except FileNotFoundError: print("no R18PLR log yet")
    if "--out" in sys.argv: json.dump(out, open(sys.argv[sys.argv.index("--out") + 1], "w"), indent=1, ensure_ascii=False)
