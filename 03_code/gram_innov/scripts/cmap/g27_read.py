"""12-14 §7.73 补记四 (referee ruling B, adopted by the coordinator): read-out monitor for R18PANCL = PANC (TOPPO's two components, shared leg)
from scratch, seed 1, 23500 it in one run. Same caliber as g26_read.py / g18_table.py (dev big classes none k1..k4 of the 9 blocks
G1W_<KEY>_<blk>, W dep strict cont; tc = mean of the 10 teacher combinations). Points 5000 10000 14500 19000 23499 (key R18PANCL<n>).
Rules (pre-written, stop and report):
  drop: for each point p, any dev big class with value(p) < value(q) - 0.03 for q = one of the two previous read points of this run
        (values rounded to 3 decimals; exactly 0.03 is not a drop) -> exit 3.
  repeat: R18PANCL5000 vs the existing R18PANC4999 (same switches, same seed, first run): any dev class |difference| > 0.05 -> exit 4
        (stop and report before reading anything else). Descriptive otherwise (first measure of same-seed run-to-run noise).
tc is listed, not part of any rule. The final three-way reading against the base is done by the coordinator, not here.
Usage (from gram_innov): g27_read.py [--out f] [--selftest]"""
import json, os, sys
import numpy as np
if "--selftest" not in sys.argv:
    sys.argv_ = sys.argv; sys.argv = [sys.argv[0]]
    exec(open("scripts/cmap/p1_a3d_read.py").read().split("R = {")[0])   # rob, dev, BL, CASES (as g26_read.py)
    sys.argv = sys.argv_
CL = ("none", "k1", "k2", "k3", "k4")
PTS = [5000, 10000, 14500, 19000, 23499]
DROP, WIN, REP = 0.03, 2, 0.05


def ck_ok(f, n):
    return f"model_{n}.pt" in json.load(open(f + ".json")).get("checkpoint", "")


def val(K, n):   # as g26_read.py val()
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


def drops(P, seq):   # as g26_read.py drops()
    out = []
    for i, (p, kp) in enumerate(seq):
        for q, kq in seq[max(0, i - WIN):i]:
            if not P[kp]["dev"] or not P[kq]["dev"]: continue
            for c in CL:
                a, b = round(P[kp]["dev"][c], 3), round(P[kq]["dev"][c], 3)
                if a < round(b - DROP, 3): out.append((p, q, c, a, b))
    return out


def repeat(P, k_new, k_old):
    if not P[k_new]["dev"] or not P[k_old]["dev"]: return None
    return [(c, round(P[k_new]["dev"][c], 3), round(P[k_old]["dev"][c], 3)) for c in CL
            if abs(round(P[k_new]["dev"][c], 3) - round(P[k_old]["dev"][c], 3)) > REP + 1e-9]


def fmt(r):
    return (" ".join(f"{r['dev'][c]:.3f}" for c in CL) if r["dev"] else "dev pending") + " | " + (f"tc {r['tc']:.3f}" if r["tc"] is not None else "tc pending")


def main():
    P = {f"R18PANCL{n}": val(f"R18PANCL{n}", n) for n in PTS}
    P["R18PANC4999"] = val("R18PANC4999", 4999)
    print("== R18PANCL (PANC from scratch, seed 1, 23500 it); dev none k1 k2 k3 k4 | tc; single seed")
    for k in ["R18PANC4999"] + [f"R18PANCL{n}" for n in PTS]: print(f"  {k:14s} {fmt(P[k])}")
    rp = repeat(P, "R18PANCL5000", "R18PANC4999")
    print(f"== repeat rule (R18PANCL5000 vs R18PANC4999, any class |d| > {REP}): " + ("pending" if rp is None else ("REPEAT " + str(rp) if rp else "ok")))
    dr = drops(P, [(n, f"R18PANCL{n}") for n in PTS])
    print(f"== drop rule (any dev class falls by more than {DROP} vs either of the {WIN} previous read points): " + ("DROP " + str(dr) if dr else "none"))
    if "--out" in sys.argv: json.dump(P, open(sys.argv[sys.argv.index("--out") + 1], "w"), indent=1)
    return 4 if rp else (3 if dr else 0)


def selftest():
    mk = lambda v: dict(dev={c: v for c in CL}, tc=v)
    P = {"A": mk(.50), "B": mk(.48), "C": mk(.469), "D": mk(.475), "E": mk(.40), "F": mk(.47), "N": dict(dev=None, tc=None)}
    o1 = drops(P, [(5000, "A"), (10000, "B"), (14500, "C")]) == [(14500, 5000, c, .469, .5) for c in CL]
    o2 = drops(P, [(5000, "A"), (10000, "B"), (14500, "D")]) == []
    o3 = drops(P, [(5000, "A"), (10000, "F")]) == []                      # exactly 0.03: not a drop
    o4 = drops(P, [(5000, "A"), (10000, "B"), (14500, "B"), (19000, "C")]) == []   # 3 points back: ignored
    o5 = drops(P, [(5000, "N"), (10000, "E")]) == []                      # pending point skipped
    o6 = repeat(P, "A", "D") == [] and repeat(P, "A", "E") == [(c, .5, .4) for c in CL] and repeat(P, "N", "A") is None
    P["G"] = mk(.55); o7 = repeat(P, "G", "A") == []                      # exactly 0.05: not a deviation
    r = [o1, o2, o3, o4, o5, o6, o7]; print("selftest", r); return all(r)


if "--selftest" in sys.argv:
    ok = selftest(); print("SELFTEST", "PASS" if ok else "FAIL"); sys.exit(0 if ok else 1)
sys.exit(main())
