"""Unit checks of the simulator interface (no policy, no performance read-out).
usage: python check_interface.py"""
import os

import mujoco
import numpy as np

import sim

HERE = os.path.dirname(os.path.abspath(__file__))
m = mujoco.MjModel.from_xml_path(os.path.join(HERE, "model", "go2w_train.xml"))


def check(name, ok):
    print(("PASS " if ok else "FAIL ") + name)
    assert ok, name


check("total mass 19.523 kg", abs(m.body_mass.sum() - 19.523) < 1e-9)
check("joint limits (front / rear thigh, calf)", np.allclose(m.joint("FL_thigh_joint").range, [-1.570796, 3.4907], atol=1e-5)
      and np.allclose(m.joint("RL_thigh_joint").range, [-0.5236, 4.5379]) and np.allclose(m.joint("FL_calf_joint").range, [-2.7227, -0.83776]))
e = sim.Env(m, 1, 0, dead=(8, 12), opts=dict(noise=False, dr=False))
o = e.observation()
check("observation: 53 dims, gravity (0,0,-1), joint offsets 0 at the default pose", o.shape == (53,) and np.allclose(o[3:6], [0, 0, -1]) and np.allclose(o[9:21], 0))
tau = e.torques(np.zeros(16))
check("zero action at default pose: zero torque", np.allclose(tau, 0))
a = np.zeros(16)
a[0], a[4], a[12] = 1.0, 1.0, 1.0
tau = e.torques(a)
check("hip +0.125 rad, thigh +0.25 rad, wheel 5 rad/s -> 3.125, 6.25, 2.5 Nm", np.allclose(tau[[0, 4, 12]], [25 * 0.125, 25 * 0.25, 0.5 * 5]))
check("saturation at 23.5 Nm", np.isclose(np.abs(e.torques(np.full(16, 100.0))).max(), 23.5))
check("context nominal", np.allclose(e.ctx[:2], [-0.5, -0.5730337], atol=1e-6) and np.all(e.ctx[2:] == 0))
check("no passive resistance before onset", np.all(e.m.dof_damping == 0) and np.all(e.m.dof_frictionloss == 0))
e.apply_fault()
tau = e.torques(np.full(16, 100.0))
dofs = e.vadr[[8, 12]]
check("dead motors: zero torque, others unaffected", np.all(tau[[8, 12]] == 0) and np.all(np.abs(np.delete(tau, [8, 12])) > 0))
check("dead joints: viscous 0.2 and friction 0.5, only there", np.all(e.m.dof_damping[dofs] == 0.2) and np.all(e.m.dof_frictionloss[dofs] == 0.5)
      and e.m.dof_damping.sum() == 0.4 and e.m.dof_frictionloss.sum() == 1.0)
check("context flags -5 on the dead motors only", np.all(e.ctx[14:][[8, 12]] == -5) and (e.ctx[14:] != 0).sum() == 2)
s1, s2 = sim.scenario(1, 7), sim.scenario(1, 7)
check("scenario is reproducible", s1["fric_mult"] == s2["fric_mult"] and np.array_equal(s1["kappa"], s2["kappa"]))


# ---- dynamic checks: the passive resistance really acts (robot held in the air, no gravity) ----------------------------
def held(dead):
    e = sim.Env(m, 1, 0, dead=dead, opts=dict(noise=False, dr=False))
    e.m.opt.gravity[:] = 0
    e.d.qpos[2] = 2.0
    e.apply_fault()
    mujoco.mj_forward(e.m, e.d)
    return e


def spin(e, dof, torque, v0, seconds):
    base = e.d.qpos[:7].copy()
    e.d.qvel[dof] = v0
    for _ in range(int(seconds / sim.DT)):
        e.d.qfrc_applied[:] = 0
        e.d.qfrc_applied[dof] = torque
        mujoco.mj_step(e.m, e.d)
        e.d.qpos[:7], e.d.qvel[:6] = base, 0          # base clamped
    return e.d.qvel[dof]


for j, name in ((0, "hip"), (4, "thigh"), (8, "calf"), (12, "wheel")):
    e = held((j,))
    dof = e.vadr[j]
    e.d.qvel[dof] = 3.0
    mujoco.mj_forward(e.m, e.d)
    check(f"dead {name}: viscous force -0.2*w", np.isclose(e.d.qfrc_passive[dof], -0.6))
    if j != 12:       # the free wheel is very light: its soft friction constraint is checked in steady rotation below
        mujoco.mj_step(e.m, e.d)
        check(f"dead {name}: dry friction -0.5 Nm against the motion", np.isclose(e.d.qfrc_constraint[dof], -0.5, atol=0.05))
e = held((12,))
w = spin(e, e.vadr[12], 0.8, 0.0, 5.0)
check(f"dead wheel under 0.8 Nm settles at 1.5 rad/s ({w:.3f})", abs(w - 1.5) < 0.01)
e = held((12,))
w = spin(e, e.vadr[12], 0.3, 0.0, 5.0)
check(f"dead wheel under 0.3 Nm only creeps ({w:.3f} rad/s, soft friction constraint)", 0 <= w < 0.45)
for fr, c in (("static", 0.8), ("dynamic", 0.6)):
    e = sim.Env(m, 1, 0, opts=dict(friction=fr))
    feet = np.isin(e.m.geom_bodyid, [e.m.body(f"{L}_foot").id for L in sim.LEGS])
    mu = e.m.geom_friction[:, 0]
    check(f"friction '{fr}': other robot parts {c}, wheels {c} x multiplier",
          np.allclose(mu[(e.m.geom_bodyid > 0) & ~feet], c) and np.allclose(mu[feet], c * e.sc["fric_mult"]))
