"""12-14 coordinator early gate (description only, no rule): R18LS vs R18LSC (CLIP_FIX) at model_1000 / model_2500, dev set (9 blocks,
W cell, dep, strict cont, big classes none / k1..k4; same lines / robots as D1W_BBASEX via p1b_jobs.py dev), plus training-log reward and
episode length (mean over it c +- 5). BBASEX dev listed for scale. Usage (from gram_innov): gate_ls_read.py [1000 2500 ...]"""
import sys
pts = [int(x) for x in sys.argv[1:]] or [1000, 2500]
sys.argv = [sys.argv[0]]
exec(open("scripts/cmap/p1_a3d_read.py").read().split("R = {")[0])
CL = ("none", "k1", "k2", "k3", "k4")


def hv(run, c, key):
    it, s, n = None, 0.0, 0
    for l in open(f"runs/_console/{run}.log", errors="replace"):
        if "Learning iteration" in l:
            try: it = int(l.split("iteration ")[1].split("/")[0])
            except Exception: pass
        elif key in l and it is not None and c - 5 <= it <= c + 5:
            try: s += float(l.split(": ")[1]); n += 1
            except Exception: pass
    return s / n if n else float("nan")


b = dev("BBASEX", 1500)
print("BBASEX dev (dep): " + " ".join(f"{c} {b[c]:.3f}" for c in CL))
for p in pts:
    r = {K: dev(f"{K}{p}", 1500) for K in ("R18LS", "R18LSC")}
    for K in ("R18LS", "R18LSC"):
        run = "go2w_" + K.lower() + "_s1"
        print(f"{K}{p}: " + (" ".join(f"{c} {r[K][c]:.3f}" for c in CL) if r[K] else "dev incomplete")
              + f" | log reward {hv(run, p, 'Mean reward'):.2f} episode length {hv(run, p, 'Mean episode length'):.1f}")
    if r["R18LS"] and r["R18LSC"]:
        print(f"  R18LSC - R18LS @ {p}: " + " ".join(f"{c} {r['R18LSC'][c] - r['R18LS'][c]:+.3f}" for c in CL))
