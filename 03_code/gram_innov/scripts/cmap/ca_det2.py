# -*- coding: utf-8 -*-
"""12-11 S7.50 v2 readout. Usage: ca_det2.py RD [dly|off|choose|mis|loop|all]
  dly   : P1-6 delay tolerance (DLY_<M>_<S>, modes deto (= delay 0) and deto:D, D policy steps); GT = stored full-mode files
  off   : B1 detector v2 (CUSUM) passive: V2NF_<M> (no fault, halves A / B by robot index) and V2G_<M>_<S> (fault sets);
          v1 cells (DetGrid, same runs and same sensor setting) for comparison, incl. CUSUM delay at equal false-alarm rate
  choose: B2 rule (fixed before): smallest h in {5,10,20,40,80,160} with zero false alarms (legs + wheels) on half A, nominal sensor;
          none -> h = 160. Writes RD/DET2_choice.json
  mis   : B4 mismatch: sensor settings of the same runs (lag 1 / 3, noise 2.5 / 10 %) and healthy strength bins, at the chosen h
  loop  : B3 closed loop V2C_<M>_<S> (det, deto same run) vs GT; rule; robot-by-robot attribution
Definitions (upright, driving, classes, front legs) from ca_det.py / ca_tch.py. Policy step 0.02 s; onset 250."""
import glob, json, os, sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ca_det import C, RULE, MODELS, GT, ld, outcome, classes_of, rate, det_table, DT, ONSET   # noqa: E402

SETS = ["B2", "D720b", "D720a"]
DLYS = [0, 2, 5, 10, 17, 25]
HSPEC = [5.0, 10.0, 20.0, 40.0, 80.0, 160.0]
LATE = 0.10   # s, attribution threshold for "late", fixed before the closed-loop runs


def safe(m_):
    return m_.replace(":", "_").replace(".", "d").replace("+", "P")


def key(d, mode, k):
    for p in (mode, safe(mode)):
        if f"{p}_{k}" in d.files:
            return d[f"{p}_{k}"]
    return None


def outcome_m(d, mode):
    for p in (mode, safe(mode)):
        if p + "_surv" in d.files:
            return outcome(d, p)
    return None


def class_rates(d, s, mode, gcls):
    o = outcome_m(d, mode)
    if o is None:
        return None
    up, drv = o; r = {}
    for nm, sel in classes_of(d, s, gcls).items():
        if nm == "no-fault":
            trk = key(d, mode, "sum_trk_orig")
            r["no-fault tracking"] = ((trk.astype(float) / 22.5)[sel].mean(), None)
            r["no-fault upright"] = (up[sel].mean(), drv[sel].mean())
        else:
            r[nm] = (rate(up, sel), rate(drv, sel))
    return r


def gt_rates(RD, m, s, gcls):
    d = ld(RD, GT[m].format(s=s))
    return class_rates(d, s, "full", gcls) if d is not None else None


# ------------------------------------------------------------------ P1-6
def dly(RD, gcls):
    print("\n#### P1-6 delay tolerance: true dead flags given to the policy d s after the fault (healthy motors nominal); upright / upright-and-driving (upright difference to GT flags)\n")
    tol = {}
    for m in MODELS:
        tab = {}; files = []
        for s in SETS:
            f = f"DLY_{m}_{s}"; d = ld(RD, f)
            if d is None:
                continue
            files.append(f)
            for D in DLYS:
                r = class_rates(d, s, "deto" if D == 0 else f"deto:{D}", gcls)
                if r:
                    for c, v in r.items():
                        tab.setdefault(c, {})[D] = v
            g = gt_rates(RD, m, s, gcls)
            for c, v in (g or {}).items():
                tab.setdefault(c, {})["GT"] = v
        if not tab:
            continue
        print(f"\n{m} (files {', '.join(files)}; GT {', '.join(GT[m].format(s=s) for s in SETS)})\n")
        print("| class | GT flags | " + " | ".join(f"d = {D * DT:.2f} s" for D in DLYS) + " | largest d with drop <= 0.03 |")
        print("|---|---|" + "---|" * (len(DLYS) + 1))
        for c in RULE + ["no-fault upright", "no-fault tracking"]:
            if c not in tab or "GT" not in tab[c]:
                continue
            g = tab[c]["GT"]; cells = []; ok_d = None; broken = False
            for D in DLYS:
                v = tab[c].get(D)
                if v is None:
                    cells.append("–"); broken = True; continue
                dd = v[0] - g[0]
                cells.append(f"{v[0]:.3f}" + (f" / {v[1]:.3f}" if v[1] is not None else "") + f" ({dd:+.3f})")
                if not broken and dd >= -0.03:
                    ok_d = D
                elif dd < -0.03:
                    broken = True
            tol[(m, c)] = ok_d
            print(f"| {c} | {g[0]:.3f}" + (f" / {g[1]:.3f}" if g[1] is not None else "") + " | " + " | ".join(cells) +
                  f" | {('%.2f s' % (ok_d * DT)) if ok_d is not None else 'none (d = 0 already > 0.03)'} |")
    print("\n(largest d = the largest delay such that this delay and every smaller delay keep the upright drop <= 0.03)")
    return tol


# ------------------------------------------------------------------ B1 / B2 / B4 helpers
def nf_files(RD):
    return [np.load(f) for f in sorted(glob.glob(os.path.join(RD, "V2NF_*.npz")))], sorted(glob.glob(os.path.join(RD, "V2NF_*.npz")))


def g_files(RD):
    fs = sorted(glob.glob(os.path.join(RD, "V2G_*.npz")))
    return [np.load(f) for f in fs], fs


def fa_counts(D, get_tf, half=None):
    """false alarms (healthy motors flagged, latched) legs / wheels and robot-hours; half = None / 'A' / 'B' (robot index)."""
    fl = fw = 0; hrs = 0.0; rob = 0; nrob = 0
    for d in D:
        tf = get_tf(d); n = tf.shape[0]; M = d["fmask"].astype(bool)
        sl = slice(0, n // 2) if half == "A" else slice(n // 2, n) if half == "B" else slice(0, n)
        ff = (tf[sl] >= 0) & ~M[sl]; fl += int(ff[:, :12].sum()); fw += int(ff[:, 12:].sum())
        hrs += float(d["detv_cs_alive_steps"][sl].sum()) * DT / 3600; rob += int(ff.any(1).sum()); nrob += ff.shape[0]
    return fl, fw, hrs, rob, nrob


def delay_stats(D, get_tf, q):
    out = {}
    recs = {k: [] for k in ("leg", "wheel")}
    for d in D:
        tf = get_tf(d).astype(int); M = d["fmask"].astype(bool); dem = d["detv_cs_dem_pre"]
        ii, aa = np.nonzero(M); tt = tf[ii, aa]; lv = np.digitize(dem[ii, aa], q)
        for k, sel in (("leg", aa < 12), ("wheel", aa >= 12)):
            for t_, l_ in zip(tt[sel], lv[sel]):
                recs[k].append((t_, l_))
    for k in recs:
        a = np.array(recs[k]) if recs[k] else np.zeros((0, 2), int)
        t_ = a[:, 0] if len(a) else np.zeros(0); l_ = a[:, 1] if len(a) else np.zeros(0)
        dl = np.where(t_ >= ONSET, (t_ + 1 - ONSET) * DT, 0.0)[t_ >= 0]
        out[k] = {"n": len(t_), "med": np.median(dl) if len(dl) else np.nan, "p90": np.quantile(dl, 0.9) if len(dl) else np.nan,
                  "miss": float(np.mean(t_ < 0)) if len(t_) else np.nan, "pre": float(np.mean((t_ >= 0) & (t_ < ONSET))) if len(t_) else np.nan,
                  "miss_lv": [float(np.mean(t_[l_ == j] < 0)) if (l_ == j).any() else np.nan for j in range(3)]}
    return out


def fmt_d(st, k):
    s = st[k]
    return f"{s['med']:.3f} / {s['p90']:.3f}", f"{s['miss']:.3f}"


def off(RD):
    DN, fn = nf_files(RD); DG, fg = g_files(RD)
    if not DN or not DG:
        print("\n(B1: files missing)"); return None
    hs = list(DN[0]["detv_cs_hs"]); sens = DN[0]["detv_cs_sensors"]
    q = np.quantile(np.concatenate([d["detv_cs_dem_pre"][d["fmask"].astype(bool)] for d in DG]), [1 / 3, 2 / 3])
    hrsA = fa_counts(DN, lambda d: d["detv_cs_tflag"][0, 0], "A")[2]; hrsB = fa_counts(DN, lambda d: d["detv_cs_tflag"][0, 0], "B")[2]
    print(f"\n#### B1 detector v2 (CUSUM), passive, sensor = noise {sens[0][0]:g} x limit, lag {sens[0][1]:g} (detector assumes the same)\n")
    print(f"no-fault files {', '.join(os.path.basename(f)[:-4] for f in fn)}: half A (first half of the robot index) {hrsA:.1f} robot-hours, half B {hrsB:.1f};"
          f" fault files {', '.join(os.path.basename(f)[:-4] for f in fg)}; demand terciles over dead motors {q[0]:.2f} / {q[1]:.2f} N m;"
          f" healthy-model check (max |model at true strength - applied|, N m): {max(float(d['detv_cs_par'][3]) for d in DN + DG):.2e}\n")
    print("| detector | false alarms / robot-hour half A legs / wheels | half B legs / wheels | robots >= 1 FA (A+B) | delay legs median / p90 (s) | miss legs low / mid / high | delay wheels median / p90 (s) | miss wheels | dead flagged before onset |")
    print("|---|---|---|---|---|---|---|---|---|")
    rows = {}
    def row(name, getn, getg, show=True):
        fa_ = fa_counts(DN, getn, "A"); fb_ = fa_counts(DN, getn, "B"); fall = fa_counts(DN, getn)
        st = delay_stats(DG, getg, q)
        rows[name] = {"faA": fa_, "faB": fb_, "fall": fall, "st": st}
        if show:
            print(f"| {name} | {fa_[0] / fa_[2]:.3f} / {fa_[1] / fa_[2]:.3f} | {fb_[0] / fb_[2]:.3f} / {fb_[1] / fb_[2]:.3f} | {fall[3]} / {fall[4]} | "
                  f"{fmt_d(st, 'leg')[0]} | {' / '.join(f'{x:.3f}' for x in st['leg']['miss_lv'])} | {fmt_d(st, 'wheel')[0]} | {st['wheel']['miss']:.3f} | "
                  f"{(st['leg']['pre'] * st['leg']['n'] + st['wheel']['pre'] * st['wheel']['n']) / max(st['leg']['n'] + st['wheel']['n'], 1):.3f} |")
    for hi, h in enumerate(hs):
        row(f"v2 h = {h:g}", (lambda hi_: (lambda d: d["detv_cs_tflag"][0, hi_]))(hi), (lambda hi_: (lambda d: d["detv_cs_tflag"][0, hi_]))(hi),
            show=any(abs(h - x) < 1e-6 for x in HSPEC))
    # v1 cells in the same runs
    cells = DN[0]["detv_v1_dg_cells"]; best = {}
    for ci, (W, f, sp, nz, lg, al) in enumerate(cells):
        nm = f"v1 {'proj' if sp > 0.5 else 'abs'} W{int(W)} {f * 100:.0f} % align {int(al)}"
        row(nm, (lambda c_: (lambda d: d["detv_v1_dg_tflag"][c_]))(ci), (lambda c_: (lambda d: d["detv_v1_dg_tflag"][c_]))(ci), show=False)
        tot = rows[nm]["fall"][0] + rows[nm]["fall"][1]; k = "proj" if sp > 0.5 else "abs"
        if k not in best or (tot, W, f) < best[k][0]:
            best[k] = ((tot, W, f), nm)
    for k in ("abs", "proj"):
        nm = best[k][1]; r = rows[nm]; fa_ = r["faA"]; fb_ = r["faB"]; st = r["st"]
        print(f"| {nm} (best v1 {k}: fewest false alarms) | {fa_[0] / fa_[2]:.3f} / {fa_[1] / fa_[2]:.3f} | {fb_[0] / fb_[2]:.3f} / {fb_[1] / fb_[2]:.3f} | {r['fall'][3]} / {r['fall'][4]} | "
              f"{fmt_d(st, 'leg')[0]} | {' / '.join(f'{x:.3f}' for x in st['leg']['miss_lv'])} | {fmt_d(st, 'wheel')[0]} | {st['wheel']['miss']:.3f} | "
              f"{(st['leg']['pre'] * st['leg']['n'] + st['wheel']['pre'] * st['wheel']['n']) / max(st['leg']['n'] + st['wheel']['n'], 1):.3f} |")
    print("\nequal false-alarm rate (all no-fault robots): for each best v1 cell, the smallest logged h whose total false-alarm rate is not higher\n")
    print("| v1 cell | v1 FA / robot-hour (legs + wheels) | v1 delay legs / wheels median (s) | v1 miss legs / wheels | v2 h at <= that FA | v2 FA | v2 delay legs / wheels median (s) | v2 miss legs / wheels |")
    print("|---|---|---|---|---|---|---|---|")
    for k in ("abs", "proj"):
        nm = best[k][1]; r = rows[nm]; tot = (r["fall"][0] + r["fall"][1]) / r["fall"][2]
        cand = [h for h in hs if (rows[f"v2 h = {h:g}"]["fall"][0] + rows[f"v2 h = {h:g}"]["fall"][1]) / rows[f"v2 h = {h:g}"]["fall"][2] <= tot]
        if not cand:
            print(f"| {nm} | {tot:.2f} | – | – | none of the logged h | – | – | – |"); continue
        h = min(cand); v = rows[f"v2 h = {h:g}"]; tv = (v["fall"][0] + v["fall"][1]) / v["fall"][2]
        print(f"| {nm} | {tot:.2f} | {r['st']['leg']['med']:.3f} / {r['st']['wheel']['med']:.3f} | {r['st']['leg']['miss']:.3f} / {r['st']['wheel']['miss']:.3f} | {h:g} | {tv:.2f} | "
              f"{v['st']['leg']['med']:.3f} / {v['st']['wheel']['med']:.3f} | {v['st']['leg']['miss']:.3f} / {v['st']['wheel']['miss']:.3f} |")
    print("\n(all logged h, nominal sensor: h | FA/robot-hour legs / wheels (all no-fault robots) | delay legs median / wheels median | miss legs / wheels)")
    for h in hs:
        v = rows[f"v2 h = {h:g}"]; fa_ = v["fall"]
        print(f"  h {h:g} | {fa_[0] / fa_[2]:.3f} / {fa_[1] / fa_[2]:.3f} | {v['st']['leg']['med']:.3f} / {v['st']['wheel']['med']:.3f} | {v['st']['leg']['miss']:.3f} / {v['st']['wheel']['miss']:.3f}")
    return rows, hrsB


def choose(RD, rows, hrsB):
    for h in HSPEC:
        a = rows[f"v2 h = {h:g}"]["faA"]
        if a[0] + a[1] == 0:
            b = rows[f"v2 h = {h:g}"]["faB"]; how = "smallest h with zero false alarms on half A"; break
    else:
        h = 160.0; b = rows["v2 h = 160"]["faB"]; how = "NO h had zero false alarms on half A -> h = 160"
    nb = b[0] + b[1]
    bound = f"; rule-of-three bound < {3 / b[2]:.3f} per robot-hour" if nb == 0 else ""
    print(f"\n#### B2 chosen h = {h:g} ({how}); half B: false alarms legs {b[0]}, wheels {b[1]} in {b[2]:.1f} robot-hours "
          f"({nb / b[2]:.3f} per robot-hour{bound})")
    json.dump({"h": h, "how": how, "halfB_fa_legs": b[0], "halfB_fa_wheels": b[1], "halfB_hours": b[2]}, open(os.path.join(RD, "DET2_choice.json"), "w"))
    return h


def mis(RD, h):
    DN, fn = nf_files(RD); DG, fg = g_files(RD)
    if not DN or not DG:
        return
    hs = list(DN[0]["detv_cs_hs"]); hi = [i for i, x in enumerate(hs) if abs(x - h) < 1e-6][0]; sens = DN[0]["detv_cs_sensors"]
    q = np.quantile(np.concatenate([d["detv_cs_dem_pre"][d["fmask"].astype(bool)] for d in DG]), [1 / 3, 2 / 3])
    print(f"\n#### B4 mismatch at h = {h:g}: detector assumes lag 2 and sigma 5 % (same no-fault / fault runs; each sensor setting has its own noise draw)\n")
    print("| simulated sensor (noise x limit, lag) | FA / robot-hour legs / wheels | robots >= 1 FA | delay legs median / p90 (s) | miss legs | delay wheels median / p90 (s) | miss wheels |")
    print("|---|---|---|---|---|---|---|")
    for v, (nz, lg) in enumerate(sens):
        g = (lambda v_: (lambda d: d["detv_cs_tflag"][v_, hi]))(v)
        fa_ = fa_counts(DN, g); st = delay_stats(DG, g, q)
        print(f"| {nz:g}, {lg:g}{' (nominal)' if v == 0 else ''} | {fa_[0] / fa_[2]:.3f} / {fa_[1] / fa_[2]:.3f} | {fa_[3]} / {fa_[4]} | {fmt_d(st, 'leg')[0]} | {st['leg']['miss']:.3f} | "
              f"{fmt_d(st, 'wheel')[0]} | {st['wheel']['miss']:.3f} |")
    print("\nhealthy strength (true actuator strength of each motor, drawn 0.8-1.2; nominal sensor; no-fault runs): false alarms per motor-hour, x 12 (legs) / x 4 (wheels) = per robot-hour if every motor had that strength\n")
    print("| strength bin | leg motor-hours | FA legs (per robot-hour equivalent) | wheel motor-hours | FA wheels (per robot-hour equivalent) |")
    print("|---|---|---|---|---|")
    for lo, hi_ in ((0.80, 0.84), (0.84, 1.16), (1.16, 1.2001)):
        cnt = [0, 0]; mh = [0.0, 0.0]
        for d in DN:
            tf = d["detv_cs_tflag"][0, hi]; sc = d["detv_cs_scale0"]; al = d["detv_cs_alive_steps"][:, None] * DT / 3600
            b = (sc >= lo) & (sc < hi_)
            for k, sl in ((0, slice(0, 12)), (1, slice(12, 16))):
                cnt[k] += int(((tf[:, sl] >= 0) & b[:, sl]).sum()); mh[k] += float((b[:, sl] * al).sum())
        print(f"| [{lo:.2f}, {min(hi_, 1.2):.2f}) | {mh[0]:.0f} | {cnt[0]} ({cnt[0] / max(mh[0], 1e-9) * 12:.3f}) | {mh[1]:.0f} | {cnt[1]} ({cnt[1] / max(mh[1], 1e-9) * 4:.3f}) |")


def loop(RD, gcls, h):
    print(f"\n#### B3 closed loop, detector v2 h = {h:g}, sensor noise 5 % lag 2 (det) and same-run oracle (deto: true dead flags from onset, healthy nominal)\n")
    allr = {}
    for m in MODELS:
        tab = {}; files = []
        for s in SETS:
            f = f"V2C_{m}_{s}"; d = ld(RD, f)
            if d is None:
                continue
            files.append(f)
            for mode in ("det", "deto"):
                r = class_rates(d, s, mode, gcls)
                for c, v in (r or {}).items():
                    tab.setdefault(c, {})[mode] = v
            for c, v in (gt_rates(RD, m, s, gcls) or {}).items():
                tab.setdefault(c, {})["GT"] = v
        if not files:
            continue
        allr[m] = tab
        print(f"\n{m} (files {', '.join(files)})\n")
        print("| class | GT flags | v2 detector | same-run oracle |"); print("|---|---|---|---|")
        for c in RULE + ["no-fault upright", "no-fault tracking"]:
            if c not in tab or "GT" not in tab[c]:
                continue
            g = tab[c]["GT"]; cells = []
            for mode in ("det", "deto"):
                v = tab[c].get(mode)
                cells.append("–" if v is None else f"{v[0]:.3f}" + (f" / {v[1]:.3f}" if v[1] is not None else "") + f" ({v[0] - g[0]:+.3f})")
            print(f"| {c} | {g[0]:.3f}" + (f" / {g[1]:.3f}" if g[1] is not None else "") + " | " + " | ".join(cells) + " |")
        dr = {c: tab[c]["det"][0] - tab[c]["GT"][0] for c in RULE if c in tab and "det" in tab[c] and "GT" in tab[c]}
        bad = {c: round(v, 3) for c, v in dr.items() if v < -0.03}
        print(f"\nrule {m}: " + ("detector usable as is" if (not bad and len(dr) == len(RULE)) else f"drops > 0.03 in {len(bad)} of {len(dr)} classes judged")
              + f" | differences {json.dumps({c: round(v, 3) for c, v in dr.items()})}")
    fs = sorted(glob.glob(os.path.join(RD, "V2C_*.npz")))
    if not fs:
        return
    recs = []; ffl = ffw = 0; hrs = 0.0; nfr = nff = 0
    for f in fs:
        d = np.load(f); tf = d["det_cs_tclose"]; M = d["fmask"].astype(bool); sv = d["det_surv"] > 0.5
        hrs += d["det_cs_alive_steps"].sum() * DT / 3600; ff = (tf >= 0) & ~M; ffl += int(ff[:, :12].sum()); ffw += int(ff[:, 12:].sum())
        nf = ~M.any(1); nfr += int(nf.sum()); nff += int(ff[nf].any(1).sum())
        for i, a in zip(*np.nonzero(M)):
            t = tf[i, a]; st = "pre" if 0 <= t < ONSET else "det" if t >= ONSET else ("miss_end" if sv[i] else "fell_first")
            recs.append((d["det_cs_dem_pre"][i, a], a >= 12, (t + 1 - ONSET) * DT if t >= ONSET else np.nan, st))
    print(f"\ndetector output, all V2C files: false flags on healthy motors legs {ffl}, wheels {ffw} in {hrs:.1f} robot-hours ({(ffl + ffw) / hrs:.2f} per robot-hour);"
          f" robots without a real fault falsely flagged {nff} / {nfr}\n")
    det_table(recs)
    print(f"\nattribution, robot by robot (same run): robots upright with the oracle but not with the detector. late = detected more than {LATE:.2f} s after onset "
          f"(threshold fixed before the runs). Categories are exclusive in this order: false alarm; miss (never flagged or robot fell first); late; none\n")
    print("| file | lost robots | false alarm (leg / wheel) | miss or fell first | late > 0.10 s | none | median delay of detected dead motors on lost robots (s) |")
    print("|---|---|---|---|---|---|---|")
    for f in fs:
        d = np.load(f)
        u1, _ = outcome(d, "det"); u0, _ = outcome(d, "deto"); lost = u0 & ~u1
        tf = d["det_cs_tclose"]; M = d["fmask"].astype(bool)
        ffl_ = ((tf >= 0) & ~M)[:, :12].any(1); ffw_ = ((tf >= 0) & ~M)[:, 12:].any(1); fa_ = ffl_ | ffw_
        miss = (M & (tf < 0)).any(1); late = (M & (tf >= ONSET) & ((tf + 1 - ONSET) * DT > LATE + 1e-9)).any(1)
        c1 = lost & fa_; c2 = lost & ~fa_ & miss; c3 = lost & ~fa_ & ~miss & late; c4 = lost & ~fa_ & ~miss & ~late
        dl = ((tf + 1 - ONSET) * DT)[(M & (tf >= ONSET)) & lost[:, None]]
        print(f"| {os.path.basename(f)[:-4]} | {lost.sum()} | {c1.sum()} ({(lost & ffl_).sum()} / {(lost & ffw_).sum()}) | {c2.sum()} | {c3.sum()} | {c4.sum()} | "
              f"{np.median(dl) if len(dl) else float('nan'):.3f} |")


if __name__ == "__main__":
    RD = sys.argv[1]; what = sys.argv[2] if len(sys.argv) > 2 else "all"
    gcls = np.array(json.load(open(os.path.join(RD, "groups_B2.json")))["class"])
    if what in ("dly", "all"):
        dly(RD, gcls)
    h = None
    if what in ("off", "choose", "mis", "all"):
        r = off(RD)
        if r is not None:
            h = choose(RD, *r)
    if what in ("mis", "all") and h is not None:
        mis(RD, h)
    if what in ("loop", "all"):
        cp = os.path.join(RD, "DET2_choice.json")
        if os.path.exists(cp):
            loop(RD, gcls, json.load(open(cp))["h"])
