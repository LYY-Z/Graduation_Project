# -*- coding: utf-8 -*-
"""12-11 S7.50 unit test: patch_det.py on a COPY of ca_eval.py (applies, compiles, original unchanged, switch-off logic identical)
and det_rule.DetRule on synthetic torques (CPU). Usage: ut_det.py <ca_eval.py> <det_rule.py>"""
import importlib.util, math, os, py_compile, shutil, subprocess, sys, tempfile

import numpy as np
import torch

ok = True


def chk(n, c):
    global ok
    print(("PASS " if c else "FAIL ") + n); ok &= bool(c)


src, drp = sys.argv[1], sys.argv[2]
m0 = open(src, "rb").read()
td = tempfile.mkdtemp(); cp = os.path.join(td, "ca_eval.py"); shutil.copy(src, cp)
r = subprocess.run([sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), "patch_det.py"), cp], capture_output=True, text=True)
print(r.stdout.strip(), r.stderr.strip()[-300:])
chk("patch applies (6 anchors, each exactly once)", r.returncode == 0 and "replacements 6" in r.stdout)
try:
    py_compile.compile(cp, doraise=True); chk("patched file compiles", True)
except Exception as ex:
    print(ex); chk("patched file compiles", False)
chk("original ca_eval.py unchanged by the test", open(src, "rb").read() == m0)
t = open(cp, encoding="utf-8").read(); s0 = m0.decode("utf-8")
chk("patch refuses a second application", subprocess.run([sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), "patch_det.py"), cp],
                                                          capture_output=True, text=True).returncode != 0)
# every removed line of the original is one of the two known edits (the _xcls expression; the 'hist' branch line is re-inserted verbatim)
import difflib
rem = [l for l in difflib.ndiff(s0.splitlines(), t.splitlines()) if l.startswith("- ")]
chk(f"only the _xcls line of the original is changed (removed lines: {len(rem)})", len(rem) == 1 and "_xcls = os.environ.get" in rem[0])
add = [l[2:] for l in difflib.ndiff(s0.splitlines(), t.splitlines()) if l.startswith("+ ")]
chk("DetRule / DetGrid / FalseAlarm only built inside the 'DET and lat_mode in (det, detv, deto, fa)' branch",
    t.count("dets = [DetRule(") == 1 and t.count("dets = [DetGrid(") == 1 and t.count("dets = [FalseAlarm(") == 1 and
    t.index("elif DET and lat_mode in (\"det\", \"detv\", \"deto\", \"fa\")") < min(t.index("dets = [DetRule("), t.index("dets = [DetGrid("), t.index("dets = [FalseAlarm("))
    and max(t.index("dets = [DetRule("), t.index("dets = [DetGrid("), t.index("dets = [FalseAlarm(")) < t.index("elif lat_mode == \"hist\""))
chk("detector update / save only when dets is not None", t.count("if dets is not None:") == 2)
# switch-off truth table of the one changed expression (evaluated exactly as written, old vs new)
for xcls_env in (None, "1"):
    for lm in ("full", "xc", "xcp", "gram", "det", "detv", "deto", "fa"):
        old = (xcls_env or "0") == "1" and lm in ("xc", "xcp")
        DET = False
        new = ((xcls_env or "0") == "1" and lm in ("xc", "xcp")) or (DET and lm in ("det", "detv", "deto", "fa"))
        chk(f"W_DET off, W_XC_LS={xcls_env}, mode {lm}: _xcls new == old ({new})", new == old)
# without W_DET the new modes are not accepted (fall through to the old 'else: raise ValueError(mode)')
chk("the _xcls line includes fa", 'lat_mode in ("det", "detv", "deto", "fa"))   # 12-11 S7.47 E2' in t)
chk("without W_DET, mode det falls to ValueError branch (no other branch matches 'det')",
    not any(f'lat_mode == "{m}"' in s0 or f"lat_mode.startswith(\"{m[:2]}\")" in s0 for m in ("det", "detv", "deto", "fa")))

# ---------------- DetRule ----------------
spec = importlib.util.spec_from_file_location("det_rule", drp); D = importlib.util.module_from_spec(spec); spec.loader.exec_module(D)
L = torch.full((16,), 23.5)


def mk(n=4, **k):
    a = dict(win=3, floor=1.0, ratio=0.2, noise=0.0, lag=0.0, onset=0, dead_mask=None, seed=0, dev="cpu")
    a.update(k)
    return D.DetRule(n, 16, L, a.pop("win"), a.pop("floor"), a.pop("ratio"), a.pop("noise"), a.pop("lag"), a.pop("onset"), **a)


al = torch.ones(4, dtype=torch.bool)
# a) dead motor (applied 0) with demand 5 N m: flagged at the 3rd sample (t = 2), healthy (applied = demand) never
d = mk(); c = torch.zeros(4, 16); c[:, 0] = 5.0; c[:, 1] = 5.0
for tt in range(10):
    app = c.clone(); app[:, 0] = 0.0
    d.update(tt, c, app, al)
chk("dead motor flagged after exactly win samples (tflag 2)", bool((d.tflag[:, 0] == 2).all()))
chk("healthy motor with the same demand never flagged", not bool(d.flag[:, 1:].any()))
# b) demand below the floor: no flag
d = mk(); c = torch.zeros(4, 16); c[:, 0] = 0.9
for tt in range(10):
    d.update(tt, c, torch.zeros_like(c), al)
chk("mean demand 0.9 < floor 1.0: dead motor not flagged", not bool(d.flag.any()))
# c) ratio boundary
for fr, want in ((0.19, True), (0.21, False)):
    d = mk(); c = torch.zeros(4, 16); c[:, 3] = 4.0
    for tt in range(5):
        d.update(tt, c, c * fr, al)
    chk(f"applied = {fr} x demand -> flagged {want}", bool(d.flag[:, 3].all()) == want)
# d) latch
d = mk(); c = torch.zeros(4, 16); c[:, 2] = 6.0
for tt in range(4):
    d.update(tt, c, torch.zeros_like(c), al)
for tt in range(4, 20):
    d.update(tt, c, c, al)
chk("flag latched after the motor recovers", bool(d.flag[:, 2].all()) and bool((d.tflag[:, 2] == 2).all()))
# e) clipping of the demand to the effort limit: computed 100, applied 23.5 (healthy at the limit) -> no flag
d = mk(); c = torch.zeros(4, 16); c[:, 5] = 100.0
for tt in range(5):
    d.update(tt, c, torch.full_like(c, 0.0).index_fill_(1, torch.tensor([5]), 23.5), al)
chk("demand clipped to the effort limit (saturated healthy motor not flagged)", not bool(d.flag.any()) and abs(float(d.bc[0, 5, 0]) - 23.5) < 1e-6)
chk("W_DET_ALIGN wired into DetRule and DetGrid", 'align=DETP["align"][0]' in t and 'aligns=DETP["align"]' in t)
# f) alive False -> never flagged
d = mk(); c = torch.zeros(4, 16); c[:, 0] = 5.0
for tt in range(6):
    d.update(tt, c, torch.zeros_like(c), torch.tensor([True, False, True, False]))
chk("not-alive robots never flagged", d.flag[:, 0].tolist() == [True, False, True, False])
# g) separate wheel floor
d = mk(floor=1.0, floor_w=3.0); c = torch.zeros(4, 16); c[:, 0] = 2.0; c[:, 12] = 2.0
for tt in range(5):
    d.update(tt, c, torch.zeros_like(c), al)
chk("leg floor 1.0 flags a 2 N m dead leg joint; wheel floor 3.0 does not flag a 2 N m dead wheel", bool(d.flag[:, 0].all()) and not bool(d.flag[:, 12].any()))
# h) noise: own generator (global RNG untouched), std = noise x limit, reproducible by seed
torch.manual_seed(123); s_before = torch.get_rng_state().clone()
d = mk(n=2000, noise=0.05, lag=0.0, seed=7); z = torch.zeros(2000, 16)
d.update(0, z, z, torch.ones(2000, dtype=torch.bool))
chk("global torch RNG state unchanged by detector noise", torch.equal(s_before, torch.get_rng_state()))
sd = float(d.y.std()); chk(f"noise std {sd:.3f} ~ 0.05 x 23.5 = 1.175", abs(sd - 1.175) < 0.03)
d2 = mk(n=2000, noise=0.05, lag=0.0, seed=7); d2.update(0, z, z, torch.ones(2000, dtype=torch.bool))
chk("same seed -> same noise", torch.equal(d.y, d2.y))
# i) first-order lag: unit step, lag 2 -> y1 = a, y2 = a + a(1 - a), a = 1 - exp(-1/2)
d = mk(lag=2.0); a = 1 - math.exp(-0.5)
d.update(0, torch.zeros(4, 16), torch.zeros(4, 16), al); one = torch.ones(4, 16)
d.update(1, one, one, al); y1 = float(d.y[0, 0]); d.update(2, one, one, al); y2 = float(d.y[0, 0])
chk(f"lag 2: y1 {y1:.4f} = {a:.4f}, y2 {y2:.4f} = {a + a * (1 - a):.4f}", abs(y1 - a) < 1e-6 and abs(y2 - (a + a * (1 - a))) < 1e-6)
d = mk(lag=0.0); d.update(0, one, one * 0.7, al); chk("lag 0: no lag", abs(float(d.y[0, 0]) - 0.7) < 1e-6)
# j) calibration statistics vs brute force (random torques, random alive, onset with a dead mask)
g = torch.Generator().manual_seed(5); n, T_, on = 6, 40, 15
dm = torch.zeros(n, 16, dtype=torch.bool); dm[0, 3] = True; dm[2, 13] = True
C = (torch.rand(T_, n, 16, generator=g) * 8 - 4); A = C * (torch.rand(T_, n, 16, generator=g) * 1.2); AL = torch.rand(T_, n, generator=g) > 0.1
d = mk(n=n, onset=on, dead_mask=dm, cal_wins=(1, 2, 5))
for tt in range(T_):
    d.update(tt, C[tt], A[tt], AL[tt])
good = True; hgood = True
for W in (1, 2, 5):
    ref = np.zeros((n, 16)); nall = 0; ntrig = 0
    for tt in range(W - 1, T_):
        Sc = C[tt - W + 1: tt + 1].abs().sum(0).numpy(); Se = A[tt - W + 1: tt + 1].abs().sum(0).numpy()
        okm = AL[tt].numpy()[:, None] & ~(dm.numpy() & (tt >= on))
        cond = (Se < 0.2 * Sc) & okm
        ref = np.maximum(ref, np.where(cond, Sc / W, 0)); nall += okm.sum(); ntrig += cond.sum()
    good &= np.allclose(ref, d.cal[W].numpy(), atol=1e-5)
    hgood &= int(d.hist_all[W].sum()) == nall and int(d.hist_trig[W].sum()) == ntrig
chk("calibration max-demand-under-ratio equals brute force (W 1, 2, 5)", good)
chk("calibration histograms count every alive healthy sample", hgood)
# k) demand at onset (mean |cmd| of the 5 steps before / after), delay / summary, context entries
d = mk(n=2, onset=10, dead_mask=torch.tensor([[True] + [False] * 15, [False] * 16]))
for tt in range(30):
    c = torch.zeros(2, 16); c[:, 0] = float(tt); app = c.clone()
    if tt >= 10:
        app[0, 0] = 0.0
    d.update(tt, c, app, torch.ones(2, dtype=torch.bool))
chk(f"demand before onset = mean(5..9) = 7 (got {float(d.dem_pre[0, 0]):.2f}); after = mean(10..14) = 12 (got {float(d.dem_post[0, 0]):.2f})",
    abs(float(d.dem_pre[0, 0]) - 7) < 1e-5 and abs(float(d.dem_post[0, 0]) - 12) < 1e-5)
chk(f"dead motor flagged at t = 12 (onset 10 + win - 1), tflag {int(d.tflag[0, 0])}", int(d.tflag[0, 0]) == 12)
sm = d.summary(0.02)
chk(f"summary: delay (12 + 1 - 10) x 0.02 = 0.06 s (got {sm['delay_median_s']}), no false flags", abs(sm["delay_median_s"] - 0.06) < 1e-6 and sm["false_flags_healthy_motor"] == 0)
ce = d.context_entries(); co = d.context_entries(oracle_t=9); co2 = d.context_entries(oracle_t=10)
chk("context entries: -5 where flagged, 0 elsewhere; oracle flags only from onset", float(ce[0, 0]) == -5 and float(ce[0, 1:].abs().sum()) == 0 and
    float(ce[1].abs().sum()) == 0 and float(co.abs().sum()) == 0 and float(co2[0, 0]) == -5 and float(co2.abs().sum()) == 5)

# l) proj vs abs: dead motor, demand 2 N m (8.5 % of the limit), 5 % noise, no lag, W 5. One window: P(flag) for proj ~ P(mean noise < 0.4)
#    ~ 0.77; for abs needs mean |noise| < 0.4 (|noise| mean ~0.8 sigma = 0.94) ~ 0.05. Healthy motor with proj never flagged (ratio ~ 1).
res = {}
for st in ("proj", "abs"):
    d = mk(n=4000, win=5, floor=1.0, noise=0.05, lag=0.0, stat=st, seed=3); c = torch.zeros(4000, 16); c[:, 0] = 2.0; c[:, 1] = -4.0
    for tt in range(5):
        app = c.clone(); app[:, 0] = 0.0
        d.update(tt, c, app, torch.ones(4000, dtype=torch.bool))
    res[st] = float(d.flag[:, 0].float().mean())
    if st == "proj":
        chk("stat proj: healthy motor with negative demand (-4 N m) never flagged", not bool(d.flag[:, 1].any()))
chk(f"one window: proj flags {res['proj']:.2f} (expect 0.7-0.85), abs flags {res['abs']:.3f} (expect < 0.10)", 0.7 < res["proj"] < 0.85 and res["abs"] < 0.10)
# m) DetGrid reproduces DetRule cell by cell (same noise seed for variant 0; floor fraction x limit = mean floor)
g2 = torch.Generator().manual_seed(9); n, T_ = 64, 80
C = (torch.rand(T_, n, 16, generator=g2) * 10 - 5); A = C * (torch.rand(T_, n, 16, generator=g2) * 1.1); A[40:, :, :3] = 0.0
AL = torch.ones(T_, n, dtype=torch.bool); AL[60:, :5] = False
grid = D.DetGrid(n, 16, L, (2, 5), (0.02, 0.10), ("proj", "abs"), [(0.0, 0.0), (0.05, 2.0)], onset=40, seed=4, aligns=(0, 2))
for tt in range(T_):
    grid.update(tt, C[tt], A[tt], AL[tt])
allok = True
for ci, (W, f, st, v, AA) in enumerate(grid.cells):
    nz, lg = grid.noises[v]
    r1 = D.DetRule(n, 16, L, W, f * 23.5, 0.2, nz, lg, 40, seed=4 + 1000 * v, stat=st, align=AA)
    for tt in range(T_):
        r1.update(tt, C[tt], A[tt], AL[tt])
    allok &= torch.equal(r1.tflag.to(torch.int16), grid.tflag[ci])
chk(f"DetGrid tflag equals DetRule for all {len(grid.cells)} cells (incl. align 0 / 2)", allok and len(grid.cells) == 32)
# o) alignment: estimate = demand delayed by exactly 2 steps (no noise, no lag), square wave of period 6 -> without alignment some
#    windows after each sign change have ratio < 0.2 (flag); with align 2 the ratio is exactly 1 (never flagged); a dead motor is
#    still flagged with align 2, 2 steps later than without
sq = torch.tensor([5.0 if (k // 3) % 2 == 0 else -5.0 for k in range(40)])
for A, want in ((0, True), (2, False)):
    d = mk(n=1, win=2, floor=1.0, stat="proj", align=A); c = torch.zeros(1, 16)
    for tt in range(40):
        c[0, 0] = sq[tt]; app = torch.zeros(1, 16); app[0, 0] = sq[tt - 2] if tt >= 2 else 0.0
        d.update(tt, c.clone(), app, torch.ones(1, dtype=torch.bool))
    chk(f"healthy motor, estimate = demand delayed 2 steps, align {A}: flagged {bool(d.flag[0, 0])} (expect {want})", bool(d.flag[0, 0]) == want)
dd = {}
for A in (0, 2):
    d = mk(n=1, win=3, floor=1.0, stat="proj", align=A); c = torch.zeros(1, 16); c[0, 0] = 5.0
    for tt in range(10):
        d.update(tt, c, torch.zeros(1, 16), torch.ones(1, dtype=torch.bool))
    dd[A] = int(d.tflag[0, 0])
chk(f"dead motor: flag step align 0 = {dd[0]} (expect 2), align 2 = {dd[2]} (expect 4)", dd[0] == 2 and dd[2] == 4)
# n) FalseAlarm: one motor per robot from a step in [lo, hi); avoids masked (really dead) motors; other entries unchanged
msk = torch.zeros(200, 16, dtype=torch.bool); msk[:, :15] = True
fa = D.FalseAlarm(200, 16, 100, 700, seed=1, mask=msk)
chk("FalseAlarm picks a motor without a real fault", bool((fa.m == 15).all()))
fa = D.FalseAlarm(2000, 16, 100, 700, seed=1)
chk(f"FalseAlarm times in [100, 700): {int(fa.t.min())}..{int(fa.t.max())}; motors cover 0..15", int(fa.t.min()) >= 100 and int(fa.t.max()) < 700 and len(set(fa.m.tolist())) == 16)
ctx = torch.rand(2000, 30)
c1 = fa.apply(ctx.clone(), 99, 16); chk("before any alarm time: context unchanged", torch.equal(c1, ctx))
c2 = fa.apply(ctx.clone(), 400, 16); on = fa.t <= 400
dif = (c2 != ctx)
chk("at t=400: exactly the alarmed motor of robots with t_fa <= 400 is -5, nothing else changed",
    bool((dif.sum(1) == on.long()).all()) and bool((c2[torch.arange(2000)[on], 14 + fa.m[on]] == -5).all()))
print("ALL PASS" if ok else "SOME FAILED")
sys.exit(0 if ok else 1)
