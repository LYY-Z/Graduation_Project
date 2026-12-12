import sys, torch
sys.path.insert(0, sys.argv[1])
from source.algs.gram.grad_meas import split_grads, flat, cos
torch.manual_seed(0)
lin = torch.nn.Linear(3, 2); p = list(lin.parameters()); x = torch.randn(10, 3)
l = (lin(x) ** 2).sum(-1)
m = {"a": torch.arange(10) < 3, "b": (torch.arange(10) >= 3) & (torch.arange(10) < 7), "c": torch.arange(10) >= 7, "d": torch.zeros(10, dtype=torch.bool)}
g = split_grads(l, m, p, 10)
tot = torch.autograd.grad(l.mean(), p)
s = [sum(x_) for x_ in zip(*g.values())]
assert all(torch.allclose(a, b, atol=1e-6) for a, b in zip(s, tot)), "parts do not sum to the total"
assert flat(g["d"]).abs().sum() == 0
assert abs(cos(flat(tot), flat(tot)) - 1) < 1e-6 and abs(cos(flat(tot), -flat(tot)) + 1) < 1e-6
sd0 = {k: v.clone() for k, v in lin.state_dict().items()}
assert all(torch.equal(sd0[k], v) for k, v in lin.state_dict().items())
print("UT grad_meas OK")
