"""12-12 §7.58 unit test of vrho.py. Run: python ut_vrho.py <code/gram_wfam>. Toy actor (actor.net = Linear-ELU-Linear, log_std),
loss_rl = surrogate-like term on mu and log_std, teacher term = beta * mean ||mu - target||^2 on a subset. Checks:
(1) s = min(1, rho |g_rl| / |g_imit|) and applied grad = g_rl + s g_imit; (2) rho = inf bit-identical to the original single backward;
(3) g_rl (the grads of the loss without the teacher term) bit-identical with and without the switch; (4) cap is a no-op when rho is huge."""
import math, sys
import torch
sys.path.insert(0, sys.argv[1])
from source.algs.gram.vrho import VRho, _norm
torch.manual_seed(0)


class AC(torch.nn.Module):
    def __init__(self):
        super().__init__()
        self.actor = torch.nn.Module(); self.actor.net = torch.nn.Sequential(torch.nn.Linear(6, 8), torch.nn.ELU(), torch.nn.Linear(8, 4))
        self.log_std = torch.nn.Parameter(torch.zeros(4))


class Alg:
    pass


ac = AC(); x = torch.randn(32, 6); tgt = torch.randn(32, 4) * 3; sel = torch.arange(32) % 3 == 0; adv = torch.randn(32)
sd0 = {k: v.clone() for k, v in ac.state_dict().items()}
def terms():
    mu = ac.actor.net(x); lp = (-(mu.detach() + 0.1 - mu) ** 2 / (2 * ac.log_std.exp() ** 2)).sum(-1)
    l_rl = -(adv * lp.exp().clamp(max=10)).mean() - 0.01 * ac.log_std.sum()
    tlv = 1.0 * (mu[sel] - tgt[sel]).pow(2).sum(-1).mean()
    return l_rl, tlv
def grads():
    return {id(p): p.grad.clone() for p in ac.parameters() if p.grad is not None}
def zero():
    for p in ac.parameters():
        p.grad = None
alg = Alg(); alg.actor_critic = ac
# original single backward
zero(); l, t = terms(); (l + t).backward(); g_orig = grads()
# rho = inf through VRho
zero(); vr = VRho(alg, "inf"); l, t = terms(); vr.backward(l + t, t); g_inf = grads()
assert g_orig.keys() == g_inf.keys() and all(torch.equal(g_orig[k], g_inf[k]) for k in g_orig), "rho = inf not bit-identical"
# g_rl alone
zero(); l, t = terms(); l.backward(); g_rl_ref = [p.grad.clone() for p in vr.P]
for rho in (0.3, 1.0, 3.0):
    zero(); v = VRho(alg, rho); l, t = terms(); s = v.backward(l, t)
    gr, gi = v.last["gr"], v.last["gi"]
    assert all(torch.equal(a, b) for a, b in zip(gr, g_rl_ref)), "g_rl changed by the switch"
    s_ref = min(1.0, rho * _norm(gr) / _norm(gi)); assert abs(s - s_ref) < 1e-12, (s, s_ref)
    assert all(torch.allclose(p.grad, a + s_ref * b, atol=1e-6, rtol=0) for p, a, b in zip(v.P, gr, gi)), "applied grad != g_rl + s g_imit"
    print(f"rho {rho}: |g_rl| {_norm(gr):.4f} |g_imit| {_norm(gi):.4f} s {s:.5f}")
zero(); v = VRho(alg, 1e9); l, t = terms(); s = v.backward(l, t)
assert s == 1.0 and all(torch.allclose(p.grad, g_orig[id(p)], atol=1e-5) for p in v.P), "huge rho must equal the uncapped gradient"
assert all(torch.equal(sd0[k], v_) for k, v_ in ac.state_dict().items()), "parameters changed"
print("UT vrho OK")
