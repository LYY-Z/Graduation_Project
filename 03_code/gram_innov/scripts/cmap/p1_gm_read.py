"""12-12 §7.55.3 Part B readout: results/p0/gm/go2w_gm_<K>_<ck>_r<seed>.json -> per checkpoint (mean and range over the 3 rollout seeds).
Teachers on vs off: actor gradient of the full training loss (value loss does not reach the actor: separate critic) =
g_rl + g_imit (on) vs g_rl (off); |g_rl + g_imit| from the stored norms and cosine: sqrt(|a|^2 + |b|^2 + 2|a||b|cos)."""
import glob, json, math, sys
import numpy as np
R = {}
for f in sorted(glob.glob("results/p0/gm/go2w_gm_*_r*.json")):
    n = f.split("go2w_gm_")[1][:-5]; key, sd = n.rsplit("_r", 1); R.setdefault(key, {})[int(sd)] = json.load(open(f))
ORDER = ["BBASEX_14497", "M1_14500", "M1_15000", "A3D_15000", "A3D_15996", "C1_15996"]
PARTS = ["nofault", "prefault", "post_teacher", "post_other"]
out = {}
for k in ORDER:
    if k not in R: print(k, "missing"); continue
    rs = list(R[k].values()); out[k] = {}
    c = rs[0]["counts"]; tot = sum(c.values())
    print(f"== {k}: seeds {sorted(R[k])}; samples {tot}: " + ", ".join(f"{p} {c[p] / tot:.3f}" for p in PARTS)
          + f"; guided {rs[0]['n_guided']} (= post_teacher {rs[0]['guided_in_post_teacher']}); params identical {all(r['params_identical'] for r in rs)}; "
          f"max|r-1| {max(r['max_abs_ratio_minus_1'] for r in rs):.1e}; imit loss {np.mean([r['imit_loss'] for r in rs]):.3f}")
    for g in ("all", "trunk", "head", "log_std"):
        G = [r["groups"][g] for r in rs]
        f = lambda fn: (np.mean([fn(x) for x in G]), min(fn(x) for x in G), max(fn(x) for x in G))
        nr = {p: f(lambda x, p=p: x["norms"][p]) for p in ["imit", "rl"] + PARTS}
        cs = {p: f(lambda x, p=p: x["cos_imit"][p]) for p in ["rl"] + PARTS}
        on = f(lambda x: math.sqrt(max(0.0, x["norms"]["rl"] ** 2 + x["norms"]["imit"] ** 2 + 2 * x["norms"]["rl"] * x["norms"]["imit"] * (x["cos_imit"]["rl"] if not math.isnan(x["cos_imit"]["rl"]) else 0.0))))
        out[k][g] = dict(norms=nr, cos=cs, on=on, sumcheck=max(x["sum_parts_minus_rl"] for x in G))
        fm = lambda t: f"{t[0]:.4g} [{t[1]:.3g},{t[2]:.3g}]"
        print(f"  {g:7s} |g_imit| {fm(nr['imit'])} |g_rl| {fm(nr['rl'])} | full-loss actor grad: teachers on {fm(on)} off {fm(nr['rl'])} | "
              f"cos(imit, rl) {fm(cs['rl'])} | " + " ".join(f"{p}: |g| {nr[p][0]:.3g} cos {cs[p][0]:+.3f}" for p in PARTS) + f" | parts-sum check {out[k][g]['sumcheck']:.1e}")
if len(sys.argv) > 2: json.dump(out, open(sys.argv[2], "w"), indent=1, default=float)
