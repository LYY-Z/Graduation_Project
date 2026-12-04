"""Summarise hardlock runs (12-04): return/survival by faulted joint kind and faulted-joint deviation |q-q0| (survivors).
Usage: python w_hlsumm.py <result.json/.npz prefix> ..."""
import json
import sys

import numpy as np

for pre in sys.argv[1:]:
    js = json.load(open(pre + ".json")); z = np.load(pre + ".npz")
    kt = np.array(js["kind"])[z["fact"]]
    print(f"== {pre} fault={js['fault']} set={js['set']} onset={js['onset']} n={js['num_envs']}")
    for mode, m in js["modes"].items():
        s = z[mode + "_surv"] > 0.5; dm = z[mode + "_fj_dev_max"]; dmean = z[mode + "_fj_dev"]
        print(f" [{mode}] all ret={m['norm_return_mean']:.3f} surv={m['survival_rate']:.3f} post={m['post_return_mean']:.3f}")
        for k in ["hip", "thigh", "calf", "wheel"]:
            if k not in m.get("by_kind", {}):
                continue
            b = m["by_kind"][k]; sel = (kt == k) & s
            print(f"   {k:5s} ret={b['ret']:.3f} surv={b['surv']:.3f} post={b['post']:.3f} | dev survivors: mean {dmean[sel].mean():.4f} "
                  f"max-p50 {np.median(dm[sel]):.4f} max-p95 {np.percentile(dm[sel], 95):.4f} max-max {dm[sel].max():.4f} | "
                  f"all envs max-p95 {np.percentile(dm[kt == k], 95):.4f} share(max>0.02) {np.mean(dm[sel] > 0.02):.3f}")
