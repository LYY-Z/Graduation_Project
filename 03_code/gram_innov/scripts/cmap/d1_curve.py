"""12-12 D1 / branch B: TensorBoard readout. Usage: d1_curve.py <run dir> [<total its, default 3000>]
Prints: the learning rate of the first logged continuation iterations; the plateau rule of master plan v3 (branch B, N3 / M1):
'flat' = over the LAST 500 iterations, the mean episode reward of the first half and of the second half differ by < 1 %."""
import glob, sys
from tensorboard.backend.event_processing.event_accumulator import EventAccumulator

d = sys.argv[1]; N = int(sys.argv[2]) if len(sys.argv) > 2 else 3000
ea = EventAccumulator(d, size_guidance={"scalars": 0}); ea.Reload()
tags = ea.Tags()["scalars"]
lr_t = [t for t in tags if "learning_rate" in t.lower()]
rw_t = [t for t in tags if t.lower() in ("train/mean_reward",)] or [t for t in tags if "mean_reward" in t.lower() and "time" not in t.lower()]
ep_t = [t for t in tags if t.lower() in ("train/mean_episode_length",)]
print("tags lr", lr_t, "reward", rw_t, "eplen", ep_t)
for t in lr_t[:1]:
    ev = ea.Scalars(t)
    print(f"{t}: first 5 (step, value) {[(e.step, round(e.value, 6)) for e in ev[:5]]}; last {(ev[-1].step, ev[-1].value)}; n {len(ev)}")
for t in rw_t[:1] + ep_t[:1]:
    ev = ea.Scalars(t)
    last = max(e.step for e in ev)
    w = [e for e in ev if e.step > last - 500]
    h1 = [e.value for e in w if e.step <= last - 250]; h2 = [e.value for e in w if e.step > last - 250]
    m1, m2 = sum(h1) / len(h1), sum(h2) / len(h2)
    print(f"{t}: last step {last}; last-500 window first half mean {m1:.4f} (n {len(h1)}), second half {m2:.4f} (n {len(h2)}); "
          f"relative change {(m2 - m1) / abs(m1) * 100:+.2f} %; flat (< 1 %) {abs(m2 - m1) / abs(m1) < 0.01}")
