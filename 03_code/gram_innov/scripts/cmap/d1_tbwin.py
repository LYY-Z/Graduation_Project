"""12-12 D1 diagnosis (read-only): per-window means of the optimiser / policy scalars of a run over an iteration range.
Usage: d1_tbwin.py <run dir> <it_from> <it_to> [window 50]   (iterations counted from the run's first logged step)"""
import sys
from tensorboard.backend.event_processing.event_accumulator import EventAccumulator

d, a, b = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); W = int(sys.argv[4]) if len(sys.argv) > 4 else 50
ea = EventAccumulator(d, size_guidance={"scalars": 0}); ea.Reload()
tags = [t for t in sorted(ea.Tags()["scalars"]) if t.startswith(("Loss/", "Policy/")) or t in ("Train/mean_reward", "Train/mean_episode_length")]
hdr = None
for t in tags:
    ev = ea.Scalars(t); s0 = ev[0].step
    rows = {}
    for e in ev:
        i = e.step - s0
        if a <= i < b:
            rows.setdefault(a + (i - a) // W * W, []).append(e.value)
    if hdr is None:
        hdr = sorted(rows); print(f"{'it window start':40s} " + " ".join(f"{k:9d}" for k in hdr))
    print(f"{t:40s} " + " ".join(f"{sum(rows[k]) / len(rows[k]):9.4g}" if k in rows else f"{'-':>9s}" for k in hdr))
    if "kl" in t.lower() or "learning_rate" in t:
        print(f"{t + ' (max)':40s} " + " ".join(f"{max(rows[k]):9.4g}" if k in rows else f"{'-':>9s}" for k in hdr))
