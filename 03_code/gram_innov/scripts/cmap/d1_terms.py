"""12-12 D1: per-window means of every TensorBoard scalar (reward terms, losses, noise) of a run. Usage: d1_terms.py <run dir> [window 250]"""
import sys
from tensorboard.backend.event_processing.event_accumulator import EventAccumulator

d = sys.argv[1]; W = int(sys.argv[2]) if len(sys.argv) > 2 else 250
ea = EventAccumulator(d, size_guidance={"scalars": 0}); ea.Reload()
for t in sorted(ea.Tags()["scalars"]):
    if not any(s in t for s in ("Episode_Reward", "Train/", "Loss/", "Policy/", "Episode_Termination", "Perf")):
        continue
    ev = ea.Scalars(t); s0 = ev[0].step
    rows = {}
    for e in ev:
        rows.setdefault((e.step - s0) // W, []).append(e.value)
    print(f"{t:55s} " + " ".join(f"{sum(v) / len(v):9.4g}" for k, v in sorted(rows.items())))
