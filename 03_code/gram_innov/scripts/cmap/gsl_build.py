# -*- coding: utf-8 -*-
"""12-10 S7.33 C3 / C3b: build the GSL demo set. Usage (from code/gram_wfam):
  python gsl_build.py <out.pt> <specialist bFL demos.pt> <specialist aFL demos.pt> <generalist demos.pt>
Specialist demos (collected on 8+12 / 4+8) are added once as collected and once mirrored left-right (M from legshare._maps:
raw obs, context, action), which gives the demos for the mirror sets 9+13 / 5+9 (the env is exactly left-right symmetric, D1).
Generalist demos (all other variants, collected with the teacher sets excluded) are added as collected. Prints counts and
checks that every specialist demo's dead set is its set and every mirrored demo's dead set is the mirrored set."""
import sys
import torch

sys.path.insert(0, ".")
from source.algs.gram.legshare import _maps

out, fb, fa, fg = sys.argv[1:5]
op, os_, cp, cs = _maps()["M"]
op, os_, cp, cs = torch.tensor(op), torch.tensor(os_).double(), torch.tensor(cp), torch.tensor(cs).double()
ap, as_ = torch.tensor([i - 21 for i in op[21:37].tolist()]), os_[21:37]
O, C, A, src = [], [], [], []


def dead(c):
    return c[:, -16:] < -1.5


for f, s, ms in ((fb, [8, 12], [9, 13]), (fa, [4, 8], [5, 9])):
    d = torch.load(f, map_location="cpu")
    o, c, a = d["obs"].double(), d["ctx"].double(), d["act"].double()
    m = torch.zeros(16, dtype=torch.bool); m[s] = True; mm = torch.zeros(16, dtype=torch.bool); mm[ms] = True
    dd = dead(c); assert ((dd == m).all(-1) | (~dd.any(-1))).all(), f"{f}: dead set not {s} (or healthy before onset)"
    om, cm, am = o[:, op] * os_, c[:, cp] * cs, a[:, ap] * as_
    dm = dead(cm); assert ((dm == mm).all(-1) | (~dm.any(-1))).all(), f"{f}: mirrored dead set not {ms}"
    O += [o, om]; C += [c, cm]; A += [a, am]
    src += [f"{'+'.join(map(str, s))} {len(o)} (+ mirror {'+'.join(map(str, ms))} {len(o)}; episodes {d['info']['counts']})"]
d = torch.load(fg, map_location="cpu")
O.append(d["obs"].double()); C.append(d["ctx"].double()); A.append(d["act"].double())
src.append(f"generalist {len(d['obs'])} (episodes {d['info']['counts']})")
obs, ctx, act = torch.cat(O).float(), torch.cat(C).float(), torch.cat(A).float()
assert torch.isfinite(obs).all() and torch.isfinite(ctx).all() and torch.isfinite(act).all()
torch.save(dict(obs=obs, ctx=ctx, act=act, info=dict(sources="; ".join(src))), out)
print(f"[GSL-BUILD] {out}: {len(obs)} demo samples; " + "; ".join(src))
