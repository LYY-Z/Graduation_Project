"""12-11 P0-2 (master_plan_v3 §5, §6.1): deployable input + per-window metric sums for ca_eval.py (switch W_P0=1, default off).

deploy_context(wrapper, ctx): the 'deployable input' of the plan: mass, friction, joint offsets at their NOMINAL value
  (delta mass 0, friction multiplier 1, joint bias 0, put through the wrapper's own context scaling); the 16 motor-strength
  entries take only two values: nominal strength 1.0 when the actuator is healthy, the true (dead) value when it is dead.
  Dead = the actuator's effort scale is 0 at this step (so before the fault onset every entry is nominal).
P0Rec: per robot and window, sums over steps t in [a, b) of
  along = v_xy . c_xy / |c_xy|   (body frame, the command of that step; = the definition of 'prog' in ca_eval)
  cmd   = |c_xy|,   wz = actual yaw rate,   cwz = commanded yaw rate,   n = alive & not-reset steps
  plus the first / number of xy-command changes of alive robots (documents when the command is resampled).
  Windows (steps, 0.02 s): W0 = [onset+50, T-1) main window 'fault + 1 s to episode end' (eval has no command resample,
  see §7.51); W1 = [onset+50, onset+250) 'fault + 1-5 s'; W2 = [W_P0_B2 (550), T-1). T-1 is the time-out step (reset
  pose), excluded as in ca_eval's up998.
Metric (p0_metric.py): window passes if mean cmd < 0.2, else mean along >= thr * mean cmd, both divided by the full window
  length b - a (a robot that died contributes 0 after death; it fails 'upright at the end' anyway)."""
import torch

LEGSWAP = {"FL": "FR", "FR": "FL", "RL": "RR", "RR": "RL"}


def mirror_index_sign(names):
    """names: joint names (e.g. 'FL_hip_joint') -> (perm, sign): value'[c] = sign[c] * value[perm[c]] is the left-right mirror.
    Hip joints flip sign (abduction), thigh / calf / wheel keep it (same convention as the P8 / W_MIRCHK maps in ca_eval)."""
    perm = [names.index(LEGSWAP[nm[:2]] + nm[2:]) for nm in names]
    sign = [-1.0 if "hip" in nm else 1.0 for nm in names]
    return perm, sign


class MirrorPair:
    """12-11 P0-2 mirror check (W_P0_MIRPAIR=K): env i with (i % 2K) < K is paired with env i + K, which receives the left-right
    mirror of env i: startup draws (base mass / inertia, wheel friction materials + GRAM friction multiplier, joint offsets
    = action shift, motor strengths) in params(), and the post-reset state (root pose / velocity, joint state, velocity command,
    heading target) in state(). The job's group list must be [A_1..A_K, M(A_1)..M(A_K)] so env i + K runs the mirrored fault."""

    def __init__(self, u, robot, legs, wheels, base_leg, base_wheel, K):
        self.u, self.r, self.legs, self.wheels, self.bl, self.bw, self.K = u, robot, legs, wheels, base_leg, base_wheel, K
        n = u.num_envs
        dev = robot.data.joint_pos.device
        self.ii = torch.tensor([i for i in range(n) if i % (2 * K) < K and i + K < n], device=dev)
        self.jj = self.ii + K
        jn = robot.joint_names
        self.jperm, s = mirror_index_sign(jn); self.jperm = torch.tensor(self.jperm, device=dev); self.jsign = torch.tensor(s, device=dev)
        ln = [jn[int(j)] for j in _jids(legs, robot)]; lp, _ = mirror_index_sign(ln); self.lperm = torch.tensor(lp, device=dev)
        if wheels is not None:
            wn = [jn[int(j)] for j in _jids(wheels, robot)]; wp, _ = mirror_index_sign(wn); self.wperm = torch.tensor(wp, device=dev)
        jp = u.action_manager.get_term("joint_pos")
        an = [jn[int(j)] for j in (_jids_term(jp, robot))][: jp._action_shift.shape[1]]
        ap, asg = mirror_index_sign(an); self.aperm = torch.tensor(ap, device=dev); self.asign = torch.tensor(asg, device=dev)
        self.jp = jp

    def params(self):
        i, j = self.ii, self.jj
        self.bl[j] = self.bl[i][:, self.lperm]
        self.legs._effort_scale[j] = self.legs._effort_scale[i][:, self.lperm]
        if self.wheels is not None:
            self.bw[j] = self.bw[i][:, self.wperm]
            self.wheels._effort_scale[j] = self.wheels._effort_scale[i][:, self.wperm]
        sh = self.jp._action_shift
        sh[j] = sh[i][:, self.aperm] * self.asign
        v = self.r.root_physx_view
        ic, jc = i.cpu(), j.cpu()
        m = v.get_masses(); m[jc] = m[ic]; v.set_masses(m, jc)
        it = v.get_inertias(); it[jc] = it[ic]; v.set_inertias(it, jc)
        mt = v.get_material_properties(); mt[jc] = mt[ic]; v.set_material_properties(mt, jc)
        if hasattr(self.u, "_gram_friction_mult"):
            fm = self.u._gram_friction_mult; fm[j.to(fm.device)] = fm[i.to(fm.device)]

    def state(self):
        i, j, r, u = self.ii, self.jj, self.r, self.u
        d = r.data
        o = u.scene.env_origins
        pos = d.root_pos_w.clone(); q = d.root_quat_w.clone(); lv = d.root_lin_vel_w.clone(); av = d.root_ang_vel_w.clone()
        rel = pos[i] - o[i]; rel[:, 1] = -rel[:, 1]
        qm = q[i].clone(); qm[:, 1] = -qm[:, 1]; qm[:, 3] = -qm[:, 3]          # (w, x, y, z) mirrored in the xz-plane
        lm = lv[i].clone(); lm[:, 1] = -lm[:, 1]
        am = av[i].clone(); am[:, 0] = -am[:, 0]; am[:, 2] = -am[:, 2]
        r.write_root_pose_to_sim(torch.cat([o[j] + rel, qm], -1), env_ids=j)
        r.write_root_velocity_to_sim(torch.cat([lm, am], -1), env_ids=j)
        jpos = d.joint_pos[i][:, self.jperm] * self.jsign; jvel = d.joint_vel[i][:, self.jperm] * self.jsign
        r.write_joint_state_to_sim(jpos, jvel, env_ids=j)
        vt = u.command_manager.get_term("base_velocity")
        c = vt.vel_command_b[i].clone(); c[:, 1] = -c[:, 1]; c[:, 2] = -c[:, 2]; vt.vel_command_b[j] = c
        if hasattr(vt, "heading_target"):
            vt.heading_target[j] = -vt.heading_target[i]
        for a in ("is_heading_env", "is_standing_env"):
            if hasattr(vt, a):
                getattr(vt, a)[j] = getattr(vt, a)[i]
        u.scene.write_data_to_sim(); u.sim.forward(); u.scene.update(dt=0.0)

    def check(self, ctx):
        """max |state_j - M(state_i)| after the writes and |ctx_j - M(ctx_i)| (context layout mass, friction, 12 joint offsets
        in action-term order, 16 strengths in actuator order)."""
        i, j, d = self.ii, self.jj, self.r.data
        e = {"jpos": (d.joint_pos[j] - d.joint_pos[i][:, self.jperm] * self.jsign).abs().max().item(),
             "z": (d.root_pos_w[j, 2] - d.root_pos_w[i, 2]).abs().max().item(),
             "vy": (d.root_lin_vel_w[j, 1] + d.root_lin_vel_w[i, 1]).abs().max().item()}
        if ctx is not None and ctx.shape[1] == 30:
            cm = ctx[i].clone()
            cm[:, 2:14] = cm[:, 2:14][:, self.aperm] * self.asign
            mp = torch.cat([self.lperm, (self.wperm + 12) if self.wheels is not None else self.lperm[:0]])
            cm[:, 14:30] = cm[:, 14:30][:, mp]
            e["ctx"] = (ctx[j] - cm).abs().max().item()
        return e


def set_passive(robot, mart, cf, active, verbose=False):
    """12-11 P0-7 (W_P0_PASSIVE="c,F"): passive resistance of dead joints through the PhysX joint friction model of Isaac Sim 5.x
    (per DOF: static friction effort, dynamic friction effort [N m], viscous friction coefficient [N m s / rad]):
    static = dynamic = F (Coulomb), viscous = c, on the joints of dead actuators when active, 0 everywhere otherwise.
    mart = (n, num_joints) bool mask of dead joints (articulation order)."""
    c, F = cf
    v = robot.root_physx_view
    fp = v.get_dof_friction_properties()
    before = float(fp.abs().max())
    m = mart.cpu() if active else torch.zeros_like(mart.cpu())
    z = torch.zeros_like(fp[..., 0])
    fp[..., 0] = torch.where(m, torch.full_like(z, F), z)
    fp[..., 1] = torch.where(m, torch.full_like(z, F), z)
    fp[..., 2] = torch.where(m, torch.full_like(z, c), z)
    v.set_dof_friction_properties(fp, torch.arange(fp.shape[0]))
    if verbose:
        rb = v.get_dof_friction_properties()
        mm = m if m.any() else None
        print(f"[P0] passive resistance active={active} c={c} F={F}: max |friction props| before {before:.3f}; read back: dead joints "
              f"static/dynamic/viscous {[float(rb[..., k][mm].mean()) for k in range(3)] if mm is not None else '-'}; healthy max "
              f"{float(rb[~m].abs().max()) if (~m).any() else 0.0:.3f}", flush=True)


def _jids(act, robot):
    j = act.joint_indices
    return list(range(robot.num_joints))[j] if isinstance(j, slice) else [int(x) for x in j]


def _jids_term(term, robot):
    j = term._joint_ids
    return list(range(robot.num_joints)) if isinstance(j, slice) else [int(x) for x in j]


def deploy_context(w, ctx, nact=16):
    c = ctx.clone()
    i = 0
    if w.base_mass_context_include:
        c[:, i] = (-1 + 2 * (0.0 - w.base_mass_context_scale_min) / w.base_mass_context_scale_range) if w.base_mass_context_scale else 0.0
        i += 1
    if w.friction_mult_context_include:
        c[:, i] = (-1 + 2 * (1.0 - w.friction_mult_context_scale_min) / w.friction_mult_context_scale_range) if w.friction_mult_context_scale \
            else w.default_friction
        i += 1
    assert not w.action_mult_context_include, "deploy_context: action-multiplier context not handled"
    if w.joint_bias_context_include:
        nj = ctx.shape[1] - i - (nact if w.motor_strength_mult_context_include else 0)
        c[:, i:i + nj] = (-1 + 2 * (0.0 - w.joint_bias_context_scale_min) / w.joint_bias_context_scale_range) if w.joint_bias_context_scale else 0.0
        i += nj
    if w.motor_strength_mult_context_include:
        rob = w.unwrapped.scene["robot"]
        sc = rob.actuators["base_legs"].get_effort_scale()
        if "wheels" in rob.actuators:
            sc = torch.cat([sc, rob.actuators["wheels"].get_effort_scale()], -1)
        dead = (sc == 0).to(c.device)
        nom = (-1 + 2 * (1.0 - w.motor_strength_mult_context_scale_min) / w.motor_strength_mult_context_scale_range) \
            if w.motor_strength_mult_context_scale else 1.0
        c[:, i:i + nact] = torch.where(dead, ctx[:, i:i + nact], torch.full_like(ctx[:, i:i + nact], nom))
        i += nact
    assert i == ctx.shape[1], (i, ctx.shape)
    return c


class P0Rec:
    KEYS = ("along", "cmd", "wz", "cwz", "n")

    def __init__(self, n, T, onset, dev, b2=550):
        self.wins = {"w0": (onset + 50, T - 1), "w1": (onset + 50, onset + 250), "w2": (b2, T - 1)}
        self.s = {w: {k: torch.zeros(n, device=dev) for k in self.KEYS} for w in self.wins}
        self.prev = None
        self.nchg = torch.zeros(n, device=dev, dtype=torch.long)
        self.first = torch.full((n,), -1, device=dev, dtype=torch.long)

    def step(self, t, cmd, vxy, wz, wl):
        cxy = cmd[:, :2]
        cn = cxy.norm(dim=-1)
        along = (vxy * cxy).sum(-1) / cn.clamp(min=1e-6)
        for w, (a, b) in self.wins.items():
            if a <= t < b:
                d = self.s[w]
                d["along"] += along * wl; d["cmd"] += cn * wl; d["wz"] += wz * wl; d["cwz"] += cmd[:, 2] * wl; d["n"] += wl
        if self.prev is not None:
            ch = ((cxy - self.prev).abs().max(-1)[0] > 1e-5) & (wl > 0)
            self.nchg += ch.long()
            self.first = torch.where((self.first < 0) & ch, torch.full_like(self.first, t), self.first)
        self.prev = cxy.clone()

    def save(self, npz, mode):
        for w, (a, b) in self.wins.items():
            for k, v in self.s[w].items():
                npz[f"{mode}_p0_{w}_{k}"] = v.cpu().numpy()
            npz[f"p0_{w}_ab"] = __import__("numpy").array([a, b])
        npz[f"{mode}_p0_cmdchg_n"] = self.nchg.cpu().numpy()
        npz[f"{mode}_p0_cmdchg_first"] = self.first.cpu().numpy()
