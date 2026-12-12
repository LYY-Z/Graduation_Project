import sys, math, torch
sys.path.insert(0, sys.argv[1])
from source.algs.gram.noise_reset import reset_noise
class A(torch.nn.Module):
    def __init__(s): super().__init__(); s.log_std = torch.nn.Parameter(torch.log(torch.tensor([0.68, 0.73, 0.872, 1.356]))); s.w = torch.nn.Parameter(torch.ones(2))
a = A(); o = torch.optim.Adam(a.parameters(), 1e-3); (a.log_std.sum() + a.w.sum()).backward(); o.step()
b, n, st = reset_noise(a, 1.0, 1.0, o, False)
assert max(abs(x - 1.0) for x in a.log_std.exp().tolist()) < 1e-6 and st == "kept" and a.log_std in o.state, (n, st)
a2 = A(); b2, n2, _ = reset_noise(a2, 1.0, 0.5)
assert all(abs(y - (x + 1.0) / 2) < 1e-6 for x, y in zip([0.68, 0.73, 0.872, 1.356], a2.log_std.exp().tolist()))
_, _, st3 = reset_noise(a, 1.0, 1.0, o, True); assert a.log_std not in o.state and a.w in o.state, st3
class B(torch.nn.Module):
    def __init__(s): super().__init__(); s.std = torch.nn.Parameter(torch.tensor([0.5, 2.0]))
c = B(); reset_noise(c, 1.0); assert torch.allclose(c.std, torch.ones(2))
print("UT noise_reset OK", [round(x, 3) for x in b], "->", [round(x, 3) for x in n])
