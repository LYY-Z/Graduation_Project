"""Unit test for patch_p0.py + source/p0_eval.py (12-11 P0-2). Usage (from gram_innov): <py> scripts/cmap/ut_p0.py <ca_eval.py to patch>
Works on a temporary copy; the given file is not changed. Checks: anchors, compile, idempotence, default-off (every original
line kept, added lines all guarded by P0), deploy_context values on a fake wrapper, P0Rec window sums on synthetic data."""
import difflib
import os
import subprocess
import sys
import tempfile
import types

import torch

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "..", "code", "gram_w"))
import patch_p0 as PP  # noqa: E402
from source.p0_eval import P0Rec, deploy_context, mirror_index_sign  # noqa: E402

fails = []


def check(c, m):
    print(("PASS " if c else "FAIL ") + m)
    if not c:
        fails.append(m)


src = open(sys.argv[1]).read()
base = src if PP.MARK not in src else open(sys.argv[1] + ".bak_1211p0").read()
out = PP.apply(base)
check(PP.MARK in out, "patch applies on the unpatched source")
try:
    compile(out, "ca_eval.py", "exec"); ok = True
except SyntaxError as e:
    ok = False; print(e)
check(ok, "patched source compiles")
d = list(difflib.ndiff(base.splitlines(), out.splitlines()))
rem = [l for l in d if l.startswith("- ")]
add = [l for l in d if l.startswith("+ ")]
check(len(rem) == 1 and "or (DET and lat_mode" in rem[0], f"only one original line changed ({len(rem)})")
blocks, cur = [], []
for l in d:
    if l.startswith("+ "):
        cur.append(l[2:])
    elif l.startswith(("  ", "- ")):
        if cur:
            blocks.append(cur); cur = []
if cur:
    blocks.append(cur)
ind = lambda s: len(s) - len(s.lstrip())
guard_ok = all("P0" in b[0] and all("P0" in x or ind(x) > ind(b[0]) for x in b[1:]) for b in blocks if "elif lat_mode == \"full\"" not in b[0])
check(guard_ok and len(blocks) >= 6, f"added blocks ({len(blocks)}) start with a P0 guard; other added lines are nested under it")
with tempfile.TemporaryDirectory() as td:
    f = os.path.join(td, "ca_eval.py"); open(f, "w").write(base)
    subprocess.run([sys.executable, os.path.join(HERE, "patch_p0.py"), f], capture_output=True)
    s1 = open(f).read()
    check(s1 == out and os.path.exists(f + ".bak_1211p0") and open(f + ".bak_1211p0").read() == base, "patch_p0 writes patched file + backup")
    subprocess.run([sys.executable, os.path.join(HERE, "patch_p0.py"), f], capture_output=True)
    check(open(f).read() == s1, "idempotent (second run changes nothing)")

stageA = PP.apply(base, PP.EDITS)
check(PP.MARK in stageA and PP.MARKB not in stageA and PP.apply(stageA, PP.EDITS_B) == out, "stage A file + stage B == full patch")
with tempfile.TemporaryDirectory() as td:
    f = os.path.join(td, "ca_eval.py"); open(f, "w").write(stageA)
    subprocess.run([sys.executable, os.path.join(HERE, "patch_p0.py"), f], capture_output=True)
    check(open(f).read() == out and open(f + ".bak_1211p0").read() == stageA, "patch_p0 upgrades a stage-A file to A+B")
nm = [f"{L}_{t}_joint" for t in ("hip", "thigh", "calf", "foot") for L in ("FL", "FR", "RL", "RR")]
pm, sg = mirror_index_sign(nm)
check(pm == [1, 0, 3, 2, 5, 4, 7, 6, 9, 8, 11, 10, 13, 12, 15, 14] and sg == [-1.0] * 4 + [1.0] * 12, "mirror permutation / signs (hip flips)")
nm2 = ["FL_hip_joint", "FL_thigh_joint", "FR_hip_joint", "FR_thigh_joint"]
check(mirror_index_sign(nm2)[0] == [2, 3, 0, 1], "mirror permutation by names in any order")

# deploy_context on a fake wrapper: mass range (-1, 3), friction (0.5, 1.25), joint bias (-0.1, 0.1), motor (0.8, 1.2)
n = 4
sl = torch.ones(n, 12); sw = torch.ones(n, 4); sl[1, 4] = 0.0; sw[2, 0] = 0.0; sl[3, 0] = 0.9
act = {"base_legs": types.SimpleNamespace(get_effort_scale=lambda: sl), "wheels": types.SimpleNamespace(get_effort_scale=lambda: sw)}
w = types.SimpleNamespace(base_mass_context_include=True, base_mass_context_scale=True, base_mass_context_scale_min=-1.0, base_mass_context_scale_range=4.0,
                          friction_mult_context_include=True, friction_mult_context_scale=True, friction_mult_context_scale_min=0.5, friction_mult_context_scale_range=0.75,
                          default_friction=0.8, action_mult_context_include=False, joint_bias_context_include=True, joint_bias_context_scale=True,
                          joint_bias_context_scale_min=-0.1, joint_bias_context_scale_range=0.2, motor_strength_mult_context_include=True,
                          motor_strength_mult_context_scale=True, motor_strength_mult_context_scale_min=0.8, motor_strength_mult_context_scale_range=0.4,
                          unwrapped=types.SimpleNamespace(scene={"robot": types.SimpleNamespace(actuators=act)}))
sc = torch.cat([sl, sw], -1)
ctx = torch.cat([torch.rand(n, 1) * 2 - 1, torch.rand(n, 1) * 2 - 1, torch.rand(n, 12) * 2 - 1, -1 + 2 * (sc - 0.8) / 0.4], -1)
c = deploy_context(w, ctx)
check(torch.allclose(c[:, 0], torch.full((n,), -0.5)), "mass entry = nominal (delta 0 -> -0.5 for range -1..3)")
check(torch.allclose(c[:, 1], torch.full((n,), -1 + 2 * 0.5 / 0.75)), "friction entry = nominal (multiplier 1)")
check(torch.allclose(c[:, 2:14], torch.zeros(n, 12)), "joint-bias entries = nominal 0")
check(torch.allclose(c[1, 14 + 4], torch.tensor(-5.0)) and torch.allclose(c[2, 14 + 12], torch.tensor(-5.0)), "dead motor entries keep the true (dead) value -5")
dm = torch.zeros(n, 16, dtype=torch.bool); dm[1, 4] = True; dm[2, 12] = True
check(torch.allclose(c[:, 14:][~dm], torch.zeros(int((~dm).sum()))), "healthy motor entries = nominal strength 1 (incl. a 0.9-strength motor)")
check(len(torch.unique(c[:, 14:])) == 2, "motor entries take only two values")

# P0Rec: T = 40, onset = 5 -> w0 [55, 39) empty, so use onset = 0, T = 400: w0 [50, 399), w1 [50, 250), w2 [550, 399) empty
r = P0Rec(2, 400, 0, "cpu", b2=300)
for t in range(399):
    cmd = torch.tensor([[1.0, 0.0, 0.2], [0.0, 0.1, 0.0]])
    if t == 200:
        cmd[0, 0] = 0.5
    v = torch.tensor([[0.6, 0.3], [0.0, 0.05]])
    wl = torch.tensor([1.0, 1.0 if t < 100 else 0.0])
    r.step(t, cmd, v, torch.tensor([0.1, 0.0]), wl)
check(abs(r.s["w0"]["along"][0].item() - 0.6 * 349) < 1e-3 and abs(r.s["w0"]["n"][0].item() - 349) < 1e-6, "w0 sums: along = 0.6 x 349 steps")
check(abs(r.s["w1"]["n"][0].item() - 200) < 1e-6 and abs(r.s["w2"]["n"][0].item() - 99) < 1e-6, "w1 = 200 steps, w2 [300, 399) = 99 steps")
check(abs(r.s["w0"]["n"][1].item() - 50) < 1e-6, "dead robot: only alive steps summed")
check(r.first[0].item() == 200 and r.nchg[0].item() == 2 and r.nchg[1].item() == 0, "command change detection (alive robots)")
check(abs(r.s["w0"]["cmd"][0].item() - (349 - 1 + 0.5)) < 1e-3, "cmd sums |c_xy|")
npz = {}; r.save(npz, "dep")
check("dep_p0_w0_along" in npz and list(npz["p0_w0_ab"]) == [50, 399], "save keys")
print("ALL PASS" if not fails else f"{len(fails)} FAIL")
sys.exit(1 if fails else 0)
