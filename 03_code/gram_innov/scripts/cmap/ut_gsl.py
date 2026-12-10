# -*- coding: utf-8 -*-
"""12-10 S7.33 C3 unit tests for GSLDemo / GSLCollector (patched gram_ppo). Run from code/gram_wfam:
  python ut_gsl.py <dir with gram_ppo_new.py>
GSL term checked against a hand calculation (math module, per-dimension Gaussian density product), plus schedule, batching,
normalization, gradient (finite differences) and the collector's keep / drop rules."""
import importlib.util, math, sys
import torch
from torch.distributions import Normal

sys.path.insert(0, ".")
sp = importlib.util.spec_from_file_location("gpn", f"{sys.argv[1]}/gram_ppo_new.py"); M = importlib.util.module_from_spec(sp); sp.loader.exec_module(M)
torch.manual_seed(0); dev = "cpu"; ok = True


def chk(name, cond, info=""):
    global ok
    print(("PASS " if cond else "FAIL ") + name + (f"  {info}" if info else "")); ok &= bool(cond)


class Norm:
    def __init__(self):
        self._mean = torch.randn(53, dtype=torch.float64) * 0.3; self._std = torch.rand(53, dtype=torch.float64) + 0.5; self.eps = 1e-2


class FakeAC:
    """mean = o[:, :16] @ W + c[:, :16] * 0.1, std = exp(log_std) (16 dims)"""
    def __init__(self):
        self.W = torch.randn(16, 16, dtype=torch.float64, requires_grad=True) * 0.1
        self.W = self.W.detach().requires_grad_(True)
        self.log_std = torch.log(torch.rand(16, dtype=torch.float64) * 0.6 + 0.7)
        self.seen = None

    def act(self, o, c, hist, rm):
        self.seen = (o.detach().clone(), c.detach().clone(), hist.shape, rm.shape)
        mu = o[:, :16] @ self.W + c[:, :16] * 0.1
        self.distribution = Normal(mu, torch.exp(self.log_std).expand_as(mu))


N = 150
raw = torch.randn(N, 53, dtype=torch.float64); ctx = torch.randn(N, 30, dtype=torch.float64); ctx[:, -16:] = 0.0
# demo actions near the fake policy so the density is not ~0 (16 dims)
nrm = Norm(); ac = FakeAC()
o_n = (raw - nrm._mean) / (nrm._std + nrm.eps)
with torch.no_grad():
    mu0 = o_n[:, :16] @ ac.W + ctx[:, :16] * 0.1
act = mu0 + 0.3 * torch.randn(N, 16, dtype=torch.float64)
path = sys.argv[1] + "/_gsl_demo_ut.pt"
torch.save(dict(obs=raw, ctx=ctx, act=act, info={"sources": "ut"}), path)

g = M.GSLDemo(path, nrm, dev, 0.5, 64, 4, None, 16)
g.obs, g.ctx, g.act = raw, ctx, act   # keep float64 for the comparison (class casts to float32 on load)
chk("load shapes", g.n == N and g.obs.shape == (N, 53))
adv = torch.tensor([-1.0, 0.3, 2.5, 1.0], dtype=torch.float64)
g.begin(adv)
chk("max_adv = max of advantages", float(g.max_adv) == 2.5)

# 1) schedule over 20 PPO minibatches (5 epochs x 4): demo term at i = 0, 4, 8, 12, 16
used = []; vals = []; idxs = []
for i in range(20):
    pos_before = g.pos; perm_before = None if g.perm is None else g.perm.clone()
    t = g.term(ac)
    if t is not None:
        used.append(i); vals.append(t); idxs.append(g.perm[g.pos - g.bs: g.pos].clone() if g.pos <= g.n else g.perm[pos_before:].clone())
chk("demo minibatch every 4th PPO minibatch starting at 0", used == [0, 4, 8, 12, 16], str(used))

# 2) hand calculation for the first demo minibatch
idx0 = idxs[0]
hand = 0.0
for k in idx0.tolist():
    on = [(raw[k, j].item() - nrm._mean[j].item()) / (nrm._std[j].item() + nrm.eps) for j in range(53)]
    p = 1.0
    for d in range(16):
        m = sum(on[j] * ac.W[j, d].item() for j in range(16)) + ctx[k, d].item() * 0.1
        s = math.exp(ac.log_std[d].item())
        p *= math.exp(-(act[k, d].item() - m) ** 2 / (2 * s * s)) / (s * math.sqrt(2 * math.pi))
    hand += p
hand = hand / len(idx0) * 0.5 * 2.5
chk("term = coef * max_adv * mean density (hand)", abs(vals[0].item() - hand) <= 1e-9 * max(1.0, abs(hand)), f"code {vals[0].item():.6e} hand {hand:.6e}")
chk("first demo minibatch size 64", len(idx0) == 64)

# 3) normalization of the demo obs (what the actor saw on the last call)
k_last = g.perm[g.pos - g.bs: g.pos] if g.pos <= g.n else None
chk("actor input = (raw - mean) / (std + eps), hist (B,16,53) zeros, robust mask (B,1)",
    torch.allclose(ac.seen[0], ((raw[k_last] - nrm._mean) / (nrm._std + nrm.eps))) and ac.seen[2] == (len(k_last), 16, 53) and ac.seen[3] == (len(k_last), 1))

# 4) batching: shuffled pass, chunks 64 / 64 / 22, each demo once per pass, then reshuffle
g2 = M.GSLDemo(path, nrm, dev, 0.5, 64, 1, None, 16)
seen = []
for _ in range(3):
    seen.append(g2._next_idx())
sizes = [len(s) for s in seen]
allidx = torch.cat(seen).sort().values
chk("one pass = chunks 64/64/22 covering every demo once", sizes == [64, 64, 22] and torch.equal(allidx, torch.arange(N)), str(sizes))
n4 = g2._next_idx(); chk("next pass reshuffles (pass counter 2)", g2.npass == 2 and len(n4) == 64)

# 5) gradient of the term w.r.t. the actor parameters vs finite differences
g3 = M.GSLDemo(path, nrm, dev, 0.5, 64, 4, None, 16); g3.obs, g3.ctx, g3.act = raw, ctx, act
g3.begin(adv); g3.perm = torch.arange(N); g3.pos = 0; g3.npass = 1
t = g3.term(ac); t.backward(); gr = ac.W.grad[3, 5].item()
h = 1e-6
def val(dw):
    with torch.no_grad():
        W0 = ac.W.clone(); ac.W[3, 5] += dw
    g4 = M.GSLDemo(path, nrm, dev, 0.5, 64, 4, None, 16); g4.obs, g4.ctx, g4.act = raw, ctx, act
    g4.begin(adv); g4.perm = torch.arange(N); g4.pos = 0; g4.npass = 1; v = g4.term(ac).item()
    with torch.no_grad():
        ac.W.copy_(W0)
    return v
fd = (val(h) - val(-h)) / (2 * h)
chk("gradient matches finite differences", abs(gr - fd) <= 1e-5 * max(1.0, abs(fd)), f"autograd {gr:.6e} fd {fd:.6e}")
chk("loss uses minus the term (density up => loss down): sign of term > 0", t.item() > 0)

# 6) collector keep / drop rules
E, T = 4, 5
c = M.GSLCollector(E, T, nrm, dev, target=100, exclude=[[8, 12]], upz=-0.9)
c.bo = c.bo.double(); c.bc = c.bc.double(); c.ba = c.ba.double()
def step(gz, dead, a_val):
    raw_o = torch.zeros(E, 53, dtype=torch.float64); raw_o[:, 5] = torch.tensor(gz, dtype=torch.float64)
    on = (raw_o - nrm._mean) / (nrm._std + nrm.eps)
    cc = torch.zeros(E, 30, dtype=torch.float64)
    for e, ds in enumerate(dead):
        for j in ds:
            cc[e, 14 + j] = -5.0
    c.record(on, cc, torch.full((E, 16), float(a_val), dtype=torch.float64))
# first episodes (random initial length): all end at step 2 by time-out -> dropped as "first"
for s in range(2):
    step([-1.0] * 4, [[], [], [], []], s)
c.after_step(torch.ones(E), torch.ones(E))
# second episodes, 3 steps; env0 time-out upright healthy -> kept; env1 terminated -> drop; env2 time-out tilted -> drop;
# env3 time-out upright but dead set 8+12 (excluded) -> drop
for s in range(3):
    step([-1.0, -1.0, -0.5, -1.0], [[], [], [], [8, 12]], 10 + s)
c.after_step(torch.ones(E), torch.tensor([1.0, 0.0, 1.0, 1.0]))
cnt = c.cnt
chk("collector counts", cnt["first"] == 4 and cnt["kept"] == 1 and cnt["terminated"] == 1 and cnt["not_upright"] == 1 and cnt["excluded"] == 1, str(cnt))
ko = c.out_o[0]; ka = c.out_a[0]
chk("kept episode = env0's 3 recorded steps (raw obs restored, executed actions)",
    ko.shape[0] == 3 and torch.allclose(ko[:, 5], torch.full((3,), -1.0, dtype=torch.float64)) and torch.allclose(ka[:, 0], torch.tensor([10.0, 11.0, 12.0], dtype=torch.float64)), f"{ko.shape}")
chk("collector kept steps 3, not done (target 100)", c.kept_steps == 3 and not c.done())
print("ALL PASS" if ok else "SOME FAILED")
