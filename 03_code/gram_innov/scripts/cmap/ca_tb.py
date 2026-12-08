"""12-09 §7.13 (1) readout: evaluation with the TRAINING termination (W_TERMBASE=1: base contact only) vs the normal eval
termination (base|hip|thigh|head). File TB_<id> (base-only) and <id> (same job, eval termination) in results/ca.
Per group: n; upright under the eval rule (from <id>); under base-only termination: survived 20 s, 'would have fallen by the eval
rule' (hip/thigh/head contact > 1 N at some alive step), and among SURVIVORS: share with hip-or-thigh contact > 10 % of the faulted
time, mean base height / tilt over 8-20 s, tilt at 19.96 s, along-command speed 5-20 s / |command|; upright (= alive and at 19.96 s
tilt < 30 deg and height > 0.25 m, our metric) and upright-and-driving (ca_pbal.py definition) over ALL robots; then the same for the
robots that the eval rule calls fallen but that survive base-only ('eval-fallen survivors').
Usage: ca_tb.py results/ca results/ca/groups_B2.json"""
import json, os, sys
import numpy as np
RD = sys.argv[1]; gcls = np.array(json.load(open(sys.argv[2]))["class"])
ZERO8 = ["4+7+12", "1+8+12", "5+8+9", "1+4+12", "4+5+9", "3+5+9", "4+12+14", "5+6+9"]
B2C = [("none", ["none"]), ("1 dead", ["1_hip", "1_thigh", "1_calf", "1_wheel"]),
       ("2 dead (leg joints)", ["2_sameleg_joints", "2_sameleg_joint+wheel", "2_diagonal", "2_mirrored", "2_sameside"]),
       ("2 wheels", ["2_two_wheels"]), ("3 dead", ["3_random"]), ("4 dead", ["4_random"])]
JOBS = [("MIDA_MID10k", "mid64-10000, set A, fault 5 s", "A"), ("MIDAt0_MID10k", "mid64-10000, set A, fault t=0", "A"),
        ("MIDA_PP", "EXP-P 10k, set A, fault 5 s", "A"), ("B2_PP", "EXP-P 10k, B2, fault 5 s", "B2"),
        ("MID8t0_M8rd", "mid8r final, own 8, t=0", "own"), ("SPR1_t0", "spr_1 (8+9+13), own, t=0", "own"),
        ("SPR5_t0", "spr_5 (5+7+9+11), own, t=0", "own")]


def ld(f):
    p = os.path.join(RD, f + ".npz"); return np.load(p) if os.path.exists(p) else None


def mode(d):
    return "full" if "full_surv" in d.files else [k for k in d.files if k.endswith("_surv") and k.count("_") == 1][0][:-5]


def updrv(d, m):
    upk = [k for k in d.files if k.startswith(m + "_up") and k[len(m) + 3:].isdigit() and int(k[len(m) + 3:]) > 900][0]
    up = d[m + "_surv"].astype(bool) & (d[upk] > 0)
    along = d[m + "_win_prog_5_20"] / np.maximum(d[m + "_win_upfrac"] * 0.02, 1e-6)
    c = np.linalg.norm(d[m + "_cmd"][:, :2], axis=-1)
    return up, up & ((along >= 0.5 * c) | (c < 0.2))


def groups(job, kind, d):
    if kind == "B2":
        g = gcls[d["fgrp"]]; return [(nm, np.isin(g, cl)) for nm, cl in B2C]
    if kind == "A":
        js = json.load(open(os.path.join(RD, "TB_" + job + ".json")))
        names = js["cmap_env"]["W_DMASK"].split(":", 1)[1].split(";")
        z = np.isin(np.array(names)[d["fgrp"]], ZERO8)
        return [("the 8 'zero'", z), ("other 56", ~z)]
    return [("own", np.ones(len(d["fgrp"]), bool))]


f2 = lambda x: f"{x:.2f}" if np.isfinite(x) else "–"
f0 = lambda x: f"{x:.0f}" if np.isfinite(x) else "–"
mn = lambda a: float(a.mean()) if a.size else float("nan")
print("| job | group | n | upright, eval rule | survived, base-only | ever eval-rule contact | survivors: hip/thigh contact >10 % | "
      "survivors: height 8-20 s (m) | survivors: tilt 8-20 s / at 20 s (deg) | survivors: along-cmd speed / cmd | "
      "upright (metric), base-only | upright & driving, base-only | eval-fallen survivors: share of all | their upright | "
      "their contact >10 % | their height / tilt 8-20 s |")
print("|" + "---|" * 16)
for job, title, kind in JOBS:
    d = ld("TB_" + job); d0 = ld(job)
    if d is None:
        print(f"| {title} | (TB_{job} missing) |" + " |" * 14); continue
    m = mode(d); up, drv = updrv(d, m)
    up0 = updrv(d0, mode(d0))[0] if d0 is not None else None
    sv = d[m + "_surv"].astype(bool); ef = d[m + "_tb_tevalfall"] >= 0
    anyc = d[m + "_tb_anyc"]; h = d[m + "_tb_h820"]; tl = d[m + "_tb_tilt820"]; te = d[m + "_tb_tiltend"]
    v = d[m + "_tb_v520"]; c = np.linalg.norm(d[m + "_cmd"][:, :2], axis=-1)
    for gn, s in groups(job, kind, d):
        s2 = s & sv; s3 = s & sv & ef
        vr = v[s2 & (c >= 0.2)] / c[s2 & (c >= 0.2)]
        print(f"| {title} | {gn} | {int(s.sum())} | {f2(mn(up0[s])) if up0 is not None else '–'} | {f2(mn(sv[s]))} | {f2(mn(ef[s]))} | "
              f"{f2(mn(anyc[s2] > 0.1))} | {f2(mn(h[s2]))} | {f0(mn(tl[s2]))} / {f0(mn(te[s2]))} | {f2(mn(vr))} | {f2(mn(up[s]))} | "
              f"{f2(mn(drv[s]))} | {f2(mn(s3[s]))} | {f2(mn(up[s3]))} | {f2(mn(anyc[s3] > 0.1))} | {f2(mn(h[s3]))} / {f0(mn(tl[s3]))} |")
# per-leg contact of the eval-fallen survivors, 8 zero combinations (mid64-10000, t=0 and 5 s)
for job in ("MIDA_MID10k", "MIDAt0_MID10k"):
    d = ld("TB_" + job)
    if d is None:
        continue
    m = mode(d); sv = d[m + "_surv"].astype(bool); ef = d[m + "_tb_tevalfall"] >= 0
    z = groups(job, "A", d)[0][1]; s3 = z & sv & ef
    print(f"\n{job}, 8 'zero', eval-fallen survivors (n={int(s3.sum())}): hip contact fraction FL FR RL RR",
          np.round(d[m + "_tb_hipc"][s3].mean(0), 2).tolist(), "| thigh", np.round(d[m + "_tb_thighc"][s3].mean(0), 2).tolist(),
          "| first eval-rule contact after fault (s), median", f2(float(np.median((d[m + "_tb_tevalfall"][s3] - (0 if 't0' in job else 250)) * 0.02))) if s3.any() else "–")
    names = json.load(open(os.path.join(RD, "TB_" + job + ".json")))["cmap_env"]["W_DMASK"].split(":", 1)[1].split(";")
    nm = np.array(names)[d["fgrp"]]
    print("  per combination (survived base-only / eval-fallen survivors / their mean height, tilt 8-20 s):",
          "; ".join(f"{c}: {mn(sv[nm == c]):.2f} / {mn((sv & ef)[nm == c]):.2f} / {mn(d[m + '_tb_h820'][(nm == c) & sv & ef]):.2f} m, "
                    f"{mn(d[m + '_tb_tilt820'][(nm == c) & sv & ef]):.0f} deg" for c in ZERO8))
