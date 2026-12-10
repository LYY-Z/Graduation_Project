"""12-10 S7.42 reader: training-curve values at given iterations, one row per (run, it).
Usage: x742.py <its comma-separated> <run tag> [<run tag> ...]   (tag without the go2w_ prefix, e.g. mid64hp_s1)
Run dir = last runs/unitree_go2w_custom/*_go2w_<tag>; console log = runs/_console/go2w_<tag>.log.
From TensorBoard events (all scalars the runner writes): Train/mean_episode_length, Train/mean_reward,
Episode/...track_lin_vel_xy_exp, Episode/...track_ang_vel_z_exp, Loss/value_function, Loss/learning_rate,
Policy/mean_noise_std. From the console log: the mirror metric printed every 100 it ([SYM] it N: ... mean x for the
augmentation runs, [MLOSS] it N: ... mean x for the mirror-loss runs; '-' for runs without either).
If an iteration is missing from the events the nearest logged iteration <= it is used and marked with '~'.
KL per update is not written by the runner (gram_ppo.py computes kl_mean only to adapt the lr), so it is not in the table.
"""
import glob, os, re, sys
from tensorboard.backend.event_processing.event_accumulator import EventAccumulator

I = "/data3/robotic_dog/lyy_ws/gram_innov"
its = [int(x) for x in sys.argv[1].split(",")]
cols = [("ep len", "Train/mean_episode_length", "{:.0f}"), ("track lin", "track_lin_vel_xy_exp", "{:.3f}"),
        ("track yaw", "track_ang_vel_z_exp", "{:.3f}"), ("reward", "Train/mean_reward", "{:.2f}"),
        ("value loss", "Loss/value_function", "{:.4f}"), ("lr", "Loss/learning_rate", "{:.2e}"),
        ("noise std", "Policy/mean_noise_std", "{:.2f}")]
print("| run | it | " + " | ".join(c[0] for c in cols) + " | mirror metric |")
print("|---|---|" + "---|" * (len(cols) + 1))
lrs = []
for tag in sys.argv[2:]:
    lab = tag.rstrip("/").rsplit("/", 1)[-1]
    # a tag containing "/" is a glob for the run dir itself (e.g. MoE-FT runs under moe_ws/logs/moe_ft_go2w/)
    ds = sorted(glob.glob(tag)) if "/" in tag else sorted(glob.glob(f"{I}/runs/unitree_go2w_custom/*_go2w_{tag}"))
    if not ds:
        print(f"| {lab} | no run dir |"); continue
    ea = EventAccumulator(ds[-1], size_guidance={"scalars": 0}); ea.Reload()
    tags = ea.Tags()["scalars"]
    ser = {}
    for name, key, _ in cols:
        m = [t for t in tags if t == key or t.endswith("/" + key)]
        if not m and name == "noise std":   # rsl-rl 5.5.1 (MoE-FT) names it differently
            m = [t for t in tags if "std" in t.lower() and ("Policy/" in t or "Train/" in t)]
        ser[name] = {e.step: e.value for e in ea.Scalars(m[0])} if m else {}
    mir = {}
    lp = f"{I}/runs/_console/go2w_{tag}.log"
    if os.path.exists(lp):
        for l in open(lp, "rb"):
            mm = re.search(rb"\[(SYM|MLOSS)\] it (\d+): mirror loss .* mean ([0-9.eE+-]+)", l)
            if mm:
                mir[int(mm.group(2))] = (mm.group(1).decode(), float(mm.group(3)))
    for it in its:
        cells = []
        for name, _, fmt in cols:
            s = ser[name]
            if not s:
                cells.append("–"); continue
            ks = [k for k in s if k <= it]
            if not ks:
                cells.append("–"); continue
            k = max(ks)
            cells.append(("" if k == it else "~") + fmt.format(s[k]))
        mk = [k for k in mir if k <= it and it - k < 100]
        mc = f"{mir[max(mk)][0]} {mir[max(mk)][1]:.4f}" + ("" if max(mk) == it else f" (it {max(mk)})") if mk else "–"
        print(f"| {lab} | {it} | " + " | ".join(cells) + f" | {mc} |")
    lrs.append((lab, ser["lr"]))
print("\nlr over windows (adaptive schedule, desired_kl 0.01: lr / 1.5 if KL > 0.02, x 1.5 if KL < 0.005, clamp [1e-5, 1e-2]):"
      " share of iterations at the floor 1e-5 / median lr")
print("| run | it 0-499 | it 500-1499 | it 1500-end |\n|---|---|---|---|")
for lab, s in lrs:
    out = []
    for a, b in ((0, 500), (500, 1500), (1500, 10 ** 9)):
        v = sorted(x for k, x in s.items() if a <= k < b)
        out.append(f"{sum(x <= 1.01e-5 for x in v) / len(v):.2f} / {v[len(v) // 2]:.2e}" if v else "–")
    print(f"| {lab} | " + " | ".join(out) + " |")
