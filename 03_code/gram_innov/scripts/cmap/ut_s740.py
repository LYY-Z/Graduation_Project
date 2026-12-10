"""Unit test of the S7.40 healthy-only anchor (GRAM_TEACH_HEALTHY). Usage: python ut_s740.py <dir containing source/>"""
import sys

import torch

sys.path.insert(0, sys.argv[1])
from source.algs.gram.gram_ppo import TeachLoss  # noqa: E402

torch.manual_seed(0)


class Norm:
    _mean = torch.zeros(53); _std = torch.ones(53); eps = 0.0


class Anchor:
    def act(self, o, c, h, rm):
        self.action_mean = o[:, :16] * 2.0


tl = TeachLoss([], Norm(), "cpu", 1.0, None)
tl.set_anchor(Anchor(), Norm(), 1.0); tl.healthy = True; tl.decay_its = 500
N = 6
obs = torch.randn(N, 53); ctx = torch.zeros(N, 30)
ctx[1, 14 + 3] = -5.0; ctx[4, 14 + 10] = -5.0; ctx[5, 14 + 0] = -1.0   # rows 1, 4 have a dead actuator; row 5: -1.0 is not dead
mu = torch.randn(N, 16, requires_grad=True)
hist = torch.zeros(N, 1, 53); rm = torch.zeros(N, 1)
v = tl.loss(mu, obs, ctx, hist, rm)
healthy = torch.tensor([0, 2, 3, 5])
ref = (mu[healthy] - obs[healthy, :16] * 2.0).pow(2).sum(-1).mean()
assert torch.allclose(v, ref), (v, ref)
v.backward()
assert mu.grad[[1, 4]].abs().sum() == 0 and (mu.grad[healthy].abs().sum(-1) > 0).all()
print("guided set = healthy samples only; post-onset samples zero gradient: ok; fraction", tl.hacc / tl.hn)
assert abs(tl.hacc / tl.hn - 4 / 6) < 1e-6
for k, b in ((0, 1.0), (250, 0.5), (500, 0.0), (900, 0.0)):
    tl.set_iter(k); assert abs(tl.abeta - b) < 1e-9, (k, tl.abeta)
mu.grad = None
v0 = tl.loss(mu, obs, ctx, hist, rm)
assert float(v0) == 0.0
print("anchor beta decay 1 -> 0.5 -> 0 over 500 it: ok")
# all post-onset -> zero
ctx2 = ctx.clone(); ctx2[:, 14 + 2] = -5.0; tl.set_iter(0)
assert float(tl.loss(mu, obs, ctx2, hist, rm)) == 0.0
print("ALL PASS")
