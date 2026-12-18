"""12-13 §7.60 S3 readout (master plan v3 branch-B supplement item 11 + "复审后补定" + coordinator 07:4x; rules written before the results).
8 single-combination specialists (classes drawn before S1, results/p0/s3_draw.json), 1500 its from bbasex 14497 (no L90 branch: S1 gave
1500). Own combination (representative; mirror listed) W dep strict cont, 1000 robots, MIRPAIR: S3W_<combo>_S3C<combo> (model_15996) vs
the base S3W_<combo>_BBASEX (model_14497). Count of classes with specialist - base >= 0.15: >= 6 / 8 -> "ceiling generally high";
<= 3 / 8 -> "ceiling not general"; otherwise reported as is. Usage (from gram_innov): s3_read.py [--out results/p0/s3_read.json]"""
import json, os, sys
sys.argv_ = sys.argv; sys.argv = [sys.argv[0]]
exec(open("scripts/cmap/p1_a3d_read.py").read().split("def tc(")[0])   # rob()
sys.argv = sys.argv_
D = json.load(open("results/p0/s3_draw.json"))
def om(f, ck):
    p = f"results/ca/{f}"
    if not os.path.exists(p + ".json"): return None
    assert f"model_{ck}.pt" in json.load(open(p + ".json"))["checkpoint"], f
    cont, g = rob(p); return float(cont[g == 0].mean()), float(cont[g == 1].mean())
out = {"rules": __doc__, "rows": []}; n = 0; miss = []
for k in ("k3", "k4"):
    for d in D[k]["drawn"]:
        c = d["rep"].replace("+", "p"); b, s = om(f"S3W_{c}_BBASEX", 14497), om(f"S3W_{c}_S3C{c}", 15996)
        if not (b and s): miss.append(d["rep"]); continue
        gap = s[0] - b[0]; n += gap >= 0.15
        out["rows"].append(dict(combo=d["rep"], k=k, group=d["group"], base_own=b[0], base_mirror=b[1], spec_own=s[0], spec_mirror=s[1], gap=gap,
                                draw_base_cont_dev=d["base_cont"]))
        print(f"{k} {d['rep']:11s} {d['group']:12s} base {b[0]:.3f}/{b[1]:.3f} specialist {s[0]:.3f}/{s[1]:.3f} gap {gap:+.3f}{'  >= 0.15' if gap >= 0.15 else ''}")
if miss: print("missing:", miss)
else:
    r = "ceiling generally high" if n >= 6 else "ceiling not general" if n <= 3 else "in between (reported as is)"
    out.update(n_ge_015=int(n), reading=r); print(f"{n} / 8 with gap >= 0.15 -> {r}")
if len(sys.argv) > 2 and sys.argv[1] == "--out":
    json.dump(out, open(sys.argv[2], "w"), indent=1)
