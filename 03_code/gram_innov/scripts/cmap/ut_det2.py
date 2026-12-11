# -*- coding: utf-8 -*-
"""12-11 S7.50 v2 unit tests: Cusum detector (det_rule.py), dc_clip, deto:D, and patch_det2.py on the current ca_eval.py.
Usage: ut_det2.py <repo root> [<ca_eval.py to patch-test, default code/gram_w/source/ca_eval.py.bak_1211det2 or ca_eval.py>]"""
import math, os, re, sys

import torch

ROOT = sys.argv[1] if len(sys.argv) > 1 else "."
sys.path.insert(0, os.path.join(ROOT, "code/gram_w")); sys.path.insert(0, os.path.join(ROOT, "scripts/cmap"))
from source.det_rule import Cusum, dc_clip, dc_limits, HS_DEFAULT, _lag_alpha   # noqa: E402
import patch_det2   # noqa: E402

NP = 0


def ok(c, msg):
    global NP
    if not c:
        print("FAIL", msg); sys.exit(1)
    NP += 1; print("PASS", msg)


# ---------------- patch ----------------
src = os.path.join(ROOT, "code/gram_w/source/ca_eval.py")
base = sys.argv[2] if len(sys.argv) > 2 else (src + ".bak_1211det2" if os.path.exists(src + ".bak_1211det2") else src)
s0 = open(base, encoding="utf-8").read()
if "W_DET_SIGMA" in s0:
    ok(False, "test base must be the file BEFORE patch_det2 (got an already patched file)")
s1 = patch_det2.patch(s0)
compile(s1, "ca_eval_patched", "exec"); ok(True, "patched file compiles")
try:
    patch_det2.patch(s1); ok(False, "second application refused")
except AssertionError:
    ok(True, "second application refused")
l0, l1 = s0.splitlines(), s1.splitlines()
removed = [x for x in l0 if x not in set(l1)]
ok(len(removed) == 3 and any("_xcls" in x for x in removed) and any("elif DET and lat_mode in" in x for x in removed)
   and any(x.strip() == 'if lat_mode == "fa":' for x in removed),
   f"only 3 old lines changed (_xcls; the v1 detector branch condition; 'if lat_mode == fa' -> elif inside that W_DET branch): {len(removed)}")
if os.path.exists(src):
    cur = open(src, encoding="utf-8").read()
    ok(cur == s0 or cur == s1, "current ca_eval.py is either the test base or base + this patch (no foreign change in between)")
# _xcls truth table: old vs new expression for every mode, with W_DET off and on
xo = [x for x in removed if "_xcls" in x][0].split("=", 1)[1].split("#")[0].strip()
xn = [x for x in l1 if "_xcls =" in x and "deto:" in x][0].split("=", 1)[1].split("#")[0].strip()
modes = ["full", "xc", "xcp", "det", "detv", "deto", "fa", "dep", "hist", "zero", "gram", "deto:5", "deto:0", "td:3"]
for DET in (False, True):
    for P0 in (False, True):
        for env in ("0", "1"):
            os.environ["W_XC_LS"] = env
            for lat_mode in modes:
                a = eval(xo, {"os": os, "DET": DET, "P0": P0, "lat_mode": lat_mode})
                b = eval(xn, {"os": os, "DET": DET, "P0": P0, "lat_mode": lat_mode})
                if lat_mode.startswith("deto:") and DET:
                    if not b:
                        ok(False, f"deto:D must read the estimated context ({lat_mode})")
                elif a != b:
                    ok(False, f"_xcls differs DET={DET} P0={P0} W_XC_LS={env} mode={lat_mode}")
ok(True, "_xcls: identical to before for all modes except deto:D (which needs W_DET=1); W_DET off -> identical for all modes")
blk = s1[s1.index("12-11 S7.50 v2 (W_DET_STAT=cusum)"):][:400]
ok("if DET:" in s1[s1.index("DET = E(\"W_DET\""):s1.index("12-11 S7.50 v2 (W_DET_STAT=cusum)")], "v2 config block sits inside `if DET:`")

# ---------------- dc clip ----------------
class Act:
    def __init__(s, vel, sat=23.5, vl=30.0, el=23.5):
        s._joint_vel = vel; s._saturation_effort = sat; s.velocity_limit = vl; s.effort_limit = el; s._zeros_effort = torch.zeros_like(vel)


def ref_clip(a, effort, scale):   # literal copy of ScaledDCMotor._clip_effort (envs_utils.py:404-412)
    scaled_effort = scale * effort
    max_effort = a._saturation_effort * (1.0 - a._joint_vel / a.velocity_limit)
    max_effort = torch.clip(max_effort, min=a._zeros_effort, max=torch.full_like(max_effort, a.effort_limit))
    min_effort = a._saturation_effort * (-1.0 - a._joint_vel / a.velocity_limit)
    min_effort = torch.clip(min_effort, min=torch.full_like(min_effort, -a.effort_limit), max=a._zeros_effort)
    return torch.clip(scaled_effort, min=min_effort, max=max_effort)


g = torch.Generator().manual_seed(0)
n = 512
vl_ = torch.randn((n, 12), generator=g) * 20; vw_ = torch.randn((n, 4), generator=g) * 25
L, W = Act(vl_), Act(vw_)
eff = torch.randn((n, 16), generator=g) * 30
sc = 0.8 + 0.4 * torch.rand((n, 16), generator=g)
r1 = torch.cat([ref_clip(L, eff[:, :12], torch.ones(n, 12)), ref_clip(W, eff[:, 12:], torch.ones(n, 4))], -1)
ok(torch.equal(dc_clip(eff, [L, W]), r1), "dc_clip at strength 1 == actuator clip (literal copy), legs + wheels")
r2 = torch.cat([ref_clip(L, eff[:, :12], sc[:, :12]), ref_clip(W, eff[:, 12:], sc[:, 12:])], -1)
ok(torch.allclose(dc_clip(eff, [L, W], scale=sc), r2), "dc_clip with strength == actuator clip with strength")
a30 = Act(torch.full((1, 1), 30.0))
ok(float(dc_limits(torch.tensor([[20.0]]), a30._joint_vel, 23.5, 30.0, 23.5)) == 0.0 and
   float(dc_limits(torch.tensor([[-20.0]]), a30._joint_vel, 23.5, 30.0, 23.5)) == -20.0, "at +30 rad/s: positive torque -> 0, negative kept")

# ---------------- cusum ----------------
lim = torch.full((16,), 23.5)
ident = lambda c: c


def mk(n_, sensors, mlag, hs, h_close=None, dead=None, onset=0, seed=0, sigma=0.05, clipf=ident):
    return Cusum(n_, 16, lim, sigma, sensors, mlag, hs, onset, clipf, dead_mask=dead, seed=seed, h_close=h_close)


sig = 0.05 * 23.5
# llr equals the Gaussian log likelihood ratio log N(y; 0, s) - log N(y; m, s)
c = mk(4, [(0.0, 0.0)], 0.0, [10.0])
m_ = torch.randn((4, 16), generator=g) * 5; y_ = torch.randn((4, 16), generator=g) * 5
ref = (-(y_ ** 2) + (y_ - m_) ** 2) / (2 * sig * sig)
ok(torch.allclose(c.llr(m_, y_), ref, atol=1e-4), "l_t = log N(y;0,sigma) - log N(y;m,sigma)")
# dead motor, constant demand, no noise: flag exactly at step ceil(h 2 s^2 / m^2) (first step with S > h)
for mval, h in ((5.0, 40.0), (2.0, 10.0), (10.0, 160.0)):
    c = mk(2, [(0.0, 0.0)], 0.0, [h], h_close=h)
    inc = mval * mval / (2 * sig * sig); k_exp = math.floor(h / inc) + 1
    for t in range(200):
        c.update(t, torch.full((2, 16), mval), torch.zeros((2, 16)), torch.ones(2, dtype=torch.bool))
    ok(int(c.tclose[0, 0]) == k_exp - 1 and int(c.tflag[0, 0, 0, 0]) == k_exp - 1, f"dead m={mval} h={h}: flag at step {k_exp - 1} (S increment {inc:.2f})")
# healthy, no noise, applied = demand: S stays 0
c = mk(8, [(0.0, 2.0)], 2.0, HS_DEFAULT, h_close=5.0)
for t in range(300):
    cmd = torch.randn((8, 16), generator=g) * 15
    c.update(t, cmd, cmd, torch.ones(8, dtype=torch.bool))
ok(float(c.S.max()) == 0.0 and not c.flag.any() and int((c.tflag >= 0).sum()) == 0, "healthy noise-free with matching lag: S = 0, never flagged")
# lag mismatch (sensor lag 3, model lag 2) on a healthy motor -> S grows only through the phase error (sanity: model lag 0 vs sensor 0 is exact)
c = mk(8, [(0.0, 0.0)], 0.0, [5.0], h_close=5.0)
for t in range(300):
    cmd = torch.randn((8, 16), generator=g) * 15; c.update(t, cmd, cmd, torch.ones(8, dtype=torch.bool))
ok(float(c.S.max()) == 0.0, "no lag on both sides: S = 0")
# m uses the ASSUMED lag, y the TRUE sensor lag
c = mk(1, [(0.0, 3.0)], 2.0, [1e9])
x = [torch.full((1, 16), float(v)) for v in (10, -5, 7, 0, 3)]
ym = None; mm = None
for t, v in enumerate(x):
    c.update(t, v, v, torch.ones(1, dtype=torch.bool))
    ym = v.clone() if ym is None else ym + _lag_alpha(3.0) * (v - ym); mm = v.clone() if mm is None else mm + _lag_alpha(2.0) * (v - mm)
ok(torch.allclose(c.y[0], ym) and torch.allclose(c.m, mm), "estimate uses the sensor lag, model uses the assumed lag")
# healthy-model clip is applied to the demand (speed-limit case): applied = clipped -> no alarm; v1-style unclipped model would alarm
vel = torch.full((4, 16), 29.5)
A1 = Act(vel[:, :12]); A2 = Act(vel[:, 12:])
cf = lambda cc: dc_clip(cc, [A1, A2])
c = mk(4, [(0.0, 0.0)], 0.0, [5.0], h_close=5.0, clipf=cf)
for t in range(100):
    cmd = torch.full((4, 16), 23.5); app = dc_clip(cmd, [A1, A2])
    c.update(t, cmd, app, torch.ones(4, dtype=torch.bool))
ok(not c.flag.any() and float(app.abs().max()) < 0.5, "wheel at 29.5 rad/s: applied ~0, model predicts it -> no alarm")
# noise: std, own generator, seed reproducible, global RNG untouched
torch.manual_seed(123); r0 = torch.rand(1)
torch.manual_seed(123)
c1 = mk(256, [(0.05, 0.0), (0.10, 0.0)], 0.0, [1e9], seed=7); c2 = mk(256, [(0.05, 0.0), (0.10, 0.0)], 0.0, [1e9], seed=7)
z = torch.zeros((256, 16))
c1.update(0, z, z, torch.ones(256, dtype=torch.bool)); c2.update(0, z, z, torch.ones(256, dtype=torch.bool))
ok(torch.equal(c1.y[0], c2.y[0]) and torch.equal(c1.y[1], c2.y[1]), "same seed -> same noise")
ok(abs(float(c1.y[0].std()) / 23.5 - 0.05) < 0.003 and abs(float(c1.y[1].std()) / 23.5 - 0.10) < 0.006, "noise std per sensor setting")
ok(float(torch.rand(1)) == float(r0), "global RNG untouched")
# multi-h passive log equals single-h closed-loop runs; monotone in h; alive gating
dead = torch.zeros((64, 16), dtype=torch.bool); dead[:32, 3] = True
cs = [mk(64, [(0.05, 2.0)], 2.0, HS_DEFAULT, dead=dead, onset=50, seed=3)] + [mk(64, [(0.05, 2.0)], 2.0, [h], h_close=h, dead=dead, onset=50, seed=3) for h in (5.0, 40.0, 160.0)]
for t in range(400):
    cmd = torch.randn((64, 16), generator=g) * 6 + 4
    app = cmd.clone(); app[dead & (t >= 50)] = 0.0
    alive = torch.ones(64, dtype=torch.bool); alive[60:] = t < 200
    for c in cs:
        c.update(t, cmd, app, alive)
H = HS_DEFAULT
okk = all(torch.equal(cs[0].tflag[0, H.index(h)].long(), cs[i + 1].tclose) for i, h in enumerate((5.0, 40.0, 160.0)))
ok(okk, "passive multi-h flag times == closed-loop single-h flag times")
tf = cs[0].tflag[0].long(); tf = torch.where(tf < 0, torch.full_like(tf, 10 ** 6), tf)
ok(bool((tf[1:] >= tf[:-1]).all()), "flag time non-decreasing in h")
ok(bool((cs[0].tflag[0, :, 60:] < 200).all() | (cs[0].tflag[0, :, 60:] < 0).all()) and int((cs[0].tflag[0, :, 60:] >= 200).sum()) == 0, "no flags after the robot died")
ok(bool((cs[0].tflag[0, H.index(40.0), :32, 3] >= 50).all()), "dead motor flagged after onset at h = 40")
# context entries: closed loop flag, oracle, oracle delayed (deto:D)
c = cs[2]
ce = c.context_entries(); ok(torch.equal(ce == -5.0, c.flag), "context -5 exactly where flagged, else 0")
for D in (0, 5, 17):
    on = [t for t in range(45, 80) if bool((c.context_entries(oracle_t=t - D) == -5.0)[0, 3])]
    ok(on and on[0] == 50 + D and not bool((c.context_entries(oracle_t=100 - D) == -5.0)[40].any()), f"deto:{D}: dead flag from onset + {D}, healthy robot never")
# save / summary
npz = {}; cs[0].save(npz, "detv"); ok(npz["detv_cs_tflag"].shape == (1, len(H), 64, 16) and "detv_cs_scale0" not in npz, "save shapes")
sm = cs[2].summary(0.02); ok(sm["dead_motors"] == 32 and sm["h_close"] == 40.0, "summary")
print(f"ALL PASS ({NP})")
