"""Sustained external wrench on the robot base (new file; no algorithm change).
WRENCH spec (env var or argument):
  const:fx,fy,fz,tx,ty,tz          same wrench for every env, world frame (N, N*m)
  rand:p,fh,fdown,fup,tmax         per env with prob p: horizontal force |F|<=fh random direction,
                                   vertical force uniform in [-fdown, fup], torque each axis uniform in [-tmax, tmax];
                                   resampled when an env resets.
WRENCH_SEED seeds the sampler (default 7)."""
import math
import os

import torch


class Wrench:
    def __init__(self, env, dev, spec=None):
        spec = os.environ.get("WRENCH", "") if spec is None else spec
        self.on = bool(spec)
        n = env.num_envs
        self.n, self.dev = n, dev
        self.F = torch.zeros(n, 3, device=dev)
        self.T = torch.zeros(n, 3, device=dev)
        if not self.on:
            return
        self.robot = env.unwrapped.scene["robot"]
        ids, names = self.robot.find_bodies("base")
        self.body = torch.tensor(ids, device=dev, dtype=torch.int32)
        kind, vals = spec.split(":")
        self.kind, self.v = kind, [float(x) for x in vals.split(",")]
        self.gen = torch.Generator(device=dev).manual_seed(int(os.environ.get("WRENCH_SEED", "7")))
        if kind == "const":
            self.F[:] = torch.tensor(self.v[0:3], device=dev)
            self.T[:] = torch.tensor(self.v[3:6], device=dev)
        elif kind == "rand":
            self.resample(torch.arange(n, device=dev))
        else:
            raise ValueError(spec)
        print(f"[WRENCH] {spec} body={names} mean|F|={self.F.norm(dim=-1).mean():.1f}", flush=True)

    def _u(self, k, d=1):
        return torch.rand((k, d), generator=self.gen, device=self.dev)

    def resample(self, ids):
        if not self.on or self.kind != "rand" or len(ids) == 0:
            return
        p, fh, fd, fu, tm = self.v
        k = len(ids)
        on = (self._u(k) < p).float()
        ang = self._u(k) * 2 * math.pi
        mag = self._u(k) * fh
        fz = -fd + self._u(k) * (fd + fu)
        F = torch.cat([mag * torch.cos(ang), mag * torch.sin(ang), fz], -1)
        T = (self._u(k, 3) * 2 - 1) * tm
        self.F[ids] = F * on
        self.T[ids] = T * on

    def apply(self):
        if not self.on:
            return
        self.robot.permanent_wrench_composer.set_forces_and_torques(
            forces=self.F.unsqueeze(1), torques=self.T.unsqueeze(1), body_ids=self.body, is_global=True)

    def state(self):
        return torch.cat([self.F, self.T], -1)
