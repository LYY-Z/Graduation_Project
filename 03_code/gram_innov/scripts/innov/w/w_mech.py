"""Mechanism check (12-04): does the GRF on a leg with a dead thigh/knee motor pass through the dead joint axis,
and does that leg's wheel supply the traction (tau ~ Fx * r)?  Reads <result>.json/.npz written by w_eval.py with W_MECH=1.
Usage: python w_mech.py <prefix> [mode]   (prefix without .json/.npz)"""
import json
import sys

import numpy as np

L1, L2, R = 0.213, 0.2264, 0.086   # URDF: thigh joint->knee, knee->wheel axle, wheel radius (go2w_description.urdf)
pre = sys.argv[1]; mode = sys.argv[2] if len(sys.argv) > 2 else "gram"
js = json.load(open(pre + ".json")); z = np.load(pre + ".npz")
names, kind = js["actuators"], js["kind"]
fact = z["fact"]; aleg = z["act_leg"]; surv = z[mode + "_surv"] > 0.5
m = {k[len(mode) + 3:]: z[k] for k in z.files if k.startswith(mode + "_m_")}
c = m["c"]; ok = c > 50                       # (n,4) contact steps
def mean(k): return np.where(ok, m[k] / np.maximum(c, 1), np.nan)
rm, pt, pc = mean("rm"), mean("pt"), mean("pc")
miss_t, miss_c, rabs = mean("miss_t"), mean("miss_c"), mean("rabs")
tau, fxr = mean("tau"), mean("fxr")
def wcorr(a, b, ab, a2, b2):                  # within-env (over time) correlation from sums
    ma, mb = m[a] / np.maximum(c, 1), m[b] / np.maximum(c, 1)
    cov = m[ab] / np.maximum(c, 1) - ma * mb
    va = m[a2] / np.maximum(c, 1) - ma ** 2; vb = m[b2] / np.maximum(c, 1) - mb ** 2
    return np.where(ok, cov / np.sqrt(np.maximum(va * vb, 1e-12)), np.nan)
wc_t = wcorr("rm", "pt", "rm_pt", "rm2", "pt2"); wc_c = wcorr("rm", "pc", "rm_pc", "rm2", "pc2")
wc_w = wcorr("tau", "fxr", "tau_fxr", "tau2", "fxr2")
n = len(fact); fk = np.array(kind)[fact]; fl = aleg[fact]
nl = sum(1 for k in kind if k != "wheel")
jp = z[mode + "_jpos"]
def f(x): return "nan" if x is None or not np.isfinite(x) else f"{x:+.3f}"
def stats(meas, pred, sel, lab):
    a, b = meas[sel], pred[sel]; g = np.isfinite(a) & np.isfinite(b); a, b = a[g], b[g]
    if len(a) < 3:
        print(f"  {lab}: n={len(a)}"); return
    r = np.corrcoef(a, b)[0, 1]
    print(f"  {lab}: n={len(a)} meas={a.mean():+.3f}±{a.std():.3f} pred={b.mean():+.3f}±{b.std():.3f} "
          f"err(meas-pred)={np.mean(a - b):+.3f} MAE={np.mean(np.abs(a - b)):.3f} r_env={r:+.3f}")

print(f"== {pre} [{mode}] n={n} surv={surv.mean():.3f}")
if "g_n" in m:   # sign check: sum of foot Fx (heading frame) vs forward acceleration of the base
    gn = m["g_n"].sum(); sx, ax = m["g_sfx"].sum() / gn, m["g_ax"].sum() / gn
    cov = m["g_sfx_ax"].sum() / gn - sx * ax; vx = m["g_sfx2"].sum() / gn - sx ** 2; va = m["g_ax2"].sum() / gn - ax ** 2
    print(f"sign check (pooled steps): corr(sum Fx, a_x)={cov / np.sqrt(vx * va):+.3f}, slope={cov / va:+.2f} kg (robot mass ~ slope if sign right)")
if js["fault"] == "none":
    sel = ok & surv[:, None]
    print(f" [all legs, no fault] implied mu |Fx|/Fz mean {np.nanmean(rabs[sel]):.3f} p50 {np.nanmedian(rabs[sel]):.3f} p90 {np.nanpercentile(rabs[sel], 90):.3f}"
          f" |Fh|/Fz mean {np.nanmean(mean('rhor')[sel]):.3f}; miss thigh {np.nanmean(miss_t[sel]):.4f} knee {np.nanmean(miss_c[sel]):.4f}")
    stats(tau, fxr, sel, "wheel tau vs Fx*r [Nm]    "); print(f"  wheel tau vs Fx*r within-env corr p50 {np.nanmedian(wc_w[sel]):+.3f}")
    fr = {k[7:]: np.nansum(m[k][sel]) / np.nansum(c[sel]) for k in m if k.startswith("rabs_gt")}
    print("  share of contact steps with |Fx|/Fz > thr:", {k: round(v, 3) for k, v in fr.items()})
    sys.exit()
for K in ["thigh", "calf", "hip"]:
    E = np.where(fk == K)[0]
    if len(E) == 0:
        continue
    L = fl[E]; rows = (E, L)
    print(f"-- dead {K}: envs={len(E)} surv={surv[E].mean():.3f}")
    fsel = np.zeros_like(ok); fsel[rows] = True           # faulted-leg entries
    hsel = np.zeros_like(ok); hsel[E] = True; hsel[rows] = False  # healthy legs of the same envs
    for lab, sel in [("faulted leg", fsel), ("healthy legs (same envs)", hsel)]:
        sel = sel & surv[:, None]
        print(f" [{lab}]")
        stats(rm, pt, sel, "Fx/Fz vs pred(thigh axis)")
        stats(rm, pc, sel, "Fx/Fz vs pred(knee axis)  ")
        print(f"  line-of-action miss distance [m]: thigh {np.nanmean(miss_t[sel]):.4f} (p50 {np.nanmedian(miss_t[sel]):.4f}), "
              f"knee {np.nanmean(miss_c[sel]):.4f} (p50 {np.nanmedian(miss_c[sel]):.4f})")
        print(f"  within-env time corr Fx/Fz vs pred: thigh p50 {np.nanmedian(wc_t[sel]):+.3f}, knee p50 {np.nanmedian(wc_c[sel]):+.3f}")
        stats(tau, fxr, sel, "wheel tau vs Fx*r [Nm]    ")
        print(f"  wheel tau vs Fx*r within-env corr p50 {np.nanmedian(wc_w[sel]):+.3f}")
        print(f"  implied mu |Fx|/Fz: mean {np.nanmean(rabs[sel]):.3f} p50 {np.nanmedian(rabs[sel]):.3f} p90 {np.nanpercentile(rabs[sel], 90):.3f}"
              f"  |Fh|/Fz mean {np.nanmean(mean('rhor')[sel]):.3f}")
        fr = {k[7:]: np.nansum(m[k][sel]) / np.nansum(c[sel]) for k in m if k.startswith("rabs_gt")}
        print("  share of contact steps with |Fx|/Fz > thr:", {k: round(v, 3) for k, v in fr.items()})
        fz_load = (m["fz"][sel] / np.maximum(z[mode + "_steps"][:, None].repeat(4, 1)[sel], 1))
        print(f"  mean Fz (all steps) {fz_load.mean():.1f} N, contact share {np.nanmean((c / np.maximum(z[mode + '_steps'][:, None], 1))[sel]):.3f}")
    # URDF FK cross-check on the faulted leg (mean joint angles, base pitch ignored)
    th = jp[E, [names.index(f"{['FL','FR','RL','RR'][l]}_thigh_joint") for l in L]]
    ca = jp[E, [names.index(f"{['FL','FR','RL','RR'][l]}_calf_joint") for l in L]]
    wx = -L1 * np.sin(th) - L2 * np.sin(th + ca); wz = -L1 * np.cos(th) - L2 * np.cos(th + ca)
    px, pz = wx, wz - R
    kx, kz = -L1 * np.sin(th), -L1 * np.cos(th)
    s = surv[E]
    print(f"  URDF FK (mean angles, no pitch): thigh {th[s].mean():+.3f} calf {ca[s].mean():+.3f} rad; pred thigh-axis ratio {np.mean(px[s] / pz[s]):+.3f}, "
          f"knee-axis ratio {np.mean((kx[s] - px[s]) / (kz[s] - pz[s])):+.3f}; in-sim mean pred thigh {np.nanmean(pt[E, L][s]):+.3f} knee {np.nanmean(pc[E, L][s]):+.3f}")
