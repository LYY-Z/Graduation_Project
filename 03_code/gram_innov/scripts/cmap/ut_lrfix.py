# -*- coding: utf-8 -*-
"""12-11 §7.47 item 4 unit test for patch_lrfix.py: the inserted snippet run on a fake runner (switch on / off), and the patch
applies to a COPY of the runner and compiles. Usage: ut_lrfix.py <gram_on_policy_runner.py> (only read)"""
import os, py_compile, shutil, subprocess, sys, tempfile, textwrap, types

import torch

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from patch_lrfix import SNIP

ok = True


def chk(n, c):
    global ok
    print(("PASS " if c else "FAIL ") + n); ok &= bool(c)


def run(env):
    self = types.SimpleNamespace(alg=types.SimpleNamespace(learning_rate=1e-3, schedule="adaptive"))
    self.alg.optimizer = torch.optim.Adam([torch.nn.Parameter(torch.zeros(3))], lr=1e-3)
    self.alg.optimizer.param_groups[0]["lr"] = 4.4e-4          # as if the adaptive schedule had moved it
    old = os.environ.pop("GRAM_LR_FIXED", None)
    if env is not None:
        os.environ["GRAM_LR_FIXED"] = env
    exec(textwrap.dedent(SNIP), {"os": os, "self": self})
    os.environ.pop("GRAM_LR_FIXED", None)
    if old is not None:
        os.environ["GRAM_LR_FIXED"] = old
    return self.alg


a = run("1e-3")
chk("on: lr 1e-3, schedule fixed, optimizer lr 1e-3", a.learning_rate == 1e-3 and a.schedule == "fixed" and a.optimizer.param_groups[0]["lr"] == 1e-3)
a = run(None)
chk("off: unchanged", a.learning_rate == 1e-3 and a.schedule == "adaptive" and a.optimizer.param_groups[0]["lr"] == 4.4e-4)
# gram_ppo adapts only when schedule == "adaptive" (checked by reading gram_ppo.py lines with 'schedule')
if len(sys.argv) > 1:
    src = sys.argv[1]; m0 = open(src, "rb").read()
    td = tempfile.mkdtemp(); cp = os.path.join(td, "r.py"); shutil.copy(src, cp)
    res = subprocess.run([sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), "patch_lrfix.py"), cp], capture_output=True, text=True)
    chk("patch applies", res.returncode == 0)
    try:
        py_compile.compile(cp, doraise=True); chk("patched runner compiles", True)
    except Exception as ex:
        print(ex); chk("patched runner compiles", False)
    chk("original unchanged", open(src, "rb").read() == m0)
    ppo = os.path.join(os.path.dirname(src), "gram_ppo.py")
    if os.path.exists(ppo):
        lines = [l for l in open(ppo, encoding="utf-8") if "self.schedule ==" in l]
        chk("every lr adaptation in gram_ppo.py is gated by schedule == 'adaptive'", len(lines) >= 1 and all('"adaptive"' in l for l in lines))
print("ALL PASS" if ok else "SOME FAILED")
sys.exit(0 if ok else 1)
