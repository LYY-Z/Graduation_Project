"""Unit test of yu_assist.py (hand calculations). Usage: python ut_yu.py <dir containing yu_assist.py>"""
import copy
import math
import sys
from collections import deque

import torch

sys.path.insert(0, sys.argv[1])
import yu_assist as Y  # noqa: E402

m, dt = 6.0, 0.005
kd = 442.0
# (1) command 1 m/s along heading x, yaw 0, robot at rest: forward force +x, magnitude by the SPD formula
F, vpar, vperp, sp = Y.yu_forces(torch.zeros(1, 2), torch.zeros(1), torch.tensor([[1.0, 0.0]]), torch.zeros(1),
                                 torch.zeros(1), torch.tensor([kd]), m, dt)
d = kd * 1.0; ref = d - kd * (d / (m + kd * dt)) * dt
assert abs(F[0, 0].item() - ref) < 1e-3 and abs(F[0, 1].item()) < 1e-6 and F[0, 2].item() == 0, (F, ref)
print(f"(1) forward force {F[0, 0].item():.3f} N = hand {ref:.3f} N, along +x")
# (2) yaw 90 deg: heading-frame command (1, 0) points to world +y; robot already at 1 m/s along +y -> no force
F2, vpar2, _, _ = Y.yu_forces(torch.tensor([[0.0, 1.0]]), torch.tensor([math.pi / 2]), torch.tensor([[1.0, 0.0]]), torch.zeros(1),
                              torch.zeros(1), torch.tensor([kd]), m, dt)
assert abs(vpar2.item() - 1.0) < 1e-6 and F2.norm().item() < 1e-4, (F2, vpar2)
F3, _, _, _ = Y.yu_forces(torch.zeros(1, 2), torch.tensor([math.pi / 2]), torch.tensor([[1.0, 0.0]]), torch.zeros(1),
                          torch.zeros(1), torch.tensor([kd]), m, dt)
assert F3[0, 1].item() > 0 and abs(F3[0, 0].item()) < 1e-4, F3
print("(2) yaw 90 deg: command direction world +y, force +y; at target speed force 0")
# (3) balance: command +x, drift +0.1 m to the left (lateral = +y for command +x), at rest -> force -y; hand value
kp = 442.0; kdb = kp * dt
F4, _, _, _ = Y.yu_forces(torch.zeros(1, 2), torch.zeros(1), torch.tensor([[1.0, 0.0]]), torch.tensor([0.1]),
                          torch.tensor([kp]), torch.zeros(1), m, dt)
p = -kp * 0.1; ref4 = p - kdb * (p / (m + kdb * dt)) * dt
assert abs(F4[0, 1].item() - ref4) < 1e-4 and F4[0, 1].item() < 0 and abs(F4[0, 0].item()) < 1e-6, (F4, ref4)
print(f"(3) balance force {F4[0, 1].item():.3f} N = hand {ref4:.3f} N, back towards the commanded path")
# (4) zero command: forward = heading, target 0 -> moving robot is braked
F5, _, _, _ = Y.yu_forces(torch.tensor([[0.5, 0.0]]), torch.zeros(1), torch.zeros(1, 2), torch.zeros(1), torch.zeros(1),
                          torch.tensor([kd]), m, dt)
assert F5[0, 0].item() < 0
print("(4) zero command: braking force along heading")
# (5) gain schedule within an episode (Yu units * scale)
a = object.__new__(Y.YuAssist); a.sched = copy.deepcopy(Y.YU_SCHED); a.scale = 0.5
gb, gv = a.gains(torch.tensor([0.0, 1.0, 3.5, 7.0]))
assert gb.tolist() == [1000.0, 1000.0, 750.0, 562.5] and gv.tolist() == gb.tolist(), (gb, gv)
print("(5) gains at t = 0 / 1 / 3.5 / 7 s:", gb.tolist())
# (6) stage advances by the sample cap only: count stages until the final stage, compare with Yu's update rule by hand
a.n, a.T, a.dev = 4096, 24, "cpu"; a.off = False; a.last = False; a.stage = 0; a.thr = None; a.rew0 = None; a.its = 0; a.samples = 0
a.lens = deque(maxlen=100); a.rets = deque(maxlen=100); a.vs = a.cs = 0.0; a.len_thr = 300.0
a.robot = None
it = 0
while not a.last:
    a.end_iter(it); it += 1
s = copy.deepcopy(Y.YU_SCHED); n = 0
while True:
    for k in range(2):
        s[k][1] = list(s[k + 1][1])
    s[-1][1] = [x * 0.75 for x in s[-1][1]]; s[-1][1] = [0.0 if x < 5 else x for x in s[-1][1]]; n += 1
    if all(v == 0 for k in range(2) for v in s[k][1]):
        break
assert a.stage == n and a.sched == s, (a.stage, n, a.sched, s)
cap = math.ceil(5e6 / (4096 * 24))
assert it == n * cap, (it, n, cap)
print(f"(6) cap-only run: {a.stage} stage advances to the final stage = hand {n}; {cap} it per stage; schedule {a.sched}")
# (7) conditions: stage 0 needs length > 300 and speed ratio > 0.5; stage 1 adds return > 0.7 * stage-0 return
b = object.__new__(Y.YuAssist); b.__dict__.update(copy.deepcopy({k: v for k, v in a.__dict__.items() if k != "robot"}))
b.sched = copy.deepcopy(Y.YU_SCHED); b.stage = 0; b.last = False; b.thr = None; b.its = 0; b.samples = 0; b.lens.clear(); b.rets.clear()
b.lens.extend([310.0] * 100); b.rets.extend([20.0] * 100); b.vs, b.cs = 0.4, 1.0
b.end_iter(1); assert b.stage == 0          # speed ratio 0.4 -> no advance
b.vs, b.cs = 0.6, 1.0; b.end_iter(2); assert b.stage == 1 and abs(b.thr - 14.0) < 1e-9 and len(b.rets) == 0
b.lens.extend([310.0] * 100); b.rets.extend([13.0] * 100); b.vs, b.cs = 0.6, 1.0; b.end_iter(3); assert b.stage == 1   # return 13 < 14
b.rets.extend([15.0] * 100); b.vs, b.cs = 0.6, 1.0; b.end_iter(4); assert b.stage == 2
print("(7) stage conditions: speed, length, return threshold 0.7 x stage-0 return as in Yu")
# (8) Adam state reset at a stage advance
net = torch.nn.Linear(3, 2); opt = torch.optim.Adam(net.parameters(), lr=1e-3)
net(torch.randn(4, 3)).sum().backward(); opt.step()
assert len(opt.state) > 0


class _Alg:
    pass


b.alg = _Alg(); b.alg.optimizer = opt
b.lens.extend([310.0] * 100); b.rets.extend([15.0] * 100); b.vs, b.cs = 0.6, 1.0; b.end_iter(5)
assert b.stage == 3 and len(opt.state) == 0
net(torch.randn(4, 3)).sum().backward(); opt.step(); assert len(opt.state) > 0
print("(8) Adam state emptied at the stage advance; optimiser still steps")
print("ALL PASS")
