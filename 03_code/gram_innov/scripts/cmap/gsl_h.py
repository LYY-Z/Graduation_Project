# -*- coding: utf-8 -*-
"""12-11 §7.47.0 C3d: GSL (Jia et al. 2022) generalist plateau criterion H on a run's TensorBoard return curve.
Paper §5.2: smooth the per-epoch returns with a 1D Gaussian filter, then H(t) = 1 iff R_t + delta >= R_t' for all t' in t+1..t+W
("the smoothed return at a certain epoch is approximately higher than (more than a margin) all smoothed returns in the future W
epochs"); App. B: the first and last 15 % of training are not considered; the first t with H(t) = 1 is the plateau point.
Returns are min-max normalised over the smoothed curve so delta is on a 0..1 scale like Meta-World's success rate (our choice).
Usage: gsl_h.py <run_dir> [tag]"""
import glob, sys
import numpy as np
from scipy.ndimage import gaussian_filter1d
from tensorboard.backend.event_processing.event_accumulator import EventAccumulator


def load(run, tag):
    best = None
    for f in sorted(glob.glob(run + "/events.out.tfevents.*")):
        ea = EventAccumulator(f, size_guidance={"scalars": 0}); ea.Reload()
        if tag in ea.Tags()["scalars"]:
            ev = ea.Scalars(tag)
            best = {**(best or {}), **{e.step: e.value for e in ev}}
    s = sorted(best); return np.array(s), np.array([best[k] for k in s])


def first_h(R, W, delta, lo, hi):
    for t in range(lo, min(hi, len(R) - W)):
        if np.all(R[t] + delta >= R[t + 1:t + 1 + W]):
            return t
    return None


if __name__ == "__main__":
    run = sys.argv[1]; tag = sys.argv[2] if len(sys.argv) > 2 else "Train/mean_reward"
    it, r = load(run, tag); n = len(r)
    print(f"{run}: tag {tag}, {n} points, it {it[0]}..{it[-1]}, raw first/last {r[0]:.2f}/{r[-1]:.2f}")
    lo, hi = int(0.15 * n), int(0.85 * n)
    # (kernel sigma in epochs, W, delta) — Meta-World literal; Procgen and ManiSkill scaled to our 10000 its by fraction of their training
    for name, k, W, d in (("Meta-World literal (kernel 10, W 10, delta 0.01)", 10, 10, 0.01),
                          ("Procgen-proportional (kernel 3.3 %, W 9.8 %, delta 0.03)", int(0.033 * n), int(0.098 * n), 0.03),
                          ("Meta-World-proportional (kernel 5 %, W 5 %, delta 0.01)", int(0.05 * n), int(0.05 * n), 0.01)):
        R = gaussian_filter1d(r.astype(float), sigma=k / 4.0, truncate=2.0)   # kernel size k ~ +-2 sigma
        Rn = (R - R.min()) / max(R.max() - R.min(), 1e-9)
        t = first_h(Rn, W, d, lo, hi)
        print(f"  {name}: first H=1 at it {it[t] if t is not None else 'none'} (searched it {it[lo]}..{it[min(hi, n - 1)]}); "
              f"smoothed normalised return there {Rn[t] if t is not None else float('nan'):.3f}; at it 9999-ish {Rn[-1]:.3f}")
