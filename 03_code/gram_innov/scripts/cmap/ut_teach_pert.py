import sys, torch
sys.path.insert(0, sys.argv[1])
from source.algs.gram.teach_pert import per_teacher_sums
mu = torch.zeros(6, 16, requires_grad=True); tgt = torch.zeros(6, 16); tgt[0, 0] = 1.0; tgt[1, :2] = 1.0; tgt[3, 5] = 2.0
d0 = torch.tensor([1, 1, 0, 0, 0, 0], dtype=torch.bool); m0 = torch.tensor([0, 0, 0, 1, 0, 0], dtype=torch.bool)
d1 = torch.zeros(6, dtype=torch.bool); m1 = torch.tensor([0, 0, 1, 0, 0, 0], dtype=torch.bool)
o = per_teacher_sums(mu, tgt, [(d0, m0), (d1, m1)])
assert o.shape == (2, 2, 2)
assert torch.allclose(o[0, 0], torch.tensor([3.0, 2.0])) and torch.allclose(o[0, 1], torch.tensor([4.0, 1.0]))
assert torch.allclose(o[1, 0], torch.zeros(2)) and torch.allclose(o[1, 1], torch.tensor([0.0, 1.0]))
print("UT teach_pert OK")
