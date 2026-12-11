# -*- coding: utf-8 -*-
"""12-11 §7.47 X1e unit test for patch_augml.py: the new assert condition (aug + mirror loss allowed only with the switch),
the original-half slicing equals the official compute_loss target pairing, and the patch applies / compiles on COPIES.
Usage: ut_augml.py <gram_on_policy_runner.py> <gram_ppo.py> (only read)"""
import os, py_compile, shutil, subprocess, sys, tempfile
import torch

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import patch_augml as P

ok = True


def chk(n, c):
    global ok
    print(("PASS " if c else "FAIL ") + n); ok &= bool(c)


def cond(env):   # the new runner assert (legshare False)
    g = lambda k, d: env.get(k, d)
    return (g("GRAM_SYM_AUG", "0") != "1" or g("GRAM_SYM_AUG_MLOSS", "0") == "1")


chk("mirror loss alone allowed", cond({}))
chk("aug + mirror loss without switch forbidden", not cond({"GRAM_SYM_AUG": "1"}))
chk("aug + mirror loss with switch allowed", cond({"GRAM_SYM_AUG": "1", "GRAM_SYM_AUG_MLOSS": "1"}))
# slicing: with an augmented batch [o; M o], our loss uses mu(M o[:B]) vs M mu(o[:B]); official uses mean_actions[B:] = mu(M o)
# vs M(mean_actions[:B]) -> identical pairs when the mirrored half is M applied to the original half
B, D = 5, 4
W = torch.randn(D, D)
M = lambda x: x.flip(-1)              # any involution stands in for the left-right map
mu = lambda x: torch.tanh(x @ W)      # an asymmetric "policy"
o = torch.randn(B, D); aug = torch.cat([o, M(o)], 0)
ours = (mu(M(aug[:B])) - M(mu(aug[:B])).detach()).pow(2).mean()
off = torch.nn.functional.mse_loss(mu(aug)[B:], M(mu(aug)[:B]).detach())
chk("original-half form == official compute_loss form", torch.allclose(ours, off))
if len(sys.argv) > 2:
    td = tempfile.mkdtemp(); r = os.path.join(td, "r.py"); p = os.path.join(td, "p.py")
    shutil.copy(sys.argv[1], r); shutil.copy(sys.argv[2], p); m0 = (open(sys.argv[1], "rb").read(), open(sys.argv[2], "rb").read())
    try:
        P.apply(r, p); chk("patch applies", True)
    except AssertionError as ex:
        print(ex); chk("patch applies", False)
    for f in (r, p):
        try:
            py_compile.compile(f, doraise=True); chk(f"compiles {os.path.basename(f)}", True)
        except Exception as ex:
            print(ex); chk(f"compiles {os.path.basename(f)}", False)
    chk("originals unchanged", (open(sys.argv[1], "rb").read(), open(sys.argv[2], "rb").read()) == m0)
print("ALL PASS" if ok else "SOME FAILED")
sys.exit(0 if ok else 1)
