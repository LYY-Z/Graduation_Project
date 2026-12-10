"""Unit test of the C3d switches (GRAM_GSL_RAWADV, GRAM_GSL_MAXSTD). Run on a dry copy whose dir holds the patched source/:
python ut_c3d.py <dir containing source/>
Checks: (1) switches read and printed; (2) the raw advantage used = returns - values, which is what GRAMRolloutStorage
normalises (so max_adv = max of the un-normalised advantages) - checked on a storage-like calculation and on the patched
call site text; (3) max_adv taken from the tensor given to begin(); (4) the sigma clamp code path: log_std clamped to
[log 0.5, log 1.5] gives sigma in [0.5, 1.5] and leaves in-range values unchanged; (5) default off = C3 behaviour."""
import inspect
import math
import os
import sys
import tempfile

import torch

sys.path.insert(0, sys.argv[1])
import source.algs.gram.gram_ppo as gp  # noqa: E402

torch.manual_seed(0)
N = 10
d = dict(obs=torch.randn(N, 53), ctx=torch.randn(N, 30), act=torch.randn(N, 16))
f = os.path.join(tempfile.mkdtemp(), "demo.pt"); torch.save(d, f)


class Norm:
    _mean = torch.zeros(53); _std = torch.ones(53); eps = 0.0


os.environ.pop("GRAM_GSL_RAWADV", None); os.environ.pop("GRAM_GSL_MAXSTD", None)
g0 = gp.GSLDemo(f, Norm(), "cpu", 0.5, 4, 4, None, 1)
assert g0.rawadv is False and g0.maxstd is None                      # (5) default off
os.environ["GRAM_GSL_RAWADV"] = "1"; os.environ["GRAM_GSL_MAXSTD"] = "1.5"
g = gp.GSLDemo(f, Norm(), "cpu", 0.5, 4, 4, 0.5, 1)
assert g.rawadv is True and g.maxstd == 1.5 and g.minstd == 0.5     # (1)
# (2) storage relation: advantages (before normalisation) = returns - values
returns = torch.randn(24, 8, 1) * 5 + 3; values = torch.randn(24, 8, 1)
raw = returns - values
normed = (raw - raw.mean()) / (raw.std() + 1e-8)
g.begin(raw); assert torch.isclose(g.max_adv, raw.max())                   # (3)
g.begin(normed); assert torch.isclose(g.max_adv, normed.max())
assert float(raw.max()) != float(normed.max())
src = inspect.getsource(gp)
assert "_raw_ = (self.storage.returns - self.storage.values).detach()" in src and "_GS_.begin(_raw_)" in src
# (4) sigma clamp as done after every optimizer step (min then max)
ls = torch.nn.Parameter(torch.log(torch.tensor([0.3, 0.71, 1.39, 2.0])))
with torch.no_grad():
    ls.data.clamp_(min=math.log(g.minstd)); ls.data.clamp_(max=math.log(g.maxstd))
sig = ls.exp()
assert torch.allclose(sig, torch.tensor([0.5, 0.71, 1.39, 1.5]), atol=1e-5), sig
assert "self.actor_critic.log_std.data.clamp_(max=math.log(_GS_.maxstd))" in src
print("[UT-C3D] all checks passed: switches, raw = returns - values, max_adv source, sigma clamp [0.5, 1.5], default off")
