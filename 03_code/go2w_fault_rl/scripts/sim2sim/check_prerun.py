"""Checks required before the fault evaluation (plan v2, section 6). No policy is run and no success rate is read.
usage: python check_prerun.py <path to the Isaac read-out script g29_read.py>"""
import ast
import os
import sys
import tempfile

import mujoco
import numpy as np

import sim

HERE = os.path.dirname(os.path.abspath(__file__))
m = mujoco.MjModel.from_xml_path(os.path.join(HERE, "model", "go2w_train.xml"))
QUIET = dict(noise=False, dr=False)
ZERO = np.zeros(16)


def check(name, ok):
    print(("PASS " if ok else "FAIL ") + name)
    assert ok, name


# ---- 1. contact rule: drop the robot so that exactly one kind of part touches the ground first -------------------------
def part(body):
    n = m.body(body).name
    if n == "base":
        return "base"
    if n.startswith("Head"):
        return "head"
    return n.split("_")[1]                       # hip / thigh / calf / foot


def pose_touching(want, rng):
    """random attitude and joint angles until only bodies of kind `want` are at the ground; returns (env, part set)."""
    e = sim.Env(m, 1, 0, opts=QUIET)
    d = e.d
    for _ in range(20000):
        mujoco.mj_resetData(e.m, d)
        q = rng.normal(size=4)
        if want == "foot":
            q = np.array([1.0, 0, 0, 0])
        elif want == "base":
            q = np.array([0.0, 1.0, 0, 0]) + 0.15 * rng.normal(size=4)         # upside down
        d.qpos[3:7] = q / np.linalg.norm(q)
        d.qpos[e.qadr[:12]] = sim.Q_DEFAULT[:12] if want == "foot" else rng.uniform(e.qlo, e.qhi)
        lo, hi = 0.0, 2.0                                                      # binary search for first touch
        for _ in range(25):
            z = 0.5 * (lo + hi)
            d.qpos[2] = z
            mujoco.mj_forward(e.m, d)
            floor = [c for c in d.contact[:d.ncon] if 0 in (e.m.geom_bodyid[c.geom1], e.m.geom_bodyid[c.geom2])]
            lo, hi = (z, hi) if floor else (lo, z)
        d.qpos[2] = lo - 0.002
        mujoco.mj_forward(e.m, d)
        touching = set()
        for c in d.contact[:d.ncon]:
            b = max(e.m.geom_bodyid[c.geom1], e.m.geom_bodyid[c.geom2])
            if min(e.m.geom_bodyid[c.geom1], e.m.geom_bodyid[c.geom2]) == 0:
                touching.add(part(b))
            else:
                touching.add("self")
        if touching == {want}:
            return e
    raise RuntimeError("no pose found for " + want)


rng = np.random.default_rng(0)
for want in ("base", "head", "hip", "thigh", "calf", "foot"):
    e = pose_touching(want, rng)
    e.kappa[:] = 0.0                              # limp: keep the pose while it lands
    e.d.qvel[2] = -1.0
    e.step(ZERO)
    # base contact ends the episode (alive False); head / hip / thigh are recorded in fall_step; calf and wheel neither
    fail = want in ("base", "head", "hip", "thigh")
    e.up998, e.sum_cmd = True, 0.0                      # would succeed by the velocity exemption if nothing was recorded
    check(f"{want:5s} on the ground: episode failed = {fail}, terminated = {want == 'base'}",
          e.result()["success"] == (not fail) and e.alive == (want != "base") and (e.fall_step == 0) == (fail and want != "base"))

# ---- 3. onset: torque, flags and passive resistance switch together at step 250 ---------------------------------------
dead = [1, 6, 13]
e = sim.Env(m, 1, 0, dead=dead, opts=QUIET)
dofs = e.vadr[dead]
log = []


def probe(obs, ctx):
    log.append(dict(flag=ctx[0, 14:][dead].copy()))
    return np.full((1, 16), 0.3)


orig = e.step


def step(a):
    orig(a)
    log[-1].update(kappa=e.kappa[dead].copy(), damp=e.m.dof_damping[dofs].copy(), fric=e.m.dof_frictionloss[dofs].copy(),
                   tau=e.d.qfrc_applied[dofs].copy())


e.step = step
sim.rollout([e], probe)
for t in (249, 250, 251):
    x, on = log[t], t >= 250
    check(f"step {t}: " + ("faulty" if on else "healthy"),
          np.all(x["flag"] == (-5 if on else 0)) and np.all(x["damp"] == (0.2 if on else 0)) and
          np.all(x["fric"] == (0.5 if on else 0)) and np.all((x["kappa"] == 0) == on) and
          (np.all(x["tau"] == 0) if on else np.all(x["tau"] != 0)))

# ---- 4. success rule against rob() of the Isaac read-out script ------------------------------------------------------
tree = ast.parse(open(sys.argv[1], encoding="utf-8").read())
ns = {"np": np}
exec(compile(ast.Module([f for f in tree.body if isinstance(f, ast.FunctionDef) and f.name == "rob"], []), "rob", "exec"), ns)
L = sim.WIN[1] - sim.WIN[0]
cases = [(al, cm, alive, up, fall)
         for cm in (0.0, 0.19999, 0.2, 0.20001, 1.0) for al in (-0.3, 0.0, 0.5 * cm - 1e-6, 0.5 * cm + 1e-6, cm)
         for alive in (True, False) for up in (True, False) for fall in (-1, 0, 400, 998)]
mine = []
for al, cm, alive, up, fall in cases:
    e.alive, e.up998, e.fall_step, e.diverged = alive, up, fall, False
    e.sum_along, e.sum_cmd = al * L, cm * L
    mine.append(e.result()["success"])
with tempfile.TemporaryDirectory() as tmp:
    c = list(zip(*cases))
    np.savez(os.path.join(tmp, "x.npz"), dep_surv=np.array(c[2], float), dep_up998=np.array(c[3], float),
             dep_tb_tevalfall=np.array(c[4]), p0_w0_ab=np.array(sim.WIN), dep_p0_w0_along=np.array(c[0]) * L,
             dep_p0_w0_cmd=np.array(c[1]) * L, fgrp=np.zeros(len(cases)))
    ref = ns["rob"](os.path.join(tmp, "x"))[0]
check(f"success rule equals rob() on {len(cases)} hand-made cases ({int(ref.sum())} successes)",
      np.array_equal(np.array(mine), ref) and 0 < ref.sum() < len(cases))

# ---- 5. diverged states are failures, also when MuJoCo resets them by itself -----------------------------------------
for name, edit in (("NaN velocity", lambda e: e.d.qvel.__setitem__(7, np.nan)),
                   ("NaN position", lambda e: e.d.qpos.__setitem__(2, np.nan)),
                   ("huge velocity (auto-reset)", lambda e: e.d.qvel.__setitem__(0, 1e12)),
                   ("NaN action", None)):
    e = sim.Env(m, 1, 0, opts=QUIET)
    for _ in range(5):
        e.step(ZERO)
    a = ZERO.copy()
    if edit:
        edit(e)
    else:
        a[0] = np.nan
    e.step(a)
    e.up998, e.sum_along, e.sum_cmd = True, 0.0, 0.0          # otherwise a success by the velocity exemption
    r = e.result()
    check(f"{name}: episode marked diverged and failed", r["diverged"] and not r["success"] and not r["alive_end"])
