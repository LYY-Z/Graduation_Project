# -*- coding: utf-8 -*-
"""12-11 S7.50 readout of the torque-residual detector (results/ca/DET*). Usage: ca_det.py RD [cal|grid|loop|fa|all]
Definitions as ca_tch.py: upright = surv * up998 > 0.5; driving = upright and (along-command speed >= 0.5 |cmd| or |cmd| < 0.2);
tracking = sum_trk_orig / 22.5 over the B2 no-fault groups; front legs = mean of the FL and FR groups of D720.
Files: DETGNF_<M>_s<seed> (no-fault, DetGrid, passive), DETG_<M>_<S> (fault sets, DetGrid, passive: policy reads the true context),
DETN5_<M>_<S> (pre-specified cell W5 / 5 % / proj / align 0, noise 5 % lag 2; modes det and deto = oracle flags + nominal healthy),
DETC5_ / DETC0_<M>_<S> (chosen cell, noise 5 % lag 2 / none), DETFA_<M> (full vs fa), DETCAL_* (first rule abs W3 1 N m, self-check).
Ground truth: <S>_PHS100 / TCHg15_<S> (mode full). Identifier E2: TGX3_<S> (mode xc, TCHg15 only)."""
import glob, json, os, sys

import numpy as np

DT = 0.02; ONSET = 250
C = [("1 dead", ["1_hip", "1_thigh", "1_calf", "1_wheel"]),
     ("2 dead (leg joints)", ["2_sameleg_joints", "2_sameleg_joint+wheel", "2_diagonal", "2_mirrored", "2_sameside"]),
     ("2 wheels", ["2_two_wheels"]), ("3 dead", ["3_random"]), ("4 dead", ["4_random"])]
S3 = [("S3 whole leg", [1, 2, 3, 4]), ("S3 a FL th+kn", [5]), ("S3 b FL kn+wh", [9]), ("S3 c", [10]), ("S3 d", [11]),
      ("S3 f", [12]), ("S3 g 4 dead", [13])]
RULE = [c for c, _ in C] + ["front legs b", "front legs a"]
MODELS = ["PHS100", "TCHg15"]
GT = {"PHS100": "{s}_PHS100", "TCHg15": "TCHg15_{s}"}
VARS = [("GT flags", lambda m, s: GT[m].format(s=s), "full"),
        ("chosen cell, noise 5 % lag 2", lambda m, s: f"DETC5_{m}_{s}", "det"),
        ("chosen cell, no noise", lambda m, s: f"DETC0_{m}_{s}", "det"),
        ("pre-specified W5 5 % proj align 0, noise 5 % lag 2", lambda m, s: f"DETN5_{m}_{s}", "det"),
        ("oracle flags, healthy nominal", lambda m, s: f"DETN5_{m}_{s}", "deto"),
        ("identifier E2 (TGX3)", lambda m, s: f"TGX3_{s}" if m == "TCHg15" else None, "xc")]


def ld(RD, f):
    p = os.path.join(RD, f + ".npz") if f else ""
    return np.load(p) if f and os.path.exists(p) else None


def outcome(d, m):
    upk = [k for k in d.files if k.startswith(m + "_up") and k[len(m) + 3:].isdigit() and int(k[len(m) + 3:]) > 900][0]
    up = (d[m + "_surv"] * d[upk]) > 0.5
    along = d[m + "_win_prog_5_20"] / np.maximum(d[m + "_win_upfrac"] * 0.02, 1e-6)
    c = np.linalg.norm(d[m + "_cmd"][:, :2], axis=-1)
    return up, up & ((along >= 0.5 * c) | (c < 0.2))


def classes_of(d, s, gcls):
    g = d["fgrp"]; out = {}
    if s == "B2":
        gc = gcls[g]
        for nm, cl in C:
            out[nm] = np.isin(gc, cl)
        out["no-fault"] = gc == "none"
    elif s in ("D720b", "D720a"):
        out["front legs " + s[-1]] = (g == 0, g == 1)
    else:
        for nm, gs in S3:
            out[nm] = np.isin(g, gs)
    return out


def rate(x, sel):
    return np.mean([x[s].mean() for s in sel]) if isinstance(sel, tuple) else x[sel].mean()


def loop(RD, gcls):
    tab = {}; files = {}
    for mk in MODELS:
        for vn, fn, mode in VARS:
            r = {}; fl = []
            for s in ("B2", "D720b", "D720a", "S3"):
                f = fn(mk, s); d = ld(RD, f)
                if d is None or mode + "_surv" not in d.files:
                    continue
                fl.append(f + (f" [{mode}]" if mode != "full" else "")); up, drv = outcome(d, mode)
                for nm, sel in classes_of(d, s, gcls).items():
                    if nm == "no-fault":
                        r["no-fault tracking"] = ((d[mode + "_sum_trk_orig"].astype(float) / 22.5)[sel].mean(), None)
                        r["no-fault upright"] = (up[sel].mean(), drv[sel].mean())
                    else:
                        r[nm] = (rate(up, sel), rate(drv, sel))
            if r:
                tab[(mk, vn)] = r; files[(mk, vn)] = fl
    classes = RULE + ["no-fault upright", "no-fault tracking"] + [c for c, _ in S3]
    for mk in MODELS:
        vs = [vn for vn, _, _ in VARS if (mk, vn) in tab]
        print(f"\n#### {mk}: upright / upright-and-driving (upright difference to GT flags)\n")
        print("| class | " + " | ".join(vs) + " |"); print("|---|" + "---|" * len(vs))
        for c in classes:
            cells = []
            for vn in vs:
                r = tab[(mk, vn)].get(c); g = tab.get((mk, "GT flags"), {}).get(c)
                if r is None:
                    cells.append("–"); continue
                dd = f" ({r[0] - g[0]:+.3f})" if (g is not None and vn != "GT flags") else ""
                cells.append(f"{r[0]:.3f}" + (f" / {r[1]:.3f}" if r[1] is not None else "") + dd)
            print(f"| {c} | " + " | ".join(cells) + " |")
        for vn in vs:
            print(f"- {vn}: {', '.join(files[(mk, vn)])}")
    print("\n#### rule (judged at noise 5 % lag 2): every class of B2 1 / 2 / 2 wheels / 3 / 4 dead and front legs b / a within 0.03 of GT flags (upright)\n")
    for vn in ("chosen cell, noise 5 % lag 2", "chosen cell, no noise", "pre-specified W5 5 % proj align 0, noise 5 % lag 2", "oracle flags, healthy nominal"):
        for mk in MODELS:
            if (mk, vn) not in tab or (mk, "GT flags") not in tab:
                continue
            dr = {c: tab[(mk, vn)][c][0] - tab[(mk, "GT flags")][c][0] for c in RULE if c in tab[(mk, vn)]}
            bad = {c: round(v, 3) for c, v in dr.items() if v < -0.03}
            v_ = "detector usable as is" if (not bad and len(dr) == len(RULE)) else f"drops > 0.03 in {len(bad)} of {len(dr)} classes"
            print(f"- {mk}, {vn}: {v_} | differences {json.dumps({c: round(v, 3) for c, v in dr.items()})}")
    # closed-loop detection statistics and attribution (det vs deto in the same DETN5 run = same robots, same context draws)
    for tag, pat in (("chosen cell, noise 5 % lag 2", "DETC5"), ("chosen cell, no noise", "DETC0"), ("pre-specified cell, noise 5 % lag 2", "DETN5")):
        fs = sorted(glob.glob(os.path.join(RD, pat + "_*.npz")))
        if not fs:
            continue
        print(f"\n#### closed loop, {tag}: detector output ({', '.join(os.path.basename(f)[:-4] for f in fs)})\n")
        ffl = ffw = 0; hrs = 0.0; nfr = 0; nfr_ff = 0; recs = []
        for f in fs:
            d = np.load(f); tf = d["det_det_tflag"]; M = d["fmask"].astype(bool); sv = d["det_surv"] > 0.5
            hrs += d["det_det_alive_steps"].sum() * DT / 3600
            ff = (tf >= 0) & ~M; ffl += int(ff[:, :12].sum()); ffw += int(ff[:, 12:].sum())
            nf = ~M.any(1); nfr += int(nf.sum()); nfr_ff += int(ff[nf].any(1).sum())
            for i, a in zip(*np.nonzero(M)):
                t = tf[i, a]
                st = "pre" if 0 <= t < ONSET else "det" if t >= ONSET else ("miss_end" if sv[i] else "fell_first")
                recs.append((d["det_det_dem_pre"][i, a], a >= 12, (t + 1 - ONSET) * DT if t >= ONSET else np.nan, st))
        print(f"false flags on healthy motors: leg joints {ffl}, wheels {ffw} in {hrs:.1f} robot-hours ({(ffl + ffw) / hrs:.1f} per robot-hour);"
              f" robots without a real fault that got a false flag: {nfr_ff} / {nfr}\n")
        det_table(recs)
        if pat in ("DETN5", "DETC5"):
            print("\nattribution (same run, det vs deto): robots upright with oracle flags but not with the detector, by what happened on that robot\n")
            print("| file | lost robots | with a false flag (leg / wheel) | with a dead motor missed or fallen before detection | with detection > 0.2 s | none of these |")
            print("|---|---|---|---|---|---|")
            for f in fs:
                d = np.load(f)
                if "deto_surv" not in d.files:
                    continue
                u1, _ = outcome(d, "det"); u0, _ = outcome(d, "deto"); lost = u0 & ~u1
                tf = d["det_det_tflag"]; M = d["fmask"].astype(bool)
                ffl_ = ((tf >= 0) & ~M)[:, :12].any(1); ffw_ = ((tf >= 0) & ~M)[:, 12:].any(1)
                miss = (M & (tf < 0)).any(1); late = (M & (tf >= ONSET) & ((tf + 1 - ONSET) * DT > 0.2)).any(1)
                none = ~(ffl_ | ffw_ | miss | late)
                print(f"| {os.path.basename(f)[:-4]} | {lost.sum()} | {(lost & (ffl_ | ffw_)).sum()} ({(lost & ffl_).sum()} / {(lost & ffw_).sum()}) | "
                      f"{(lost & miss).sum()} | {(lost & late).sum()} | {(lost & none).sum()} |")


def det_table(recs):
    if not recs:
        return
    dem = np.array([r[0] for r in recs]); wh = np.array([r[1] for r in recs]); dl = np.array([r[2] for r in recs]); st = np.array([r[3] for r in recs])
    q = np.quantile(dem, [1 / 3, 2 / 3]); lev = np.digitize(dem, q)
    print(f"demand levels = terciles of mean |tau_cmd| over the 5 steps before onset over these dead motors: low < {q[0]:.2f} N m <= mid < {q[1]:.2f} N m <= high\n")
    print("| group | dead motors | detected | delay median / p90 (s) | fell before detection | missed, robot alive at end | flagged before onset |")
    print("|---|---|---|---|---|---|---|")
    groups = [("all", np.ones(len(recs), bool)), ("leg joints", ~wh), ("wheels", wh)]
    for li, ln in enumerate(("low", "mid", "high")):
        groups += [(f"{ln} demand, leg joints", (lev == li) & ~wh), (f"{ln} demand, wheels", (lev == li) & wh)]
    for gn, s in groups:
        if s.sum() == 0:
            continue
        dd = dl[s & (st == "det")]
        md = f"{np.median(dd):.3f} / {np.quantile(dd, 0.9):.3f}" if len(dd) else "–"
        print(f"| {gn} | {s.sum()} | {np.mean(st[s] == 'det'):.3f} | {md} | {np.mean(st[s] == 'fell_first'):.3f} | {np.mean(st[s] == 'miss_end'):.3f} | {np.mean(st[s] == 'pre'):.3f} |")


def gridnf(RD):
    """no-fault runs: false alarms per cell; cell choice by the rule fixed before (second review)."""
    fs = sorted(glob.glob(os.path.join(RD, "DETGNF_*.npz")))
    if not fs:
        return
    D = [np.load(f) for f in fs]; cells = D[0]["detv_dg_cells"]
    hrs = sum(d["detv_dg_alive_steps"].sum() for d in D) * DT / 3600
    print(f"\n#### no-fault runs, false alarms per grid cell ({', '.join(os.path.basename(f)[:-4] for f in fs)}; {hrs:.1f} robot-hours alive;"
          f" zero events -> rule-of-three bound < {3 / hrs:.3f} per robot-hour)\n")
    print("| stat | noise / lag / align | W (steps, s) | floor (% limit; window sum N m) | false alarms legs / wheels per robot-hour | robots with >= 1 false alarm | first false alarm median (s) |")
    print("|---|---|---|---|---|---|---|")
    rows = []
    for ci, (W, f, sp, nz, lg, al) in enumerate(cells):
        fl = fw = 0; rob = 0; nrob = 0; t1 = []
        for d in D:
            tf = d["detv_dg_tflag"][ci].astype(int); fl += (tf[:, :12] >= 0).sum(); fw += (tf[:, 12:] >= 0).sum()
            r = (tf >= 0).any(1); rob += r.sum(); nrob += len(r)
            if r.any():
                t1 += list(np.where(tf >= 0, tf, 10 ** 6).min(1)[r] * DT)
        rows.append((W, f, sp, nz, lg, al, fl + fw))
        print(f"| {'proj' if sp > 0.5 else 'abs'} | {nz:g} / {lg:g} / {int(al)} | {int(W)} ({W * DT:.2f}) | {f * 100:.0f} % ({f * 23.5 * W:.2f}) | {fl / hrs:.3f} / {fw / hrs:.3f} | "
              f"{rob} / {nrob} | {np.median(t1) if t1 else float('nan'):.2f} |")
    cand = [r for r in rows if r[2] > 0.5 and r[3] > 0 and r[5] == 2]
    zero = sorted([r for r in cand if r[6] == 0], key=lambda r: (r[0], r[1]))
    if zero:
        ch = zero[0]; how = "zero false alarms, shortest window, then lowest floor"
    else:
        ch = sorted(cand, key=lambda r: (-r[0], -r[1]))[0]; how = "NO cell had zero false alarms -> longest window with the highest floor"
    print(f"\nchosen closed-loop cell (rule: proj, noise 5 % lag 2, align on = 2; {how}): W {int(ch[0])} steps ({ch[0] * DT:.2f} s), floor {ch[1] * 100:.0f} % "
          f"of the limit x W = window sum {ch[1] * 23.5 * ch[0]:.2f} N m (mean {ch[1] * 23.5:.3f} N m per step), false alarms {ch[6]}")
    json.dump({"win": int(ch[0]), "floor_frac": float(ch[1]), "floor_mean": float(ch[1] * 23.5), "align": 2, "how": how}, open(os.path.join(RD, "DET_choice.json"), "w"))


def grid(RD):
    fs = sorted(glob.glob(os.path.join(RD, "DETG_*.npz")))
    if not fs:
        return
    print(f"\n#### passive grid (policy reads true context; files {', '.join(os.path.basename(f)[:-4] for f in fs)})\n")
    D = [np.load(f) for f in fs]; cells = D[0]["detv_dg_cells"]
    hrs = sum(d["detv_dg_alive_steps"].sum() for d in D) * DT / 3600
    dem_all = np.concatenate([d["detv_dg_dem_pre"][d["fmask"].astype(bool)] for d in D]); q = np.quantile(dem_all, [1 / 3, 2 / 3])
    print(f"robot-hours {hrs:.1f}; demand terciles over all dead motors: {q[0]:.2f} / {q[1]:.2f} N m. Delay = (flag step + 1 - onset) x 0.02 s; "
          f"miss = dead motor not flagged by the end of the episode or before the robot fell; FA = flags on healthy motors (any time) per robot-hour.\n")
    print("| stat | noise / lag / align | W (steps, s) | floor (% limit; sum N m) | delay median / p90 legs (s) | miss legs: low / mid / high demand | delay median / p90 wheels (s) | miss wheels | FA / robot-hour legs / wheels | FA robots without fault |")
    print("|---|---|---|---|---|---|---|---|---|---|")
    for ci, (W, f, sp, nz, lg, al) in enumerate(cells):
        dl = {0: [], 1: []}; ms = {0: [], 1: []}; lev = {0: [], 1: []}; fa = [0, 0]; nfr = 0; nff = 0
        for d in D:
            tf = d["detv_dg_tflag"][ci].astype(int); M = d["fmask"].astype(bool); dem = d["detv_dg_dem_pre"]
            ff = (tf >= 0) & ~M; fa[0] += ff[:, :12].sum(); fa[1] += ff[:, 12:].sum()
            nf = ~M.any(1); nfr += nf.sum(); nff += ff[nf].any(1).sum()
            ii, aa = np.nonzero(M); tt = tf[ii, aa]
            for k in (0, 1):
                s_ = (aa >= 12) == bool(k); t_ = tt[s_]
                dl[k] += list(np.where(t_ >= ONSET, (t_ + 1 - ONSET) * DT, 0.0)[t_ >= 0]); ms[k] += list((t_ < 0).astype(int))
                lev[k] += list(np.digitize(dem[ii[s_], aa[s_]], q))
        def dm(k):
            x = np.array(dl[k]); return f"{np.median(x):.3f} / {np.quantile(x, 0.9):.3f}" if len(x) else "–"
        mz = {k: np.array(ms[k]) for k in (0, 1)}; lv = {k: np.array(lev[k]) for k in (0, 1)}
        ml = " / ".join(f"{mz[0][lv[0] == j].mean():.3f}" if (lv[0] == j).any() else "–" for j in range(3))
        print(f"| {'proj' if sp > 0.5 else 'abs'} | {nz:g} / {lg:g} / {int(al)} | {int(W)} ({W * DT:.2f}) | {f * 100:.0f} % ({f * 23.5 * W:.2f}) | {dm(0)} | {ml} | {dm(1)} | "
              f"{mz[1].mean():.3f} | {fa[0] / hrs:.2f} / {fa[1] / hrs:.2f} | {nff} / {nfr} |")


def fa(RD):
    fs = sorted(glob.glob(os.path.join(RD, "DETFA_*.npz")))
    if not fs:
        return
    print("\n#### cost of one false alarm (no real fault; one random motor reported dead from a random time in 2-14 s; other entries true)\n")
    print("| model (file) | upright full / fa | upright-and-driving full / fa | tracking full / fa | driving drop: alarm on leg joint / wheel |")
    print("|---|---|---|---|---|")
    for f in fs:
        d = np.load(f); u0, d0 = outcome(d, "full"); u1, d1 = outcome(d, "fa")
        on = json.load(open(f[:-4] + ".json"))["onset"]; Tn = (1000 - on) * DT * 1.5
        t0 = (d["full_sum_trk_orig"] / Tn).mean(); t1 = (d["fa_sum_trk_orig"] / Tn).mean()
        wm = d["fa_fa_motor"] >= 12
        print(f"| {os.path.basename(f)[:-4]} | {u0.mean():.3f} / {u1.mean():.3f} | {d0.mean():.3f} / {d1.mean():.3f} | {t0:.3f} / {t1:.3f} | "
              f"{(d0[~wm].mean() - d1[~wm].mean()):+.3f} / {(d0[wm].mean() - d1[wm].mean()):+.3f} |")
    print(f"\n(tracking here = sum_trk_orig / ((1000 - onset) x 0.02 x 1.5), onset = {on} steps, i.e. from 2 s)")


def cal(RD):
    fs = sorted(glob.glob(os.path.join(RD, "DETCAL_*.npz")))
    if not fs:
        return
    print("\n#### self-check from the no-fault DETCAL runs (old rule: stat abs, W 3, floor 1 N m; passive)\n")
    for f in fs:
        d = np.load(f); h = d["detv_det_alive_steps"].sum() * DT / 3600
        for p in ("detv", "detv_v1"):
            tf = d[p + "_det_tflag"]; par = d[p + "_det_par"]
            print(f"- {os.path.basename(f)[:-4]} noise {par[4]:g} lag {par[5]:g}: {h:.1f} robot-hours; flagged healthy motors legs {int((tf[:, :12] >= 0).sum())}, "
                  f"wheels {int((tf[:, 12:] >= 0).sum())}; largest windowed demand that met the ratio condition W 1 / 5 / 25: legs "
                  f"{d[p + '_det_cal1'][:, :12].max():.2f} / {d[p + '_det_cal5'][:, :12].max():.2f} / {d[p + '_det_cal25'][:, :12].max():.2f}, wheels "
                  f"{d[p + '_det_cal1'][:, 12:].max():.2f} / {d[p + '_det_cal5'][:, 12:].max():.2f} / {d[p + '_det_cal25'][:, 12:].max():.2f} N m")
        print(f"  largest per-robot mean |wheel speed| {np.abs(d['detv_wheel_speed']).max():.2f} rad/s (velocity limit 30)")


if __name__ == "__main__":
    RD = sys.argv[1]; what = sys.argv[2] if len(sys.argv) > 2 else "all"
    gcls = np.array(json.load(open(os.path.join(RD, "groups_B2.json")))["class"])
    if what in ("cal", "all"):
        cal(RD)
    if what in ("gridnf", "all"):
        gridnf(RD)
    if what in ("grid", "all"):
        grid(RD)
    if what in ("loop", "all"):
        loop(RD, gcls)
    if what in ("fa", "all"):
        fa(RD)
