# -*- coding: utf-8 -*-
"""12-10 S7.41 (2) reader: healthy posture by training regime, from W_TRACE npz files of no-fault runs (fixed forward command).
Usage: python tr741h.py <out prefix> KEY=npz [KEY=npz ...]
Window: steps 100 .. T-2 (2 s to the end; the start from the reset pose excluded), valid steps (alive, not reset) only; robot
time-means, then mean over robots with data. Quantities as tr735.py (heights m, angles deg / rad, load share = wheel normal force /
sum, only steps with sum > 1 N). Energy proxy = mean over steps of sum over the 16 actuators |tau * dq| (W). Also: share of robots
alive at the end, share upright at the end (tr735 rule)."""
import json
import sys

import numpy as np

outp = sys.argv[1]
models = [a.split("=", 1) for a in sys.argv[2:]]
LEGS = ["FL", "FR", "RL", "RR"]


def rmean(x, m):
    mm = m.astype(np.float32)
    if x.ndim == 3:
        mm = mm[..., None]
    s = (x * mm).sum(1); c = mm.sum(1)
    return np.where(c > 0, s / np.maximum(c, 1), np.nan)


R = {}
for key, f in models:
    d = np.load(f); g = lambda k: d[k].astype(np.float32)
    wl = d["wl"].astype(bool); n, T = wl.shape
    m = wl.copy(); m[:, :100] = False; m[:, T - 1] = False
    rp = g("rp"); h = g("h")[..., 0]; q = g("q"); fz = np.clip(g("fz"), 0, None); fs = fz.sum(-1)
    tr, tp = np.tan(rp[..., 0]), np.tan(rp[..., 1]); gz = 1.0 / np.sqrt(1 + tr ** 2 + tp ** 2)
    upr = wl & (gz > 0.866) & (h > 0.25)
    cmd = g("cmd")[..., :2]; cn = np.linalg.norm(cmd, axis=-1); along = (g("v") * cmd).sum(-1) / np.maximum(cn, 1e-6)
    r = {"alive_end": float(wl[:, T - 2].mean()), "upright_end": float(upr[:, T - 2].mean()), "T": int(T)}
    mean = lambda x, mm=m: float(np.nanmean(rmean(x, mm)))
    r["h"] = mean(h); r["pitch"] = mean(np.degrees(rp[..., 1])); r["roll"] = mean(np.degrees(rp[..., 0]))
    for j, t_ in enumerate(("hip", "thigh", "calf")):
        for i, L in enumerate(LEGS):
            r[f"{L}_{t_}"] = mean(q[..., 4 * j + i])
    ls = fz / np.maximum(fs[..., None], 1e-6); ml = m & (fs > 1.0)
    lsm = rmean(ls, ml)
    for i, L in enumerate(LEGS):
        r[f"load_{L}"] = float(np.nanmean(lsm[:, i]))
    r["fwd"] = mean(along); r["cmd"] = mean(cn)
    r["power"] = mean(np.abs(g("tau") * g("dq")).sum(-1))
    R[key] = r
K = [k for k, _ in models]
L_ = ["## S7.41 (2) healthy posture, no fault, fixed forward command (window 2 s - end; 1024 robots per model)", ""]
L_.append("| quantity | " + " | ".join(K) + " |"); L_.append("|---|" + "---|" * len(K))
row = lambda nm, k, fmt: L_.append(f"| {nm} | " + " | ".join(format(R[m][k], fmt) for m in K) + " |")
row("alive at end (share)", "alive_end", ".3f"); row("upright at end (share)", "upright_end", ".3f")
row("height m", "h", ".3f"); row("pitch deg", "pitch", ".2f"); row("roll deg", "roll", ".2f")
for t_ in ("thigh", "calf"):
    for Lg in LEGS:
        row(f"{Lg} {t_} rad", f"{Lg}_{t_}", ".3f")
for Lg in LEGS:
    row(f"load share {Lg}", f"load_{Lg}", ".3f")
row("forward speed along command m/s", "fwd", ".3f"); row("abs(cmd) m/s", "cmd", ".3f")
row("energy proxy: mean sum abs(tau * dq) W", "power", ".1f")
txt = "\n".join(L_)
print(txt)
open(outp + ".md", "w", encoding="utf-8").write(txt + "\n")
json.dump(R, open(outp + ".json", "w"))
