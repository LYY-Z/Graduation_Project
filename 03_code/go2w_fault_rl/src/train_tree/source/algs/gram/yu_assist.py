"""12-10 S7.45 (4) MMLc: Yu, Turk, Liu (TOG 2018) assistance curriculum, as in the official code VincentYu68/SymmetryCurriculumLocomotion
(dart-env/gym/envs/dart/dog_robot.py, baselines/siggraph/training_utils.py, baselines/ppo1/pposgd_mirror.py, siggraph/dog_walk.py).
Installed as code/gram_wfam/source/algs/gram/yu_assist.py; used by gram_on_policy_runner.py when GRAM_YU_ASSIST=1 (default off).

Official code (file:line of the copies read 12-10):
  * two SPD virtual forces on the torso every physics frame while t < assist_timeout (dog_walk.py:18 sets 100 s = whole episode):
    lateral balance: _bodynode_spd(torso, current_pd, dof 2) = position SPD holding the lateral position at 0 (dog_robot.py:129-131);
    forward propelling: _bodynode_spd(torso, vel_enforce_kp, dof 0, target_vel) = velocity SPD (Kp 0, Kd = gain) towards the
    target speed (dog_robot.py:133-137). SPD (dog_robot.py:112-125): Kd = kp * dt (position mode) or Kd = kp, Kp = 0 (velocity
    mode); p = -Kp (x + v dt); d = -Kd (v - v_target); qdd = (-C + p + d) / (m + Kd dt); F = p + d - Kd qdd dt; m = torso mass.
  * in-episode gain schedule [[0 s, (2000, 2000)], [3 s, (1500, 1500)], [6 s, (1125, 1125)]] (dog_robot.py:27); each control step the
    gains are reset to init (2000, 2000) (dog_robot.py:43-44, 160-161) and then take the last entry with t > entry time (162-166).
  * stage advance (one learn() call per stage, pposgd_mirror.py:337-349, training_utils.py:59-110): stage ends when
    [mean length of the last 100 episodes > 6 s / dt and mean avg_vel of the batch > 0.5 * final target speed] and, from stage 1
    on, [mean return of the last 100 episodes > 0.7 * stage-0 return], or when the stage has used 5e6 samples (dog_walk.py:25).
    Then every schedule entry takes the next entry's gains, the last entry's gains * 0.75, set to 0 below 5.0; when entries 0 and
    1 are both zero the final stage runs with no length / speed condition and return threshold * 1.2 (training_utils.py:62-65,
    93-109). New buffers each stage (new learn()).
Our adaptation (marked in the doc, S7.45 (4)):
  * gains * (Go2-W total mass / Yu dog total mass 88.355 kg, dog_robot.skel); SPD mass = our base body mass; dt = our physics dt.
  * "forward" = direction of the commanded planar velocity (heading frame), target speed = |command|; the propelling force is
    always velocity mode (Yu: position mode only when the target speed is 0, i.e. their first step). "lateral" = perpendicular
    to the command; the balance position = lateral drift relative to the commanded path (integral of the perpendicular velocity,
    reset at episode start and when the command changes). Forces computed once per control step (held for its 4 physics steps).
  * avg_vel test: sum over env-steps with |command| >= 0.2 of (velocity along the command) / sum of |command| > 0.5.
  * after the final stage the assistance is off for the rest of training (Yu's training stops there; our length is 5000 it).
  * not implemented: Yu's reward_drop_bound = 500 rollback (absolute value in their reward scale) and the linear lr schedule.
  * at every stage advance the Adam state is reset (Yu: new learn() -> new MpiAdam; parameters carried over via init_policy_params).
"""
from __future__ import annotations

import copy
import math
from collections import deque

import torch

YU_MASS = 88.355                                     # dog_robot.skel, sum of the 24 body masses of skeleton "dog"
YU_SCHED = [[0.0, [2000.0, 2000.0]], [3.0, [1500.0, 1500.0]], [6.0, [1125.0, 1125.0]]]   # dog_robot.py:27
YU_INIT = [2000.0, 2000.0]                           # init_balance_pd, init_vel_pd (dog_robot.py:43-44)
STAGE_SAMPLES = 5_000_000                            # dog_walk.py:25 num_timesteps per learn() call


def yu_forces(v_w, yaw, cmd_b, e_perp, g_bal, g_vel, m, dt):
    """v_w (n,2) world planar base velocity; yaw (n,); cmd_b (n,2) commanded (vx, vy) in the heading frame; e_perp (n,) lateral
    drift; g_bal, g_vel (n,) gains (already mass-scaled); m base mass; dt physics dt. Returns (F_world (n,3), v_par, v_perp, u)."""
    c, s = torch.cos(yaw), torch.sin(yaw)
    cmd_w = torch.stack([c * cmd_b[:, 0] - s * cmd_b[:, 1], s * cmd_b[:, 0] + c * cmd_b[:, 1]], -1)
    sp = cmd_w.norm(dim=-1)
    head = torch.stack([c, s], -1)
    u = torch.where((sp > 1e-6)[:, None], cmd_w / sp.clamp_min(1e-6)[:, None], head)       # "forward" unit vector (world)
    w = torch.stack([-u[:, 1], u[:, 0]], -1)                                                   # "lateral" unit vector
    v_par = (v_w * u).sum(-1); v_perp = (v_w * w).sum(-1)
    kd = g_vel                                                                                # velocity mode: Kp 0, Kd = gain
    d = -kd * (v_par - sp)
    f_par = d - kd * (d / (m + kd * dt)) * dt
    kp = g_bal; kdb = kp * dt                                                                 # position mode: Kd = kp * dt
    p = -kp * (e_perp + v_perp * dt); db = -kdb * v_perp
    f_perp = p + db - kdb * ((p + db) / (m + kdb * dt)) * dt
    F = f_par[:, None] * u + f_perp[:, None] * w
    return torch.cat([F, torch.zeros_like(F[:, :1])], -1), v_par, v_perp, sp


class YuAssist:
    def __init__(self, env, device, steps_per_env):
        self.u = env.unwrapped; self.dev = device; self.n = self.u.num_envs; self.T = steps_per_env
        self.robot = self.u.scene["robot"]
        self.base = self.robot.find_bodies("base")[0][0]
        dm = self.robot.data.default_mass
        self.m_tot = float(dm[0].sum()); self.m_base = float(dm[0, self.base])
        self.scale = self.m_tot / YU_MASS
        self.dtp = float(self.u.physics_dt); self.dtc = float(self.u.step_dt)
        self.sched = copy.deepcopy(YU_SCHED); self.stage = 0; self.last = False; self.off = False
        self.thr = None; self.rew0 = None; self.its = 0; self.samples = 0
        self.lens = deque(maxlen=100); self.rets = deque(maxlen=100)
        self.e = torch.zeros(self.n, device=device); self.prev_cmd = torch.zeros(self.n, 2, device=device)
        self.cret = torch.zeros(self.n, device=device); self.clen = torch.zeros(self.n, device=device)
        self.vs = 0.0; self.cs = 0.0; self.checked = 0
        self.len_thr = YU_SCHED[2][0] / self.dtc
        print(f"[YU] GRAM_YU_ASSIST=1: Go2-W mass {self.m_tot:.2f} kg / Yu dog {YU_MASS} kg -> gain scale {self.scale:.4f}; base mass "
              f"{self.m_base:.3f} kg; physics dt {self.dtp}, control dt {self.dtc}; schedule {self.sched} (Yu units); stage cap "
              f"{STAGE_SAMPLES} samples = {math.ceil(STAGE_SAMPLES / (self.n * self.T))} it; length threshold {self.len_thr:.0f} steps", flush=True)

    def gains(self, t):
        gb = torch.full_like(t, YU_INIT[0]); gv = torch.full_like(t, YU_INIT[1])
        for t0, (b, v) in self.sched:
            m = t > t0
            gb = torch.where(m, torch.full_like(t, b), gb); gv = torch.where(m, torch.full_like(t, v), gv)
        return gb * self.scale, gv * self.scale

    def apply(self):
        if self.off:
            return
        d = self.robot.data
        q = d.root_quat_w
        yaw = torch.atan2(2 * (q[:, 0] * q[:, 3] + q[:, 1] * q[:, 2]), 1 - 2 * (q[:, 2] ** 2 + q[:, 3] ** 2))
        cmd = self.u.command_manager.get_command("base_velocity")[:, :2]
        ch = (cmd - self.prev_cmd).abs().sum(-1) > 1e-6
        self.e[ch] = 0.0; self.prev_cmd = cmd.clone()
        t = self.u.episode_length_buf.float() * self.dtc
        gb, gv = self.gains(t)
        F, vpar, vperp, sp = yu_forces(d.root_lin_vel_w[:, :2], yaw, cmd, self.e, gb, gv, self.m_base, self.dtp)
        self.robot.set_external_force_and_torque(F[:, None, :], torch.zeros_like(F)[:, None, :], body_ids=[self.base], is_global=True)
        self.e += vperp * self.dtc
        mv = sp >= 0.2
        self.vs += float(vpar[mv].sum()); self.cs += float(sp[mv].sum())
        if self.checked < 3:
            self.checked += 1
            i = 0
            print(f"[YU-CHK] env 0 t {float(t[i]):.2f} s: cmd (heading) {cmd[i].tolist()}, |cmd| {float(sp[i]):.3f}, v_par {float(vpar[i]):.3f}, "
                  f"v_perp {float(vperp[i]):.3f}, drift {float(self.e[i]):.4f}, gains bal/vel {float(gb[i]):.1f}/{float(gv[i]):.1f}, "
                  f"F world {F[i].tolist()} | |F| mean {float(F.norm(dim=-1).mean()):.2f} N max {float(F.norm(dim=-1).max()):.2f} N", flush=True)

    def after_step(self, rewards, dones):
        r = rewards.view(-1).to(self.dev); dn = dones.view(-1).to(self.dev) > 0
        self.cret += r; self.clen += 1
        if dn.any():
            self.rets.extend(self.cret[dn].tolist()); self.lens.extend(self.clen[dn].tolist())
            self.cret[dn] = 0; self.clen[dn] = 0; self.e[dn] = 0

    def end_iter(self, it):
        if self.off:
            return
        self.its += 1; self.samples += self.n * self.T
        ml = sum(self.lens) / len(self.lens) if self.lens else float("nan")
        mr = sum(self.rets) / len(self.rets) if self.rets else float("nan")
        ratio = self.vs / self.cs if self.cs > 0 else float("nan"); self.vs = 0.0; self.cs = 0.0
        if self.last:
            cond = len(self.rets) > 0 and mr > self.thr
        else:
            cond = len(self.lens) > 0 and ml > self.len_thr and ratio > 0.5 and (self.thr is None or mr > self.thr)
        cap = self.samples >= STAGE_SAMPLES
        if it % 50 == 0 or cond or cap:
            print(f"[YU] it {it}: stage {self.stage}{' (final)' if self.last else ''}, its in stage {self.its}, mean length {ml:.1f} "
                  f"(thr {self.len_thr:.0f}), speed ratio {ratio:.3f} (thr 0.5), mean return {mr:.3f} (thr {self.thr}), schedule {self.sched}", flush=True)
        if not (cond or cap):
            return
        why = "conditions met" if cond else f"stage sample cap {STAGE_SAMPLES}"
        if self.last:
            self.off = True
            self.robot.set_external_force_and_torque(torch.zeros(self.n, 1, 3, device=self.dev), torch.zeros(self.n, 1, 3, device=self.dev),
                                                     body_ids=[self.base], is_global=True)
            print(f"[YU] it {it}: final stage ends ({why}); assistance off for the rest of training", flush=True)
            return
        if self.stage == 0:
            self.rew0 = mr; self.thr = 0.7 * mr
        for s in range(len(self.sched) - 1):
            self.sched[s][1] = list(self.sched[s + 1][1])
        self.sched[-1][1] = [x * 0.75 for x in self.sched[-1][1]]
        self.sched[-1][1] = [0.0 if x < 5.0 else x for x in self.sched[-1][1]]
        zero = all(v == 0.0 for s in range(len(self.sched) - 1) for v in self.sched[s][1])
        self.stage += 1; self.its = 0; self.samples = 0; self.lens.clear(); self.rets.clear()
        alg = getattr(self, "alg", None)   # each Yu stage is a new learn() call: new Adam (MpiAdam) state, parameters carried over
        if alg is not None and getattr(alg, "optimizer", None) is not None:
            from collections import defaultdict
            alg.optimizer.state = defaultdict(dict)
            print(f"[YU] it {it}: Adam state reset (new stage = new learn() in Yu's code)", flush=True)
        if zero:
            self.last = True; self.thr = self.thr * 1.2
        print(f"[YU] it {it}: stage advance ({why}) -> stage {self.stage}{' (final: return threshold x1.2 = ' + format(self.thr, '.3f') + ')' if self.last else ''}; "
              f"stage-0 return {self.rew0}; schedule {self.sched}", flush=True)
