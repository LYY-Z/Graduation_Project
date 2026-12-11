# -*- coding: utf-8 -*-
"""12-11 §7.47 D1 unit test: sym_probe.half_stats on hand-made numbers; patch_symprobe applies to a COPY of gram_ppo.py and compiles.
Usage: ut_symprobe.py <gram_ppo.py> (only read)"""
import math, os, py_compile, shutil, subprocess, sys, tempfile
import torch

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sym_probe import half_stats

ok = True


def chk(n, c):
    global ok
    print(("PASS " if c else "FAIL ") + n); ok &= bool(c)


B = 100
old = torch.zeros(2 * B, 1)
lp = torch.zeros(2 * B)
lp[B:] = torch.log(torch.linspace(0.5, 1.5, B))      # mirrored half: ratios 0.5 .. 1.5, original half: exactly 1
adv = torch.ones(2 * B, 1)
s = half_stats(lp, old, adv, B, 0.2)
chk("original half ratio exactly 1, width 0", s["orig"][0] == 1.0 and s["orig"][1] == 1.0 and s["orig"][2] == 1.0)
chk("original half surrogate = -mean(A) = -1", abs(s["orig"][3] + 1.0) < 1e-6)
chk("mirrored mean 1.0", abs(s["mirr"][0] - 1.0) < 1e-5)
r = torch.linspace(0.5, 1.5, B)
q = torch.quantile(r, torch.tensor([0.05, 0.95]))
chk("mirrored p5 / p95", abs(s["mirr"][1] - q[0].item()) < 1e-5 and abs(s["mirr"][2] - q[1].item()) < 1e-5)
sur = torch.max(-r, -r.clamp(0.8, 1.2)).mean().item()     # A = 1: max(-r, -clip(r)) = -min(r, clip(r))
chk("mirrored clipped surrogate by hand", abs(s["mirr"][3] - sur) < 1e-6)
adv2 = -torch.ones(2 * B, 1)
s2 = half_stats(lp, old, adv2, B, 0.2)
sur2 = torch.max(r, r.clamp(0.8, 1.2)).mean().item()
chk("negative advantages: surrogate by hand", abs(s2["mirr"][3] - sur2) < 1e-6)
if len(sys.argv) > 1:
    src = sys.argv[1]; m0 = open(src, "rb").read()
    td = tempfile.mkdtemp(); cp = os.path.join(td, "p.py"); shutil.copy(src, cp)
    res = subprocess.run([sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), "patch_symprobe.py"), cp], capture_output=True, text=True)
    chk("patch applies", res.returncode == 0)
    try:
        py_compile.compile(cp, doraise=True); chk("patched gram_ppo compiles", True)
    except Exception as ex:
        print(ex); chk("patched gram_ppo compiles", False)
    t = open(cp, encoding="utf-8").read()
    chk("2 probe blocks, both gated by GRAM_SYM_RATIO_PROBE", t.count("12-11 S7.47 X1c") == 2 and t.count('os.environ.get("GRAM_SYM_RATIO_PROBE", "0")') == 2)
    chk("original unchanged", open(src, "rb").read() == m0)
print("ALL PASS" if ok else "SOME FAILED")
sys.exit(0 if ok else 1)
