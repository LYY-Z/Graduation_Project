"""12-07 step 4 item 1: specialist upper bounds, from results/ca/
  SP<k>_t0  = specialist on its own configuration, motors dead from t=0 (mode gram; 2048 robots)
  SP<k>_sw  = M3 drives healthy, configuration dies at 5 s (step 250); modes: gram = M3 alone, sw = specialist takes over at
              the fault step (oracle switch), swdN = specialist takes over N steps (0.02 s) later
  SC<k>_<m> = generalist m (M2 s1/s2, M4 s1/s2) on the same configuration and the same 2048 robots/commands (seed 1, mask seed 11);
              modes gram = deployed, full = teacher latent
Prints markdown: (1) survival/upright and tracking/speed, (2) switch-delay sweep, (3) what each policy does (survivors).
Usage: python ca_sp.py results/ca"""
import os
import sys

import numpy as np

RD = sys.argv[1]
SPCFG = {"a": [4, 8], "b": [8, 12], "c": [8, 11], "d": [4, 5], "e": [0, 4, 8, 12], "f": [4, 8, 11], "g": [3, 4, 6, 11]}
DESC = {"a": "FL thigh+knee", "b": "FL knee+wheel", "c": "diag knees FL+RR", "d": "thighs FL+FR", "e": "whole FL leg",
        "f": "FL thigh+knee + RR knee", "g": "RR hip, FL thigh, RL thigh, RR knee"}
GEN = ["M4s1", "M4s2", "M2s1", "M2s2"]
LEG = ["FL", "FR", "RL", "RR"]; JK = ["hip", "thigh", "knee"]


def ld(name):
    p = os.path.join(RD, name + ".npz")
    return np.load(p) if os.path.exists(p) else None


def upk(d, m):
    return [k for k in d.files if k.startswith(m + "_up") and k[len(m) + 3:].isdigit() and int(k[len(m) + 3:]) > 900][0]


def met(d, m, tp):
    """survival, upright (survived and upright at the end), tracking 0-1, mean speed along the command (m/s)"""
    if d is None or m + "_surv" not in d.files:
        return None
    s = d[m + "_surv"].astype(float); u = s * d[upk(d, m)]
    tr = d[m + "_sum_trk_orig"].astype(float) / (tp * 1.5); sp = d[m + "_sum_prog"].astype(float) / tp
    return s.mean(), u.mean(), tr.mean(), sp.mean()


def c2(x):
    return "-" if x is None else f"{x[0]:.2f} / {x[1]:.2f}"


def c4(x):
    return "-" if x is None else f"{x[2]:.2f} / {x[3]:.2f}"


print("## (1) fault at 5 s while driving, same 2048 robots and commands per configuration: survival / upright\n")
H = ["M3 deployed", "specialist from the fault step (oracle switch)"] + [f"{g} deployed" for g in GEN] + [f"{g} teacher" for g in GEN] + ["specialist, dead from t=0"]
print("| configuration | " + " | ".join(H) + " |"); print("|---|" + "---|" * len(H))
rows = {}
for k, cfg in SPCFG.items():
    sw = ld(f"SP{k}_sw"); t0 = ld(f"SP{k}_t0"); G = {g: ld(f"SC{k}_{g}") for g in GEN}
    r = [met(sw, "gram", 15.0), met(sw, "sw", 15.0)] + [met(G[g], "gram", 15.0) for g in GEN] + [met(G[g], "full", 15.0) for g in GEN] + [met(t0, "gram", 20.0)]
    rows[k] = r
    print(f"| {k}: {DESC[k]} {cfg} | " + " | ".join(c2(x) for x in r) + " |")
print("\n## (1b) same runs: tracking (0-1) / mean speed along the command (m/s), after the fault\n")
print("| configuration | " + " | ".join(H) + " |"); print("|---|" + "---|" * len(H))
for k in SPCFG:
    print(f"| {k}: {DESC[k]} | " + " | ".join(c4(x) for x in rows[k]) + " |")

print("\n## (2) switch delay: the specialist takes over N s after the fault (M3 drives until then): survival / upright\n")
DL = [("gram", "never (M3 only)"), ("sw", "0 s"), ("swd5", "0.1 s"), ("swd15", "0.3 s"), ("swd25", "0.5 s"), ("swd50", "1.0 s")]
print("| configuration | " + " | ".join(h for _, h in DL) + " |"); print("|---|" + "---|" * len(DL))
for k in SPCFG:
    sw = ld(f"SP{k}_sw")
    print(f"| {k}: {DESC[k]} | " + " | ".join(c2(met(sw, m, 15.0)) for m, _ in DL) + " |")


def behave(d, m, sel=None):
    """averages after the fault over robots that survived to the end"""
    s = d[m + "_surv"].astype(bool) & (d[m + "_steps"] > 0)
    if sel is not None:
        s &= sel
    if s.sum() == 0:
        return None
    o = {"n": int(s.sum())}
    o["h"] = d[m + "_height"][s].mean()
    o["tilt"] = np.degrees(np.arcsin(np.clip(d[m + "_tilt"][s].mean(), 0, 1)))
    c = d[m + "_cmd_orig"][s]; v = d[m + "_vel"][s]
    for i, ax in enumerate(("vx", "vy", "wz")):
        sg = np.sign(c[:, i]); ac_ = np.abs(c[:, i]).sum()
        o["r_" + ax] = (v[:, i] * sg).sum() / max(ac_, 1e-6)          # achieved / commanded along each axis
        o["c_" + ax] = np.abs(c[:, i]).mean()
        o["e_" + ax] = d[m + "_" + ("ex", "ey", "ez")[i]][s].mean()   # mean |command - achieved|
    o["jpos"] = d[m + "_jpos"][s].mean(0); o["jsd"] = np.sqrt(np.clip(d[m + "_jpos_sq"][s].mean(0) - o["jpos"] ** 2, 0, None))
    o["duty"] = d[m + "_foot_duty"][s].mean(0); o["fz"] = d[m + "_foot_fz"][s].mean(0)
    return o


print("\n## (3) what the policies do after the fault (robots that survived; means over time after the fault)\n")
print("Speed per axis: achieved / commanded = sum over robots of (mean velocity x sign of mean command) / sum |mean command|; "
      "|err| = mean |command - achieved| (m/s or rad/s); |cmd| = mean |command| (what standing still would score as error).\n")
print("| configuration | policy | n | height m | tilt deg | vx achieved/cmd, abs err (abs cmd) | vy achieved/cmd, abs err (abs cmd) | wz achieved/cmd, abs err (abs cmd) | foot contact share FL FR RL RR | mean foot load N FL FR RL RR |")
print("|---|---|---|---|---|---|---|---|---|---|")
BEH = {}
ref = ld("S3t0_M4s1")
if ref is not None:
    o = behave(ref, "gram", ref["fgrp"] == 0)
    ax = " | ".join(f"{o['r_' + a]:.2f}, {o['e_' + a]:.2f} ({o['c_' + a]:.2f})" for a in ("vx", "vy", "wz"))
    print(f"| no fault (reference) | M4 s1 deployed | {o['n']} | {o['h']:.3f} | {o['tilt']:.1f} | {ax} | " + " ".join(f"{x:.2f}" for x in o["duty"]) + " | " + " ".join(f"{x:.0f}" for x in o["fz"]) + " |")
for k, cfg in SPCFG.items():
    for lab, nm, m in (("specialist from t=0", f"SP{k}_t0", "gram"), ("specialist after switch", f"SP{k}_sw", "sw"),
                       ("M3 deployed", f"SP{k}_sw", "gram"), ("M4 s1 deployed", f"SC{k}_M4s1", "gram"), ("M4 s1 teacher", f"SC{k}_M4s1", "full")):
        d = ld(nm)
        o = behave(d, m) if d is not None else None
        BEH[(k, lab)] = o
        if o is None:
            print(f"| {k} | {lab} | 0 | - | - | - | - | - | - | - |"); continue
        ax = " | ".join(f"{o['r_' + a]:.2f}, {o['e_' + a]:.2f} ({o['c_' + a]:.2f})" for a in ("vx", "vy", "wz"))
        print(f"| {k} | {lab} | {o['n']} | {o['h']:.3f} | {o['tilt']:.1f} | {ax} | " + " ".join(f"{x:.2f}" for x in o["duty"]) + " | " + " ".join(f"{x:.0f}" for x in o["fz"]) + " |")

print("\n## (3b) joints of the leg(s) with a dead motor: mean position (rad) +- spread over time and robots; default and limits; dead joints marked *\n")
d0 = None
for k in SPCFG:
    d0 = ld(f"SP{k}_t0")
    if d0 is not None:
        break
if d0 is not None:
    jd = d0["jdefault"]; jl = d0["jlim"]
    print("| configuration | policy | " + " | ".join(f"{LEG[l]} {JK[j]}" for l in range(4) for j in range(3)) + " |")
    print("|---|---|" + "---|" * 12)
    print("| default (limits) | | " + " | ".join(f"{jd[j * 4 + l]:.2f} ({jl[j * 4 + l][0]:.1f}..{jl[j * 4 + l][1]:.1f})" for l in range(4) for j in range(3)) + " |")
    for k, cfg in SPCFG.items():
        dl = sorted({a % 4 for a in cfg})
        for lab in ("specialist from t=0", "specialist after switch", "M4 s1 deployed"):
            o = BEH.get((k, lab))
            if o is None:
                continue
            cells = []
            for l in range(4):
                for j in range(3):
                    a = j * 4 + l
                    if l not in dl:
                        cells.append("")
                        continue
                    cells.append(f"{'*' if a in cfg else ''}{o['jpos'][a]:.2f} +- {o['jsd'][a]:.2f}")
            print(f"| {k} | {lab} | " + " | ".join(cells) + " |")
