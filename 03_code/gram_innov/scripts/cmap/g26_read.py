"""12-14 §7.75 reviewer ruling 3 (fixed budget): read-out of the continuation R18LSCX (R18LSC model_14499 -> 23500 it, GRAM_RESUME_LR=1) and
of the second seed R18LSCS2 (from scratch, 23500 it). Same caliber as g18_table.py (dev big classes none, k1..k4 of 9 blocks G1W_<KEY>_<blk>,
W dep strict cont; tc = mean of the 10 teacher combinations P1TW_<k>_<KEY>, direct + mirror). Single seed per row.
Points: R18LSCX 16000 17500 19000 20500 22000 23499, start = R18LSC14499 (key of the original run).
Drop rule (pre-written, stop and report): for each point p, any dev big class with value(p) < value(q) - 0.03 for q = one of the two
previous read points (start 14499 included; points 1500 it apart, so "within 3000 it"; 14499 -> 17500 is 3001 it and counts) -> "DROP". Values rounded to 3 decimals before comparing. tc is listed, not part of the rule.
Gain over the last 3000 it: R18LSCX23499 - R18LSCX20500 per class and tc (description).
Seed 2 (R18LSCS2 at 5000 10000 14500 19000 23499): listed next to seed 1 at the nearest point (14500 vs 14499 = 1 it apart).
Usage (from gram_innov): g26_read.py [--out f] [--selftest]   exit code 3 if a DROP is found (for g26x.sh)"""
import json, os, sys
import numpy as np
sys.argv_ = sys.argv; sys.argv = [sys.argv[0]]
exec(open("scripts/cmap/p1_a3d_read.py").read().split("R = {")[0])   # rob, dev, BL, CASES
sys.argv = sys.argv_
CL = ("none", "k1", "k2", "k3", "k4")
XP = [16000, 17500, 19000, 20500, 22000, 23499]
S1 = [("R18LSC", n) for n in (5000, 10000, 13000, 14499)] + [("R18LSCX", n) for n in XP]
S2 = [("R18LSCS2", n) for n in (5000, 10000, 14500, 19000, 23499)]
DROP, WIN = 0.03, 2   # WIN = number of previous read points


def ck_ok(f, n):
    return f"model_{n}.pt" in json.load(open(f + ".json")).get("checkpoint", "")


def val(K, n):
    ids = [f"G1W_{K}_{b}" for b in BL]; tids = [f"P1TW_{k}_{K}" for k, _, _ in CASES]
    d = t = None
    if all(os.path.exists(f"results/ca/{i}.json") for i in ids):
        for i in ids: assert ck_ok(f"results/ca/{i}", n), i
        d = dev(K, 1500)
    if all(os.path.exists(f"results/ca/{i}.json") for i in tids):
        v = []
        for i in tids:
            f = f"results/ca/{i}"; assert ck_ok(f, n), i
            cont, g = rob(f); v += [float(cont[g == 0].mean()), float(cont[g == 1].mean())]
        t = float(np.mean(v))
    return dict(dev=d, tc=t)


def drops(P, seq):
    """seq: list of (iteration, key); returns list of (p, q, class, value(p), value(q))"""
    out = []
    for i, (p, kp) in enumerate(seq):
        for q, kq in seq[max(0, i - WIN):i]:
            if not P[kp]["dev"] or not P[kq]["dev"]: continue
            for c in CL:
                a, b = round(P[kp]["dev"][c], 3), round(P[kq]["dev"][c], 3)
                if a < round(b - DROP, 3): out.append((p, q, c, a, b))
    return out


def fmt(r):
    return (" ".join(f"{r['dev'][c]:.3f}" for c in CL) if r["dev"] else "dev pending") + " | " + (f"tc {r['tc']:.3f}" if r["tc"] is not None else "tc pending")


def main():
    P = {f"{m}{n}": val(f"{m}{n}", n) for m, n in S1 + S2}
    print("== seed 1: R18LSC (original run) then R18LSCX (continuation, RESUME_LR); dev none k1 k2 k3 k4 | tc; single seed")
    for m, n in S1: print(f"  {m + str(n):14s} {fmt(P[m + str(n)])}")
    seq = [(14499, "R18LSC14499")] + [(n, f"R18LSCX{n}") for n in XP]
    dr = drops(P, seq)
    print(f"== drop rule (any dev class falls by more than {DROP} vs either of the {WIN} previous read points, i.e. within ~3000 it): " +
          ("DROP " + "; ".join(f"{c} {a:.3f} at {p} vs {b:.3f} at {q}" for p, q, c, a, b in dr) if dr else "none so far"))
    a, b = P["R18LSCX23499"], P["R18LSCX20500"]
    if a["dev"] and b["dev"]:
        print("== gain over the last 3000 it (23499 - 20500): " + " ".join(f"{c} {a['dev'][c] - b['dev'][c]:+.3f}" for c in CL) +
              (f" | tc {a['tc'] - b['tc']:+.3f}" if a["tc"] is not None and b["tc"] is not None else " | tc pending"))
    else:
        print("== gain over the last 3000 it: pending")
    a, b = P["R18LSCX23499"], P["R18LSC14499"]
    if a["dev"] and b["dev"]:
        print("== whole continuation (23499 - 14499): " + " ".join(f"{c} {a['dev'][c] - b['dev'][c]:+.3f}" for c in CL))
    print("== seed 2 (R18LSCS2, from scratch, one run) next to seed 1 at the nearest point")
    near = {5000: "R18LSC5000", 10000: "R18LSC10000", 14500: "R18LSC14499", 19000: "R18LSCX19000", 23499: "R18LSCX23499"}
    for m, n in S2:
        K = m + str(n); r, s = P[K], P[near[n]]
        d = (" ".join(f"{c} {r['dev'][c] - s['dev'][c]:+.3f}" for c in CL) if r["dev"] and s["dev"] else "pending")
        print(f"  {K:14s} {fmt(r)}   seed2 - seed1 ({near[n]}): {d}")
    if "--out" in sys.argv: json.dump(P, open(sys.argv[sys.argv.index("--out") + 1], "w"), indent=1)
    return 3 if dr else 0


def selftest():
    mk = lambda v: dict(dev={c: v for c in CL}, tc=v)
    P = {"A": mk(.50), "B": mk(.48), "C": mk(.469), "D": mk(.475), "E": mk(.40)}
    o1 = drops(P, [(14499, "A"), (16000, "B"), (17500, "C")]) == [(17500, 14499, c, .469, .5) for c in CL]
    o2 = drops(P, [(14499, "A"), (16000, "B"), (17500, "D")]) == []          # 0.025 drop: below the line
    o3 = drops(P, [(14499, "A"), (17500, "D"), (19000, "B"), (20500, "E")]) == [(20500, 17500, c, .4, .475) for c in CL] + [(20500, 19000, c, .4, .48) for c in CL]
    P["F"] = mk(.47)
    o4 = drops(P, [(14499, "A"), (17500, "F")]) == []                      # exactly 0.03: not a drop
    o5 = drops(P, [(14499, "A"), (16000, "B"), (17500, "B"), (19000, "C")]) == []   # A is 3 read points before 19000: ignored
    print("T1 drop > 0.03 within 3000", o1); print("T2 0.025 no drop", o2); print("T3 window", o3); print("T4 exactly 0.03 no drop", o4)
    print("T5 outside window ignored", o5)
    return o1 and o2 and o3 and o4 and o5


if "--selftest" in sys.argv:
    ok = selftest(); print("SELFTEST", "PASS" if ok else "FAIL"); sys.exit(0 if ok else 1)
sys.exit(main())
