"""Unit test of pan.py against hand values. Usage: python ut_pan.py <dir with pan.py>"""
import sys

import torch

sys.path.insert(0, sys.argv[1])
import pan as P  # noqa: E402

km = torch.zeros(5, 16, dtype=torch.bool)
km[1, 3] = True; km[2, [1, 5]] = True; km[3, [2, 6, 10, 14]] = True; km[4, [0, 5, 10, 15]] = True
assert P.task_of(km).tolist() == [0, 1, 2, 5, 4]
# hand example: task 0 -> [1, 3] mean 2 std sqrt(2) -> -0.7071, 0.7071 ; task 1 -> [10, 20, 30] mean 20 std 10 -> -1, 0, 1 ;
# task 2 single sample 5 -> unchanged
adv = torch.tensor([[1.0, 10.0], [3.0, 20.0], [5.0, 30.0]]).unsqueeze(-1)       # (T=3, N=2, 1)
task = torch.tensor([[0, 1], [0, 1], [2, 1]])
a, st = P.pan_normalize(adv, task, torch.zeros_like(adv))
exp = torch.tensor([[-0.70710678, -1.0], [0.70710678, 0.0], [5.0, 1.0]]).unsqueeze(-1)
assert torch.allclose(a, exp, atol=1e-5), a
assert st[0][0] == 2 and abs(st[0][1] - 2) < 1e-6 and abs(st[1][2] - 10) < 1e-5 and st[2][0] == 1
# affine invariance: normalising raw = normalising batch-normalised
raw = torch.randn(24, 50, 1) * 3 + 1; tk = torch.randint(0, 6, (24, 50))
bn = (raw - raw.mean()) / raw.std()
assert torch.allclose(P.pan_normalize(raw, tk, torch.zeros_like(raw))[0], P.pan_normalize(bn, tk, torch.zeros_like(raw))[0], atol=1e-4)
print("normalisation ok")
# LayerNorm hook: hidden outputs normalised, no new parameters, last layer untouched
net = torch.nn.Sequential(torch.nn.Linear(5, 8), torch.nn.ELU(), torch.nn.Linear(8, 4), torch.nn.ELU(), torch.nn.Linear(4, 1))
n0 = sum(p.numel() for p in net.parameters()); keys0 = list(net.state_dict().keys())
lins = [m for m in net.modules() if isinstance(m, torch.nn.Linear)]
for m in lins[:-1]:
    m.register_forward_hook(P.ln_hook)
x = torch.randn(7, 5)
h = net[0](x)
assert torch.allclose(h.mean(-1), torch.zeros(7), atol=1e-5) and torch.allclose(h.var(-1, unbiased=False), torch.ones(7), atol=1e-3)
assert sum(p.numel() for p in net.parameters()) == n0 and list(net.state_dict().keys()) == keys0
lin = lambda m, v: v @ m.weight.T + m.bias   # plain affine map (calling the hooked module would apply LN twice)
ref = lin(lins[2], torch.nn.functional.elu(torch.nn.functional.layer_norm(lin(lins[1], torch.nn.functional.elu(torch.nn.functional.layer_norm(x @ lins[0].weight.T + lins[0].bias, (8,)))), (4,))))
assert torch.allclose(net(x), ref, atol=1e-5)
print("layernorm hook ok")
print("ALL PASS")
