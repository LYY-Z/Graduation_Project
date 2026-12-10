"""Unit test of the C3c switch (GRAM_GSL_FORM) in GSLDemo.term. Run from code/gram_wfam (or a dry copy whose parent holds source/):
python ut_c3c.py <dir containing source/>"""
import os
import sys
import tempfile

import torch

sys.path.insert(0, sys.argv[1])
from source.algs.gram.gram_ppo import GSLDemo  # noqa: E402

torch.manual_seed(0)
N = 10
d = dict(obs=torch.randn(N, 53), ctx=torch.randn(N, 30), act=torch.randn(N, 16))
f = os.path.join(tempfile.mkdtemp(), "demo.pt"); torch.save(d, f)


class Norm:
    _mean = torch.zeros(53); _std = torch.ones(53); eps = 0.0


class AC:
    def __init__(self):
        self.w = torch.nn.Parameter(torch.full((16,), 0.3))

    def act(self, o, c, h, rm):
        self.distribution = torch.distributions.Normal(o[:, :16] * self.w, torch.ones(o.shape[0], 16))


ac = AC()
for form in ("density", "logp"):
    os.environ["GRAM_GSL_FORM"] = form
    g = GSLDemo(f, Norm(), "cpu", 0.5, 4, 2, None, 1)
    g.begin(torch.tensor([1.0, 3.0, 2.0]))
    g.perm = torch.arange(N); g.pos = 0   # fixed first chunk 0..3
    t = g.term(ac)
    lp = torch.distributions.Normal(d["obs"][:4, :16] * 0.3, 1.0).log_prob(d["act"][:4]).sum(-1)
    ref = 0.5 * 3.0 * (lp.exp().mean() if form == "density" else lp.mean())
    assert torch.allclose(t, ref, atol=1e-6), (form, t, ref)
    assert g.term(ac) is None   # i = 1, freq 2
    t.backward(); assert ac.w.grad is not None and torch.isfinite(ac.w.grad).all(); ac.w.grad = None
    print(form, "ok", float(t), float(ref))
print("ALL PASS")
