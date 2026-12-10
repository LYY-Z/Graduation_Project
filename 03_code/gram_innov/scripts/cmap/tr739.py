# -*- coding: utf-8 -*-
"""12-10 S7.39 reader: several models on one fault set, from W_TRACE npz files (same definitions as tr735.py, whose helper
functions are executed from its source, unchanged).
Usage: python tr739.py <pair> <out prefix> KEY=npz [KEY=npz ...]
Per model (one column), all 1024 robots unless marked:
  classes i / ii / iii (tr735 rule);
  A0' = healthy driving 2-5 s (steps 100 .. onset-1; the start from the reset pose excluded); cell 'all robots / class (i)';
  roll and pitch rate in the 40 ms bins starting 0.04 / 0.08 / 0.12 s after onset (tr735 e1 / e2 / e3), all robots valid in the bin;
  roll angle in the bin starting 0.20 s (tr735 b5);
  share of robots with any non-wheel contact (head / hip / thigh / calf) at or after onset;
  reaction speed: mean |a[onset+k] - a[onset-1]| over the 12 actions of the three healthy legs (policy output units), robots
  valid at onset-1 and onset+k, k = 0..5 (k = 0 is the step at which the fault is applied); healthy reference = the same
  quantity before onset (onset-2 and onset-6 vs onset-1)."""
import json
import os
import sys

import numpy as np

pair, outp = sys.argv[1], sys.argv[2]
models = [a.split("=", 1) for a in sys.argv[3:]]
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "tr735.py"), encoding="utf-8").read()
exec(src[src.index("LEGS = "):src.index("def cm(")])   # load, derive, rmean, steady, transient (unchanged)
CL = ["(i)", "(ii)", "(iii)"]
R = {}
for key, f in models:
    d = load(f); e = derive(d); on = e["on"]
    a0, ok0, _ = steady(d, e, (100, on))
    b, hl = transient(d, e)
    r = {"n": [int((e["cls"] == c).sum()) for c in range(3)], "dead": "+".join(str(i) for i in np.nonzero(e["dead"])[0]),
         "healthy": [LEGS[i] for i in hl]}
    c1 = e["cls"] == 0
    for k in ["h", "pitch", "roll", "fwd", "cmd"] + [f"q_{L}_{t}" for t in ("thigh", "calf") for L in LEGS]:
        v = a0[k]
        r["A0_" + k] = (float(np.nanmean(v[ok0])), float(np.nanmean(v[ok0 & c1])) if (ok0 & c1).any() else float("nan"))
    for i, L in enumerate(LEGS):
        v = a0["load"][:, i]
        r["A0_load_" + L] = (float(np.nanmean(v[ok0])), float(np.nanmean(v[ok0 & c1])) if (ok0 & c1).any() else float("nan"))
    for bb in (1, 2, 3):
        r[f"rollrate_{bb}"] = float(np.nanmean(b[f"e{bb}_rollrate"])); r[f"pitchrate_{bb}"] = float(np.nanmean(b[f"e{bb}_pitchrate"]))
    r["roll_02"] = float(np.nanmean(b["b5_roll"]))
    r["contact"] = float(np.isfinite(b["first_contact_s"]).mean())
    cols = [4 * j + i for i in hl for j in range(4)]
    act = d["act"]; wl = e["wl"]
    r["react"] = []
    for k in range(6):
        m = wl[:, on - 1] & wl[:, on + k]
        r["react"].append(float(np.abs(act[m][:, on + k][:, cols] - act[m][:, on - 1][:, cols]).mean()) if m.any() else float("nan"))
    r["react_pre"] = []   # healthy reference: |a[onset-1-k] - a[onset-1]|, k = 1, 5
    for k in (1, 5):
        m = wl[:, on - 1] & wl[:, on - 1 - k]
        r["react_pre"].append(float(np.abs(act[m][:, on - 1 - k][:, cols] - act[m][:, on - 1][:, cols]).mean()))
    R[key] = r
K = [k for k, _ in models]
L_ = [f"## S7.39 fault set {pair} (dead {R[K[0]]['dead']}; healthy legs {R[K[0]]['healthy']}; fault at 5 s, 1024 robots per model, same seeds)", ""]
L_.append("| quantity | " + " | ".join(K) + " |"); L_.append("|---|" + "---|" * len(K))
row = lambda nm, f: L_.append(f"| {nm} | " + " | ".join(f(R[k]) for k in K) + " |")
row("classes i / ii / iii", lambda r: "/".join(map(str, r["n"])))
p2 = lambda t: (lambda r: f"{r[t][0]:.3f} / {r[t][1]:.3f}")
p1 = lambda t: (lambda r: f"{r[t][0]:.2f} / {r[t][1]:.2f}")
row("A0' height m (all / class i)", p2("A0_h"))
row("A0' pitch deg", p1("A0_pitch")); row("A0' roll deg", p1("A0_roll"))
for t in ("thigh", "calf"):
    for Lg in LEGS:
        row(f"A0' {Lg} {t} rad", p2(f"A0_q_{Lg}_{t}"))
for Lg in LEGS:
    row(f"A0' load share {Lg}", p2(f"A0_load_{Lg}"))
row("A0' forward speed m/s", p2("A0_fwd")); row("A0' abs(cmd) m/s", p2("A0_cmd"))
for bb in (1, 2, 3):
    row(f"roll rate deg/s, bin {0.04 * bb:.2f} s", lambda r, bb=bb: f"{r[f'rollrate_{bb}']:.1f}")
for bb in (1, 2, 3):
    row(f"pitch rate deg/s, bin {0.04 * bb:.2f} s", lambda r, bb=bb: f"{r[f'pitchrate_{bb}']:.1f}")
row("roll deg, bin 0.20 s", lambda r: f"{r['roll_02']:.2f}")
row("non-wheel contact at/after onset (share)", lambda r: f"{r['contact']:.3f}")
for k in range(6):
    row(f"mean abs action change healthy legs, step onset+{k} vs onset-1", lambda r, k=k: f"{r['react'][k]:.2f}")
row("healthy reference: same quantity, step onset-2 / onset-6 vs onset-1", lambda r: f"{r['react_pre'][0]:.2f} / {r['react_pre'][1]:.2f}")
txt = "\n".join(L_)
print(txt)
open(outp + ".md", "w", encoding="utf-8").write(txt + "\n")
json.dump(R, open(outp + ".json", "w"))
