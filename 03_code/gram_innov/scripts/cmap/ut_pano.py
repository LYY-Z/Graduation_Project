# -*- coding: utf-8 -*-
"""12-11 §7.47 E4 unit test: pan_mb_normalize by hand (per task mean 0 / unbiased std 1, single-sample task unchanged, empty task
skipped, input not modified); patch_pano applies to COPIES of the 4 training files + the eval actor_critic and they compile;
originals unchanged. Usage: ut_pano.py <wfam gram dir> <gram_w gram dir>"""
import os, py_compile, shutil, sys, tempfile
import torch

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import patch_pano as P

ok = True


def chk(n, c):
    global ok
    print(("PASS " if c else "FAIL ") + n); ok &= bool(c)


W, E = sys.argv[1], sys.argv[2]
td = tempfile.mkdtemp()
fs = {k: os.path.join(td, k) for k in ("ac.py", "st.py", "pp.py", "pan.py", "ac_eval.py")}
src = {"ac.py": f"{W}/gram_actor_critic.py", "st.py": f"{W}/gram_rollout_storage.py", "pp.py": f"{W}/gram_ppo.py", "pan.py": f"{W}/pan.py",
       "ac_eval.py": f"{E}/gram_actor_critic.py"}
m0 = {k: open(v, "rb").read() for k, v in src.items()}
for k, v in src.items():
    shutil.copy(v, fs[k])
try:
    P.apply_ac(fs["ac.py"]); P.apply_ac(fs["ac_eval.py"]); P.apply_rest(fs["st.py"], fs["pp.py"], fs["pan.py"]); chk("patch applies (5 files)", True)
except AssertionError as ex:
    print(ex); chk("patch applies (5 files)", False)
for k, f in fs.items():
    try:
        py_compile.compile(f, doraise=True); chk(f"compiles {k}", True)
    except Exception as ex:
        print(ex); chk(f"compiles {k}", False)
chk("originals unchanged", all(open(v, "rb").read() == m0[k] for k, v in src.items()))
# helper, from the patched pan.py copy
ns = {}
exec(open(fs["pan.py"], encoding="utf-8").read().replace("from __future__ import annotations", ""), ns)
f = ns["pan_mb_normalize"]
torch.manual_seed(0)
adv = torch.randn(40, 1) * 3 + 1; task = torch.tensor([0] * 20 + [1] * 19 + [4])
a0 = adv.clone(); out = f(adv, task)
chk("input not modified", torch.equal(adv, a0))
for c in (0, 1):
    x = out[task == c].reshape(-1)
    chk(f"task {c}: mean 0, unbiased std 1", abs(x.mean().item()) < 1e-5 and abs(x.std().item() - 1) < 1e-5)
chk("single-sample task 4 keeps its value", out[39, 0].item() == adv[39, 0].item())
y = adv[task == 1].reshape(-1); want = (y - y.mean()) / (y.std() + 1e-8)
chk("task 1 equals the official formula by hand", torch.allclose(out[task == 1].reshape(-1), want))
print("ALL PASS" if ok else "SOME FAILED")
sys.exit(0 if ok else 1)
