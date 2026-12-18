"""12-13 plan item 19-A readout (equal-compute quick check at the G1b working point; rules fixed before results: master_plan_v3 item 19
+ item 17 revised (i)-(iv), B2, B3 with the numbers of item 19). Single control seed (go2w_p1c_s1 continued); facts + literal readings.
Control checkpoints (iterations n since BBASEX 14497): n=1500 model_15996 (key P1C1), then the continuation (GRAM_SAVE_EVERY=500):
 n=3003 model_17500, 4503 model_19000, 6003 model_20500, 7503 model_22000, 9000 model_23496 (keys P19A<n>; labels 3000 / 4500 / 6000 / 7500 /
 9000). Each: dev 9 lines G1W_<KEY>_<blk> + the G1b teacher-combo lines P1TW_<k>_<KEY> (5 lines 'combo;mirror' = 10 combos).
Method = G1b method arm, 3-seed mean (P1G03S2-4, model_15996): teacher combos 0.858 (fixed by the plan; recomputed and printed as a check),
dev classes per class 3-seed mean. Method total cost = 5 teachers x 1500 + student 1500 = 9000.
 (i)  (review revision) if tc at 9000 is within 0.03 of 0.828 or 0.778 (and no catch-up yet): "贴线，先续 p1c_s2", no conclusion.
      catch-up: two consecutive checkpoints with tc >= 0.828 -> "等算力下单纯多练追平，教学不省算力", catch-up iterations = the earlier;
      ahead: tc at 7500 and at 9000 both <= 0.778 -> "等算力下教学仍占优"; else "读不出（单种子；按计划再续 p1c_s2）".
 (ii) per checkpoint big classes control - method (none, k1..k4); at the (i) checkpoint (catch-up, else 9000): < -0.045 "多练有代价",
      > +0.045 "多练另有收益", else "相当".
 (iii) curve tc per checkpoint and gain per step. (iv) catch-up iterations / 9000 (> 1 not written as a saving).
 (B3) total = at 9000: dev all-faulted classes, class-equal mean, control - method; "教学比等量多练好" needs (i) ahead AND total <= +0.03;
      ahead only -> "在配了老师的类上占优，整体上多练更好（或相当）".
 Also: n at which the control first reaches 90 % of the method's tc advantage over the control at n=1500; per checkpoint learning rate
 (optimizer param group of the checkpoint), action noise std and mean episode length (console log); degraded checkpoints are flagged by hand
 (argument --degraded n,n) and skipped.
Usage (from gram_innov): g19a_read.py [--out results/p0/g19a_read.json] [--degraded 4500,...] | g19a_read.py selftest"""
import json, os, re, sys
import numpy as np
CATCH, AHEAD, MTC = 0.828, 0.778, 0.858
PTS = [(1500, "P1C1", "model_15996.pt"), (3000, "P19A3000", "model_17500.pt"), (4500, "P19A4500", "model_19000.pt"),
       (6000, "P19A6000", "model_20500.pt"), (7500, "P19A7500", "model_22000.pt"), (9000, "P19A9000", "model_23496.pt")]
TCK = ["bFL", "aFL", "g", "m", "f"]


def readout(ctrl, meth, degraded=()):
    """ctrl: list sorted by n of dicts n, tc, big{none,k1..k4}, allf (None = not yet evaluated); meth: tc, big, allf."""
    K = [x for x in ctrl if x["n"] not in degraded and x.get("tc") is not None]
    out = dict(curve=[(x["n"], x["tc"]) for x in K], gain=[(K[i]["n"], K[i]["tc"] - K[i - 1]["tc"]) for i in range(1, len(K))],
               big_diff={x["n"]: {k: x["big"][k] - meth["big"][k] for k in meth["big"]} for x in K})
    catch = next((a for a, b in zip(K, K[1:]) if a["tc"] >= CATCH and b["tc"] >= CATCH), None)
    by = {x["n"]: x for x in K}
    ahead = 7500 in by and 9000 in by and by[7500]["tc"] <= AHEAD and by[9000]["tc"] <= AHEAD
    complete = 9000 in by and 7500 in by
    near = 9000 in by and (abs(by[9000]["tc"] - CATCH) < 0.03 or abs(by[9000]["tc"] - AHEAD) < 0.03)   # item 19 review revision
    if near and not catch: r = "贴线，先续 p1c_s2"
    elif catch: r = "等算力下单纯多练追平，教学不省算力"
    elif ahead: r = "等算力下教学仍占优"
    elif complete: r = "读不出（单种子；按计划再续 p1c_s2）"
    else: r = "未完（到第 9000 轮前只可能先读出追平）"
    out["i"] = dict(reading=r, catch_n=catch["n"] if catch else None, method_tc=meth["tc"])
    at = catch or by.get(9000)
    if at:
        out["ii"] = dict(at_n=at["n"], cls={k: dict(d=at["big"][k] - meth["big"][k], reading="多练有代价" if at["big"][k] - meth["big"][k] < -0.045
                                                    else ("多练另有收益" if at["big"][k] - meth["big"][k] > 0.045 else "相当")) for k in meth["big"]})
    out["iv"] = dict(ratio=catch["n"] / 9000 if catch else None)
    if 9000 in by:
        tot = by[9000]["allf"] - meth["allf"]
        out["B3"] = dict(total=tot, reading="教学比等量多练好" if ahead and tot <= 0.03 else
                         ("在配了老师的类上占优，整体上多练更好（或相当）" if ahead else "不适用（(i) 未判占优）"))
    if K:
        b = K[0]["tc"]; t = b + 0.9 * (meth["tc"] - b); out["n_to_90pct"] = dict(base_n=K[0]["n"], target=t, n=next((x["n"] for x in K if x["tc"] >= t), None))
    return out


def collect():
    src = open("scripts/cmap/g15_read.py", encoding="utf-8").read().split("def teachers")[0]
    g = {"__name__": "g15r"}; exec(src, g)
    def tc(K, ck):
        v = []
        for k in TCK:
            r = g["rob"](f"P1TW_{k}_{K}", ck)
            if r is None: return None
            v += [float(r[0][r[1] == 0].mean()), float(r[0][r[1] == 1].mean())]
        return float(np.mean(v))
    def pack(D, t):
        if D is None or t is None: return None
        big = {k: float(np.mean([v[0] for c, v in D.items() if (0 if c == "none" else len(c.split("+"))) == kk])) for k, kk in
               (("none", 0), ("k1", 1), ("k2", 2), ("k3", 3), ("k4", 4))}
        return dict(tc=t, big=big, allf=float(np.mean([v[0] for c, v in D.items() if c != "none"])), cls={c: v[0] for c, v in D.items()})
    M = [pack(g["dev"](k, "model_15996.pt"), tc(k, "model_15996.pt")) for k in ("P1G03S2", "P1G03S3", "P1G03S4")]
    assert all(M), "method lines missing"
    cls = {c: float(np.mean([m["cls"][c] for m in M])) for c in M[0]["cls"]}
    meth = dict(tc=MTC, tc_recomputed=float(np.mean([m["tc"] for m in M])), cls=cls, allf=float(np.mean([v for c, v in cls.items() if c != "none"])),
                big={k: float(np.mean([v for c, v in cls.items() if (0 if c == "none" else len(c.split("+"))) == kk])) for k, kk in
                     (("none", 0), ("k1", 1), ("k2", 2), ("k3", 3), ("k4", 4))})
    ctrl = []
    for n, K, ck in PTS:
        p = pack(g["dev"](K, ck), tc(K, ck)); x = dict(n=n, key=K, ck=ck, **(p or dict(tc=None)))
        x.update(diag(n, ck)); ctrl.append(x)
    return ctrl, meth


def diag(n, ck):
    """learning rate from the checkpoint's optimizer; action noise std / mean episode length from the console log at that iteration."""
    import glob, torch
    run = "go2w_p1c_s1" if n == 1500 else "go2w_p19a"
    d = sorted(glob.glob(f"runs/unitree_go2w_custom/*_{run}"))
    out = dict(lr=None, noise=None, eplen=None)
    if d and os.path.exists(f"{d[-1]}/{ck}"):
        sd = torch.load(f"{d[-1]}/{ck}", map_location="cpu"); out["lr"] = float(sd["optimizer_state_dict"]["param_groups"][0]["lr"])
    lg = f"runs/_console/{run}.log"
    if os.path.exists(lg):
        it = int(ck[6:-3]); txt = open(lg, errors="replace").read()
        m = re.search(rf"Learning iteration {it}/\d+.*?Mean action noise std: ([0-9.]+).*?Mean episode length: ([0-9.]+)", txt, re.S)
        if m: out["noise"], out["eplen"] = float(m.group(1)), float(m.group(2))
    return out


def selftest():
    ok = True
    def chk(n, c):
        nonlocal ok; ok &= bool(c); print(("PASS " if c else "FAIL ") + n)
    big = lambda v: {k: v for k in ("none", "k1", "k2", "k3", "k4")}
    M = dict(tc=MTC, big=big(0.7), allf=0.6)
    mk = lambda tcs, bv=0.7, af=0.6: [dict(n=n, tc=t, big=big(bv), allf=af) for n, t in zip((1500, 3000, 4500, 6000, 7500, 9000), tcs)]
    R = readout(mk([.64, .75, .83, .84, .85, .86]), M); chk("catch-up at 4500", R["i"]["catch_n"] == 4500 and R["i"]["reading"].startswith("等算力下单纯多练追平"))
    chk(f"(iv) 4500 / 9000 = {R['iv']['ratio']}", R["iv"]["ratio"] == 0.5)
    R = readout(mk([.64, .70, .72, .74, .74, .74]), M); chk("ahead: 7500 / 9000 .74 <= .778 (> .03 from both lines)", R["i"]["reading"] == "等算力下教学仍占优")
    R2 = readout(mk([.64, .70, .72, .74, .77, .775]), M); chk("9000 .775 within .03 of .778 -> 贴线", R2["i"]["reading"] == "贴线，先续 p1c_s2")
    chk("B3 total 0 -> 教学比等量多练好", R["B3"]["reading"] == "教学比等量多练好")
    R = readout(mk([.64, .70, .72, .74, .74, .74], af=0.64), M); chk("B3 total +0.04 -> 整体上多练更好", R["B3"]["reading"].startswith("在配了老师的类上占优"))
    R = readout(mk([.64, .70, .75, .79, .80, .79]), M); chk("between (.79, not within .03 of a line? no: .79 is within .03 of .778) -> 贴线", R["i"]["reading"] == "贴线，先续 p1c_s2")
    R = readout(mk([.64, .70, .75, .79, .80, .812]), M); chk("between .812 (>.03 from .778, .016 from .828) -> 贴线", R["i"]["reading"].startswith("贴线"))
    if False: chk("between -> 读不出, re-run p1c_s2", R["i"]["reading"].startswith("读不出"))
    R = readout(mk([.64, .70, .83, .80, .83, .81]), M); chk("non-consecutive >= .828 is no catch-up", R["i"]["catch_n"] is None)
    x = mk([.64, .70, .75, .79, None, None]); x = [y for y in x if y["tc"] is not None] + [dict(n=7500, tc=None), dict(n=9000, tc=None)]
    R = readout(x, M); chk("incomplete before 9000", R["i"]["reading"].startswith("未完"))
    R = readout(mk([.64, .75, .83, .84, .85, .86], bv=0.65), M); chk("(ii) -0.05 at catch-up -> 多练有代价", R["ii"]["at_n"] == 4500 and R["ii"]["cls"]["k3"]["reading"] == "多练有代价")
    R = readout(mk([.64, .75, .83, .80, .85, .86]), M, degraded=(6000,)); chk("degraded 6000 skipped -> catch-up 4500 (4500, 7500 consecutive after skip)", R["i"]["catch_n"] == 4500)
    R = readout(mk([.64, .75, .80, .84, .85, .86]), M); chk(f"90 %: target {R['n_to_90pct']['target']:.4f} -> 6000", R["n_to_90pct"]["n"] == 6000)
    print("ALL PASS" if ok else "SOME FAIL")


if __name__ == "__main__":
    if sys.argv[1:2] == ["selftest"]: selftest(); sys.exit(0)
    dg = tuple(int(x) for x in sys.argv[sys.argv.index("--degraded") + 1].split(",")) if "--degraded" in sys.argv else ()
    ctrl, meth = collect(); R = readout(ctrl, meth, dg)
    R["ctrl"] = [{k: v for k, v in x.items() if k != "cls"} for x in ctrl]; R["method"] = {k: v for k, v in meth.items() if k != "cls"}
    f = lambda v: "-" if v is None else f"{v:+.3f}"
    print(f"method tc {MTC} (recomputed 3-seed {meth['tc_recomputed']:.3f}); big {meth['big']}; all-faulted {meth['allf']:.3f}")
    for x in ctrl:
        bd = R["big_diff"].get(x["n"], {})
        print(f"  n {x['n']:5d} {x['ck']:15s} tc {'-' if x.get('tc') is None else round(x['tc'], 3)} | ctrl-meth " + " ".join(f"{k} {f(v)}" for k, v in bd.items())
              + f" | lr {x['lr']} noise {x['noise']} eplen {x['eplen']}")
    for k in ("i", "ii", "iv", "B3", "n_to_90pct"):
        if k in R: print(k, json.dumps(R[k], ensure_ascii=False))
    if "--out" in sys.argv: json.dump(R, open(sys.argv[sys.argv.index("--out") + 1], "w"), indent=1, ensure_ascii=False, default=float)
