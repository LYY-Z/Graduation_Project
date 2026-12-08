"""MoE-FT baseline port (12-08): rsl-rl 5.5.1 VecEnv adapter around our GRAM Go2-W training env (new file).

What it does (nothing in GRAM / fault_family.py is modified; this only READS their state):
  * inner env = GRAM's ContextRslRlVecEnvWrapper with GRAM_FAULT_FAMILY=1, GRAM_FF_MODE=kdead (same fault distribution,
    onset and zero-torque injection as EXP-P `go2w_pp_s1`). The FaultFamily object `inner._ff` holds the dead set
    (kmask, 16 actuators: 0-11 legs, 12-15 wheels) and whether the fault is active yet (onset).
  * per-step frame = our 53-dim policy observation + 16 true actuator health flags (1 ok, 0 dead, from onset on),
    stacked over MOEFT_HIST (5) steps, newest last, history zeroed on reset (as fault_locomotion_env.py l.118/492/769).
  * expert index = the authors' rule (fault_locomotion_env.py l.524-553), on legs: a leg is "down" if ANY of its
    actuators (hip/thigh/calf/wheel) is dead. 0 all fine / not in the list; 1 one front leg; 2 one rear leg; 3 RL+RR;
    4 same-side pair (FL+RL or FR+RR); 5 diagonal pair (FL+RR or FR+RL). Everything else (FL+FR, 3 or 4 legs) -> 0,
    exactly as in their code. Appended as the LAST observation entry (their ExplicitExpertMoENet reads x[:, -1]).
  * groups: "policy" = [history, idx]; "critic" = [history, GRAM context (30: mass, friction, joint bias 12, motor 16), idx]
    (their critic = policy obs + privileged terms + idx).
  * diagnostics (MOEFT_DIAG_EVERY env steps): class histogram over env-steps, per-expert transition counts, dead-count x
    class table, routing check (argmax of the actor / critic one-hot gate cached by moe-rsl-rl == idx we put in the obs),
    health check (our flags == (actuator effort scale == 0)).
Env vars: MOEFT_HIST (5), MOEFT_DIAG_EVERY (240), MOEFT_LINVEL (0; 1 = prepend true base linear velocity like the
  authors' policy, off by default because none of our policies sees it).
"""
import os

import torch
from tensordict import TensorDict

from rsl_rl.env import VecEnv

LEGS = ["FL", "FR", "RL", "RR"]
CLASS_NAMES = ["0 none/other", "1 one front", "2 one rear", "3 both rear", "4 same side", "5 diagonal"]


def expert_index(legs_down: torch.Tensor) -> torch.Tensor:
    """Authors' routing rule (fault_locomotion_env.py l.524-553), legs in FL, FR, RL, RR order. Returns (n,) long."""
    n_down = legs_down.sum(dim=1)
    idx = torch.zeros(legs_down.shape[0], dtype=torch.long, device=legs_down.device)
    idx[(legs_down[:, 0] | legs_down[:, 1]) & (n_down == 1)] = 1
    idx[(legs_down[:, 2] | legs_down[:, 3]) & (n_down == 1)] = 2
    idx[legs_down[:, 2] & legs_down[:, 3] & (n_down == 2)] = 3
    idx[((legs_down[:, 0] & legs_down[:, 2]) | (legs_down[:, 1] & legs_down[:, 3])) & (n_down == 2)] = 4
    idx[((legs_down[:, 0] & legs_down[:, 3]) | (legs_down[:, 1] & legs_down[:, 2])) & (n_down == 2)] = 5
    return idx


def legs_down_from_health(health: torch.Tensor, act_leg: torch.Tensor) -> torch.Tensor:
    """health (n, 16) 1 ok / 0 dead -> (n, 4) bool, leg down if any of its actuators is dead."""
    dead = health < 0.5
    out = torch.zeros((health.shape[0], 4), dtype=torch.bool, device=health.device)
    for a in range(health.shape[1]):
        out[:, int(act_leg[a])] |= dead[:, a]
    return out


class MoeFtVecEnv(VecEnv):
    def __init__(self, inner):
        self.inner = inner
        self.ff = inner._ff
        if self.ff is None or self.ff.mode != "kdead":
            raise RuntimeError("MoE-FT port needs GRAM_FAULT_FAMILY=1 and GRAM_FF_MODE=kdead (training env)")
        self.num_envs = inner.num_envs
        self.num_actions = inner.num_actions
        self.device = inner.device
        self.max_episode_length = inner.max_episode_length
        self.H = int(os.environ.get("MOEFT_HIST", "5"))
        self.linvel = os.environ.get("MOEFT_LINVEL", "0") == "1"
        self.diag_every = int(os.environ.get("MOEFT_DIAG_EVERY", "240"))
        self.g_rmax = float(os.environ.get("MOEFT_GUARD_RMAX", "1e4"))
        self.g_clamp = float(os.environ.get("MOEFT_OBS_CLAMP", "100"))
        self.g_every = int(os.environ.get("MOEFT_GUARD_EVERY", "24"))
        self.g_win = 0; self.g_tot = 0; self.g_maxwin = 0
        self.g_log = os.environ.get("MOEFT_GUARD_LOG", "")
        self.act_leg = self.ff.act_leg
        self.na = self.ff.na
        obs0, _ = inner.get_observations()
        self.nobs = obs0.shape[1] + (3 if self.linvel else 0)
        self.frame_dim = self.nobs + self.na
        self.hist = torch.zeros((self.num_envs, self.H, self.frame_dim), device=self.device)
        self.runner = None
        self.nstep = 0
        self._reset_diag()
        print(f"[MOEFT] adapter: obs {obs0.shape[1]} (+linvel {self.linvel}) + health {self.na} = frame {self.frame_dim}, "
              f"history {self.H} -> policy {self.H * self.frame_dim + 1}, critic {self.H * self.frame_dim + inner.context.shape[1] + 1}; "
              f"actions {self.num_actions}; actuator->leg {self.act_leg.tolist()}", flush=True)
        self._last = self._build(obs0, torch.ones(self.num_envs, dtype=torch.bool, device=self.device))

    # ---------------------------------------------------------------- VecEnv interface
    @property
    def cfg(self):
        return self.inner.cfg

    @property
    def unwrapped(self):
        return self.inner.unwrapped

    @property
    def episode_length_buf(self):
        return self.inner.unwrapped.episode_length_buf

    @episode_length_buf.setter
    def episode_length_buf(self, value):
        self.inner.unwrapped.episode_length_buf = value

    def seed(self, seed=-1):
        return self.inner.seed(seed)

    def get_observations(self) -> TensorDict:
        return self._last

    def step(self, actions):
        self._check_routing()
        obs, rew, dones, extras = self.inner.step(actions)   # GRAM wrapper: env.step, then FaultFamily.post_step()
        obs, rew, dones, extras = self._guard(obs, rew, dones, extras)
        self._last = self._build(obs, dones.bool())
        self.nstep += 1
        if self.g_every > 0 and self.nstep % self.g_every == 0:
            msg = f"[MOEFT] guard: {self.g_win} robots reset in the last {self.g_every} env-steps (max per window so far {max(self.g_maxwin, self.g_win)}, total {self.g_tot})"
            if self.g_win or self.nstep % (self.g_every * 50) == 0:
                print(msg, flush=True)
            if self.g_log:
                with open(self.g_log, "a") as f_:
                    f_.write(f"{self.nstep} {self.g_win} {self.g_tot}\n")
            self.g_maxwin = max(self.g_maxwin, self.g_win); self.g_win = 0
        if self.diag_every > 0 and self.nstep % self.diag_every == 0:
            self._print_diag()
        return self._last, rew, dones, extras

    def _guard(self, obs, rew, dones, extras):
        u = self.unwrapped; r = u.scene["robot"].data
        st = torch.cat([r.root_state_w, r.joint_pos, r.joint_vel], -1)
        bad = (~torch.isfinite(rew)) | (rew.abs() > self.g_rmax) | (~torch.isfinite(obs).all(-1)) | (~torch.isfinite(st).all(-1))
        if not bad.any():
            return obs, rew, dones, extras
        ids = bad.nonzero(as_tuple=False).squeeze(-1)
        self.g_win += len(ids); self.g_tot += len(ids)
        u._reset_idx(ids); u.scene.write_data_to_sim(); u.sim.forward()
        ff = self.ff
        lk = ids[ff.locked[ids]]
        if len(lk):
            ff._release_lock(lk)
        ff._sample(ids); ff._write_scale(ids); ff._update_context(ids)
        o2, _ = self.inner.get_observations()
        obs = obs.clone(); obs[ids] = o2[ids].to(obs.device)
        rew = rew.clone(); rew[ids] = 0.0
        dones = dones.clone(); dones[ids] = 1
        to = extras.get("time_outs", None)
        if to is not None:
            to = to.clone(); to[ids] = 0; extras["time_outs"] = to
        return obs, rew, dones, extras

    def close(self):
        return self.inner.close()

    # ---------------------------------------------------------------- observation
    def health(self) -> torch.Tensor:
        dead = self.ff.active[:, None] & self.ff.kmask        # status for the NEXT action (post_step already applied)
        return (~dead).float()

    def _build(self, obs, reset_mask):
        h = self.health()
        o = torch.nan_to_num(obs.to(self.device), nan=0.0, posinf=self.g_clamp, neginf=-self.g_clamp).clamp(-self.g_clamp, self.g_clamp)
        if self.linvel:
            o = torch.cat([self.unwrapped.scene["robot"].data.root_lin_vel_b, o], dim=-1)
        frame = torch.cat([o, h], dim=-1)
        if reset_mask.any():
            self.hist[reset_mask] = 0.0
        self.hist = torch.cat([self.hist[:, 1:], frame[:, None]], dim=1)
        ld = legs_down_from_health(h, self.act_leg)
        idx = expert_index(ld)
        self._last_idx = idx
        flat = self.hist.reshape(self.num_envs, -1)
        idxf = idx.float()[:, None]
        ctx = torch.nan_to_num(self.inner.get_context().to(self.device)).clamp(-self.g_clamp, self.g_clamp)
        self._diag_acc(h, idx)
        return TensorDict({"policy": torch.cat([flat, idxf], -1), "critic": torch.cat([flat, ctx, idxf], -1)},
                          batch_size=[self.num_envs], device=self.device)

    # ---------------------------------------------------------------- diagnostics
    def _reset_diag(self):
        self.d_cls = torch.zeros(6, dtype=torch.long)
        self.d_k = torch.zeros((6, 6), dtype=torch.long)      # rows: number of dead actuators 0..4, 5 = whole leg ; cols: class
        self.d_route = [0, 0, 0, 0]                            # actor checked, actor mismatched, critic checked, critic mismatched
        self.d_health = [0, 0]

    def _diag_acc(self, h, idx):
        self.d_cls += torch.bincount(idx, minlength=6).cpu()
        k = (h < 0.5).sum(-1)
        wl = torch.zeros_like(k, dtype=torch.bool)
        for l in range(4):
            wl |= ((h < 0.5) == (self.act_leg[None, :] == l)).all(-1)
        row = torch.where(wl, torch.full_like(k, 5), k.clamp(max=4))
        self.d_k += torch.bincount(row * 6 + idx, minlength=36).reshape(6, 6).cpu()
        sc = torch.cat([self.ff.legs._effort_scale, self.ff.wheels._effort_scale], dim=-1)
        self.d_health[0] += h.numel()
        self.d_health[1] += int(((sc == 0) != (h < 0.5)).sum())

    def _check_routing(self):
        if self.runner is None:
            return
        idx = self._last_idx
        for j, m in enumerate((self.runner.alg.actor, self.runner.alg.critic)):
            mlp = getattr(m, "mlp", None)
            w = getattr(mlp, "_last_gate_weights", None)
            if w is None or w.numel() == 0 or w.shape[0] != idx.shape[0]:
                continue
            sel = w.squeeze(1).argmax(-1)
            onehot_ok = bool(((w.squeeze(1) == 0) | (w.squeeze(1) == 1)).all())
            self.d_route[2 * j] += idx.numel()
            self.d_route[2 * j + 1] += int((sel != idx).sum()) + (0 if onehot_ok else idx.numel())

    def _print_diag(self):
        tot = int(self.d_cls.sum())
        frac = (self.d_cls.float() / max(tot, 1)).tolist()
        print(f"[MOEFT] env-step {self.nstep}: class histogram over {tot} env-steps (= transitions routed to each expert): "
              + ", ".join(f"{CLASS_NAMES[i]} {int(self.d_cls[i])} ({frac[i]:.3f})" for i in range(6)), flush=True)
        rows = ["k=0", "k=1", "k=2", "k=3", "k=4", "leg"]
        for r in range(6):
            s = int(self.d_k[r].sum())
            if s:
                print(f"[MOEFT]   dead {rows[r]:4s} {s:8d} env-steps -> class " + " ".join(f"{i}:{int(self.d_k[r, i]) / s:.3f}" for i in range(6)), flush=True)
        fa = int(self.d_k[1:, 0].sum()); fall = int(self.d_k[1:].sum())
        print(f"[MOEFT]   faulted env-steps routed to expert 0 (outside the authors' classes): {fa}/{fall} = {fa / max(fall, 1):.3f}", flush=True)
        print(f"[MOEFT]   routing check: actor gate argmax != idx {self.d_route[1]}/{self.d_route[0]}, critic {self.d_route[3]}/{self.d_route[2]}; "
              f"health flag != (effort scale == 0): {self.d_health[1]}/{self.d_health[0]}", flush=True)
        self._reset_diag()
