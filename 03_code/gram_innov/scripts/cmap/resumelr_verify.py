"""12-14 §7.75 reviewer ruling 2: read-out of the GRAM_RESUME_LR verification run (R18LSC model_13000 resumed for 50 it, R18LSCV).
Reference band = per-iteration min..max of the ORIGINAL R18LSC run over iterations 12950..13100 (fixed in advance).
Quantities (TensorBoard of each run): Loss/learning_rate, Train/mean_reward, Policy/mean_noise_std, Loss/value_function, Loss/surrogate;
[GRADNORM] adapt mean from the console logs (logged every 100 updates in the original; in the verification run update 0 of the process).
Counted window of the verification run: lr / noise / value / surrogate / gradnorm from its first iteration (13000);
reward (and episode length, reported only) from iteration >= RSTART (see §7.75: the reward buffer starts empty and the first ~42 iterations
contain episodes cut short by the random episode-length start). KL is not logged by this code (no TensorBoard tag, no console line).
Verdict: PASS if every counted per-iteration value lies inside the band, else FAIL listing each value outside.
Usage: resumelr_verify.py <orig run dir> <orig console log> <verif run dir> <verif console log> [RSTART]   |   resumelr_verify.py band ..."""
import glob, re, sys
from tensorboard.backend.event_processing.event_accumulator import EventAccumulator
TAGS = ["Loss/learning_rate", "Train/mean_reward", "Policy/mean_noise_std", "Loss/value_function", "Loss/surrogate", "Train/mean_episode_length"]
LO, HI = 12950, 13100
GLO, GHI = 12500, 13500   # [GRADNORM] is logged every 100 updates: 12950..13100 holds only 2 values -> proposed wider band (11 values)


def tb(d):
    out = {t: {} for t in TAGS}
    for f in sorted(glob.glob(d + "/events.out.tfevents.*")):
        ea = EventAccumulator(f, size_guidance={"scalars": 0}); ea.Reload()
        for t in TAGS:
            if t in ea.Tags()["scalars"]:
                for e in ea.Scalars(t): out[t][e.step] = e.value
    return out


def gradnorm(log):
    r = {}
    for l in open(log, errors="ignore"):
        m = re.search(r"\[GRADNORM\] update (\d+) .*adapt mean ([0-9.]+)", l)
        if m: r[int(m.group(1))] = float(m.group(2))
    return r


def main():
    od, ol = sys.argv[1], sys.argv[2]
    o = tb(od); og = gradnorm(ol)
    band = {}
    for t in TAGS:
        v = [o[t][s] for s in range(LO, HI + 1) if s in o[t]]
        band[t] = (min(v), max(v), len(v))
    gv = [og[s] for s in og if GLO <= s <= GHI]
    band["GRADNORM adapt mean"] = (min(gv), max(gv), len(gv)) if gv else (float("nan"),) * 2 + (0,)
    print(f"reference band, original run iterations {LO}..{HI} (GRADNORM {GLO}..{GHI}) (per-iteration min .. max, n; median reported only):")
    import statistics as stt
    med = {t: stt.median([o[t][s] for s in range(LO, HI + 1) if s in o[t]]) for t in TAGS}
    for k, (a, b, n) in band.items(): print(f"  {k:28s} {a:.6g} .. {b:.6g}  (n {n})" + (f"  median {med[k]:.6g}" if k in med else ""))
    if len(sys.argv) < 5: return
    vd, vl = sys.argv[3], sys.argv[4]; RS = int(sys.argv[5]) if len(sys.argv) > 5 else 13045
    v = tb(vd); vg = gradnorm(vl); bad = []
    print(f"verification run {vd}: iterations {min(v['Loss/learning_rate'], default=None)}..{max(v['Loss/learning_rate'], default=None)}; reward counted from {RS}")
    for t in TAGS:
        a, b, _ = band[t]; steps = sorted(v[t])
        cnt = [s for s in steps if (s >= RS if t in ("Train/mean_reward", "Train/mean_episode_length") else True)]
        out = [(s, v[t][s]) for s in cnt if not (a <= v[t][s] <= b)]
        rep = t == "Train/mean_episode_length"
        print(f"  {t:28s} counted {len(cnt)}: min {min(v[t][s] for s in cnt):.6g} max {max(v[t][s] for s in cnt):.6g} median "
              f"{stt.median([v[t][s] for s in cnt]):.6g} (original {med[t]:.6g}); outside band {len(out)}"
              + (" (reported only)" if rep else "") + (f": {[(s, round(x, 6)) for s, x in out[:8]]}" if out else ""))
        if out and not rep: bad.append(t)
        print("    side by side (verif it: verif / original it+1): " + ", ".join(
            f"{s}: {v[t][s]:.4g}/{o[t].get(s + 1, float('nan')):.4g}" for s in steps[:3] + steps[-3:]))
    a, b, _ = band["GRADNORM adapt mean"]
    gout = [(s, x) for s, x in vg.items() if not (a <= x <= b)]
    print(f"  GRADNORM adapt mean          values {sorted(vg.items())}; outside band {gout}")
    if gout: bad.append("GRADNORM")
    if not any(len(v[t]) for t in TAGS): bad.append("no TensorBoard data")
    print("KL: not logged by this code (no TensorBoard tag, no console line) -> not compared")
    print("VERDICT " + ("PASS" if not bad else "FAIL: " + ", ".join(bad)))


main()
