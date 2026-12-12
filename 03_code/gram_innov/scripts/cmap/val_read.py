"""12-12 §7.56 validity check readout: old result json vs VAL_ rerun (same job line, same checkpoint file) -> results/p0/val_read.json.
Rule (written before the results): a row reproduces if survival and upright-998 each differ by <= 0.02 and normalized return by <= 0.02
(mode full); otherwise "not reproduced"."""
import json, os
OLD = ["TCHw15_S3", "TCHx00_B2", "TCHx10_S3", "S3_RJAm100", "S3_RJMm100", "S3_PLR100", "MIDN_MML5k", "MIDN_MAS5k", "S3_PAN50",
       "MIDN_PAV100", "S3_PHP100"]
R = "results/ca"; out = {}
def g(j):
    m = j["modes"]["full"]
    return dict(surv=m["survival_rate"], up998=m["upright"]["998"], ret=m["norm_return_mean"], ckpt="/".join(j["checkpoint"].split("/")[-2:]))
pairs = [(o, "VAL_" + o) for o in OLD] + [("TCHx00_B2", "VAL_TCHx00_B2c1299")]
for o, v in pairs:
    if not os.path.exists(f"{R}/{v}.json"):
        print(f"{v}: not run yet"); continue
    a, b = g(json.load(open(f"{R}/{o}.json"))), g(json.load(open(f"{R}/{v}.json")))
    ok = all(abs(a[k] - b[k]) <= 0.02 for k in ("surv", "up998", "ret"))
    out[v] = dict(old=a, new=b, reproduced=ok)
    print(f"{v:22s} old surv {a['surv']:.3f} up998 {a['up998']:.3f} ret {a['ret']:.3f} ({a['ckpt']}) | new surv {b['surv']:.3f} "
          f"up998 {b['up998']:.3f} ret {b['ret']:.3f} ({b['ckpt']}) | {'REPRODUCED' if ok else 'NOT reproduced'}")
json.dump(out, open("results/p0/val_read.json", "w"), indent=1)
