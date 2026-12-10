"""12-10 S7.43 unit test of moe_ft_env.author_action_pipeline against the authors' _pre_physics_step order
(clamp to +-desired_clip_actions -> EMA alpha * a_c + (1 - alpha) * filt -> scale). Run with PYTHONPATH = moe_ws/pylib:moe_ws/moe_ft."""
import torch
from moe_ft_env import author_action_pipeline as P

a1 = torch.tensor([[10.0, -10.0, 1.0, -2.0]]); a2 = torch.tensor([[0.0, 5.0, -1.0, 2.5]])
f0 = torch.zeros_like(a1)
c1, f1 = P(a1, f0, 3.0, 0.8)
assert torch.equal(c1, torch.tensor([[3.0, -3.0, 1.0, -2.0]])), c1                 # clamp first
assert torch.allclose(f1, 0.8 * torch.tensor([[3.0, -3.0, 1.0, -2.0]])), f1       # EMA on the CLAMPED action (10 -> 2.4, not 8)
c2, f2 = P(a2, f1, 3.0, 0.8)
assert torch.equal(c2, torch.tensor([[0.0, 3.0, -1.0, 2.5]])), c2
assert torch.allclose(f2, 0.8 * c2 + 0.2 * f1), f2
print("by hand step 2:", f2.tolist(), "=", (0.8 * c2 + 0.2 * f1).tolist())
f2r = f2.clone(); f2r[0] = 0.0                                                     # reset zeroes the filter (authors' _reset_idx)
c3, f3 = P(a1, f2r, 3.0, 0.8)
assert torch.allclose(f3, 0.8 * c3)
c4, f4 = P(a1, f0, 0.0, 0.0)                                                       # both off = identity (old behaviour)
assert torch.equal(c4, a1) and torch.equal(f4, a1)
c5, f5 = P(a1, f0, 3.0, 0.0)                                                       # clamp only
assert torch.equal(f5, c5)
print("[UT-MOEPIPE] all checks passed: clamp before EMA, EMA by hand, reset, off = identity, clamp only")
