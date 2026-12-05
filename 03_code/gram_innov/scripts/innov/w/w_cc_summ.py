"""Summarise command-governor runs (W_CMDCLIP, 12-05): python w_cc_summ.py <results/w root> <dir1> [dir2 ...] [--mode gram]
Per scenario: survival, return/30, velocity error against the ORIGINAL (unclipped) command (xy norm, yaw rate), the same against
the clipped command, binned by |vy_orig| at onset (<0.3, 0.3-0.7, >0.7). For single-leg faults also by the faulted leg:
lateral command toward / away from the faulted leg's side (legs FL, RL are on +y), and front / rear leg.
Per-env errors are means over that env's alive steps after onset (envs that fall contribute their pre-fall steps)."""
import glob, json, os, sys
import numpy as np

args = [a for a in sys.argv[1:] if not a.startswith("--")]
mode = sys.argv[sys.argv.index("--mode") + 1] if "--mode" in sys.argv else "gram"
if "--mode" in sys.argv:
    args.remove(mode)
root, dirs = args[0], args[1:]
SIDE = np.array([1, -1, 1, -1])   # FL FR RL RR: +1 = left (+y)
FRONT = np.array([1, 1, 0, 0])


def stats(z, m):
    """trk_o / trk_c: tracking reward (env formula) against the original / clipped command, as a fraction of its maximum over the
    post-onset window (a fall forfeits the rest); prog: whole-window mean of v . unit(original cmd) / |original cmd| (0 after a fall),
    envs with |original cmd_xy| < 0.1 excluded."""
    if m.sum() == 0:
        return "n=0"
    win = 20.0 - z["_onset"] * 0.02
    c = np.linalg.norm(z[mode + "_cmd_onset"][:, :2], axis=1)
    pm = m & (c >= 0.1)
    prog = (z[mode + "_sum_prog"] / win / np.maximum(c, 1e-6))[pm].mean() if pm.any() else np.nan
    return (f"n={m.sum()} surv={z[mode + '_surv'][m].mean():.3f} trk_o={(z[mode + '_sum_trk_orig'][m] / (1.5 * win)).mean():.3f} "
            f"prog={prog:.3f} verr_o={z[mode + '_verr_orig'][m].mean():.3f} werr_o={z[mode + '_werr_orig'][m].mean():.3f} "
            f"trk_c(inflated)={(z[mode + '_sum_trk_clip'][m] / (1.5 * win)).mean():.3f} ret(inflated)={z[mode + '_ret'][m].mean():.3f} "
            f"verr_c={z[mode + '_vel_err'][m].mean():.3f}")


for d in dirs:
    for f in sorted(glob.glob(os.path.join(root, d, "*.npz"))):
        tag = os.path.basename(f)[:-4]
        z = dict(np.load(f)); j = json.load(open(f[:-4] + ".json")); z["_onset"] = j["onset"]
        if mode + "_verr_orig" not in z:
            print(d, tag, "no governor logging"); continue
        n = len(z[mode + "_surv"]); allm = np.ones(n, bool)
        vy = z[mode + "_cmd_onset"][:, 1]; avy = np.abs(vy)
        print(f"{d}\t{tag}\tall\t{stats(z, allm)}")
        for lo, hi in [(0, 0.3), (0.3, 0.7), (0.7, 9)]:
            print(f"{d}\t{tag}\t|vy|{lo}-{hi}\t{stats(z, (avy >= lo) & (avy < hi))}")
        if j["fault"] != "none":
            leg = z["act_leg"][z["fact"]]
            tow = vy * SIDE[leg] > 0
            for nm, m in [("toward_|vy|>0.3", tow & (avy > 0.3)), ("away_|vy|>0.3", ~tow & (avy > 0.3)),
                          ("toward_|vy|>0.7", tow & (avy > 0.7)), ("away_|vy|>0.7", ~tow & (avy > 0.7)),
                          ("front_leg", FRONT[leg] == 1), ("rear_leg", FRONT[leg] == 0),
                          ("front_|vy|>0.7", (FRONT[leg] == 1) & (avy > 0.7)), ("rear_|vy|>0.7", (FRONT[leg] == 0) & (avy > 0.7))]:
                print(f"{d}\t{tag}\t{nm}\t{stats(z, m)}")
