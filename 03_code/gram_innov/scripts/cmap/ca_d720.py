"""12-09 §7.20 readout: where / how the shared-leg model fails on single-leg heavy faults. Files D720{b,a}[TB]_{KEY}.npz
(ca_eval, fault 5 s, groups = FL, FR, RL, RR in W_DMASK order, W_CA_TS=1 time series every 5 steps).
Normal mode (eval rule: base / hip / thigh / head contact ends the episode):
  upright (alive, tilt < 30 deg, h > 0.25 m at 19.96 s), upright-and-driving (as ca_mid.py), fallen share, fall time after the
  fault (0-0.5 / 0.5-2 / > 2 s; 'pre' = before the fault), first body of the fallen (fall_link: base / head / hip / thigh, which
  leg: own = the faulted leg), mean pitch / roll (deg; pitch + = nose down, roll + = right side down) / height of robots alive at
  0.5 / 1 / 2 s after the fault, along-command speed / |command| over 5-20 s (upright robots, |cmd| >= 0.2), upright-not-driving.
TB mode (W_TERMBASE=1: only base contact ends the episode): survived, upright, upright-and-driving, ever an eval-rule contact and
  its time after the fault, survivors' contact share after the fault (head; hip, thigh of the faulted leg).
Usage: ca_d720.py results/ca KEY [KEY ...]"""
import json, os, sys
import numpy as np
RD = sys.argv[1]; keys = sys.argv[2:]
LEGS = ["FL", "FR", "RL", "RR"]; ON = 250; DT = 0.02
PFX = os.environ.get("D720_PFX", "")   # 12-09 23:20: "SPC_" for the specialist jobs; fault onset read per file (W_ONSET, 0 for t0 jobs)


def load(f):
    p = os.path.join(RD, f + ".npz")
    if not os.path.exists(p):
        return None, None
    global ON
    ce = json.load(open(os.path.join(RD, f + ".json")))["cmap_env"]; ON = int(ce.get("W_ONSET", "250"))
    return np.load(p), ce["W_DMASK"].split(":", 1)[1].split(";")


def base(d):
    m = "full"; up = (d[m + "_surv"] * d[m + "_up998"]) > 0.5
    along = d[m + "_win_prog_5_20"] / np.maximum(d[m + "_win_upfrac"] * 0.02, 1e-6)
    c = np.linalg.norm(d[m + "_cmd"][:, :2], axis=-1)
    drv = up & ((along >= 0.5 * c) | (c < 0.2))
    return up, drv, along, c


def angles(d, k):
    g = d["full_ts_g"][:, k].astype(np.float64); h = d["full_ts_h"][:, k, 0].astype(np.float64); a = d["full_ts_up"][:, k, 0] > 0.5
    pitch = np.degrees(np.arcsin(np.clip(g[:, 0], -1, 1))); roll = np.degrees(np.arctan2(-g[:, 1], -g[:, 2]))
    return pitch, roll, h, a


fmt = lambda x: "–" if x is None or (isinstance(x, float) and np.isnan(x)) else f"{x:.2f}"
for key in keys:
    for case, nm in (("b", "knee + wheel"), ("a", "thigh + knee")):
        d, G = load(f"{PFX}D720{case}_{key}")
        if d is None and PFX:
            continue
        print(f"\n#### {key}, case {case} ({nm} of one leg), fault at {ON * DT:g} s, normal eval rule\n")
        if d is None:
            print("missing"); continue
        assert len(G) == 4, G
        up, drv, along, c = base(d); g = d["fgrp"]; tf = d["full_tfall"]; fl = d["full_fall_link"]; fn = list(d["fall_link_names"])
        ks = [int(np.where(d["ts_steps"] == ON + s)[0][0]) for s in (25, 50, 100)]
        print("| leg (combination) | n | upright | upright & driving | upright, not driving | fallen | fall time pre / 0-0.5 / 0.5-2 / >2 s "
              "(share of fallen) | first body of fallen: base / head / own hip / own thigh / other hip-thigh / unknown | "
              "pitch 0.5 / 1 / 2 s | roll 0.5 / 1 / 2 s | height 0.5 / 1 / 2 s (m) | alive 0.5 / 1 / 2 s | speed along cmd / cmd 5-20 s |")
        print("|---|---|---|---|---|---|---|---|---|---|---|---|---|")
        for L in range(4):
            s = g == L; n = s.sum(); fall = s & (tf >= 0); nf = max(fall.sum(), 1)
            rt = (tf[fall] - ON) * DT
            ft = [(rt < 0).sum(), ((rt >= 0) & (rt < 0.5)).sum(), ((rt >= 0.5) & (rt < 2)).sum(), (rt >= 2).sum()]
            lk = np.array([str(fn[i]) if i >= 0 else "unknown" for i in fl[fall]], dtype="U16")
            own = LEGS[L]
            cats = [(lk == "base").sum(), np.char.startswith(lk, "Head").sum(), (lk == f"{own}_hip").sum(), (lk == f"{own}_thigh").sum()]
            cats.append(len(lk) - sum(cats) - (lk == "unknown").sum()); cats.append((lk == "unknown").sum())
            pr, rr, hr, ar = [], [], [], []
            for k in ks:
                p_, r_, h_, a_ = angles(d, k); w = s & a_
                pr.append(p_[w].mean() if w.any() else np.nan); rr.append(r_[w].mean() if w.any() else np.nan)
                hr.append(h_[w].mean() if w.any() else np.nan); ar.append(w.sum() / n)
            sc = s & up & (c >= 0.2)
            print(f"| {own} ({G[L]}) | {n} | {up[s].mean():.2f} | {drv[s].mean():.2f} | {(up & ~drv)[s].mean():.2f} | {fall.sum() / n:.2f} | "
                  + " / ".join(f"{x / nf:.2f}" for x in ft) + " | " + " / ".join(f"{x / nf:.2f}" for x in cats) + " | "
                  + " / ".join(f"{x:.0f}" for x in pr) + " | " + " / ".join(f"{x:.0f}" for x in rr) + " | "
                  + " / ".join(f"{x:.2f}" for x in hr) + " | " + " / ".join(f"{x:.2f}" for x in ar) + " | "
                  + (f"{(along[sc] / c[sc]).mean():.2f}" if sc.any() else "–") + " |")
        d, G = load(f"{PFX}D720{case}TB_{key}")
        print(f"\n{key}, case {case}, base-only termination (W_TERMBASE=1)\n")
        if d is None:
            print("missing"); continue
        up, drv, along, c = base(d); g = d["fgrp"]; sv = d["full_surv"] > 0.5; te = d["full_tb_tevalfall"]
        print("| leg | survived 20 s | upright | upright & driving | ever eval-rule contact | its time pre / 0-0.5 / 0.5-2 / >2 s (share of those) | "
              "survivors: head / own hip / own thigh contact share after fault | survivors: height / tilt 8-20 s |")
        print("|---|---|---|---|---|---|---|---|")
        for L in range(4):
            s = g == L; n = s.sum(); e = s & (te >= 0); ne = max(e.sum(), 1); rt = (te[e] - ON) * DT
            ft = [(rt < 0).sum(), ((rt >= 0) & (rt < 0.5)).sum(), ((rt >= 0.5) & (rt < 2)).sum(), (rt >= 2).sum()]
            r = s & sv
            cont = (d["full_tb_headc"][r].mean(), d["full_tb_hipc"][r, L].mean(), d["full_tb_thighc"][r, L].mean()) if r.any() else (np.nan,) * 3
            print(f"| {LEGS[L]} | {sv[s].mean():.2f} | {up[s].mean():.2f} | {drv[s].mean():.2f} | {e.sum() / n:.2f} | "
                  + " / ".join(f"{x / ne:.2f}" for x in ft) + " | " + " / ".join(fmt(float(x)) for x in cont) + " | "
                  + (f"{d['full_tb_h820'][r].mean():.2f} / {d['full_tb_tilt820'][r].mean():.0f}" if r.any() else "–") + " |")
