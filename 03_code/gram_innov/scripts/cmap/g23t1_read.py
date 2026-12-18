"""12-14 plan item 23 "检验一" readout (rules fixed before results, master_plan_v3 item 23). Caliber identical to the A3-d / G1b
reading (p1_a3d_read.py: W cell, dep, strict cont; dev big classes none / k1..k4 at it 1500 = model_15996; teacher combos 10 =
5 P1TW lines x direct / mirror). All arms from BBASEX model_14497, 1500 it, seed 1, GRAM_CLIP_FIX=1 (bound = max_grad_norm 1.0):
  T1U = unbounded teacher arm (go2w_p1a3d_s1 switches + CLIP_FIX), T1C = same-sampling control (go2w_p1c_s1 switches + CLIP_FIX),
  T1R = rho 0.3 teacher arm (go2w_p1v03 switches + CLIP_FIX; optional, runs later if a slot is free).
 (1) d = T1U - T1C per dev big class (none, k1, k2, k3, k4):
     any d <= -0.06 -> "裁剪正常时代价仍在（原因结论站得住）";
     all d > -0.03  -> "代价是裁剪失效下的现象：上限这一贡献要重新定位（立刻报用户）";
     else           -> "其间，照实写".
 (2) T1R - T1C on the teacher combos (mean of 10): >= +0.144 -> "ρ = 0.3 臂在老师组合上的收益仍在"; else "未达 +0.144".
     12-14 06:1x coordinator: with (2) list T1R - T1C per dev big class against the cost line -0.045 (classes <= -0.045 named), and T1R - T1U.
 Listed (not ruled): the same differences without CLIP_FIX (P1A3D - P1C1, P1V03 - P1C1 if evaluated), single seed.
 Description (12-14 coordinator, not ruled): T1C - P1C1 per big class (same start / seed, only the clipping differs); per arm the [GRADNORM]
 adapt-group pre-clip norm mean / max / share of minibatches above the bound at updates 100, 500, 1000, 1400 (counted from process start).
Usage (from gram_innov): g23t1_read.py [--out results/p0/g23t1_read.json] | g23t1_read.py selftest"""
import json, os, sys
import numpy as np

CL = ("none", "k1", "k2", "k3", "k4")


def gradnorm(log, ups=(100, 500, 1000, 1400)):
    """{update: (mean, max, share)} of the adapt group from [GRADNORM] lines of a console log."""
    import re
    out = {}
    if not os.path.exists(log): return out
    for l in open(log, errors="replace"):
        m = re.search(r"\[GRADNORM\] update (\d+) .*?adapt mean (\S+) max (\S+) first \S+ share>\S+ (\S+);", l)
        if m and int(m.group(1)) in ups: out[int(m.group(1))] = tuple(float(m.group(i)) for i in (2, 3, 4))
    return out


def rule1(d):
    if any(d[c] <= -0.06 for c in CL): return "cost", "裁剪正常时代价仍在（原因结论站得住）"
    if all(d[c] > -0.03 for c in CL): return "gone", "代价是裁剪失效下的现象：上限这一贡献要重新定位（立刻报用户）"
    return "between", "其间，照实写"


def rule2(x):
    return ("kept", "ρ = 0.3 臂在老师组合上的收益仍在（>= +0.144）") if x >= 0.144 else ("not", "ρ = 0.3 臂在老师组合上未达 +0.144")


def costline(r, line=-0.045):
    """dev big classes of a difference dict at or below the cost line (listed with rule (2), not a separate rule)."""
    return [c for c in CL if r[c] <= line]


def selftest():
    ok = True
    def chk(n, c):
        nonlocal ok; ok &= bool(c); print(("PASS " if c else "FAIL ") + n)
    D = lambda *v: dict(zip(CL, v))
    chk("k3 -0.06 -> cost", rule1(D(0, -.01, -.02, -.06, 0))[0] == "cost")
    chk("none -0.07 -> cost (any class, incl. none)", rule1(D(-.07, .01, .02, .03, .0))[0] == "cost")
    chk("all > -0.03 -> gone", rule1(D(-.029, .0, .05, -.01, .02))[0] == "gone")
    chk("-0.03 exactly -> between", rule1(D(-.03, .0, .0, .0, .0))[0] == "between")
    chk("-0.05 -> between", rule1(D(.0, .0, -.05, .0, .0))[0] == "between")
    chk("tc +0.144 -> kept", rule2(0.144)[0] == "kept")
    chk("tc +0.143 -> not", rule2(0.1439)[0] == "not")
    chk("cost line: k2 -0.045 listed, k3 -0.044 not", costline(D(0, 0, -.045, -.044, .01)) == ["k2"])
    chk("cost line: none below -> []", costline(D(.0, .0, -.01, -.02, -.03)) == [])
    import tempfile
    f = tempfile.NamedTemporaryFile("w", suffix=".log", delete=False)
    f.write("[GRADNORM] update 0 (counted from process start): 20 minibatches, pre-clip L2 norms: adapt mean 11.11 max 27.13 first 5.327 share>1 1.00; robust mean 0 max 0 first 0 share>1 0.00; context mean 0.02 max 0.06 first 0.018 share>1 0.00; clip_fix True\n"
            "[GRADNORM] update 100 (counted from process start): 20 minibatches, pre-clip L2 norms: adapt mean 1.5 max 2.25 first 1.1 share>1 0.85; robust mean 0 max 0 first 0 share>1 0.00; context mean 0.01 max 0.02 first 0.01 share>1 0.00; clip_fix True\n"); f.close()
    chk("gradnorm parser: update 100 -> (1.5, 2.25, 0.85), update 0 not requested", gradnorm(f.name) == {100: (1.5, 2.25, 0.85)})
    print("ALL PASS" if ok else "SOME FAIL")


if __name__ == "__main__":
    if sys.argv[1:2] == ["selftest"]: selftest(); sys.exit(0)
    outf = sys.argv[sys.argv.index("--out") + 1] if "--out" in sys.argv else "results/p0/g23t1_read.json"
    sys.argv = [sys.argv[0]]
    exec(open("scripts/cmap/p1_a3d_read.py").read().split("R = {")[0])
    mean = lambda d: float(np.mean(list(d.values())))
    get = lambda K: (tc(K, 1500), dev(K, 1500))
    out = dict(rules=__doc__, arms={}); A = {}
    for K in ("T1U", "T1C", "T1R", "P1A3D", "P1C1", "P1V03"):
        try:
            t, d = get(K)
        except Exception as ex:   # missing logs etc.
            t, d = None, None; print(f"{K}: not readable ({ex!r})")
        A[K] = (t, d); out["arms"][K] = dict(tc=t, tc_mean=mean(t) if t else None, dev=d)
        print(f"{K}: " + (f"tc {mean(t):.3f} " if t else "tc - ") + (" ".join(f"{c} {d[c]:.3f}" for c in CL) if d else "dev -"))
    def diff(a, b):
        (ta, da), (tb, db) = A[a], A[b]
        if not (ta and da and tb and db): return None
        r = {c: da[c] - db[c] for c in CL}; r["tc"] = mean(ta) - mean(tb); return r
    for a, b, tag in (("T1U", "T1C", "with CLIP_FIX"), ("T1R", "T1C", "with CLIP_FIX"), ("T1R", "T1U", "with CLIP_FIX"), ("T1C", "P1C1", "description: only the clipping differs"),
                      ("P1A3D", "P1C1", "without CLIP_FIX (listed)"),
                      ("P1V03", "P1C1", "without CLIP_FIX (listed)")):
        r = diff(a, b); out[f"{a}-{b}"] = r
        print(f"{a} - {b} ({tag}): " + (" ".join(f"{c} {v:+.3f}" for c, v in r.items()) if r else "not complete"))
    out["gradnorm"] = {}
    for K, T in (("T1C", "go2w_t1c_s1"), ("T1U", "go2w_t1u_s1"), ("T1R", "go2w_t1r_s1")):
        g = gradnorm(f"runs/_console/{T}.log"); out["gradnorm"][K] = g
        if g: print(f"{K} [GRADNORM] adapt pre-clip (mean / max / share > bound): " + "; ".join(f"upd {u}: {a:.3g} / {b:.3g} / {c:.2f}" for u, (a, b, c) in sorted(g.items())))
    r = out["T1U-T1C"]
    if r: out["rule1"] = dict(zip(("code", "reading"), rule1(r))); print("(1)", out["rule1"]["reading"])
    else: print("(1) not readable yet (T1U / T1C evals incomplete)")
    r = out["T1R-T1C"]
    if r:
        out["rule2"] = dict(zip(("code", "reading"), rule2(r["tc"]))); print("(2)", out["rule2"]["reading"], f"(tc {r['tc']:+.3f})")
        cl = costline(r); out["T1R-T1C_costline"] = cl
        print("    T1R - T1C per big class vs cost line -0.045: " + " ".join(f"{c} {r[c]:+.3f}" for c in CL) + " | at or below -0.045: " + (", ".join(cl) if cl else "none"))
    else: print("(2) T1R not run / not complete")
    json.dump(out, open(outf, "w"), indent=1, ensure_ascii=False); print("->", outf)
