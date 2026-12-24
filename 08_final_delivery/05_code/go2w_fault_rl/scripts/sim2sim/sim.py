"""MuJoCo re-implementation of the Isaac Lab evaluation episode (ca_eval.py, mode 'dep') for Go2-W.

One Env = one robot = one 20 s episode. All numbers below come from the training / evaluation code and env.yaml on the
training server; nothing is tuned for MuJoCo. Joint / actuator order used everywhere ('type-major'):
  0-3 hip (FL FR RL RR), 4-7 thigh, 8-11 calf, 12-15 wheel.
"""
import copy

import mujoco
import numpy as np

LEGS = ("FL", "FR", "RL", "RR")
TYPES = ("hip", "thigh", "calf", "foot")
JOINTS = [f"{L}_{T}_joint" for T in TYPES for L in LEGS]

DT, DECIM, T_EP = 0.005, 4, 1000               # 200 Hz physics, 50 Hz control, 20 s
ONSET = 250                                    # fault at 5 s
WIN = (300, 999)                               # velocity window of the success rule (steps)
KP = np.array([25.0] * 12 + [0.0] * 4)
KD = np.array([0.5] * 16)
TAU_MAX, V_DC = 23.5, 30.0                     # DC-motor torque-speed curve
V_LIMIT = np.array([30.1] * 8 + [20.07] * 4 + [30.1] * 4)     # PhysX maxJointVelocity of the training USD
ACT_SCALE = np.array([0.125] * 4 + [0.25] * 8 + [5.0] * 4)    # leg position offsets (hip x0.5), wheel velocity
Q_DEFAULT = np.array([0.0] * 4 + [0.8] * 4 + [-1.5] * 4 + [0.0] * 4)
NOISE = dict(ang=0.2, grav=0.05, jpos=0.01, jvel=1.5)
# deployable context: nominal mass (delta 0) and friction (x1.0), zero joint bias, motor flags 0 healthy / -5 dead
CTX_NOMINAL = np.array([-1 + 2 * 1.0 / 4.0, -1 + 2 * (1.0 - 0.05) / 4.45] + [0.0] * 12 + [0.0] * 16)
CTX_DEAD = -5.0
PASSIVE_DAMPING, PASSIVE_FRICTION = 0.2, 0.5   # eta, F on dead joints from the onset on
FALL_BODIES = ("base", "Head_upper", "Head_lower") + tuple(f"{L}_{p}" for L in LEGS for p in ("hip", "thigh"))

BAD_STATE = (mujoco.mjtWarning.mjWARN_BADQPOS, mujoco.mjtWarning.mjWARN_BADQVEL, mujoco.mjtWarning.mjWARN_BADQACC)
N_WARN = int(mujoco.mjtWarning.mjNWARNING)

# Primary (pre-declared) settings; the other values exist only for sensitivity runs.
DEFAULT_OPTS = dict(friction="static",     # 'static': robot 0.8, wheels 0.8*m (PhysX static) | 'dynamic': 0.6, 0.6*m
                    impratio=1.0,          # MuJoCo default
                    noise=True,            # observation noise as in the Isaac evaluation
                    dr=True,               # payload / friction / motor strength / joint bias randomisation as in Isaac eval
                    vlimit=True)           # joint speed limits of the USD


def scenario(seed, env_id, dr=True):
    """Per-robot random draws; identical for every network (paired comparison)."""
    r = np.random.default_rng([seed, env_id, 0])
    s = dict(mass_add=r.uniform(-1.0, 3.0), fric_mult=float(np.linspace(0.05, 4.5, 64)[r.integers(64)]),
             kappa=r.uniform(0.8, 1.2, 16), bias=r.uniform(-0.1, 0.1, 12), yaw=r.uniform(-np.pi, np.pi),
             cmd=r.uniform(-1.0, 1.0, 2), wz0=r.uniform(-1.0, 1.0))
    if not dr:
        s.update(mass_add=0.0, fric_mult=1.0, kappa=np.ones(16), bias=np.zeros(12))
    return s


class Env:
    def __init__(self, base_model, seed, env_id, dead=(), opts=None, record=False):
        o = dict(DEFAULT_OPTS, **(opts or {}))
        self.o = o
        sc = scenario(seed, env_id, o["dr"])
        self.sc = sc
        self.rng = np.random.default_rng([seed, env_id, 1])          # observation noise stream
        m = copy.copy(base_model)
        self.m = m
        m.opt.impratio = o["impratio"]
        base = m.body("base").id
        self.base = base
        m.body_mass[base] += sc["mass_add"]                           # inertia unchanged (recompute_inertia False)
        # friction: ground 1.0 x robot material (PhysX 'multiply'); robot geoms have priority in the MuJoCo model
        coef = 0.8 if o["friction"] == "static" else 0.6                # every robot part, not only the wheels
        m.geom_friction[m.geom_bodyid > 0, 0] = coef
        for L in LEGS:
            m.geom_friction[m.geom_bodyid == m.body(f"{L}_foot").id, 0] = coef * sc["fric_mult"]
        d = mujoco.MjData(m)
        mujoco.mj_setConst(m, d)
        self.d = d
        self.qadr = np.array([m.joint(n).qposadr[0] for n in JOINTS])
        self.vadr = np.array([m.joint(n).dofadr[0] for n in JOINTS])
        self.qlo = np.array([m.joint(n).range[0] for n in JOINTS[:12]])
        self.qhi = np.array([m.joint(n).range[1] for n in JOINTS[:12]])
        self.fall_body = np.zeros(m.nbody, bool)
        for n in FALL_BODIES:
            self.fall_body[m.body(n).id] = True
        self.com = m.body_ipos[base].copy()
        self.dead = np.zeros(16, bool)
        self.dead[list(dead)] = True
        self.kappa = sc["kappa"].copy()
        mujoco.mj_resetData(m, d)
        yaw = sc["yaw"]
        d.qpos[:7] = [0.0, 0.0, 0.45, np.cos(yaw / 2), 0.0, 0.0, np.sin(yaw / 2)]
        d.qpos[self.qadr] = Q_DEFAULT
        mujoco.mj_forward(m, d)
        self.cmd = np.array([sc["cmd"][0], sc["cmd"][1], sc["wz0"]])  # first observation: sampled yaw rate
        self.ctx = CTX_NOMINAL.copy()
        self.last_a = np.zeros(16)
        self.t = 0
        self.alive = True              # False after base contact (Isaac terminates the episode)
        self.diverged = False          # non-finite state / MuJoCo bad-state warning: the episode counts as a failure
        self.fall_step = -1            # first contact of base / head / hip / thigh
        self.up998 = False
        self.sum_along = self.sum_cmd = self.sum_wz = 0.0
        self.n_win = 0
        self.sum_verr = 0.0
        self.n_verr = 0
        self.record = [] if record else None

    # ------------------------------------------------------------------ state
    def _base_state(self):
        q = self.d.qpos[3:7]
        R = np.zeros(9)
        mujoco.mju_quat2Mat(R, q / np.linalg.norm(q))
        R = R.reshape(3, 3)
        w_b = self.d.qvel[3:6]
        (a, b, c), (x, y, z) = w_b, self.com
        v_b = R.T @ self.d.qvel[0:3] + np.array([b * z - c * y, c * x - a * z, a * y - b * x])   # base COM velocity
        return R, v_b, w_b

    def observation(self):
        R, _, w_b = self._base_state()
        q = self.d.qpos[self.qadr[:12]] - Q_DEFAULT[:12]
        qd = self.d.qvel[self.vadr]
        ang, grav = w_b.copy(), -R[2, :]
        if self.o["noise"]:
            u = self.rng.uniform(-1.0, 1.0, 34)
            ang = ang + NOISE["ang"] * u[0:3]
            grav = grav + NOISE["grav"] * u[3:6]
            q = q + NOISE["jpos"] * u[6:18]
            qd = qd + NOISE["jvel"] * u[18:34]
        return np.concatenate([ang, grav, self.cmd, q, qd, self.last_a])

    # ------------------------------------------------------------------ actuation
    def torques(self, a):
        """explicit PD -> motor strength -> DC-motor clipping, evaluated at every physics step."""
        d = self.d
        q, qd = d.qpos[self.qadr], d.qvel[self.vadr]
        target = a * ACT_SCALE + Q_DEFAULT
        target[:12] = np.minimum(np.maximum(target[:12] + self.sc["bias"], self.qlo), self.qhi)
        tau = KP * (target - q) + KD * (0.0 - qd)
        tau[12:] = KD[12:] * (target[12:] - qd[12:])                 # wheels: velocity target, damping only
        tau *= self.kappa
        hi = np.minimum(np.maximum(TAU_MAX * (1 - qd / V_DC), 0.0), TAU_MAX)
        lo = np.minimum(np.maximum(TAU_MAX * (-1 - qd / V_DC), -TAU_MAX), 0.0)
        return np.minimum(np.maximum(tau, lo), hi)

    def apply_fault(self):
        dofs = self.vadr[self.dead]
        self.kappa[self.dead] = 0.0
        self.m.dof_damping[dofs] = PASSIVE_DAMPING
        self.m.dof_frictionloss[dofs] = PASSIVE_FRICTION
        self.ctx[14:][self.dead] = CTX_DEAD

    def _contacts(self):
        """set of bodies of the fall rule that carry a net contact force > 1 N."""
        d, m = self.d, self.m
        force = {}
        f6 = np.zeros(6)
        for i in range(d.ncon):
            c = d.contact[i]
            b1, b2 = m.geom_bodyid[c.geom1], m.geom_bodyid[c.geom2]
            if not (self.fall_body[b1] or self.fall_body[b2]):
                continue
            mujoco.mj_contactForce(m, d, i, f6)
            f6[1:3] = 0.0                                    # Isaac net_forces_w holds the normal component only
            fw = c.frame.reshape(3, 3).T @ f6[:3]
            for b, s in ((b1, -1.0), (b2, 1.0)):
                if self.fall_body[b]:
                    force[b] = force.get(b, 0.0) + s * fw
        return {b for b, f in force.items() if np.linalg.norm(f) > 1.0}

    # ------------------------------------------------------------------ one control step
    def step(self, a):
        m, d = self.m, self.d
        self.last_a = np.asarray(a, float).copy()
        if not np.isfinite(self.last_a).all():
            return self._diverge()
        hit = set()
        for k in range(DECIM):
            d.qfrc_applied[self.vadr] = self.torques(self.last_a)
            mujoco.mj_step(m, d)
            # MuJoCo resets a diverged state to the initial pose and carries on, so this has to be caught here
            if (any(d.warning[w].number for w in BAD_STATE) or not np.isfinite(d.qpos).all()
                    or not np.isfinite(d.qvel).all()):
                return self._diverge()
            if self.o["vlimit"]:
                d.qvel[self.vadr] = np.minimum(np.maximum(d.qvel[self.vadr], -V_LIMIT), V_LIMIT)
            if k >= 1 and d.ncon:                                     # Isaac contact history = last 3 physics steps
                hit |= self._contacts()
        t = self.t
        R, v_b, w_b = self._base_state()
        if self.alive and self.base in hit:
            self.alive = False
        if self.alive and t < T_EP - 1:
            if hit and self.fall_step < 0:
                self.fall_step = t
        yaw = np.arctan2(R[1, 0], R[0, 0])
        err = (0.0 - yaw + np.pi) % (2 * np.pi) - np.pi               # heading target 0, stiffness 0.5
        self.cmd[2] = np.clip(0.5 * err, -1.0, 1.0)
        upright = self.alive and (-R[2, 2] < -0.866) and d.qpos[2] > 0.25
        cxy, vxy = self.cmd[:2], v_b[:2]
        cn = float(np.linalg.norm(cxy))
        if t == T_EP - 2:
            self.up998 = upright
        if self.alive and WIN[0] <= t < WIN[1]:
            self.sum_along += float(vxy @ cxy) / max(cn, 1e-6)
            self.sum_cmd += cn
            self.sum_wz += float(w_b[2])
            self.n_win += 1
        if upright and ONSET <= t < T_EP - 1:
            self.sum_verr += float(np.linalg.norm(cxy - vxy))
            self.n_verr += 1
        if self.record is not None:
            self.record.append(d.qpos.copy())
        self.t += 1

    def _diverge(self):
        self.diverged, self.alive = True, False
        self.t += 1

    def result(self):
        L = WIN[1] - WIN[0]
        al, cm = self.sum_along / L, self.sum_cmd / L
        nofall = self.fall_step < 0
        stand = self.alive and self.up998 and nofall and not self.diverged
        warn = np.array([self.d.warning[i].number for i in range(N_WARN)], np.int64)
        return dict(success=bool(stand and (cm < 0.2 or al >= 0.5 * cm)), alive_end=bool(self.alive),
                    upright_nocontact=bool(stand), fall_step=self.fall_step, along=al, cmd=cm,
                    wz=self.sum_wz / max(self.n_win, 1), verr=self.sum_verr / max(self.n_verr, 1),
                    fric_mult=self.sc["fric_mult"], mass_add=self.sc["mass_add"],
                    diverged=bool(self.diverged), warnings=warn)


def rollout(envs, policy):
    """batched policy, sequential physics. Episodes stop early once the robot is terminated."""
    live = list(envs)
    for t in range(T_EP):
        if not live:
            break
        if t == ONSET:
            for e in live:
                if e.dead.any():
                    e.apply_fault()
        obs = np.stack([e.observation() for e in live])
        ctx = np.stack([e.ctx for e in live])
        act = policy(obs, ctx)
        for e, a in zip(live, act):
            e.step(a)
        live = [e for e in live if not e.diverged and (e.alive or e.record is not None)]
    return [e.result() for e in envs]
