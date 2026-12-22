# 12-12 D1 (design 04_research/method_design/d1_delayed_flag_training_2026-12-11.CN.md): fault-flag delay for the ACTOR's
# 16 motor-health context entries during training. Default off (GRAM_FLAG_DELAY_MAX unset or 0 = original behaviour).
# Installed at code/gram_wfam/source/algs/gram/flag_delay.py.
#
# Per (env, motor): whenever the true health entry changes within an episode (a motor dies), draw d uniform in
# {0, ..., dmax} policy steps, independently for every motor that changes. The actor keeps seeing this motor's value
# from before the change for d steps and sees the new value from the d-th step after the change on
# (d = 0: at once, identical to the original). The critic keeps the true values (handled by the runner).
# Episode reset (episode_length_buf == 0): counters cleared; the pre-fault value of the new episode is its healthy
# value, so a fault present from step 0 is delayed like any other.
import torch


class FlagDelay:
    def __init__(self, n, na, dmax, device, generator=None):
        self.n, self.na, self.dmax, self.dev, self.g = n, na, int(dmax), device, generator
        self.shown = None
        self.last = None
        self.rem = torch.zeros((n, na), dtype=torch.long, device=device)
        self.draw_d = torch.full((n, na), -1, dtype=torch.long, device=device)   # last drawn d per motor (tests)
        self.acc = torch.zeros(4, dtype=torch.float64)   # events, sum d, dead motor-steps, of which still hidden
        self.tot = torch.zeros(4, dtype=torch.float64)

    def step(self, true16, newep, healthy16):
        """true16 (n, na) true health entries now; newep (n,) bool first step of an episode; healthy16 (n, na)
        healthy values of the current episode. Returns the (n, na) entries the actor sees (a new tensor)."""
        if self.shown is None:
            self.shown = true16.clone(); self.last = true16.clone()
            return self.shown.clone()
        self.rem = (self.rem - 1).clamp(min=0)
        if newep.any():
            self.rem[newep] = 0
            self.draw_d[newep] = -1
            self.shown[newep] = healthy16[newep]
            self.last[newep] = healthy16[newep]
        chg = true16 != self.last
        k = int(chg.sum())
        if k:
            d = torch.randint(0, self.dmax + 1, (k,), device=self.dev, generator=self.g)
            self.rem[chg] = d
            self.draw_d[chg] = d
            self.acc[0] += k; self.acc[1] += float(d.sum())
        self.shown = torch.where(self.rem > 0, self.shown, true16)
        self.last = true16.clone()
        dead = true16 < -1.5
        self.acc[2] += float(dead.sum()); self.acc[3] += float((dead & (self.shown != true16)).sum())
        return self.shown.clone()

    def line(self, tag, dt=0.02):
        self.tot += self.acc
        out = []
        for name, a in (("window", self.acc), ("cumulative", self.tot)):
            ev, sd, dm, hid = a.tolist()
            out.append(f"{name}: events {int(ev)}, mean d {sd / max(ev, 1):.3f} steps = {dt * sd / max(ev, 1):.4f} s, "
                       f"dead motor-steps {int(dm)}, of which inside the delay {hid / max(dm, 1):.4f}")
        self.acc.zero_()
        return f"[FLAGDELAY] {tag}: " + " | ".join(out)
