"""12-13 item 18 readout for the mirror methods from scratch (rules fixed before results, coordinator 23:0x, main record §7.70).
Caliber: dev 9 blocks, W cell, dep, strict cont, big classes none/k1..k4 class-equal over mirror classes (g15_read.dev).
 Main: R18MAS model_4999 - R18PH model_5000 and R18MML model_4999 - R18PH model_5000 per big class: any >= +0.05 and all others >= -0.03 ->
 "有收益"; all within +-0.03 -> "持平"; any <= -0.05 and none >= +0.05 -> "更差"; else "读不出". (4999 vs 5000: the 5000-it runs end at 4999.)
 Validity: R18PH model_5000 none cont >= 0.85, else "R18PH 不能当参照" (report to the coordinator). Rule added 23:0x: if model_5000 < 0.85 but
 model_9999 >= 0.85 -> MAS and MML are each continued to 10000 it and compared at model_9999 (keys R18MAS9999 / R18MML9999); if both points are
 < 0.85 the 5000-it conclusion is void and not reported (find the cause first).
 Listed: absolute values vs our method 3-seed mean (P1G03S2-4; different training amounts: ours = BBASEX 14497 + 1500 + teachers, the
 from-scratch arms 5000 it) and the "比我们好" criterion (flag "单种子、待复核"); R18PH model_9999 listed.
Usage (from gram_innov): g18b_read.py [--out f] | g18b_read.py selftest"""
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


if __name__ == "__main__":
    if sys.argv[1:2] == ["selftest"]: selftest(); sys.exit(0)
    src = open("scripts/cmap/g15_read.py", encoding="utf-8").read().split("def teachers")[0]; g = {"__name__": "g15r"}; exec(src, g)
    big = lambda K, ck: (lambda D: None if D is None else {k: g["big"](D, i) for i, k in enumerate(BIG)})(g["dev"](K, ck))
    M = [big(k, "model_15996.pt") for k in ("P1G03S2", "P1G03S3", "P1G03S4")]; ours = {k: float(np.mean([m[k] for m in M])) for k in BIG}
    P = {"R18PH5000": big("R18PH5000", "model_5000.pt"), "R18PH9999": big("R18PH9999", "model_9999.pt"),
         "R18MAS4999": big("R18MAS4999", "model_4999.pt"), "R18MML4999": big("R18MML4999", "model_4999.pt")}
    out = dict(rules=__doc__, ours=ours, points=P); f = lambda d: " ".join(f"{k} {d[k]:+.3f}" for k in BIG)
    for n, x in P.items():
        if x: print(f"{n}: " + " ".join(f"{k} {x[k]:.3f}" for k in BIG) + f" | - ours (training amounts differ): {f({k: x[k] - ours[k] for k in BIG})} | {better({k: x[k] - ours[k] for k in BIG})}")
    ref = P["R18PH5000"]
    if ref: out["ref_ok"] = ref["none"] >= 0.85; print(f"R18PH 5000 none {ref['none']:.3f} -> {'参照可用' if out['ref_ok'] else 'R18PH 不能当参照（报协调者）'}")
    r9 = P["R18PH9999"]
    if ref and not out["ref_ok"]:
        if r9 and r9["none"] >= 0.85:
            out["fallback"] = "R18PH 第 5000 轮不坏 < 0.85、第 9999 轮 >= 0.85：MAS、MML 各续到 10000 轮，在第 9999 轮比"; print(out["fallback"])
            for m in ("R18MAS9999", "R18MML9999"):
                x = big(m, "model_9999.pt")
                if x: d = {k: x[k] - r9[k] for k in BIG}; out[m] = dict(diff=d, reading=rule(d)); print(f"{m} - R18PH9999: {f(d)} -> {rule(d)}")
        elif r9: out["fallback"] = "两个点都 < 0.85：5000 轮的结论作废不报，先查原因"; print(out["fallback"])
    for m in ("R18MAS4999", "R18MML4999"):
        if ref and P[m]:
            d = {k: P[m][k] - ref[k] for k in BIG}; r = rule(d) if out["ref_ok"] else "R18PH 第 5000 轮不能当参照（见 fallback）"
            bt = better({k: P[m][k] - ours[k] for k in BIG}); fl = "（单种子、待复核）" if r == "有收益" or bt == "比我们好" else ""
            out[m] = dict(diff=d, reading=r, vs_ours=bt, flag=fl); print(f"{m} - R18PH5000: {f(d)} -> {r}{fl}")
    if g["MIS"]: print("evals incomplete:", g["MIS"][:6])
    if "--out" in sys.argv: json.dump(out, open(sys.argv[sys.argv.index("--out") + 1], "w"), indent=1, ensure_ascii=False)
