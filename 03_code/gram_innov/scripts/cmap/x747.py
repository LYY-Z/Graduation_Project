"""12-11 §7.47 item 4 reader: per-window training statistics from TensorBoard events (+ the console mirror metric).
Usage: x747.py <start> <end> <window> <run tag> [<run tag> ...]   (tag without go2w_, as x742.py)
Per window [a, a+window): mean episode length, mean lin-vel tracking, lr mean / min / max and share of its at the floor 1e-5,
action noise std mean, value loss mean, surrogate loss mean, and the [SYM]/[MLOSS] mirror metric printed at it a+window
(or the last print inside the window). Lists the Loss/* scalar tags found, so a missing quantity is visible."""
import glob, re, sys
from tensorboard.backend.event_processing.event_accumulator import EventAccumulator

I = "/data3/robotic_dog/lyy_ws/gram_innov"
a0, a1, W = int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3])
for tag in sys.argv[4:]:
    ds = sorted(glob.glob(f"{I}/runs/unitree_go2w_custom/*_go2w_{tag}"))
    if not ds:
        print(f"{tag}: no run dir"); continue
    ea = EventAccumulator(ds[-1], size_guidance={"scalars": 0}); ea.Reload()
    tags = ea.Tags()["scalars"]
    print(f"\n### {tag}  ({ds[-1].rsplit('/', 1)[-1]}); Loss tags: {[t for t in tags if t.startswith('Loss/')]}")

    def ser(key):
        m = [t for t in tags if t == key or t.endswith("/" + key)]
        return {e.step: e.value for e in ea.Scalars(m[0])} if m else {}
    S = dict(len=ser("Train/mean_episode_length"), trk=ser("track_lin_vel_xy_exp"), lr=ser("Loss/learning_rate"),
             std=ser("Policy/mean_noise_std"), vl=ser("Loss/value_function"), sur=ser("Loss/surrogate"))
    mir = {}
    try:
        for l in open(f"{I}/runs/_console/go2w_{tag}.log", "rb"):
            mm = re.search(rb"\[(SYM|MLOSS)\] it (\d+): mirror loss .* mean ([0-9.eE+-]+)", l)
            if mm:
                mir[int(mm.group(2))] = float(mm.group(3))
    except OSError:
        pass
    print("| window | ep len | track lin | lr mean | lr min / max | at floor | noise std | value loss | surrogate | mirror metric |")
    print("|---|---|---|---|---|---|---|---|---|---|")
    for a in range(a0, a1, W):
        b = min(a + W, a1)

        def mean(s):
            v = [x for k, x in s.items() if a <= k < b]
            return sum(v) / len(v) if v else float("nan")
        lv = [x for k, x in S["lr"].items() if a <= k < b]
        mk = [k for k in mir if a < k <= b]
        mc = f"{mir[max(mk)]:.4f} (it {max(mk)})" if mk else "–"
        print(f"| {a}-{b - 1} | {mean(S['len']):.0f} | {mean(S['trk']):.3f} | {mean(S['lr']):.2e} | "
              + (f"{min(lv):.1e} / {max(lv):.1e} | {sum(x <= 1.01e-5 for x in lv) / len(lv):.2f}" if lv else "– | –")
              + f" | {mean(S['std']):.2f} | {mean(S['vl']):.4f} | {mean(S['sur']):.4f} | {mc} |")
