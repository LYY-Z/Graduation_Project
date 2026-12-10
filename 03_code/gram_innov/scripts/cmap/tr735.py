# -*- coding: utf-8 -*-
"""12-10 §7.35 reader: specialist vs generalist on one fault set, from the W_TRACE npz files.
Usage: python tr735.py <spec.npz> <gen.npz> <pair name> [out prefix]
Definitions (all computed here from the trace, robots = 1024 per model, fault at step onset = 250 = 5 s, 50 Hz):
  valid step   = wl (alive and not reset).
  upright step = valid and tilt < 30 deg (-g_z > 0.866) and base height > 0.25 m (same as ca_eval's upr).
  survived     = valid at step T-2 (19.96 s).   upright end = upright at T-2.
  driving      = upright end and (mean forward speed along the command over upright steps 5-20 s >= 0.5 * mean |cmd xy| over
                 those steps, or mean |cmd xy| < 0.2) (ca_drive2 / ca_pbal pr() rule; here the command is averaged over the
                 window instead of taken at one time).
  classes      (i) upright end and driving, (ii) upright end, not driving, (iii) rest (fallen or not upright at the end).
A steady state = valid steps of the last 5 s (steps T-251 .. T-2), robot time-means, then class means over robots with any.
  load share of leg L = fz_L / sum fz (wheel normal forces, only steps with sum > 1 N).
B transient = steps onset .. onset+49 (0-1 s) in bins of 2 steps (40 ms; 50 ms is not a multiple of the 20 ms step),
  class means over robots valid in the bin. Healthy legs = legs with no dead actuator.
  first non-wheel contact = first step >= onset with any contact flag (head, hip, thigh, calf).
C ranking: |difference of class means| / pooled robot-level std (both models), largest three, reported in physical units.
Geometry: a leg can carry load iff its thigh AND calf actuators are alive (hip or wheel death does not remove it).
  Support polygon = wheel centres (heading frame, relative to the base) of those legs: 1 leg -> point, 2 -> midpoint of the
  segment, 3 -> triangle centroid, 4 -> area centroid of FL-FR-RR-RL. Offset = whole-body CoM - centroid (x forward, y left),
  steady-state robot means; 'inside' = share of steady-state steps with the CoM inside the polygon (3-4 legs only)."""
import json, sys
import numpy as np

fs, fg, pair = sys.argv[1:4]; outp = sys.argv[4] if len(sys.argv) > 4 else None
LEGS = ["FL", "FR", "RL", "RR"]; TY = ["hip", "thigh", "calf"]


def load(f):
    d = np.load(f)
    r = {k: d[k] for k in d.files}
    for k in r:
        if r[k].dtype == np.float16:
            r[k] = r[k].astype(np.float32)
    return r


def derive(d):
    n, T = d["wl"].shape; on = int(d["onset"]); dt = float(d["step_dt"])
    wl = d["wl"].astype(bool)
    tr, tp = np.tan(d["rp"][..., 0]), np.tan(d["rp"][..., 1]); gz = 1.0 / np.sqrt(1 + tr ** 2 + tp ** 2)
    upr = wl & (gz > 0.866) & (d["h"][..., 0] > 0.25)
    cmd = d["cmd"][..., :2]; cn = np.linalg.norm(cmd, axis=-1)
    along = (d["v"] * cmd).sum(-1) / np.maximum(cn, 1e-6)
    w = upr.copy(); w[:, :on] = False; w[:, T - 1] = False
    nw = w.sum(1)
    al = (along * w).sum(1) / np.maximum(nw, 1); cm = (cn * w).sum(1) / np.maximum(nw, 1)
    surv = wl[:, T - 2]; upe = upr[:, T - 2]
    drv = upe & ((al >= 0.5 * cm) | (cm < 0.2))
    cls = np.where(upe & drv, 0, np.where(upe, 1, 2))
    dead = d["health"] == 0
    return dict(n=n, T=T, on=on, dt=dt, wl=wl, upr=upr, along=along, cn=cn, cls=cls, dead=dead[0], al=al, cm=cm, surv=surv)


def rmean(x, m):   # robot time-mean of x (n, T, ...) over mask m (n, T)
    mm = m.reshape(m.shape + (1,) * (x.ndim - 2)).astype(np.float32)
    s = (x * mm).sum(1); c = mm.sum(1)
    return np.where(c > 0, s / np.maximum(c, 1), np.nan), (c.reshape(c.shape[0], -1)[:, 0] > 0)


def poly_centroid(P):   # P (..., k, 2) ordered
    k = P.shape[-2]
    if k == 1:
        return P[..., 0, :]
    if k == 2:
        return P.mean(-2)
    if k == 3:
        return P.mean(-2)
    x, y = P[..., 0], P[..., 1]; x1, y1 = np.roll(x, -1, -1), np.roll(y, -1, -1)
    cr = x * y1 - x1 * y; A = cr.sum(-1) / 2
    cx = ((x + x1) * cr).sum(-1) / (6 * A); cy = ((y + y1) * cr).sum(-1) / (6 * A)
    return np.stack([cx, cy], -1)


def inside(P, q):   # convex polygon (k >= 3, ordered), point q; sign test
    k = P.shape[-2]; s = []
    for i in range(k):
        a, b = P[..., i, :], P[..., (i + 1) % k, :]
        s.append((b[..., 0] - a[..., 0]) * (q[..., 1] - a[..., 1]) - (b[..., 1] - a[..., 1]) * (q[..., 0] - a[..., 0]))
    s = np.stack(s, -1)
    return (s >= 0).all(-1) | (s <= 0).all(-1)


def steady(d, e, win=None):
    T = e["T"]; m = e["wl"].copy()
    if win is None:
        m[:, :T - 251] = False; m[:, T - 1] = False
    else:
        m[:, :win[0]] = False; m[:, win[1]:] = False
    q = d["q"]; fz = np.clip(d["fz"], 0, None); fs_ = fz.sum(-1)
    ls = fz / np.maximum(fs_[..., None], 1e-6); mls = m & (fs_ > 1.0)
    out = {}
    out["h"], ok = rmean(d["h"][..., 0], m); out["roll"] = rmean(np.degrees(d["rp"][..., 0]), m)[0]; out["pitch"] = rmean(np.degrees(d["rp"][..., 1]), m)[0]
    out["load"] = rmean(ls, mls)[0]
    for i, L in enumerate(LEGS):
        for j, t_ in enumerate(TY):
            out[f"q_{L}_{t_}"] = rmean(q[..., 4 * j + i], m)[0]
        out[f"wheel_{L}"] = rmean(d["dq"][..., 12 + i], m)[0]
    names = [str(x) for x in d["cont_bodies"]]; c = d["cont"]
    hd = [i for i, nm in enumerate(names) if nm.startswith("Head")]
    out["c_head"] = rmean(c[..., hd].max(-1), m)[0]
    for i, nm in enumerate(names):
        if not nm.startswith("Head"):
            out["c_" + nm] = rmean(c[..., i], m)[0]
    out["fwd"] = rmean(e["along"], m)[0]; out["cmd"] = rmean(e["cn"], m)[0]
    # geometry
    cap = [i for i in range(4) if not (e["dead"][4 + i] or e["dead"][8 + i])]
    order = [i for i in (0, 1, 3, 2) if i in cap]
    feet = d["feet"].reshape(d["feet"].shape[:2] + (4, 2))
    P = feet[:, :, order, :]; cen = poly_centroid(P); off = d["com"] - cen
    out["off_x"] = rmean(off[..., 0], m)[0]; out["off_y"] = rmean(off[..., 1], m)[0]
    out["off_n"] = rmean(np.linalg.norm(off, axis=-1), m)[0]
    if len(order) >= 3:
        out["inside"] = rmean(inside(P, d["com"]).astype(np.float32), m)[0]
    return out, ok, [LEGS[i] for i in order]


def transient(d, e):
    on = e["on"]; out = {}
    fz = np.clip(d["fz"], 0, None); fs_ = fz.sum(-1); ls = fz / np.maximum(fs_[..., None], 1e-6)
    hl = [i for i in range(4) if not any(e["dead"][4 * j + i] for j in range(4))]
    for b in range(25):
        sl = slice(on + 2 * b, on + 2 * b + 2); m = e["wl"][:, sl]
        out[f"b{b}_roll"] = rmean(np.degrees(d["rp"][:, sl, 0]), m)[0]; out[f"b{b}_pitch"] = rmean(np.degrees(d["rp"][:, sl, 1]), m)[0]
        out[f"b{b}_h"] = rmean(d["h"][:, sl, 0], m)[0]
        lsb = rmean(ls[:, sl], m & (fs_[:, sl] > 1.0))[0]
        for i, L in enumerate(LEGS):
            out[f"b{b}_load_{L}"] = lsb[:, i]
        for i in hl:
            for j, t_ in enumerate(TY + ["wheel"]):
                out[f"b{b}_act_{LEGS[i]}_{t_}"] = rmean(d["act"][:, sl, 4 * j + i], m)[0]
        if b < 5:   # 12-10 coordinator: all 16 actions and roll / pitch rates in the first 0.2 s
            for i in range(4):
                for j, t_ in enumerate(TY + ["wheel"]):
                    out[f"e{b}_act_{LEGS[i]}_{t_}"] = rmean(d["act"][:, sl, 4 * j + i], m)[0]
            sp = slice(on + 2 * b - 1, on + 2 * b + 1)
            rate = np.degrees(d["rp"][:, sl] - d["rp"][:, sp]) / e["dt"]; mr = m & e["wl"][:, sp]
            out[f"e{b}_rollrate"] = rmean(rate[..., 0], mr)[0]; out[f"e{b}_pitchrate"] = rmean(rate[..., 1], mr)[0]
    c = d["cont"][:, on:].max(-1) > 0
    first = np.where(c.any(1), c.argmax(1), -1)
    out["first_contact_s"] = np.where(first >= 0, first * e["dt"], np.nan)
    return out, hl


def cm(v, sel):
    v = v[sel]; v = v[~np.isnan(v)]
    return (float(v.mean()) if len(v) else float("nan")), len(v)


S, G = load(fs), load(fg); eS, eG = derive(S), derive(G)
assert (eS["dead"] == eG["dead"]).all()
dset = "+".join(str(i) for i in np.nonzero(eS["dead"])[0])
aS, okS, cap = steady(S, eS); aG, okG, _ = steady(G, eG); pS, okpS, _ = steady(S, eS, (0, eS["on"])); pG, okpG, _ = steady(G, eG, (0, eG["on"])); bS, hl = transient(S, eS); bG, _ = transient(G, eG)
CL = ["(i) upright+driving", "(ii) upright, not driving", "(iii) fallen / not upright"]
L = [f"## §7.35 pair {pair} (dead {dset}; load-capable legs {cap}; healthy legs {[LEGS[i] for i in hl]})", ""]
L.append("| class | specialist n | generalist n |"); L.append("|---|---|---|")
for c in range(3):
    L.append(f"| {CL[c]} | {(eS['cls'] == c).sum()} | {(eG['cls'] == c).sum()} |")
L += ["", "**A. steady state (last 5 s, valid steps)** — cell: specialist / generalist (robots with data)", ""]
keys = [k for k in aS if k not in ("load",)]
L.append("| quantity | " + " | ".join(CL) + " |"); L.append("|---|---|---|---|")
rows = [("h", "base height m"), ("roll", "roll deg"), ("pitch", "pitch deg"), ("fwd", "forward speed m/s"), ("cmd", "|cmd| m/s")]
rows += [(f"load{i}", f"load share {LEGS[i]}") for i in range(4)]
rows += [(f"q_{Lg}_{t_}", f"{Lg} {t_} rad") for Lg in LEGS for t_ in TY] + [(f"wheel_{Lg}", f"{Lg} wheel rad/s") for Lg in LEGS]
rows += [(k, k.replace("c_", "contact frac ")) for k in aS if k.startswith("c_")]
rows += [("off_x", "CoM - polygon centroid x m"), ("off_y", "CoM - centroid y m"), ("off_n", "|CoM - centroid| m")] + ([("inside", "CoM inside polygon frac")] if "inside" in aS else [])
get = lambda a, k: a["load"][:, int(k[4])] if k.startswith("load") else a[k]
Aout = {}
for k, nm in rows:
    cells = []
    for c in range(3):
        s_, ns = cm(get(aS, k), (eS["cls"] == c) & okS); g_, ng = cm(get(aG, k), (eG["cls"] == c) & okG)
        cells.append(f"{s_:.3f} / {g_:.3f} ({ns}/{ng})"); Aout[f"{k}|{c}"] = (s_, g_, ns, ng)
    L.append(f"| {nm} | " + " | ".join(cells) + " |")
# A0: the 5 s BEFORE the fault (steps 0 .. onset-1; includes the start from the reset pose), same robot classes (by outcome)
L += ["", "**A0. before the fault (0-5 s, healthy; valid steps; includes the start from the reset pose)** — cell: specialist / generalist", ""]
L.append("| quantity | " + " | ".join(CL) + " |"); L.append("|---|---|---|---|")
rows0 = [("h", "base height m"), ("roll", "roll deg"), ("pitch", "pitch deg"), ("fwd", "forward speed m/s"), ("cmd", "|cmd| m/s")]
rows0 += [(f"load{i}", f"load share {LEGS[i]}") for i in range(4)]
rows0 += [(f"q_{Lg}_{t_}", f"{Lg} {t_} rad") for Lg in LEGS for t_ in TY] + [(f"wheel_{Lg}", f"{Lg} wheel rad/s") for Lg in LEGS]
A0out = {}
for k, nm in rows0:
    cells = []
    for c in range(3):
        s_, ns = cm(get(pS, k), (eS["cls"] == c) & okpS); g_, ng = cm(get(pG, k), (eG["cls"] == c) & okpG)
        cells.append(f"{s_:.3f} / {g_:.3f} ({ns}/{ng})"); A0out[f"{k}|{c}"] = (s_, g_, ns, ng)
    L.append(f"| {nm} | " + " | ".join(cells) + " |")
# B: compact table at 0, 0.2, 0.4, 0.6, 0.8, 0.96 s for class (i) and (iii); full binned values in the json
L += ["", "**B. transient (0-1 s after onset; 40 ms bins; shown every 5th bin = 0.2 s; full series in json)** — cell: specialist / generalist, all robots valid in the bin", ""]
L.append("| t after onset (s) | roll deg | pitch deg | height m | load FL / FR / RL / RR (spec) | load FL / FR / RL / RR (gen) |"); L.append("|---|---|---|---|---|---|")
allS, allG = np.ones(eS["n"], bool), np.ones(eG["n"], bool)
Bout = {}
for b in range(25):
    vals = {}
    for k in [k for k in bS if k.startswith(f"b{b}_")]:
        vals[k] = (cm(bS[k], allS)[0], cm(bG[k], allG)[0])
    Bout.update(vals)
    if b % 5 == 0 or b == 24:
        r = lambda q: f"{vals[f'b{b}_{q}'][0]:.2f} / {vals[f'b{b}_{q}'][1]:.2f}"
        ls_ = lambda w: " / ".join(f"{vals[f'b{b}_load_{Lg}'][w]:.2f}" for Lg in LEGS)
        L.append(f"| {0.04 * b:.2f} | {r('roll')} | {r('pitch')} | {r('h')} | {ls_(0)} | {ls_(1)} |")
fcS, fcG = bS["first_contact_s"], bG["first_contact_s"]
L.append("")
L.append(f"- first non-wheel contact after onset: specialist {np.isfinite(fcS).mean():.3f} of robots ever, {np.nanmean(np.where(fcS <= 1, 1, 0)[np.isfinite(fcS)]) if np.isfinite(fcS).any() else float('nan'):.3f} of those within 1 s, median {np.nanmedian(fcS) if np.isfinite(fcS).any() else float('nan'):.2f} s; "
         f"generalist {np.isfinite(fcG).mean():.3f}, {np.nanmean(np.where(fcG <= 1, 1, 0)[np.isfinite(fcG)]) if np.isfinite(fcG).any() else float('nan'):.3f}, median {np.nanmedian(fcG) if np.isfinite(fcG).any() else float('nan'):.2f} s")
# healthy-leg actions: mean over 0-0.2 s and 0.2-1 s
L.append("- healthy-leg actions (policy output, all robots; mean over 0-0.2 s / 0.2-1 s after onset), specialist vs generalist:")
for i in hl:
    for t_ in TY + ["wheel"]:
        k = f"act_{LEGS[i]}_{t_}"
        a0 = [np.nanmean([Bout[f"b{b}_{k}"][w] for b in range(5)]) for w in (0, 1)]; a1 = [np.nanmean([Bout[f"b{b}_{k}"][w] for b in range(5, 25)]) for w in (0, 1)]
        L.append(f"  - {LEGS[i]} {t_}: {a0[0]:.2f} / {a0[1]:.2f} ; {a1[0]:.2f} / {a1[1]:.2f}")


def top3(Aspec, Agen, sS, sG, keys_, label):
    res = []
    for k in keys_:
        vs, vg = Aspec(k)[sS], Agen(k)[sG]; vs, vg = vs[~np.isnan(vs)], vg[~np.isnan(vg)]
        if len(vs) < 5 or len(vg) < 5:
            continue
        sd = np.concatenate([vs, vg]).std() + 1e-9; dlt = vs.mean() - vg.mean(); res.append((abs(dlt) / sd, k, dlt, vs.mean(), vg.mean()))
    res.sort(reverse=True)
    return f"{label}: " + "; ".join(f"{k} {s_:.3f} vs {g_:.3f} (diff {d_:+.3f}, {z:.2f} pooled sd)" for z, k, d_, s_, g_ in res[:3])


akeys = [k for k, _ in rows]
bkeys = [k for k in bS if k != "first_contact_s" and not k.startswith("e")]
L += ["", "**B2. first 0.2 s after onset (40 ms bins), all robots: action difference specialist - generalist (policy output units) and roll / pitch rate (deg/s, specialist / generalist)**", ""]
L.append("| action | " + " | ".join(f"{0.04 * b:.2f} s" for b in range(5)) + " |"); L.append("|---|" + "---|" * 5)
for Lg in LEGS:
    for t_ in TY + ["wheel"]:
        L.append(f"| {Lg} {t_} | " + " | ".join(f"{cm(bS[f'e{b}_act_{Lg}_{t_}'], allS)[0] - cm(bG[f'e{b}_act_{Lg}_{t_}'], allG)[0]:+.2f}" for b in range(5)) + " |")
for q in ("rollrate", "pitchrate"):
    L.append(f"| {q} deg/s | " + " | ".join(f"{cm(bS[f'e{b}_{q}'], allS)[0]:.1f} / {cm(bG[f'e{b}_{q}'], allG)[0]:.1f}" for b in range(5)) + " |")
L += ["", "**C. three largest differences (|diff| / pooled robot sd)**", ""]
for c, nm in ((0, "class (i)"), (None, "all robots")):
    sS = (eS["cls"] == c) if c is not None else allS; sG = (eG["cls"] == c) if c is not None else allG
    L.append("- " + top3(lambda k: get(aS, k), lambda k: get(aG, k), sS & okS, sG & okG, akeys, f"A {nm}"))
    L.append("- " + top3(lambda k: bS[k], lambda k: bG[k], sS, sG, bkeys, f"B {nm}"))
txt = "\n".join(L)
print(txt)
if outp:
    open(outp + ".md", "w", encoding="utf-8").write(txt + "\n")
    json.dump(dict(pair=pair, dead=dset, cap=cap, healthy=[LEGS[i] for i in hl], A=Aout, A0=A0out, B={k: v for k, v in Bout.items()},
                   n_cls_spec=[int((eS["cls"] == c).sum()) for c in range(3)], n_cls_gen=[int((eG["cls"] == c).sum()) for c in range(3)]),
              open(outp + ".json", "w"), default=float)
