"""Command- and joint-level analysis of w_eval npz (gram mode): python w_cmd.py <dir> <tag> ..."""
import json, sys
import numpy as np
d = sys.argv[1]
for tag in sys.argv[2:]:
    j = json.load(open(f"{d}/{tag}.json")); z = np.load(f"{d}/{tag}.npz"); kind = np.array(j["kind"]); names = j["actuators"]
    fact = z["fact"]; k = kind[fact] if j["fault"] != "none" else np.array(["all"] * len(fact)); leg = z["act_leg"][fact]
    cmd, vel, ret, surv = z["gram_cmd"], z["gram_vel"], z["gram_ret"], z["gram_surv"]
    ax, ay = np.abs(cmd[:, 0]), np.abs(cmd[:, 1])
    print(f"\n== {tag} ({j['task'][-8:]}, fault={j['fault']})  return / survival / tracking gain (v.c/|c|^2)")
    print("kind   | all            | |vy|<0.3        | |vy|>0.7        | |vx|<0.3        | |vx|>0.7        | fwd(vx>0.3)  | back(vx<-0.3)")
    gain = (vel[:, :2] * cmd[:, :2]).sum(1) / (cmd[:, :2] ** 2).sum(1).clip(1e-3)
    for g in sorted(set(k)):
        m = k == g
        def c(mm):
            mm = m & mm
            return f"{ret[mm].mean():.2f}/{surv[mm].mean():.2f}/{np.median(gain[mm]):.2f}" if mm.sum() > 20 else "   -   "
        print(f"{g:6s} | {c(ax>=0)} | {c(ay<0.3)} | {c(ay>0.7)} | {c(ax<0.3)} | {c(ax>0.7)} | {c(cmd[:,0]>0.3)} | {c(cmd[:,0]<-0.3)}")
    if j["fault"] != "none":
        jp = z["gram_jpos"]; sd = np.sqrt(np.clip(z["gram_jpos_sq"] - jp ** 2, 0, None)); lim = z["jlim"]; dft = z["jdefault"]
        print("faulted joint angle: mean / within-episode std / default / limits ;  same joint on healthy legs (mean, std)")
        for g in ["hip", "thigh", "calf"]:
            ids = [a for a in range(jp.shape[1]) if kind[a] == g]
            fm, fs, om, os_ = [], [], [], []
            for a in ids:
                m = (fact == a) & (z["gram_steps"] > 200)
                if m.sum() < 5: continue
                fm.append(np.abs(jp[m, a]).mean() if g == "hip" else jp[m, a].mean()); fs.append(sd[m, a].mean())
                oth = [b for b in ids if b != a]
                om.append(np.abs(jp[m][:, oth]).mean() if g == "hip" else jp[m][:, oth].mean()); os_.append(sd[m][:, oth].mean())
            if fm:
                a0 = ids[0]
                print(f"  {g:5s}: fault {np.mean(fm):+.2f} / {np.mean(fs):.2f}   default {dft[a0]:+.2f}  limits [{lim[a0,0]:+.2f},{lim[a0,1]:+.2f}]   healthy {np.mean(om):+.2f} / {np.mean(os_):.2f}")
        if "gram_wheel_tau" in z and z["gram_wheel_tau"].shape[1] == 4:
            wt = z["gram_wheel_tau"]; wv = z["gram_wheel_vel"]; ar = np.arange(len(fact))
            for g in sorted(set(k)):
                m = k == g
                print(f"  {g:5s}: wheel |tau| fault-leg {wt[ar, leg][m].mean():.2f} others {((wt.sum(1) - wt[ar, leg]) / 3)[m].mean():.2f} ; load share {(z['gram_foot_fz'][ar, leg] / z['gram_foot_fz'].sum(1).clip(1e-6))[m].mean():.3f}")
