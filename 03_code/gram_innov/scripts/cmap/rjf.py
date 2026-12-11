# -*- coding: utf-8 -*-
"""12-11 §7.47 RJF: Kim, Shin, Kim, ICRA 2024 ("Learning Quadrupedal Locomotion with Impaired Joints Using Random Joint
Masking"), full method ("Ours", Table II) helpers. Installed as source/algs/gram/rjf.py (training and eval copies).

rjf_et(c): the teacher estimator's privileged input e_t = [fr_t, gr_t, m_t] (p.2 footnote 1: ground friction, ground
  restitution, joint mask value, 0 = normal, 1..12 = impaired joint), built from our 30-dim context
  (0 mass, 1 friction, 2..13 joint bias, 14..29 motor strength, dead motor < -1.5):
  friction = c[:, 1]; restitution = 0 (constant 0.0 in this env); mask = 1 + leg actuator index of the dead leg motor
  (actuator order 0..11 = hips FL FR RL RR, thighs, calves), 0 if none (wheels are never dead under the RJM draw).
rjf_level(cur, r, th): Algorithm 1 (p.4), literally, evaluated every iteration:
  if R_avg > th1: C = [nm, kp]; if R_avg > th2: C = [nm, kp, hp]; if R_avg > th3: C = [nm, kp, hp, hr]  (nested);
  otherwise C is left unchanged. Level 0 = [nm]. The level can therefore also go DOWN (e.g. from 3 to 1)."""
import torch


def rjf_et(c):
    assert c.shape[-1] == 30, c.shape
    dead = c[:, 14:26] < -1.5
    idx = torch.where(dead.any(-1), dead.float().argmax(-1) + 1, torch.zeros(c.shape[0], dtype=torch.long, device=c.device))
    return torch.stack([c[:, 1], torch.zeros_like(c[:, 1]), idx.to(c.dtype)], -1)


def rjf_level(cur, r, th):
    if not (r > th[0]):   # also NaN (no finished episode yet) -> unchanged
        return cur
    lv = 1
    if r > th[1]:
        lv = 2
        if r > th[2]:
            lv = 3
    return lv
