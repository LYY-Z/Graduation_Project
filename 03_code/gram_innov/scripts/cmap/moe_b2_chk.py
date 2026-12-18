"""12-13 S7.70 item 5: consistency check of source.ca_eval_moe against the old moe_eval.py on the old line MOE200_B2.
Same definitions as final_read.py (12-11, the script behind the recorded MOE200 numbers): mode moe; upright = surv * up998 > 0.5;
driving = upright and (along >= 0.5 |cmd| or |cmd| < 0.2); classes = groups_B2.json "class"[fgrp]; tracking = moe_sum_trk_orig / 22.5
over class none. Tolerance per quantity = 1.96 * sqrt(2) * SE (difference of two independent single-seed estimates, ~95 %),
SE = sqrt(p (1 - p) / n) for rates and sd / sqrt(n) for tracking. Also reports per-env identity of the raw arrays.
Usage (from gram_innov): python moe_b2_chk.py [old_key] [new_key]"""
import json, sys
import numpy as np
old_k = sys.argv[1] if len(sys.argv) > 1 else "MOE200_B2"; new_k = sys.argv[2] if len(sys.argv) > 2 else "MOEW_MOE200_B2CHK"
cls = np.array(json.load(open("results/ca/groups_B2.json"))["class"])
m = "moe"


def pr(d):
    upk = [k for k in d.files if k.startswith(m + "_up") and k[len(m) + 3:].isdigit() and int(k[len(m) + 3:]) > 900][0]
    up = (d[m + "_surv"] * d[upk]) > 0.5
    along = d[m + "_win_prog_5_20"] / np.maximum(d[m + "_win_upfrac"] * 0.02, 1e-6)
    ck = m + "_cmd" if m + "_cmd" in d.files else m + "_cmd_onset"
    c = np.linalg.norm(d[ck][:, :2], axis=-1)
    return up, up & ((along >= 0.5 * c) | (c < 0.2))


O, N = np.load(f"results/ca/{old_k}.npz"), np.load(f"results/ca/{new_k}.npz")
print("same fgrp", bool((O["fgrp"] == N["fgrp"]).all()), "| same fmask", bool((O["fmask"] == N["fmask"]).all()))
for k in ("moe_surv", "moe_up998", "moe_ret", "moe_sum_trk_orig", "moe_steps", "moe_cmd"):
    a, b = O[k].astype(float), N[k].astype(float)
    print(f"  {k}: per-env identical {bool(np.array_equal(a, b))} | max |diff| {np.abs(a - b).max():.3e} | envs differing {(np.abs(a - b) > 0).reshape(len(a), -1).any(1).mean():.4f}")
uo, do_ = pr(O); un, dn = pr(N); c = cls[O["fgrp"]]
rows = []; mx = 0.0; out_tol = []
for cc in sorted(set(c.tolist())):
    s = c == cc; n = int(s.sum())
    for nm, a, b in (("upright", uo, un), ("driving", do_, dn)):
        p = 0.5 * (a[s].mean() + b[s].mean()); tol = 1.96 * np.sqrt(2 * p * (1 - p) / n); d = b[s].mean() - a[s].mean()
        rows.append((cc, nm, n, a[s].mean(), b[s].mean(), d, tol)); mx = max(mx, abs(d))
        if abs(d) > tol: out_tol.append((cc, nm))
t_o = O[m + "_sum_trk_orig"].astype(float)[c == "none"] / 22.5; t_n = N[m + "_sum_trk_orig"].astype(float)[c == "none"] / 22.5
tt = 1.96 * np.sqrt(2) * np.std(np.concatenate([t_o, t_n])) / np.sqrt(len(t_o))
rows.append(("none", "tracking", len(t_o), t_o.mean(), t_n.mean(), t_n.mean() - t_o.mean(), tt))
if abs(t_n.mean() - t_o.mean()) > tt: out_tol.append(("none", "tracking"))
# big classes as in the record (bad3 = 3_random, bad4 = 4_random)
for cc in ("3_random", "4_random"):
    s = c == cc; print(f"record check {cc}: old upright {uo[s].mean():.3f} new {un[s].mean():.3f}")
print(f"record check none tracking: old {t_o.mean():.3f} new {t_n.mean():.3f}")
print("| class | quantity | n | old | new | new-old | tol |"); print("|---|---|---|---|---|---|---|")
for r in rows:
    print(f"| {r[0]} | {r[1]} | {r[2]} | {r[3]:.3f} | {r[4]:.3f} | {r[5]:+.4f} | {r[6]:.3f} |")
print(f"max |diff| over class rates {mx:.4f}; outside tolerance: {out_tol if out_tol else 'none'}")
jo, jn = json.load(open(f"results/ca/{old_k}.json")), json.load(open(f"results/ca/{new_k}.json"))
ce_o = {k: v for k, v in jo["cmap_env"].items() if k not in ("W_OUT",)}; ce_n = {k: v for k, v in jn["cmap_env"].items() if k not in ("W_OUT",)}
print("cmap_env equal except W_OUT:", ce_o == ce_n, "| only old", sorted(set(ce_o) - set(ce_n)), "| only new", sorted(set(ce_n) - set(ce_o)),
      "| differing", [k for k in ce_o if k in ce_n and ce_o[k] != ce_n[k]])
print("new json moe_env", jn.get("moe_env"), "| moe_input", jn.get("moe_input", "")[:60])
for k in ("norm_return_mean", "survival_rate", "post_return_mean"):
    print(f"json modes.moe.{k}: old {jo['modes']['moe'][k]} new {jn['modes']['moe'][k]}")
gate = (not out_tol) and ce_o == ce_n and bool((O["fgrp"] == N["fgrp"]).all())
print("GATE", "PASS" if gate else "FAIL", "(all class rates and tracking within tolerance, same cmap_env, same groups)")
sys.exit(0 if gate else 1)
