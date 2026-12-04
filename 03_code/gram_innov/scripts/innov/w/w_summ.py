"""Summarise w_eval outputs: python w_summ.py <results/w/NAME> [mode]  -> tables of return/survival by faulted-joint kind and behaviour."""
import glob, json, os, sys
import numpy as np
d = sys.argv[1]; mode = sys.argv[2] if len(sys.argv) > 2 else "gram"
def row(tag):
    j = json.load(open(f"{d}/{tag}.json")); z = np.load(f"{d}/{tag}.npz")
    kind = np.array(j["kind"]); fact = z["fact"]; leg = z["act_leg"][fact]; k = kind[fact]
    has_w = (mode + "_wheel_speed") in z and z[mode + "_wheel_speed"].shape[1] == 4
    out = []
    groups = ["all"] if j["fault"] == "none" else sorted(set(k))
    for g in groups:
        m = np.ones(len(fact), bool) if g == "all" else (k == g)
        fz = z[mode + "_foot_fz"][m]; du = z[mode + "_foot_duty"][m]; L = leg[m]; ar = np.arange(m.sum())
        share = fz[ar, L] / fz.sum(1).clip(1e-6)
        r = {"tag": tag, "kind": g, "ret": z[mode + "_ret"][m].mean(), "surv": z[mode + "_surv"][m].mean(),
             "zero": z["zero_ret"][m].mean() if "zero_ret" in z else np.nan, "full": z["full_ret"][m].mean() if "full_ret" in z else np.nan,
             "h": z[mode + "_height"][m].mean(), "tilt": z[mode + "_tilt"][m].mean(), "verr": z[mode + "_vel_err"][m].mean(),
             "share": share.mean() if g != "all" else 0.25, "duty": du[ar, L].mean() if g != "all" else du.mean(),
             "duty_oth": ((du.sum(1) - du[ar, L]) / 3).mean() if g != "all" else du.mean()}
        if has_w:
            ws = z[mode + "_wheel_speed"][m]; wt = z[mode + "_wheel_tau"][m]
            r["ws"] = ws[ar, L].mean() if g != "all" else ws.mean(); r["ws_oth"] = ((ws.sum(1) - ws[ar, L]) / 3).mean() if g != "all" else ws.mean()
            r["wt_oth"] = ((wt.sum(1) - wt[ar, L]) / 3).mean() if g != "all" else wt.mean()
        out.append(r)
    return out
tags = [os.path.basename(f)[:-5] for f in sorted(glob.glob(f"{d}/*.json"), key=os.path.getmtime)]
cols = ["tag", "kind", "ret", "surv", "zero", "full", "h", "tilt", "verr", "share", "duty", "duty_oth", "ws", "ws_oth", "wt_oth"]
print("| " + " | ".join(cols) + " |"); print("|" + "---|" * len(cols))
for t in tags:
    for r in row(t):
        print("| " + " | ".join((f"{r[c]:.3f}" if isinstance(r.get(c), (float, np.floating)) else str(r.get(c, ""))) for c in cols) + " |")
