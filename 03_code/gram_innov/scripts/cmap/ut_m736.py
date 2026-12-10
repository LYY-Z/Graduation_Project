"""Unit tests for m736.py (CPU). Usage: python ut_m736.py <dir containing m736.py>"""
import sys
import types

import torch

sys.path.insert(0, sys.argv[1])
import m736 as M  # noqa: E402

torch.manual_seed(0)
# 1. classify
dead = torch.zeros(7, 16, dtype=torch.bool)
dead[1, 3] = True                                  # k1
dead[2, [8, 12]] = True                            # k2 and spec bFL
dead[3, [4, 8, 11]] = True                         # k3 and spec f
dead[4, [0, 5, 10, 15]] = True                     # k4 (4 dead on 4 different legs)
dead[5, [1, 5, 9, 13]] = True                      # whole leg FR
dead[6, [0, 4, 8, 12]] = True                      # whole leg FL (= spec e)
c, sp = M.classify(dead)
assert c.tolist() == [0, 1, 2, 3, 4, 5, 5], c
assert sp["bFL"].tolist() == [False, False, True, False, False, False, False]
assert sp["f"].tolist() == [False, False, False, True, False, False, False]
assert sp["e"].tolist() == [False] * 6 + [True]
print("classify ok")

# 2. moments / summary vs direct
B = 5000
R = torch.randn(B) * 3 + 1; V = R + torch.randn(B) * 0.5; A = torch.randn(B)
d2 = torch.zeros(B, 16, dtype=torch.bool); d2[: B // 3, 2] = True
mom = M.Moments()
h = B // 2
M.batch_stats(mom, R[:h], V[:h], A[:h], M.group_masks(d2[:h]))
M.batch_stats(mom, R[h:], V[h:], A[h:], M.group_masks(d2[h:]))
out = M.summarize(mom)
m1 = d2[:, 2]
Ar = (R - V)[m1]
ev = 1 - Ar.double().var(unbiased=False) / R[m1].double().var(unbiased=False)
assert abs(out["k1"]["ev"] - float(ev)) < 1e-6, (out["k1"]["ev"], float(ev))
assert abs(out["k1"]["mse"] - float((Ar.double() ** 2).mean())) < 1e-6
assert abs(out["k1"]["absA_share"] - float(A[m1].abs().sum() / A.abs().sum())) < 1e-6
assert abs(out["k1"]["share"] - float(m1.double().mean())) < 1e-9
assert abs(out["none"]["R_std"] - float(R[~m1].double().std(unbiased=False))) < 1e-6
print("moments ok")


# 3. gradient accumulation = gradient of the per-class mean loss, at ratio 1
class AC(torch.nn.Module):
    def __init__(self):
        super().__init__()
        self.a = torch.nn.Linear(3, 2); self.c = torch.nn.Linear(3, 1); self.log_std = torch.nn.Parameter(torch.zeros(2))

    def act(self, o, ctx, h, rm):
        self.dist = torch.distributions.Normal(self.a(o), self.log_std.exp())

    def get_actions_log_prob(self, a):
        return self.dist.log_prob(a).sum(-1)

    def evaluate(self, o, ctx, h, rm):
        return self.c(o)


ac = AC()
alg = types.SimpleNamespace(clip_param=0.2, use_clipped_value_loss=True)
n = 600
o = torch.randn(n, 3); act = torch.randn(n, 2)
with torch.no_grad():
    ac.act(o, None, None, None); oldlp = ac.get_actions_log_prob(act)[:, None]; V0 = ac.evaluate(o, None, None, None).squeeze(-1)
Aa = torch.randn(n); Rr = V0 + torch.randn(n)
cls = torch.randint(0, 3, (n,))
params = list(ac.parameters())
acc = {}; cnt = {}
for s0 in range(0, n, 250):   # chunks, like the runner
    sl = slice(s0, s0 + 250)
    sur, vl, ratio = M.per_sample_losses(ac, alg, o[sl], o[sl], None, None, None, act[sl], oldlp[sl], Aa[sl], Rr[sl], V0[sl])
    assert float((ratio - 1).abs().max()) < 1e-5
    for g in range(3):
        mm = cls[sl] == g
        acc[g] = acc.get(g, 0) + M.flat_grad(sur[mm].sum(), params); cnt[g] = cnt.get(g, 0) + int(mm.sum())
for g in range(3):
    mm = cls == g
    ac.zero_grad()
    ac.act(o[mm], None, None, None)
    lp = ac.get_actions_log_prob(act[mm])
    (-(Aa[mm] * torch.exp(lp - oldlp[mm, 0]))).mean().backward()
    ref = torch.cat([(p.grad if p.grad is not None else torch.zeros_like(p)).reshape(-1) for p in params]).double()
    got = acc[g] / cnt[g]
    assert float((got - ref).abs().max()) < 1e-5, float((got - ref).abs().max())
    # critic part is untouched by the surrogate
print("gradient ok")
print("ALL PASS")
