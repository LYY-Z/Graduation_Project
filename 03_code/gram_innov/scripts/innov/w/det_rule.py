# -*- coding: utf-8 -*-
"""12-11 S7.50 torque-residual motor-failure detector (simulation, evaluation only; new file, used by ca_eval.py only when W_DET=1).

Signals per motor, per control (policy) step, called once after env.step:
  tau_cmd = actuator-model demand from the policy's targets and the measured state (Isaac Lab computed_torque of the explicit
            DC-motor model = Kp (q* - q) + Kd (dq* - dq); wheels Kp = 0), clipped to +- effort limit
  tau_est = true applied torque (Isaac Lab applied_torque = the value written to PhysX) + Gaussian noise (std = noise x effort
            limit), through a first-order lag y += a (x - y), a = 1 - exp(-1 / lag) (lag in policy steps; 0 = none)
Check once per policy step on a sliding window. Optional alignment `align` (steps): the demand and its sign are taken `align` steps
earlier than the estimate (compensates the lag). Rule over the last W steps (latched):  sum|tau_cmd| > floor_sum  and  ratio < 0.2, with
  stat proj : ratio = sum(tau_est * sign(tau_cmd)) / sum|tau_cmd|      (main; noise averages out)
  stat abs  : ratio = sum|tau_est| / sum|tau_cmd|                      (first version; noise adds ~0.8 sigma per step)
DetRule  = one setting (closed loop, modes det / deto). floor given as mean demand per step (N m): floor_sum = floor x W.
DetGrid  = many settings at once, passive (mode detv): windows x floors (fraction of the effort limit x W) x stats x noise
           settings; logs the flag time of every motor for every cell.
FalseAlarm = one randomly chosen motor per robot reported dead from a random step (mode fa; no real fault).
All noise / draws use their own torch.Generator: the global RNG stream (commands, events) is untouched.
"""
import math

import torch

HBINS = torch.arange(0.0, 23.5 + 0.05, 0.05)   # histogram bin edges of windowed mean demand (N m)


def _lag_alpha(lag):
    return 1.0 if lag <= 0 else 1.0 - math.exp(-1.0 / lag)


class DetRule:
    def __init__(self, n, na, lim, win, floor, ratio, noise, lag, onset, dead_mask=None, seed=0, dev="cpu",
                 floor_w=None, n_legs=12, cal_wins=(), stat="abs", align=0):
        assert stat in ("abs", "proj"), stat
        self.n, self.na, self.dev, self.stat, self.align = n, na, dev, stat, int(align)
        self.lim = lim.to(dev).float().expand(n, na).clone()
        self.win, self.ratio, self.noise, self.lag, self.onset = int(win), float(ratio), float(noise), float(lag), int(onset)
        fl = torch.full((na,), float(floor), device=dev)
        fl[n_legs:] = float(floor if floor_w is None else floor_w)
        self.floor = fl                                        # (na,) mean-demand floor per motor (N m per step)
        self.alpha = _lag_alpha(self.lag)
        self.g = torch.Generator(device=dev); self.g.manual_seed(int(seed))
        self.cal_wins = sorted(set(int(w) for w in cal_wins))
        self.WB = max([self.win] + self.cal_wins) + self.align
        self.bc = torch.zeros((n, na, self.WB), device=dev); self.by = torch.zeros((n, na, self.WB), device=dev)   # signed demand, signed estimate
        self.k = 0; self.y = None
        self.flag = torch.zeros((n, na), dtype=torch.bool, device=dev)
        self.tflag = torch.full((n, na), -1, dtype=torch.long, device=dev)
        self.dead = dead_mask.to(dev).bool() if dead_mask is not None else torch.zeros((n, na), dtype=torch.bool, device=dev)
        self.dem_pre = torch.zeros((n, na), device=dev); self.dem_post = torch.zeros((n, na), device=dev)
        self.alive_steps = torch.zeros(n, device=dev)
        self.n_legs = n_legs
        self.cal = {W: torch.zeros((n, na), device=dev) for W in self.cal_wins}
        nb = len(HBINS) - 1
        self.hist_all = {W: torch.zeros((2, nb), dtype=torch.float64, device=dev) for W in self.cal_wins}   # [legs, wheels]
        self.hist_trig = {W: torch.zeros((2, nb), dtype=torch.float64, device=dev) for W in self.cal_wins}
        self.hedges = HBINS.to(dev)

    def _idx(self, W, off):
        return torch.tensor([(self.k - 1 - off - j) % self.WB for j in range(W)], device=self.dev)

    def _sums(self, W):
        """window sums: Sc = sum |tau_cmd| (delayed by align), Se = sum tau_est * sign(tau_cmd delayed) (proj) or sum |tau_est| (abs)."""
        c = self.bc.index_select(-1, self._idx(W, self.align)); y = self.by.index_select(-1, self._idx(W, 0))
        return c.abs().sum(-1), ((y * torch.sign(c)).sum(-1) if self.stat == "proj" else y.abs().sum(-1))

    def _hist(self, x, sel):   # x (n, na) windowed mean demand; sel (n, na) bool -> counts per [legs, wheels]
        out = []
        for part in (slice(0, self.n_legs), slice(self.n_legs, self.na)):
            v = x[:, part][sel[:, part]].clamp(max=float(self.hedges[-1]) - 1e-6)
            b = torch.bucketize(v, self.hedges, right=True) - 1
            out.append(torch.bincount(b.clamp(min=0), minlength=len(self.hedges) - 1).double()[: len(self.hedges) - 1])
        return torch.stack(out)

    def update(self, t, computed, applied, alive):
        """computed / applied: (n, na) torques of the step just simulated (actuator order); alive: (n,) bool (before this step's termination)."""
        cmd = torch.maximum(torch.minimum(computed.float(), self.lim), -self.lim)
        x = applied.float()
        if self.noise > 0:
            x = x + self.noise * self.lim * torch.randn(x.shape, generator=self.g, device=self.dev)
        self.y = x.clone() if (self.y is None or self.alpha >= 1.0) else self.y + self.alpha * (x - self.y)
        i = self.k % self.WB
        self.bc[..., i] = cmd; self.by[..., i] = self.y
        self.k += 1
        al = alive.bool()[:, None].expand(self.n, self.na)
        if self.k >= self.win + self.align:
            Sc, Se = self._sums(self.win)
            trig = (Sc > self.floor * self.win) & (Se < self.ratio * Sc) & al
            new = trig & ~self.flag
            self.tflag[new] = t
            self.flag |= trig
        if self.cal_wins:
            dead_now = self.dead & (t >= self.onset)
            ok = al & ~dead_now
            for W in self.cal_wins:
                if self.k < W + self.align:
                    continue
                Sc, Se = self._sums(W)
                cond = (Se < self.ratio * Sc) & ok
                self.cal[W] = torch.maximum(self.cal[W], torch.where(cond, Sc / W, torch.zeros_like(Sc)))
                self.hist_all[W] += self._hist(Sc / W, ok); self.hist_trig[W] += self._hist(Sc / W, cond)
        if self.onset - 5 <= t < self.onset:
            self.dem_pre += cmd.abs() / 5.0
        if self.onset <= t < self.onset + 5:
            self.dem_post += cmd.abs() / 5.0
        self.alive_steps += alive.float()

    def context_entries(self, oracle_t=None):
        """16 motor-health context entries: -5 (dead value) where flagged, 0 (= nominal strength 1.0) elsewhere.
        oracle_t: if given, flags = true dead mask from onset (zero delay; attribution control)."""
        f = (self.dead & (oracle_t >= self.onset)) if oracle_t is not None else self.flag
        return torch.where(f, torch.full((self.n, self.na), -5.0, device=self.dev), torch.zeros((self.n, self.na), device=self.dev))

    def save(self, npz, p):
        c = lambda v: v.cpu().numpy()
        npz[p + "_det_tflag"] = c(self.tflag); npz[p + "_det_flag"] = c(self.flag)
        npz[p + "_det_dem_pre"] = c(self.dem_pre); npz[p + "_det_dem_post"] = c(self.dem_post)
        npz[p + "_det_alive_steps"] = c(self.alive_steps)
        npz[p + "_det_par"] = c(torch.tensor([self.win, float(self.floor[0]), float(self.floor[-1]), self.ratio, self.noise, self.lag,
                                              1.0 if self.stat == "proj" else 0.0, float(self.align)]))
        for W in self.cal_wins:
            npz[p + f"_det_cal{W}"] = c(self.cal[W]); npz[p + f"_det_hall{W}"] = c(self.hist_all[W]); npz[p + f"_det_htrig{W}"] = c(self.hist_trig[W])

    def summary(self, step_dt):
        dead = self.dead; ff = self.flag & ~dead
        ffpre = (self.tflag >= 0) & (self.tflag < self.onset) & dead
        hrs = float(self.alive_steps.sum()) * step_dt / 3600.0
        dl = (self.tflag[dead & (self.tflag >= self.onset)] + 1 - self.onset).float() * step_dt
        return {"stat": self.stat, "align": self.align, "win": self.win, "floor_leg": float(self.floor[0]), "floor_wheel": float(self.floor[-1]), "ratio": self.ratio,
                "noise": self.noise, "lag": self.lag, "robot_hours": hrs, "false_flags_healthy_motor": int(ff.sum()),
                "false_flags_dead_motor_before_onset": int(ffpre.sum()), "robots_with_false_flag": int((ff.any(-1)).sum()),
                "dead_motors": int(dead.sum()), "dead_detected": int((dead & (self.tflag >= self.onset)).sum()),
                "delay_median_s": float(dl.median()) if dl.numel() else None}


class DetGrid:
    """All cells at once, passive. cells = wins x floor_fracs x stats x noise settings x aligns; floor_sum = frac x effort limit x W.
    align a: the demand (and its sign) is taken a steps earlier than the estimate (compensates the sensor lag)."""

    def __init__(self, n, na, lim, wins, floor_fracs, stats, noises, onset, ratio=0.2, seed=0, dev="cpu", aligns=(0,)):
        self.n, self.na, self.dev, self.onset, self.ratio = n, na, dev, int(onset), float(ratio)
        self.lim = lim.to(dev).float().expand(n, na).clone()
        self.wins = [int(w) for w in wins]; self.ffs = [float(f) for f in floor_fracs]; self.stats = list(stats)
        self.noises = [(float(a), float(b)) for a, b in noises]; self.aligns = [int(a) for a in aligns]
        self.WB = max(self.wins) + max(self.aligns)
        self.gens = []
        for v in range(len(self.noises)):
            g = torch.Generator(device=dev); g.manual_seed(int(seed) + 1000 * v); self.gens.append(g)
        self.y = [None] * len(self.noises)
        self.bc = torch.zeros((n, na, self.WB), device=dev)
        self.by = [torch.zeros((n, na, self.WB), device=dev) for _ in self.noises]
        self.cells = [(W, f, s, v, a) for W in self.wins for f in self.ffs for s in self.stats for v in range(len(self.noises)) for a in self.aligns]
        self.tflag = torch.full((len(self.cells), n, na), -1, dtype=torch.int16, device=dev)
        self.k = 0
        self.dem_pre = torch.zeros((n, na), device=dev)
        self.alive_steps = torch.zeros(n, device=dev)
        self.flag = torch.zeros((n, na), dtype=torch.bool, device=dev)   # not used for control (passive)

    def _idx(self, W, off):
        return torch.tensor([(self.k - 1 - off - j) % self.WB for j in range(W)], device=self.dev)

    def update(self, t, computed, applied, alive):
        cmd = torch.maximum(torch.minimum(computed.float(), self.lim), -self.lim)
        i = self.k % self.WB
        self.bc[..., i] = cmd
        for v, (nz, lg) in enumerate(self.noises):
            x = applied.float()
            if nz > 0:
                x = x + nz * self.lim * torch.randn(x.shape, generator=self.gens[v], device=self.dev)
            a = _lag_alpha(lg)
            self.y[v] = x.clone() if (self.y[v] is None or a >= 1.0) else self.y[v] + a * (x - self.y[v])
            self.by[v][..., i] = self.y[v]
        self.k += 1
        al = alive.bool()[:, None].expand(self.n, self.na)
        for W in self.wins:
            yw = [b.index_select(-1, self._idx(W, 0)) for b in self.by]
            for A in self.aligns:
                if self.k < W + A:
                    continue
                c = self.bc.index_select(-1, self._idx(W, A)); Sc = c.abs().sum(-1); sg = torch.sign(c)
                Se = {}
                for v in range(len(self.noises)):
                    for s in self.stats:
                        Se[(v, s)] = (yw[v] * sg).sum(-1) if s == "proj" else yw[v].abs().sum(-1)
                for ci, (W2, f, s, v, A2) in enumerate(self.cells):
                    if W2 != W or A2 != A:
                        continue
                    trig = (Sc > f * self.lim * W) & (Se[(v, s)] < self.ratio * Sc) & al & (self.tflag[ci] < 0)
                    self.tflag[ci][trig] = t
        if self.onset - 5 <= t < self.onset:
            self.dem_pre += cmd.abs() / 5.0
        self.alive_steps += alive.float()

    def context_entries(self, oracle_t=None):
        raise RuntimeError("DetGrid is passive (mode detv only)")

    def save(self, npz, p):
        c = lambda v: v.cpu().numpy()
        npz[p + "_dg_tflag"] = c(self.tflag)
        npz[p + "_dg_cells"] = c(torch.tensor([[W, f, 1.0 if s == "proj" else 0.0, self.noises[v][0], self.noises[v][1], A] for W, f, s, v, A in self.cells]))
        npz[p + "_dg_dem_pre"] = c(self.dem_pre); npz[p + "_dg_alive_steps"] = c(self.alive_steps)

    def summary(self, step_dt):
        return {"grid_cells": len(self.cells), "robot_hours": float(self.alive_steps.sum()) * step_dt / 3600.0}


class FalseAlarm:
    """One motor per robot (uniform among motors without a real fault) reported dead (context -5) from a random step in [t_lo, t_hi)."""

    def __init__(self, n, na, t_lo, t_hi, seed=0, dev="cpu", mask=None):
        g = torch.Generator(device="cpu"); g.manual_seed(int(seed))
        ok = torch.ones((n, na), dtype=torch.bool) if mask is None else ~mask.cpu().bool()
        assert bool(ok.any(1).all()), "every robot needs a healthy motor"
        self.m = torch.multinomial(ok.float(), 1, generator=g).squeeze(1).to(dev)
        self.t = torch.randint(int(t_lo), int(t_hi), (n,), generator=g).to(dev)
        self.n, self.na, self.dev = n, na, dev
        self.flag = torch.zeros((n, na), dtype=torch.bool, device=dev)

    def update(self, t, computed, applied, alive):
        pass

    def apply(self, ctx_hat, t, nact):
        on = self.t <= t
        self.flag[torch.arange(self.n, device=self.dev)[on], self.m[on]] = True
        ce = ctx_hat[:, -nact:]
        ctx_hat[:, -nact:] = torch.where(self.flag, torch.full_like(ce, -5.0), ce)
        return ctx_hat

    def save(self, npz, p):
        npz[p + "_fa_motor"] = self.m.cpu().numpy(); npz[p + "_fa_t"] = self.t.cpu().numpy()

    def summary(self, step_dt):
        return {"false_alarm_injection": True, "t_range_s": [float(self.t.min()) * step_dt, float(self.t.max()) * step_dt]}


# ---------------------------------------------------------------------------------------------------------------------------
# 12-11 S7.50 v2 (W_DET_STAT=cusum): sequential likelihood-ratio (CUSUM) detector against a healthy-motor model.
#   m_t   = healthy-model prediction of the applied torque: the PD demand (computed_torque) clipped by the SAME two-quadrant,
#           speed-dependent DC-motor limit the actuator uses (ScaledDCMotor._clip_effort with strength 1.0), through the
#           first-order lag the detector assumes for the sensor (mlag, policy steps)
#   tau_est = applied torque + noise, through the TRUE sensor lag (one or more simulated sensor settings)
#   l_t = (m_t^2 - 2 m_t tau_est_t) / (2 sigma^2),  S_t = max(0, S_{t-1} + l_t),  flag (latched) when S_t > h
# sigma = assumed sensor noise std (fraction of the effort limit). No window, no floor.
# ---------------------------------------------------------------------------------------------------------------------------
HS_DEFAULT = [round(2.5 * 2 ** (k / 2.0), 4) for k in range(25)]   # 2.5 ... 10240, contains 5, 10, 20, 40, 80, 160


def dc_limits(e, vel, sat, vl, el):
    """Two-quadrant DC clip, same arithmetic as ScaledDCMotor._clip_effort (envs_utils.py:404-412) applied to e (already scaled)."""
    t = lambda v: torch.as_tensor(v, device=e.device, dtype=e.dtype)
    sat, vl, el = t(sat), t(vl), t(el).expand(e.shape)
    z = torch.zeros_like(e)
    mx = torch.clip(sat * (1.0 - vel / vl), min=z, max=el)
    mn = torch.clip(sat * (-1.0 - vel / vl), min=-el, max=z)
    return torch.clip(e, min=mn, max=mx)


def dc_clip(effort, acts, scale=None):
    """Healthy-model torque: effort (n, na) in actuator order (acts = [legs, wheels] actuator objects, their state of the
    last simulated substep) clipped like the actuator does, at strength 1.0 (or at `scale` (n, na) if given: check only)."""
    out = []; o = 0
    for a in acts:
        k = a._joint_vel.shape[-1]
        e = effort[:, o:o + k].float()
        if scale is not None:
            e = scale[:, o:o + k] * e
        out.append(dc_limits(e, a._joint_vel.float(), a._saturation_effort, a.velocity_limit, a.effort_limit))
        o += k
    return torch.cat(out, -1)


class Cusum:
    """sensors: list of (noise fraction of the effort limit, lag steps) of the SIMULATED sensor; the detector itself always assumes
    lag `mlag` and noise std `sigma` x effort limit. hs: thresholds logged at once (first crossing per motor, latched, alive only).
    h_close: closed-loop threshold on sensor 0 -> self.flag (det / deto); None = passive (detv)."""

    def __init__(self, n, na, lim, sigma, sensors, mlag, hs, onset, clipf, dead_mask=None, seed=0, dev="cpu", h_close=None,
                 n_legs=12, scale0=None, chkf=None):
        self.n, self.na, self.dev, self.onset, self.n_legs = n, na, dev, int(onset), n_legs
        self.lim = lim.to(dev).float().expand(n, na).clone()
        self.sig = float(sigma) * self.lim
        self.sigma, self.mlag = float(sigma), float(mlag)
        self.sensors = [(float(a), float(b)) for a, b in sensors]
        self.hs = [float(h) for h in hs]; self.H = torch.tensor(self.hs, device=dev)
        self.h_close = None if h_close is None else float(h_close)
        self.clipf, self.chkf = clipf, chkf
        self.am = _lag_alpha(self.mlag)
        V = len(self.sensors)
        self.gens = []
        for v in range(V):
            g = torch.Generator(device=dev); g.manual_seed(int(seed) + 1000 * v); self.gens.append(g)
        self.y = [None] * V; self.m = None
        self.S = torch.zeros((V, n, na), device=dev)
        self.tflag = torch.full((V, len(self.hs), n, na), -1, dtype=torch.int16, device=dev)
        self.flag = torch.zeros((n, na), dtype=torch.bool, device=dev)
        self.tclose = torch.full((n, na), -1, dtype=torch.long, device=dev)
        self.dead = dead_mask.to(dev).bool() if dead_mask is not None else torch.zeros((n, na), dtype=torch.bool, device=dev)
        self.dem_pre = torch.zeros((n, na), device=dev)
        self.alive_steps = torch.zeros(n, device=dev)
        self.scale0 = scale0.to(dev).float().clone() if scale0 is not None else None
        self.chk = 0.0   # max |dc_clip(true strength x demand) - applied| over alive motors (healthy-model check)
        self.smax_h = torch.zeros((n, na), device=dev)   # max S (sensor 0) on motors while healthy (not dead after onset)

    def llr(self, m, y):
        return (m * m - 2.0 * m * y) / (2.0 * self.sig * self.sig)

    def update(self, t, computed, applied, alive):
        mr = self.clipf(computed.float())
        self.m = mr.clone() if (self.m is None or self.am >= 1.0) else self.m + self.am * (mr - self.m)
        al = alive.bool()[:, None].expand(self.n, self.na)
        if self.chkf is not None:
            d = (self.chkf(computed.float()) - applied.float()).abs()[al]
            if d.numel():
                self.chk = max(self.chk, float(d.max()))
        for v, (nz, lg) in enumerate(self.sensors):
            x = applied.float()
            if nz > 0:
                x = x + nz * self.lim * torch.randn(x.shape, generator=self.gens[v], device=self.dev)
            a = _lag_alpha(lg)
            self.y[v] = x.clone() if (self.y[v] is None or a >= 1.0) else self.y[v] + a * (x - self.y[v])
            self.S[v] = torch.clamp(self.S[v] + self.llr(self.m, self.y[v]), min=0.0)
            for hi in range(len(self.hs)):
                new = (self.S[v] > self.hs[hi]) & al & (self.tflag[v, hi] < 0)
                self.tflag[v, hi][new] = t
        healthy_now = al & ~(self.dead & (t >= self.onset))
        self.smax_h = torch.maximum(self.smax_h, torch.where(healthy_now, self.S[0], torch.zeros_like(self.S[0])))
        if self.h_close is not None:
            trig = (self.S[0] > self.h_close) & al
            self.tclose[trig & ~self.flag] = t
            self.flag |= trig
        if self.onset - 5 <= t < self.onset:
            self.dem_pre += torch.maximum(torch.minimum(computed.float(), self.lim), -self.lim).abs() / 5.0
        self.alive_steps += alive.float()

    def context_entries(self, oracle_t=None):
        f = (self.dead & (oracle_t >= self.onset)) if oracle_t is not None else self.flag
        return torch.where(f, torch.full((self.n, self.na), -5.0, device=self.dev), torch.zeros((self.n, self.na), device=self.dev))

    def save(self, npz, p):
        c = lambda v: v.cpu().numpy()
        npz[p + "_cs_tflag"] = c(self.tflag); npz[p + "_cs_hs"] = c(self.H)
        npz[p + "_cs_sensors"] = c(torch.tensor(self.sensors)); npz[p + "_cs_par"] = c(torch.tensor([self.sigma, self.mlag, -1.0 if self.h_close is None else self.h_close, self.chk]))
        npz[p + "_cs_tclose"] = c(self.tclose); npz[p + "_cs_flag"] = c(self.flag)
        npz[p + "_cs_dem_pre"] = c(self.dem_pre); npz[p + "_cs_alive_steps"] = c(self.alive_steps); npz[p + "_cs_smax_h"] = c(self.smax_h)
        if self.scale0 is not None:
            npz[p + "_cs_scale0"] = c(self.scale0)

    def summary(self, step_dt):
        dead = self.dead; hrs = float(self.alive_steps.sum()) * step_dt / 3600.0
        out = {"stat": "cusum", "sigma": self.sigma, "mlag": self.mlag, "sensors": self.sensors, "h_close": self.h_close, "robot_hours": hrs,
               "healthy_model_check_max_abs_Nm": self.chk, "dead_motors": int(dead.sum())}
        if self.h_close is not None:
            ff = self.flag & ~dead
            dl = (self.tclose[dead & (self.tclose >= self.onset)] + 1 - self.onset).float() * step_dt
            out.update({"false_flags_healthy_motor": int(ff.sum()), "robots_with_false_flag": int(ff.any(-1).sum()),
                        "dead_detected": int((dead & (self.tclose >= self.onset)).sum()), "delay_median_s": float(dl.median()) if dl.numel() else None})
        return out
