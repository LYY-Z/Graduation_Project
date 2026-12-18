"""12-13 plan item 17 readout (equal-compute control; rules fixed before results: master_plan_v3 item 17 + 第二轮审稿后的修订 B1-B3).
Inputs per control checkpoint k (iterations n_k since BBASEX, every 1500): teacher-combo mean tc_k (N90 teacher lines, own + mirror pooled,
class-equal over teachers), dev big classes (none, k1..k4) and the all-faulted dev class mean (class-equal over every faulted dev class).
Method = N90 20 % method arm at its main reading point (same quantities). C = method total cost (B1: all specialist iterations used or
trained for screening N90, incl. eliminated ones and the 11 existing teachers x 1500, + the student's main point iterations).
 (i)  catch-up: two consecutive checkpoints with n <= C both >= method_tc - 0.03 -> "等算力下单纯多练追平，教学不省算力", catch-up
      iterations = the earlier one; ahead: at the equal-compute checkpoint (largest n <= C) and the one before, both < method_tc - 0.08 ->
      "等算力下教学仍占优"; else "读不出（单种子）". Degraded checkpoints (flagged by LR / action noise / episode length) are skipped.
 (ii) at the (i) checkpoint (catch-up checkpoint, else the equal-compute one): per big class control - method < -0.045 "多练有代价",
      > +0.045 "多练另有收益", else "相当".
 (iii) curve: tc per checkpoint and gain per 1500.
 (iv) catch-up iterations / C ("教学省算力的倍数"; > 1 is not written as a saving).
 (B3) at the equal-compute checkpoint: all-faulted dev mean, control - method; "教学比等量多练好" needs (i) ahead AND total <= +0.03; (i) ahead
      only -> "在配了老师的类上占优，整体上多练更好（或相当）".
 Also: iterations at which the control first reaches 90 % of the method's teacher-combo advantage over the control's first checkpoint.
Usage: g17_read.py selftest   (data collection is added when the checkpoints exist)"""
import sys


def readout(ctrl, meth, C, degraded=()):
    """ctrl: list of dicts sorted by n: n, tc, big {none,k1..k4}, allf; meth: dict tc, big, allf; C: method total cost (iterations)."""
    K = [x for x in ctrl if x["n"] not in degraded]
    inC = [x for x in K if x["n"] <= C]
    out = dict(C=C, degraded=list(degraded), curve=[(x["n"], x["tc"]) for x in K],
               gain_per_1500=[(K[i]["n"], K[i]["tc"] - K[i - 1]["tc"]) for i in range(1, len(K))])
    m = meth["tc"]; catch = None
    for a, b in zip(inC, inC[1:]):
        if a["tc"] >= m - 0.03 and b["tc"] >= m - 0.03: catch = a; break
    eq = inC[-1] if inC else None; prev = inC[-2] if len(inC) >= 2 else None
    ahead = eq is not None and prev is not None and eq["tc"] < m - 0.08 and prev["tc"] < m - 0.08
    if catch: i_read = "等算力下单纯多练追平，教学不省算力"
    elif ahead: i_read = "等算力下教学仍占优"
    else: i_read = "读不出（单种子）"
    at = catch or eq
    out["i"] = dict(reading=i_read, catch_n=catch["n"] if catch else None, eq_n=eq["n"] if eq else None, method_tc=m,
                    ctrl_tc_eq=eq["tc"] if eq else None, ctrl_tc_prev=prev["tc"] if prev else None)
    if at:
        out["ii"] = {k: dict(d=at["big"][k] - meth["big"][k], reading="多练有代价" if at["big"][k] - meth["big"][k] < -0.045 else
                             ("多练另有收益" if at["big"][k] - meth["big"][k] > 0.045 else "相当")) for k in meth["big"]}
        out["ii_at_n"] = at["n"]
    out["iv"] = dict(ratio=catch["n"] / C if catch else None, note=None if not catch else ("不写成省" if catch["n"] / C > 1 else "省算力倍数 = 1 / ratio"))
    if eq:
        tot = eq["allf"] - meth["allf"]
        b3 = ("教学比等量多练好" if ahead and tot <= 0.03 else ("在配了老师的类上占优，整体上多练更好（或相当）" if ahead else "不适用（(i) 未判占优）"))
        out["B3"] = dict(total_ctrl_minus_method=tot, reading=b3)
    if K:
        base = K[0]["tc"]; tgt = base + 0.9 * (m - base)
        hit = next((x["n"] for x in K if x["tc"] >= tgt), None)
        out["n_to_90pct"] = dict(base_n=K[0]["n"], target_tc=tgt, n=hit)
    return out


def selftest():
    ok = True
    def chk(n, c):
        nonlocal ok; ok &= bool(c); print(("PASS " if c else "FAIL ") + n)
    big = lambda v: {k: v for k in ("none", "k1", "k2", "k3", "k4")}
    mk = lambda pts, bv=0.7, af=0.6: [dict(n=n, tc=t, big=big(bv), allf=af) for n, t in pts]
    M = dict(tc=0.85, big=big(0.7), allf=0.6); C = 42000
    R = readout(mk([(3000, .70), (4500, .75), (6000, .83), (7500, .84), (9000, .86)]), M, C)
    chk("catch-up at 6000 (6000, 7500 both >= .82)", R["i"]["reading"].startswith("等算力下单纯多练追平") and R["i"]["catch_n"] == 6000)
    chk(f"(iv) ratio {R['iv']['ratio']:.3f} = 6000 / 42000", abs(R["iv"]["ratio"] - 6000 / 42000) < 1e-9)
    R = readout(mk([(3000, .70), (4500, .83), (6000, .80), (7500, .83), (9000, .70)]), M, C)
    chk("one-off point is not a catch-up (needs two consecutive)", R["i"]["catch_n"] is None)
    R = readout(mk([(n, .70) for n in range(3000, 43500, 1500)]), M, C)
    chk("ahead: eq 42000 and 40500 both < .77", R["i"]["reading"] == "等算力下教学仍占优" and R["i"]["eq_n"] == 42000)
    chk("B3 ahead + total 0 -> 教学比等量多练好", R["B3"]["reading"] == "教学比等量多练好")
    R = readout(mk([(n, .70) for n in range(3000, 43500, 1500)], af=0.66), M, C)
    chk("B3 ahead + total +0.06 -> 整体上多练更好", R["B3"]["reading"].startswith("在配了老师的类上占优"))
    R = readout(mk([(n, .78) for n in range(3000, 43500, 1500)]), M, C)
    chk("between: .78 vs .85 -> 读不出", R["i"]["reading"].startswith("读不出"))
    R = readout(mk([(3000, .70), (4500, .75), (6000, .83), (7500, .84)], bv=0.64), M, C)
    chk("(ii) control - method -0.06 -> 多练有代价 at catch-up point", R["ii"]["k2"]["reading"] == "多练有代价" and R["ii_at_n"] == 6000)
    R = readout(mk([(3000, .70), (4500, .75), (6000, .83), (7500, .84), (9000, .86)]), M, C, degraded=(6000,))
    chk("degraded 6000 skipped -> catch-up at 7500", R["i"]["catch_n"] == 7500)
    R = readout(mk([(3000, .70), (4500, .75), (6000, .83), (7500, .84)]), M, C)
    chk(f"90 % point: target {R['n_to_90pct']['target_tc']:.3f} -> 7500", R["n_to_90pct"]["n"] == 7500)
    R = readout(mk([(3000, .70), (43500, .86), (45000, .86)]), M, C)
    chk("points beyond C do not count for catch-up", R["i"]["catch_n"] is None)
    print("ALL PASS" if ok else "SOME FAIL")


if __name__ == "__main__":
    if sys.argv[1] == "selftest": selftest()
