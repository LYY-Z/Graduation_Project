"""Compare policy.py with reference actions computed by the original training code (server/export_ref.py).
usage: python check_policy.py <weights_dir>"""
import os
import sys

import numpy as np

from policy import NETS, Policy

worst = 0.0
for seed in range(1, 6):
    for net in NETS:
        f = os.path.join(sys.argv[1], f"{net}_s{seed}.npz")
        if not os.path.exists(f):
            continue
        z = np.load(f)
        a = Policy(net, f)(z["ref_obs"], z["ref_ctx"])
        d = np.abs(a - z["ref_act"])
        worst = max(worst, float(d.max()))
        print(f"{net} seed {seed}: N={a.shape[0]} max|diff|={d.max():.3e} mean|diff|={d.mean():.3e} "
              f"ref |a| median={np.median(np.abs(z['ref_act'])):.2f} clipped={np.mean(np.abs(z['ref_act']) >= 20):.4f}")
print(f"worst max|diff| = {worst:.3e}")
