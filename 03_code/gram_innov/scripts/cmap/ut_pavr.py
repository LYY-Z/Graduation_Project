# -*- coding: utf-8 -*-
"""12-11 §7.47 E3 unit test: (1) the summed-gradient hook on a 16-dim log_std follows exactly the trajectory of 8 shared parameters
under Adam with clamping; (2) the real legshare M action permutation is an involution without fixed points; (3) patch applies to
COPIES and compiles; originals unchanged. Usage: ut_pavr.py <unitree_go2_custom_env.py> <gram_actor_critic.py> <source dir parent>"""
import os, py_compile, shutil, sys, tempfile, math
import torch

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import patch_pavr as P

ok = True


def chk(n, c):
    global ok
    print(("PASS " if c else "FAIL ") + n); ok &= bool(c)


torch.manual_seed(0)
ap = torch.tensor([1, 0, 3, 2, 5, 4, 7, 6, 9, 8, 11, 10, 13, 12, 15, 14])
rep = torch.tensor([min(i, int(ap[i])) for i in range(16)])           # pair id for the shared model
a = torch.nn.Parameter(torch.zeros(16)); a.register_hook(lambda g: g + g[ap])
sh = torch.nn.Parameter(torch.zeros(16))                              # only entries rep are used
oa, osh = torch.optim.Adam([a], lr=0.05), torch.optim.Adam([sh], lr=0.05)
W = torch.randn(16)
for t in range(200):
    x = torch.randn(32, 16)
    la = ((a.exp() * x - W) ** 2).mean(); ls = ((sh[rep].exp() * x - W) ** 2).mean()
    oa.zero_grad(); osh.zero_grad(); la.backward(); ls.backward(); oa.step(); osh.step()
    with torch.no_grad():
        a.clamp_(math.log(1e-2), math.log(10.0)); sh.clamp_(math.log(1e-2), math.log(10.0))
chk("pairs stay exactly equal", torch.equal(a.detach(), a.detach()[ap]))
chk("hooked 16-dim == shared 8-param trajectory (200 Adam steps)", torch.allclose(a.detach(), sh.detach()[rep], atol=1e-6))
chk("parameters actually moved", a.detach().abs().max().item() > 0.1)
if len(sys.argv) > 3:
    sys.path.insert(0, sys.argv[3])
    from source.algs.gram.legshare import _maps
    op = _maps()["M"][0]; rap = [i - 21 for i in op[21:37]]
    chk(f"real M action perm is an involution without fixed points {rap}", sorted(rap) == list(range(16)) and all(rap[rap[i]] == i and rap[i] != i for i in range(16)))
    td = tempfile.mkdtemp(); e = os.path.join(td, "e.py"); c = os.path.join(td, "c.py")
    shutil.copy(sys.argv[1], e); shutil.copy(sys.argv[2], c); m0 = (open(sys.argv[1], "rb").read(), open(sys.argv[2], "rb").read())
    try:
        P.apply(e, c); chk("patch applies", True)
    except AssertionError as ex:
        print(ex); chk("patch applies", False)
    for f in (e, c):
        try:
            py_compile.compile(f, doraise=True); chk(f"compiles {os.path.basename(f)}", True)
        except Exception as ex:
            print(ex); chk(f"compiles {os.path.basename(f)}", False)
    chk("originals unchanged", (open(sys.argv[1], "rb").read(), open(sys.argv[2], "rb").read()) == m0)
print("ALL PASS" if ok else "SOME FAILED")
sys.exit(0 if ok else 1)
