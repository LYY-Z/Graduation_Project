# 12-12 §7.59: dump Loss/learning_rate (one value per iteration) of a run's TB events as "it lr" lines
import sys, glob
from tensorboard.backend.event_processing.event_accumulator import EventAccumulator
d, out = sys.argv[1], sys.argv[2]
ea = EventAccumulator(d, size_guidance={"scalars": 0}); ea.Reload()
ev = ea.Scalars("Loss/learning_rate")
steps = [e.step for e in ev]
assert len(steps) == len(set(steps)), "duplicate steps"
with open(out, "w") as f:
    for e in ev:
        f.write(f"{e.step} {e.value!r}\n")
print(len(ev), "values; steps", steps[0], "..", steps[-1])
