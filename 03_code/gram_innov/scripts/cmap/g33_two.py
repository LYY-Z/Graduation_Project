"""12-15 pre-registered two-seed rule (review_T1_and_positioning_B.md 2.1; record 7.76 addendum 4), applied mechanically at 10000.
Arms: LSC = R18LSC10000, R18LSCS210000; PHC = R18PHC9999, R18PHCS29999; MSYM = R18MSYM10000, R18MSYMS210000. Classes k2, k3.
Usage (from gram_innov): python scripts/cmap/g33_two.py [selftest]"""
import sys, math
sys.argv_ = list(sys.argv)
ARMS = {"LSC": ("R18LSC10000", "R18LSCS210000"), "PHC": ("R18PHC9999", "R18PHCS29999"), "MSYM": ("R18MSYM10000", "R18MSYMS210000")}


def rule(v):   # v[arm] = (seed1 dict, seed2 dict)
    out = {}
    for k in ("k2", "k3"):
        m = {a: (v[a][0][k] + v[a][1][k]) / 2 for a in v}
        better = "PHC" if m["PHC"] > m["MSYM"] else "MSYM"
        b2 = m["LSC"] - m[better]
        s = math.sqrt(sum((v[a][0][k] - v[a][1][k]) ** 2 / 2 for a in v) / 3)
        bound = max(0.05, 2 * s)
        cross = [v["LSC"][i][k] - v[better][j][k] for i in (0, 1) for j in (0, 1)]
        out[k] = dict(means=m, better=better, b2=b2, s=s, bound=bound, cross=cross)
    pos = all(out[k]["b2"] > out[k]["bound"] and all(c > 0 for c in out[k]["cross"]) for k in out)
    none_ = all(abs(out[k]["b2"]) <= out[k]["bound"] for k in out)
    neg = any(out[k]["b2"] < -out[k]["bound"] for k in out)
    cls = "positive" if pos else "not a contribution" if none_ else "negative" if neg else "undetermined"
    return out, cls


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "selftest":
        d = lambda k2, k3: dict(k2=k2, k3=k3)
        t = [({"LSC": (d(.84, .54), d(.80, .52)), "PHC": (d(.61, .28), d(.60, .29)), "MSYM": (d(.74, .44), d(.73, .43))}, "positive"),
             ({"LSC": (d(.74, .44), d(.75, .45)), "PHC": (d(.61, .28), d(.60, .29)), "MSYM": (d(.74, .44), d(.73, .43))}, "not a contribution"),
             ({"LSC": (d(.64, .34), d(.65, .35)), "PHC": (d(.61, .28), d(.60, .29)), "MSYM": (d(.74, .44), d(.73, .43))}, "negative"),
             ({"LSC": (d(.84, .54), d(.70, .52)), "PHC": (d(.61, .28), d(.60, .29)), "MSYM": (d(.74, .44), d(.73, .43))}, "undetermined")]
        bad = [i for i, (v, e) in enumerate(t) if rule(v)[1] != e]
        print("selftest", "PASS" if not bad else f"FAIL {bad} {[rule(t[i][0])[1] for i in bad]}"); sys.exit(1 if bad else 0)
    sys.path.insert(0, "scripts/cmap"); from g29_read import dev
    v = {}
    for a, (k1, k2_) in ARMS.items():
        x, y = dev(k1), dev(k2_)
        if x is None or y is None:
            print(f"missing: {a} {k1 if x is None else ''} {k2_ if y is None else ''}"); sys.exit(2)
        v[a] = (x, y); print(f"{a:4s} seed1 {k1:15s} " + " ".join(f"{x[k]:.3f}" for k in x) + f" | seed2 {k2_:15s} " + " ".join(f"{y[k]:.3f}" for k in y))
    out, cls = rule(v)
    for k, r in out.items():
        print(f"{k}: means " + " ".join(f"{a} {m:.3f}" for a, m in r["means"].items()) + f" | better {r['better']} | (b)2 {r['b2']:+.3f} | s {r['s']:.4f} | "
              f"bound max(0.05, 2s) {r['bound']:.3f} | cross (LSC s1-B s1, s1-B s2, s2-B s1, s2-B s2) " + " ".join(f"{c:+.3f}" for c in r["cross"]))
    print("OUTCOME:", cls)
