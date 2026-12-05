"""Quasi-static force-feasibility model of Go2-W with dead (zero-torque) actuators (12-05).

Everything here is first-principles + URDF / actuator-config numbers; no simulation outcome is used.
Parameters and sources (see also section 9 of 05_experiments/wheel_leg_redundancy.CN.md):
  geometry, link masses, link COMs, joint axes, joint limits : go2w_description.urdf (server assets/go2w_description, read-only copy)
  torque limit 23.5 Nm for all 16 actuators                  : go2w_assets.py actuator cfg (effort_limit=saturation_effort=23.5)
  wheel radius 0.086 m, tread centre 0.048 m outboard        : URDF collision cylinder of *_foot
  soft joint limits = 0.9 x URDF range around centre          : go2w_assets.py soft_joint_pos_limit_factor=0.9
  default stance hip 0 / thigh 0.8 / calf -1.5, base 0.40 m   : go2w_assets.py init_state, base_height_l2 target 0.40
  friction (wheel 0.8/0.6 x ground 1.0, multiplied)           : doc section 4.3 (material settings), dynamic 0.6 used as nominal mu

Model (per leg i, contact force f_i in world frame, flat ground, base level, no pitch/roll):
  joint torque of joint j on leg i:  tau_j = a_j . f_i + g_j    with a_j . f = axis_j . ((p_i - o_j) x f),  g_j = gravity moment of
                                       the links distal to j (URDF masses)
  dead joint: tau_j = 0 ; live joint: |tau_j| <= 23.5 ; wheel joint torque = r * (rolling-direction force)
  friction: octagonal pyramid inscribed in the cone |f_t| <= mu f_z
  body: sum f = M (a - g),  sum (p_i - c) x f_i = 0   (c = whole-robot CoM, angular-momentum rate neglected)
Robustness: for every dead leg joint (hip / thigh / calf) the contact point is additionally shifted by +-eps across the joint axis
  (x for thigh/calf, y for hip); the forces may re-adapt in each scenario but the required acceleration is shared.
"""
import itertools
import math
import os
import xml.etree.ElementTree as ET

import numpy as np
from scipy.optimize import brentq, fsolve, linprog

G = 9.81
TAU_MAX = 23.5
R_WHEEL = 0.086
LEGS = ["FL", "FR", "RL", "RR"]
KINDS = ["hip", "thigh", "calf", "wheel"]
HERE = os.path.dirname(os.path.abspath(__file__))
URDF = os.environ.get("GO2W_URDF", os.path.join(HERE, "go2w_description.urdf"))


def rot(axis, q):
    x, y, z = axis / np.linalg.norm(axis); c, s = math.cos(q), math.sin(q); C = 1 - c
    return np.array([[c + x * x * C, x * y * C - z * s, x * z * C + y * s],
                     [y * x * C + z * s, c + y * y * C, y * z * C - x * s],
                     [z * x * C - y * s, z * y * C + x * s, c + z * z * C]])


def rpy(r, p, y):
    return rot(np.array([0, 0, 1.]), y) @ rot(np.array([0, 1., 0]), p) @ rot(np.array([1., 0, 0]), r)


class Robot:
    def __init__(self, urdf=URDF):
        root = ET.parse(urdf).getroot()
        self.links = {}
        for l in root.findall("link"):
            i = l.find("inertial")
            if i is None:
                continue
            o = i.find("origin")
            self.links[l.get("name")] = (float(i.find("mass").get("value")),
                                         np.array([float(v) for v in o.get("xyz").split()]) if o is not None else np.zeros(3))
        self.joints = {}
        for j in root.findall("joint"):
            o = j.find("origin"); a = j.find("axis"); lim = j.find("limit")
            self.joints[j.get("name")] = dict(
                type=j.get("type"), parent=j.find("parent").get("link"), child=j.find("child").get("link"),
                xyz=np.array([float(v) for v in o.get("xyz").split()]), rpy=np.array([float(v) for v in o.get("rpy").split()]),
                axis=np.array([float(v) for v in a.get("xyz").split()]) if a is not None else np.zeros(3),
                lim=(float(lim.get("lower")), float(lim.get("upper"))) if lim is not None and lim.get("lower") else None)
        self.M = sum(m for m, _ in self.links.values())
        self.leg_links = {L: [f"{L}_hip", f"{L}_thigh", f"{L}_calf", f"{L}_foot_motor", f"{L}_foot"] for L in LEGS}
        self.side = {L: (1.0 if L[1] == "L" else -1.0) for L in LEGS}
        self.front = {L: (L[0] == "F") for L in LEGS}

    def soft_lim(self, jn):
        lo, hi = self.joints[jn]["lim"]; c, h = (lo + hi) / 2, (hi - lo) / 2 * 0.9
        return c - h, c + h

    def fk(self, q, hb):
        """q: dict joint->angle (legs). Returns world frames {link: (R, p)} and joint data {joint: (origin, axis)} (base level at height hb)."""
        T = {"base": (np.eye(3), np.array([0, 0, hb]))}
        J = {}
        todo = list(self.joints.items())
        while todo:
            rest = []
            for n, j in todo:
                if j["parent"] not in T:
                    rest.append((n, j)); continue
                Rp, pp = T[j["parent"]]
                Ro = Rp @ rpy(*j["rpy"]); po = pp + Rp @ j["xyz"]
                ax = Ro @ j["axis"] if np.any(j["axis"]) else None
                qq = q.get(n, 0.0) if j["type"] in ("revolute", "continuous") else 0.0
                Rc = Ro @ (rot(j["axis"], qq) if ax is not None else np.eye(3))
                T[j["child"]] = (Rc, po); J[n] = (po, ax)
            todo = rest
        return T, J

    def contact(self, T, L):
        """Lowest point of the wheel tread circle (radius r, centre 0.048 outboard on the wheel axis)."""
        Rw, pw = T[f"{L}_foot"]
        n = Rw @ np.array([0, 1.0, 0])                      # wheel axis
        centre = pw + n * 0.048 * self.side[L]
        d = np.array([0, 0, -1.0]) - n * (-n[2])            # -z projected into the wheel plane
        d /= np.linalg.norm(d)
        return centre + R_WHEEL * d, centre

    def com(self, T):
        m = 0; s = np.zeros(3)
        for ln, (mm, c) in self.links.items():
            if ln in T:
                R, p = T[ln]; s += mm * (p + R @ c); m += mm
        return s / m

    def leg_ik(self, L, x_off, hb, alpha=0.0, y_shift=0.0):
        """Analytic IK (URDF chain: hip x-axis, thigh offset 0.0955, L1 0.213, L2 0.2264, tread 0.048 outboard, r 0.086):
        thigh/calf such that the wheel contact is on the ground at x = hip_x + x_off for hip angle alpha (knee-backward branch).
        If y_shift != 0 the hip angle is changed instead so that the contact moves laterally by y_shift.
        Returns q dict for this leg or None if outside the soft joint limits / unreachable."""
        s = self.side[L]; L1, L2, w = 0.213, 0.2264, 0.0955 + 0.048
        hx, hy = self.joints[f"{L}_hip_joint"]["xyz"][:2]
        def solve(al):
            ca_, sa_ = math.cos(al), math.sin(al)
            uz = -(hb + s * w * sa_) / ca_ + R_WHEEL
            ux = x_off
            D2 = ux * ux + uz * uz
            ck = (D2 - L1 * L1 - L2 * L2) / (2 * L1 * L2)
            if abs(ck) > 1:
                return None
            ka = -math.acos(ck)
            th = math.atan2(-ux, -uz) - math.atan2(L2 * math.sin(ka), L1 + L2 * math.cos(ka))
            lo, hi = self.soft_lim(f"{L}_thigh_joint")
            if th < lo: th += 2 * math.pi
            if th > hi: th -= 2 * math.pi
            clo, chi = self.soft_lim(f"{L}_calf_joint"); alo, ahi = self.soft_lim(f"{L}_hip_joint")
            if not (lo <= th <= hi and clo <= ka <= chi and alo <= al <= ahi):
                return None
            y = hy + s * w * ca_ - uz * sa_ + R_WHEEL * sa_
            return th, ka, y
        r0 = solve(alpha)
        if r0 is None:
            return None
        if y_shift:
            y0 = r0[2]
            def g(al):
                r = solve(al); return np.nan if r is None else r[2] - y0 - y_shift
            grid = np.linspace(alpha - 0.9, alpha + 0.9, 73)
            vals = [g(a) for a in grid]
            for a0, a1_, v0, v1 in zip(grid[:-1], grid[1:], vals[:-1], vals[1:]):
                if np.isfinite(v0) and np.isfinite(v1) and v0 * v1 <= 0:
                    a1 = brentq(g, a0, a1_, xtol=1e-6)
                    return self.leg_ik(L, x_off, hb, a1)
            return None
        return {f"{L}_hip_joint": alpha, f"{L}_thigh_joint": r0[0], f"{L}_calf_joint": r0[1]}

    def hanging_alpha(self, L, q_leg, hb):
        """Passive equilibrium of a leg with a dead hip in swing: leg COM straight below the hip x-axis."""
        def g(al):
            q = dict(q_leg); q[f"{L}_hip_joint"] = al
            T, J = self.fk(q, hb); o, ax = J[f"{L}_hip_joint"]
            m = 0; s = np.zeros(3)
            for ln in self.leg_links[L]:
                mm, c = self.links[ln]; R, p = T[ln]; s += mm * (p + R @ c); m += mm
            return (s / m - o)[1]
        return brentq(g, -1.0, 1.0)

    def leg_terms(self, T, J, L, p):
        """For joints hip, thigh, calf, wheel of leg L: (a_j, g_j) with tau_j = a_j . f + g_j (signs: torque the ground+gravity apply)."""
        out = {}
        for k, jn in zip(KINDS, [f"{L}_hip_joint", f"{L}_thigh_joint", f"{L}_calf_joint", f"{L}_foot_joint"]):
            o, ax = J[jn]
            if k == "wheel":   # wheel joint torque from the contact force only (wheel COM on its axis)
                o = T[f"{L}_foot"][1]
            a = np.array([ax @ np.cross(p - o, e) for e in np.eye(3)])   # ax . ((p-o) x f) as a row vector in f
            idx = KINDS.index(k)
            g = 0.0; gi = np.zeros(3)   # gravity moment; inertial moment per unit base acceleration (-m a at link COM)
            for ln in self.leg_links[L][idx:]:
                if k == "wheel" and ln != f"{L}_foot":
                    continue
                mm, c = self.links[ln]; R, pl = T[ln]
                g += ax @ np.cross(pl + R @ c - o, np.array([0, 0, -mm * G]))
                gi += np.array([ax @ np.cross(pl + R @ c - o, -mm * e) for e in np.eye(3)])
            out[k] = (a, g, gi)
        return out


def friction_rows(mu, n=8):
    rows = []
    c = math.cos(math.pi / n)
    for k in range(n):
        th = 2 * math.pi * k / n
        rows.append([math.cos(th), math.sin(th), -mu * c])
    return np.array(rows)


class Stance:
    """A full-body configuration: joint angles, base height, contact points, per-leg torque rows."""
    def __init__(self, rob, q, hb, shifts=None):
        self.rob, self.q, self.hb = rob, q, hb
        T, J = rob.fk(q, hb)
        self.T, self.J = T, J
        self.c = rob.com(T)
        self.p = {}; self.terms = {}
        for L in LEGS:
            p, _ = rob.contact(T, L)
            self.p[L] = p
            self.terms[L] = rob.leg_terms(T, J, L, p)


def default_q(rob, hb=0.40, x_off=None):
    q = {}
    for L in LEGS:
        xo = -0.007 if x_off is None else x_off.get(L, -0.007)
        ql = rob.leg_ik(L, xo, hb, 0.0)
        if ql is None:
            raise RuntimeError(f"IK failed {L} {xo} {hb}")
        q.update(ql)
    return q


class Model:
    """Solve the force LPs.  dead: set of (leg, kind).  locked: set of (leg, kind) (torque free, posture fixed)."""
    def __init__(self, rob, mu=0.6, eps=0.01, nfric=8):
        self.rob, self.mu, self.eps = rob, mu, eps
        self.F = friction_rows(mu, nfric)

    def _rows(self, st, dead, shifts, accel_dir, mode):
        """Build LP for one or more scenarios. Variables per scenario: 12 forces. Shared last variable: lam (accel scale) or
        delta (virtual support).  Returns A_ub, b_ub, A_eq, b_eq builders as lists."""
        rob = self.rob; M = rob.M
        ns = len(shifts); nv = 12 * ns + 1
        Aub, bub, Aeq, beq = [], [], [], []
        for s, sh in enumerate(shifts):
            off = 12 * s
            Tf, Jf = st.T, st.J
            for li, L in enumerate(LEGS):
                d = sh.get(L, np.zeros(3))
                p = st.p[L] + d
                base = off + 3 * li
                # friction
                for r in self.F:
                    row = np.zeros(nv); row[base:base + 3] = r; Aub.append(row); bub.append(0.0)
                row = np.zeros(nv); row[base + 2] = -1; Aub.append(row); bub.append(0.0)   # fz >= 0
                for k, jn in zip(KINDS, ["hip_joint", "thigh_joint", "calf_joint", "foot_joint"]):
                    o, ax = Jf[f"{L}_{jn}"]
                    if k == "wheel":
                        o = Tf[f"{L}_foot"][1]
                    a = np.array([ax @ np.cross(p - o, e) for e in np.eye(3)])
                    g, gi = st.terms[L][k][1], st.terms[L][k][2]
                    gl = gi[0] * accel_dir[0] + gi[1] * accel_dir[1] if mode == "accel" else 0.0   # leg-link inertia x lam
                    row = np.zeros(nv); row[base:base + 3] = a; row[-1] = gl
                    if (L, k) in dead:
                        Aeq.append(row); beq.append(-g)
                    else:
                        Aub.append(row); bub.append(TAU_MAX - g)
                        Aub.append(-row); bub.append(TAU_MAX + g)
            # body balance
            for ax_i in range(3):
                row = np.zeros(nv)
                for li in range(4):
                    row[off + 3 * li + ax_i] = 1.0
                if mode == "accel":
                    if ax_i < 2:
                        row[-1] = -M * accel_dir[ax_i]; Aeq.append(row); beq.append(0.0)
                    else:
                        Aeq.append(row); beq.append(M * G)
                else:   # virtual vertical support delta*M*g at the CoM, no acceleration
                    if ax_i == 2:
                        row[-1] = M * G
                    Aeq.append(row); beq.append(M * G if ax_i == 2 else 0.0)
            for ax_i in range(3):
                row = np.zeros(nv)
                for li, L in enumerate(LEGS):
                    p = st.p[L] + sh.get(L, np.zeros(3))
                    r = p - st.c
                    for e in range(3):
                        row[off + 3 * li + e] = np.cross(r, np.eye(3)[e])[ax_i]
                Aeq.append(row); beq.append(0.0)
        return np.array(Aub), np.array(bub), np.array(Aeq), np.array(beq), nv

    def capacity(self, st, dead, shifts, accel_dir, lam_cap=3.0):
        """max lam >= 0 such that acceleration lam * accel_dir (m/s^2) is sustainable in every scenario. None if infeasible at 0."""
        Aub, bub, Aeq, beq, nv = self._rows(st, dead, shifts, accel_dir, "accel")
        c = np.zeros(nv); c[-1] = -1
        bounds = [(None, None)] * (nv - 1) + [(0, lam_cap)]
        r = linprog(c, A_ub=Aub, b_ub=bub, A_eq=Aeq, b_eq=beq, bounds=bounds, method="highs")
        return r.x[-1] if r.status == 0 else None

    def deficit(self, st, dead, shifts):
        """min fraction of the weight that a virtual support at the CoM must carry (0 = can stand)."""
        Aub, bub, Aeq, beq, nv = self._rows(st, dead, shifts, (0, 0), "support")
        c = np.zeros(nv); c[-1] = 1
        bounds = [(None, None)] * (nv - 1) + [(0, 1)]
        r = linprog(c, A_ub=Aub, b_ub=bub, A_eq=Aeq, b_eq=beq, bounds=bounds, method="highs")
        return r.x[-1] if r.status == 0 else 1.0

    def leg_load_max(self, st, dead, shifts, leg):
        """max of min-over-scenarios vertical load the given leg carries while standing (a = 0)."""
        Aub, bub, Aeq, beq, nv = self._rows(st, dead, shifts, (0, 0), "accel")
        # reuse lam variable as t <= fz_leg in every scenario
        li = LEGS.index(leg); ns = len(shifts)
        extra = []
        for s in range(ns):
            row = np.zeros(nv); row[12 * s + 3 * li + 2] = -1; row[-1] = 1; extra.append(row)
        Aub = np.vstack([Aub, extra]); bub = np.concatenate([bub, np.zeros(ns)])
        c = np.zeros(nv); c[-1] = -1
        bounds = [(None, None)] * (nv - 1) + [(0, None)]
        r = linprog(c, A_ub=Aub, b_ub=bub, A_eq=Aeq, b_eq=beq, bounds=bounds, method="highs")
        return r.x[-1] if r.status == 0 else 0.0


def robust_shifts(dead, eps):
    """Scenario list: nominal + every sign combination of +-eps shifts across each dead leg joint (hip -> y, thigh/calf -> x)."""
    dirs = []
    for (L, k) in sorted(dead):
        if k in ("thigh", "calf"):
            dirs.append((L, np.array([1.0, 0, 0])))
        elif k == "hip":
            dirs.append((L, np.array([0, 1.0, 0])))
    if eps <= 0 or not dirs:
        return [{}]
    out = [{}]
    for signs in itertools.product([-1, 1], repeat=len(dirs)):
        sh = {}
        for (L, d), sgn in zip(dirs, signs):
            sh[L] = sh.get(L, np.zeros(3)) + sgn * eps * d
        out.append(sh)
    return out
